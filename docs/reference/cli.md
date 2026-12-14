# CLI

The binary is `nx` (also installed as `nexy`). `uvx nexy new` creates a project (`uvx` comes with
uv). Run every other command inside the project's virtual environment, or through `uv run`, for
example `uv run nexy dev`: that is where your own packages are.

## Commands

| Command | Alias | What it does |
|---|---|---|
| `nx dev` | `nx d` | development server: compile on change, Vite, HMR |
| `nx start` | `nx s` | production server on the compiled output |
| `nx build` | `nx b` | production build |
| `nx new` | `nx n` | scaffold a project |
| `nx init` | `nx i` | add Nexy to an existing project |
| `nx add` | - | add a UI component, a registry module such as `@acme/auth`, a URL, or a platform such as `vercel` |
| `nx publish` | - | validate a module and publish one release to the registry |
| `nx migrate` | `nx m` | create or apply database migrations with Alembic or Aerich |
| `nx check` | `nx c` | type-check: mypy on Python, `tsc` on TypeScript |
| `nx format` | `nx f` | format Python (ruff), JS/TS (prettier), `.nexy` files |
| `nx test` | - | run pytest; `--client` adds vitest |
| `nx routes` | - | list application routes, HTTP methods, paths and source files |
| `nx stats` | - | show public PyPI downloads and GitHub figures for Nexy |
| `nx telemetry` | - | show, disable or enable anonymous CLI events (`status`, `disable`, `enable`) |
| `nx skills` | - | add or refresh the skills, `AGENTS.md` and `CLAUDE.md` for coding agents |

## `nx routes`

Lists the application's routes, their HTTP methods, paths and source files in a table. Routes are sorted by path. The framework's favicon route is excluded.

Run it inside the project environment:

```bash
nx routes
```

If no application routes are found, it prints `No routes found.`.

## `nx stats`

```bash
nx stats
nx stats --refresh
nx stats --json
```

Prints two groups of public figures, each with the time it was fetched. The first comes from
[PyPI Stats](https://pypistats.org/packages/nexy): the downloads of the `nexy` package for the last
day, week, month and 180 days, mirrors excluded. The second comes from the GitHub API: the stars,
forks, and open issues and pull requests of `NexyPy/nexy`. The requests carry no credentials and nothing about your project, and time out after 3
seconds.

The figures are cached for one hour in `~/.nexy/stats.json`, so repeated calls do not hit the
public APIs again (GitHub allows 60 requests an hour without a token). When a source cannot be
reached, the command prints its last cached figures with the reason, or one plain line saying the
source is unavailable, and still prints the other source. It exits with code 1 only when no
source has any figure, not even a cached one.

Neither source publishes downloads per country, and the command does not guess them. Downloads per
version need an authenticated source: see the
[ClickPy dashboard](https://clickpy.clickhouse.com/dashboard/nexy). `nx stats` is not
[telemetry](../guides/telemetry.md): it only reads public download and repository counts.

## `nx telemetry`

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`status` prints `enabled` or `disabled`. `disable` and `enable` keep the choice in `~/.nexy/telemetry.json`. See [Telemetry](../guides/telemetry.md) for what is recorded and how to opt out with an environment variable.

## `nx add` with a module

A namespaced argument such as `@acme/auth` or `@acme/auth@1.2.0` installs a release from the module registry instead of a UI component. It checks the checksum and compatibility, writes only the files the module declares, installs its dependencies and applies its config hooks. The install is recorded in `.nexy/modules.json`. Migrations run only with `--migrate`. See [Install modules](../guides/install-modules.md) for upgrades, pins and trust settings.

## `nx publish`

Run `nx publish` from a module directory with a valid `nx.toml`, a registry token, and every declared file. The command archives `nx.toml` and the declared files, posts them to the registry, and prints the name, version and SHA-256 checksum of the release. A name and version pair cannot be published twice. The token is read from `NEXY_REGISTRY_TOKEN` or `~/.config/nexy/registry-token` and is never printed. See [Publish modules](../guides/publish-modules.md) for the manifest, dry runs and registry options.

## Flags

| Command | Flag | Default |
|---|---|---|
| `dev`, `start` | `--port` | `usePort`, `3000` |
| `dev`, `start` | `--host` | `useHost`, `0.0.0.0` |
| `dev`, `start` | `--open`, `-o` | off - open the browser on the local address once the server answers |
| `build` | `--check` | off - runs ruff and mypy after the build |
| `format` | `--check` | off - report instead of rewriting |
| `test` | `--client` | off - also run vitest instead of pytest alone |
| `test` | `--no-server` | on - skip pytest when you only want client tests |
| `new` | `--template`, `-t` | none - clone a registered template without prompts |
| `new` | `--no-agents` | agents on - skip `AGENTS.md` and the agent skills |
| `add` | `--ui`, `--url` | off - force a registry name or a URL when it is ambiguous |
| `add` | `--all`, `-a` | off - add every component of the registry |
| `add` | `--sha256` | none - expected digest of a remote component; a mismatch aborts |
| `add` | `--migrate` | off - run the migrations a registry module declares |
| `publish` | `--dry-run` | off: validate and archive without uploading |
| `publish` | `--registry` | `https://registry.nexypy.dev`: registry to publish to |
| `stats` | `--refresh` | off: ignore the one-hour cache and fetch the figures again |
| `stats` | `--json` | off: print the figures as one JSON object |
| `migrate` | `--init` | off - write the Alembic or Aerich setup |
| `migrate` | `--upgrade`, `-u` | off - apply the migrations instead of writing a new one |
| `migrate` | `--message`, `-m` | empty - name of the new revision |

## Output

Long steps (installing packages, compiling, bundling) show a spinner with the elapsed time and the
last line the command printed, then leave one line behind, as uv does: `Synced .venv with uv in
1.4s`. A group of steps (the installs of `nx new`) also shows a progress bar and the number of
finished steps, `2/5`. A failing step is an `error:` line with its cause, `cause: exit 1 after
2.1s`, followed by the last lines of the command's output instead of hiding it. Something to look
at reads `warning: ...`, and what to do next `hint: ...`. Dev logs read `GET » /about 200 in 12ms`
for requests and `vite » ...` for Vite.

## Errors while `nx dev` runs

Saving a broken file never stops the server. A `.py` file with a syntax error is reported with its
file and line, and the server keeps serving the last working version until you fix it:

```text
  nexy » error  src/routes/users.py:3
  SyntaxError: invalid syntax

    1 | import json
    2 |
  > 3 | def GET(:
                ^
    4 |     x = 1
    5 |     return {"v": 2}

  Fix it and save: the server keeps its last working version.
```

A file that parses but fails when the application loads (a missing import, an error at module
level) is reported the same way and `nx dev` waits for your next save; nothing is served until the
application loads again. A valid save reads `nexy » update <file>` while the server reloads. Markdown files outside
`src/routes`, such as `README.md`, are not pages and do not trigger anything.
`nx start` is stricter: it exits with code 1, and starts nothing, if a route file cannot load or
if `nx build` has not built the project yet.

## Questions of `nx new`

`nx new` asks, in this order: file-based router, project type (web or API), client-side routing,
client framework, how to style the app, import alias, ORM, database and database URL. Every option has a short
description and the current one is highlighted. Questions that do not apply are skipped (an API
project has no framework or style; choosing **No database** as the ORM skips the database and URL).
Move with the arrow keys (or `j`/`k`, or a number), confirm with `enter`, go back to the previous
question with the left arrow key or `esc`, quit with `ctrl+c`.

| Question | Choices |
|---|---|
| Import alias | `@` (`@/components/...` points to `src/`), or another prefix such as `~` or `#app` |
| Style | Tailwind CSS, UnoCSS, Vanilla CSS, Other (no CSS tool, same plain stylesheet as Vanilla) |
| ORM | SQLModel, SQLAlchemy, Tortoise-ORM, No database |
| Database (with an ORM) | SQLite, PostgreSQL, Neon, MySQL / MariaDB, Other (you type the URL) |

The database driver for the chosen ORM is installed with it (`psycopg`, `pymysql`, `asyncpg` or
`aiomysql`), and the URL is written to `.env`.

Before installing packages, `nx new` checks the connection. Without one, it skips the installs and
tells you to run `uv sync` and your package manager's install later. With one, it prints the
latency and download speed, and warns when the connection is slow (over 400 ms, or under
100 KB/s). Each install line names the tool and the folder it fills, for example
`pnpm install node_modules` or `uv sync .venv`.

## What `dev`, `build` and `start` create

Before they run, the three commands create an empty `__init__.py` in `src/` and in every folder
under it that holds a `.py` or `.nexy` file, so a route such as `src/routes/users.py` imports the
same way in all of them. Existing files are never touched, and `nx dev` does the same again when
you add a folder. Python bytecode goes to `__nexy__/__pycache__`, so no `__pycache__` folder
appears next to your sources.

## Language

The command line speaks English, Chinese, Hindi, Spanish, Portuguese, French, German, Japanese,
Russian, Korean, Indonesian and Arabic. It uses the first of these that it supports:

1. the `NEXY_LANG` environment variable (`NEXY_LANG=ja nx dev`);
2. the locale variables of your shell (`LC_ALL`, `LC_MESSAGES`, `LANG`, then `LANGUAGE`);
3. the language of your operating system.

Anything else is English, and so is any message a language does not have yet. Only what `nx`
prints is translated: compiler errors, tracebacks and the output of the tools it runs stay as they
are. The translations have not been reviewed by native speakers yet:
corrections are welcome as pull requests to `nexy/modules/i18n/<language>.json`.

## Build behaviour

`nx build` compiles the routes, then bundles the client when `useVite` is on.

> [!NOTE]
> there is no `--static` flag. Static hosting is a deployment choice, not a build
> mode - see [Deploy](../deployment/README.md).

## Working on Nexy itself

Inside this repository the gates are:

```bash
python scripts/verify.py             # lint, format, typecheck, tests
python scripts/audit_dependencies.py # supply-chain audit against the lock
```

## Next steps

- [Getting started](../getting-started/quick-start.md): first project
- [Testing](../guides/testing.md): what `nx test` runs
- [Deploy](../deployment/README.md): `build` and `start` in production
