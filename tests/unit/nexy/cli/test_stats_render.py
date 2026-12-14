"""The stats report is plain aligned text, or one JSON object, and says what it could not get."""

from __future__ import annotations

import json
from datetime import UTC, datetime

from nexy.modules.cli.stats import render
from nexy.modules.cli.stats.collect import Result

THEN = datetime(2026, 12, 7, 14, 0, tzinfo=UTC)
PYPI = {"last_day": 109, "last_week": 772, "last_month": 4230, "last_180_days": 20512}
GITHUB = {"stars": 13, "forks": 13, "open_issues": 52}


def live() -> dict[str, Result]:
    return {
        "pypi": Result(PYPI, THEN, False, None),
        "github": Result(GITHUB, THEN, False, None),
    }


def test_lines_start_with_the_pypi_title():
    assert render.lines(live())[0] == "PyPI downloads of nexy"


def test_lines_align_the_pypi_figures_under_their_labels():
    assert render.lines(live())[1:6] == [
        "  Last day       109",
        "  Last week      772",
        "  Last month     4230",
        "  Last 180 days  20512",
        "  Refreshed      2026-12-07 14:00 UTC",
    ]


def test_lines_print_the_github_section_after_the_pypi_one():
    assert render.lines(live())[6:11] == [
        "GitHub NexyPy/nexy",
        "  Stars                13",
        "  Forks                13",
        "  Open issues and PRs  52",
        "  Refreshed            2026-12-07 14:00 UTC",
    ]


def test_lines_say_that_there_is_no_country_breakdown():
    assert render.lines(live())[-2] == (
        "No country breakdown: neither PyPI Stats nor GitHub publishes one."
    )


def test_lines_point_to_clickpy_for_the_per_version_downloads():
    assert render.lines(live())[-1] == (
        "Per-version downloads need an authenticated source: "
        "https://clickpy.clickhouse.com/dashboard/nexy"
    )


def test_lines_for_a_cache_read_without_error_print_like_a_live_read():
    cached = {"pypi": Result(PYPI, THEN, True, None), "github": Result(GITHUB, THEN, True, None)}
    assert render.lines(cached) == render.lines(live())


def test_lines_show_the_reason_and_the_time_when_the_refresh_fails():
    results = live() | {"github": Result(GITHUB, THEN, True, "HTTP 403")}
    assert render.lines(results)[6:8] == [
        "GitHub NexyPy/nexy",
        "  Not refreshed (HTTP 403), showing the figures from 2026-12-07 14:00 UTC",
    ]


def test_lines_keep_the_cached_figures_when_the_refresh_fails():
    results = live() | {"github": Result(GITHUB, THEN, True, "HTTP 403")}
    assert "  Stars                13" in render.lines(results)


def test_lines_show_the_reason_of_a_source_with_no_figures():
    results = live() | {"github": Result(None, None, False, "HTTP 500")}
    assert render.lines(results)[6:8] == ["GitHub NexyPy/nexy", "  Unavailable: HTTP 500"]


def test_lines_print_no_figure_for_a_source_with_no_figures():
    results = live() | {"github": Result(None, None, False, "HTTP 500")}
    assert not any("Stars" in line for line in render.lines(results))


def test_lines_still_print_the_other_source_when_one_has_no_figures():
    results = live() | {"pypi": Result(None, None, False, "timeout")}
    assert "  Stars                13" in render.lines(results)


def test_lines_show_a_dash_for_a_figure_the_cache_does_not_have():
    results = live() | {"github": Result({"stars": 13}, THEN, False, None)}
    assert "  Forks                -" in render.lines(results)


def test_lines_use_only_ascii():
    assert all(line.isascii() for line in render.lines(live()))


def test_lines_print_the_time_in_utc_whatever_the_zone_of_the_value():
    from datetime import timedelta, timezone

    local = THEN.astimezone(timezone(timedelta(hours=5)))
    results = live() | {"github": Result(GITHUB, local, False, None)}
    assert "  Refreshed            2026-12-07 14:00 UTC" in render.lines(results)


def test_as_json_has_the_two_sources_and_the_two_missing_datasets():
    assert list(json.loads(render.as_json(live()))) == [
        "pypi",
        "github",
        "countries",
        "per_version",
    ]


def test_as_json_describes_a_source():
    assert json.loads(render.as_json(live()))["pypi"] == {
        "figures": PYPI,
        "fetched_at": "2026-12-07T14:00:00+00:00",
        "from_cache": False,
        "error": None,
    }


def test_as_json_reports_a_failed_source_with_nulls_and_its_error():
    results = live() | {"github": Result(None, None, False, "HTTP 500")}
    assert json.loads(render.as_json(results))["github"] == {
        "figures": None,
        "fetched_at": None,
        "from_cache": False,
        "error": "HTTP 500",
    }


def test_as_json_has_no_country_and_no_per_version_figures():
    data = json.loads(render.as_json(live()))
    assert (data["countries"], data["per_version"]) == (None, None)


def test_as_json_is_indented():
    assert render.as_json(live()).startswith('{\n  "pypi"')
