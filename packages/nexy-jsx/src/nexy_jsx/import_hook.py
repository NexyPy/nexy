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

from nexy_jsx.transform import transform

if TYPE_CHECKING:
    from importlib.machinery import ModuleSpec

__all__ = ["JsxFinder", "JsxLoader", "install", "uninstall"]


class JsxLoader(importlib.abc.Loader):
    """Loader that rewrites JSX in a Python source file before executing it."""

    def __init__(self, path: str) -> None:
        self.path = path

    def create_module(self, _spec: ModuleSpec) -> types.ModuleType | None:
        return None

    def exec_module(self, module: types.ModuleType) -> None:
        source = importlib.util.decode_source(Path(self.path).read_bytes())
        code = compile(transform(source, self.path), self.path, "exec", dont_inherit=True)
        exec(code, module.__dict__)


class JsxFinder(importlib.abc.MetaPathFinder):
    """Meta path finder that installs :class:`JsxLoader` under given roots."""

    def __init__(self, roots: Sequence[Path]) -> None:
        self.roots = tuple(root.resolve() for root in roots)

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
        spec.loader = JsxLoader(origin)
        return spec

    def _is_under_roots(self, origin: str) -> bool:
        path = Path(origin).resolve()
        return any(path.is_relative_to(root) for root in self.roots)


def install(roots: Sequence[str | Path] | None = None) -> JsxFinder:
    """Install the JSX import hook for modules under *roots* (default: cwd).

    Idempotent for a given set of roots, so the CLI can call it freely.
    """
    if roots is None:
        roots = (Path.cwd(),)
    resolved = tuple(Path(root).resolve() for root in roots)
    for finder in sys.meta_path:
        if isinstance(finder, JsxFinder) and finder.roots == resolved:
            return finder
    finder = JsxFinder(resolved)
    sys.meta_path.insert(0, finder)
    return finder


def uninstall(finder: JsxFinder) -> None:
    """Remove a finder returned by :func:`install`."""
    sys.meta_path.remove(finder)
