"""The components a .nexy file imports: they are compiled first, so the import finds them."""

from __future__ import annotations

import pathlib
import re
from collections.abc import Callable, Iterator
from typing import Protocol

from nexy.core.config import Config
from nexy.helpers.fs.vfs import VFS

_CODE_FENCE = re.compile(
    r"^(?:```|~~~)\S*[ \t]*\n.*?^(?:```|~~~)[ \t]*$",
    re.MULTILINE | re.DOTALL,
)
_IMPORT_FROM = re.compile(r'^\s*from\s+["\'](?P<path>[^"\']+)["\']\s+import', re.MULTILINE)
_ALIAS = re.compile(r"^[@~$]")
_NOT_COMPONENT_SOURCES = (".tsx", ".vue", ".svelte", ".md")


class DependencyCache(Protocol):
    def is_current(self, source: str) -> bool: ...

    def imports_of(self, source: str) -> list[str] | None: ...

    def remember_imports(self, source: str, imports: list[str]) -> None: ...


def resolve_dependency(current: str, import_path: str) -> str | None:
    """The project-relative path an import points at (an alias or a relative path), else None."""
    config = Config()
    root = pathlib.Path(config.PROJECT_ROOT).resolve()
    if _ALIAS.match(import_path):
        for alias, replacement in config.ALIASES.items():
            if import_path.startswith(alias):
                target = root / import_path.replace(alias, replacement, 1)
                return target.relative_to(root).as_posix()
    if import_path.startswith(("./", "../")):
        try:
            current_file = pathlib.Path(current).resolve()
            return (current_file.parent / import_path).resolve().relative_to(root).as_posix()
        except ValueError:
            return None
    return None


def nexy_imports(path: str, source: str) -> list[str]:
    """The .nexy files imported by *source*, ignoring examples inside code fences."""
    deps: list[str] = []
    for found in _IMPORT_FROM.finditer(_CODE_FENCE.sub("\n", source)):
        dependency = resolve_dependency(path, found.group("path"))
        if dependency and dependency.endswith(".nexy"):
            deps.append(dependency)
    return deps


def _imported_components(path: str, source: str) -> Iterator[str]:
    """The .nexy files imported by *source*, ignoring examples inside code fences."""
    yield from nexy_imports(path, source)


def _compiled_module(dependency: str) -> str:
    """Where the compiled Python module of a .nexy dependency is written."""
    namespace = Config.NAMESPACE.strip("/")
    html = f"{namespace}/{dependency}".replace(".nexy", ".html")
    return str(pathlib.Path(html).with_suffix(".py"))


def _deps_of(path: str, cache: DependencyCache | None) -> list[str] | None:
    if cache is not None:
        known = cache.imports_of(path)
        if known is not None and cache.is_current(path):
            return known
    try:
        source = pathlib.Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    deps = nexy_imports(path, source)
    if cache is not None:
        cache.remember_imports(path, deps)
    return deps


def compile_dependencies(
    path: str,
    compile_one: Callable[[str], None],
    seen: set[str] | None = None,
    cache: DependencyCache | None = None,
) -> None:
    """Compile what *path* imports, depth first, each file once; *compile_one* compiles a file."""
    seen = set() if seen is None else seen
    resolved = str(pathlib.Path(path).resolve())
    if resolved in seen or path.endswith(_NOT_COMPONENT_SOURCES):
        return
    seen.add(resolved)
    deps = _deps_of(path, cache)
    if deps is None:
        return
    vfs = VFS()
    for dependency in deps:
        compiled = vfs.exists(_compiled_module(dependency))
        current = cache.is_current(dependency) if cache is not None else compiled
        if not compiled or not current:
            compile_dependencies(dependency, compile_one, seen, cache=cache)
            if not (cache is not None and cache.is_current(dependency)):
                compile_one(dependency)
