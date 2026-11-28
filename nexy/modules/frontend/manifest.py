import re
from pathlib import Path

from nexy.core.config import Config
from nexy.helpers.common.json import to_json_literal
from nexy.helpers.fs.path import PathUtil
from nexy.modules.compiler.route_mode import route_is_csr
from nexy.modules.frontend.constants import NAVIGABLE_EXTS
from nexy.modules.frontend.layout_chain import framework_layout_chain


def navigable_entries(entries: list[dict[str, object]]) -> list[dict[str, object]]:
    """Framework components the router can render, plus .nexy pages that opted into CSR."""
    return [
        entry
        for entry in entries
        if str(entry["file"]).endswith(NAVIGABLE_EXTS)
        or (entry.get("csr") is True and str(entry["file"]).endswith(".nexy"))
    ]


def collect_route_names() -> tuple[set[str], set[str]]:
    """(layout names, special names) recognized by the router, lowercased."""
    active_exts = set(Config.ROUTE_FILE_EXTENSIONS)
    layout_names = {n.lower() for n in Config.LAYOUT_FILE_NAMES}
    layout_names |= {"layout" + e.lower() for e in active_exts}
    special_names = {
        n.lower()
        for n in [
            *Config.NOTFOUND_FILE_NAMES,
            *Config.ERROR_FILE_NAMES,
            *Config.LOADING_FILE_NAMES,
        ]
    }
    special_names |= {"notfound" + e.lower() for e in active_exts}
    special_names |= {"errors" + e.lower() for e in active_exts}
    special_names |= {"loading" + e.lower() for e in active_exts}
    return layout_names, special_names


def file_to_url(path: Path, routes_root: Path) -> tuple[str, bool]:
    rel = path.relative_to(routes_root).as_posix()
    stem = rel.rsplit(".", 1)[0]
    optional = False
    if stem.endswith("/index") or stem == "index":
        stem = stem[: -len("/index")] if len(stem) > len("/index") else ""
    # Optional catch-all [[...slug]] must be replaced before [...slug].
    if re.search(r"\[\[\.\.\.[^\]]+\]\]", stem):
        optional = True
    url = "/" + stem
    url = re.sub(r"\[\[\.\.\.([^\]]+)\]\]", r"{...\1}", url)
    url = re.sub(r"\[\.\.\.([^\]]+)\]", r"{...\1}", url)
    url = re.sub(r"\[([^\]]+)\]", r"{\1}", url)
    url = re.sub(r"\(([^)]+)\)", "", url)
    url = re.sub(r"/+", "/", url)
    return (url if url != "/" else "/", optional)


def extract_params(url: str) -> list[str]:
    return re.findall(r"\{([^}]+)\}", url)


def sort_key(url: str) -> tuple[int, int]:
    if ":path" in url or "{...}" in url:
        return 2, 0
    if "{" in url:
        literals = sum(1 for seg in url.split("/") if seg and not seg.startswith("{"))
        return 1, -literals
    return 0, 0


_TYPE_HEADER = [
    "export type NexyRoute = {",
    "  path: string;",
    "  file: string;",
    "  layout: string | null;",
    "  layouts: string[];",
    "  params: string[];",
    "  csr: boolean;",
    "};",
    "",
]


def _is_route_file(path: Path, routes_root: Path, special_names: set[str]) -> bool:
    """A file that is a route: a routable extension, not a layout or error page, not private."""
    if not path.is_file() or path.suffix not in set(Config.ROUTE_FILE_EXTENSIONS):
        return False
    if path.name.lower() in special_names:
        return False
    parts = path.relative_to(routes_root).as_posix().split("/")
    return not any(part.startswith(("_", ".")) for part in parts)


def _route_line(entry: dict[str, object]) -> str:
    """One entry of the ``NEXY_ROUTES`` array."""
    return (
        f"  {{ path: {to_json_literal(entry['path'])}, file: {to_json_literal(entry['file'])}"
        f", layout: {to_json_literal(entry['layout'])}"
        f", layouts: {to_json_literal(entry.get('layouts', []))}"
        f", params: {to_json_literal(entry['params'])}"
        f", csr: {to_json_literal(entry.get('csr', False))} }},"
    )


def _route_literal(url: str) -> str:
    """A URL as a TypeScript type: dynamic segments become ``${string}`` template slots."""
    if "{" not in url:
        return to_json_literal(url)
    slots = re.sub(r"\{[^}]+\}", "${string}", url)
    return f"`{slots}`"


def _route_type(entries: list[dict[str, object]]) -> list[str]:
    """``export type Route = ...``: every distinct URL, in order; `never` without routes.

    The client adapters import the type, so it must exist even for a project with no routes.
    """
    urls = dict.fromkeys(str(entry["path"]) for entry in entries)
    if not urls:
        return ["", "export type Route = never;"]
    return ["", "export type Route = " + " | ".join(_route_literal(url) for url in urls) + ";"]


def render_manifest(entries: list[dict[str, object]], include_route_type: bool) -> str:
    """Render routes.auto.ts (full) or routes.client.auto.ts (navigable-only)."""
    lines = [*_TYPE_HEADER, "export const NEXY_ROUTES: NexyRoute[] = [", *map(_route_line, entries)]
    lines.append("];")
    if include_route_type:
        lines += _route_type(entries)
    return "\n".join(lines) + "\n"


class RouteManifestBuilder:
    """Builds the route tree and renders routes.auto.ts / routes.client.auto.ts.

    Each entry records the URL path, the component file, its layout chain
    and its dynamic params. The client router walks the same tree the
    server uses, so navigation never duplicates routing logic.
    """

    def __init__(self) -> None:
        self._layout_cache: dict[str, str | None] = {}

    def entries(self) -> list[dict[str, object]]:
        """Collect route entries from src/routes (URL path, file, layout, params)."""
        routes_root = Path("src/routes")
        if not routes_root.is_dir():
            return []
        layout_names, special_names = collect_route_names()
        entries = [
            self._entry(path, routes_root, layout_names)
            for path in sorted(routes_root.rglob("*"))
            if _is_route_file(path, routes_root, layout_names | special_names)
        ]
        entries.sort(key=lambda e: sort_key(str(e["path"])))
        return entries

    def _entry(self, path: Path, routes_root: Path, layout_names: set[str]) -> dict[str, object]:
        url, optional = file_to_url(path, routes_root)
        entry: dict[str, object] = {
            "path": url,
            "file": f"/src/routes/{path.relative_to(routes_root).as_posix()}",
            "layout": self._closest_layout(path, routes_root, layout_names),
            "layouts": framework_layout_chain(path, routes_root),
            "params": extract_params(url),
            "csr": bool(Config.useCSR) or route_is_csr(path),
        }
        if optional:
            entry["optional"] = True
        return entry

    def render_full(self) -> str | None:
        """Render routes.auto.ts (full tree with the Route type union)."""
        entries = self.entries()
        if not entries and not Path("src/routes").is_dir():
            return None
        return render_manifest(entries, include_route_type=True)

    def render_client(self) -> str | None:
        """Render routes.client.auto.ts (navigable components only)."""
        entries = navigable_entries(self.entries())
        if not entries and not Path("src/routes").is_dir():
            return None
        return render_manifest(entries, include_route_type=False)

    def write(self, dest_dir: Path) -> None:
        """Write full and client manifests under *dest_dir* when they changed.

        Both files are written even when there are no routes: the client runtime imports them, so
        a project without `src/routes` (the modular router) gets empty ones instead of a Vite
        "Failed to resolve import" error.
        """
        dest_dir.mkdir(parents=True, exist_ok=True)
        entries = self.entries()
        PathUtil.write_if_changed(dest_dir / "routes.auto.ts", render_manifest(entries, True))
        client = render_manifest(navigable_entries(entries), include_route_type=False)
        PathUtil.write_if_changed(dest_dir / "routes.client.auto.ts", client)

    def _closest_layout(self, path: Path, routes_root: Path, layout_names: set[str]) -> str | None:
        start = path.parent.as_posix()
        if start in self._layout_cache:
            return self._layout_cache[start]
        current = path.parent
        while True:
            for name in layout_names:
                candidate = current / name
                if candidate.is_file():
                    rel = candidate.relative_to(routes_root).as_posix()
                    self._layout_cache[start] = f"/src/routes/{rel}"
                    return self._layout_cache[start]
            if current == routes_root or current == current.parent:
                self._layout_cache[start] = None
                return None
            current = current.parent
