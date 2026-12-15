# Changelog

All notable changes to Nexy are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/); versioning follows [SemVer](https://semver.org/).

## [Unreleased]

## [2.18.0] - 2026-12-14

### Changed

- **The `/todos` starter is a three-column kanban board.** To do, Doing and Done each list their tasks with a count, a status dot and an empty state; a card moves by drag and drop, by its chevron buttons (keyboard and screen readers), or by posting its form. A task carries a `status` instead of a boolean `done`, `move_todo` replaces `toggle_todo`, and the board renames a title in place, deletes a card and clears the done column.
- **The client starters call their actions with `useAction`.** Each page imports the typed actions from `@nexy/actions` and lets the hook of `@nexy/client` track pending, data and error, as the Actions guide shows; `src/lib/todos.ts` keeps only the columns, the words and the helpers the six frameworks share.
- **The server `/todos` page posts every change to its `@Action` path.** Each control is a real form whose action is `__actions_path`, so the page works without JavaScript, and the board is read through the `todos()` action when the page renders. The demo intro and the round-trip panel are gone from the page.

### Fixed

- **A form cloned from a `<template>` posts to its real path.** Its `action` property resolves against the template's inert document, which has no URL, so the board reads the attribute instead; drag and drop on the server page had posted to the page itself.

## [2.17.4] - 2026-12-14

### Fixed

- **`nx new` refuses a project name that cannot be a Python package.** A name with a space or another character `uv` rejects is an error line with its reason and a hint, before any file is created, instead of a half-made directory announced as ready.
- **`nx new` and `nx init` say the questions need a terminal.** Piped input no longer ends in an `EOFError` from the prompts: the command stops with one clear line and creates nothing.

## [2.17.3] - 2026-12-14

### Changed

- **The end of `nx new` asks developers to support Nexy.** The one-sentence invitation names a star on GitHub and a follow on LinkedIn, then asks the developer to help the project grow. The three community links stay below, and all 12 CLI catalogs carry the same message.

### Fixed

- **`nx dev` keeps its shutdown graceful when Ctrl+C is pressed twice.** A repeated Ctrl+C no longer sets uvicorn's `force_exit`, so the lifespan shutdown completes and Starlette's pending receive is not cancelled when the loop closes. The random Error traceback printed on stop is gone.

## [2.17.2] - 2026-12-14

### Added

- **`nx stats` shows the public PyPI downloads and GitHub figures of Nexy.** The PyPI Stats figures give the downloads of `nexy` for the last day, week, month and 180 days, mirrors excluded; the GitHub API gives the stars, forks, and open issues and pull requests of `NexyPy/nexy`. Each source is dated when it was fetched, the requests time out after 3 seconds, carry no credentials and nothing about the project, and the figures are cached for one hour in `~/.nexy/stats.json` (`--refresh` skips the cache, `--json` prints one object). A source that fails still lets the other print, with its last cached figures and the reason or one `Unavailable` line, and the command exits with code 1 only when no source has any figure. Neither source publishes a country breakdown, and per-version downloads need an authenticated source, so the command points to the ClickPy dashboard (#783).

### Changed

- **The per-user `~/.nexy` directory is named in one place**, `nexy_home()`, shared by telemetry and the stats cache.

### Thanks

- @PrathamShenoy14: feat(cli): add nx stats from public download and repository data (#783)

## [2.17.1] - 2026-12-14

### Fixed

- **`nx dev` can fall back to polling when inotify watches are exhausted.** Set `CHOKIDAR_USEPOLLING=1` to avoid `ENOSPC: System limit for number of file watchers reached` on systems with a saturated inotify watch limit (#791).

## [2.17.0] - 2026-12-12

### Added

- **Dotted route files and `.well-known` paths are served.** `robots.txt.nexy`, `ads.txt.py` and files under `.well-known/` keep their dotted URL while the module name is normalized for Python, a dotted `.py` route imports from its file when the module is not found, and a custom `/sitemap.xml` or `/robots.txt` route is no longer listed inside the generated sitemap (#776).
- **`nx new` asks whether you code with AI tools**, and writes `AGENTS.md` and the skills only when the answer is yes; `--agents/--no-agents` overrides the answer, so `nx init` can choose too (#782).

### Changed

- **The client-side routing question defaults to Yes** in `nx new` (#782).
- **The coding-agent skills are fewer and wider.** `.nexy` and Markdown pages share `nexy-pages`, and the UX audit and the test loop now live in `nexy-principles`: a web `.nexy` project gets 6 skills instead of 9, a modular one 7 instead of 10, an API project 4 instead of 5.

### Fixed

- **`nx new` and `nx init` refuse an unsupported Python before writing anything**, with the current version, the version `Requires-Python` asks for and the `uv python install` command that fixes it. A missing requirement or package metadata no longer crashes the guard, and `nx new` checks before prompting for the project name (#787).
- **`nx init` keeps the exit code of an explicit `Exit`** instead of reporting it as a failed initialization (#787).
- **The "Like Nexy" invite is separated from its links** in the output of `nx new` and `nx init`.

### Documentation

- **Optional catch-all segments (`[[...path]]`) are documented**, with the difference from `[...path]`, and all 11 translations are updated (#784).
- **The Nexy Discord server is linked** for contributors.
- **Agent scratch files are documented as staying in the project's `tmp/`**, and the skill table follows the reduced skill set.

### Thanks

- @devsumaiyask: feat(router): support dotted route files and .well-known paths (#776)
- @gaikwadsankalp: fix(cli): reject unsupported Python versions before scaffolding (#787)
- @Godson-T: docs: document optional catch-all routes (#784)

## [2.16.0] - 2026-12-06

### Added

- **A compile error or a server crash shows as a dialog over the page in `nx dev`.** The previous page stays visible, the dialog closes, and the traceback stays out of the terminal (#760).
- **A deleted page forgets its compiled files**, so the next import fails on the source instead of running a copy left in `__nexy__/` (#760).
- **`nexy new` and `nexy init` end with the Nexy community links**: GitHub, LinkedIn and Reddit (#767).

### Changed

- **Security headers are on by default.** `X-Frame-Options`, `Permissions-Policy`, `Cross-Origin-Opener-Policy` and the HTTPS redirect join the headers Nexy already sent (#761).
- **Generated tags are `Markup`.** Vite tags, image, link, audio and video elements, metadata head tags and client components render as HTML instead of being escaped (#763).
- **The dev watcher restarts only for application Python**, and Vite reload lines for generated files are hidden (#760).
- **`nx` lists its commands aligned, without the tagline** (#760).
- **Generated TypeScript is left untouched when nothing changed** (#760).

### Fixed

- **A page in `nx dev` keeps its Vite tags unescaped**, in the document shell and in the client document (#763).
- **The dev server ignores a browser reload sent after the event loop closed** (#760).
- **A null byte in a public file path is refused instead of failing with a 500**, a chunked body is counted even when a Content-Length is also sent, and a deeply nested action body answers 400 instead of 500 (#761).

### Security

- **A `.nexy` template escapes `{{ value }}` by default.** A value a visitor sets, such as a query parameter, can no longer write markup into the page. Components, `children`, `<Slot />`, `useMetadata().html()`, client components and `Image` are markup and stay as they are. Write `{{ html | safe }}` for HTML you rendered yourself, such as a Markdown page. Set `useAutoescape = False` in `nexyconfig.py` to keep the old behaviour. Run `nx build` again after upgrading, so the compiled modules are rebuilt.
- **A multipart form sent to an action is tested with hostile input** (broken parts, null bytes, thousands of fields and files): every case gets a refusal, none crashes.
- **`cross-spawn` moves past GHSA-ghv9-86vm-4v8m in the VS Code extension**, and `filelock` moves to 4.3.3 past its known advisories (#761).

### Documentation

- **Autoescaping is documented as on by default** in the `.nexy` view guide, the rendering guide, the security rules and policy, the README, the AI agent rules, the Laravel comparison and both skills, and the config reference lists `useAutoescape`.
- **The production security headers and the tests that send hostile input are listed** in the security docs, and the API schema is documented as served in development only by default.
- **The security, performance and middleware pages are translated.**

## [2.15.1] - 2026-12-02

### Changed

- **Locked Python dependencies move forward.** `fastapi` 0.165.0, `httpx` 0.29.0, `uvicorn` 0.55.0, `typer` 0.29.3, `scalar-fastapi` 1.12.0 and `ruff` 0.17.6 (#746).
- **The VS Code extension builds against newer tools.** `@vscode/vsce` 4.1.1, `@types/node` 25.9.12, `vscode-languageclient` 12.0.0, `eslint` 10.16.0 and the updated JavaScript group (#740, #742, #743, #744, #745). The client now declares the Node types the language client no longer references.
- **Pinned GitHub Actions move forward.** The group bump covers checkout, setup-uv, CodeQL, Scorecard and the app token action; the bot test pins the new token action SHA (#741).

### Fixed

- **Dependency pull requests no longer fail the linked issue check.** A pull request authored by a bot passes; a person still needs a `Closes #N` line (#754).

### Documentation

- **The Docker example installs frontend dependencies and reads `$PORT`.** A project with a `package-lock.json` builds with `npm ci`, and the start command uses the port the host gives (#747).
- **A new page explains deployment on Dockhold.** It covers the runtime user, `useWorkers = 1` and deploying from a repository (#751).

### Thanks

- @Maziar110: the Docker example and the Dockhold deployment page (#747, #751).

## [2.15.0] - 2026-12-01

### Added

- **The sitemap lists one URL per value a dynamic page's `static_params` gives.** The compiler writes the frontmatter value at module level, the router remembers the page module, and the sitemap reuses both instead of listing only the page itself (#737).

### Performance

- **`nx dev` compiles only the routes a request needs.** Startup scans route metadata and prewarms `/`, then the first request compiles its route, imports and layout chain. A per-source fingerprint skips unchanged sources, and a changed component invalidates only the routes that use it (#735).

### Fixed

- **A server traceback names the `.nexy` source the developer edits.** Generated Python frames map back to their source and line, including the full traceback (#711).
- **New web projects ask for `glob` `14.0.6`.** That is the first release that fixes `GHSA-qxr8-q827-836c`, after the previous floor.

### Thanks

- @PrathamShenoy14: feat: list the pages of a dynamic route in the sitemap with static_params (#737)

## [2.14.0] - 2026-11-29

### Added

- **Every HTTP response names Nexy in `x-powered-by`.** The header carries the running version, and a project can leave it out with `usePoweredByHeader = False` in `nexyconfig.py`. A header the application sets itself is kept.
- **CLI telemetry stays on the machine.** Each command writes one anonymous event with its name, the framework version and the OS to `~/.nexy/telemetry.jsonl`. Set `NEXY_TELEMETRY_DISABLED=1` or run `nx telemetry disable` to stop it, and `NEXY_TELEMETRY_DEBUG=1` to print an event without writing it. An explicit `NEXY_TELEMETRY_ENDPOINT` is the only way a request leaves the machine.
- **`nx telemetry status`, `nx telemetry disable` and `nx telemetry enable`** read and change the saved choice.

### Fixed

- **The stylesheet blocks the first paint in `nx dev`.** The generated head links `src/globale.css?direct` before the scripts, so Tailwind styles are there when the page becomes visible. The visibility gate remains only for UnoCSS, whose utilities live in a virtual module.

### Documentation

- **`docs/guides/telemetry.md` explains the local events, the opt-out and the debug mode**; the CLI reference lists the three telemetry commands, the config reference describes `usePoweredByHeader`, and the frontend guide explains the render-blocking stylesheet in dev.

## [2.13.0] - 2026-11-29

### Added

- **A single route can opt into client navigation in a server project.** A `.nexy` page sets `csr = True` in its frontmatter and a framework route starts with `// @nexy csr`. The mode travels through `meta.json`, the route table and `mode.auto.json`, and Nexy writes one client entry per CSR route group. Other pages keep full document responses (#661).
- **A marked route group can own its document with a framework layout** while the root `layout.nexy` still serves the server pages. Navigation crosses the server and CSR boundary in both directions (#661).

### Changed

- **ISR entries are keyed by URL plus a fingerprint of layouts and CSS.** A layout or CSS edit makes a cached page stale immediately, `revalidate` purges the same key, and the watcher drops the layout chain stamps when a layout changes (#717).
- **Dev CSS is linked in the head before first paint.** The boot gate is gone for ordinary projects. It stays only for UnoCSS, whose utilities exist as a virtual module (#715).
- **A layout change reloads the page on HMR** instead of swapping the body, so the head and body stay in sync. Page edits keep the partial body update (#716).

### Fixed

- **Dev errors point at the `.nexy` source the developer edits.** Generated frames map back to the editable file and line, and a changed component drops its importers from `sys.modules` so Jinja no longer builds a stale context (#710).

### Documentation

- **`docs/routing/fbr/modes.md` and `docs/rendering/README.md` explain route-level CSR**, with regenerated translations for every site language (#661).

## [2.12.0] - 2026-11-28

### Added

- **One social call-to-action image per network post type.** A single render writes 13 files into
  `COM/design/nexy-cta/`: LinkedIn cover and document, WhatsApp preview and feed, TikTok photo,
  Instagram square and story, X landscape, Facebook feed, Pinterest pin, Threads portrait, Bluesky
  cover and Mastodon feed. Each file uses the size and ground pattern from the shared format table,
  and the 1200 x 630 cover becomes the site's link preview.
- **X, Pinterest and Threads join the social format and caption tables.** A network the COM checker
  accepts now has a size the renderer can draw and a caption limit it can check.

### Changed

- **Open Graph cards name their image type and secure address.** `og:image:type` and
  `og:image:secure_url` are written with the other preview tags, so a crawler guesses neither the
  format nor the scheme.

### Documentation

- **`COM/BRAND.md` lists every CTA format**, and `sites/README.md` names the file used as the site
  preview.

### Thanks

- @cryptoKevinL: Plain glyphs in the CLI prompts on every terminal (#458, #694).

## [2.11.2] - 2026-11-25

### Fixed

- **`useBasePath` serves the whole application under a prefix such as `/app`.** Requests outside the
  prefix answer 404, while generated HTML, links, images, actions, sitemap, API docs, Vite assets,
  HMR and dev tools use prefixed public URLs. The client router matches prefix-free paths and writes
  prefixed URLs to browser history, and React, Preact, Vue, Solid and Svelte links carry the prefix
  (#468).
- **`npx tsc --noEmit` passes on a new project.** Generated TypeScript under `__nexy__` carries a
  `// @ts-nocheck` header, so the starter's strict settings no longer report errors in files Nexy
  wrote (#546).

### Documentation

- **The config reference and deployment guide explain serving under a sub-path** (#468).

## [2.11.1] - 2026-11-24

### Fixed

- **Stopping `nx dev` or `nx start` frees a busy port almost immediately.** Linux reads the TCP
  table from `/proc` instead of spawning `lsof`, Windows queries `GetExtendedTcpTable` and calls
  `TerminateProcess` instead of spawning `netstat` and `taskkill`, and Unix escalates to `SIGKILL`
  after 100 ms when the owner ignores `SIGTERM`. The recorded PID is checked again before any
  process is stopped (#644).

## [2.11.0] - 2026-11-24

### Added

- **`nx routes` lists the application routes** with their HTTP methods, paths and source files,
  sorted by path. Framework routes are skipped, and an empty project prints `No routes found.`
  (#455, #590).
- **The CLI reference documents `nx routes`** (#590).

### Changed

- **The dev startup and start shutdown helpers stay under the 20-line structure limit**, so
  `python scripts/verify.py` no longer stops on a long function (#640).

### Thanks

- @WinnrDz: Add nx routes command (#590)

## [2.10.0] - 2026-11-24

### Added

- **`nx start --open` opens the browser once the server answers** (`-o`), on the local address and
  only once, like `nx dev --open` (#631, #632).
- **Stopping `nx dev` or `nx start` frees the port another process held.** When the requested port
  is busy, Nexy records its owner and stops it at shutdown if it still holds that port, then reports
  the freed port and PID. PID 0, PID 1 and Nexy itself are never stopped (#636, #637).

### Fixed

- **Vite lists the files it rebuilt on separate lines.** HMR messages no longer merge paths such as
  `srci18n` or add `__nexy__` to them (#633, #634).

### Documentation

- **The CLI reference lists `--open` for both `dev` and `start`** (#632).

## [2.9.0] - 2026-11-24

### Added

- **`nx dev --open` opens the browser once the server answers** (`-o`), on the local address, and
  only once across reloads (#457, #627).
- **The ready block shows where the API reference answers** once the server is ready (#625).
- **New examples and short samples**: `fbr-basics`, `with-isr`, `with-sitemap`, `with-i18n`,
  `modular-guards`, `custom-router`, `with-postgresql`, `auth`, and `chat`, and the README lists
  the examples and short samples (#569, #571, #576, #578, #579, #581, #583, #585, #587, #589).
- **An island renders server HTML from the literal props its page gives it** (#596).

### Changed

- **The `/connection` page of every web starter is now a Todos app at `/todos`.** Add a task, tick
  it, rename it (double-click, Enter saves, Escape gives up), delete it, filter All, To do and
  Done, clear the done ones; each change is an action of `src/actions/todos.py` and the page shows
  how long the server took. Without an ORM the tasks are a list the server keeps; with one they are
  the `todos` table, which the first migration creates. A web project no longer ships the `users`
  page; an API project keeps its users.

### Fixed

- **Vite never warms up a declaration file in dev** (#624).
- **A dynamic route is never reported as hidden by the API reference** (#623).
- **Svelte strips the document of a layout whose script ends with a space** (#621).
- **The VS Code extension reads a script or style block closed with a space or written in
  capitals** (#616).
- **The VS Code extension reads a Python module path without exponential backtracking** (#611).
- **The translator keeps props as written in every translation** (#609).
- **Skills tell a project about `.nexy` files only when it has them, and give each project only the
  skill text of its mode** (#608, #606).
- **Dependency version floors are raised past known CVEs, and audited** (#604); `diff` overridden to
  8.0.3 or later past CVE-2026-24001 (#603).
- **Vue SSG imports the server renderer from `vue`, so pnpm projects get server HTML** (#597).
- **React, Preact and Solid islands show their defaults, not `{{ prop }}`, before hydration** (#594).
- **The `.nexy` compiler closes the logic block only on a line of dashes** (#577).

### Security

- **CI and E2E jobs run with a read-only token** (#613).

### Documentation

- **How errors and path types differ from FastAPI under `useRouter`** (#593).
- **Rendering docs write props as code, so translations keep the word** (#599).

## [2.8.0] - 2026-11-20

### Added

- **The `/connection` page of every web starter talks to Python for real.** It lists a team the
  server keeps and adds a member with a form, and says how long each round trip took. Without an
  ORM the team is a list of dictionaries; with one it is the `users` table of the database. The
  page is linked in the header, the mobile menu and the footer (#487).
- **The access log names an action** (`ACTION join_team`) instead of its hashed URL
  (`POST /_nx_6a20e9479679`) (#484).

### Changed

- **`nx new` installs the ORM with the one `uv sync` of the project.** The ORM, its migration tool,
  the database driver and `python-dotenv` are written to `pyproject.toml`, instead of one `uv add`
  each after the sync (#488).
- A new project asks for the release that created it (`nexy>=2.8.0`) (#481).
- `nx new` names the project it created, not the starter it came from (#485).

### Fixed

- A new project with SQLAlchemy creates its first tables when `nx new` runs outside the project's
  virtual environment, and `nx dev` writes `@nexy/actions` before Vite starts (#481).
- With Tortoise ORM 1, a second query in the same process failed with "No TortoiseContext is
  currently active"; the starter now shares its connections across calls (#487).
- A new project's `nexyconfig.py` ends with a newline (#482, #483).

### Repository

- `/take` does not give an issue away when someone already opened a pull request for it (#486).
- The contributor workflows can speak as the Nexy bot, a GitHub App with its own mascot, once it is
  set up (#489).
- Dependabot sends each JavaScript major release in its own pull request (#492); actions and Python
  dependencies updated (#478, #480).
- Releases go from `develop` straight to `main`: the `staging` branch is gone (#475).

### Thanks

- @bfs2021: the trailing newline of `nexyconfig.py` (#483), a first contribution.

## [2.7.0] - 2026-11-19

### Added

- **`useBlocker(when, message?)` asks before a visitor leaves a page with unsaved changes**, in
  every adapter: a link, `router.push`, the back and forward buttons, a reload and a closed tab. A
  function decides from the next location instead; the router gains `guard()` and `hold()` (#87,
  #447).
- **`useSiteUrl` serves `/sitemap.xml` and `/robots.txt`.** The sitemap lists every static page as
  an absolute URL, read from the routes on each request; a file in `public/` or a route of the
  project at either path always wins (#84, #449).

### Fixed

- **A navigation blocker holds the back and forward buttons too.** It only held links and
  `router.push`; the router now walks the history back to the entry it left (#87, #447).

### Documentation

- How to debug server code with `breakpoint()`, VS Code and `debugpy` (#88, #446).
- The startup, first page and recompile times, with the machine and the script that measures them
  (#297, #448).
- The sitemap guide, and `useSiteUrl` in the config reference (#84, #449).

### Repository

- Pull requests get their `area:*` labels from the files they change; issues carry an area, a
  priority and a difficulty; `CODEOWNERS`; Dependabot opens one grouped update a month (#298,
  #450).
- CodeQL scans Python, TypeScript and the workflows on every pull request; OpenSSF Scorecard, a
  dependency firewall on lock changes and a weekly community report (#462).
- New contributors: `/take` assigns a free issue, an issue idle for 14 days is free again, every
  new contributor gets the same welcome, and each release thanks its contributors (#461, #463,
  #472).
- `AGENTS.md` sets the goals as Nexy's own measured numbers (#460).

## [2.6.4] - 2026-11-18

### Added

- **`nx routes` lists the application's routes**, their HTTP methods, paths and source files,
  sorted by path (#455).

### Fixed

- **`useTransition` follows a client navigation**, in every adapter. It never saw one start, so
  a loading indicator stayed hidden; it is now `pending` from the click until the next page is
  shown, and idle again when the navigation ends, stops or is replaced (#430, #432).
- **`ErrorBoundary` catches a render error**, in every adapter. Nothing ever set its error, so a
  page that threw broke the whole page; the fallback now shows, and `reset` renders the children
  again. A Svelte project now gets `@nexy/ErrorBoundary.svelte` (#431, #433).
- **`useMatch()` without a path matches the current page**, in every adapter. Svelte matched `/`
  whatever the page, and React and Preact required the path (#434, #435).
- **A client route's async static params are pre-rendered.** `getStaticParams` returning a promise
  was dropped, and a route with static params lost its shell, so a path it did not list got no
  page (#427, #428).

### Security

- **The Modular React example's lock asks for anyio 4.14.2 and starlette 1.10.0**, for the
  advisories of anyio 4.13.0 (one critical) and starlette 1.0.0 (#437).
- **The VS Code extension's development tools carry no advisory that has a fix**: esbuild 0.28.2,
  vite 8.3.8, and glob 14, minimatch 11 and serialize-javascript 7 through pnpm overrides.
  picomatch has no fixed release yet (#437).

### Documentation

- How to pre-render a dynamic route from its static params (#303, #429).
- `useTransition`, `useMatch` and `ErrorBoundary`, with what the boundary does not catch (#305,
  #436).

## [2.6.3] - 2026-11-18

### Fixed

- **`nexy build` shows why a client build failed.** When the bundle did not build, an unresolved
  import for instance, the static pages were built anyway and their "Manifest not found. Run vite
  build first." took the place of the real error. They are now built only once the bundle is
  written (#413, #414).
- **A new file-based project no longer has a `src/src/routes/` folder.** Every `*-fbr` starter got
  copies of the 403 and 401 pages there, where the router never looks; a styled web starter still
  has them in `src/routes/` (#415, #416).

### Security

- **New web projects ask for glob 14.0.2**, for CVE-2026-118773 in glob and CVE-2026-118764 in
  minimatch through it; they asked for glob 13 (#408, #409).
- **The VS Code extension's lock is refreshed**: nothing it ships carries a known advisory. What is
  left is in development tools, and picomatch has no fixed release yet (#410).
- **Every example builds again, on locks with no advisory that has a fix.** Nine lacked the
  packages the build scripts import, and seven had a bug of their own (#412, #420).

## [2.6.2] - 2026-11-18

### Fixed

- **`nexy new -t <template>` creates the project again.** The twelve framework names, such as
  `web-fbr-vue` or `web-modular-react`, were fetched from a folder of the repository removed on
  2026-10-23, so each failed with "Failed to extract files from template" since 2.1.2. A name now
  renders the starter shipped in the package with the config the prompts would give, offline,
  like the interactive `nexy new` (#403, #404).

## [2.6.1] - 2026-11-17

### Changed

- **A request through Nexy costs less.** The security headers, the body limit and the access log
  are lighter: on one uvicorn worker with the access log on, an `async` route answers about 11%
  more requests per second. A body whose length is declared is no longer counted byte by byte;
  a chunked or HTTP/2 body still is, and a body over the limit is still a 413. The access log
  writes the lines of one turn of the event loop at once, and each line still shows at once
  (#397).
- **The agent skills that `nx skills` copies say when a change is done:** every added line runs in
  a test, security has tests that send the hostile input, and a hot path has a speed budget
  (#396).

### Fixed

- **A security header the application sets is no longer sent twice.** A `Referrer-Policy` or
  `X-Content-Type-Options` written in another case than the default went out with the default
  beside it (#397).

## [2.6.0] - 2026-11-17

### Added

- **Every web starter has a `/connection` page** that calls the Python backend and says what it
  answered and how long the round trip took; the API starters answer `GET /ping` (#390).
- **The plain-CSS starters with client-side routing have the mobile sheet** of the other starters,
  for React, Preact, Solid, Vue and Svelte (#389).
- **`useMaxBodySize` in `nexyconfig.py`**: the largest request body a worker reads, 1 MiB by
  default, `0` for no limit (#386).

### Changed

- **The CLI prints the way uv does.** `nx new`, `nx init`, `nx check`, `nx format`, `nx test`,
  `nx build`, `nx dev`, `nx start`, `nx add` and `nx skills` write one line per finished step with
  its duration, and `error:`, `warning:`, `hint:` and `cause:` lines. The build summary is a list
  instead of a tree, and the output has no check marks, arrows or warning signs (#384, #391).
- **Behaviour change: `/docs` and `/openapi.json` are served by `nx dev` only.** `useDocs` takes a
  third value, `"dev"`, the new default. A project that uses them in production sets
  `useDocs = True` (#387).
- **File routes written as the starters write them are about four times faster.**
  `def GET() -> dict[str, str]` answers 7,560 requests per second instead of 1,900 on one worker,
  and its `async` form 15,250 instead of 8,800. The bytes and the errors are the same (#392).
- **Server actions answer 9,250 requests per second instead of 6,400** on one worker (#388).

### Fixed

- **A request body over the limit is refused with a 413.** A worker read any body whole, so a few
  large posts filled its memory (#386).
- **A form posted without JavaScript no longer redirects to another site.** A `Referer` whose path
  started with `//` or `/\` sent the visitor there after the action (#385).

## [2.5.0] - 2026-11-16

### Added

- **`useORM` in `nexyconfig.py` names the ORM of a project.** `nx new` writes it for SQLModel,
  SQLAlchemy and Tortoise-ORM, and `nx migrate` reads it first. Before, `nx migrate` guessed from
  the installed packages, so a SQLAlchemy project whose environment also held `sqlmodel` got the
  SQLModel migrations. A project without the field keeps the old guess (#376).
- **The mobile menu of every starter is a modal sheet.** Tab and Shift+Tab stay inside it, Escape
  and the scrim close it, the focus goes back to the menu button, and it slides back before it
  hides. It has one close button, a title that names the dialog, and 44 px links. Widening the
  screen closes it. The same in the server, React, Preact, Solid, Vue, Svelte and plain-CSS
  starters (#377).
- **The bug report form asks for a minimal reproduction and how often the bug happens**, and the
  pull request template asks how the change was tested (#378).

### Fixed

- **SQLAlchemy migrations.** A model outside `user_model.py` is now migrated: the alembic env
  imports every `*_model.py`. The scaffolded `Base` names its constraints, so adding a foreign key
  works on SQLite and a downgrade no longer renders `drop_constraint(None)` (#376).
- **The access log writes control characters of a path as `%XX`.** A request for `/%1b[2J`
  cleared the terminal that showed the log, and `/%0aGET%20/admin` wrote a forged request line
  (#379).
- **Conduct reports go to the address that exists**: the code of conduct printed `gamil.com`
  (#378).

### Changed

- **A plain route answers about 52,000 requests per second instead of 6,000**, on 4 workers. The
  access log no longer parses Rich markup for each request, a page made as a string goes out in
  one response, and small files of `public/` are served from memory (#371, closes #369).
- **A production worker no longer loads the Vite dev proxy**, nor httpx and websockets with it:
  about 8 MB less per worker (#380).

## [2.4.1] - 2026-11-15

### Fixed

- **`nx start` refuses a project that `nx build` has not built.** It used to serve the pages without
  their layout: a 200 with `<div data-nexy-error="Layout not available"></div>`. `nx build` now
  writes `__nexy__/build.json` (Nexy version, time) once it succeeds, and a failed build leaves
  none; without that file `nx start` exits with code 1 and says to run `nx build`, in the twelve
  languages of the command line (#370).

### Changed

- **The command line reference says that `nx start` needs a build first**, with its translations.

## [2.4.0] - 2026-11-14

### Added

- **Health endpoints for load balancers and Kubernetes probes**, with `useHealth = True` in
  `nexyconfig.py`. `/health/live` answers 200 while the process answers; `/health/ready` answers
  200 once the application has started, and 503 while it starts or is asked to stop. A probe skips
  the access log, the trusted host check and the HTTPS redirect, and neither path is in the OpenAPI
  schema. Off by default: a project that does not set it keeps every path (#86).
- **A page on fetching data in a component with `useFetch`**, in the views docs.

### Fixed

- **Chrome DevTools no longer floods the dev log.** The 404 it causes on every inspected page
  (`/.well-known/appspecific/com.chrome.devtools.json`) writes no line in dev; production still logs
  every path it answers, and the probe still gets its 404 (#82). `AccessLogMiddleware` takes a
  `quiet` tuple of paths to keep out of the log.
- **A multipart form without `python-multipart` names the fix.** An action that received
  `multipart/form-data` answered a bare 500 whose traceback buried the package name; the error now
  names the package and the command, `uv add python-multipart`. A urlencoded form still needs
  nothing (#83).

### Changed

- **The docs say when a form needs `python-multipart`**, in the actions guide and the reference.
- **The health endpoint pages are translated** into every language of the docs.
- **Every text file is checked out with LF endings** (`.gitattributes`), so a clone edited on
  Windows no longer rewrites the whole tree.

- **The agent rules forbid the characters a person does not type**: em and en dashes, arrows,
  the ellipsis character, curly quotes, bullets, middle dots, check marks, box drawing and invisible
  spaces, in text and in design (a menu separator is a CSS border or gap). A test keeps them out of
  the interfaces of the docs sites and of the starters.

### Security

- **opentelemetry-api 1.45.2 and soupsieve 4.1.1** in the lock, for CVE-2026-126360 and
  CVE-2026-126190. opentelemetry-api comes with FastAPI; soupsieve only with the translator of the
  docs, a development tool.

## [2.3.0] - 2026-11-08

### Added

- **`redirect`, `permanentRedirect`, `notFound`, `forbidden` and `unauthorized`**, from `nexy` and
  `nexy.http`. One call leaves a page or answers 307/308, 404, 403 or 401 in a page, an API handler,
  a modular controller, an action or a guard. A redirect is a real redirect with no error page,
  also for an API client; a destination with a line break is refused. A `HTTPException` of 3xx
  that names a `Location` is now a real redirect too.
- **Page metadata**: `metadata = {...}` in the frontmatter, or `setMetadata(...)` for a title that
  depends on the data, and `{{ useMetadata().html() }}` in the root layout. Title and template,
  description, canonical, robots, icon, Open Graph, Twitter and extra tags; every value is
  escaped, and a request never sees the metadata of another.
- **Request hooks `useParams`, `useRequest`, `useHeaders`, `useUrl` and `useIsActive`.**
  `useParams` is the clear name of `useQuery`, which returned the path parameters and not the query
  string and stays as an alias. `useIsActive` is the server twin of the client hook, with the same
  rule, for the active link of a navigation bar.
- **A router choice in the docs sites**, like the one of the Next.js docs: *File-based* or
  *Modular*. The menu shows the pages of the chosen router and the pages both share, remembers the
  choice, and sets itself when a page of one router is opened. Both sites behave the same.
- **Two documentation sites in `sites/`**, both reading `docs/` so no text is written twice: a
  vanilla one (a Python script, plain HTML, CSS and JS, search, light and dark theme, published to
  GitHub Pages by `.github/workflows/pages.yml`) and one made with Nexy itself. Code is coloured
  when the site is built, every heading has a link, search shows the words found, there is a 404
  page that works under a project URL, and a keyboard user can skip the menu.
- **Recipes, a Python API reference and a glossary** in `docs/`. The code of the recipes (sign in
  with a session, a JSON API, a file upload) runs in the test suite, and the API page is checked
  against the exports of `nexy`, `nexy.http`, `nexy.decorators` and `nexy.testing`.
- **`UploadFile`, `File` and `Form`** in `nexy.http`.
- **`useFetch` in `@nexy/client`**, for React, Preact, Solid, Vue and Svelte. One state per URL:
  the first reader sends the request and the others reuse the answer, a refresh keeps the data
  until the new answer arrives, and two refreshes at once send one request. An error status is a
  `FetchError` with the server's detail; `refreshAll()` fetches every URL of the page again, and
  an action that revalidates dispatches `nexy:revalidate` so the data is fetched again with the
  page.
- **HEAD answers with the body of GET**, on every page and API route. A route that answered GET
  refused HEAD with 405; a route's own HEAD handler still answers first.
- **A tutorial that is a course.** Fourteen chapters, each a runnable step of the same notes app,
  from `nx new` to a React island that ticks a note without a reload; each chapter ends where the
  next one starts, and the eleven translated trees carry the same chapters.
- **A "Coming from" section**: sixteen pages mapping Astro, Django, Elysia, Express, FastAPI,
  Fastify, Flask, Hono, Laravel, NestJS, Next.js, Nuxt, Rails, Remix, Spring Boot and SvelteKit to
  Nexy.
- **A "Databases" section**: SQLite, PostgreSQL, Neon, and MySQL or MariaDB.
- **The COM brand kit and its social pipeline.** `scripts/publish_social.py` lists, checks, packs
  and rehearses a post; `scripts/make_com_media.py` draws the cards as HTML and CSS, renders them
  in Chrome at twice the size and reduces them to 1080x1350, and writes the repository banner.
  A caption that reads like every other caption, a post no network would accept, and a card whose
  text overflows or whose fonts fall back are refused.
- **`@Controller("/cats")`**: the argument of a modular controller is `path`, first and
  positional. `prefix=` still works and warns that it is deprecated; giving both is refused.

### Changed

- **The docs say where `nexy` may run.** `uvx` comes with uv and only creates a project (`new`,
  `init`): it runs in an environment with none of the project's packages, so `uvx nexy dev` failed
  on any project that needs one (an ORM, for example). Every other command runs inside the
  project's virtual environment, or through `uv run`. The README, the installation, quick start and
  tutorial pages, the CLI reference, troubleshooting, the generated project's README and its
  AGENTS.md all say so; a test refuses a page that tells to run `uvx nexy dev`.
- **`nx new` creates the first migration and the tables** when you choose an ORM and give a
  database URL, so the users page answers on the first `nexy dev`. When the database does not
  answer, it says why and lists `nexy migrate -m "create tables"` and `nexy migrate --upgrade`.
- **The dev toolbar badge shows the Nexy mark, not a letter.** The round badge now holds the
  roof-cut N of the Nexy logo, drawn as an icon.
- **The mobile menu of the starter is a sheet from the left edge.** It was a dropdown under the
  header, too small for a thumb and easy to miss. It is now a `Sheet` component, one per client
  framework plus the server-rendered header: a dialog role, a scrim, a close button, Escape, and a
  page that does not scroll behind it. The entry animation lives in the stylesheet rather than in a
  utility class: Tailwind and UnoCSS both read `globale.css`, and no utility carries keyframes.
- **The README is the front door PyPI shows**: the promise, the three doors and a measured number,
  with absolute links because PyPI renders the page outside the repository.
- **The package metadata PyPI shows** now carries a license, an author, the classifiers, the
  project URLs, and a description and keyword list a search can read (PEP 639
  `License-Expression: MIT`).
- **The plain-CSS starter's mobile menu is a sheet from the left edge too**: a modal sheet over a
  scrim, closed by its button, the scrim or Escape, with focus moved in and back and the page
  behind not scrolling. A reduced-motion preference turns the slide off.
- **The docs sites take the mobile bar and drawer of Fumadocs**: the drawer opens on the controls
  of the page, the theme switch keeps the size its knob is drawn for on a phone, and the language
  list fits in either direction.

### Fixed

- **`revalidate` in a `.nexy` page now switches the ISR cache on.** The frontmatter runs inside the
  component, so `revalidate = 60` was a local variable the router never saw and the page answered
  with no cache header. A literal `revalidate` or `metadata` is now an attribute of the module.
- **A dynamic page with `revalidate` shows its own parameter.** It was rendered with no
  parameters and all its URLs shared one cache entry; each URL is now cached on its own.
- **A client catch-all route keeps its parameter.** `[...path].tsx` and a folder such as `v1.2`
  lost everything after their first dot; only the extension is cut now.
- **Error pages match by folder.** A `notfound` page of `/blog` no longer answers `/blogger`, and
  a custom 404 page is not served to a client that asks for JSON.
- **A new project now has its migration tool.** `alembic` (SQLModel, SQLAlchemy) was never
  installed in the project, so `nx new` initialised nothing on a machine without a global Alembic.
- **Alembic sees the models.** The generated `env.py` never imported them: with SQLModel the
  migration was empty, and with SQLAlchemy it imported `Base` from a module that does not export it.
  SQLModel migrations also import `sqlmodel`, without which applying them failed.
- **`nx migrate` works with Tortoise-ORM.** It ran `aerich revision --autogenerate` and
  `aerich upgrade head`, which Aerich does not have; it also looked for an `aerich.ini` that Aerich
  never writes, and checked Tortoise URLs with SQLAlchemy. It now runs `init-db`, `migrate --name`
  and `upgrade`.
- **Tortoise with SQLite wrote `sqlite:///dev.db` in `.env`**, which Tortoise reads as `/dev.db`,
  at the root of the disk. It writes `sqlite://dev.db`.
- Two links in `docs/` pointed to headings that no longer exist; a test now checks every
  `page.md#heading` link.
- **The tests run the same on Windows, Linux and macOS.** Root-layout paths, the Windows process
  kill and the temporary paths no longer depend on the host. `nx format`, `nx check` and `nx test`
  find `ruff`, `mypy` and `pytest` next to the running Python when they are not on `PATH`.
- **CI installs the client test packages** (`npm ci` in `tests/client`). Those tests now fail, not
  skip, when Node.js 22.18 or the packages are missing.
- **No test is skipped any more**: `sqlalchemy`, `itsdangerous` and `python-multipart` joined the
  dev dependencies, and the starter and skill checks run for every framework.
- **`useSession()` answers `{}` when sessions are off.** Starlette's `request.session` asserts
  instead of raising `AttributeError`, so the `getattr` default never applied and the page
  answered 500.
- **`nx migrate` exits with the code of a failing migration tool.** The return code of alembic or
  aerich was dropped, so a migration that failed ended with exit 0 and CI took it for a success.
- **A middleware class listed bare in `useMiddlewares` is applied.** `collect_middlewares` kept
  only `(class, options)` pairs, so `useMiddlewares = [RequestIdMiddleware]`, the form the docs
  show, installed nothing.
- **`notfound.nexy`, `forbidden.nexy` and `unauthorized.nexy` stay error pages** in a project with
  a `nexyconfig.py`: loading the config rebuilt the special file names from a list that knew only
  `layout`, `errors` and `loading`, so the files were served as `/notfound`, `/forbidden` and
  `/unauthorized`.
- **SQLite migrations can add a foreign key to an existing table.** SQLite cannot alter a
  constraint, so the upgrade failed halfway: the column was added and the revision never recorded.
  `env.py` migrates SQLite in batch mode and names the SQLModel constraints, which batch mode
  needs.
- **The Alembic env imports every `*_model.py`** under `src/` when it runs, so a model added after
  init is not written as a `drop_table`; it takes the scaffold's user model when present, else the
  first `*_model.py`.
- **The translator keeps an indented code fence out of its hands.** The fence pattern was
  anchored at column zero, so a fence inside a list item travelled as prose: German turned its
  backticks into a low quote, Urdu lost one and translated the code.
- **The client bundles are built after `vite build`**, not when `vite dev` stops. Vite calls
  `closeBundle` on both, so the plugin ran a script `nexy dev` never copies and printed an
  `ERR_MODULE_NOT_FOUND` stack each time Nexy stopped Vite.
- **The API reference no longer hides a route in silence.** `nx dev` and `nx start` print, for a
  page at `/docs` or `/openapi.json`, the file and the setting to change.
- **The security page says a `.nexy` template does not escape on its own.** It read as if
  autoescape were on and `| safe` turned it off; `| e` is the author's to add, as `SECURITY.md`
  says. Translated into the eleven languages.
- **The test suite runs in English whatever the machine locale.** `NEXY_LANG=en` is set for the
  test process and the subprocesses it starts; 21 tests that read the English messages failed on
  a machine with `LANG=fr_FR.UTF-8`.

## [2.2.2] - 2026-11-05

### Fixed

- **`uvx nexy` on Python 3.15 and Windows.** `cmarkgfm` has no wheel there, so uv
  built it from source and demanded Microsoft C++ Build Tools before Nexy was
  installed at all. `markdown-it-py` replaces it: pure Python, GFM output and
  heading IDs unchanged. Raw HTML in a `.md` page is now shown as text instead of
  being dropped, and a bare `www.` address is no longer turned into a link: write
  the scheme (`https://`).
- **`mypy --strict` on Python 3.15.** The 3.15 stubs type `spec_from_loader`
  more strictly than 3.12 to 3.14; the module spec of a compiled module is now
  built by hand.
- **`uvicorn` extras** listed one by one, without `pyyaml`, which Nexy never used.

### Added

- **A GitHub release for every tag**, written after PyPI accepted the files, so
  a version nobody can install is never announced.
- **CI on a pushed branch.** `feature/*`, `fix/*`, `docs/*` and `perf/*` run the
  matrix without waiting for a pull request. When a pull request already covers
  the branch, its run is the only one.

### Changed

- **The README and the issue templates** link the published documentation
  instead of raw Markdown files and an unrelated site. Blank issues are closed:
  a question, an idea and a security report each have their own place.

## [2.2.0] - 2026-10-27

### Removed

- **The "Built with Nexy" badge** and its `useBadge` setting. The development toolbar stays
  (`useDevTools`). A `useBadge` line left in a `nexyconfig.py` is ignored.

### Changed

- **MDX is compiled by Vite only.** The Python compiler no longer parses or renders `.mdx` through
  the `.nexy` pipeline: it writes the thin wrapper that serves the route, like for `.tsx`, `.vue`
  and `.svelte`. `nx check` no longer compiles `.mdx` files.
- **The starter has a new design for every framework and both modes.** With Tailwind or UnoCSS, a
  new file-based project (React, Preact, Solid, Vue, Svelte, or server-rendered `.nexy`) gets the
  same pages written with utility classes in the idiom of its framework: a home page that confirms
  the app is running and lists the first three steps, an About page, and the same set of reusable
  components (`Button`, `Frame`, `Header`, `Footer`, `ThemeToggle` and more). The framework's own
  logo shows on the home page, and its colour is the accent. The theme switch keeps its state the
  way the framework does (a hook, a signal, a ref, a rune) instead of a global script; server pages
  use a short script inside the component that owns it. Plain CSS and the modular router keep their
  previous starter.
- **UnoCSS reads `.nexy` files** in a server project, so utility classes written in pages are
  generated.
- **The development toolbar** follows the page: white in a light theme, dark in a dark theme. Its
  close control is an icon, and the Routes tab lists the routes again.
- **Package layout**: `nexy/utils/` is now `nexy/helpers/` - a transversal
  layer with zero upward imports (`common`, `fs`, `imports`, `server`).
  All feature code moved under `nexy/modules/` (`cli`, `compiler`, `frontend`,
  `routers`, `runtime`, `i18n`, `builder`). The public facade exported by
  `nexy/__init__.py` is unchanged.
- **CLI scaffolding**: project templates (`web-fbr`, `web-modular`, `api-fbr`,
  `api-modular`, `alembic`, `_shared`) now live inside
  `nexy/modules/cli/templates/`.
- **Dev tooling**: the file watcher and `__pycache__` management moved to
  `nexy/modules/cli/devtools/` (`watcher.py`, `pycache.py`).
- **Scaffolds**: the Counter, Card, and Theme templates were rewritten -
  consistent utility classes across frameworks, explicit state hooks on
  Preact, and a table-of-contents layout for markdown pages.

### Fixed

- **`nx dev` no longer stops on a server error.** When uvicorn cannot start or crashes, dev
  reports the reason, keeps Vite and the watcher running, and starts again at the next file
  change. Only Ctrl+C stops it.
- **The development toolbar's Routes tab** printed `[object HTMLDivElement]` instead of the list.
- **Documentation that did not match the code.** A `.nexy` component renders its children with
  `<Slot />` (capital S), not `<slot />`; the MDX framework is Preact when the file imports
  `preact` and React otherwise; the README and `llms.txt` linked pages that do not exist. A
  `.nexy` component file is named in PascalCase, since it is imported as a Python module.
- **Production SSR for default exports**: the static-site generator looked up
  `<name>.default.html` while the build emits `<name>.Default.html`, so the
  server-rendered payload was silently empty for default-export routes on
  case-sensitive filesystems. The lookup now matches emitted names.
- **SSG pipeline**: React, Preact, and Solid are prerendered through per-file
  esbuild builds with a CPU-bound worker pool instead of Vite, and SSR
  failures now surface the real error in the build warning instead of a
  generic message.

### Added

- **`nx skills` and `nx new --no-agents`.** `nx new` writes `AGENTS.md` (tailored to the stack),
  `CLAUDE.md` (which imports it) and the skills that fit the project into `.agents/skills/` and
  `.claude/skills/`, the folders Codex, OpenCode and Claude Code read. `nx skills` does the same
  for an existing project and never overwrites a file or a skill of the project. The skills ship in
  the wheel.
- **A `nexy-security` skill** for dependencies, input, sessions, authorization and secrets, and
  tests that check every skill against the code (format, examples, imports, configuration fields,
  commands, paths) and every relative link of the documentation.
- **Skills for coding agents** in `skills/`: principles (order of work, KISS, SOLID, TDD, one
  function one treatment, no emoji, real SVG icons, human text), a UX and information-architecture
  audit to run before any view, and one skill each for `.nexy`, Markdown and MDX, React, Preact,
  Solid, Vue, Svelte, styling, the backend, the modular router, testing and work on the framework
  itself. An
  `AGENTS.md` snippet carries the rules to OpenCode and Codex.
- Compiler regression suites: byte-level route compile matrix (8 route
  kinds), compiler dispatch contract, markdown route compiler tests, and the
  frontend `useFF` contract tests backed by `vite_entry.normalize_ff`.

### Removed

- Dead code: the unused `BaseFrontendGenerator` abstraction, the unused
  `helpers/common/constants.py`, empty stub modules, and the `Task()`/`Job()`
  decorator stubs. Contract tests lost with the dead abstraction were ported
  to the production code they verify.

## [2.1.1] and earlier

See [GitHub releases](https://github.com/NexyPy/nexy/releases) for the
release history of versions 2.1.1 and earlier.
