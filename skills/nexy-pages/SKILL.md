---
name: nexy-pages
description: How to write page files in Nexy - frontmatter, props, Jinja2 templates, components, hooks, islands, styles and layouts for server-rendered pages, and Markdown or MDX content pages. Load it for any page, layout or component, and for any content page.
---

# Pages

<!-- nexy:nexy -->
## `.nexy` files

A `.nexy` file is a component: Python on top, HTML in the middle, CSS at the bottom.

```nexy
---
from "@/components/card.nexy" import Card
from nexy import usePathname

title: prop[str] = "Untitled"
pathname = usePathname()
---
<Card title="Hello">
  <p>You are on {{ pathname }}</p>
</Card>

<style>
  p { max-width: 60ch; }
</style>
```

## Frontmatter

Everything between the two `---` lines is Python. Imports resolve at compile time. The rest runs on
every request.

- `name: prop[type] = default` declares a property. No default means the parent must pass it.
- Declare every property you use: an undeclared variable renders as an empty string.
- `revalidate = 60` caches the page with stale-while-revalidate (ISR).
- Keep side effects inside functions. No file handle, connection or network call at the top level.

## Template

HTML with Jinja2: `{{ value }}`, `{% for %}`, `{% if %}`.

- Autoescaping is **on**. Components, `children` and `<Slot />` are markup; `| safe` is for HTML you rendered yourself.
- Wrap JavaScript that contains `{{` or `{%` in `{% raw %}...{% endraw %}`.

## Components

An imported name that starts with an uppercase letter is a tag. Attributes become keyword
arguments. Children go through `<Slot />` (capital S) in the child and `{{ children }}` in a layout.

A built-in helper tag (`Link`, `Image`, `Audio`, `Video`, `Import`) is always self-closing; content
goes through its `children` argument.

One component per file, and the file name is the component name: `CopyChip.nexy` holds `CopyChip`.
A component is imported as a Python module, so its file name has no hyphen (`copy-chip.nexy` fails
to compile), and it starts with a capital letter in PascalCase.

Pass a computed value with Jinja inside the attribute: `<Icon path="{{ icon }}" size="{{ size }}" />`.
A bare name (`path=icon`) is the text "icon", not the variable. For a CSS class use the prop
`class_name`, because `class` is a Python keyword.

## Hooks

Hooks read the current request and only work while one is handled.

| Hook | Returns |
|---|---|
| `usePathname()` | request path |
| `useSearchParams()` | query string, first value per key |
| `useQuery()` | dynamic path parameters |
| `useCookies()` | cookies |
| `useSession()` | the session dict; needs `useSession` in config |
| `useToc()` | table of contents HTML of the page |

## Islands

A client component imported in a `.nexy` page is an island: the server renders it, the browser
makes it interactive. `directive` says when.

```nexy
<Counter directive="client:visible" />
```

Use the default for content above the fold, `client:visible` below it, `client:idle` for
non-essential widgets, `client:media` for desktop-only. Do not use `client:only`: the runtime skips
it, so the component never mounts. `directive` and `media` are consumed by Nexy and not passed as
props.

## Styles

`<style>` is emitted with the page and is **not scoped**. Prefix class names. In a project that uses
Tailwind or UnoCSS, write utility classes in the template and keep `<style>` for what utilities
cannot express (see `nexy-styling`).

## Layout

`layout.nexy` is the root of the document in server mode:

```nexy
---
children: prop[NexyElement]
---
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>My app</title>
</head>
<body>
  {{ children }}
</body>
</html>
```

For the experience of the page, see the UX audit in `nexy-principles` first.
<!-- /nexy:nexy -->

## Markdown and MDX

| Format | Use it for | Compiled by |
|---|---|---|
| `.md` | pure content | Nexy, at request time, with GFM |
| `.mdx` | content with components | **Vite**, through the framework route pipeline |

## `.md`

Nexy renders `.md` files, adds heading ids, derives a table of contents and wraps the page in the
nearest `layout.*`. Frontmatter is not Python.
<!-- nexy:nexy -->
When a page needs server logic, write a `.nexy` page.
<!-- /nexy:nexy -->

## `.mdx`

An `.mdx` file is a framework route (React or Preact). The Python side only writes a thin wrapper
module that serves it; Vite compiles the MDX and the build pre-renders it to HTML.

- Never compile, render or transform MDX in Python. If a task seems to need it, the task belongs in
  `nexy/modules/frontend/` (TypeScript), not in the compiler.
- It needs optional packages in the project: `@mdx-js/rollup`, `remark-gfm` and `@mdx-js/react`
  (`@mdx-js/esbuild` for the build).
- The framework is detected from the imports: Preact when the file imports `preact`, React
  otherwise.

## Write for readers

Run the UX audit in `nexy-principles` for content pages too: one page, one job, the answer
first, headings that are questions or tasks a person would recognise, and a title that matches the
link that leads to it.

Search is a reader too. The title is the question people type, the first paragraph answers it in one
sentence (the docs sites publish it as the description, cut at 200 characters), the headings reuse
those words, and the slug says the same. One question, one page: a second page on the same words
competes with the first.
