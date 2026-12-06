# Performance

What `nx start` does by default, what to switch on, and how fast a project starts and answers.

## Defaults

| Concern | Default | Change it |
|---|---|---|
| Processes | one Uvicorn worker per CPU on Linux and macOS, one on Windows | `nx start` runs the app through Uvicorn |
| Compression | off | `useGZip = {"minimum_size": 1000}` in [Config](../reference/config.md), or compress at the reverse proxy |
| Static files | served with `ETag` and `Last-Modified`, no `Cache-Control` | set long-lived caching at the reverse proxy or CDN for hashed bundles |
| HTML pages | rendered per request, no cache | [ISR](../rendering/isr.md) with `revalidate = N` |
| API docs | development only | `useDocs = True` serves them in production too |
| Node at runtime | none | `nx build` pre-renders client components |

The compression switch of the table in `nexyconfig.py`, and ISR in a page:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useGZip = {"minimum_size": 1000}
```

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/index.nexy"
---
revalidate = 60
---
<h1>Rendered at most once per minute</h1>
```
<!-- /router -->

<!-- router:modular -->
ISR is a mode of file pages: a view a controller returns is rendered on each request.
<!-- /router -->

## Startup, first page and recompile

How long a project with one `.nexy` page takes, median of 5 runs, each in a new Python process:

| Measure | Median | What it covers |
|---|---|---|
| Startup | 460 ms | from a new process to an application ready to answer: imports, route scan, compile |
| First page | 554 ms | the same, plus the first request to `/` and its HTML |
| Recompile a page | 1.8 ms | compiling the page again after an edit, in a process that already runs |

Measured on an AMD Ryzen 5 4500U, Linux, 6 CPUs, Python 3.13.15. Recompiling is what `nx dev` does
for the Python side of a change; the reload below adds the watcher, the HMR message and the
browser.

Measure your own machine with the script that wrote the table:

```bash
python scripts/measure_speed.py --runs 5
```

The `Speed` workflow runs it on each push to `main` and writes the same table in the summary of the
run, on a GitHub-hosted Ubuntu runner.

### Reload after a save

How long `nx dev` takes to show an edit, from writing the file to the new text in the browser,
median of 5 edits:

| Measure | Median | What it covers |
|---|---|---|
| Reload a `.nexy` page | 98 ms | the watcher, the compile, the HMR message, then the page fetches its new body |
| Reload a `.tsx` page | 43 ms | Vite's watcher and React Fast Refresh, in a client project (`useCSR = True`) |

Measured on an Intel Core i5-10300H, Windows 11, 8 CPUs, Python 3.13.2, Node 22.23.5. Each edit is
timed in a tab that has loaded the page once. The `.nexy` reload includes the 50 ms the watcher
waits for a save to settle.

Measure your own machine with the browser suite, which needs Chromium, Node and pnpm:

```bash
python -m pytest tests/e2e/test_reload_budget.py -m e2e -s
```

The test fails when a median is over 1 second.

## Requests per second

A local run, one Uvicorn worker, Windows, Python 3.13, keep-alive connections from a Python load
generator on the same machine. Treat the numbers as a baseline for comparing changes, not as a
benchmark against other frameworks.

The Nexy JSON route of the table is this file:

<!-- router:fbr,custom -->
```python filename="src/routes/api/ping.py"
async def GET():
    return {"ok": True}
```
<!-- /router -->

<!-- router:modular -->
```python filename="src/apps/ping_controller.py"
from nexy.decorators import Controller


@Controller("/api/ping")
class PingController:
    async def get(self):
        return {"ok": True}
```

The figures below were measured with the file route. Measure a controller the same way before you
rely on them.
<!-- /router -->

| Route | Concurrency | Requests per second | p50 | p99 |
|---|---|---|---|---|
| Bare FastAPI JSON route | 16 | ~4,500 | 3.4 ms | 5.1 ms |
| Nexy JSON route (`src/routes/api/ping.py`) | 16 | ~2,900 | 5.2 ms | 9.8 ms |
| Nexy SSR page (16 KB, 16 components) | 1 | ~500 | 1.9 ms | 3.0 ms |
| Nexy SSR page (16 KB, 16 components) | 64 | ~670 | 94 ms | 126 ms |

Reading the table:

- Nexy's own layers (path context, middleware) cost about a third of the throughput of a bare
  FastAPI route.
- A server-rendered page costs about 2 ms of CPU, spread over roughly 16 template renders (one per
  component). Pages with fewer components are proportionally cheaper.
- Throughput scales with workers. On Linux, `nx start` already starts one per CPU.

## Practical advice

1. Put Nginx, Caddy or your platform's edge in front: TLS, HTTP/2, Brotli and long-lived caching for
   `/__nexy__/client/` assets are their strengths. See [Deploy](README.md).
2. Use [ISR](../rendering/isr.md) for pages that change less than once a minute.
3. Hydrate lazily with [islands](../rendering/islands.md) so the first load ships less JavaScript.
4. Keep the number of `.nexy` components per page reasonable: each one is a separate template
   render.
5. Measure your own routes. A local load generator that keeps connections alive is enough to compare
   two versions of a page.

Advice 1 with Nginx: the hashed client bundles are cached for a year, the rest goes to Nexy.

```nginx filename="/etc/nginx/conf.d/my-app.conf"
server {
    listen 443 ssl http2;
    server_name example.com;

    location /__nexy__/client/ {
        proxy_pass http://127.0.0.1:3000;
        add_header Cache-Control "public, max-age=31536000, immutable";
    }

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Next steps

- [Deploy](README.md)
- [Rendering](../rendering/README.md)
- [Config](../reference/config.md)
