# Comment déployer une application Nexy sur Dockhold ?

Utilisez le Dockerfile de [Déploiement](README.md#docker) avec deux modifications, définissez `useWorkers`, poussez le projet vers GitHub et créez l'application à partir du référentiel. Dockhold crée l'image et la diffuse sur une URL HTTPS.

## Préparez le fichier Docker

Dockhold construit le `Dockerfile` à la racine du référentiel et ne démarre pas le conteneur en tant que root. Lorsque `nx start` s'exécute, Nexy écrit dans `__nexy__/` et crée un dossier `.nexy` dans le répertoire personnel, les deux doivent donc être accessibles en écriture par un autre utilisateur. Apportez deux modifications au Dockerfile à partir de [Déploiement](README.md#docker) :

```dockerfile filename="Fichier Docker"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

Sans eux, le serveur s'arrête au démarrage avec `PermissionError: [Errno 13] Permission denied: '/.nexy'`.

Dockhold définit `PORT` et la commande de démarrage du Dockerfile le lit.

## Définir le nombre de travailleurs

`nx start` exécute par défaut un processus par CPU de la machine. Dans un conteneur, il s'agit du nombre de processeurs de l'hôte, et non du partage attribué à l'application, et chaque processus charge l'intégralité de l'application. Définissez le numéro dans `nexyconfig.py` :

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

Augmentez-le lorsque vous donnez plus de mémoire à l'application.

## Créer l'application

Poussez le projet avec les `Dockerfile`, `uv.lock` et `package-lock.json`. Ouvrez ensuite le formulaire de déploiement avec le référentiel renseigné, vérifiez les champs et créez l'application :

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

Les fichiers écrits au moment de l'exécution ne survivent pas à un déploiement. Voir [stockage d'applications](https://dockhold.eu/docs/concepts/app-storage) pour les conserver.

## Vérifier le déploiement

Avant de pousser, créez l'image et exécutez-la en tant qu'utilisateur autre que root :

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

Ouvrez `http://localhost:8000/`. La page doit répondre à 200 et inclure sa feuille de style et ses balises de script. Comparez-le ensuite avec la page de l'URL Dockhold.
