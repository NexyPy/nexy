"""The public sources of `nx stats` are read over HTTP and any failure becomes a SourceError."""

from __future__ import annotations

from datetime import date, timedelta

import httpx
import pytest

from nexy.__version__ import __version__
from nexy.modules.cli.stats import sources

RECENT = {"data": {"last_day": 109, "last_month": 4230, "last_week": 772}, "package": "nexy"}
OVERALL = {
    "data": [
        {"category": "without_mirrors", "date": "2026-06-09", "downloads": 2},
        {"category": "with_mirrors", "date": "2026-06-09", "downloads": 50},
        {"category": "without_mirrors", "date": "2026-06-10", "downloads": 20510},
    ]
}
TODAY = date(2026, 6, 11)
REPOSITORY = {"stargazers_count": 13, "forks_count": 14, "open_issues_count": 52, "name": "nexy"}


def http(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def pypi_handler(recent=RECENT, overall=OVERALL):
    def handler(request: httpx.Request) -> httpx.Response:
        body = recent if request.url.path.endswith("/recent") else overall
        return httpx.Response(200, json=body)

    return handler


def answer(status: int = 200, **kwargs):
    return lambda _request: httpx.Response(status, **kwargs)


def refuse(_request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("no network")


def test_fetch_pypi_reads_the_recent_downloads():
    figures = sources.fetch_pypi(http(pypi_handler()))
    assert [figures["last_day"], figures["last_week"], figures["last_month"]] == [109, 772, 4230]


def rows(*days: tuple[date, int]) -> dict:
    return {
        "data": [
            {"category": "without_mirrors", "date": d.isoformat(), "downloads": n} for d, n in days
        ]
    }


def test_fetch_pypi_sums_the_downloads_without_mirrors():
    assert sources.fetch_pypi(http(pypi_handler()), TODAY)["last_180_days"] == 20512


def test_fetch_pypi_leaves_out_a_row_older_than_180_days():
    overall = rows((TODAY - timedelta(days=181), 7), (TODAY, 3))
    assert sources.fetch_pypi(http(pypi_handler(overall=overall)), TODAY)["last_180_days"] == 3


def test_fetch_pypi_counts_a_row_exactly_180_days_old():
    overall = rows((TODAY - timedelta(days=180), 7), (TODAY, 3))
    assert sources.fetch_pypi(http(pypi_handler(overall=overall)), TODAY)["last_180_days"] == 10


def test_fetch_pypi_counts_from_the_current_day_by_default():
    overall = rows((date(2000, 1, 1), 7))
    assert sources.fetch_pypi(http(pypi_handler(overall=overall)))["last_180_days"] == 0


def test_fetch_pypi_rejects_a_row_with_a_malformed_date():
    overall = {"data": [{"category": "without_mirrors", "date": "last week", "downloads": 1}]}
    with pytest.raises(sources.SourceError, match="date"):
        sources.fetch_pypi(http(pypi_handler(overall=overall)), TODAY)


def test_fetch_pypi_rejects_a_row_without_a_date():
    overall = {"data": [{"category": "without_mirrors", "downloads": 1}]}
    with pytest.raises(sources.SourceError, match="date"):
        sources.fetch_pypi(http(pypi_handler(overall=overall)), TODAY)


def test_pypi_url_is_built_from_the_package():
    assert sources.PYPI_URL.endswith(f"/packages/{sources.PACKAGE}")


def test_github_url_is_built_from_the_repository():
    assert sources.GITHUB_URL.endswith(f"/repos/{sources.REPOSITORY}")


def test_fetch_pypi_asks_for_the_figures_without_mirrors():
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return pypi_handler()(request)

    sources.fetch_pypi(http(handler))
    assert f"{sources.PYPI_URL}/overall?mirrors=false" in seen


def test_fetch_pypi_rejects_a_recent_figure_that_is_missing():
    broken = {"data": {"last_day": 1, "last_week": 2}}
    with pytest.raises(sources.SourceError, match="last_month"):
        sources.fetch_pypi(http(pypi_handler(recent=broken)))


def test_fetch_pypi_rejects_a_figure_of_the_wrong_type():
    broken = {"data": {"last_day": "1", "last_week": 2, "last_month": 3}}
    with pytest.raises(sources.SourceError, match="last_day"):
        sources.fetch_pypi(http(pypi_handler(recent=broken)))


def test_fetch_pypi_rejects_an_overall_payload_without_rows():
    with pytest.raises(sources.SourceError, match="data"):
        sources.fetch_pypi(http(pypi_handler(overall={"data": {}})))


def test_fetch_pypi_rejects_an_overall_row_without_downloads():
    rows = {"data": [{"category": "without_mirrors"}]}
    with pytest.raises(sources.SourceError, match="downloads"):
        sources.fetch_pypi(http(pypi_handler(overall=rows)))


def test_fetch_pypi_rejects_a_payload_that_is_not_an_object():
    with pytest.raises(sources.SourceError, match="data"):
        sources.fetch_pypi(http(answer(json=[1, 2])))


def test_fetch_github_reads_the_repository_figures():
    figures = sources.fetch_github(http(answer(json=REPOSITORY)))
    assert figures == {"stars": 13, "forks": 14, "open_issues": 52}


def test_fetch_github_asks_for_the_github_media_type():
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.headers["Accept"])
        return httpx.Response(200, json=REPOSITORY)

    sources.fetch_github(http(handler))
    assert seen == ["application/vnd.github+json"]


def test_fetch_github_rejects_a_missing_figure():
    with pytest.raises(sources.SourceError, match="forks_count"):
        sources.fetch_github(http(answer(json={"stargazers_count": 1})))


def test_a_server_error_is_a_source_error_with_the_status():
    with pytest.raises(sources.SourceError, match="HTTP 500"):
        sources.fetch_github(http(answer(500)))


def test_a_rate_limit_is_a_source_error_with_the_status():
    with pytest.raises(sources.SourceError, match="HTTP 403"):
        sources.fetch_github(http(answer(403, json={"message": "rate limit exceeded"})))


def test_a_connection_failure_is_a_source_error():
    with pytest.raises(sources.SourceError, match="ConnectError"):
        sources.fetch_pypi(http(refuse))


def test_a_timeout_is_a_source_error():
    def slow(_request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("too slow")

    with pytest.raises(sources.SourceError, match="ReadTimeout"):
        sources.fetch_github(http(slow))


def test_invalid_json_is_a_source_error():
    with pytest.raises(sources.SourceError, match="invalid JSON"):
        sources.fetch_github(http(answer(content=b"<html>")))


def test_sources_lists_pypi_before_github():
    assert list(sources.SOURCES) == ["pypi", "github"]


def test_sources_maps_each_name_to_its_fetch():
    assert {"pypi": sources.fetch_pypi, "github": sources.fetch_github} == sources.SOURCES


def test_client_has_a_short_timeout():
    with sources.client() as built:
        assert built.timeout == httpx.Timeout(3.0)


def test_client_identifies_the_cli_and_its_version():
    with sources.client() as built:
        assert built.headers["User-Agent"] == f"nexy-cli/{__version__}"


def test_client_sends_no_credentials():
    with sources.client() as built:
        assert "authorization" not in built.headers
