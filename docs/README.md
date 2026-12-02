# Nexy documentation

**A Python framework for fullstack web applications.**

Nexy puts your pages and your API in one Python project, served by one server. Version 2.2 is built
on FastAPI: every API route is a FastAPI route, listed in an OpenAPI schema that Scalar shows at
`/docs`.

- **Python first.** Pages, endpoints, forms and actions are Python, and a page needs no JavaScript.
- **A frontend when you want one.** React, Vue, Svelte, Solid or Preact, for one component or for
  the whole site.
- **One file, one URL.** A file under `src/routes/` is a route: `.nexy` is a page, `.py` is an API
  endpoint.
- **Room to grow.** Start with one file; move to modules, or plug in an existing FastAPI router, when
  the project grows.

New here? Read [What is Nexy?](getting-started/what-is-nexy.md), then the
[Quick start](getting-started/quick-start.md).

## Getting Started

### First steps
| Page | What you will do |
|---|---|
| [What is Nexy?](getting-started/what-is-nexy.md) | Know what Nexy is, what it is built on and what you get |
| [Installation](getting-started/installation.md) | Install uv and the Nexy CLI, then create your first project |
| [Quick start](getting-started/quick-start.md) | Create a project, run it with live reload, and build it for production |
| [Tutorial](getting-started/tutorial.md) | Build a notes app step by step, one runnable part at a time |

### Understand the model
| Page | What you will do |
|---|---|
| [Core concepts](getting-started/core-concepts.md) | Get the mental model: route, page, view, component, handler, endpoint |
| [Project structure](getting-started/project-structure.md) | Know what every folder and file in a project is for |
| [Choose a router](routing/README.md) | Pick the file-based, modular or custom router |
| [Choose a view format](views/README.md) | Pick `.nexy`, Markdown or a client framework for a page |

## Tutorial

### Unit 1: the basics
| Page | What you will build |
|---|---|
| [1. Create the project](tutorial/create-the-project.md) | Create the notes project and run it in the browser |
| [2. Pages and layouts](tutorial/pages-and-layouts.md) | Add the notes page and change the layout around it |
| [3. Dynamic routes and an API](tutorial/dynamic-routes.md) | Give each note a URL and serve the notes as JSON |
| [4. Components](tutorial/components.md) | Turn each note into a reusable `.nexy` component |

### Unit 2: data
| Page | What you will build |
|---|---|
| [5. Store the notes in SQLite](tutorial/store-the-notes.md) | Add a model, a migration and a seed, and read the notes from the database |
| [6. Create a note from a form](tutorial/create-a-note.md) | Post a form to an Action that saves the note |
| [7. Show validation errors](tutorial/validation-errors.md) | Refuse a blank note and say why above the form |
| [8. Edit and delete a note](tutorial/edit-and-delete.md) | Add the forms that change and remove a note |
| [9. Paginate the notes](tutorial/paginate-the-notes.md) | Show five notes at a time, with links between the pages |

### Unit 3: users
| Page | What you will build |
|---|---|
| [10. Create an account and sign in](tutorial/accounts.md) | Sign up, sign in and out, with a session cookie |
| [11. Give each user their own notes](tutorial/own-notes.md) | Tie each note to its user and guard the pages, the Actions and the API |
| [12. Reset a forgotten password by email](tutorial/password-reset.md) | Send a signed link by email that works once, for an hour |

### Unit 4: interactivity
| Page | What you will build |
|---|---|
| [13. Search the notes as you type](tutorial/search-the-notes.md) | Filter every note in the browser with a React island |
| [14. Tick a note without reloading the page](tutorial/tick-a-note.md) | Mark a note done with a form that a few lines of JavaScript send in place |

## Routing

### File-based {fbr}
| Page | What you will do |
|---|---|
| [File-based routing](routing/fbr/README.md) | Turn a file path into a URL |
| [Pages](routing/fbr/pages/README.md) | Write a page |
| [Dynamic routes](routing/fbr/pages/dynamic-routes.md) | Use `[slug]`, `[...path]` and route groups |
| [Page metadata](routing/fbr/pages/metadata.md) | Set the title, description and share image of a page {new} |
| [Layouts](routing/fbr/layouts/README.md) | Share a frame between pages |
| [Inheritance](routing/fbr/inheritance.md) | Read the resolution order of layouts, dependencies and error pages |
| [Server mode and client mode](routing/fbr/modes.md) | `useCSR`, and what each mode allows |
| [Linking and navigating](routing/fbr/navigation/linking-and-navigating.md) | Link pages, navigate on the client, prefetch |
| [How page transitions work](routing/fbr/navigation/page-transitions.md) | Animate client navigations with the browser's View Transitions API |
| [Hooks](routing/fbr/navigation/hooks.md) | Read the path, query, cookies and session |

### Handlers and errors {fbr}
| Page | What you will do |
|---|---|
| [Route handlers](routing/fbr/handlers/README.md) | Add a Python endpoint |
| [Validation and errors](routing/fbr/handlers/validation-and-errors.md) | Answer `422` and `404`, and raise an `HTTPException` |
| [WebSocket handlers](routing/fbr/realtime/websocket.md) | Handle a `SOCKET` connection |
| [Dependencies and guards](routing/fbr/dependencies/README.md) | Run `dependencies.py` before a handler, and inherit it |
| [Middleware files](routing/fbr/middleware/README.md) | Wrap requests with `middleware.py`, inherited by directory |
| [Error pages](routing/fbr/errors/README.md) | Answer with `notfound.nexy`, `errors.nexy` and JSON errors |
| [Error pages per folder](routing/fbr/errors/folder-pages.md) | Edge case: errors from sub-folders |

### Modular router {modular}
Controllers and modules.
| Page | What you will do |
|---|---|
| [Modular routing](routing/modular/README.md) | Mount controllers and modules |
| [Dependency injection](routing/modular/dependency-injection.md) | Define services, their scopes and the container |
| [Guards and metadata](routing/modular/guards-and-metadata.md) | Protect and document routes |
| [Modular router vs NestJS](routing/modular/vs-nestjs.md) | Comparison with NestJS |

### Custom router integration {custom}
| Page | What you will do |
|---|---|
| [Custom routing](routing/custom/README.md) | Include an existing FastAPI app |

## Frontend

### Shared contracts
| Page | What it defines |
|---|---|
| [Actions and navigation](views/frontend/actions-and-navigation.md) | Call a typed Action, link pages, read the URL |
| [Fetch data in a component](views/frontend/fetch-data.md) | `useFetch`: read JSON from a route, share it, refresh it |

### Nexy views
| Page | What you will do |
|---|---|
| [.nexy files](views/nexy/README.md) | Write a page with Python, Jinja2 and props |
| [Components](views/nexy/components.md) | Use `Image`, `Link`, `Audio`, `Video` and `Import` |

### Pages and layouts in files {fbr,custom}
| Page | What it defines |
|---|---|
| [Frontend pages](views/frontend/pages.md) | One file, one route: props, rendering, metadata |
| [Frontend layouts](views/frontend/layouts.md) | The document shell, nesting, and what a layout cannot do |
| [layout.nexy](views/nexy/layouts.md) | Write the server-mode layout |
| [Markdown and MDX](views/nexy/markdown.md) | Write content pages |

### Framework differences
| Page | What changes |
|---|---|
| [React differences](views/react/differences.md) | Components, hooks and `layout.tsx` {new} |
| [Vue differences](views/vue/differences.md) | SFCs, refs and `layout.vue` {new} |
| [Svelte differences](views/svelte/differences.md) | Runes, stores and `layout.svelte` {new} |
| [Solid differences](views/solid/differences.md) | Signals, accessors and `layout.tsx` {new} |
| [Preact differences](views/preact/differences.md) | Hooks, signals and `layout.tsx` {new} |

## Rendering

### Modes
| Page | What you will decide |
|---|---|
| [Rendering](rendering/README.md) | Which rendering mode fits a page |
| [SSR](rendering/ssr.md) | Server rendering, the default |
| [Islands](rendering/islands.md) | Hydrate on idle, visible or media query |

### Modes of file pages {fbr,custom}
| Page | What you will decide |
|---|---|
| [ISR](rendering/isr.md) | Cache pages with stale-while-revalidate |
| [CSR](rendering/csr.md) | Client-side routing |

## Guides

### Forms and data
| Page | What you will do |
|---|---|
| [Actions](guides/actions.md) | Call a Python function from a form or a typed TypeScript function |
| [Databases](guides/databases.md) | Choose an ORM and run migrations |

### Security and deployment
| Page | What you will do |
|---|---|
| [Middleware and security](guides/middleware-and-security.md) | Set up CORS, GZip, trusted hosts and sessions |
| [Sitemap and robots.txt](guides/sitemap.md) | Serve `/sitemap.xml` and `/robots.txt` from your routes |
| [Deploy](deployment/README.md) | Build, containerise and serve |
| [Deploy on Vercel](deployment/vercel.md) | Add the entry point, commit the build and cache static assets |
| [Deploy on Dockhold](deployment/dockhold.md) | Run the image as a user other than root, set the workers and deploy from GitHub |
| [Performance](deployment/performance.md) | Measure and tune the defaults |

### Build and test
| Page | What you will do |
|---|---|
| [Vite and styling](guides/frontend.md) | Set up Vite, styling and the client build |
| [Testing](guides/testing.md) | Test with pytest, `TestClient` and vitest |

### Tooling and help
| Page | What you will do |
|---|---|
| [Dev toolbar](guides/devtools.md) | Use the toolbar of `nexy dev`, and turn it off |
| [Telemetry](guides/telemetry.md) | See what Nexy records, turn it off, and send events to your own collector |
| [Debugging](guides/debugging.md) | Stop in your server code with `breakpoint()` or VS Code |
| [Coding agents](guides/ai-agents.md) | Give Claude Code, Codex and OpenCode the rules of your project |
| [Install modules](guides/install-modules.md) | Install, upgrade and pin modules from the registry |
| [Publish modules](guides/publish-modules.md) | Validate, build and upload one module release |
| [Troubleshooting](guides/troubleshooting.md) | Fix the first problems people hit |

## Databases

### SQL databases
| Page | What you will do |
|---|---|
| [SQLite](databases/sqlite.md) | Use one file, no server: engine, pragmas, migrations and tests |
| [PostgreSQL](databases/postgresql.md) | Connect with psycopg, use JSONB, arrays, search and upserts |
| [Neon](databases/neon.md) | Use serverless PostgreSQL: pooled host, autosuspend and branches |
| [MySQL and MariaDB](databases/mysql-mariadb.md) | Connect with pymysql, use utf8mb4, upserts and full-text search |

## Coming from

The same tasks, written in the framework you know and then in Nexy.

### Overview
| Page | What you will do |
|---|---|
| [Coming from another framework](getting-started/coming-from-other-frameworks.md) | Translate FastAPI, Next.js and Express habits into Nexy |

### Python frameworks {fbr}
| Page | What you will do |
|---|---|
| [From FastAPI](coming-from/fastapi.md) | Keep your FastAPI code: only `@app.get` becomes a file |
| [From Flask](coming-from/flask.md) | Turn views, blueprints, templates and forms into Nexy routes |
| [From Django](coming-from/django.md) | Map views, templates, models, forms and settings to Nexy |

### JavaScript backends {fbr}
| Page | What you will do |
|---|---|
| [From Express](coming-from/express.md) | Translate routes, middleware and `req`/`res` into Python handlers |
| [From Fastify](coming-from/fastify.md) | Turn schemas, plugins and hooks into models, folders and files |
| [From Elysia](coming-from/elysia.md) | Map `t` schemas, guards and Eden to Pydantic and typed actions |
| [From Hono](coming-from/hono.md) | Map routes, middleware and the `hc` client to Nexy |

### Fullstack frameworks {fbr}
| Page | What you will do |
|---|---|
| [From Next.js](coming-from/nextjs.md) | Keep your React pages and move server code to Python |
| [From Remix](coming-from/remix.md) | Turn loaders and actions into Python handlers and actions |
| [From Nuxt](coming-from/nuxt.md) | Keep your Vue pages and move `server/` to Python |
| [From SvelteKit](coming-from/sveltekit.md) | Keep your Svelte pages and move loads, actions and hooks to Python |
| [From Astro](coming-from/astro.md) | Write Astro pages as `.nexy` pages, with the same islands |
| [From Laravel](coming-from/laravel.md) | Map routes, controllers, Blade, Eloquent and queues to Nexy |
| [From Ruby on Rails](coming-from/rails.md) | Map routes, controllers, ERB, Active Record and jobs to Nexy |

### Controller frameworks {modular}
| Page | What you will do |
|---|---|
| [From NestJS](coming-from/nestjs.md) | Move controllers, modules, providers and guards to the modular router |
| [From Spring Boot](coming-from/spring-boot.md) | Move controllers, services and filters to the modular router |

## Reference

### Commands and config
| Page | What it lists |
|---|---|
| [CLI](reference/cli.md) | Commands, flags, prompts and exit codes |
| [Config](reference/config.md) | Every `nexyconfig.py` field and its default |

### Python API and errors
| Page | What it lists |
|---|---|
| [Python API](reference/python-api.md) | Every name Nexy exports, by module |
| [Exceptions and errors](reference/exceptions.md) | Every failure, its status, and the file that answers it |

### File conventions {fbr,custom}
| Page | What you will do |
|---|---|
| [File conventions](reference/file-conventions.md) | Reserved files and routing rules |

### Conventions and concepts
| Page | What you will do |
|---|---|
| [Glossary](reference/glossary.md) | The words these docs use |
| [Security](reference/security.md) | Version floors, rules Nexy follows, audits |

## Layout
```text
docs/
├─ README.md
├─ getting-started/     what is Nexy, installation, quick start, tutorial, core concepts,
│                       project structure, how Nexy works, migration
├─ coming-from/         one page per framework: FastAPI, Django, Express, Next.js...
├─ databases/           one page per database: SQLite, PostgreSQL, Neon, MySQL
├─ routing/             FBR Router, Modular Router, Custom Router
│  ├─ fbr/              file-based routing
│  │  ├─ modes.md       server mode and client mode
│  │  ├─ inheritance.md layouts, dependencies, error pages
│  │  ├─ pages/         pages, dynamic routes, route groups, metadata
│  │  ├─ layouts/       layout resolution, layout.tsx, layout.vue, layout.svelte
│  │  ├─ handlers/      .py route handlers, validation and errors
│  │  ├─ dependencies/  dependencies.py, guards
│  │  ├─ middleware/    middleware.py
│  │  ├─ errors/        not-found and error pages
│  │  ├─ navigation/    links, hooks
│  │  └─ realtime/    WebSocket
│  ├─ modular/          controllers, injection, guards, NestJS comparison
│  └─ custom/           include an existing FastAPI router
├─ rendering/           SSR, ISR, CSR, islands
├─ views/               choose a format, one page per client framework
│  ├─ frontend/         the four contracts every framework shares
│  └─ nexy/             .nexy files, components, layouts, Markdown and MDX
├─ guides/              actions, i18n, databases, middleware, frontend, testing
├─ deployment/          deploy, performance
└─ reference/           CLI, config, Python API, exceptions, file conventions, glossary,
                        security, agents
```

## Advanced

### Advanced {advanced}

| Page | What you will do |
|---|---|
| [How Nexy works](getting-started/how-nexy-works.md) | See what happens between a file and a page, and what Nexy leaves to you |
| [Upgrading to 2.2](getting-started/upgrading.md) | Migrate from 2.1 to 2.2 |
| [Internationalization (i18n)](guides/i18n.md) | Add translations with your choice of library |
| [Recipes](guides/recipes.md) | Examples and patterns, not a tutorial |

*These pages are not part of the default reading path. An "All documentation" link allows you to see everything.*
