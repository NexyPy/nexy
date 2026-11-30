"""Anonymous CLI events stay in the user's home, with an opt-out and a debug mode."""

from __future__ import annotations

import json
import platform
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from nexy.__version__ import __version__
from nexy.helpers import telemetry

_EVENTS = Path(".nexy/telemetry.jsonl")
_SETTINGS = Path(".nexy/telemetry.json")


def _lines(tmp_path: Path) -> list[str]:
    return (tmp_path / _EVENTS).read_text(encoding="utf-8").splitlines()


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(telemetry, "_directory", lambda: tmp_path / ".nexy")
    return tmp_path


@pytest.mark.usefixtures("home")
class TestRecord:
    def test_an_event_names_the_command_and_the_framework(self, home: Path) -> None:
        telemetry.record("command", command="build")

        assert json.loads(_lines(home)[0]) == {
            "event": "command",
            "version": __version__,
            "os": platform.system(),
            "command": "build",
        }

    def test_events_are_appended(self, home: Path) -> None:
        telemetry.record("command", command="build")
        telemetry.record("command", command="dev")

        assert len(_lines(home)) == 2

    def test_no_path_or_environment_value_is_recorded(self, home: Path) -> None:
        telemetry.record("command", command="build")

        assert not any(str(home) in line for line in _lines(home))


@pytest.mark.usefixtures("home")
class TestOptOut:
    def test_it_is_on_by_default(self) -> None:
        assert telemetry.is_enabled() is True

    def test_an_environment_variable_turns_it_off(self, monkeypatch) -> None:
        monkeypatch.setenv("NEXY_TELEMETRY_DISABLED", "1")

        assert telemetry.is_enabled() is False

    def test_a_saved_choice_turns_it_off(self) -> None:
        telemetry.set_enabled(False)

        assert telemetry.is_enabled() is False

    def test_a_saved_enable_keeps_it_on(self) -> None:
        telemetry.set_enabled(False)
        telemetry.set_enabled(True)

        assert telemetry.is_enabled() is True

    def test_a_corrupt_setting_defaults_to_on(self, home: Path) -> None:
        settings = home / _SETTINGS
        settings.parent.mkdir(parents=True)
        settings.write_text("not json", encoding="utf-8")

        assert telemetry.is_enabled() is True

    def test_a_setting_that_is_not_an_object_defaults_to_on(self, home: Path) -> None:
        settings = home / _SETTINGS
        settings.parent.mkdir(parents=True)
        settings.write_text("[]", encoding="utf-8")

        assert telemetry.is_enabled() is True

    def test_the_environment_variable_wins_over_a_saved_enable(self, monkeypatch) -> None:
        telemetry.set_enabled(True)
        monkeypatch.setenv("NEXY_TELEMETRY_DISABLED", "1")

        assert telemetry.is_enabled() is False

    def test_a_disabled_environment_writes_no_event(self, home: Path, monkeypatch) -> None:
        monkeypatch.setenv("NEXY_TELEMETRY_DISABLED", "1")

        telemetry.record("command", command="build")

        assert not (home / _EVENTS).exists()

    def test_a_saved_disable_writes_no_event(self, home: Path) -> None:
        telemetry.set_enabled(False)

        telemetry.record("command", command="build")

        assert not (home / _EVENTS).exists()


@pytest.mark.usefixtures("home")
class TestEndpoint:
    def test_the_event_is_posted_to_the_endpoint(self, monkeypatch) -> None:
        launched: list[tuple[str, dict]] = []
        monkeypatch.setenv("NEXY_TELEMETRY_ENDPOINT", "https://example.com/events")
        monkeypatch.setattr(telemetry, "_launch", lambda url, data: launched.append((url, data)))

        telemetry.record("command", command="build")

        assert launched[0][0] == "https://example.com/events"

    def test_the_event_is_still_written_locally(self, home: Path, monkeypatch) -> None:
        monkeypatch.setenv("NEXY_TELEMETRY_ENDPOINT", "https://example.com/events")
        monkeypatch.setattr(telemetry, "_launch", lambda *_: None)

        telemetry.record("command", command="build")

        assert json.loads(_lines(home)[0])["command"] == "build"

    def test_a_non_http_endpoint_is_ignored(self, monkeypatch) -> None:
        launched: list[tuple[str, dict]] = []
        monkeypatch.setenv("NEXY_TELEMETRY_ENDPOINT", "ftp://example.com")
        monkeypatch.setattr(telemetry, "_launch", lambda url, data: launched.append((url, data)))

        telemetry.record("command", command="build")

        assert launched == []

    def test_the_launch_starts_a_daemon_thread(self, monkeypatch) -> None:
        seen: list[bool] = []

        class Thread:
            def __init__(self, **kwargs) -> None:
                seen.append(kwargs["daemon"])

            def start(self) -> None:
                pass

        monkeypatch.setattr(telemetry.threading, "Thread", Thread)

        telemetry._launch("https://example.com", {"event": "command"})

        assert seen == [True]

    def test_a_post_sends_the_payload_as_json(self, monkeypatch) -> None:
        calls: list[tuple[str, dict, float]] = []

        def post(url, json, timeout):
            calls.append((url, json, timeout))

        monkeypatch.setitem(sys.modules, "httpx", SimpleNamespace(post=post, HTTPError=Exception))

        telemetry._post("https://example.com", {"event": "command"})

        assert calls == [("https://example.com", {"event": "command"}, 2.0)]

    def test_a_failed_post_is_ignored(self, monkeypatch) -> None:
        def post(_url, _json, _timeout):
            raise ValueError("offline")

        monkeypatch.setitem(sys.modules, "httpx", SimpleNamespace(post=post, HTTPError=Exception))

        assert telemetry._post("https://example.com", {"event": "command"}) is None


class TestDebug:
    def test_it_prints_the_event_instead_of_writing_it(self, monkeypatch, capsys) -> None:
        monkeypatch.setenv("NEXY_TELEMETRY_DEBUG", "1")

        telemetry.record("command", command="build")

        payload = {
            "command": "build",
            "event": "command",
            "os": platform.system(),
            "version": __version__,
        }
        expected = f"[telemetry] {json.dumps(payload, sort_keys=True)}"
        assert capsys.readouterr().err.strip() == expected

    def test_it_leaves_no_event_file(self, home: Path, monkeypatch) -> None:
        monkeypatch.setenv("NEXY_TELEMETRY_DEBUG", "1")

        telemetry.record("command", command="build")

        assert not (home / _EVENTS).exists()
