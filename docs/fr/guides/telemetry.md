# Que collecte la télémétrie Nexy et comment la désactiver ?

Nexy enregistre chaque nom de commande CLI, la version et le système d'exploitation dans `~/.nexy/telemetry.jsonl` ; exécutez `nx telemetry disable` ou définissez `NEXY_TELEMETRY_DISABLED=1` pour l'arrêter.

## Ce qui est enregistré

Une ligne par commande CLI, sauf `nx telemetry` lui-même :

```json
{"command": "build", "event": "command", "os": "Linux", "version": "2.2.0"}
```

Un nom de commande, la version du framework et `platform.system()`. Aucun chemin, aucune valeur d'environnement, aucun contenu de fichier, aucun nom de projet, aucun identifiant d'utilisateur ou de machine.

## Éteignez-le

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`disable` écrit `{"enabled": false}` dans `~/.nexy/telemetry.json` ; `enable` supprime le choix. La variable d'environnement l'emporte sur le choix enregistré :

```bash
NEXY_TELEMETRY_DISABLED=1 nx build
```

`1`, `true` et `yes` désactivent tous la télémétrie. Une commande désactivée n’écrit aucun événement et n’en envoie aucun.

## Voir un événement avant qu'il ne soit écrit

```bash
NEXY_TELEMETRY_DEBUG=1 nx build
```

Le débogage imprime `[telemetry] {...}` sur stderr et n'écrit rien. Aucun fichier d'événements n'est créé.

## Envoyez des événements à votre propre collectionneur

Rien ne quitte la machine par défaut. Définissez une URL http(s) explicite(s) pour publier également chaque événement :

```bash
NEXY_TELEMETRY_ENDPOINT=https://example.com/nexy-events nx build
```

Seuls `http://` et `https://` sont acceptés ; toute autre valeur est ignorée. L'événement est d'abord écrit dans le fichier local, puis publié au format JSON à partir d'un thread démon en arrière-plan avec un délai d'attente de 2 secondes. Une panne de réseau ne fait jamais échouer la commande. Utilisez le mode débogage pour tester un point de terminaison sans rien écrire ni envoyer quoi que ce soit.

## Prochaines étapes

- [CLI](../reference/cli.md) : chaque commande
- [Configuration](../reference/config.md) : l'option `usePoweredByHeader` et tous les autres champs
