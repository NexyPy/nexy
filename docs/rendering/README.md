# Rendering

Rendering answers one question: **who produces the HTML, and when**. Nexy has four answers and one
default.

**Not sure? Keep SSR.** Change a page only when you can name the reason: content that rarely changes
(ISR), one widget that needs the browser (island), or app-like navigation (CSR).

<!-- router:modular -->
> [!NOTE]
> The modular router renders every view on the server, with islands where a view holds them. ISR and
> CSR are modes of file pages: they need the file-based router.
<!-- /router -->

## How it works

```diagram filename="Who produces the HTML, and when"
SSR       request ──► server renders ────────────────► HTML ──► browser
ISR       request ──► cached HTML? ──► browser, regenerated in the background
CSR       request ──► document rendered by the server ──► browser takes over navigation
Islands   request ──► server renders the page ──► one widget hydrates on demand
```

## The four modes

| | SSR | ISR | CSR | Islands |
|---|---|---|---|---|
| Data is read | on every request | on each regeneration | in the browser | on every request |
| The HTML comes from | the server | the server, then a cache | the server for the first document, the browser afterwards | the server |
| JavaScript | only for islands | only for islands | the framework bundle | only the island |
| Hydration | none | none | the whole document | the island |
| Cache | none | per URL, in memory | none | none |
| Decided by | default | `revalidate = N` in the page | `useCSR = True` or a route marker | `directive` on the component |
| Grain | page | page | project or marked route | component |

## Rendering lifecycle

Two facts explain most surprises.

1. **A project has one default mode.** `useCSR` chooses between server mode (SSR, ISR, islands,
   `.nexy`, `.md`, `.mdx` routes) and client mode (framework routes and a client router). Server mode
   can still opt one route into CSR: see [server mode and client mode](../routing/fbr/modes.md).
2. **Inside server mode, the mode is per page.** One page can be cached with `revalidate`, another
   can hold an island, a third can opt into CSR.

Client mode still sends a real document: Nexy renders it in Node for the first response, then the
browser takes over navigation. A CSR page is not a blank page waiting for a bundle.

<!-- router:fbr -->
## One CSR route in a server project

A server project can hand one route group to the browser while its other pages stay server-rendered.
Mark the page, keep `useCSR = False`, and Nexy boots the client router on that route only.

For a `.nexy` page:

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

For a framework route:

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

The first HTML of a marked route is real content, not an empty document. In server mode a framework
layout in the route group owns the document, while the root `layout.nexy` still owns every unmarked
server page. Nexy writes one client entry for each marked route group and keeps Actions, links and
`useBasePath` consistent across the boundary.
<!-- /router -->

## When to use

- **Content, marketing, documentation**: SSR, plus ISR when the content changes rarely.
- **A mostly static page with one interactive widget**: SSR with an island.
- **Dashboards, editors, app-like navigation**: CSR.
- **A page read constantly and changed rarely**: ISR.

## Configuration

| Mode | Where |
|---|---|
| SSR | nowhere: it is the default |
| ISR | `revalidate = 60` in the frontmatter of a `.nexy` page |
| CSR | `useCSR = True` in `nexyconfig.py` with `useFF` set, or `csr = True` / `// @nexy csr` on one route in a server project |
| Islands | `directive="client:visible"` on the component tag |

## Example

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/index.nexy"
---
revalidate = 60
---
<h1>Rendered at most once per minute</h1>
```

The same page without the frontmatter line is SSR.
<!-- /router -->

<!-- router:modular -->
```nexy filename="src/apps/sales_view.nexy"
---
from "@/components/Chart.tsx" import Chart
---
<h1>Rendered on every request</h1>
<Chart directive="client:visible" />
```

The view is SSR, and the chart is an island that hydrates when it scrolls into view.
<!-- /router -->

## Limitations

- **There is no SSG mode.** Nexy prerenders HTML at build time (component HTML, client documents),
  but always reads it back through the server: no export command, no standalone folder to host
  statically. For frozen content, use ISR with a long window.
- **ISR is not a CDN.** The cache lives in the process that renders the page; several workers keep
  several caches. See [ISR](isr.md).
- **CSR is the project default, with a route-level exception.** In server mode a route can opt into
  CSR with `csr = True` or `@nexy csr`; the rest of the project stays server-rendered. See
  [server mode and client mode](../routing/fbr/modes.md).
- **Islands hydrate the island, not the page.** A page whose islands all depend on each other is a
  CSR page in disguise.

## Next steps

- [SSR](ssr.md): the default
- [ISR](isr.md): cache a page per URL
- [CSR](csr.md): hand navigation to the browser
- [Islands](islands.md): hydrate one widget
- [Performance](../deployment/performance.md)
