// Server-side render of a whole document for client-routed (useCSR) projects.
//
// The root layout owns <html>, <head> and <body>, like Next.js: Nexy renders
// <RootLayout><NestedLayout><Page /></NestedLayout></RootLayout> here, in Node, so the first response
// already carries the real document. React and Solid then hydrate the same tree; Preact, Vue and
// Svelte build the body in the browser and swap it in.
import crypto from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
import type { ViteDevServer } from 'vite'

type Mode = {
  csr: boolean
  framework: string
  basePath?: string
  csrRoutes?: string[]
  csrLayouts?: string[]
}

export function readMode(): Mode {
  try {
    return JSON.parse(fs.readFileSync(path.resolve(process.cwd(), '__nexy__/mode.auto.json'), 'utf8'))
  } catch {
    return { csr: false, framework: '', basePath: '', csrRoutes: [], csrLayouts: [] }
  }
}

function normaliseRoute(file: string): string {
  return file.split('?')[0].replace(/\\/g, '/').replace(/^\/+/, '')
}

/** True when this route boots the client router, globally or by its own marker. */
export function isCsrRoute(mode: Mode, file: string): boolean {
  if (mode.csr) return true
  const route = normaliseRoute(file)
  return (mode.csrRoutes ?? []).some(candidate => normaliseRoute(candidate) === route)
}

function isCsrLayout(mode: Mode, file: string): boolean {
  const layout = normaliseRoute(file)
  return (mode.csrLayouts ?? []).some(candidate => normaliseRoute(candidate) === layout)
}

// Only route files may be rendered: this runs behind a dev-only endpoint.
const ROUTE_FILE = /^\/src\/routes\/[A-Za-z0-9_\-./[\]()@]+\.(tsx|jsx|vue|svelte)$/

export function assertRouteFile(file: string): void {
  if (!ROUTE_FILE.test(file) || file.includes('..')) {
    throw new Error(`Not a route file: ${file}`)
  }
}

/** Largest body the render endpoint reads: props are data for a page, not an upload. */
export const MAX_RENDER_BODY = 1_000_000

/** True for the addresses a process on this machine connects from. */
export function isLoopback(address: string | undefined | null): boolean {
  return address === '127.0.0.1' || address === '::1' || address === '::ffff:127.0.0.1'
}

function sameFile(actual: string, expected: string, platform: string): boolean {
  const a = actual.split('?')[0].replace(/\\/g, '/')
  const e = expected.split('?')[0].replace(/\\/g, '/')
  // Windows paths are case-insensitive: Vite may report `d:/app` while the process runs in `D:/app`.
  return platform === 'win32' ? a.toLowerCase() === e.toLowerCase() : a === e
}

/**
 * True when `id` (a Vite module id) owns the document of a client-routed page.
 *
 * In a client project that is `src/routes/layout.<framework>`. In a server project it is the layout
 * published as a CSR group root, so an opted route can keep its own document without turning every
 * route into a client route. `platform` only decides whether path case matters.
 */
export function isRootLayout(
  id: string,
  framework: string,
  cwd: string,
  platform: string = process.platform,
  mode: Mode = readMode()
): boolean {
  const actual = id.split('?')[0].replace(/\\/g, '/')
  if (!mode.csr && (mode.csrLayouts ?? []).length > 0) {
    return (mode.csrLayouts ?? []).some(file =>
      sameFile(actual, path.resolve(cwd, normaliseRoute(file)), platform)
    )
  }
  const expected = `${path.resolve(cwd, 'src/routes').replace(/\\/g, '/')}/layout.${framework}`
  return sameFile(actual, expected, platform)
}

/** True when a dev render request belongs to a route that owns a document in this mode. */
export function canRenderDocument(mode: Mode, request: RenderRequest): boolean {
  if (!DOCUMENT_FRAMEWORKS.includes(mode.framework)) return false
  if (mode.csr) return true
  if (request.page) return isCsrRoute(mode, request.page)
  return request.layouts.some(layout => isCsrLayout(mode, layout))
}

/** The URL a page is rendered for: what `usePathname()` and friends answer during the render. */
export type RenderLocation = { pathname: string; search: string }

export type RenderRequest = {
  page: string | null
  layouts: string[]
  props: Record<string, unknown>
  location?: RenderLocation
}

const LOCATION_KEY = '__NEXY_LOCATION__'
let renderQueue: Promise<unknown> = Promise.resolve()

/**
 * Run `render` with the request location published for the hooks of the page.
 *
 * The location is a global, so renders go one at a time: two overlapping requests must never see
 * each other's URL. Rendering is CPU work in one thread anyway, so nothing is lost.
 */
export function withLocation<T>(
  location: RenderLocation,
  params: Record<string, unknown>,
  render: () => Promise<T>
): Promise<T> {
  const strings = Object.fromEntries(
    Object.entries(params).filter(([, value]) => typeof value === 'string')
  )
  const run = async () => {
    const g = globalThis as Record<string, unknown>
    g[LOCATION_KEY] = { ...location, hash: '', params: strings }
    try {
      return await render()
    } finally {
      delete g[LOCATION_KEY]
    }
  }
  const result = renderQueue.then(run, run)
  renderQueue = result.catch(() => undefined)
  return result
}

function parseLocation(value: unknown): RenderLocation | undefined {
  if (value === undefined) return undefined
  const location = value as Record<string, unknown> | null
  if (
    location === null ||
    typeof location !== 'object' ||
    typeof location.pathname !== 'string' ||
    typeof location.search !== 'string'
  ) {
    throw new Error('"location" must be { pathname: string, search: string }')
  }
  return { pathname: location.pathname, search: location.search }
}

/** Parse and validate the JSON body of a render request. Throws on anything unexpected. */
export function parseRenderRequest(text: string): RenderRequest {
  const body = JSON.parse(text) as Record<string, unknown> | null
  if (body === null || typeof body !== 'object' || Array.isArray(body)) {
    throw new Error('The render request must be a JSON object')
  }
  const { page, layouts, props } = body
  const location = parseLocation(body.location)
  if (page !== null && typeof page !== 'string') throw new Error('"page" must be a route file or null')
  if (!Array.isArray(layouts) || layouts.some(layout => typeof layout !== 'string')) {
    throw new Error('"layouts" must be a list of route files')
  }
  if (props === null || typeof props !== 'object' || Array.isArray(props)) {
    throw new Error('"props" must be an object')
  }
  if (page) assertRouteFile(page)
  layouts.forEach(assertRouteFile)
  return (location ? { page, layouts, props, location } : { page, layouts, props }) as RenderRequest
}

type Component = (props: Record<string, unknown>) => unknown

async function load(server: ViteDevServer, file: string): Promise<Component> {
  assertRouteFile(file)
  const mod = await server.ssrLoadModule(file)
  const component = (mod as { default?: Component }).default
  // Vue single-file components export an object; every other framework exports a function.
  if (typeof component !== 'function' && (typeof component !== 'object' || component === null)) {
    throw new Error(`${file} must export a default component`)
  }
  return component
}

/** Render `<layouts><page/></layouts>` as a full HTML document. A null page renders the shell. */
export async function renderDocument(
  server: ViteDevServer,
  page: string | null,
  layouts: string[],
  props: Record<string, unknown>,
  location: RenderLocation = { pathname: '/', search: '' }
): Promise<string> {
  return withLocation(location, props, () => renderWithin(server, page, layouts, props))
}

async function renderWithin(
  server: ViteDevServer,
  page: string | null,
  layouts: string[],
  props: Record<string, unknown>
): Promise<string> {
  const framework = readMode().framework
  if (framework === 'svelte') return '<!DOCTYPE html>' + (await renderSvelte(server, page, layouts, props))

  const { createElement, renderToString } = await engine(framework)
  const chain = await Promise.all(layouts.map(file => load(server, file)))
  let node: unknown = page ? createElement(await load(server, page), props) : null
  for (let i = chain.length - 1; i >= 0; i--) {
    node = createElement(chain[i] as never, { params: props }, node as never)
  }
  return '<!DOCTYPE html>' + (await renderToString(node as never))
}

/**
 * Svelte composes layouts through `children` snippets, which have no public API outside a template.
 * A small generated component states the composition in Svelte's own syntax instead.
 */
async function renderSvelte(
  server: ViteDevServer,
  page: string | null,
  layouts: string[],
  props: Record<string, unknown>
): Promise<string> {
  const files = page ? [...layouts, page] : layouts
  files.forEach(assertRouteFile)
  const names = layouts.map((_, i) => `L${i}`)
  let markup = page ? '<Page {...props} />' : ''
  for (let i = layouts.length - 1; i >= 0; i--) markup = `<${names[i]} params={props}>${markup}</${names[i]}>`
  const imports = [...layouts.map((file, i) => `import L${i} from ${JSON.stringify(file)}`)]
  if (page) imports.push(`import Page from ${JSON.stringify(page)}`)
  const source = `<script>\n${imports.join('\n')}\nlet { props } = $props()\n</script>\n${markup}\n`

  const name = crypto.createHash('sha1').update(source).digest('hex').slice(0, 16)
  const file = `/__nexy__/documents/${name}.svelte`
  const absolute = path.resolve(process.cwd(), '.' + file)
  fs.mkdirSync(path.dirname(absolute), { recursive: true })
  if (!fs.existsSync(absolute)) fs.writeFileSync(absolute, source)

  // Loaded through Vite, like the components: both must share one copy of Svelte's server runtime.
  const { render } = (await server.ssrLoadModule('svelte/server')) as typeof import('svelte/server')
  const module = (await server.ssrLoadModule(file)) as { default: never }
  // Svelte brackets its output with hydration markers; the browser never hydrates it.
  return render(module.default, { props: { props } }).body.replace(/^<!--\[-->/, '').replace(/<!--\]-->$/, '')
}

type Engine = {
  createElement: (type: never, props: Record<string, unknown> | null, ...children: never[]) => unknown
  renderToString: (node: never) => string | Promise<string>
}

/** Frameworks whose root layout can own the document, with the pair that renders them in Node. */
export const DOCUMENT_FRAMEWORKS = ['react', 'solid', 'preact', 'vue', 'svelte']

async function engine(framework: string): Promise<Engine> {
  if (framework === 'solid') {
    // Solid renders a thunk; components are created lazily so they run inside the render root.
    const { createComponent, renderToString } = await import('solid-js/web')
    type Thunk = () => unknown
    const createElement = (type: never, props: Record<string, unknown> | null, child?: unknown) => {
      return () =>
        createComponent(type, {
          ...props,
          get children() {
            return typeof child === 'function' ? (child as Thunk)() : child
          }
        })
    }
    return { createElement: createElement as never, renderToString: renderToString as never }
  }
  if (framework === 'preact') {
    const { h } = await import('preact')
    const { renderToString } = await import('preact-render-to-string')
    return { createElement: h as never, renderToString: renderToString as never }
  }
  if (framework === 'vue') {
    // Like Solid, Vue renders from a function so components run inside the render. A layout receives
    // the route params as its attributes, exactly as the browser passes them.
    const { h, createSSRApp } = await import('vue')
    const { renderToString } = await import('vue/server-renderer')
    type Thunk = () => unknown
    const createElement = (type: never, props: Record<string, unknown> | null, child?: unknown) => {
      const attrs = props && 'params' in props ? (props.params as Record<string, unknown>) : props
      return () =>
        h(type, attrs, {
          default: () => (typeof child === 'function' ? (child as Thunk)() : child)
        })
    }
    return {
      createElement: createElement as never,
      renderToString: (node: never) => renderToString(createSSRApp({ render: node as never }))
    }
  }
  if (framework !== 'react') throw new Error(`The root layout cannot own the document with ${framework}`)
  const { createElement } = await import('react')
  const { renderToString } = await import('react-dom/server')
  return { createElement: createElement as never, renderToString: renderToString as never }
}

type ClientRoute = { path: string; file: string; layouts?: string[] }

function joinPathnames(base: string, value: unknown): string {
  if (value === undefined || value === null) return base
  if (Array.isArray(value)) {
    const rest = value.map(part => String(part)).join('/')
    return base.replace(/\{[^}]+\}$/, '').replace(/\/$/, '') + '/' + rest.replace(/^\//, '')
  }
  const str = String(value)
  if (base.includes('{')) {
    // Replace the last dynamic segment or the catch-all
    if (base.includes('{...')) {
      const prefix = base.split('{...')[0].replace(/\/$/, '')
      return (prefix + '/' + str.replace(/^\//, '')).replace(/\/+/g, '/').replace(/\/$/, '') || '/'
    }
    return base.replace(/\{[^}]+\}$/, str.replace(/^\//, '').replace(/\/$/, ''))
  }
  return str.startsWith('/') ? str : '/' + str
}

function buildPathname(route: ClientRoute, params: Record<string, unknown> | undefined): string {
  let pathname = route.path
  if (!params) return pathname
  for (const [key, value] of Object.entries(params)) {
    const pattern = `{${key}}`
    if (pathname.includes(pattern)) {
      pathname = pathname.replace(pattern, String(value))
      continue
    }
    const catchAll = `{...${key}}`
    if (pathname.includes(catchAll)) {
      const rest = Array.isArray(value) ? value.map(String).join('/') : String(value)
      const prefix = pathname.split(catchAll)[0].replace(/\/$/, '')
      pathname = (prefix + '/' + rest.replace(/^\//, '')).replace(/\/+/g, '/')
      continue
    }
  }
  pathname = pathname.replace(/\/+/g, '/')
  if (pathname.length > 1 && pathname.endsWith('/')) pathname = pathname.slice(0, -1)
  return pathname || '/'
}

// The function may be async, as in Next.js: a Promise is awaited, never taken as an empty list.
async function getStaticParamsForRoute(
  route: ClientRoute,
  mod: Record<string, unknown>
): Promise<Array<Record<string, unknown>> | null> {
  const fn =
    (mod as any).getStaticPaths ||
    (mod as any).generateStaticParams ||
    (mod as any).getStaticParams
  if (typeof fn !== 'function') return null
  const result = await fn()
  if (!Array.isArray(result)) return []
  return result.map((item: unknown) => {
    if (item && typeof item === 'object' && !Array.isArray(item)) {
      return (item as Record<string, unknown>).params ?? (item as Record<string, unknown>)
    }
    return item as Record<string, unknown>
  })
}

function staticFilePath(route: ClientRoute, pathname: string): string {
  const base = route.file.replace(/\.(tsx|jsx|vue|svelte)$/, '')
  if (pathname === '/') {
    return base + '/index.html'
  }
  const suffix = pathname.replace(/^\//, '')
  return base + '/' + suffix + '.html'
}

/** Pre-render every client route to `__nexy__/client/static/**` for production. */
export async function writeDocuments(): Promise<number> {
  const mode = readMode()
  if (!DOCUMENT_FRAMEWORKS.includes(mode.framework)) return 0
  if (!mode.csr && !(mode.csrRoutes ?? []).length) return 0

  const routesFile = path.resolve(process.cwd(), '__nexy__/src/routes.client.auto.ts')
  const { NEXY_ROUTES } = (await import(pathToFileURL(routesFile).href)) as { NEXY_ROUTES: ClientRoute[] }
  const routes = NEXY_ROUTES.filter(route =>
    /\.(tsx|jsx|vue|svelte)$/.test(route.file) && isCsrRoute(mode, route.file)
  )

  process.env.NEXY_RENDER_ONLY = '1'
  const { createServer } = await import('vite')
  const server = await createServer({
    configFile: path.resolve(process.cwd(), 'vite.config.ts'),
    server: { middlewareMode: true, hmr: false, watch: null, ws: false },
    appType: 'custom',
    logLevel: 'error',
    // Rendering only: no dependency pre-bundling, which would still be running at exit.
    optimizeDeps: { noDiscovery: true, include: [] }
  })

  let written = 0
  try {
    for (const route of routes) {
      const dynamic = route.path.includes('{')
      if (!dynamic) {
        const html = await renderDocument(
          server,
          route.file,
          route.layouts ?? [],
          {},
          { pathname: route.path, search: '' }
        )
        const out = path.resolve(
          process.cwd(),
          '__nexy__/client/static' + route.file.replace(/\.(tsx|jsx|vue|svelte)$/, '.document.html')
        )
        fs.mkdirSync(path.dirname(out), { recursive: true })
        fs.writeFileSync(out, html)
        written++
        continue
      }

      let staticParams: Array<Record<string, unknown>> | null = null
      try {
        const mod = (await server.ssrLoadModule(route.file)) as Record<string, unknown>
        staticParams = await getStaticParamsForRoute(route, mod)
      } catch {
        staticParams = null
      }

      if (staticParams && staticParams.length > 0) {
        for (const params of staticParams) {
          const pathname = buildPathname(route, params)
          const html = await renderDocument(server, route.file, route.layouts ?? [], params, {
            pathname,
            search: ''
          })
          const out = path.resolve(process.cwd(), '__nexy__/client/static' + staticFilePath(route, pathname))
          fs.mkdirSync(path.dirname(out), { recursive: true })
          fs.writeFileSync(out, html)
          written++
        }
      }

      // Every dynamic route keeps its shell: the server falls back to it for a path not listed.
      // The build cannot know that path, so the layout sees the root instead of the route pattern.
      const html = await renderDocument(
        server,
        null,
        route.layouts ?? [],
        {},
        { pathname: '/', search: '' }
      )
      const out = path.resolve(
        process.cwd(),
        '__nexy__/client/static' + route.file.replace(/\.(tsx|jsx|vue|svelte)$/, '.shell.html')
      )
      fs.mkdirSync(path.dirname(out), { recursive: true })
      fs.writeFileSync(out, html)
      written++
    }
  } finally {
    await server.close()
  }
  return written
}

// --- Client build of Vue and Svelte root layouts ---------------------------------------------------
//
// Neither framework can create <html>, <head> or <body> in the browser (they build markup with a
// template element, whose parser drops those tags). The server renders the complete document; the
// browser only builds what lives inside <body>. This strips the three tags from the client build of
// the root layout so it compiles to that body content.

type Kind = 'vue' | 'svelte'

/** Index just after the `>` that closes the tag opened at `start`, skipping quotes and braces. */
function tagEnd(source: string, start: number): number {
  let quote = ''
  let depth = 0
  for (let i = start; i < source.length; i++) {
    const ch = source[i]
    if (quote) {
      if (ch === quote) quote = ''
    } else if (ch === '"' || ch === "'") {
      quote = ch
    } else if (ch === '{') {
      depth++
    } else if (ch === '}') {
      depth = Math.max(0, depth - 1)
    } else if (ch === '>' && depth === 0) {
      return i + 1
    }
  }
  return source.length
}

function removeTags(source: string, name: string, withContent: boolean): string {
  const open = new RegExp(`<${name}(?=[\\s>/])`, 'g')
  const close = `</${name}>`
  let out = ''
  let last = 0
  for (let match = open.exec(source); match; match = open.exec(source)) {
    let end = tagEnd(source, match.index)
    if (withContent) {
      const closing = source.indexOf(close, end)
      if (closing !== -1) end = closing + close.length
    }
    out += source.slice(last, match.index)
    last = end
    open.lastIndex = end
  }
  out += source.slice(last)
  return withContent ? out : out.split(close).join('')
}

function stripMarkup(markup: string): string {
  return removeTags(removeTags(markup, 'html', false), 'body', false)
}

/** Source of a root layout for the browser: <html>, <head> and <body> removed. */
export function stripDocumentTags(source: string, kind: Kind): string {
  if (kind === 'svelte') {
    // The component script and style blocks stay; only the markup around them is rewritten.
    // A block ends at `</script >`, or `</script foo>`, too: anything up to the `>`.
    const blocks = /(<script[\s\S]*?<\/script\b[^>]*>|<style[\s\S]*?<\/style\b[^>]*>)/gi
    const parts = removeTags(source, 'head', true).split(blocks)
    return parts.map(part => (/^<(script|style)[\s>]/i.test(part) ? part : stripMarkup(part))).join('')
  }
  const start = source.indexOf('<template')
  const end = source.lastIndexOf('</template>')
  if (start === -1 || end === -1) return source
  const innerStart = tagEnd(source, start)
  const markup = removeTags(source.slice(innerStart, end), 'head', true)
  return source.slice(0, innerStart) + stripMarkup(markup) + source.slice(end)
}
