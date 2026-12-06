# Performances

Ce que fait `nx start` par défaut, quoi activer et à quelle vitesse un projet démarre et répond.

## Valeurs par défaut

| Préoccupation | Par défaut | Changez-le |
|---|---|---|
| Processus | un Uvicorn travailleur par CPU sous Linux et macOS, un sous Windows | `nx start` exécute l'application via Uvicorn |
| Compression | éteint | `useGZip = {"minimum_size": 1000}` dans [Configuration](../reference/config.md), ou compresser au niveau du proxy inverse |
| Fichiers statiques | servi avec `ETag` et `Last-Modified`, non `Cache-Control` | définir une mise en cache de longue durée au niveau du proxy inverse ou du CDN pour les bundles hachés |
| Pages HTML | rendu par requête, pas de cache | [ISR](../rendering/isr.md) avec `revalidate = N` |
| Documents sur l'API | développement uniquement | `useDocs = True` les sert également en production |
| Nœud au moment de l'exécution | aucun | `nx build` pré-rend les composants client |

Le commutateur de compression du tableau dans `nexyconfig.py`, et ISR dans une page :

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useGZip = {"minimum_size": 1000}
```

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/index.nexy"
---
revalidate = 60
---
<h1>Rendered at most once per minute</h1>
```
<!-- /router -->

<!-- router:modular -->
ISR est un mode de pages de fichiers : une vue renvoyée par un contrôleur est restituée à chaque requête.
<!-- /router -->

## Démarrage, première page et recompilation

Combien de temps prend un projet avec une `.nexy` page, en moyenne 5 exécutions, chacune dans un nouveau processus Python :

| Mesurer | Médiane | Ce qu'il couvre |
|---|---|---|
| Démarrage | 460 ms | d'un nouveau processus à une application prête à répondre : importations, scan de routes, compilation |
| Première page | 554 ms | le même, plus la première requête à `/` et son code HTML |
| Recompiler une page | 1,8 ms | recompiler la page après une modification, dans un processus déjà en cours d'exécution |

Mesuré sur un AMD Ryzen 5 4500U, Linux, 6 processeurs, Python 3.13.15. La recompilation est ce que `nx dev` fait pour le côté Python d'un changement ; le rechargement ci-dessous ajoute l'observateur, le message HMR et le navigateur.

Mesurez votre propre machine avec le script qui a écrit le tableau :

```bash
python scripts/measure_speed.py --runs 5
```

Le workflow `Speed` l'exécute à chaque poussée vers `main` et écrit le même tableau dans le résumé de l'exécution, sur un exécuteur Ubuntu hébergé par GitHub.

### Recharger après une sauvegarde

Combien de temps prend `nx dev` pour afficher une modification, depuis l'écriture du fichier jusqu'au nouveau texte dans le navigateur, médiane de 5 modifications :

| Mesurer | Médiane | Ce qu'il couvre |
|---|---|---|
| Recharger une page `.nexy` | 98 ms | le watcher, la compilation, le message HMR, puis la page récupère son nouveau corps |
| Recharger une page `.tsx` | 43 ms | L'observateur de Vite et React Fast Refresh, dans un projet client (`useCSR = True`) |

Mesuré sur un processeur Intel Core i5-10300H, Windows 11, 8, Python 3.13.2, nœud 22.23.5. Chaque modification est chronométrée dans un onglet qui a chargé la page une fois. Le rechargement `.nexy` inclut les 50 ms pendant lesquelles l'observateur attend qu'une sauvegarde se règle.

Mesurez votre propre machine avec la suite de navigateurs, qui nécessite Chromium, Node et pnpm :

```bash
python -m pytest tests/e2e/test_reload_budget.py -m e2e -s
```

Le test échoue lorsqu’une médiane dépasse 1 seconde.

## Requêtes par seconde

Une exécution locale, un travailleur Uvicorn, Windows, Python 3.13, des connexions persistantes à partir d'un générateur de charge Python sur la même machine. Considérez les chiffres comme une référence pour comparer les changements, et non comme une référence par rapport à d’autres cadres.

La route Nexy JSON de la table est ce fichier :

<!-- router:fbr,custom -->
```python filename="src/routes/api/ping.py"
async def GET():
    return {"ok": True}
```
<!-- /router -->

<!-- router:modular -->
```python filename="src/apps/ping_controller.py"
from nexy.decorators import Controller


@Controller("/api/ping")
class PingController:
    async def get(self):
        return {"ok": True}
```

Les chiffres ci-dessous ont été mesurés avec le parcours fichier. Mesurez un contrôleur de la même manière avant de vous y fier.
<!-- /router -->

| Itinéraire | Concurrence | Requêtes par seconde | p50 | p99 |
|---|---|---|---|---|
| Route JSON nue FastAPI | 16 | ~4 500 | 3,4 ms | 5,1 ms |
| Itinéraire Nexy JSON (`src/routes/api/ping.py`) | 16 | ~2 900 | 5,2 ms | 9,8 ms |
| Page Nexy SSR (16 Ko, 16 éléments) | 1 | ~500 | 1,9 ms | 3,0 ms |
| Page Nexy SSR (16 Ko, 16 éléments) | 64 | ~670 | 94 ms | 126 ms |

Lecture du tableau :

- Les propres couches de Nexy (contexte de chemin, middleware) coûtent environ un tiers du débit d'une simple route FastAPI.
- Une page rendue par le serveur coûte environ 2 ms de CPU, réparties sur environ 16 rendus de modèles (un par composant). Les pages avec moins de composants sont proportionnellement moins chères.
- Le débit évolue avec les travailleurs. Sous Linux, `nx start` en démarre déjà un par CPU.

## Conseils pratiques

1. Mettez Nginx, Caddy ou la périphérie de votre plate-forme devant : TLS, HTTP/2, Brotli et la mise en cache de longue durée pour les actifs `/__nexy__/client/` sont leurs points forts. Voir [Déployer](README.md).
2. Utilisez [ISR](../rendering/isr.md) pour les pages qui changent moins d'une fois par minute.
3. Hydratez-vous paresseusement avec les [îles](../rendering/islands.md) pour que le premier chargement soit moins expédié JavaScript.
4. Gardez le nombre de `.nexy` composants par page raisonnable : chacun est un rendu de modèle distinct.
5. Mesurez vos propres itinéraires. Un générateur de charge local qui maintient les connexions actives suffit pour comparer deux versions d’une page.

Conseil 1 avec Nginx : les bundles clients hachés sont mis en cache pendant un an, le reste va à Nexy.

```nginx filename="/etc/nginx/conf.d/my-app.conf"
server {
    listen 443 ssl http2;
    server_name example.com;

    location /__nexy__/client/ {
        proxy_pass http://127.0.0.1:3000;
        add_header Cache-Control "public, max-age=31536000, immutable";
    }

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Prochaines étapes

- [Déployer](README.md)
- [Rendu](../rendering/README.md)
- [Configuration](../reference/config.md)
