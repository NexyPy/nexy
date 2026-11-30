# 如何将 sitemap.xml 和 robots.txt 添加到 Nexy 站点？

在 `nexyconfig.py` 中设置 `useSiteUrl`：Nexy 然后提供 `/sitemap.xml`，其中列出了项目的每个静态页面，以及将搜索引擎指向它的 `/robots.txt`。

## 使用 `useSiteUrl` 将其打开

`useSiteUrl` 是该网站的公共来源，搜索引擎会看到：

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useSiteUrl = "https://example.com"
```

`nx dev` 和 `nx start` 然后回答两个文件。如果没有 `useSiteUrl`，两者都不存在，因此项目永远不会错误地发布其开发服务器的 URL。

## 站点地图列出了哪些内容

站点地图将每个页面指定为 `useSiteUrl` 上的绝对 URL：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/</loc></url><url><loc>https://example.com/about</loc></url></urlset>
```

当它向固定路径上的 `GET` 响应 HTML 时，就会列出路由：

<!-- router:fbr,custom -->
- 列出页面（`.nexy`、`.md`、`.mdx`、`.tsx`、`.jsx`、`.vue`、`.svelte`）；
- 动态页面，例如 `src/routes/blog/[slug].nexy`，在定义 `static_params()` 时列出（见下文），否则会被忽略：Nexy 无法知道其值；
- Python 路由处理程序回答 JSON，因此它被忽略。
<!-- /router -->

<!-- router:modular -->
- 列出了一个响应 HTML 的控制器路由，带有 `@UseResponse(response_class=HTMLResponse)`；
- 带有路径参数的路由，例如 `/users/{id}`，被忽略：Nexy 无法知道其值，因此 [编写自己的站点地图 ](#write-your-own-instead)；
- 回答 JSON 的路由被省略。
<!-- /router -->

API 模式中隐藏的路由 (`include_in_schema=False`) 也被忽略。

## 使用 static_params 列出动态路由的页面

动态页面没有固定路径，因此站点地图需要其值。在页面的 frontmatter 中定义 `static_params()` 并每页返回一个字典，每个参数一个键：

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/[slug].nexy"
---
slug: prop[str]


def static_params():
    return [{"slug": "hello"}, {"slug": "second-post"}]
---
<h1>{{ slug }}</h1>
```

然后，站点地图会列出每个字典的一个 URL：

```xml
<url><loc>https://example.com/blog/hello</loc></url><url><loc>https://example.com/blog/second-post</loc></url>
```

- `static_params()` 可以是 `async`，以从数据库或 API 读取值。
- 每个值都是 URL 编码的。包罗万象的页面，例如 `[...path].nexy`，保留其值的 `/`。
- 如果函数引发，或者字典缺少参数，则该页面将被忽略。 Nexy 在终端中打印一条警告，而站点地图仍然有响应。
- Nexy 将函数移至生成模块的顶部。它看到 frontmatter 的导入和在模块级别定义的名称，而不是 frontmatter 的其他变量。
<!-- /router -->

<!-- router:modular -->
`static_params()` 属于 `src/routes` 的页面。不包括带有路径参数的控制器路由：[编写您自己的站点地图](#write-your-own-instead) 以列出其 URL。
<!-- /router -->

## 它所服务的 `robots.txt`

```text
User-agent: *
Allow: /

Sitemap: https://example.com/sitemap.xml
```

## 而是自己写一个

您自己的文件总是获胜，并且 Nexy 永远不会覆盖它：

- `public/robots.txt` 或 `public/sitemap.xml` 按原样提供，就像 `public/` 的每个文件一样；
- `/robots.txt` 或 `/sitemap.xml` 处的项目路线保持其路径。

为 `static_params()` 无法列出的页面编写自己的站点地图，例如带有路径参数的控制器路由。

## 后续步骤

- [页面元数据](../routing/fbr/pages/metadata.md)：搜索引擎显示的标题和描述
- [配置](../reference/config.md)：`nexyconfig.py` 的每个设置
- [部署](../deployment/README.md)：为生产中的项目提供服务
