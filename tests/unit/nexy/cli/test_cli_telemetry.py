"""The nx telemetry commands expose the opt-out and the CLI records its commands."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from nexy.helpers import telemetry
from nexy.modules.cli import CLI

_EVENTS = Path(".nexy/telemetry.jsonl")


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(telemetry, "_directory", lambda: tmp_path / ".nexy")
    return tmp_path


@pytest.mark.usefixtures("home")
def test_status_reports_enabled_by_default() -> None:
    result = CliRunner().invoke(CLI, ["telemetry", "status"])

    assert result.stdout.strip() == "enabled"


@pytest.mark.usefixtures("home")
def test_disable_persists_the_choice() -> None:
    CliRunner().invoke(CLI, ["telemetry", "disable"])

    assert telemetry.is_enabled() is False


@pytest.mark.usefixtures("home")
def test_enable_persists_the_choice() -> None:
    CliRunner().invoke(CLI, ["telemetry", "disable"])
    CliRunner().invoke(CLI, ["telemetry", "enable"])

    assert telemetry.is_enabled() is True


def test_a_cli_command_records_its_name(home: Path) -> None:
    CliRunner().invoke(CLI, ["routes"])

    line = (home / _EVENTS).read_text(encoding="utf-8").splitlines()[0]
    assert json.loads(line)["command"] == "routes"


def test_the_telemetry_command_is_not_recorded(home: Path) -> None:
    CliRunner().invoke(CLI, ["telemetry", "status"])

    assert not (home / _EVENTS).exists()
