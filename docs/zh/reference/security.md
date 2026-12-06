# 安全性

Nexy 如何保持自己的攻击面较小、它需要哪些版本以及如何检查项目。

## 版本楼层

Nexy 取决于 FastAPI、Starlette、Jinja2、Vite 和 React。楼层是 Nexy 允许的最低版本；每个人都回答已发布的建议。

| 套餐 | 楼层 | 为什么 |
|---|---|---|
| `starlette` | 1.3.1 | CVE-2026-48710（BadHost，已在 1.0.1 中修复）：精心设计的 `Host` 标头更改了 Starlette 报告给中间件的路径，从而绕过了 `request.url.path` 上写入的授权；被 CISA 列为利用。 CVE-2026-48817 和 CVE-2026-48818（请求调度，Windows 上的 `StaticFiles`，已在 1.1.0 中修复）、CVE-2026-54282（请求路径未验证，1.3.0）和 CVE-2026-54283（`request.form()` 限制，1.3.1）。 |
| `python-dotenv` | 1.2.2 | CVE-2026-28684，在 `.env` 文件 `nx migrate` 的阅读器中加载 |
| `fastapi` | 0.133.0 | 第一个接受固定 Starlette 的版本 |
| `jinja2` | 3.1.6 | 通过 `attr` 过滤器逃逸沙箱 (CVE-2025-27516) |
| `vite`（脚手架项目） | 6.4.5 | `server.fs.deny` 绕过（Windows备用路径上的CVE-2026-53571；GHSA-rq7h-c2jc-7f22，在6.4.4中修复；GHSA-8g5g-mxqh-grgj，6.4.4本身带来的查询绕过，在6.4.5中修复），以及在6.4.4中修复的 `launch-editor` 建议 |
| `svelte`（脚手架项目） | 5.55.7 | 通过传播属性、动态标签名称和 `bind:innerText` 提供六个服务器渲染 XSS 报告 |
| `esbuild`（脚手架项目） | 0.28.1 | 通过开发服务器读取任意文件（GHSA-g7r4-m6w7-qqqr） |
| `react`，`react-dom` | 19.2.5 | 2026 React 公告涉及 `react-server-dom-*` 软件包，Nexy 不使用该软件包；地板保持线路修补 |

`python scripts/audit_dependencies.py` 锁定后针对 OSV 检查每个楼层，在 CI 中也是如此：楼层上的新建议未通过审核。

检查您已解决的版本：

```bash
uv pip list | grep -i -E "starlette|fastapi|jinja2"
npm ls vite
```

## 规则 Nexy 遵循

- **切勿信任路径的 Host 标头。** Nexy 在其自己的中间件（目录中间件）中读取 `scope["path"]`，而不是 `request.url.path`。在你的身上做同样的事情。
- **对到达 HTML 的内容进行转义。传递给客户端组件的** Props、`Link` 属性、`Image`、`Audio` 和 `Video` 属性、目录锚点和 `HTTPException` 详细信息都是 HTML 转义的。 `.nexy` 模板自行转义 `{{ value }}`（`useAutoescape`，默认情况下打开）；切勿在来自访问者或数据库的值上写入 `| safe`。
- **开发者端点是仅环回且狭窄的。** 开发渲染端点（`/__nexy__/render`）仅接受 `src/routes/` 下具有 `.tsx` 或 `.jsx` 扩展名的文件，并且只能通过开发服务器访问，该服务器拒绝外部 `Host` 标头。
- **错误详细信息不会泄漏。** 本身失败的错误页面仅显示状态代码。
- **生产答案带有安全标头。** 除非您的代码设置了自己的标头：

  | 标头 | 值 | 它停止什么 |
  |---|---|---|
  | `X-Content-Type-Options` | `nosniff` | 上传读取为脚本 |
  | `Referrer-Policy` | `strict-origin-when-cross-origin` | 其他网站看到完整地址 |
  | `X-Frame-Options` | `SAMEORIGIN` | 另一个网站框架页面以欺骗点击 |
  | `Permissions-Policy` | `camera=(), microphone=(), geolocation=()` | 在应用程序询问 | 之前使用它们的页面
  | `Cross-Origin-Opener-Policy` | `same-origin-allow-popups` | 由另一个网站打开的页面，保留指向它的链接 |
  | `Strict-Transport-Security` | `max-age=31536000` | 首次 HTTPS 访问后的纯 HTTP；仅在 HTTPS 请求上发送 |

  不发送 `Server` 标头。结束 TLS 的代理后面的 `Strict-Transport-Security` 需要信任代理标头，或者请求看起来像 HTTP：改为在代理中设置它。在您的代理或中间件中添加 `Content-Security-Policy`：这取决于您的域。
- **崩溃显示引用，而不是错误。** 请参阅[错误页面](../routing/fbr/errors/README.md#unhandled-exceptions)。
- **Nexy 的 Python 代码中没有 `eval` 和 `shell=True`。** 外部程序使用参数列表运行。

## 使用恶意输入测试什么

每一行都是发送攻击并检查答案的测试。使用 `python -m pytest tests/unit/nexy/routers -k "hostile or body_limit or security_headers"` 运行它们。

| 什么 | 测试发送什么 | 预期答案 |
|---|---|---|
| `public/` 中的文件 | `..`、`%2e%2e`、`..%2f`、反斜杠、文件夹外的符号链接、点文件、空字节 | 该文件未送达 |
| 从另一个站点调用的操作 | 另一个站点的 `Origin`、`null`、一个相似的域、`Sec-Fetch-Site: cross-site` | `403`，并且该操作未运行 |
| 表单返回的页面 | 另一个站点的 `Referer`、`//host`、反斜杠 | 重定向到 `/` |
| 破碎的动作体 | JSON 嵌套 100 000 深，数组，截断的 JSON，无效字节 | `400` 或 `422`，绝不是 `500` |
| 身体超过极限 | 一个分块的主体，旁边还有一个小 `Content-Length` | `413` |
| 生产头 | 页面、设置自己标头的页面、通过 HTTPS 和 HTTP 的请求 | 上表 |

这些测试发现并修复了曾经是 `500` 的拒绝（`public/` 路径中的空字节、嵌套太深的操作主体）以及具有小 `Content-Length` 的分块请求可以跳过的主体限制。

## 未涵盖

Nexy 不会将 CSRF 令牌添加到不是操作的路由中：请自行检查 `Origin`。在您设置 `useRateLimit` 之前，速率限制处于关闭状态。会话使用您提供的 `secret_key`。

## 运行审核

```bash
python scripts/audit_dependencies.py        # Python dependencies against the lock
npm audit                                    # in a scaffolded project
uv run bandit -r nexy -c .bandit             # static analysis of Nexy itself
```

Nexy 自己的存储库在其检查中运行第一个和第三个。通过升高 `pyproject.toml` 或脚手架 `package.json`中的地板，然后重新生成锁来处理上方楼层的新建议。

## 安全部署

- 将 `useTrustedHost` 设置为您的域：它会拒绝任何路由之前的意外 `Host` 标头。
- 不要暴露 Vite 开发服务器：`nx dev` 将其保持在 Nexy 源后面的环回上。
- 默认情况下，`useDocs` 为 `"dev"`：API 架构由 `nx dev` 提供，不在生产环境中。将其设置为 `False` 以在开发中隐藏它。

请参阅[中间件和安全性](../guides/middleware-and-security.md)。

## 来源

- [CVE-2026-48710（BadHost）位于 Starlette](https://www.penligent.ai/hackinglabs/cve-2026-48710/)
- [Vite 咨询 GHSA-fx2h-pf6j-xcff](https://github.com/advisories/GHSA-fx2h-pf6j-xcff) 和 [GHSA-v2wj-q39q-566r](https://github.com/advisories/GHSA-v2wj-q39q-566r)
- [Jinja2 CVE-2025-27516](https://advisories.gitlab.com/pypi/jinja2/CVE-2025-27516/)
- [React 服务器软件包 CVE-2026-44907](https://www.wiz.io/vulnerability-database/cve/cve-2026-44907)

## 后续步骤

- [中间件和安全性](../guides/middleware-and-security.md)
- [部署](../deployment/README.md)
- [配置](config.md)
