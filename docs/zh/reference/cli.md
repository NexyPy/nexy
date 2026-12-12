# 命令行界面

二进制文件是 `nx`（也安装为 `nexy`）。 `uvx nexy new` 创建一个项目（`uvx` 附带 uv）。在项目的虚拟环境中运行所有其他命令，或通过 `uv run`，例如 `uv run nexy dev`：这是您自己的包所在的位置。

## 命令

| 命令 | 别名 | 它的作用 |
|---|---|---|
| `nx dev` | `nx d` | 开发服务器：更改时编译，Vite，HMR |
| `nx start` | `nx s` | 生产服务器上的编译输出 |
| `nx build` | `nx b` | 生产构建 |
| `nx new` | `nx n` | 搭建一个项目 |
| `nx init` | `nx i` | 将 Nexy 添加到现有项目 |
| `nx add` | - | 添加 UI 组件、注册表模块（例如 `@acme/auth`）、URL 或平台（例如 `vercel`） |
| `nx publish` | - | 验证模块并向注册表发布一个版本 |
| `nx migrate` | `nx m` | 使用 Alembic 或 Aerich 创建或应用数据库迁移 |
| `nx check` | `nx c` | 类型检查：mypy on Python, `tsc` on TypeScript |
| `nx format` | `nx f` | 格式 Python（ruff）、JS/TS（更漂亮）、`.nexy` 文件 |
| `nx test` | - | 运行 pytest； `--client` 添加 vitest |
| `nx routes` | - | 列出应用程序路由、HTTP 方法、路径和源文件 |
| `nx stats` | - | 显示 Nexy 的公开 PyPI 下载量和 GitHub 数据 |
| `nx telemetry` | - | 显示、禁用或启用匿名 CLI 事件（`status`、`disable`、`enable`） |
| `nx skills` | - | 添加或刷新编码代理的技能 `AGENTS.md` 和 `CLAUDE.md` |

## `nx routes`

在表中列出应用程序的路由、它们的 HTTP 方法、路径和源文件。路线按路径排序。框架的 favicon 路径被排除在外。

在项目环境中运行它：

```bash
nx routes
```

如果没有找到应用程序路径，则打印 `No routes found.`。

## `nx stats`

```bash
nx stats
nx stats --refresh
nx stats --json
```

打印两组公众人物，每组都有获取的时间。第一个来自 [PyPI Stats](https://pypistats.org/packages/nexy)：`nexy` 软件包最近一天、一周、一个月和 180 天的下载量，不包括镜像。第二个来自 GitHub API：`NexyPy/nexy` 的星号、分叉、开放问题和拉取请求。这些请求不包含任何凭据，也不包含任何与您的项目相关的信息，并且会在 3 秒后超时。

这些数字在 `~/.nexy/stats.json` 中缓存一小时，因此重复调用不会再次访问公共 API（GitHub 允许每小时 60 个请求，无需令牌）。当无法访问某个源时，该命令会打印其最后缓存的数字以及原因，或者用一行简单的行说明该源不可用，并且仍然打印另一个源。仅当没有源包含任何数字（甚至没有缓存的数字）时，它才会以代码 1 退出。

这两个来源都没有发布每个国家/地区的下载量，并且该命令不会猜测它们。每个版本的下载需要经过身份验证的来源：请参阅 [ClickPy 仪表板 ](https://clickpy.clickhouse.com/dashboard/nexy)。 `nx stats` 不是 [遥测](../guides/telemetry.md)：它只读取公共下载和存储库计数。

## `nx telemetry`

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`status` 打印 `enabled` 或 `disabled`。 `disable` 和 `enable` 保留 `~/.nexy/telemetry.json`中的选择。有关记录的内容以及如何使用环境变量选择退出，请参阅[遥测](../guides/telemetry.md)。

## `nx add` 带有模块

命名空间参数（例如 `@acme/auth` 或 `@acme/auth@1.2.0`）从模块注册表安装版本而不是 UI 组件。它检查校验和和兼容性，仅写入模块声明的文件，安装其依赖项并应用其配置挂钩。安装记录在 `.nexy/modules.json`中。迁移仅使用 `--migrate` 运行。有关升级、引脚和信任设置，请参阅[安装模块](../guides/install-modules.md)。

## `nx publish`

使用有效的 `nx.toml`、注册表令牌和每个声明的文件从模块目录运行 `nx publish`。该命令归档 `nx.toml` 和声明的文件，将它们发布到注册表，并打印版本的名称、版本和 SHA-256 校验和。名称和版本对不能发布两次。令牌是从 `NEXY_REGISTRY_TOKEN` 或 `~/.config/nexy/registry-token` 读取的，并且永远不会打印。有关清单、试运行和注册表选项，请参阅[发布模块](../guides/publish-modules.md)。

## 旗帜

| 命令 | 旗帜 | 默认 |
|---|---|---|
| `dev`，`start` | `--port` | `usePort`，`3000` |
| `dev`，`start` | `--host` | `useHost`，`0.0.0.0` |
| `dev`，`start` | `--open`，`-o` | off - 服务器应答后在本地地址上打开浏览器 |
| `build` | `--check` | off - 构建后运行 ruff 和 mypy |
| `format` | `--check` | off - 报告而不是重写 |
| `test` | `--client` | off - 还运行 vitest 而不是单独运行 pytest |
| `test` | `--no-server` | on - 当您只想进行客户端测试时跳过 pytest |
| `new` | `--template`，`-t` | none - 克隆注册模板而不提示 |
| `new` | `--no-agents` | 特工 - 跳过 `AGENTS.md` 和特工技能 |
| `add` | `--ui`，`--url` | off - 当注册表名称或 URL 不明确时强制使用该名称或 URL |
| `add` | `--all`，`-a` | off - 添加注册表的每个组件 |
| `add` | `--sha256` | none - 远程组件的预期摘要；不匹配中止 |
| `add` | `--migrate` | off - 运行注册表模块声明的迁移 |
| `publish` | `--dry-run` | off：验证并存档而不上传 |
| `publish` | `--registry` | `https://registry.nexypy.dev`：要发布到的注册表 |
| `stats` | `--refresh` | off：忽略一小时缓存并再次获取数据 |
| `stats` | `--json` | off：将数字打印为一个 JSON 对象 |
| `migrate` | `--init` | off - 写入 Alembic 或 Aerich 设置 |
| `migrate` | `--upgrade`，`-u` | off - 应用迁移而不是编写新迁移 |
| `migrate` | `--message`，`-m` | 空 - 新修订的名称 |

## 输出

长步骤（安装包、编译、捆绑）会显示一个旋转器，其中包含经过的时间和命令打印的最后一行，然后留下一行，如 uv 所做的那样：`Synced .venv with uv in 1.4s`。一组步骤（`nx new` 的安装）还显示进度条和已完成步骤的数量 `2/5`。失败的步骤是 `error:` 行及其原因 `cause: exit 1 after 2.1s`，后跟命令输出的最后几行，而不是隐藏它。需要注意的内容是 `warning: ...`，以及接下来要做什么 `hint: ...`。开发日志对于请求读取 `GET » /about 200 in 12ms`，对于 Vite 读取 `vite » ...`。

## `nx dev` 运行时出错

保存损坏的文件永远不会停止服务器。报告带有语法错误的 `.py` 文件及其文件和行，并且服务器将继续提供最后一个工作版本，直到您修复它：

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

当应用程序加载时解析但失败的文件（缺少导入、模块级别的错误）会以相同的方式报告，并且 `nx dev` 等待您的下一次保存；在应用程序再次加载之前不会提供任何服务。当服务器重新加载时，有效的保存读取 `nexy » update <file>`。 `src/routes` 之外的 Markdown 文件（例如 `README.md`）不是页面，不会触发任何内容。 `nx start` 更严格：如果无法加载路由文件或 `nx build` 尚未构建项目，它会以代码 1 退出，并且不启动任何内容。

## `nx new` 的问题

`nx new` 按此顺序询问：基于文件的路由器、项目类型（Web 或 API）、客户端路由、客户端框架、如何设置应用程序样式、导入别名、ORM、数据库和数据库 URL。每个选项都有一个简短的描述，并且当前选项会突出显示。不适用的问题将被跳过（API 项目没有框架或样式；选择 **无数据库**，因为 ORM 会跳过数据库和 URL）。使用箭头键（或 `j`/`k`或数字）移动，使用 `enter`确认，使用左箭头键或 `esc`返回上一题，使用 `ctrl+c`退出。

| 问题 | 选择 |
|---|---|
| 导入别名 | `@`（`@/components/...` 指向 `src/`），或其他前缀，例如 `~` 或 `#app` |
| 风格 | Tailwind CSS、UnoCSS、Vanilla CSS、其他（无 CSS 工具，与 Vanilla 相同的普通样式表） |
| ORM | SQLModel，SQLAlchemy，Tortoise-ORM，无数据库 |
| 数据库（带有 ORM） | SQLite、PostgreSQL、Neon、MySQL / MariaDB、其他（您输入 URL） |

所选 ORM 的数据库驱动程序随其一起安装（`psycopg`、`pymysql`、`asyncpg` 或 `aiomysql`），并且 URL 写入 `.env`。

在安装软件包之前，`nx new` 检查连接。如果没有，它会跳过安装并告诉您稍后运行 `uv sync` 和包管理器的安装。使用其中之一时，它会打印延迟和下载速度，并在连接速度较慢（超过 400 毫秒或低于 100 KB/s）时发出警告。每个安装行都会命名该工具及其填充的文件夹，例如 `pnpm install node_modules` 或 `uv sync .venv`。

## `dev`、`build` 和 `start` 创建了什么

在运行之前，这三个命令会在 `src/` 及其下的每个包含 `.py` 或 `.nexy` 文件的文件夹中创建一个空的 `__init__.py`，因此诸如 `src/routes/users.py` 之类的路由在所有这些路径中都会以相同的方式导入。现有文件永远不会被触及，并且当您添加文件夹时 `nx dev` 会再次执行相同的操作。 Python 字节码转到 `__nexy__/__pycache__`，因此源旁边不会出现 `__pycache__` 文件夹。

## 语言

命令行支持英语、中文、印地语、西班牙语、葡萄牙语、法语、德语、日语、俄语、韩语、印度尼西亚语和阿拉伯语。它使用它支持的第一个：

1. `NEXY_LANG` 环境变量（`NEXY_LANG=ja nx dev`）；
2. shell 的语言环境变量（`LC_ALL`、`LC_MESSAGES`、`LANG`，然后是 `LANGUAGE`）；
3. 您的操作系统的语言。

其他任何东西都是英语，任何一种语言还没有的信息也是英语。仅翻译 `nx` 打印的内容：编译器错误、回溯及其运行的工具的输出保持原样。这些翻译尚未经过母语人士的审核：欢迎更正，作为 `nexy/modules/i18n/<language>.json` 的拉取请求。

## 建立行为

`nx build` 编译路由，然后在 `useVite` 开启时捆绑客户端。

> [!NOTE]
> 没有 `--static` 标志。静态托管是一种部署选择，而不是构建模式 - 请参阅[部署](../deployment/README.md)。

## 致力于 Nexy 本身

在这个存储库内，大门是：

```bash
python scripts/verify.py             # lint, format, typecheck, tests
python scripts/audit_dependencies.py # supply-chain audit against the lock
```

## 后续步骤

- [入门](../getting-started/quick-start.md)：第一个项目
- [测试](../guides/testing.md)：`nx test` 运行什么
- [在生产中部署](../deployment/README.md)：`build` 和 `start`
