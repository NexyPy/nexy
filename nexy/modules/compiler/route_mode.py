"""Where one route gets its client-navigation mode from.

A project can stay in server mode and opt a single page into client navigation: `csr = True` in
the frontmatter of a `.nexy` page, or a `@nexy csr` marker in a framework route. A route without
either marker keeps the project default.
"""

from __future__ import annotations

import ast
from pathlib import Path

from nexy.core.config import Config
from nexy.modules.compiler.parser.scanner import Scanner

CSR_MARKER = "@nexy csr"


def resolved_route_is_csr(path: Path) -> bool:
    """The route's mode after the project default is applied."""
    return bool(Config.useCSR) or route_is_csr(path)


def route_is_csr(path: Path) -> bool:
    """True when one route opts into client navigation, whatever the project default."""
    try:
        source = path.read_text(encoding="utf-8")
    except OSError:
        return False
    if path.suffix != ".nexy":
        return CSR_MARKER in source
    return _frontmatter_csr(source)


def _frontmatter_csr(source: str) -> bool:
    """The `csr = True` literal of a .nexy frontmatter, or False."""
    try:
        frontmatter = Scanner().scan(source).logic_block
        tree = ast.parse(frontmatter)
    except (SyntaxError, ValueError):
        return False
    return any(_is_csr_statement(node) for node in tree.body)


def _is_csr_statement(node: ast.stmt) -> bool:
    """Only a literal top-level `csr = True` opts a page in."""
    return (
        isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "csr" for target in node.targets)
        and isinstance(node.value, ast.Constant)
        and node.value.value is True
    )


__all__ = ["CSR_MARKER", "resolved_route_is_csr", "route_is_csr"]
