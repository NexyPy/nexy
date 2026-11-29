"""Which framework route groups are client-routed in the current project.

A server project can opt one route into CSR. The build needs that list: it writes a client entry for
the opted routes and renders their documents, while every other route stays a server page.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from nexy.core.config import Config
from nexy.modules.compiler.route_mode import route_is_csr
from nexy.modules.frontend.constants import NAVIGABLE_EXTS
from nexy.modules.frontend.layout_chain import framework_layout_chain


@dataclass(frozen=True)
class CsrGroups:
    """Framework route files that boot the client, and the layouts that own their documents."""

    routes: tuple[str, ...]
    layouts: tuple[str, ...]


def csr_groups() -> CsrGroups:
    """Collect the CSR route groups under the configured router directory."""
    Config()
    root = Path(Config.ROUTER_PATH)
    if not root.is_dir():
        return CsrGroups((), ())
    routes: set[str] = set()
    layouts: set[str] = set()
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in NAVIGABLE_EXTS:
            continue
        route = "/" + path.as_posix()
        if _is_layout(path):
            if route_is_csr(path):
                layouts.add(route)
            continue
        if not (bool(Config.useCSR) or route_is_csr(path)):
            continue
        routes.add(route)
        layouts.update(framework_layout_chain(path, root))
    return CsrGroups(tuple(sorted(routes)), tuple(sorted(layouts)))


def _is_layout(path: Path) -> bool:
    """A framework layout file is not a page, even when it carries the CSR marker."""
    return path.name.lower().startswith("layout.")
