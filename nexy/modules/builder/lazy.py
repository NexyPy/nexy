"""On-demand compilation for dev: compile only the sources a request needs (#735)."""

from __future__ import annotations

import contextlib
import re
from dataclasses import dataclass, field
from pathlib import Path

from nexy.core.config import Config
from nexy.helpers.fs.fingerprint import stat_fingerprint
from nexy.helpers.fs.vfs import VFS
from nexy.modules.compiler import Compiler, default_output

_CODE_FENCE = re.compile(
    r"^(?:```|~~~)\S*[ \t]*\n.*?^(?:```|~~~)[ \t]*$",
    re.MULTILINE | re.DOTALL,
)
_IMPORT_FROM = re.compile(r'^\s*from\s+["\'](?P<path>[^"\']+)["\']\s+import', re.MULTILINE)
_ALIAS = re.compile(r"^[@~$]")


def _resolve_dep(current: str, import_path: str) -> str | None:
    config = Config()
    root = Path(config.PROJECT_ROOT).resolve()
    if _ALIAS.match(import_path):
        for alias, replacement in config.ALIASES.items():
            if import_path.startswith(alias):
                target = root / import_path.replace(alias, replacement, 1)
                try:
                    return target.relative_to(root).as_posix()
                except ValueError:
                    return None
    if import_path.startswith(("./", "../")):
        try:
            current_file = Path(current).resolve()
            return (current_file.parent / import_path).resolve().relative_to(root).as_posix()
        except ValueError:
            return None
    return None


def _nexy_imports(path: str, source: str) -> list[str]:
    deps: list[str] = []
    for found in _IMPORT_FROM.finditer(_CODE_FENCE.sub("\n", source)):
        dep = _resolve_dep(path, found.group("path"))
        if dep and dep.endswith(".nexy"):
            deps.append(dep)
    return deps


def _compiled_module_path(source: str) -> str:
    return Path(default_output(source)).with_suffix(".py").as_posix()


def _read_generated(vfs: VFS, path: str) -> str | None:
    with contextlib.suppress(Exception):
        return vfs.read(path)
    return None


def _layout_chain(source: str) -> list[str]:
    """Layout .nexy files wrapping *source*, from closest to rootmost."""
    from nexy.helpers.fs.ancestors import walk_up

    try:
        path = Path(source).resolve()
    except Exception:
        return []
    is_layout = path.name.lower() in Config.LAYOUT_FILE_NAMES
    start = path.parent.parent if is_layout else path.parent
    limit = Path(Config.ROUTER_PATH).resolve().parent
    names = [n for n in Config.LAYOUT_FILE_NAMES if n.endswith(".nexy")]
    chain: list[str] = []
    for directory in walk_up(start, limit):
        found = next((c for c in (directory / n for n in names) if c.is_file() and c != path), None)
        if found:
            try:
                chain.append(found.relative_to(Path.cwd()).as_posix())
            except ValueError:
                chain.append(found.as_posix())
    return chain


@dataclass
class _RouteState:
    sources: set[str] = field(default_factory=set)


class LazyCompiler:
    def __init__(self) -> None:
        self.fingerprints: dict[str, str] = {}
        self.imports: dict[str, set[str]] = {}
        self.routes: dict[str, _RouteState] = {}
        self.reverse: dict[str, set[str]] = {}
        self._dirty_sources: set[str] = set()

    def clear(self) -> None:
        self.fingerprints.clear()
        self.imports.clear()
        self.routes.clear()
        self.reverse.clear()
        self._dirty_sources.clear()

    # DependencyCache protocol
    def is_current(self, source: str) -> bool:
        source = Path(source).as_posix()
        if source in self._dirty_sources:
            return False
        fp = self._fingerprint(source)
        if not fp:
            return False
        if self.fingerprints.get(source) != fp:
            return False
        return VFS().exists(_compiled_module_path(source))

    def imports_of(self, source: str) -> list[str] | None:
        source = Path(source).as_posix()
        if source in self._dirty_sources:
            return None
        fp = self._fingerprint(source)
        if not fp or self.fingerprints.get(source) != fp:
            return None
        imps = self.imports.get(source)
        return list(imps) if imps is not None else None

    def remember_imports(self, source: str, imports: list[str]) -> None:
        source = Path(source).as_posix()
        self.imports[source] = set(imports)
        self.fingerprints[source] = self._fingerprint(source)

    def invalidate(self, source: str) -> set[str]:
        """Mark *source* changed; return route sources that depend on it."""
        path = Path(source).as_posix()
        self._dirty_sources.add(path)
        self.fingerprints.pop(path, None)
        self.imports.pop(path, None)
        affected = set(self.reverse.get(path, set()))
        if Path(path).name.lower() in Config.LAYOUT_FILE_NAMES:
            from nexy.modules.builder import fingerprints as fpmod

            fpmod.clear_layout_chain_cache()
            affected.update(self.routes.keys())
        for route in affected:
            self._dirty_sources.add(route)
        self._evict_source(path)
        for route in affected:
            self._evict_source(route)
        return affected

    def _fingerprint(self, source: str) -> str:
        return stat_fingerprint(Path(source))

    def _read_source(self, source: str) -> str | None:
        try:
            return Path(source).read_text(encoding="utf-8")
        except OSError:
            return None

    def _collect(self, source: str, seen: set[str]) -> set[str]:
        source = Path(source).as_posix()
        if source in seen or not source.endswith(".nexy"):
            return set()
        seen.add(source)
        text = self._read_source(source)
        if text is None:
            return {source}
        fp = self._fingerprint(source)
        cached_fp = self.fingerprints.get(source)
        if cached_fp == fp and source in self.imports:
            deps = self.imports[source]
        else:
            deps = set(_nexy_imports(source, text))
            self.imports[source] = deps
            self.fingerprints[source] = fp
        all_sources = {source}
        for dep in deps:
            all_sources.update(self._collect(dep, seen))
        for layout in _layout_chain(source):
            all_sources.update(self._collect(layout, seen))
        return all_sources

    def route_sources(self, route_source: str) -> set[str]:
        route_source = Path(route_source).as_posix()
        state = self.routes.get(route_source)
        if state is None or route_source in self._dirty_sources:
            sources = self._collect(route_source, set())
            self.routes[route_source] = _RouteState(sources=sources)
            for src in sources:
                self.reverse.setdefault(src, set()).add(route_source)
        return self.routes[route_source].sources

    def ensure_route(self, route_source: str) -> None:
        route_source = Path(route_source).as_posix()
        sources = self.route_sources(route_source)
        dirty = {s for s in sources if s in self._dirty_sources or not self.is_current(s)}
        if not dirty:
            return
        compiler = Compiler()
        # Layouts first (rootmost to closest), then other deps, then route.
        layouts = [
            s
            for s in sources
            if Path(s).name.lower() in Config.LAYOUT_FILE_NAMES and s != route_source
        ]
        layouts.sort(key=lambda s: s.count("/"))
        others = [s for s in sources if s not in layouts and s != route_source]
        others.sort()
        for src in layouts + others:
            if src not in dirty:
                continue
            if Path(src).name.lower().startswith("layout."):
                from nexy.modules.builder import fingerprints as fpmod

                fpmod.clear_layout_chain_cache()
            compiler.compile_with_deps(input=src, cache=self)
            self._mark_compiled(src)
        if route_source in dirty or not self.is_current(route_source):
            compiler.compile_with_deps(input=route_source, cache=self)
            self._mark_compiled(route_source)
        for src in dirty | {route_source}:
            self._evict_source(src)

    def mark_compiled(self, source: str) -> None:
        source = Path(source).as_posix()
        self.fingerprints[source] = self._fingerprint(source)
        self._dirty_sources.discard(source)
        text = self._read_source(source)
        if text is not None:
            self.imports[source] = set(_nexy_imports(source, text))

    _mark_compiled = mark_compiled

    def _evict_source(self, source: str) -> None:
        import sys

        from nexy.core.string import StringTransform

        mapped = StringTransform.normalize_route_path_for_namespace(source)
        mod = f"{Config.NAMESPACE}{mapped}".replace("/", ".").rsplit(".", 1)[0]
        stale = {mod}
        vfs = VFS()
        namespace = Config.NAMESPACE.strip("/").replace("/", ".")
        parents: dict[str, set[str]] = {}
        for path in vfs.list_files():
            if not path.endswith(".py"):
                continue
            parent = path.removesuffix(".py").replace("/", ".")
            content = _read_generated(vfs, path)
            if content is None:
                continue
            for found in re.finditer(
                r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w.]+))",
                content,
                re.MULTILINE,
            ):
                imported = found.group(1) or found.group(2)
                if imported.startswith(namespace):
                    parents.setdefault(imported, set()).add(parent)
        pending = [mod]
        while pending:
            for parent in parents.get(pending.pop(), ()):
                if parent not in stale:
                    stale.add(parent)
                    pending.append(parent)
        for name in list(sys.modules):
            if any(name == s or name.startswith(s + ".") for s in stale):
                del sys.modules[name]

    def _topo_sources(self, route_source: str, sources: set[str]) -> list[str]:
        # Dependencies before dependents: components/layouts before route.
        # Simple: all sources except route, layouts first, then others by name for stability.
        route_source = Path(route_source).as_posix()
        others = [s for s in sources if s != route_source]
        layouts = [s for s in others if Path(s).name.lower() in Config.LAYOUT_FILE_NAMES]
        comps = [s for s in others if s not in layouts]
        # layouts rootmost first? A layout may depend on parent layout - compile parent first.
        layouts.sort(key=lambda s: s.count("/"))
        comps.sort()
        return layouts + comps


_DEFAULT = LazyCompiler()


def get_lazy_compiler() -> LazyCompiler:
    return _DEFAULT


def clear_lazy_compiler() -> None:
    _DEFAULT.clear()


def invalidate_source(source: str) -> set[str]:
    return _DEFAULT.invalidate(source)


def ensure_route_compiled(route_source: str) -> None:
    _DEFAULT.ensure_route(route_source)
