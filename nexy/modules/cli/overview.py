"""What `nx` prints when it is run without a command: the version and the commands."""

from __future__ import annotations

from rich.text import Text

from nexy.__version__ import __version__
from nexy.helpers.common.console import console
from nexy.modules.i18n import t


def _commands() -> list[tuple[str, str]]:
    """(usage, description) of each command, in the order they are shown."""
    return [
        (
            "new [dim]<project-name>[/dim]",
            t("cli.cmd.new", "Create a new project in a new directory"),
        ),
        ("init", t("cli.cmd.init", "Initialize Nexy in the current directory")),
        ("dev", t("cli.cmd.dev", "Start local development server with hot reload")),
        ("start", t("cli.cmd.start", "Start production server")),
        ("build", t("cli.cmd.build", "Compile project for production deployment")),
        ("check", t("cli.cmd.check", "Run type checking across all project files")),
        (
            "info",
            t("cli.cmd.info", "Print environment and project versions in one block"),
        ),
        ("stats", t("cli.cmd.stats", "Show public downloads and GitHub figures for Nexy")),
        ("format", t("cli.cmd.format", "Auto-format all project files")),
        ("test", t("cli.cmd.test", "Run tests (--server / --client)")),
        ("migrate", t("cli.cmd.migrate", "Run ORM migrations (auto-detects ORM)")),
        ("skills", t("cli.cmd.skills", "Add skills and AGENTS.md for coding agents")),
    ]


def _plain(usage: str) -> str:
    """*usage* without its markup: what the terminal shows, so what the padding must measure."""
    return Text.from_markup(usage).plain


def _print_commands() -> None:
    commands = _commands()
    width = max(len(_plain(usage)) for usage, _ in commands)
    for usage, description in commands:
        padding = " " * (width - len(_plain(usage)))
        console.print(f"  [yellow]{usage}[/yellow]{padding}  {description}")


def print_overview() -> None:
    header = t("cli.commands_header", "Available Commands:")
    usage = t("cli.usage", "Run nx or nexy <command> --help for detailed usage")
    console.print()
    console.print(f"[bold green]nexy[/bold green] [dim]{__version__}[/dim]")
    console.print()
    console.print(f"[bold cyan]{header}[/bold cyan]")
    _print_commands()
    console.print()
    console.print(f"[dim]{usage}[/dim]")
    console.print()
