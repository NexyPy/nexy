"""Build the immutable archive a module release sends to the registry."""

from __future__ import annotations

import io
import json
import tarfile
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nexy.modules.cli.add.client import checksum_of
from nexy.modules.cli.add.manifest import ModuleManifest, parse_manifest

_MANIFEST = "nx.toml"
_PYPROJECT = "pyproject.toml"


class PackageError(ValueError):
    """The module directory cannot be published as declared."""


@dataclass(frozen=True)
class Package:
    """The validated manifest and the exact bytes sent to the registry."""

    manifest: ModuleManifest
    manifest_text: str
    archive: bytes
    checksum: str


def package(root: Path) -> Package:
    """Archive the manifest and every file it declares, and nothing else."""
    text = _manifest_text(root)
    manifest = parse_manifest(text)
    entries = [(_MANIFEST, text.encode("utf-8"))]
    entries.extend((name, _declared(root, name).read_bytes()) for name in manifest.files)
    archive = _archive(entries)
    return Package(manifest, text, archive, checksum_of(archive))


def _manifest_text(root: Path) -> str:
    """The manifest text: nx.toml when present, else the [tool.nexy] table of pyproject.toml."""
    path = root / _MANIFEST
    if path.is_file():
        return path.read_text(encoding="utf-8")
    return _pyproject_manifest(root / _PYPROJECT)


def _pyproject_manifest(path: Path) -> str:
    """Render the [tool.nexy] table of a pyproject.toml as manifest text."""
    if not path.is_file():
        raise PackageError(f"{_MANIFEST} is missing")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as problem:
        raise PackageError(f"{_PYPROJECT} is not valid TOML") from problem
    table = _table(_table(data, "tool"), "nexy")
    if not table:
        raise PackageError(f"{_PYPROJECT} has no [tool.nexy] table")
    return _render_manifest(table, _project_version(data))


def _table(data: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    """One nested table, or an empty mapping when it is absent or not a table."""
    value = data.get(key)
    return value if isinstance(value, Mapping) else {}


def _project_version(data: Mapping[str, Any]) -> str:
    """The version declared by the pyproject [project] table, or an empty string."""
    return str(_table(data, "project").get("version", ""))


def _render_manifest(table: Mapping[str, Any], version: str) -> str:
    """Render a manifest table as TOML text, filling the version from pyproject when omitted."""
    rendered = dict(table)
    if not rendered.get("version"):
        rendered["version"] = version
    return "\n".join(_toml_lines(rendered, ()) + [""])


def _is_table_list(value: Any) -> bool:
    """Whether a value is a non-empty list of tables, rendered as [[array]] headers."""
    return isinstance(value, list) and bool(value) and isinstance(value[0], Mapping)


def _toml_lines(table: Mapping[str, Any], path: tuple[str, ...], array: bool = False) -> list[str]:
    """Render one table: scalar keys first, then nested tables and table arrays."""
    header = _header(path, array)
    lines = [header] if header else []
    lines.extend(
        f"{key} = {_value_text(value)}"
        for key, value in table.items()
        if not isinstance(value, Mapping) and not _is_table_list(value)
    )
    for key, value in table.items():
        if isinstance(value, Mapping):
            lines.append("")
            lines.extend(_toml_lines(value, (*path, key)))
        elif _is_table_list(value):
            for item in value:
                lines.append("")
                lines.extend(_toml_lines(item, (*path, key), array=True))
    return lines


def _header(path: tuple[str, ...], array: bool) -> str:
    """The TOML header of a table, [[array]] for a table array item, empty at the root."""
    if array:
        return f"[[{'.'.join(path)}]]"
    return f"[{'.'.join(path)}]" if path else ""


def _value_text(value: Any) -> str:
    """Render one manifest value as TOML text."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(_value_text(item) for item in value) + "]"
    return json.dumps(str(value), ensure_ascii=False)


def _declared(root: Path, name: str) -> Path:
    path = root / name
    if path.is_symlink():
        raise PackageError(f"{name} is not a regular file")
    if not path.exists():
        raise PackageError(f"{name} is missing")
    if not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
        raise PackageError(f"{name} is not a regular file")
    return path


def _archive(entries: list[tuple[str, bytes]]) -> bytes:
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w:gz") as tar:
        for name, data in entries:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mtime = 0
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            tar.addfile(info, io.BytesIO(data))
    return output.getvalue()
