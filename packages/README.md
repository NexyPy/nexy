# packages/

Monorepo workspace for Nexy sub-packages.

Each subdirectory under `packages/` is an independent, versionable Python package
that can be consumed by Nexy projects or by the framework itself. This keeps the
core `nexy/` package lean while optional integrations (ORMs, auth, deployment
targets, ...) live here as separate distributables.

## Layout

```text
packages/
  <package-name>/
    pyproject.toml
    src/
      <package_name>/
        __init__.py
    tests/
    README.md
```

## Wiring a new package

1. Create `packages/<package-name>/pyproject.toml` with a `[project]` table.
2. Add `packages/<package-name>` to `[tool.uv.workspace] members` in the root
   `pyproject.toml`.
3. Install it in dev mode from the project root:

```bash
uv pip install -e packages/<package-name>
```

## Rules

- One responsibility per package: an ORM integration, an auth provider, a
  deployment adapter, never two at once.
- Every public function is covered by tests under `packages/<package-name>/tests/`.
- Code and identifiers in English. User-facing docs may be translated under
  `docs/<code>/` as for the rest of the project.
