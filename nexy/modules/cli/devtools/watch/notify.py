"""What the dev server tells the developer and the browser after a page changed."""

from __future__ import annotations

import asyncio
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

from rich.markup import escape

from nexy.core.config import Config
from nexy.core.string import StringTransform
from nexy.helpers.common import messages
from nexy.helpers.common.console import console
from nexy.helpers.common.log_line import tagged
from nexy.helpers.fs.vfs import VFS
from nexy.helpers.server.access_log import format_duration
from nexy.modules.builder import fingerprints
from nexy.modules.i18n import t
from nexy.modules.runtime.hmr import HMR_MANAGER

PAGE_SUFFIXES = (".nexy", ".mdx", ".md")
_IMPORT = re.compile(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w.]+))", re.MULTILINE)


def _generated_base(path: str) -> str:
    """Where a source file compiles to, without an extension: `__nexy__/src/components/Logo`."""
    mapped = StringTransform.normalize_route_path_for_namespace(path)
    return f"{Config.NAMESPACE}{mapped}".rsplit(".", 1)[0]


def _compiled_module(path: str) -> str:
    """The Python module a source file compiles into."""
    return _generated_base(path).replace("/", ".")


def _parent_modules() -> dict[str, set[str]]:
    """Generated modules grouped by the generated module each one imports."""
    vfs = VFS()
    namespace = Config.NAMESPACE.strip("/").replace("/", ".")
    parents: dict[str, set[str]] = {}
    for path in vfs.list_files():
        if not path.endswith(".py"):
            continue
        parent = path.removesuffix(".py").replace("/", ".")
        for found in _IMPORT.finditer(vfs.read(path)):
            imported = found.group(1) or found.group(2)
            if imported.startswith(namespace):
                parents.setdefault(imported, set()).add(parent)
    return parents


def _dependent_modules(module: str) -> set[str]:
    """Every generated module that imports *module*, directly or through another one."""
    parents = _parent_modules()
    found: set[str] = set()
    pending = [module]
    while pending:
        for parent in parents.get(pending.pop(), ()):
            if parent not in found:
                found.add(parent)
                pending.append(parent)
    return found


def forget_compiled_page(path: str) -> None:
    """Drop a compiled module and every module that imports it, so requests reload them."""
    if Path(path).name.startswith("layout."):
        fingerprints.clear_layout_chain_cache()
    if not path.endswith(PAGE_SUFFIXES):
        return
    stale = {_compiled_module(path), *_dependent_modules(_compiled_module(path))}
    for name in list(sys.modules):
        if any(name == item or name.startswith(item + ".") for item in stale):
            del sys.modules[name]


def forget_deleted_page(path: str) -> None:
    """Remove what a deleted source compiled to, so a page that imports it fails on the import.

    A copy left in the cache keeps the old component running and the error points at the cache.
    """
    forget_compiled_page(path)
    base = _generated_base(path)
    for suffix in (".py", ".html"):
        VFS().delete(base + suffix)


def compile_page(compiler: Any, path: str) -> None:
    """Compile a page, say how long it took, and make the next request use the result."""
    started = time.perf_counter()
    if path.endswith(".nexy") and VFS.is_dev_mode():
        from nexy.modules.builder.lazy import ensure_route_compiled, invalidate_source

        invalidate_source(path)
        ensure_route_compiled(path)
    else:
        compiler.compile(path)
    forget_compiled_page(path)
    took = format_duration(time.perf_counter() - started)
    done = t("watch.compiled", "Compiled {path} in {time}")
    console.print(done.format(path=escape(path), time=f"[dim]{took}[/dim]"))


def _run_on_hmr_loop(coroutine: Any) -> None:
    """Run *coroutine* on the loop that serves the browsers; drop it when that loop is gone."""
    loop = HMR_MANAGER.loop
    if loop is None or loop.is_closed():
        coroutine.close()
        return
    asyncio.run_coroutine_threadsafe(coroutine, loop)


def broadcast_reload(path: str, started: float | None = None) -> None:
    """Ask the open browser pages to refresh *path*; nothing happens with no page open."""
    if not HMR_MANAGER.loop:
        return
    _run_on_hmr_loop(HMR_MANAGER.broadcast_reload(path))
    _log_hmr_timing(path, started)


def _log_hmr_timing(path: str, started: float | None) -> None:
    if started is None or os.getenv("NEXY_HMR_DEBUG", "").strip() not in ("1", "true", "TRUE"):
        return
    took = f"[dim]{(time.perf_counter() - started) * 1000:.1f}ms[/dim]"
    message = f"[green]hmr[/green] [dim]{path}[/dim] broadcast in {took}"
    console.print(tagged("nsc", message, "green"))


def report_compile_error(path: str, error: Exception) -> None:
    """Print a compile error and send it to the browser overlay."""
    failed = t("watch.compile_failed", "Failed to compile {path}")
    cause = f"{type(error).__name__}: {escape(str(error))}"
    messages.error(failed.format(path=escape(path)), cause=cause)
    if HMR_MANAGER.loop:
        _run_on_hmr_loop(HMR_MANAGER.broadcast_error([_overlay_entry(path, error)]))


def _overlay_entry(path: str, error: Exception) -> dict[str, Any]:
    hint = getattr(error, "hint", None)
    message = str(error)
    if hint:
        # __str__ already appends the hint; the overlay renders it once.
        message = message.removesuffix(f"\n  Fix: {hint}")
    return {"file": path, "message": f"{type(error).__name__}: {message}", "hint": hint}
