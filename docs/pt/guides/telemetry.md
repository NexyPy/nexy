# O que a telemetria Nexy coleta e como desligá-la?

Nexy registra cada nome de comando CLI, a versão e o sistema operacional em `~/.nexy/telemetry.jsonl`; execute `nx telemetry disable` ou defina `NEXY_TELEMETRY_DISABLED=1` para pará-lo.

## O que está gravado

Uma linha por comando CLI, exceto o próprio `nx telemetry`:

```json
{"command": "build", "event": "command", "os": "Linux", "version": "2.2.0"}
```

Um nome de comando, a versão da estrutura e `platform.system()`. Nenhum caminho, nenhum valor de ambiente, nenhum conteúdo de arquivo, nenhum nome de projeto, nenhum usuário ou identificador de máquina.

## Desligue

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`disable` grava `{"enabled": false}` em `~/.nexy/telemetry.json`; `enable` remove a escolha. A variável de ambiente vence a escolha salva:

```bash
NEXY_TELEMETRY_DISABLED=1 nx build
```

`1`, `true` e `yes` desabilitam a telemetria. Um comando desabilitado não grava nenhum evento e não envia nenhum.

## Veja um evento antes de ser escrito

```bash
NEXY_TELEMETRY_DEBUG=1 nx build
```

Debug imprime `[telemetry] {...}` em stderr e não grava nada. Nenhum arquivo de evento é criado.

## Envie eventos para seu próprio colecionador

Nada sai da máquina por padrão. Defina um URL http(s) explícito para postar também cada evento:

```bash
NEXY_TELEMETRY_ENDPOINT=https://example.com/nexy-events nx build
```

Apenas `http://` e `https://` são aceitos; qualquer outro valor é ignorado. O evento é gravado primeiro no arquivo local e depois postado como JSON a partir de um thread daemon em segundo plano com um tempo limite de 2 segundos. Uma falha de rede nunca falha no comando. Use o modo de depuração para testar um endpoint sem escrever ou enviar nada.

## Próximas etapas

- [CLI](../reference/cli.md): cada comando
- [Configuração](../reference/config.md): a opção `usePoweredByHeader` e todos os outros campos
