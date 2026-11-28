# Server mode and client mode

A Nexy project is either **server-rendered** or **client-routed**, like a Next.js project is either
pages rendered on the server or a client app. `useCSR` in `nexyconfig.py` chooses. Server mode can
also opt individual routes into client navigation.

## Server mode (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- Pages are `.nexy`, `.md` or `.mdx` files under `src/routes/`.
- The root `layout.nexy` owns `<!DOCTYPE html>`, `<html>`, `<head>` and `<body>`.
- Client components (React, Vue, Svelte, Solid or Preact) are allowed as **islands**: you import one
  from a `.nexy` page and it hydrates in the browser. See [Islands](../../rendering/islands.md).
- A client component is never a route unless it carries the `@nexy csr` marker. Keep unmarked
  components in `src/components/`.
- One client framework at a time.

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## Client mode (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- Pages are the files of your client framework: `.tsx` for React, `.vue`, `.svelte`.
- `.md` and `.mdx` files stay valid routes: Nexy renders them on the server inside the client
  layout, and the client router takes over navigation from there.
- The root layout of any framework (`layout.tsx`, `layout.vue`, `layout.svelte`) owns `<!DOCTYPE html>`, `<html>`, `<head>` and `<body>`, like the
  root layout of the Next.js App Router. Nexy renders it in Node for the first response and the
  framework hydrates the whole document. See [layout.tsx](../../views/react/differences.md).
- `.py` files are API handlers served by FastAPI, next to the client routes.
- There is no `.nexy` file at all, and no `layout.nexy`.
- Navigation between pages happens in the browser.

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## One CSR route in a server project

Yes, a server-mode project can hand one route group to the client router while every other page stays
server-rendered. Keep `useCSR = False` and mark the route.

In a `.nexy` page, put `csr = True` in the frontmatter:

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

In a framework route, add `// @nexy csr` as the first line:

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

The root `layout.nexy` still owns the document for server pages. A marked framework route can use a
framework layout in its own directory as its document owner:

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

Nexy publishes the route mode in `meta.json` and the route table. The browser boots the client router
only on marked routes. Nexy writes one client entry per CSR route group, so a server page keeps its
own HTML and a CSR page hydrates in place. Links, Actions and `useBasePath` keep the same public URLs
on both sides.

The impossible-file checks still apply: an unmarked client file under `src/routes/` is rejected, a
fully client project rejects every `.nexy` route, and a `.nexy` page cannot share a directory with a
marked CSR route. Move unmarked components to `src/components/`.

## What is rejected

Nexy checks the project before `nx dev`, `nx start` and `nx build` and stops with the list of files:

| Mode | Rejected | Message |
|---|---|---|
| server | unmarked `.tsx`, `.jsx`, `.vue` or `.svelte` under `src/routes/` | mark the route with `@nexy csr`, move the component to `src/components/`, or set `useCSR = True` |
| server | a `.nexy` page in the same directory as a marked CSR route | move the `.nexy` page or write the route as a `.nexy` page |
| client | any `.nexy` file under `src/routes/` | write them as framework components, or set `useCSR = False` |
| both | more than one frontend framework in `useFF` | `useFF must configure exactly one frontend framework` |
| client | `useRouter` (modular router) | `useCSR requires file-based routing` |
| client | no `useFF` | `useCSR requires a client framework` |

Files and folders starting with `_` or `.` are ignored by this check.

## Which one

- **Content, marketing, docs, SEO-first sites**: server mode with islands.
- **Dashboards and apps with rich client navigation**: client mode.
- **A content site with one app-like section**: server mode with one marked CSR route group.
- **A Python API with a client app on top**: client mode, with `.py` handlers next to the pages.

## Next steps

- [Layouts](layouts/README.md)
- [Rendering](../../rendering/README.md)
- [Config](../../reference/config.md)
