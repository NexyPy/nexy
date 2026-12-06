# How do I add a sitemap.xml and robots.txt to a Nexy site?

Set `useSiteUrl` in `nexyconfig.py`: Nexy then serves `/sitemap.xml`, which lists every static page
of the project, and a `/robots.txt` that points search engines to it.

## Turn it on with `useSiteUrl`

`useSiteUrl` is the public origin of the site, the one search engines see:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useSiteUrl = "https://example.com"
```

`nx dev` and `nx start` then answer both files. Without `useSiteUrl` neither exists, so a project
never publishes the URL of its dev server by mistake.

## What the sitemap lists

The sitemap gives each page as an absolute URL on `useSiteUrl`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://sitemaps.org"><url><loc>https://example.com</loc></url><url><loc>https://example.com</loc></url></urlset>
```

A route is listed when it answers HTML to a `GET` on a fixed path:

<!-- router:fbr,custom -->
- a page (`.nexy`, `.md`, `.mdx`, `.tsx`, `.jsx`, `.vue`, `.svelte`) is listed;
- a dynamic page, such as `src/routes/blog/[slug].nexy`, is listed when it defines `static_params()`
  (see below), and left out otherwise: Nexy cannot know its values;
- a Python route handler answers JSON, so it is left out.
<!-- /router -->

<!-- router:modular -->
- a controller route that answers HTML, with `@UseResponse(response_class=HTMLResponse)`, is listed;
- a route with a path parameter, such as `/users/{id}`, is left out: Nexy cannot know its values, so
  [write your own sitemap](#write-your-own-instead);
- a route that answers JSON is left out.
<!-- /router -->

A route hidden from the API schema (`include_in_schema=False`) is left out too.

## List the pages of a dynamic route with static_params

A dynamic page has no fixed path, so the sitemap needs its values. Define `static_params()` in the
frontmatter of the page and return one dict per page, with one key per parameter:

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/[slug].nexy"
---
slug: prop[str]


def static_params():
    return [{"slug": "hello"}, {"slug": "second-post"}]
---
<h1>{{ slug }}</h1>
```

The sitemap then lists one URL per dict:

```xml
<url><loc>https://example.com</loc></url><url><loc>https://example.com</loc></url>
```

- `static_params()` can be `async`, to read the values from a database or an API.
- Each value is URL-encoded. A catch-all page, such as `[...path].nexy`, keeps the `/` of its value.
- If the function raises, or a dict lacks a parameter, the page is left out. Nexy prints one warning
  in the terminal and the sitemap still answers.
- Nexy moves the function to the top of the generated module. It sees the imports of the frontmatter
  and the names defined at module level, not the other variables of the frontmatter.
<!-- /router -->

<!-- router:modular -->
`static_params()` belongs to the pages of `src/routes`. A controller route with a path parameter is
not covered: [write your own sitemap](#write-your-own-instead) to list its URLs.
<!-- /router -->

## The `robots.txt` it serves

```text
User-agent: *
Allow: /

Sitemap: https://example.com
```

## Write your own instead

Your own file always wins, and Nexy never overwrites it:

- `public/robots.txt` or `public/sitemap.xml` is served as it is, the way every file of `public/` is;
- a dotted route file at `/robots.txt` or `/sitemap.xml` keeps its path and overrides the generated
  route, while staying out of `/sitemap.xml` itself:

```python filename="src/routes/robots.txt.py"
from fastapi.responses import PlainTextResponse


async def GET():
    return PlainTextResponse("User-agent: *\nDisallow: /admin\n")
```

- Well-known paths under `src/routes/.well-known/` (such as
  `src/routes/.well-known/security.txt.py` → `/.well-known/security.txt`) are discovered and served
  just like any other dotted route.

Write your own sitemap for the pages `static_params()` cannot list, such as a controller route with
a path parameter.

## Next steps

- [Page metadata](../routing/fbr/pages/metadata.md): the title and description search engines show
- [Config](../reference/config.md): every setting of `nexyconfig.py`
- [Deploy](../deployment/README.md): serve the project in production
