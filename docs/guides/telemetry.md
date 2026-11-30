# What does Nexy telemetry collect, and how do I turn it off?

Nexy records each CLI command name, the version and the OS in `~/.nexy/telemetry.jsonl`; run `nx telemetry disable` or set `NEXY_TELEMETRY_DISABLED=1` to stop it.

## What is recorded

One line per CLI command, except `nx telemetry` itself:

```json
{"command": "build", "event": "command", "os": "Linux", "version": "2.2.0"}
```

A command name, the framework version and `platform.system()`. No path, no environment value, no file content, no project name, no user or machine identifier.

## Turn it off

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`disable` writes `{"enabled": false}` to `~/.nexy/telemetry.json`; `enable` removes the choice. The environment variable wins over the saved choice:

```bash
NEXY_TELEMETRY_DISABLED=1 nx build
```

`1`, `true` and `yes` all disable telemetry. A disabled command writes no event and sends none.

## See an event before it is written

```bash
NEXY_TELEMETRY_DEBUG=1 nx build
```

Debug prints `[telemetry] {...}` to stderr and writes nothing. No event file is created.

## Send events to your own collector

Nothing leaves the machine by default. Set an explicit http(s) URL to also post each event:

```bash
NEXY_TELEMETRY_ENDPOINT=https://example.com/nexy-events nx build
```

Only `http://` and `https://` are accepted; any other value is ignored. The event is written to the local file first, then posted as JSON from a background daemon thread with a 2 second timeout. A network failure never fails the command. Use debug mode to test an endpoint without writing or sending anything.

## Next steps

- [CLI](../reference/cli.md): every command
- [Config](../reference/config.md): the `usePoweredByHeader` option and every other field
