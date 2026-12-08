# 动态路线

写在方括号中的路径段匹配任何值并将其传递给页面或处理程序。

## 动态细分

`blog/[slug].nexy` 服务 `/blog/{slug}`。在页面中，将段声明为属性；在 Python 处理程序中，将其作为参数。

```nexy filename="src/routes/blog/[slug].nexy"
---
slug: prop[str]
---
<h1>{{ slug }}</h1>
```

```python filename="src/routes/api/users/[id].py"
async def GET(id: int):
    return {"id": id}
```

## 类型化段

注释决定类型。

| 其中 | 转换 |
|---|---|
| `.py` 处理程序 | 任何 FastAPI 类型注释 (`int`、`UUID`、`Enum`...) |
| `.nexy` 页 |`int` 和 `float` 被转换；其他一切都保持字符串 |

与注释不匹配的值是 **notfound**: `/api/users/abc` answers `404`，因为动态路由捕获任何 URL，而无法转换的 URL 根本不存在。请参阅[验证和错误](../handlers/validation-and-errors.md)。

## 包罗万象的细分市场

`docs/[...path].nexy` 服务 `/docs/{path:path}`。其余的段作为一串到达，包括斜线。

```nexy filename="src/routes/docs/[...路径].nexy"
---
path: prop[str]
---
<pre>{{ path }}</pre>
```

`/docs/a/b/c` 给出 `path == "a/b/c"`。

## 可选的 catch-all 路由段

`docs/[[...path]].nexy` 在服务器上提供 `/docs/{path:path}`，就像 `[...path]` 一样。两种形式具有相同的服务器端匹配行为。

```nexy filename="src/routes/docs/[[...path]].nexy"
---
path: prop[str]
---
<pre>{{ path }}</pre>
```

对于这两种形式，在服务器上：

- `/docs` 重定向到 `/docs/`，状态为 `307`。
- `/docs/` 给出 `path == ""`。
- `/docs/a/b/c` 给出 `path == "a/b/c"`。

区别在于客户端路由匹配：`[[...path]]` 匹配零个或多个剩余 URL 段，而 `[...path]` 需要至少一个。

当客户端导航需要匹配父 URL 和嵌套 URL 时，请使用可选的 catch-all。请参阅[链接和导航](../navigation/linking-and-navigating.md)。

## 路由组

括号中的目录用于组织文件，但不会出现在 URL 中。它仍然参与[继承](../inheritance.md)：它的 `layout.*` 和 `dependencies.py` 适用于内部的内容。

```text
src/routes/
├─ (marketing)/
│  ├─ layout.nexy        applies to the pages in the group
│  ├─ pricing.nexy       /pricing
│  └─ about.nexy         /about
└─ (app)/
   └─ dashboard.nexy     /dashboard
```

使用组为不同的部分提供不同的布局，而无需更改其 URL。

## 优先级

静态路由胜过动态路由，动态路由胜过包罗万象：`/blog/new` 在 `blog/[slug].nexy` 之前匹配 `blog/new.nexy`。

## 每个 URL 一个文件

解析为同一 URL 的两个文件都会注册。不要将 `blog.nexy` 放在 `blog/index.nexy` 旁边，或将 `index.nexy` 和 `index.py` 混合使用同一路径。

## 后续步骤

- [页数](README.md)
- [错误页面](../errors/README.md)
- [文件约定](../../../reference/file-conventions.md)
