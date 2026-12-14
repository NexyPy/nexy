"""`collect` serves the cache while it is fresh and falls back to it when a source fails."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import httpx
import pytest

from nexy.modules.cli.stats import cache, collect, sources

NOW = datetime(2026, 12, 7, 14, 0, tzinfo=UTC)
PYPI = {"last_day": 1, "last_week": 2, "last_month": 3, "last_180_days": 4}
GITHUB = {"stars": 5, "forks": 6, "open_issues": 7}


class Fake:
    """Stands in for the two fetch functions and counts the calls."""

    def __init__(self, monkeypatch, **failures):
        self.calls: list[str] = []
        self.failures = failures
        for name, figures in (("pypi", PYPI), ("github", GITHUB)):
            monkeypatch.setitem(sources.SOURCES, name, self.make(name, figures))

    def make(self, name, figures):
        def fetch(_http):
            self.calls.append(name)
            if name in self.failures:
                raise sources.SourceError(self.failures[name])
            return dict(figures)

        return fetch


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(cache, "_directory", lambda: tmp_path / ".nexy")


@pytest.fixture
def http():
    with httpx.Client(transport=httpx.MockTransport(lambda _r: httpx.Response(500))) as client:
        yield client


def seed(age: timedelta, **figures) -> None:
    cache.write({name: cache.Entry(data, NOW - age) for name, data in figures.items()})


def test_collect_fetches_every_source_without_a_cache(monkeypatch, http):
    fake = Fake(monkeypatch)
    collect.collect(False, NOW, http)
    assert fake.calls == ["pypi", "github"]


def test_collect_returns_the_sources_in_order(monkeypatch, http):
    Fake(monkeypatch)
    assert list(collect.collect(False, NOW, http)) == ["pypi", "github"]


def test_collect_marks_fetched_figures_with_the_time_and_no_error(monkeypatch, http):
    Fake(monkeypatch)
    assert collect.collect(False, NOW, http)["pypi"] == collect.Result(PYPI, NOW, False, None)


def test_collect_writes_the_fetched_figures_to_the_cache(monkeypatch, http):
    Fake(monkeypatch)
    collect.collect(False, NOW, http)
    assert cache.read() == {"pypi": cache.Entry(PYPI, NOW), "github": cache.Entry(GITHUB, NOW)}


def test_collect_makes_no_request_when_the_cache_is_fresh(monkeypatch, http):
    fake = Fake(monkeypatch)
    seed(timedelta(minutes=30), pypi=PYPI, github=GITHUB)
    collect.collect(False, NOW, http)
    assert fake.calls == []


def test_collect_marks_a_fresh_cache_read_as_from_cache(monkeypatch, http):
    Fake(monkeypatch)
    seed(timedelta(minutes=30), pypi=PYPI, github=GITHUB)
    then = NOW - timedelta(minutes=30)
    assert collect.collect(False, NOW, http)["github"] == collect.Result(GITHUB, then, True, None)


def test_collect_fetches_again_when_the_cache_is_stale(monkeypatch, http):
    fake = Fake(monkeypatch)
    seed(timedelta(hours=2), pypi=PYPI, github=GITHUB)
    collect.collect(False, NOW, http)
    assert fake.calls == ["pypi", "github"]


def test_collect_fetches_only_the_missing_source(monkeypatch, http):
    fake = Fake(monkeypatch)
    seed(timedelta(minutes=5), github=GITHUB)
    collect.collect(False, NOW, http)
    assert fake.calls == ["pypi"]


def test_collect_fetches_only_the_stale_source(monkeypatch, http):
    fake = Fake(monkeypatch)
    cache.write(
        {
            "pypi": cache.Entry(PYPI, NOW - timedelta(hours=2)),
            "github": cache.Entry(GITHUB, NOW - timedelta(minutes=5)),
        }
    )
    collect.collect(False, NOW, http)
    assert fake.calls == ["pypi"]


def test_collect_keeps_the_fresh_figures_of_the_source_it_did_not_fetch(monkeypatch, http):
    Fake(monkeypatch)
    seed(timedelta(minutes=5), github=GITHUB)
    then = NOW - timedelta(minutes=5)
    assert collect.collect(False, NOW, http)["github"] == collect.Result(GITHUB, then, True, None)


def test_collect_leaves_the_cache_file_alone_when_nothing_is_fetched(monkeypatch, http):
    Fake(monkeypatch)
    seed(timedelta(minutes=5), pypi=PYPI, github=GITHUB)
    before = cache.path().stat().st_mtime_ns
    collect.collect(False, NOW, http)
    assert cache.path().stat().st_mtime_ns == before


def test_collect_leaves_the_cache_alone_when_every_fetch_fails(monkeypatch, http):
    Fake(monkeypatch, pypi="HTTP 500", github="HTTP 500")
    collect.collect(False, NOW, http)
    assert not cache.path().exists()


def test_collect_refresh_fetches_even_when_the_cache_is_fresh(monkeypatch, http):
    fake = Fake(monkeypatch)
    seed(timedelta(minutes=5), pypi=PYPI, github=GITHUB)
    collect.collect(True, NOW, http)
    assert fake.calls == ["pypi", "github"]


def test_collect_offline_with_a_cache_returns_the_cached_figures_and_the_reason(monkeypatch, http):
    Fake(monkeypatch, pypi="HTTP 500", github="HTTP 500")
    seed(timedelta(hours=3), pypi=PYPI, github=GITHUB)
    then = NOW - timedelta(hours=3)
    result = collect.collect(False, NOW, http)["pypi"]
    assert result == collect.Result(PYPI, then, True, "HTTP 500")


def test_collect_offline_without_a_cache_reports_each_failure(monkeypatch, http):
    Fake(monkeypatch, pypi="HTTP 500", github="timeout")
    results = collect.collect(False, NOW, http)
    assert results == {
        "pypi": collect.Result(None, None, False, "HTTP 500"),
        "github": collect.Result(None, None, False, "timeout"),
    }


def test_collect_still_returns_the_other_source_when_one_fails(monkeypatch, http):
    Fake(monkeypatch, pypi="HTTP 500")
    results = collect.collect(False, NOW, http)
    assert results["github"] == collect.Result(GITHUB, NOW, False, None)


def test_collect_keeps_the_cached_entry_of_a_source_that_fails(monkeypatch, http):
    Fake(monkeypatch, pypi="HTTP 500")
    seed(timedelta(hours=3), pypi=PYPI)
    collect.collect(False, NOW, http)
    assert cache.read()["pypi"] == cache.Entry(PYPI, NOW - timedelta(hours=3))


def test_collect_caches_the_source_that_worked_next_to_the_failed_one(monkeypatch, http):
    Fake(monkeypatch, pypi="HTTP 500")
    collect.collect(False, NOW, http)
    assert list(cache.read()) == ["github"]


def test_collect_still_answers_when_the_cache_cannot_be_written(monkeypatch, http, tmp_path):
    Fake(monkeypatch)
    blocker = tmp_path / "blocker"
    blocker.write_text("a file", encoding="utf-8")
    monkeypatch.setattr(cache, "_directory", lambda: blocker / ".nexy")
    assert collect.collect(False, NOW, http)["pypi"].figures == PYPI
