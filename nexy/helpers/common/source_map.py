"""Map a generated template frame back to the .nexy source line."""

from __future__ import annotations

from difflib import SequenceMatcher
from pathlib import Path

from nexy.core.config import Config
from nexy.helpers.fs.vfs import VFS


def _mapped_line(generated: list[str], source: list[str], line: int) -> int:
    index = line - 1
    blocks = SequenceMatcher(None, generated, source, autojunk=False).get_matching_blocks()
    for block in reversed(blocks):
        if block.a <= index < block.a + block.size:
            return block.b + (index - block.a) + 1
        if block.a < index:
            return min(block.b + block.size, len(source) - 1) + 1
    return line


def nexy_source(generated: str, line: int, root: Path) -> tuple[str, int] | None:
    """The .nexy source path and line behind a generated template frame, if it is one."""
    prefix = Config.NAMESPACE.strip("/") + "/"
    if not generated.startswith(prefix) or not generated.endswith(".html"):
        return None
    relative = Path(generated[len(prefix) :]).with_suffix(".nexy")
    source = root / relative
    if not source.is_file():
        return None
    try:
        generated_lines = VFS().read(generated).splitlines()
    except FileNotFoundError:
        return None
    source_lines = source.read_text(encoding="utf-8").splitlines()
    return relative.as_posix(), _mapped_line(generated_lines, source_lines, line)
