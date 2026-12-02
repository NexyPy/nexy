# Déployer

Deux commandes : `nx build` produit les artefacts, `nx start` les sert.

**Avant de commencer :** un projet qui se construit localement avec `nx build` et - pour les pages client - la chaîne d'outils frontend installée par `nx new`.

```bash
nx build
nx start --host 0.0.0.0 --port 8000
```

Le runtime n’a besoin que de Python. Uvicorn sert l'application compilée et les actifs statiques ; aucun processus Node et aucun processus Vite ne sont impliqués.

## Ce que produit la construction

`__nexy__/` contient les modules de route compilés, le bundle client sous `__nexy__/client/` et le code HTML pré-rendu pour les routes du framework. Copiez le projet - source plus `__nexy__/` - ou construisez à l'intérieur de l'image.

## Docker

L'étape de construction a besoin de Node (pour Vite) et de Python (pour le compilateur). L'étape d'exécution n'a besoin que de Python.

```dockerfile filename="Fichier Docker"
FROM node:22-bookworm-slim AS build
WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_PYTHON_INSTALL_DIR=/python
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN uv sync --frozen && uv run nx build && rm -rf node_modules

FROM debian:bookworm-slim
WORKDIR /app
COPY --from=build /python /python
COPY --from=build /app /app
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000
CMD ["sh", "-c", "exec nx start --host 0.0.0.0 --port ${PORT:-8000}"]
```

`uv` récupère un Python géré lorsque l'image de base n'en a pas, c'est pourquoi l'étape de construction peut démarrer à partir d'une image Node. `UV_PYTHON_INSTALL_DIR` met cela Python dans `/python`. L'environnement virtuel le pointe, donc l'étape d'exécution le copie également.

`npm ci` installe Vite et les packages clients avant `nx build`. Cet exemple concerne un projet avec un `package-lock.json`. Le runtime n'utilise pas `node_modules`, donc l'étape de construction le supprime.

Le serveur écoute sur `$PORT` lorsque l'hôte en définit un, et sur le port 8000 sinon.

## Derrière un proxy inverse

Exécutez `nx start` sur localhost et laissez Nginx, Caddy ou le proxy de la plateforme mettre fin à TLS :

```bash
nx start --host 127.0.0.1 --port 8000
```

Assurez-vous que le proxy transfère les mises à niveau de WebSocket si vous utilisez les gestionnaires `SOCKET` et qu'il transfère l'hôte d'origine - FastAPI crée des URL absolues à partir de celui-ci.

### Servir sous un sous-chemin

Définissez `useBasePath` lorsque l'application est publiée sous un préfixe au lieu de la racine du domaine :

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useBasePath = "/app"
```

Chaque réponse publique se trouve alors sous `/app` : pages, navigation client, actifs, actions du serveur, documentation API, plan du site et sondes d'intégrité. Une requête pour `/` répond à 404. Nexy accepte `app/`, `/app/` et `/app` comme le même paramètre et le normalise à `/app`.

Les fichiers de route conservent les chemins relatifs à la racine. Une page servie à `/app/about` est toujours `src/routes/about.tsx` ou `about.nexy`, et les chemins internes restent `/about`. Nexy ajoute le préfixe uniquement aux URL écrites dans le navigateur.

Configurez le proxy pour transférer le préfixe inchangé, par exemple `/app/...` vers `http://127.0.0.1:8000/app/...`. Les mises à niveau WebSocket nécessitent le même préfixe. Nexy le supprime après l'arrivée de la demande, aucune règle de réécriture n'est donc nécessaire.

## Bilan de santé

<!-- router:fbr,custom -->
Ajoutez un fichier de gestionnaire, `src/routes/api/health.py`, et sondez `/api/health` - plutôt qu'une page dont le rendu peut être lent :

```python filename="src/routes/api/health.py"
async def GET():
    return {"status": "ok"}
```
<!-- /router -->

<!-- router:modular -->
Ajoutez un contrôleur et sondez `/health/` - plutôt qu'une vue dont le rendu peut être lent :

```python filename="src/apps/health_controller.py"
from nexy.decorators import Controller


@Controller("/health")
class HealthController:
    async def get(self):
        return {"status": "ok"}
```

Listez-le dans le `controllers` du module racine.
<!-- /router -->

### Points de terminaison intégrés

Un équilibreur de charge ou Kubernetes pose deux questions : le processus est-il vivant et peut-il recevoir du trafic ? Set `useHealth` et Nexy répondent aux deux, sans fichier de gestionnaire ni contrôleur :

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useHealth = True
```

| Point de terminaison | Réponses 200 | Réponses 503 |
|---|---|---|
| `GET /health/live` | pendant que le processus répond | jamais |
| `GET /health/ready` | une fois l'application démarrée | pendant qu'il démarre, et une fois que le serveur lui demande d'arrêter |

Nexy garantit que `/health/ready` suit le démarrage et l'arrêt du serveur.

Nexy garantit que les deux points de terminaison restent en dehors du journal d'accès et du schéma OpenAPI.

Nexy garantit que les deux points de terminaison répondent avant `useTrustedHost` et `useHTTPSRedirect`, donc une sonde envoyée via HTTP à l'adresse d'un pod n'est pas refusée.

Par convention, vous gardez vos propres routes désactivées `/health/live` et `/health/ready` pendant que `useHealth` est activé : les points finaux de Nexy répondent en premier. `useHealth` est `False` par défaut, donc un projet qui ne le définit pas conserve les deux chemins.

Votre application est chargée de vérifier de quoi elle dépend : `/health/ready` rapporte le cycle de vie du serveur, pas l'état d'une base de données.

Pointez vers eux les sondes d'un Kubernetes `Deployment` :

```yaml filename="k8s/deployment.yaml"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: app
  template:
    metadata:
      labels:
        app: app
    spec:
      containers:
        - name: app
          image: registry.example.com/app:1.0
          ports:
            - containerPort: 8000
          livenessProbe:
            httpGet:
              path: /health/live
              port: 8000
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8000
            periodSeconds: 5
```

## Hébergement statique

Chaque page est HTML, mais Nexy suppose un serveur pour le routage et pour les gestionnaires d'API.

> [!NOTE]
> il n'y a pas de mode de construction `--static`. Une exportation purement statique doit être générée dans votre pipeline à partir de la sortie `nx build`.

## Liste de contrôle

- [ ] `nx build` dans CI, aucun avertissement pour les routes que vous prévoyez d'afficher sur le serveur
- [ ] `nx start` se termine avec le code 1 et ne démarre rien lorsqu'un fichier de route ne peut pas se charger
- [ ] `NEXY_ACTION_SECRET` défini, ou `__nexy__/action.key` conservé avec la build
- [ ] `useDocs` est resté à `"dev"`, la production ne sert donc ni à `/docs` ni à `/openapi.json`
- [ ] `useTrustedHost` et `useHTTPSRedirect` définis pour les déploiements publics
- [ ] `useHealth = True` lorsqu'un équilibreur de charge ou Kubernetes sonde l'application
- [ ] `__nexy__/` non engagé

## Prochaines étapes

- [Configuration](../reference/config.md) : HTTPS, hôtes de confiance, sessions
- [Frontend](../guides/frontend.md) : ce que Vite construit
- [Tests](../guides/testing.md) : les commandes à exécuter en CI
