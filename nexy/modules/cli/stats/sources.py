"""The public HTTP sources of `nx stats`: PyPI Stats and the GitHub repository API."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from nexy.__version__ import __version__

if TYPE_CHECKING:
    from collections.abc import Callable

    import httpx

PACKAGE = "nexy"
REPOSITORY = "NexyPy/nexy"
PYPI_URL = f"https://pypistats.org/api/packages/{PACKAGE}"
GITHUB_URL = f"https://api.github.com/repos/{REPOSITORY}"
TIMEOUT = 3.0
WINDOW = timedelta(days=180)

_NO_MIRRORS = "without_mirrors"
_RECENT = ("last_day", "last_week", "last_month")
_GITHUB_FIELDS = (
    ("stars", "stargazers_count"),
    ("forks", "forks_count"),
    ("open_issues", "open_issues_count"),
)


class SourceError(Exception):
    """A source could not give its figures; the message is a short plain reason."""


def client() -> httpx.Client:
    """A client with a short timeout that sends no credentials and nothing about the project."""
    import httpx

    return httpx.Client(timeout=TIMEOUT, headers={"User-Agent": f"nexy-cli/{__version__}"})


def _get_json(
    http: httpx.Client, url: str, params: dict[str, str] | None = None, accept: str | None = None
) -> Any:
    import httpx

    headers = {"Accept": accept} if accept else None
    try:
        response = http.get(url, params=params, headers=headers)
    except httpx.HTTPError as err:
        raise SourceError(f"request failed ({type(err).__name__})") from err
    if not response.is_success:
        raise SourceError(f"HTTP {response.status_code}")
    try:
        return response.json()
    except ValueError as err:
        raise SourceError("invalid JSON") from err


def _field[T](payload: object, key: str, kind: type[T]) -> T:
    value = payload.get(key) if isinstance(payload, dict) else None
    if not isinstance(value, kind):
        raise SourceError(f"unexpected response, check '{key}'")
    return value


def _day(row: object) -> date:
    try:
        return date.fromisoformat(_field(row, "date", str))
    except ValueError as err:
        raise SourceError("unexpected response, check 'date'") from err


def _downloads_total(overall: object, since: date) -> int:
    total = 0
    for row in _field(overall, "data", list):
        if _field(row, "category", str) != _NO_MIRRORS:
            continue
        downloads = _field(row, "downloads", int)
        if _day(row) >= since:
            total += downloads
    return total


def fetch_pypi(http: httpx.Client, today: date | None = None) -> dict[str, int]:
    """Downloads of the last day, week, month and the last 180 days, mirrors excluded."""
    since = (today or datetime.now(UTC).date()) - WINDOW
    recent = _field(_get_json(http, f"{PYPI_URL}/recent"), "data", dict)
    figures = {key: _field(recent, key, int) for key in _RECENT}
    overall = _get_json(http, f"{PYPI_URL}/overall", params={"mirrors": "false"})
    figures["last_180_days"] = _downloads_total(overall, since)
    return figures


def fetch_github(http: httpx.Client) -> dict[str, int]:
    """Stars, forks and open issues (pull requests included) of the repository."""
    repository = _get_json(http, GITHUB_URL, accept="application/vnd.github+json")
    return {name: _field(repository, key, int) for name, key in _GITHUB_FIELDS}


SOURCES: dict[str, Callable[[httpx.Client], dict[str, int]]] = {
    "pypi": fetch_pypi,
    "github": fetch_github,
}
