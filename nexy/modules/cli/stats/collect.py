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


def _result(
    name: str, entries: dict[str, cache.Entry], refresh: bool, now: datetime, http: httpx.Client
) -> Result:
    entry = entries.get(name)
    if entry is not None and not refresh and cache.is_fresh(entry, now):
        return _cached(entry)
    return _fetch(name, entry, now, http)


def _remember(previous: dict[str, cache.Entry], results: dict[str, Result]) -> None:
    merged = dict(previous)
    for name, result in results.items():
        if result.figures is not None and result.fetched_at is not None and not result.from_cache:
            merged[name] = cache.Entry(result.figures, result.fetched_at)
    if merged != previous:
        cache.write(merged)


def collect(refresh: bool, now: datetime, http: httpx.Client) -> dict[str, Result]:
    """The figures of every source: the cache while it is fresh, the network for the rest."""
    entries = cache.read()
    results = {name: _result(name, entries, refresh, now, http) for name in SOURCES}
    _remember(entries, results)
    return results
