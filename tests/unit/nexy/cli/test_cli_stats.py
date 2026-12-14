"""`nx stats` end to end: the real CLI with both HTTP APIs and the cache stubbed."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest
from typer.testing import CliRunner

from nexy.helpers import telemetry
from nexy.modules.cli import CLI
from nexy.modules.cli.stats import cache, sources

runner = CliRunner()
_PYPI = {"data": {"last_day": 11, "last_week": 222, "last_month": 3333}}
_OVERALL = {"data": [{"category": "without_mirrors", "date": "2026-01-01", "downloads": 44444}]}
_GITHUB = {"stargazers_count": 555, "forks_count": 66, "open_issues_count": 7}


class Network:
    """A stubbed network: serves both APIs, counts the requests, and can go offline."""

    def __init__(self, online: bool = True) -> None:
        self.requests = 0
        self.online = online
        self.fail_hosts: tuple[str, ...] = ()

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests += 1
        if not self.online or any(host in request.url.host for host in self.fail_hosts):
            raise httpx.ConnectError("offline", request=request)
        if "github" in request.url.host:
            return httpx.Response(200, json=_GITHUB)
        return httpx.Response(200, json=_OVERALL if request.url.path.endswith("overall") else _PYPI)


@pytest.fixture
def network(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Network:
    net = Network()
    monkeypatch.setenv("NEXY_TELEMETRY_DISABLED", "1")
    monkeypatch.setattr(telemetry, "_directory", lambda: tmp_path / ".telemetry")
    monkeypatch.setattr(cache, "_directory", lambda: tmp_path / ".nexy")
    monkeypatch.setattr(
        sources, "client", lambda: httpx.Client(transport=httpx.MockTransport(net.handler))
    )
    return net


def _run(*args: str) -> str:
    return runner.invoke(CLI, ["stats", *args]).output


@pytest.mark.usefixtures("network")
def test_stats_prints_the_stars() -> None:
    assert "555" in _run()


@pytest.mark.usefixtures("network")
def test_stats_prints_the_downloads_of_the_last_month() -> None:
    assert "3333" in _run()


@pytest.mark.usefixtures("network")
def test_stats_json_prints_the_stars() -> None:
    assert json.loads(_run("--json"))["github"]["figures"]["stars"] == 555


@pytest.mark.usefixtures("network")
def test_stats_json_prints_the_downloads_of_the_last_day() -> None:
    assert json.loads(_run("--json"))["pypi"]["figures"]["last_day"] == 11


def test_stats_exits_with_one_when_no_source_has_figures(network: Network) -> None:
    network.online = False
    assert runner.invoke(CLI, ["stats"]).exit_code == 1


def test_stats_json_exits_with_one_when_no_source_has_figures(network: Network) -> None:
    network.online = False
    assert runner.invoke(CLI, ["stats", "--json"]).exit_code == 1


def test_stats_exits_with_zero_when_one_source_fails(network: Network) -> None:
    network.fail_hosts = ("github",)
    assert runner.invoke(CLI, ["stats"]).exit_code == 0


def test_stats_exits_with_zero_when_offline_with_a_cache(network: Network) -> None:
    _run()
    network.online = False
    assert runner.invoke(CLI, ["stats", "--refresh"]).exit_code == 0


def test_stats_names_the_failed_source_when_offline(network: Network) -> None:
    network.online = False
    assert "Unavailable" in _run()


def test_stats_makes_no_request_within_the_hour(network: Network) -> None:
    _run()
    before = network.requests
    _run()
    assert network.requests == before


def test_stats_refresh_makes_requests_when_the_cache_is_fresh(network: Network) -> None:
    _run()
    before = network.requests
    _run("--refresh")
    assert network.requests > before


def test_stats_offline_prints_the_cached_figures(network: Network) -> None:
    _run()
    network.online = False
    assert "555" in _run("--refresh")


def test_stats_offline_says_the_figures_are_not_refreshed(network: Network) -> None:
    _run()
    network.online = False
    assert "Not refreshed" in _run("--refresh")


def test_stats_is_listed_in_the_help() -> None:
    assert "stats" in runner.invoke(CLI, ["--help"]).output
