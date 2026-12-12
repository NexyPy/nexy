"""Print the stats as aligned plain lines, or as one JSON object."""

from __future__ import annotations

import json
from datetime import UTC, datetime

from nexy.modules.cli.stats.collect import Result
from nexy.modules.cli.stats.sources import PACKAGE, REPOSITORY
from nexy.modules.i18n import t

CLICKPY_URL = "https://clickpy.clickhouse.com/dashboard/nexy"
_INDENT = "  "
_Labels = tuple[tuple[str, str], ...]


def _pypi_labels() -> _Labels:
    return (
        ("last_day", t("stats.label.last_day", "Last day")),
        ("last_week", t("stats.label.last_week", "Last week")),
        ("last_month", t("stats.label.last_month", "Last month")),
        ("last_180_days", t("stats.label.last_180_days", "Last 180 days")),
    )


def _github_labels() -> _Labels:
    return (
        ("stars", t("stats.label.stars", "Stars")),
        ("forks", t("stats.label.forks", "Forks")),
        ("open_issues", t("stats.label.open_issues", "Open issues and PRs")),
    )


def _titles() -> dict[str, str]:
    return {
        "pypi": t("stats.pypi.title", "PyPI downloads of {package}").format(package=PACKAGE),
        "github": t("stats.github.title", "GitHub {repository}").format(repository=REPOSITORY),
    }


def _labels() -> dict[str, _Labels]:
    return {"pypi": _pypi_labels(), "github": _github_labels()}


def _moment(moment: datetime) -> str:
    return moment.astimezone(UTC).strftime("%Y-%m-%d %H:%M UTC")


def _rows(rows: list[tuple[str, str]]) -> list[str]:
    width = max(len(label) for label, _ in rows) + 2
    return [f"{_INDENT}{label:<{width}}{value}" for label, value in rows]


def _unavailable(result: Result) -> list[str]:
    reason = result.error or ""
    return [_INDENT + t("stats.unavailable", "Unavailable: {reason}").format(reason=reason)]


def _section(title: str, labels: _Labels, result: Result) -> list[str]:
    if result.figures is None or result.fetched_at is None:
        return [title, *_unavailable(result)]
    figures = result.figures
    rows = [(label, str(figures.get(key, "-"))) for key, label in labels]
    rows.append((t("stats.label.refreshed", "Refreshed"), _moment(result.fetched_at)))
    notice = []
    if result.error:
        stale = t("stats.stale", "Not refreshed ({reason}), showing the figures from {time}")
        notice = [_INDENT + stale.format(reason=result.error, time=_moment(result.fetched_at))]
    return [title, *notice, *_rows(rows)]


def lines(results: dict[str, Result]) -> list[str]:
    """The plain text of the report, one entry per line."""
    titles, labels = _titles(), _labels()
    out: list[str] = []
    for name, result in results.items():
        out.extend(_section(titles[name], labels[name], result))
    out.append(
        t(
            "stats.no_countries",
            "No country breakdown: neither PyPI Stats nor GitHub publishes one.",
        )
    )
    out.append(
        t("stats.per_version", "Per-version downloads need an authenticated source: {url}").format(
            url=CLICKPY_URL
        )
    )
    return out


def _json_entry(result: Result) -> dict[str, object]:
    fetched = result.fetched_at.isoformat() if result.fetched_at else None
    return {
        "figures": result.figures,
        "fetched_at": fetched,
        "from_cache": result.from_cache,
        "error": result.error,
    }


def as_json(results: dict[str, Result]) -> str:
    """One JSON object with each source, and null for the data no source publishes."""
    payload: dict[str, object] = {name: _json_entry(r) for name, r in results.items()}
    payload["countries"] = None
    payload["per_version"] = None
    return json.dumps(payload, indent=2)
