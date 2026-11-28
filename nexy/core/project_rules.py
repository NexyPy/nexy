"""Consistency between the rendering mode and the files under ``src/routes/``.

``useCSR`` sets the project default. A server-mode project can still opt one route into client
navigation with ``csr = True`` or a ``@nexy csr`` marker; the route's directory must then hold no
``.nexy`` page. A fully client project keeps its stricter rule: no ``.nexy`` route at all. ``.py``
files are API handlers in both modes.
"""

from __future__ import annotations

from pathlib import Path

from nexy.core.config import Config
from nexy.modules.compiler.route_mode import route_is_csr

_CLIENT_ROUTE_SUFFIXES = (".tsx", ".jsx", ".vue", ".svelte")
_LIST_LIMIT = 5


def _route_files(routes: Path) -> list[Path]:
    """Every file under *routes* that is not hidden by a leading ``_`` or ``.``."""
    found: list[Path] = []
    for path in sorted(routes.rglob("*")):
        relative = path.relative_to(routes).parts
        if path.is_file() and not any(part.startswith(("_", ".")) for part in relative):
            found.append(path)
    return found


def _names(routes: Path, files: list[Path]) -> str:
    shown = [file.relative_to(routes).as_posix() for file in files[:_LIST_LIMIT]]
    more = len(files) - len(shown)
    return ", ".join(shown) + (f" and {more} more" if more > 0 else "")


def _csr_problem(routes: Path, files: list[Path]) -> list[str]:
    """``useCSR = True``: no ``.nexy`` view may be a route."""
    views = [file for file in files if file.suffix == ".nexy"]
    if not views:
        return []
    return [
        "useCSR = True means client routes only, but these .nexy files are in "
        f"{Config.ROUTER_PATH}/: {_names(routes, views)}. Write them as framework "
        "components (the root layout.tsx owns the HTML document), or set useCSR = False."
    ]


def _owns_a_csr_route(layout: Path, opted: list[Path]) -> bool:
    """A layout may own the document of a marked route in its directory or a child directory."""
    return any(layout.parent == page.parent or layout.parent in page.parents for page in opted)


def _mixed_files(routes: Path, files: list[Path], opted: list[Path]) -> list[str]:
    """A CSR route and a .nexy page cannot live in the same route directory."""
    nexy = [file for file in files if file.suffix == ".nexy"]
    siblings = [file for file in nexy if any(file.parent == page.parent for page in opted)]
    if not siblings:
        return []
    shown = [file for file in [*opted, *siblings] if file.parent == siblings[0].parent]
    return [
        f"{_names(routes, shown)}: a CSR route and a .nexy page share a directory. "
        "Move the .nexy page to another directory or write the route as a .nexy page."
    ]


def _server_problem(routes: Path, files: list[Path]) -> list[str]:
    """``useCSR = False``: only marked client routes and their layouts may be routes."""
    clients = [file for file in files if file.suffix in _CLIENT_ROUTE_SUFFIXES]
    if not clients:
        return []
    opted = [file for file in clients if route_is_csr(file)]
    valid = [file for file in clients if file in opted or _owns_a_csr_route(file, opted)]
    invalid = [file for file in clients if file not in valid]
    if invalid:
        return [
            "useCSR = False means server-rendered pages, but these client files are in "
            f"{Config.ROUTER_PATH}/: {_names(routes, invalid)}. Mark a route with "
            "'@nexy csr' to opt it into client navigation, move components to src/components/, "
            "or set useCSR = True for client routes."
        ]
    return _mixed_files(routes, files, opted)


def project_problems(root: Path | None = None) -> list[str]:
    """Human-readable problems, empty when the project respects its mode."""
    Config()
    routes = (root or Path.cwd()) / Config.ROUTER_PATH
    if not routes.is_dir():
        return []
    files = _route_files(routes)
    return _csr_problem(routes, files) if Config.useCSR else _server_problem(routes, files)
