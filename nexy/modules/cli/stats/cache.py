"""A one-hour cache of the stats figures in `~/.nexy/stats.json`, kept for each source."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from nexy.helpers.common.home import nexy_home

if TYPE_CHECKING:
    from pathlib import Path

TTL = timedelta(hours=1)


@dataclass(frozen=True)
class Entry:
    """The figures of one source and the moment they were fetched."""

    figures: dict[str, int]
    fetched_at: datetime


def _directory() -> Path:
    return nexy_home()


def path() -> Path:
    return _directory() / "stats.json"


def _entry(item: object) -> Entry | None:
    if not isinstance(item, dict):
        return None
    figures, stamp = item.get("figures"), item.get("fetched_at")
    if not isinstance(figures, dict) or not isinstance(stamp, str):
        return None
    if not all(isinstance(k, str) and isinstance(v, int) for k, v in figures.items()):
        return None
    try:
        moment = datetime.fromisoformat(stamp)
    except ValueError:
        return None
    return Entry(figures, moment) if moment.tzinfo else None


def read() -> dict[str, Entry]:
    """The cached entries; a missing, unreadable or malformed file gives none."""
    try:
        raw = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    items = raw.items() if isinstance(raw, dict) else ()
    entries = {name: _entry(item) for name, item in items}
    return {name: entry for name, entry in entries.items() if entry is not None}


def write(entries: dict[str, Entry]) -> None:
    """Save the entries; the cache is best effort, so a write failure is ignored."""
    payload = {
        name: {"figures": entry.figures, "fetched_at": entry.fetched_at.isoformat()}
        for name, entry in entries.items()
    }
    try:
        _directory().mkdir(parents=True, exist_ok=True)
        path().write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except OSError:
        return


def is_fresh(entry: Entry, now: datetime) -> bool:
    return now - entry.fetched_at < TTL
