# 渲染

渲染回答了一个问题：**谁生成 HTML，以及何时生成**。 Nexy 有四个答案和一个默认答案。

**没有把握？保留 SSR。** 仅当您能说出原因时才更改页面：很少更改的内容 (ISR)、需要浏览器的一个小部件（孤岛）或类似应用程序的导航 (CSR)。

<!-- router:modular -->
> [!NOTE]
> 模块化路由器渲染服务器上的每个视图，并在视图中包含它们的岛屿。 ISR和CSR是文件页面的模式：它们需要基于文件的路由器。
<!-- /router -->

## 它是如何运作的

```diagram filename="谁生成 HTML 以及何时生成"
SSR       request ──► server renders ────────────────► HTML ──► browser
ISR       request ──► cached HTML? ──► browser, regenerated in the background
CSR       request ──► document rendered by the server ──► browser takes over navigation
Islands   request ──► server renders the page ──► one widget hydrates on demand
```

## 四种模式

| | 固态继电器 | 情报监视与侦察 | 企业社会责任 | 岛屿 |
|---|---|---|---|---|
| 数据已读取 | 根据每个要求 | 每次再生时 | 在浏览器中 | 根据每个要求 |
| HTML 来自 | 服务器 | 服务器，然后是缓存 | 第一个文档的服务器，然后是浏览器 | 服务器 |
| JavaScript | 仅适用于岛屿 | 仅适用于岛屿 | 框架包 | 只有岛屿 |
| 保湿 | 无 | 无 | 整个文件 | 岛屿 |
| 缓存 | 无 | 每个 URL，在内存中 | 无 | 无 |
| 决定于 | 默认 | 页面中的 `revalidate = N` | `useCSR = True` 或路线标记 | 组件上的 `directive` |
| 谷物 | 页面 | 页面 | 项目或标记路线 | 组件 |

## 渲染生命周期

有两个事实可以解释最令人惊讶的事情。

1. **项目有一种默认模式。** `useCSR` 在服务器模式（SSR、ISR、岛屿、`.nexy`、`.md`、`.mdx` 路由）和客户端模式（框架路由和客户端路由器）之间进行选择。服务器模式仍然可以选择一种途径进入 CSR：请参阅[服务器模式和客户端模式](../routing/fbr/modes.md)。
2. **在服务器模式中，该模式是每页。** 一个页面可以使用 `revalidate` 进行缓存，另一个可以容纳一个岛，第三个可以选择加入 CSR。

客户端模式仍然发送真实的文档：Nexy 在 Node 中呈现它作为第一个响应，然后浏览器接管导航。 CSR 页面不是等待捆绑的空白页面。

<!-- router:fbr -->
## 服务器项目中的一条 CSR 路线

服务器项目可以将一个路由组交给浏览器，而其他页面则保持服务器渲染。标记页面，保留 `useCSR = False`，Nexy 仅在该路由上启动客户端路由器。

对于 `.nexy` 页面：

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

对于框架路线：

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

标记路线的第一个 HTML 是真实内容，而不是空文档。在服务器模式下，路由组中的框架布局拥有该文档，而根 `layout.nexy` 仍然拥有每个未标记的服务器页面。 Nexy 为每个标记的路由组写入一个客户端条目，并保持操作、链接和 `useBasePath` 跨边界一致。
<!-- /router -->

## 何时使用

- **内容、营销、文档**：SSR，当内容很少更改时加上 ISR。
- **带有一个交互式小部件的大部分静态页面**：带有岛屿的 SSR。
- **仪表板、编辑器、类似应用程序的导航**：CSR。
- **不断读取且很少更改的页面**：ISR。

## 配置

| 模式 | 哪里 |
|---|---|
| 固态继电器 | 无处：这是默认值 |
| 情报监视与侦察 | `revalidate = 60` 位于 `.nexy` 页面的首页 |
| 企业社会责任 | 设置了 `useFF` 的 `nexyconfig.py` 中的 `useCSR = True`，或服务器项目中一条路由上的 `csr = True` / `// @nexy csr` |
| 岛屿 | 组件标签上的 `directive="client:visible"` |

## 示例

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/index.nexy"
---
revalidate = 60
---
<h1>Rendered at most once per minute</h1>
```

没有 frontmatter 行的同一页面是 SSR。
<!-- /router -->

<!-- router:modular -->
```nexy filename="src/apps/sales_view.nexy"
---
from "@/components/Chart.tsx" import Chart
---
<h1>Rendered on every request</h1>
<Chart directive="client:visible" />
```

视图是 SSR，图表是一个滚动到视图中时会水合的岛屿。
<!-- /router -->

## 局限性

- **没有 SSG 模式。** Nexy 在构建时预渲染 HTML（组件 HTML、客户端文档），但始终通过服务器读回：没有导出命令，没有静态托管的独立文件夹。对于冻结的内容，请使用具有长窗口的 ISR。
- **ISR 不是 CDN。** 缓存存在于呈现页面的进程中；几个工作人员保留多个缓存。参见[ISR](isr.md)。
- **CSR 是项目默认值，但路由级别例外。** 在服务器模式下，路由可以使用 `csr = True` 或 `@nexy csr` 选择加入 CSR；项目的其余部分保持服务器渲染。请参阅[服务器模式和客户端模式](../routing/fbr/modes.md)。
- **岛屿为岛屿提供水分，而不是页面。** 岛屿相互依赖的页面是变相的 CSR 页面。

## 后续步骤

- [SSR](ssr.md)：默认值
- [ISR](isr.md)：为每个 URL 缓存一个页面
- [CSR](csr.md)：手动导航到浏览器
- [岛屿](islands.md)：水合一个小部件
- [性能](../deployment/performance.md)
