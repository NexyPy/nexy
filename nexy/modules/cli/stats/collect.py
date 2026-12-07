"""Decide for each source between the cache and the network, and keep the cache up to date."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from nexy.modules.cli.stats import cache
from nexy.modules.cli.stats.sources import SOURCES, SourceError

if TYPE_CHECKING:
    from datetime import datetime

    import httpx


@dataclass(frozen=True)
class Result:
    """The figures of one source (None when unavailable), where they come from, and any error."""

    figures: dict[str, int] | None
    fetched_at: datetime | None
    from_cache: bool
    error: str | None


def _cached(entry: cache.Entry, error: str | None = None) -> Result:
    return Result(entry.figures, entry.fetched_at, True, error)


def _fetch(name: str, entry: cache.Entry | None, now: datetime, http: httpx.Client) -> Result:
    try:
        return Result(SOURCES[name](http), now, False, None)
    except SourceError as err:
        if entry is None:
            return Result(None, None, False, str(err))
        return _cached(entry, str(err))


def _remember(previous: dict[str, cache.Entry], results: dict[str, Result]) -> None:
    merged = dict(previous)
    for name, result in results.items():
        if result.figures is not None and result.fetched_at is not None and not result.from_cache:
            merged[name] = cache.Entry(result.figures, result.fetched_at)
    cache.write(merged)


def collect(refresh: bool, now: datetime, http: httpx.Client) -> dict[str, Result]:
    """The figures of every source: the cache when it is fresh, the network otherwise."""
    entries = cache.read()
    if not refresh and all(n in entries and cache.is_fresh(entries[n], now) for n in SOURCES):
        return {name: _cached(entries[name]) for name in SOURCES}
    results = {name: _fetch(name, entries.get(name), now, http) for name in SOURCES}
    _remember(entries, results)
    return results
