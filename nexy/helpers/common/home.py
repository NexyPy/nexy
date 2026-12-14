"""The per-user Nexy directory, shared by every feature that keeps a file in the home."""

from __future__ import annotations

from pathlib import Path


def nexy_home() -> Path:
    """The per-user Nexy directory, `~/.nexy`."""
    return Path.home() / ".nexy"
