"""Make every folder of the project's Python code a package.

A folder without ``__init__.py`` is a namespace package: it imports, but it cannot be reloaded
reliably when the dev server restarts. Nexy creates the missing files, so a route written in
``src/routes/users.py`` works the same in ``nx dev``, ``nx build`` and ``nx start``.
"""

from __future__ import annotations

import contextlib
import os
from pathlib import Path

_SKIPPED = {"__pycache__", "node_modules", "__nexy__"}
_PACKAGE_SUFFIXES = {".py", ".nexy"}


def _holds_code(files: list[str]) -> bool:
    return any(Path(name).suffix in _PACKAGE_SUFFIXES for name in files)


def ensure_packages(base: Path) -> list[Path]:
    """Create the missing ``__init__.py`` in `base` and in each folder above .py/.nexy code.

    A folder with no file of its own still imports as a package when a subfolder holds code
    (``src/shared/actions/todos.py``): it gets one too, so package discovery can walk down to it.
    Returns the files it created. A missing `base` is not an error.
    """
    if not base.is_dir():
        return []
    holders: list[Path] = []
    for folder, subfolders, files in os.walk(base):
        subfolders[:] = [d for d in subfolders if d not in _SKIPPED and not d.startswith(".")]
        if _holds_code(files):
            holders.append(Path(folder))
    wanted = {base}
    for holder in holders:
        wanted.add(holder)
        wanted.update(parent for parent in holder.parents if parent == base or base in parent.parents)
    created: list[Path] = []
    for path in sorted(wanted):
        init = path / "__init__.py"
        if init.exists():
            continue
        init.write_text("", encoding="utf-8")
        created.append(init)
    return created


def ensure_project_packages() -> None:
    """`ensure_packages` for the project's ``src/``; a read-only checkout is left as it is."""
    with contextlib.suppress(OSError):
        ensure_packages(Path("src"))
