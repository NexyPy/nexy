"""Map a generated frame back to the .nexy source line."""

from __future__ import annotations

from difflib import SequenceMatcher
from pathlib import Path

from nexy.core.config import Config
from nexy.helpers.fs.vfs import VFS

MARKER = "# nexy-source: "
_SUFFIXES = (".html", ".py")
_INDENT = "    "


def _mapped_line(generated: list[str], source: list[str], line: int) -> int:
    index = line - 1
    blocks = SequenceMatcher(None, generated, source, autojunk=False).get_matching_blocks()
    for block in reversed(blocks):
        if block.a <= index < block.a + block.size:
            return block.b + (index - block.a) + 1
        if block.a < index:
            return min(block.b + block.size, len(source) - 1) + 1
    return line


def _generated_lines(path: str, generated: Path) -> list[str] | None:
    """The generated source, dedented for a module whose body runs inside the component."""
    try:
        lines = VFS().read(path).splitlines()
    except FileNotFoundError:
        return None
    if generated.suffix != ".py":
        return lines
    return [line[len(_INDENT) :] if line.startswith(_INDENT) else line for line in lines]


def _source_path(generated: Path, lines: list[str]) -> Path | None:
    """The .nexy file behind a generated frame: the HTML sibling, or the path its marker names."""
    if generated.suffix == ".html":
        return generated.with_suffix(".nexy")
    if lines and lines[0].startswith(MARKER):
        return Path(lines[0][len(MARKER) :].strip())
    return None


def nexy_source(generated: str, line: int, root: Path) -> tuple[str, int] | None:
    """The .nexy source path and line behind a generated frame, if it is one."""
    prefix = Config.NAMESPACE.strip("/") + "/"
    if not generated.startswith(prefix):
        return None
    generated_path = Path(generated[len(prefix) :])
    if generated_path.suffix not in _SUFFIXES:
        return None
    lines = _generated_lines(generated, generated_path)
    if lines is None:
        return None
    relative = _source_path(generated_path, lines)
    if relative is None:
        return None
    source = root / relative
    if not source.is_file():
        return None
    source_lines = source.read_text(encoding="utf-8").splitlines()
    return relative.as_posix(), _mapped_line(lines, source_lines, line)
