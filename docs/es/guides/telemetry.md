# ¿Qué recopila la telemetría Nexy y cómo la desactivo?

Nexy registra cada nombre de comando CLI, la versión y el sistema operativo en `~/.nexy/telemetry.jsonl`; ejecute `nx telemetry disable` o configure `NEXY_TELEMETRY_DISABLED=1` para detenerlo.

## que esta grabado

Una línea por comando CLI, excepto el propio `nx telemetry`:

```json
{"command": "build", "event": "command", "os": "Linux", "version": "2.2.0"}
```

Un nombre de comando, la versión del marco y `platform.system()`. Sin ruta, sin valor de entorno, sin contenido de archivo, sin nombre de proyecto, sin identificador de usuario o máquina.

## Apágalo

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`disable` escribe `{"enabled": false}` en `~/.nexy/telemetry.json`; `enable` elimina la elección. La variable de entorno gana sobre la elección guardada:

```bash
NEXY_TELEMETRY_DISABLED=1 nx build
```

`1`, `true` y `yes` desactivan la telemetría. Un comando deshabilitado no escribe ningún evento ni envía ninguno.

## Ver un evento antes de que se escriba

```bash
NEXY_TELEMETRY_DEBUG=1 nx build
```

Debug imprime `[telemetry] {...}` en stderr y no escribe nada. No se crea ningún archivo de eventos.

## Envía eventos a tu propio coleccionista

Nada sale de la máquina por defecto. Establezca una URL http(s) explícita para publicar también cada evento:

```bash
NEXY_TELEMETRY_ENDPOINT=https://example.com/nexy-events nx build
```

Sólo se aceptan `http://` y `https://`; cualquier otro valor se ignora. El evento se escribe primero en el archivo local y luego se publica como JSON desde un hilo de demonio en segundo plano con un tiempo de espera de 2 segundos. Una falla de red nunca falla el comando. Utilice el modo de depuración para probar un punto final sin escribir ni enviar nada.

## Próximos pasos

- [CLI](../reference/cli.md): cada comando
- [Configuración](../reference/config.md): la opción `usePoweredByHeader` y todos los demás campos
