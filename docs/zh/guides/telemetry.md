# Nexy 遥测收集什么？如何将其关闭？

Nexy 在 `~/.nexy/telemetry.jsonl` 中记录每个 CLI 命令名称、版本和操作系统；运行 `nx telemetry disable` 或设置 `NEXY_TELEMETRY_DISABLED=1` 来停止它。

## 记录了什么

每个 CLI 命令一行，除了 `nx telemetry` 本身：

```json
{"command": "build", "event": "command", "os": "Linux", "version": "2.2.0"}
```

命令名称、框架版本和 `platform.system()`。没有路径，没有环境值，没有文件内容，没有项目名称，没有用户或机器标识符。

## 将其关闭

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`disable` 将 `{"enabled": false}` 写入 `~/.nexy/telemetry.json`； `enable` 删除该选择。环境变量胜过保存的选择：

```bash
NEXY_TELEMETRY_DISABLED=1 nx build
```

`1`、`true` 和 `yes` 均禁用遥测。禁用的命令不会写入任何事件，也不会发送任何事件。

## 在写入之前查看事件

```bash
NEXY_TELEMETRY_DEBUG=1 nx build
```

调试将 `[telemetry] {...}` 打印到 stderr 并且不写入任何内容。未创建事件文件。

## 将事件发送到您自己的收集器

默认情况下，没有任何东西离开机器。设置显式的 http(s) URL 来发布每个事件：

```bash
NEXY_TELEMETRY_ENDPOINT=https://example.com/nexy-events nx build
```

仅接受 `http://` 和 `https://`；任何其他值都将被忽略。该事件首先写入本地文件，然后从后台守护线程以 JSON 形式发布，超时时间为 2 秒。网络故障永远不会导致命令失败。使用调试模式来测试端点，而无需写入或发送任何内容。

## 后续步骤

- [CLI](../reference/cli.md)：每个命令
- [配置](../reference/config.md)：`usePoweredByHeader` 选项和所有其他字段
