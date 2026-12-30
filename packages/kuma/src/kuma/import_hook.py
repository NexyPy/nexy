"""Import hook that compiles JSX-enabled Python modules."""

from __future__ import annotations

import importlib.abc
import importlib.machinery
import importlib.util
import sys
import types
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from kuma.imports import load_aliases
from kuma.transform import transform

if TYPE_CHECKING:
    from importlib.machinery import ModuleSpec

__all__ = ["Finder", "Loader", "install", "uninstall"]


class Loader(importlib.abc.Loader):
    """Loader that rewrites JSX and string-path imports before executing a module."""

    def __init__(self, path: str, root: Path, aliases: dict[str, str]) -> None:
        self.path = path
        self.root = root
        self.aliases = aliases

    def create_module(self, _spec: ModuleSpec) -> types.ModuleType | None:
        return None

    def exec_module(self, module: types.ModuleType) -> None:
        source = importlib.util.decode_source(Path(self.path).read_bytes())
        code = compile(
            transform(source, self.path, root=self.root, aliases=self.aliases),
            self.path,
            "exec",
            dont_inherit=True,
        )
        exec(code, module.__dict__)


class Finder(importlib.abc.MetaPathFinder):
    """Meta path finder that installs :class:`Loader` under given roots."""

    def __init__(self, roots: Sequence[Path], root: Path, aliases: dict[str, str]) -> None:
        self.roots = tuple(root.resolve() for root in roots)
        self.project_root = root
        self.aliases = aliases

    def find_spec(
        self,
        fullname: str,
        path: Sequence[str] | None,
        _target: types.ModuleType | None = None,
    ) -> ModuleSpec | None:
        spec = importlib.machinery.PathFinder.find_spec(fullname, path)
        if spec is None or not isinstance(spec.loader, importlib.machinery.SourceFileLoader):
            return spec
        origin = spec.origin
        if origin is None or not self._is_under_roots(origin):
            return spec
        spec.loader = Loader(origin, self.project_root, self.aliases)
        return spec

    def _is_under_roots(self, origin: str) -> bool:
        path = Path(origin).resolve()
        return any(path.is_relative_to(root) for root in self.roots)


def install(
    roots: Sequence[str | Path] | None = None,
    *,
    root: str | Path | None = None,
    aliases: dict[str, str] | None = None,
) -> Finder:
    """Install the import hook for modules under *roots* (default: cwd).

    Aliases are read from ``nexyconfig.py`` in the project root unless given.
    Idempotent for a given set of roots and aliases.
    """
    project_root = Path(root or (roots[0] if roots else Path.cwd())).resolve()
    resolved_aliases = load_aliases(project_root) if aliases is None else dict(aliases)
    resolved_roots = tuple(Path(item).resolve() for item in (roots or (Path.cwd(),)))
    for finder in sys.meta_path:
        if (
            isinstance(finder, Finder)
            and finder.roots == resolved_roots
            and finder.project_root == project_root
            and finder.aliases == resolved_aliases
        ):
            return finder
    finder = Finder(resolved_roots, project_root, resolved_aliases)
    sys.meta_path.insert(0, finder)
    return finder


def uninstall(finder: Finder) -> None:
    """Remove a finder returned by :func:`install`."""
    sys.meta_path.remove(finder)
