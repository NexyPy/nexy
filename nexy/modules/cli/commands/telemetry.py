"""The nx telemetry commands: see, stop and resume anonymous usage events."""

import typer

from nexy.helpers import telemetry
from nexy.modules.i18n import t

app = typer.Typer(help=t("telemetry.help", "Anonymous usage telemetry"))


@app.command()
def status() -> None:
    """Show whether Nexy records anonymous usage events."""
    typer.echo("enabled" if telemetry.is_enabled() else "disabled")


@app.command()
def disable() -> None:
    """Stop recording anonymous usage events."""
    telemetry.set_enabled(False)
    typer.echo(t("telemetry.disabled", "Telemetry disabled"))


@app.command()
def enable() -> None:
    """Resume recording anonymous usage events."""
    telemetry.set_enabled(True)
    typer.echo(t("telemetry.enabled", "Telemetry enabled"))
