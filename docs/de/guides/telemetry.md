# Was erfasst die Nexy-Telemetrie und wie schalte ich sie aus?

Nexy zeichnet jeden CLI-Befehlsnamen, die Version und das Betriebssystem in `~/.nexy/telemetry.jsonl` auf; Führen Sie `nx telemetry disable` aus oder stellen Sie `NEXY_TELEMETRY_DISABLED=1` ein, um es zu stoppen.

## Was wird aufgezeichnet

Eine Zeile pro CLI-Befehl, außer `nx telemetry` selbst:

```json
{"command": "build", "event": "command", "os": "Linux", "version": "2.2.0"}
```

Ein Befehlsname, die Framework-Version und `platform.system()`. Kein Pfad, kein Umgebungswert, kein Dateiinhalt, kein Projektname, keine Benutzer- oder Maschinenkennung.

## Schalten Sie es aus

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`disable` schreibt `{"enabled": false}` nach `~/.nexy/telemetry.json`; `enable` entfernt die Auswahl. Die Umgebungsvariable gewinnt gegenüber der gespeicherten Auswahl:

```bash
NEXY_TELEMETRY_DISABLED=1 nx build
```

`1`, `true` und `yes` deaktivieren alle die Telemetrie. Ein deaktivierter Befehl schreibt kein Ereignis und sendet keines.

## Sehen Sie sich ein Ereignis an, bevor es geschrieben wird

```bash
NEXY_TELEMETRY_DEBUG=1 nx build
```

Debug gibt `[telemetry] {...}` nach stderr aus und schreibt nichts. Es wird keine Ereignisdatei erstellt.

## Senden Sie Ereignisse an Ihren eigenen Sammler

Standardmäßig verlässt nichts die Maschine. Legen Sie eine explizite http(s)-URL fest, um jedes Ereignis auch zu veröffentlichen:

```bash
NEXY_TELEMETRY_ENDPOINT=https://example.com/nexy-events nx build
```

Es werden nur `http://` und `https://` akzeptiert; Alle anderen Werte werden ignoriert. Das Ereignis wird zuerst in die lokale Datei geschrieben und dann als JSON von einem Hintergrund-Daemon-Thread mit einem Zeitlimit von 2 Sekunden gepostet. Ein Netzwerkfehler lässt den Befehl nie fehlschlagen. Verwenden Sie den Debug-Modus, um einen Endpunkt zu testen, ohne etwas zu schreiben oder zu senden.

## Nächste Schritte

- [CLI](../reference/cli.md): jeder Befehl
- [Konfiguration](../reference/config.md): die Option `usePoweredByHeader` und jedes andere Feld
