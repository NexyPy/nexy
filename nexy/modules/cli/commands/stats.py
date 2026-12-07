"""`nx stats`: print the public download and GitHub figures of Nexy."""

from __future__ import annotations

from datetime import UTC, datetime

import typer

from nexy.modules.cli.stats import collect, render, sources
from nexy.modules.i18n import t


def stats(
    refresh: bool = typer.Option(
        False,
        "--refresh",
        help=t("stats.help_refresh", "Ignore the one-hour cache and fetch the figures again"),
    ),
    as_json: bool = typer.Option(
        False,
        "--json",
        help=t("stats.help_json", "Print the figures as one JSON object"),
    ),
) -> None:
    """Show public downloads and GitHub figures for Nexy."""
    now = datetime.now(UTC)
    with sources.client() as http:
        results = collect.collect(refresh, now, http)
    if as_json:
        typer.echo(render.as_json(results))
    else:
        for line in render.lines(results):
            typer.echo(line)
    if all(result.figures is None for result in results.values()):
        raise typer.Exit(code=1)
