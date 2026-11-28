# 服务器模式和客户端模式

Nexy 项目是 **服务器渲染** 或 **客户端路由**，就像 Next.js 项目是在服务器或客户端应用程序上渲染的页面。 `nexyconfig.py` 中的 `useCSR` 选择。服务器模式还可以选择单独的路线进入客户端导航。

## 服务器模式（`useCSR = False`）

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- 页面是 `src/routes/` 下的 `.nexy`、`.md` 或 `.mdx` 文件。
- 根 `layout.nexy` 拥有 `<!DOCTYPE html>`、`<html>`、`<head>` 和 `<body>`。
- 客户端组件（React、Vue、Svelte、Solid 或 Preact 允许作为 **岛屿**：您从 `.nexy` 页面导入一个，它会在浏览器中水合。参见[岛屿](../../rendering/islands.md)。
- 客户端组件永远不是路由，除非它带有 `@nexy csr` 标记。将未标记的组件保留在 `src/components/`中。
- 一次一个客户端框架。

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## 客户端模式（`useCSR = True`）

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- 页面是客户端框架的文件：`.tsx` for React、`.vue`、`.svelte`。
- `.md` 和 `.mdx` 文件保留有效的路由：Nexy 将它们呈现在客户端布局内的服务器上，并且客户端路由器从那里接管导航。
- 任何框架（`layout.tsx`、`layout.vue`、`layout.svelte`）的根布局都拥有 `<!DOCTYPE html>`、`<html>`、`<head>` 和 `<body>`，就像 Next.js App Router 的根布局一样。 Nexy 在 Node 中渲染它作为第一个响应，并且框架水合整个文档。请参阅 [layout.tsx](../../views/react/differences.md)。
- `.py` 文件是由 FastAPI 提供的 API 处理程序，位于客户端路由旁边。
- 根本没有 `.nexy` 文件，也没有 `layout.nexy`。
- 页面之间的导航发生在浏览器中。

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## 服务器项目中的一条 CSR 路线

是的，服务器模式项目可以将一个路由组交给客户端路由器，而其他每个页面仍保持服务器渲染。保留 `useCSR = False` 并标记路线。

在 `.nexy` 页面中，将 `csr = True` 放在 frontmatter 中：

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

在框架路由中，添加 `// @nexy csr` 作为第一行：

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

根 `layout.nexy` 仍然拥有服务器页面的文档。标记的框架路由可以使用其自己目录中的框架布局作为其文档所有者：

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

Nexy 在 `meta.json` 中发布路由模式和路由表。浏览器仅在标记的路由上启动客户端路由器。 Nexy 为每个 CSR 路由组写入一个客户端条目，因此服务器页面保留其自己的 HTML，并且 CSR 页面保持在适当的位置。链接、操作和 `useBasePath` 在两侧保留相同的公共 URL。

不可能的文件检查仍然适用：拒绝 `src/routes/` 下未标记的客户端文件，完全客户端项目拒绝每个 `.nexy` 路由，并且 `.nexy` 页面无法与标记的 CSR 路由共享目录。将未标记的组件移至 `src/components/`。

## 什么被拒绝

Nexy 在 `nx dev`、`nx start` 和 `nx build` 之前检查项目并停止并显示文件列表：

| 模式 | 被拒绝 | 留言 |
|---|---|---|
| 服务器 | `src/routes/` 下未标记的 `.tsx`、`.jsx`、`.vue` 或 `.svelte` | 用 `@nexy csr`标记路线，将元件移动到 `src/components/`，或设置 `useCSR = True` |
| 服务器 | 与标记的 CSR 路由位于同一目录中的 `.nexy` 页面 | 移动 `.nexy` 页或将路线写入 `.nexy` 页 |
| 客户 | `src/routes/` 下的任何 `.nexy` 文件 | 将它们编写为框架组件，或设置 `useCSR = False` |
| 两者 | `useFF` 中不止一个前端框架 | `useFF must configure exactly one frontend framework` |
| 客户 | `useRouter`（模块化路由器） | `useCSR requires file-based routing` |
| 客户 | 没有 `useFF` | `useCSR requires a client framework` |

此检查将忽略以 `_` 或 `.` 开头的文件和文件夹。

## 哪一个

- **内容、营销、文档、SEO 优先网站**：带有岛屿的服务器模式。
- **具有丰富客户端导航的仪表板和应用程序**：客户端模式。
- **具有一个类似应用程序部分的内容站点**：具有一个标记的 CSR 路由组的服务器模式。
- **顶部有客户端应用程序的 Python API**：客户端模式，页面旁边有 `.py` 处理程序。

## 后续步骤

- [布局](layouts/README.md)
- [渲染](../../rendering/README.md)
- [配置](../../reference/config.md)
