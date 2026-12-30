"""Resolve and rewrite string-path import statements into plain Python."""

from __future__ import annotations

import ast
import re
from pathlib import Path

_IMPORT = re.compile(r'^import\s+(["\'])(?P<path>[^"\']+)\1(?P<rest>[^\n]*)')
_FROM = re.compile(
    r'^from\s+(["\'])(?P<path>[^"\']+)\1\s+import\s+'
    r"(?:\((?P<inner>[^)]*)\)|(?P<targets>[^\n]*))"
)
_AS = re.compile(r"^\s+as\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*$")
_TARGET = re.compile(
    r"^\s*(?P<name>[A-Za-z_][A-Za-z0-9_]*|\*)"
    r"(?:\s+as\s+(?P<alias>[A-Za-z_][A-Za-z0-9_]*))?\s*$"
)
_PYTHON_EXTENSIONS = frozenset({".py", ""})
_TRIGGER_PREFIXES = ("@", "$", "~")
_ALIAS_NAMES = frozenset({"ALIASES", "useAliases"})


def _alias_assignment(node: ast.stmt) -> ast.expr | None:
    if isinstance(node, ast.Assign) and any(
        isinstance(target, ast.Name) and target.id in _ALIAS_NAMES for target in node.targets
    ):
        return node.value
    if (
        isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.target.id in _ALIAS_NAMES
    ):
        return node.value
    return None


def load_aliases(root: Path) -> dict[str, str]:
    """Read static alias declarations from ``nexyconfig.py`` without executing it."""
    config = root / "nexyconfig.py"
    if not config.is_file():
        return {}
    try:
        tree = ast.parse(config.read_text(encoding="utf-8"))
        for node in tree.body:
            value = _alias_assignment(node)
            if value is not None:
                parsed = ast.literal_eval(value)
                if isinstance(parsed, dict):
                    return {str(key): str(item) for key, item in parsed.items()}
    except (OSError, SyntaxError, ValueError, TypeError):
        return {}
    return {}


def _alias_path(path: str, aliases: dict[str, str]) -> str | None:
    for key in sorted(aliases, key=len, reverse=True):
        boundary = "" if key.endswith("/") else "/"
        if path == key.rstrip("/") or path.startswith(key + boundary):
            suffix = path[len(key) :].lstrip("/")
            base = aliases[key].strip("/")
            return f"{base}/{suffix}" if suffix else base
    return None


def _check_inside(root: Path, target: Path) -> None:
    if not target.is_relative_to(root):
        raise ValueError("import path resolves outside the project root")


def _file_directory(filename: str, root: Path) -> Path:
    file_path = Path(filename)
    if not file_path.is_absolute():
        file_path = root / file_path
    return file_path.resolve().parent


def resolve_path(path: str, filename: str, root: Path, aliases: dict[str, str]) -> str:
    """Project-rooted POSIX path for a string import *path*."""
    root = root.resolve()
    if path.startswith(_TRIGGER_PREFIXES):
        replaced = _alias_path(path, aliases)
        if replaced is None:
            raise ValueError(f"alias {path.split('/')[0]!r} is not configured")
        target = (root / replaced).resolve()
    elif path.startswith(("./", "../")):
        target = (_file_directory(filename, root) / path).resolve()
    else:
        target = (root / path.lstrip("/")).resolve()
    _check_inside(root, target)
    return "/" + target.relative_to(root).as_posix()


def module_name(resolved: str) -> str:
    """Dotted Python module for a ``.py`` import path."""
    base = resolved.lstrip("/").removesuffix(".py").replace("/", ".")
    parts = [part for part in base.split(".") if part]
    if not parts or not all(part.isidentifier() for part in parts):
        raise ValueError(f"invalid Python module path: {resolved}")
    return ".".join(parts)


def _parse_targets(text: str) -> list[tuple[str, str]]:
    targets: list[tuple[str, str]] = []
    for chunk in text.replace("(", " ").replace(")", " ").split(","):
        if not chunk.strip():
            continue
        match = _TARGET.match(chunk)
        if match is None:
            raise ValueError(f"invalid import target: {chunk.strip()}")
        targets.append((match.group("name"), match.group("alias") or ""))
    return targets


def _import_line(binding: str, resolved: str, symbol: str, root: Path) -> str:
    return f"{binding} = _kuma_import({resolved!r}, {symbol!r}, {str(root)!r})"


def _from_statement(
    path: str, targets_text: str, filename: str, root: Path, aliases: dict[str, str]
) -> str:
    resolved = resolve_path(path, filename, root, aliases)
    targets = _parse_targets(targets_text)
    if Path(resolved).suffix.lower() in _PYTHON_EXTENSIONS:
        items = [f"{name} as {alias}" if alias else name for name, alias in targets]
        return f"from {module_name(resolved)} import {', '.join(items)}"
    lines: list[str] = []
    for name, alias in targets:
        symbol = "default" if name == "*" else name
        binding = alias or (Path(resolved).stem.replace("-", "_") if name == "*" else name)
        lines.append(_import_line(binding, resolved, symbol, root))
    return "; ".join(lines)


def _import_statement(
    path: str, rest: str, filename: str, root: Path, aliases: dict[str, str]
) -> str:
    resolved = resolve_path(path, filename, root, aliases)
    match = _AS.match(rest)
    explicit_alias = match.group("name") if match else ""
    binding = explicit_alias or Path(resolved).stem.replace("-", "_")
    if Path(resolved).suffix.lower() in _PYTHON_EXTENSIONS:
        statement = f"import {module_name(resolved)}"
        return f"{statement} as {binding}" if explicit_alias else statement
    return _import_line(binding, resolved, "default", root)


def rewrite_import_statement(
    source: str, filename: str, root: Path, aliases: dict[str, str]
) -> tuple[str, int] | None:
    """Rewrite a string-path import at the start of *source*.

    Returns ``(replacement, consumed_length)`` or ``None`` for ordinary Python.
    """
    match = _IMPORT.match(source)
    if match is not None:
        replacement = _import_statement(
            match.group("path"), match.group("rest"), filename, root, aliases
        )
    else:
        match = _FROM.match(source)
        if match is None:
            return None
        targets = match.group("inner") or match.group("targets") or ""
        replacement = _from_statement(match.group("path"), targets, filename, root, aliases)
    newlines = "\n" * source[: match.end()].count("\n")
    return replacement + (";" + newlines if newlines else ""), match.end()
