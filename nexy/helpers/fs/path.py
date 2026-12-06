from pathlib import Path

# The line Nexy puts on top of a generated TypeScript file after writing it.
TYPESCRIPT_NOCHECK = "// @ts-nocheck\n"


class PathUtil:
    """
    Consolidated path utilities for files and folders.
    Replaces old File, Folder, and PathName classes.
    """

    @staticmethod
    def normalize(name: str) -> str:
        """Normalizes a string for use in pathnames (lowercase, no spaces)."""
        return name.replace(" ", "_").lower()

    @staticmethod
    def write_file(path: str | Path, content: str) -> None:
        """Writes content to a file."""
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    @staticmethod
    def write_if_changed(path: str | Path, content: str) -> None:
        """Write *content* only when it differs from what is on disk.

        A TypeScript file that already carries the ``@ts-nocheck`` line counts as unchanged, so
        a restart does not touch it and Vite has nothing to reload.
        """
        p = Path(path)
        if p.exists():
            current = p.read_text(encoding="utf-8")
            if current in (content, TYPESCRIPT_NOCHECK + content):
                return
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    @staticmethod
    def exists(path: str | Path) -> bool:
        """Checks if a path exists."""
        return Path(path).exists()

    @staticmethod
    def delete(path: str | Path) -> bool:
        """Deletes a file or directory."""
        p = Path(path)
        if not p.exists():
            return False

        if p.is_file():
            p.unlink()
        else:
            p.rmdir()
        return True
