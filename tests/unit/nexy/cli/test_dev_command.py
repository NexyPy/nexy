"""`nx dev` end to end with every collaborator replaced: order of events, restarts, clean-up."""

from __future__ import annotations

import importlib
import signal
import threading
from types import SimpleNamespace
from typing import Any

import pytest

from nexy.helpers.common import launcher
from nexy.helpers.server.listening import Endpoint

dev_module = importlib.import_module("nexy.modules.cli.commands.dev")


class Recorder:
    """Shared event log: what happened, in order."""

    def __init__(self) -> None:
        self.events: list[str] = []
        self.reload_callback: Any = None
        self.routes_callback: Any = None

    def __call__(self, event: str) -> None:
        self.events.append(event)

    def count(self, event: str) -> int:
        return self.events.count(event)


class FakeBuildResult:
    def __init__(self, failed: dict[str, Any] | None = None) -> None:
        self.failed = list(failed or {})
        self.errors = failed or {}


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    rec = Recorder()
    state = SimpleNamespace(
        rec=rec,
        use_vite=True,
        build_result=FakeBuildResult(),
        vite_ready=True,
        generate_error=None,
        regenerate_error=None,
        serve_plan=[],  # one entry per uvicorn run: "exit" | "restart" | "interrupt"
        vite_proc=object(),
    )
    config = SimpleNamespace(
        useVite=True,
        useHost="127.0.0.1",
        usePort=3000,
        WATCH_EXTENSIONS_GLOB=["*.py"],
        WATCH_EXCLUDE_PATTERNS=[],
        useDocs="dev",
        useDocsUrl="/docs",
    )

    class FakeServer:
        @staticmethod
        def resolve_ports(host: str, port: int) -> tuple[int, int]:
            return port, 5173

        @staticmethod
        def check_nexy_prod(delete: bool = False) -> None:
            rec("check_prod")

        @staticmethod
        def get_ssl_config(_config: Any) -> tuple[None, None]:
            return None, None

        @staticmethod
        def vite(port: int, ssl: bool) -> object:
            rec(f"vite_start:{port}")
            return state.vite_proc

        @staticmethod
        def wait_for_vite_ready(port: int, process: Any = None) -> bool:
            rec("vite_wait")
            return state.vite_ready

        @staticmethod
        def stop_process(process: Any) -> None:
            rec("stop_process" if process is not None else "stop_process:none")

        @staticmethod
        def get_network_ip() -> str:
            return "192.168.1.2"

    class FakeFrontend:
        def generate(self) -> None:
            rec("frontend")
            if state.generate_error:
                raise state.generate_error
            if rec.count("frontend") > 1 and state.regenerate_error:
                raise state.regenerate_error

    class FakeBuilder:
        def build(self, showlog: bool = False, **kwargs: Any) -> FakeBuildResult:
            rec("build")
            return state.build_result

    class FakeUvicornServer:
        def __init__(self, uvicorn_config: Any) -> None:
            self.config = uvicorn_config
            self.should_exit = False
            self.started = False
            rec("uvicorn_new")

        def run(self) -> None:
            self.started = True
            rec("uvicorn_run")
            step = state.serve_plan.pop(0) if state.serve_plan else "exit"
            if step == "restart":
                rec.reload_callback()
            if step == "routes":
                rec.routes_callback("src/routes/about.nexy")
            if step == "interrupt":
                raise KeyboardInterrupt
            if step == "terminate":
                # What uvicorn does after a SIGTERM: it stops, then raises the signal again.
                signal.raise_signal(signal.SIGTERM)
            if step == "cannot_start":
                raise SystemExit(1)
            if step == "crash":
                raise OSError("boom")

    monkeypatch.setattr(dev_module, "pycache", lambda: rec("pycache"))
    monkeypatch.setattr(dev_module, "abort_on_invalid_config", lambda: rec("validate"))

    class FakeConfig:
        def __new__(cls):
            return config

        @staticmethod
        def reset() -> None:
            rec("config_reset")

    def fail_on_unexpected_wait(_self) -> None:
        raise AssertionError("Unexpected wait for a file change")

    monkeypatch.setattr(dev_module, "Config", FakeConfig)
    monkeypatch.setattr(dev_module._Reloader, "_wait_for_change", fail_on_unexpected_wait)
    monkeypatch.setattr(dev_module, "Server", FakeServer)
    monkeypatch.setattr(dev_module, "FrontendGenerator", FakeFrontend)
    monkeypatch.setattr(dev_module, "Builder", FakeBuilder)
    monkeypatch.setattr(
        dev_module, "ACTION_ENGINE", SimpleNamespace(refresh_client=lambda: rec("actions"))
    )
    monkeypatch.setattr(dev_module.VFS, "set_dev_mode", lambda *_: rec("dev_mode"))
    monkeypatch.setattr(dev_module, "_require_vite_install", lambda: rec("require_vite"))
    monkeypatch.setattr(dev_module, "purge_project_modules", lambda: rec("purge"))
    state.app_error = None

    def import_app() -> None:
        rec("import_app")
        if state.app_error:
            error, state.app_error = state.app_error, None
            raise error

    monkeypatch.setattr(dev_module, "_import_app", import_app)
    monkeypatch.setattr(dev_module, "stop_observer", lambda _o: rec("stop_observer"))

    def create_observer(**kwargs: Any) -> object:
        rec.reload_callback = kwargs["on_reload_api"]
        rec.routes_callback = kwargs["on_routes_changed"]
        rec("observer")
        return object()

    monkeypatch.setattr(dev_module, "create_observer", create_observer)
    for name in ("banner", "entry"):
        monkeypatch.setattr(launcher, name, lambda *a, **k: None)
    monkeypatch.setattr("uvicorn.Config", lambda *a, **k: SimpleNamespace(args=a, kwargs=k))
    monkeypatch.setattr(dev_module, "_DevServer", FakeUvicornServer)
    monkeypatch.delenv(dev_module.DEV_ENV_VAR, raising=False)
    state.config = config
    return state


def test_happy_path_runs_in_order_and_cleans_up(world):
    dev_module.dev()

    events = world.rec.events
    assert events[:2] == ["pycache", "validate"]
    assert events.index("require_vite") < events.index("check_prod") < events.index("build")
    assert events.index("vite_start:5173") < events.index("vite_wait") < events.index("uvicorn_run")
    assert events[-2:] == ["stop_observer", "stop_process"]


def test_the_action_client_is_written_before_vite_starts(world):
    dev_module.dev()
    assert world.rec.events.index("actions") < world.rec.events.index("vite_start:5173")


def test_marks_the_process_as_the_dev_server(world):
    import os

    dev_module.dev()
    assert os.environ[dev_module.DEV_ENV_VAR] == "1"


def test_explicit_host_and_port_win_over_the_config(world, monkeypatch):
    seen = {}
    monkeypatch.setattr(
        dev_module.Server,
        "resolve_ports",
        staticmethod(lambda h, p: seen.update(h=h, p=p) or (p, 1)),
    )
    dev_module.dev(port=4100, host="0.0.0.0")  # noqa: S104 - test value
    assert seen == {"h": "0.0.0.0", "p": 4100}  # noqa: S104


def test_without_vite_nothing_is_started_or_waited_for(world):
    world.config.useVite = False
    dev_module.dev()
    assert "require_vite" not in world.rec.events
    assert not any(e.startswith("vite") for e in world.rec.events)
    assert "uvicorn_run" in world.rec.events


def test_build_failures_stop_vite_but_the_server_still_starts(world):
    world.build_result = FakeBuildResult({"src/routes/a.nexy": None})
    dev_module.dev()
    events = world.rec.events
    assert "vite_wait" not in events
    assert events.index("stop_process") < events.index("uvicorn_run")
    assert events[-1] == "stop_process:none"


def test_vite_that_never_answers_aborts_with_exit_code_1(world):
    world.vite_ready = False
    with pytest.raises(SystemExit) as error:
        dev_module.dev()
    assert error.value.code == 1
    assert "uvicorn_run" not in world.rec.events
    assert world.rec.count("stop_process") == 1


def test_an_initialisation_error_stops_vite_and_exits(world):
    world.generate_error = RuntimeError("boom")
    with pytest.raises(SystemExit) as error:
        dev_module.dev()
    assert error.value.code == 1
    assert "uvicorn_run" not in world.rec.events


def test_a_file_change_restarts_uvicorn_with_fresh_modules(world):
    world.serve_plan = ["restart", "exit"]
    dev_module.dev()
    assert world.rec.count("uvicorn_run") == 2
    assert world.rec.count("uvicorn_new") == 2
    assert world.rec.count("purge") == 2


def test_a_page_that_appears_regenerates_the_client_files_then_restarts(world):
    world.serve_plan = ["routes", "exit"]
    dev_module.dev()
    events = world.rec.events
    assert world.rec.count("uvicorn_run") == 2
    assert world.rec.count("frontend") == 2
    second_start = [i for i, e in enumerate(events) if e == "uvicorn_new"][1]
    assert events.index("frontend", events.index("uvicorn_run")) < second_start


def test_a_python_change_restarts_without_regenerating_the_client_files(world):
    world.serve_plan = ["restart", "exit"]
    dev_module.dev()
    assert world.rec.count("frontend") == 1


def _fix_on_wait(world, monkeypatch):
    """The user saves a fix as soon as dev starts waiting."""

    def fix(self):
        world.rec("waiting")
        self.request_restart()

    monkeypatch.setattr(dev_module._Reloader, "_wait_for_change", fix)


def test_an_application_that_cannot_load_does_not_stop_dev(world, monkeypatch):
    world.serve_plan = ["restart", "exit"]
    world.app_error = KeyError("src")
    _fix_on_wait(world, monkeypatch)
    dev_module.dev()
    assert world.rec.count("waiting") == 1


def test_an_application_that_cannot_load_is_not_served(world, monkeypatch):
    world.serve_plan = ["restart", "exit"]
    world.app_error = KeyError("src")
    _fix_on_wait(world, monkeypatch)
    dev_module.dev()
    assert world.rec.count("uvicorn_run") == 2


def test_the_next_change_after_an_error_loads_the_application_again(world, monkeypatch):
    world.serve_plan = ["restart", "exit"]
    world.app_error = KeyError("src")
    _fix_on_wait(world, monkeypatch)
    dev_module.dev()
    assert world.rec.count("import_app") == 3


def test_a_server_that_cannot_start_does_not_stop_dev(world, monkeypatch):
    world.serve_plan = ["cannot_start", "exit"]
    _fix_on_wait(world, monkeypatch)
    dev_module.dev()
    assert world.rec.count("uvicorn_run") == 2


def test_a_server_that_crashes_does_not_stop_dev(world, monkeypatch):
    world.serve_plan = ["crash", "exit"]
    _fix_on_wait(world, monkeypatch)
    dev_module.dev()
    assert world.rec.count("uvicorn_run") == 2


def test_a_server_that_cannot_start_waits_for_the_next_change(world, monkeypatch):
    world.serve_plan = ["cannot_start", "exit"]
    _fix_on_wait(world, monkeypatch)
    dev_module.dev()
    assert world.rec.count("waiting") == 1


def test_a_failing_regeneration_does_not_stop_the_server(world):
    world.serve_plan = ["routes", "exit"]
    world.regenerate_error = RuntimeError("boom")
    dev_module.dev()
    assert world.rec.count("uvicorn_run") == 2


def test_ctrl_c_still_cleans_up(world):
    world.serve_plan = ["interrupt"]
    dev_module.dev()
    assert world.rec.events[-2:] == ["stop_observer", "stop_process"]


def test_a_sigterm_cleans_up_like_ctrl_c(world):
    world.serve_plan = ["terminate"]
    dev_module.dev()
    assert world.rec.events[-2:] == ["stop_observer", "stop_process"]


def test_dev_gives_back_the_sigterm_handler_it_found(world):
    before = signal.getsignal(signal.SIGTERM)
    dev_module.dev()
    assert signal.getsignal(signal.SIGTERM) is before


def test_a_taken_port_is_named_with_the_one_used(world, monkeypatch, capsys):
    monkeypatch.setattr(dev_module.Server, "resolve_ports", staticmethod(lambda h, p: (p + 1, 1)))
    dev_module.dev()
    assert "Port 3000 is in use, using 3001 instead." in capsys.readouterr().out


def test_a_free_port_says_nothing_about_ports(world, capsys):
    dev_module.dev()
    assert "is in use" not in capsys.readouterr().out


def test_the_observer_watches_what_the_config_says(world, monkeypatch):
    captured = {}
    original = dev_module.create_observer

    def spy(**kwargs):
        captured.update(kwargs)
        return original(**kwargs)

    monkeypatch.setattr(dev_module, "create_observer", spy)
    dev_module.dev()
    assert captured["patterns"] == ["*.py"] and captured["path"] == "."


class TestReloader:
    def test_a_request_stops_the_running_server(self):
        reloader = dev_module._Reloader()
        reloader._server = SimpleNamespace(should_exit=False)
        reloader.request_restart()
        assert reloader.restart_requested and reloader._server.should_exit

    def test_a_request_before_the_server_exists_is_remembered(self):
        reloader = dev_module._Reloader()
        reloader.request_restart()
        assert reloader.restart_requested

    def test_serve_returns_when_no_restart_was_requested(self, world):
        dev_module._Reloader().serve(Endpoint("127.0.0.1", 3000))
        assert world.rec.count("uvicorn_run") == 1


class TestSettleVite:
    def test_failed_routes_drop_vite_without_waiting(self, world):
        session = dev_module._Session(vite=object())
        dev_module._settle_vite(session, FakeBuildResult({"a": None}), 5173)
        assert session.vite is None and "vite_wait" not in world.rec.events

    def test_a_ready_vite_is_kept(self, world):
        session = dev_module._Session(vite=world.vite_proc)
        dev_module._settle_vite(session, FakeBuildResult(), 5173)
        assert session.vite is world.vite_proc

    def test_an_unready_vite_is_dropped_and_exits_1(self, world):
        world.vite_ready = False
        session = dev_module._Session(vite=world.vite_proc)
        with pytest.raises(SystemExit) as error:
            dev_module._settle_vite(session, FakeBuildResult(), 5173)
        assert error.value.code == 1 and session.vite is None


def test_purging_removes_the_application_modules(monkeypatch, world):
    import sys

    monkeypatch.setitem(sys.modules, "__nexy__.src.routes.index", object())
    monkeypatch.setitem(sys.modules, "nexy.modules.routers.app", object())
    dev_module._purge_app_modules()
    assert "__nexy__.src.routes.index" not in sys.modules
    assert "nexy.modules.routers.app" not in sys.modules
    assert world.rec.count("purge") == 1


class TestRestartAnnouncement:
    def test_a_python_change_is_not_announced_twice(self, world, capsys):
        world.serve_plan = ["restart", "exit"]
        dev_module.dev()
        assert "update server" not in capsys.readouterr().out

    def test_a_new_page_says_the_server_is_updating(self, world, capsys):
        world.serve_plan = ["routes", "exit"]
        dev_module.dev()
        assert "update server" in capsys.readouterr().out


def test_dev_says_where_the_api_reference_answers(world, monkeypatch):
    shown: list[str] = []
    monkeypatch.setattr(launcher, "entry", lambda _label, value: shown.append(value))
    dev_module.dev()
    assert "http://localhost:3000/docs" in shown


def test_open_opens_the_local_address_once_the_server_answers(world, monkeypatch):
    opened: list[str] = []
    done = threading.Event()

    def fake_open(url: str) -> bool:
        opened.append(url)
        done.set()
        return True

    monkeypatch.setattr(dev_module.webbrowser, "open", fake_open)
    dev_module.dev(open_browser=True)
    assert done.wait(2), "the browser was never opened"
    assert opened == ["http://localhost:3000"]


def test_without_open_no_browser_is_opened(world, monkeypatch):
    opened: list[str] = []
    monkeypatch.setattr(dev_module.webbrowser, "open", lambda url: opened.append(url) or True)
    dev_module.dev()
    assert opened == []


def test_open_does_not_open_the_browser_again_after_a_reload(world, monkeypatch):
    opened: list[str] = []
    done = threading.Event()

    def fake_open(url: str) -> bool:
        opened.append(url)
        done.set()
        return True

    monkeypatch.setattr(dev_module.webbrowser, "open", fake_open)
    world.serve_plan = ["restart", "exit"]
    dev_module.dev(open_browser=True)
    assert done.wait(2), "the browser was never opened"
    assert world.rec.count("uvicorn_run") == 2
    assert opened == ["http://localhost:3000"]


class TestBrowserOpener:
    def test_a_server_that_stops_before_listening_opens_nothing(self, monkeypatch):
        opened: list[str] = []
        monkeypatch.setattr(dev_module.webbrowser, "open", lambda url: opened.append(url) or True)
        opener = dev_module._BrowserOpener("http://localhost:3000")
        server = SimpleNamespace(started=False)
        opener.open_once_started(server, lambda: False)
        assert opened == []

    def test_the_address_waits_for_the_next_server_that_listens(self, monkeypatch):
        opened: list[str] = []
        monkeypatch.setattr(dev_module.webbrowser, "open", lambda url: opened.append(url) or True)
        opener = dev_module._BrowserOpener("http://localhost:3000")
        opener.open_once_started(SimpleNamespace(started=False), lambda: False)
        opener.open_once_started(SimpleNamespace(started=True), lambda: True)
        opener.open_once_started(SimpleNamespace(started=True), lambda: True)
        assert opened == ["http://localhost:3000"]

    def test_the_address_opens_once_a_waiting_server_listens(self, monkeypatch):
        opened: list[str] = []
        naps: list[float] = []
        monkeypatch.setattr(dev_module.webbrowser, "open", lambda url: opened.append(url) or True)
        monkeypatch.setattr(dev_module.time, "sleep", naps.append)
        opener = dev_module._BrowserOpener("http://localhost:3000")
        server = SimpleNamespace(started=False)

        def still_running() -> bool:
            server.started = True  # the server listens while the opener waits
            return True

        opener.open_once_started(server, still_running)
        assert naps == [0.05]
        assert opened == ["http://localhost:3000"]

    def test_without_an_address_no_watch_starts(self, monkeypatch):
        started: list[object] = []
        monkeypatch.setattr(dev_module.threading, "Thread", lambda *a, **k: started.append(k))
        dev_module._BrowserOpener(None).watch(SimpleNamespace(started=True), lambda: True)
        assert started == []


def test_a_ctrl_c_still_asks_uvicorn_to_stop():
    server = dev_module._DevServer(SimpleNamespace())
    server.handle_exit(signal.SIGINT, None)
    assert server.should_exit is True


def test_repeated_ctrl_c_keeps_the_shutdown_graceful():
    server = dev_module._DevServer(SimpleNamespace())
    for _ in range(2):
        server.handle_exit(signal.SIGINT, None)
    assert server.force_exit is False


def test_sigterm_still_stops_uvicorn():
    server = dev_module._DevServer(SimpleNamespace())
    server.handle_exit(signal.SIGTERM, None)
    assert server.should_exit is True
