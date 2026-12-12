"""The stats cache lives one hour in the user's home and never breaks the command."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from nexy.modules.cli.stats import cache

NOW = datetime(2026, 12, 7, 14, 0, tzinfo=UTC)
ENTRY = cache.Entry({"stars": 13}, NOW)
DEFAULT_DIRECTORY = cache._directory


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(cache, "_directory", lambda: tmp_path / ".nexy")
    return tmp_path / ".nexy"


def store(home, content: str) -> None:
    home.mkdir(parents=True, exist_ok=True)
    (home / "stats.json").write_text(content, encoding="utf-8")


def test_the_directory_is_dot_nexy_in_the_home(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    assert DEFAULT_DIRECTORY() == tmp_path / ".nexy"


def test_path_is_stats_json_in_the_nexy_directory(home):
    assert cache.path() == home / "stats.json"


def test_read_gives_nothing_without_a_file():
    assert cache.read() == {}


def test_write_then_read_round_trips_the_entries():
    cache.write({"github": ENTRY})
    assert cache.read() == {"github": ENTRY}


def test_write_creates_the_directory(home):
    cache.write({"github": ENTRY})
    assert (home / "stats.json").is_file()


def test_write_stores_the_time_as_iso_utc(home):
    cache.write({"github": ENTRY})
    saved = json.loads((home / "stats.json").read_text(encoding="utf-8"))
    assert saved["github"]["fetched_at"] == "2026-12-07T14:00:00+00:00"


def test_write_ignores_a_directory_it_cannot_create(home):
    home.parent.mkdir(parents=True, exist_ok=True)
    home.write_text("a file where the directory should be", encoding="utf-8")
    cache.write({"github": ENTRY})
    assert cache.read() == {}


def test_read_gives_nothing_for_invalid_json(home):
    store(home, "{not json")
    assert cache.read() == {}


def test_read_gives_nothing_for_bytes_that_are_not_utf8(home):
    home.mkdir(parents=True)
    (home / "stats.json").write_bytes(b"\xff\xfe\x00")
    assert cache.read() == {}


def test_read_gives_nothing_when_the_file_is_not_an_object(home):
    store(home, "[1, 2]")
    assert cache.read() == {}


@pytest.mark.parametrize(
    "item",
    [
        "text",
        {"figures": {"stars": 1}},
        {"fetched_at": "2026-12-07T14:00:00+00:00"},
        {"figures": [1], "fetched_at": "2026-12-07T14:00:00+00:00"},
        {"figures": {"stars": "1"}, "fetched_at": "2026-12-07T14:00:00+00:00"},
        {"figures": {"stars": 1}, "fetched_at": 5},
        {"figures": {"stars": 1}, "fetched_at": "yesterday"},
        {"figures": {"stars": 1}, "fetched_at": "2026-12-07T14:00:00"},
    ],
)
def test_read_skips_a_malformed_entry(home, item):
    store(home, json.dumps({"github": item}))
    assert cache.read() == {}


def test_read_keeps_the_good_entries_next_to_a_bad_one(home):
    good = {"figures": {"stars": 1}, "fetched_at": "2026-12-07T14:00:00+00:00"}
    store(home, json.dumps({"pypi": "bad", "github": good}))
    assert list(cache.read()) == ["github"]


def test_is_fresh_just_under_one_hour():
    assert cache.is_fresh(ENTRY, NOW + timedelta(minutes=59, seconds=59))


def test_is_fresh_is_false_at_one_hour():
    assert not cache.is_fresh(ENTRY, NOW + timedelta(hours=1))


def test_is_fresh_compares_instants_across_time_zones():
    local = cache.Entry({}, datetime(2026, 12, 7, 15, 30, tzinfo=timezone(timedelta(hours=1))))
    assert cache.is_fresh(local, NOW)
