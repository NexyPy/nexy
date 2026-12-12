---
name: nexy-principles
description: The rules for every task in a Nexy project or in Nexy itself - order of work, KISS, SOLID, test first, one function one treatment, no emoji, real SVG icons, human text, human-centred information architecture. Load it before writing or changing any code.
---

# Principles

## Order of work

1. **Audit the experience first when the change has a view.** A view is a page, a component, a
   form, a message, an error. Answer who uses it, what they came to do and how the information is
   organised for them, and write the answers down before touching code. The full audit is below.
   No view, no audit.
2. **Write the test that fails** (red). One behaviour, one assertion, named
   `test_<thing>_<scenario>`.
3. **Write the least code that passes** (green).
4. **Refactor** while the tests stay green.
5. **Run the gates** below. Report failures as they are.

Skipping step 1 or 2 is the most common way to produce code that works and is still wrong.

## Done means tested, measured and checked

No line ships without a test that runs it. A change is done only when all of this is true:

- **Every added line runs in a test**, and every branch it opens (each side of an `if`, each
  `except`) is taken by one. The failure paths count: the refused input, the missing tool, the
  timeout. A total coverage figure is not enough, because it hides the new lines that no test
  runs.
- **Security has its own tests.** Each input a person or another site controls has a test that
  sends the hostile value and asserts the refusal: a path that climbs out of its folder, a body
  over the limit, a redirect to another site, a call from another origin. The security scanner
  reports nothing new.
- **Speed is measured, not assumed.** A change on a hot path (a request, a render, a startup)
  comes with its number before and after, and a budget test keeps it there. A budget compares
  with a baseline measured in the same run, so it does not depend on the machine.
- **Each test runs once and fast.** It sets up its own data and leaves nothing behind for the next
  one, and it does not sleep while waiting for something. A slow test is a test that gets skipped.
- **The code is ready to reuse.** It has one job, a name that says it, and no copy of code that
  already exists.
- **The gates pass**, and the report quotes what they printed.

## Testing, test first

### The loop

1. **Red.** Write one test for one behaviour. Run it and watch it fail for the right reason.
2. **Green.** Write the least code that passes.
3. **Refactor.** Clean up while the test stays green.

One assertion per test. Name it `test_<thing>_<scenario>`. A test that cannot fail proves nothing.

### What to use

| You test | With |
|---|---|
| A page or an API route | `TestClient(app)` from `fastapi.testclient`, `from nexy.app import app` |
| A fresh configuration | `TestClient(AppServer().run())` from `nexy.modules.routers.app` |
| An action | call the function directly; read the generated path from the page for the HTTP test |

<!-- nexy:nexy -->
A `.nexy` component renders in a test with `nexy.testing.render("src/components/button.nexy",
label="Save")`.
<!-- /nexy:nexy -->
<!-- nexy:web -->
A client component is tested with vitest and the testing library of the framework (`nx test
--client`).
<!-- /nexy:web -->

Run pytest from the project root: `nexyconfig.py` is read from the working directory.

```python
from fastapi.testclient import TestClient

from nexy.app import app


def test_home_shows_the_running_message():
    response = TestClient(app).get("/")
    assert "Your app is running" in response.text
```

Assert what a person would notice: the status, the heading, the message, the link. Not the markup
around it.

### Test the experience, not only the code

<!-- nexy:web -->
For a view, the audit brief (see the UX audit below) gives the tests: the
empty state, the error message, the primary action, the label of the button. If the brief says an
error explains what to do, assert that sentence.
<!-- /nexy:web -->

### Gates

Run them in this order and fix the first failure before moving on.

```bash
nx check                  # mypy and tsc
nx test                   # pytest
nx test --client          # adds vitest
nx build                  # fails on a compile error
```

In the Nexy repository itself, use `python scripts/verify.py`.

### Reporting

Say what you ran and what it printed. A failing gate is reported with its output, not summarised
away. Something you did not run is reported as not run.

## Code

**KISS.** The simplest code that works wins. No abstraction for a case that does not exist yet, no
clever one-liner, no option nobody asked for.

**One function, one treatment.** A function does one thing and its name is a verb that says which:
`parse_header`, `render_row`, `save_user`. If the name needs "and", split it. Aim for fewer than 20
lines.

**One class, one intention.** A class exists for one reason you can say in one sentence. A parser
parses, a builder builds, a router routes. Aim for fewer than 10 methods. Depend on a `Protocol`,
not on a concrete class, and pass collaborators in rather than creating them inside.

**One folder, one set of intentions.** A folder gathers files that serve related intentions and is
named after that intention (`billing/`, `routing/`, `theme/`). Never `utils/`, `misc/`, `common2/`.
When a folder mixes two intentions, split it.

**SOLID in practice.** One reason to change per unit. Extend by adding, not by editing a switch.
Small interfaces. Code against abstractions.

**No duplication.** The second copy is a signal; the third is a bug. Extract after the second, not
before.

**Names.** English, complete words, no abbreviations a newcomer would have to guess. A comment says
why, never what.

## Zero emoji

No emoji in code, comments, UI text, terminal output, logs, documentation or commit messages. Status
is carried by words and by colour with a text label, not by a pictograph.

## Characters a person does not type

A keyboard has a hyphen, straight quotes and three dots. A language model reaches for characters
people rarely type, and readers have learned to spot them. Pangram measured some of them hundreds of
times more often in model text than in human text (box drawing about 940 times, the almost-equal
sign 241 times, the warning sign 57, the right arrow 48), and the em dash shows up about 17 times per
10,000 words of model text against 2 for people. None of them is proof on its own, but together
they make a page read as generated. So none of them is written, by an agent or a person, in code,
comments, UI text, terminal output, logs, documentation, commit messages, pull requests, issues, or
in a reply to the user.

| Do not write (code point) | Name | Write instead |
| --- | --- | --- |
| U+2014 | em dash | a comma, a colon, parentheses, or two sentences |
| U+2013 | en dash | a hyphen, or "to" for a range: `1-5`, "Monday to Friday" |
| U+2192, U+2190, U+21D2 | arrows | "to", "then", "becomes"; in a UI, an SVG icon |
| U+2026 | ellipsis character | three dots `...`, or finish the sentence |
| U+201C, U+201D, U+2018, U+2019 | curly quotes | straight quotes `"` and `'` |
| U+2022, U+00B7 | bullet, middle dot | a Markdown list; in a UI, a gap or a border in CSS |
| U+2248, U+00D7 | almost equal, times | "about", "x" or "by": `1080x1350` |
| U+2713, U+2714, U+2717, U+26A0, U+2605 | check marks, ballot x, warning sign, star | a word ("ok", "warning"), or an SVG icon |
| U+2500, U+2502, U+251C, U+2514 | box drawing | plain text, or a list of paths |
| U+00A0, U+200B, U+200C, U+200D, U+FEFF | no-break and zero-width spaces | a normal space, or nothing |

**The design follows the same rule.** A separator in a menu, a breadcrumb or a footer is a CSS
border or a `gap`, never a dash, an arrow or a middle dot in the markup, nor in `content:` of a
pseudo-element. This holds for the mobile menu and drawer as much as for the desktop: an "open"
or "back" arrow, a close cross and a check mark are SVG icons with an accessible name.

**Two exceptions only.**

- A code block that reproduces real output keeps it as it is: the output of `tree`, a log line
  copied from a tool.
- A translated page follows the typography of its language: the dash of Russian (`Файл — это`),
  the quotes of French (`« »`), German (`„ “`) or Chinese (`“ ”`). The English source still uses
  none of these.

## Icons are real SVG

Every icon is an SVG: an inline component with a `path`, or a file in `public/`. Never an emoji, a
unicode symbol used as a picture (arrows, check marks, crosses), or an icon font loaded for one
glyph. Icons are decorative (`aria-hidden="true"`) or carry an accessible name.

## Text is for humans

- Say what happens, in plain verbs, in sentence case: "Save changes", not "Submit".
- An action keeps one name everywhere: the button "Publish" leads to "Published".
- An error says what went wrong and what to do next. It does not apologise and it is never vague.
- An empty screen invites an action. It does not explain the framework.
- Write for the person using the product, not for the person who built it. "Your app is running",
  not "FastAPI ASGI server bound to 0.0.0.0".
- English by default. User-facing strings of the command line go through the translator.

## Information architecture, centred on people

Organise by what people come to do, not by how the code is organised.

- Group by task and by the words people use. Rename anything they would not say aloud.
- One page, one job. One heading per idea. The most important thing comes first.
- Keep navigation shallow: three levels is a ceiling, not a target.
- URLs, titles, labels and headings agree with each other.
- Every list has an order that means something (importance, time, alphabet), not insertion order.
- Write so search finds the page: the title and the headings are the words a person types, the first
  sentence answers them, the slug repeats them. One page per question.

<!-- nexy:web -->
## UX and information-architecture audit

Run this before code. It takes minutes and prevents rebuilding. Write the answers down, in the
conversation or in the pull request, in plain language.

### 1. Frame

Answer in one sentence each.

- **Who** arrives here, and in what state (new, hurried, returning, on a phone)?
- **What job** do they come to do? Phrase it as their goal, not as a feature.
- **What would make them leave** without doing it?
- **What is the one thing** this view must make easy?

If you cannot answer, stop and ask. A view without a job is decoration.

### 2. Information architecture

- List what the person needs to see, then **order it by importance to them**.
- **Name things with their words.** Replace internal terms (handler, route, island, slot) with what
  the person would say.
- **Group by task**, not by data type or by file.
- **One page, one job.** If a page has two jobs, it is two pages or one job is secondary.
- **Depth.** Can they reach the goal in three steps or fewer from where they land?
- **Wayfinding.** The title, the heading, the navigation label and the URL agree.
- **Content budget.** Cut every block that does not serve the job. The page that remains should feel
  inevitable.

### 3. States

Design all of them, not only the happy one.

| State | Ask |
|---|---|
| First visit, empty | What is the one action to take? |
| Loading | Is there something useful to show before the data arrives? |
| Error | Does it say what happened and what to do next? |
| Success | Does it confirm in the words of the action? |
| Offline or slow | What still works? |
| Long or odd content | Names that wrap, 200 items, none |

### 4. Interaction

- Primary action is visible, singular and labelled with a verb that says what happens.
- Destructive actions are reversible or confirmed, and look different from safe ones.
- Feedback within 100 ms: a pressed state, a spinner, a disabled button.
- Keyboard: every action is reachable in a sensible order, focus is visible, and nothing traps it.
- Touch targets are at least 44 px on a phone.

### 5. Quality floor

- Contrast meets WCAG AA (4.5:1 text, 3:1 large text and icons).
- Semantic HTML first: `button` for actions, `a` for navigation, labels on every field, one `h1`.
- Works without a mouse and at 320 px wide. Motion respects `prefers-reduced-motion`.
- Icons are SVG, text is human, there is no emoji (see the rules above).

### 6. Output

Finish with a brief of five lines or fewer:

```text
Who:        <one line>
Job:        <one line>
Structure:  <the order of what is on the page and why>
States:     <the ones that need design>
Cut:        <what was left out on purpose>
```

Then continue with the test (see the testing section above). Return to this brief when
a choice is unclear: the answer is whatever serves the job.
<!-- /nexy:web -->

## Commits

Conventional Commits: `feat:`, `fix:`, `docs:`, `refactor:`, `perf:`, `test:`, `chore:`. The message
says why. AI tools never appear as author or co-author: no `Co-authored-by`, no "Generated with"
footer.

**One commit, one unit: a function, a logic, or a structure, never two at once.**

- *A function*: the function, its test, and its doc line.
- *A logic*: one behaviour or bug fix, with the test that proves it.
- *A structure*: one move, rename or split that changes no behaviour.

A refactor and a feature never share a commit: a reviewer must be able to read one intention per
commit, and revert it alone. If a change needs two of them, make two commits.
