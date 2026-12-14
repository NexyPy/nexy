# CLI

Le binaire est `nx` (également installé sous le nom `nexy`). `uvx nexy new` crée un projet (`uvx` est livré avec uv). Exécutez toutes les autres commandes dans l'environnement virtuel du projet, ou via `uv run`, par exemple `uv run nexy dev` : c'est là que se trouvent vos propres packages.

## Commandes

| Commande | Alias | Ce que ça fait |
|---|---|---|
| `nx dev` | `nx d` | serveur de développement : compiler lors du changement, Vite, HMR |
| `nx start` | `nx s` | serveur de production sur la sortie compilée |
| `nx build` | `nx b` | construction de production |
| `nx new` | `nx n` | échafauder un projet |
| `nx init` | `nx i` | ajouter Nexy à un projet existant |
| `nx add` | - | ajoutez un composant d'interface utilisateur, un module de registre tel que `@acme/auth`, une URL ou une plate-forme telle que `vercel` |
| `nx publish` | - | valider un module et publier une version dans le registre |
| `nx migrate` | `nx m` | créer ou appliquer des migrations de bases de données avec Alembic ou Aerich |
| `nx check` | `nx c` | type-check : mypy sur Python, `tsc` sur TypeScript |
| `nx format` | `nx f` | format Python (ruff), JS/TS (plus joli), `.nexy` fichiers |
| `nx test` | - | exécuter pytest; `--client` ajoute vitest |
| `nx routes` | - | répertorier les routes d'application, les méthodes HTTP, les chemins et les fichiers sources |
| `nx stats` | - | afficher les téléchargements publics PyPI et les chiffres GitHub pour Nexy |
| `nx telemetry` | - | afficher, désactiver ou activer les événements CLI anonymes (`status`, `disable`, `enable`) |
| `nx skills` | - | ajouter ou rafraîchir les compétences, `AGENTS.md` et `CLAUDE.md` pour les agents de codage |

## `nx routes`

Répertorie les routes de l'application, leurs méthodes HTTP, leurs chemins et leurs fichiers source dans un tableau. Les itinéraires sont triés par chemin. La route favicon du framework est exclue.

Exécutez-le dans l'environnement du projet :

```bash
nx routes
```

Si aucune route d'application n'est trouvée, il imprime `No routes found.`.

## `nx stats`

```bash
nx stats
nx stats --refresh
nx stats --json
```

Imprime deux groupes de personnalités publiques, chacun avec l'heure à laquelle il a été récupéré. Le premier vient de [PyPI Stats](https://pypistats.org/packages/nexy) : les téléchargements du package `nexy` pour le dernier jour, semaine, mois et 180 jours, miroirs exclus. La seconde vient de l'API GitHub : les étoiles, les forks, les problèmes ouverts et les demandes d'extraction de `NexyPy/nexy`. Les requêtes ne comportent aucune information d'identification et rien sur votre projet, et expirent au bout de 3 secondes.

Les chiffres sont mis en cache pendant une heure dans `~/.nexy/stats.json`, de sorte que les appels répétés ne parviennent plus aux API publiques (GitHub autorise 60 requêtes par heure sans jeton). Lorsqu'une source ne peut pas être atteinte, la commande imprime ses derniers chiffres mis en cache avec la raison, ou une ligne simple indiquant que la source n'est pas disponible, et imprime toujours l'autre source. Il se termine avec le code 1 uniquement lorsqu'aucune source n'a de chiffre, pas même en cache.

Aucune des deux sources ne publie les téléchargements par pays, et la commande ne les devine pas. Les téléchargements par version nécessitent une source authentifiée : voir le [Tableau de bord ClickPy](https://clickpy.clickhouse.com/dashboard/nexy). `nx stats` n'est pas une [télémétrie](../guides/telemetry.md) : il lit uniquement le nombre de téléchargements publics et de référentiels.

## `nx telemetry`

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`status` imprime `enabled` ou `disabled`. `disable` et `enable` conservent le choix dans `~/.nexy/telemetry.json`. Voir [Télémétrie](../guides/telemetry.md) pour savoir ce qui est enregistré et comment se désinscrire avec une variable d'environnement.

## `nx add` avec un module

Un argument avec espace de noms tel que `@acme/auth` ou `@acme/auth@1.2.0` installe une version à partir du registre du module au lieu d'un composant d'interface utilisateur. Il vérifie la somme de contrôle et la compatibilité, écrit uniquement les fichiers déclarés par le module, installe ses dépendances et applique ses hooks de configuration. L'installation est enregistrée dans `.nexy/modules.json`. Les migrations s'exécutent uniquement avec `--migrate`. Voir [Installer les modules](../guides/install-modules.md) pour les mises à niveau, les broches et les paramètres de confiance.

## `nx publish`

Exécutez `nx publish` à partir d'un répertoire de module avec un `nx.toml` valide, un jeton de registre et chaque fichier déclaré. La commande archive `nx.toml` et les fichiers déclarés, les publie dans le registre et imprime le nom, la version et la somme de contrôle SHA-256 de la version. Une paire nom/version ne peut pas être publiée deux fois. Le jeton est lu à partir de `NEXY_REGISTRY_TOKEN` ou `~/.config/nexy/registry-token` et n'est jamais imprimé. Voir [Publier les modules](../guides/publish-modules.md) pour le manifeste, les essais à sec et les options de registre.

## Drapeaux

| Commande | Drapeau | Par défaut |
|---|---|---|
| `dev`, `start` | `--port` | `usePort`, `3000` |
| `dev`, `start` | `--host` | `useHost`, `0.0.0.0` |
| `dev`, `start` | `--open`, `-o` | off - ouvre le navigateur sur l'adresse locale une fois que le serveur répond |
| `build` | `--check` | off - exécute ruff et mypy après la construction |
| `format` | `--check` | off - rapport au lieu de réécrire |
| `test` | `--client` | off - exécute également Vitest au lieu de pytest seul |
| `test` | `--no-server` | on - ignorer pytest lorsque vous souhaitez uniquement des tests clients |
| `new` | `--template`, `-t` | aucun - cloner un modèle enregistré sans invite |
| `new` | `--no-agents` | agents activés - ignorer `AGENTS.md` et les compétences de l'agent |
| `add` | `--ui`, `--url` | off - force un nom de registre ou une URL lorsqu'il est ambigu |
| `add` | `--all`, `-a` | off - ajoute tous les composants du registre |
| `add` | `--sha256` | none - résumé attendu d'un composant distant ; un décalage est interrompu |
| `add` | `--migrate` | off - exécute les migrations déclarées par un module de registre |
| `publish` | `--dry-run` | off : valider et archiver sans uploader |
| `publish` | `--registry` | `https://registry.nexypy.dev` : registre sur lequel publier |
| `stats` | `--refresh` | off : ignorez le cache d'une heure et récupérez les chiffres |
| `stats` | `--json` | off : imprime les chiffres comme un seul objet JSON |
| `migrate` | `--init` | off - écrit la configuration Alembic ou Aerich |
| `migrate` | `--upgrade`, `-u` | off - appliquer les migrations au lieu d'en écrire une nouvelle |
| `migrate` | `--message`, `-m` | vide - nom de la nouvelle révision |

## Sortie

Les étapes longues (installation des packages, compilation, regroupement) affichent une icône avec le temps écoulé et la dernière ligne imprimée par la commande, puis laissent une ligne derrière, comme le fait uv : `Synced .venv with uv in 1.4s`. Un groupe d'étapes (les installations de `nx new`) affiche également une barre de progression et le nombre d'étapes terminées, `2/5`. Une étape défaillante est une ligne `error:` avec sa cause, `cause: exit 1 after 2.1s`, suivie des dernières lignes du résultat de la commande au lieu de la masquer. Quelque chose à regarder se lit `warning: ...`, et que faire ensuite `hint: ...`. Les journaux de développement lisent `GET » /about 200 in 12ms` pour les requêtes et `vite » ...` pour Vite.

## Erreurs lors de l'exécution de `nx dev`

L'enregistrement d'un fichier cassé n'arrête jamais le serveur. Un fichier `.py` avec une erreur de syntaxe est signalé avec son fichier et sa ligne, et le serveur continue de servir la dernière version fonctionnelle jusqu'à ce que vous la corrigiez :

```text
  nexy » error  src/routes/users.py:3
  SyntaxError: invalid syntax

    1 | import json
    2 |
  > 3 | def GET(:
                ^
    4 |     x = 1
    5 |     return {"v": 2}

  Fix it and save: the server keeps its last working version.
```

Un fichier qui analyse mais échoue au chargement de l'application (une importation manquante, une erreur au niveau du module) est signalé de la même manière et `nx dev` attend votre prochaine sauvegarde ; rien n'est servi jusqu'à ce que l'application se charge à nouveau. Une sauvegarde valide indique `nexy » update <file>` pendant le rechargement du serveur. Les fichiers Markdown en dehors de `src/routes`, tels que `README.md`, ne sont pas des pages et ne déclenchent rien. `nx start` est plus strict : il se termine avec le code 1, et ne démarre rien, si un fichier de route ne peut pas se charger ou si `nx build` n'a pas encore construit le projet.

## Questions de `nx new`

`nx new` demande, dans cet ordre : le routeur basé sur un fichier, le type de projet (Web ou API), le routage côté client, le framework client, comment styliser l'application, l'alias d'importation, l'ORM, la base de données et l'URL de la base de données. Chaque option a une brève description et celle actuelle est mise en surbrillance. Les questions qui ne s'appliquent pas sont ignorées (un projet API n'a ni cadre ni style ; en choisissant **Aucune base de données** car l'ORM ignore la base de données et l'URL). Déplacez-vous avec les touches fléchées (ou `j`/`k`, ou un chiffre), confirmez avec `enter`, revenez à la question précédente avec la touche fléchée gauche ou `esc`, quittez avec `ctrl+c`.

| Question | Choix |
|---|---|
| Importer un alias | `@` (`@/components/...` pointe vers `src/`), ou un autre préfixe tel que `~` ou `#app` |
| Style | Tailwind CSS, UnoCSS, Vanilla CSS, Autre (pas d'outil CSS, même feuille de style simple que Vanilla) |
| ORM | SQLModel, SQLAlchemy, Tortue-ORM, Aucune base de données |
| Base de données (avec un ORM) | SQLite, PostgreSQL, Neon, MySQL / MariaDB, Autre (vous tapez l'URL) |

Le pilote de base de données de l'ORM choisi est installé avec celui-ci (`psycopg`, `pymysql`, `asyncpg` ou `aiomysql`), et l'URL est écrite dans `.env`.

Avant d'installer les packages, `nx new` vérifie la connexion. Sans cela, il ignore les installations et vous demande d'exécuter `uv sync` et l'installation de votre gestionnaire de packages plus tard. Avec un, il imprime la latence et la vitesse de téléchargement, et avertit lorsque la connexion est lente (plus de 400 ms ou moins de 100 Ko/s). Chaque ligne d'installation nomme l'outil et le dossier qu'il remplit, par exemple `pnpm install node_modules` ou `uv sync .venv`.

## Ce que `dev`, `build` et `start` créent

Avant de s'exécuter, les trois commandes créent un `__init__.py` vide dans `src/` et dans chaque dossier en dessous contenant un fichier `.py` ou `.nexy`, donc une route telle que `src/routes/users.py` est importée de la même manière dans chacun d'eux. Les fichiers existants ne sont jamais modifiés et `nx dev` fait de même lorsque vous ajoutez un dossier. Le bytecode Python va à `__nexy__/__pycache__`, donc aucun dossier `__pycache__` n'apparaît à côté de vos sources.

## Langue

La ligne de commande parle anglais, chinois, hindi, espagnol, portugais, français, allemand, japonais, russe, coréen, indonésien et arabe. Il utilise le premier d’entre eux qu’il prend en charge :

1. la variable d'environnement `NEXY_LANG` (`NEXY_LANG=ja nx dev`) ;
2. les variables locales de votre shell (`LC_ALL`, `LC_MESSAGES`, `LANG`, puis `LANGUAGE`) ;
3. la langue de votre système d'exploitation.

Tout le reste est en anglais, tout comme tout message qu'une langue n'a pas encore. Seul ce que `nx` imprime est traduit : les erreurs du compilateur, les traces et les résultats des outils qu'il exécute restent tels quels. Les traductions n'ont pas encore été révisées par des locuteurs natifs : les corrections sont les bienvenues sous forme de pull request à `nexy/modules/i18n/<language>.json`.

## Construire un comportement

`nx build` compile les routes, puis regroupe le client lorsque `useVite` est activé.

> [!NOTE]
> il n'y a pas d'indicateur `--static`. L'hébergement statique est un choix de déploiement, pas un mode de construction - voir [Déploiement](../deployment/README.md).

## Travailler sur Nexy lui-même

À l'intérieur de ce référentiel, les portes sont :

```bash
python scripts/verify.py             # lint, format, typecheck, tests
python scripts/audit_dependencies.py # supply-chain audit against the lock
```

## Prochaines étapes

- [Prise en main](../getting-started/quick-start.md) : premier projet
- [Tests](../guides/testing.md) : ce que `nx test` exécute
- [Déployer](../deployment/README.md) : `build` et `start` en production
