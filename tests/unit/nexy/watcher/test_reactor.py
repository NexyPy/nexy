"""What the dev server does for each kind of change."""

from __future__ import annotations

import sys
import types
from pathlib import Path

import pytest

from nexy.helpers.fs.vfs import VFS
from nexy.modules.builder import fingerprints
from nexy.modules.cli.devtools.watch import notify
from nexy.modules.cli.devtools.watch.changes import FileChange
from nexy.modules.cli.devtools.watch.reactor import ChangeReactor
from nexy.modules.compiler import Compiler
from nexy.modules.runtime.hmr import HMR_MANAGER

PAGES = ["about.nexy", "guide.md", "post.mdx", "users.tsx"]


class Calls:
    def __init__(self) -> None:
        self.restarts = 0
        self.structure: list[str] = []
        self.compiled: list[str] = []
        self.broadcasts: list[str] = []

    def restart(self) -> None:
        self.restarts += 1

    def changed(self, path: str) -> None:
        self.structure.append(path)


class FakeCompiler:
    def __init__(self, calls: Calls, fail: Exception | None = None) -> None:
        self.calls = calls
        self.fail = fail

    def compile(self, path: str) -> None:
        if self.fail:
            raise self.fail
        self.calls.compiled.append(path)


@pytest.fixture(autouse=True)
def _clean_vfs():
    yield
    VFS().clear()


@pytest.fixture
def calls() -> Calls:
    return Calls()


@pytest.fixture
def project(nexy_project, tmp_path: Path, monkeypatch) -> Path:
    nexy_project("useFF = react()", imports="from nexy.frontend import react\n")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "src" / "routes").mkdir(parents=True)
    return tmp_path


@pytest.fixture
def reactor(calls: Calls, project: Path) -> ChangeReactor:
    del project  # the project must exist (cwd and config) before the reactor reads them
    return ChangeReactor(FakeCompiler(calls), calls.restart, calls.changed)


@pytest.fixture(autouse=True)
def _hmr(calls: Calls, monkeypatch):
    async def broadcast(path: str = "") -> None:
        calls.broadcasts.append(path)

    monkeypatch.setattr(HMR_MANAGER, "loop", object())
    monkeypatch.setattr(HMR_MANAGER, "broadcast_reload", broadcast)
    monkeypatch.setattr(notify, "_run_on_hmr_loop", lambda coroutine: _drive(coroutine))


def _drive(coroutine) -> None:
    import asyncio

    asyncio.run(coroutine)


def _file(root: Path, rel: str, text: str = "x") -> str:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return rel


class TestPagesThatAppear:
    @pytest.mark.parametrize("name", PAGES)
    def test_a_new_page_changes_the_routes(self, reactor, calls, project, name):
        rel = _file(project, f"src/routes/{name}")
        reactor.react(FileChange("created", rel))
        assert calls.structure == [rel]

    def test_a_new_python_route_restarts_the_server(self, reactor, calls, project):
        rel = _file(project, "src/routes/users.py", "x = 1\n")
        reactor.react(FileChange("created", rel))
        assert calls.restarts == 1 and calls.structure == []

    def test_a_new_file_outside_the_routes_is_left_to_vite(self, reactor, calls, project):
        rel = _file(project, "src/components/card.tsx")
        reactor.react(FileChange("created", rel))
        assert calls.structure == [] and calls.restarts == 0


class TestPagesThatDisappear:
    @pytest.mark.parametrize("name", PAGES)
    def test_a_removed_page_changes_the_routes(self, reactor, calls, name):
        reactor.react(FileChange("deleted", f"src/routes/{name}"))
        assert calls.structure == [f"src/routes/{name}"]

    def test_a_removed_python_route_restarts_the_server(self, reactor, calls):
        reactor.react(FileChange("deleted", "src/routes/users.py"))
        assert calls.restarts == 1

    def test_a_removed_file_outside_the_routes_is_ignored(self, reactor, calls):
        reactor.react(FileChange("deleted", "src/components/card.tsx"))
        assert calls.structure == [] and calls.restarts == 0

    def test_a_removed_component_refreshes_the_browser(self, reactor, calls):
        reactor.react(FileChange("deleted", "src/components/card.nexy"))
        assert calls.broadcasts == ["src/components/card.nexy"]


class TestDirectories:
    def test_a_new_directory_of_pages_changes_the_routes(self, reactor, calls):
        reactor.react(FileChange("created", "src/routes/blog"))
        assert calls.structure == ["src/routes/blog"]

    def test_a_removed_directory_of_pages_changes_the_routes(self, reactor, calls):
        reactor.react(FileChange("deleted", "src/routes/blog"))
        assert calls.structure == ["src/routes/blog"]

    def test_a_touched_directory_changes_nothing(self, reactor, calls):
        reactor.react(FileChange("modified", "src/routes/blog"))
        assert calls.structure == []

    def test_a_directory_outside_the_routes_is_ignored(self, reactor, calls):
        reactor.react(FileChange("deleted", "src/components/ui"))
        assert calls.structure == []


class TestEditedFiles:
    def test_a_page_is_compiled_then_the_browser_refreshes(self, reactor, calls, project):
        rel = _file(project, "src/routes/about.nexy")
        reactor.react(FileChange("modified", rel))
        assert calls.compiled == [rel] and calls.broadcasts == [rel]

    def test_a_page_edit_does_not_change_the_routes(self, reactor, calls, project):
        rel = _file(project, "src/routes/about.nexy")
        reactor.react(FileChange("modified", rel))
        assert calls.structure == [] and calls.restarts == 0

    def test_a_markdown_page_refreshes_the_browser(self, reactor, calls, project):
        rel = _file(project, "src/routes/guide.md")
        reactor.react(FileChange("modified", rel))
        assert calls.broadcasts == [rel]

    def test_an_mdx_page_is_compiled_but_left_to_vite(self, reactor, calls, project):
        rel = _file(project, "src/routes/post.mdx")
        reactor.react(FileChange("modified", rel))
        assert calls.compiled == [rel] and calls.broadcasts == []

    def test_a_framework_file_is_left_to_vite(self, reactor, calls, project):
        rel = _file(project, "src/components/card.tsx")
        reactor.react(FileChange("modified", rel))
        assert calls.compiled == [] and calls.broadcasts == [] and calls.restarts == 0

    def test_python_restarts_the_server_without_a_broadcast(self, reactor, calls, project):
        rel = _file(project, "src/services.py", "x = 1\n")
        reactor.react(FileChange("modified", rel))
        assert calls.restarts == 1 and calls.broadcasts == []

    def test_a_file_that_vanished_is_skipped(self, reactor, calls):
        reactor.react(FileChange("modified", "src/gone.py"))
        assert calls.restarts == 0


class TestBrokenFiles:
    def test_python_that_does_not_parse_keeps_the_running_server(self, reactor, calls, project):
        rel = _file(project, "src/routes/users.py", "def GET(:\n")
        reactor.react(FileChange("modified", rel))
        assert calls.restarts == 0

    def test_python_that_does_not_parse_says_what_is_wrong(self, reactor, project, capsys):
        rel = _file(project, "src/routes/users.py", "def GET(:\n")
        reactor.react(FileChange("modified", rel))
        assert "SyntaxError" in capsys.readouterr().out

    def test_a_page_that_does_not_compile_is_reported_and_not_refreshed(
        self, calls, project, capsys
    ):
        reactor = ChangeReactor(FakeCompiler(calls, RuntimeError("bad page")), calls.restart)
        rel = _file(project, "src/routes/about.nexy")
        reactor.react(FileChange("modified", rel))
        assert "bad page" in capsys.readouterr().out and calls.broadcasts == []

    def test_a_reload_that_fails_is_reported_not_raised(self, project, capsys):
        def failing() -> None:
            raise OSError("port busy")

        reactor = ChangeReactor(Compiler(), failing)
        rel = _file(project, "src/services.py", "x = 1\n")
        reactor.react(FileChange("modified", rel))
        assert "port busy" in capsys.readouterr().out

    def test_a_reload_that_fails_is_a_uv_error_with_its_cause(self, project, capsys, monkeypatch):
        monkeypatch.setenv("NEXY_LANG", "en")

        def failing() -> None:
            raise OSError("port busy")

        reactor = ChangeReactor(Compiler(), failing)
        reactor.react(FileChange("modified", _file(project, "src/services.py", "x = 1\n")))
        expected = "error: Failed to restart the server\n  cause: port busy\n"
        assert capsys.readouterr().out.endswith(expected)


class TestBatches:
    def test_many_python_files_restart_the_server_once(self, reactor, calls, project):
        changes = [
            FileChange("modified", _file(project, f"src/m{n}.py", "x = 1\n")) for n in range(3)
        ]
        reactor.react_all(changes)
        assert calls.restarts == 1

    def test_the_next_batch_can_restart_again(self, reactor, calls, project):
        change = FileChange("modified", _file(project, "src/m.py", "x = 1\n"))
        reactor.react_all([change])
        reactor.react_all([change])
        assert calls.restarts == 2

    def test_a_deleted_folder_of_python_routes_restarts_once(self, reactor, calls):
        reactor.react_all(
            [
                FileChange("deleted", "src/routes/blog"),
                FileChange("deleted", "src/routes/blog/__init__.py"),
                FileChange("deleted", "src/routes/blog/index.py"),
            ]
        )
        assert calls.restarts == 1 and calls.structure == ["src/routes/blog"]


class TestTiming:
    def test_the_timing_is_logged_when_debugging(self, monkeypatch, capsys):
        monkeypatch.setenv("NEXY_HMR_DEBUG", "1")
        notify._log_hmr_timing("src/routes/index.nexy", 0.0)
        assert "hmr" in capsys.readouterr().out

    def test_it_is_silent_otherwise(self, monkeypatch, capsys):
        monkeypatch.delenv("NEXY_HMR_DEBUG", raising=False)
        notify._log_hmr_timing("src/routes/index.nexy", 0.0)
        assert capsys.readouterr().out == ""

    def test_it_is_silent_without_a_start_time(self, monkeypatch, capsys):
        monkeypatch.setenv("NEXY_HMR_DEBUG", "1")
        notify._log_hmr_timing("src/routes/index.nexy", None)
        assert capsys.readouterr().out == ""


class TestCompiledModules:
    class _FakeSys:
        def __init__(self, modules: dict):
            self.modules = modules

    class _FakeVFS:
        def __init__(self, files: dict):
            self.files = files

        def list_files(self):
            return list(self.files)

        def read(self, path):
            return self.files[path]

    @pytest.mark.parametrize("path", ["src/routes/index.nexy", "src/routes/index.md"])
    def test_the_compiled_module_of_a_page_is_forgotten(self, path, monkeypatch):
        fake = self._FakeSys({"__nexy__.src.routes.index": object(), "__nexy__.src": object()})
        monkeypatch.setattr(notify, "sys", fake)
        notify.forget_compiled_page(path)
        assert list(fake.modules) == ["__nexy__.src"]

    def test_a_layout_change_clears_the_layout_chain_cache(self, monkeypatch):
        monkeypatch.setitem(fingerprints._layout_chain_cache, "src/routes", "stale")
        notify.forget_compiled_page("src/routes/layout.nexy")
        assert "src/routes" not in fingerprints._layout_chain_cache

    def test_a_parent_that_imports_the_changed_component_is_forgotten(self, monkeypatch):
        vfs = self._FakeVFS(
            {"__nexy__/src/components/Header.py": "from __nexy__.src.components.Logo import Logo\n"}
        )
        monkeypatch.setattr(notify, "VFS", lambda: vfs, raising=False)
        fake = self._FakeSys(
            {
                "__nexy__.src.components.Logo": object(),
                "__nexy__.src.components.Header": object(),
                "__nexy__.src.routes.index": object(),
            }
        )
        monkeypatch.setattr(notify, "sys", fake)
        notify.forget_compiled_page("src/components/Logo.nexy")
        assert list(fake.modules) == ["__nexy__.src.routes.index"]

    def test_a_grandparent_that_imports_a_parent_is_forgotten(self, monkeypatch):
        vfs = self._FakeVFS(
            {
                "__nexy__/src/components/Header.py": (
                    "from __nexy__.src.components.Logo import Logo\n"
                ),
                "__nexy__/src/routes/layout.py": (
                    "from __nexy__.src.components.Header import Header\n"
                ),
            }
        )
        monkeypatch.setattr(notify, "VFS", lambda: vfs)
        fake = self._FakeSys(
            {
                "__nexy__.src.components.Logo": object(),
                "__nexy__.src.components.Header": object(),
                "__nexy__.src.routes.layout": object(),
                "__nexy__.src.routes.index": object(),
            }
        )
        monkeypatch.setattr(notify, "sys", fake)
        notify.forget_compiled_page("src/components/Logo.nexy")
        assert list(fake.modules) == ["__nexy__.src.routes.index"]

    def test_a_shared_parent_is_forgotten_once(self, monkeypatch):
        vfs = self._FakeVFS(
            {
                "__nexy__/src/components/Header.py": (
                    "from __nexy__.src.components.Logo import Logo\n"
                ),
                "__nexy__/src/components/Footer.py": (
                    "from __nexy__.src.components.Logo import Logo\n"
                ),
                "__nexy__/src/routes/layout.py": (
                    "from __nexy__.src.components.Header import Header\n"
                    "from __nexy__.src.components.Footer import Footer\n"
                ),
            }
        )
        monkeypatch.setattr(notify, "VFS", lambda: vfs)
        fake = self._FakeSys(
            {
                "__nexy__.src.components.Logo": object(),
                "__nexy__.src.components.Header": object(),
                "__nexy__.src.components.Footer": object(),
                "__nexy__.src.routes.layout": object(),
                "__nexy__.src.routes.index": object(),
            }
        )
        monkeypatch.setattr(notify, "sys", fake)
        notify.forget_compiled_page("src/components/Logo.nexy")
        assert list(fake.modules) == ["__nexy__.src.routes.index"]

    def test_a_non_python_generated_file_is_skipped(self, monkeypatch):
        vfs = self._FakeVFS(
            {
                "__nexy__/src/components/Header.html": "{{ Logo() }}",
                "__nexy__/src/components/Header.py": (
                    "from __nexy__.src.components.Logo import Logo\n"
                ),
            }
        )
        monkeypatch.setattr(notify, "VFS", lambda: vfs)
        fake = self._FakeSys(
            {
                "__nexy__.src.components.Logo": object(),
                "__nexy__.src.components.Header": object(),
            }
        )
        monkeypatch.setattr(notify, "sys", fake)
        notify.forget_compiled_page("src/components/Logo.nexy")
        assert list(fake.modules) == []

    def test_an_external_import_is_not_a_parent(self, monkeypatch):
        vfs = self._FakeVFS({"__nexy__/src/components/Header.py": "from fastapi import Request\n"})
        monkeypatch.setattr(notify, "VFS", lambda: vfs)
        fake = self._FakeSys(
            {
                "__nexy__.src.components.Logo": object(),
                "__nexy__.src.components.Header": object(),
            }
        )
        monkeypatch.setattr(notify, "sys", fake)
        notify.forget_compiled_page("src/components/Logo.nexy")
        assert list(fake.modules) == ["__nexy__.src.components.Header"]

    def test_a_framework_file_keeps_its_module(self, monkeypatch):
        fake = self._FakeSys({"__nexy__.src.routes.app": object()})
        monkeypatch.setattr(notify, "sys", fake)
        notify.forget_compiled_page("src/routes/app.tsx")
        assert "__nexy__.src.routes.app" in fake.modules


class TestPythonOutsideTheApplication:
    @pytest.mark.parametrize("folder", ["tests", "tools", "scripts"])
    def test_a_script_beside_the_app_does_not_restart_the_server(
        self, reactor, calls, project, folder
    ):
        rel = _file(project, f"{folder}/check.py", "x = 1\n")
        reactor.react(FileChange("modified", rel))
        assert calls.restarts == 0

    def test_the_project_config_restarts_the_server(self, reactor, calls, project):
        rel = _file(project, "nexyconfig.py", "x = 1\n")
        reactor.react(FileChange("modified", rel))
        assert calls.restarts == 1

    def test_a_module_the_application_imported_restarts_the_server(
        self, reactor, calls, project, monkeypatch
    ):
        rel = _file(project, "helpers/shared.py", "x = 1\n")
        loaded = type("Loaded", (), {"__file__": str(project / rel)})()
        monkeypatch.setitem(__import__("sys").modules, "helpers_shared_probe", loaded)
        reactor.react(FileChange("modified", rel))
        assert calls.restarts == 1


class TestAFailingReactionKeepsTheWatcherAlive:
    def test_the_next_change_of_the_batch_is_still_applied(self, calls, capsys):
        reactor = ChangeReactor(FakeCompiler(calls), calls.restart, calls.changed)

        def broken(_path: str) -> None:
            raise RuntimeError("event loop is closed")

        reactor._edited = broken  # type: ignore[method-assign]
        reactor.react_all(
            [FileChange("modified", "src/a.nexy"), FileChange("deleted", "src/routes/b.py")]
        )
        assert calls.restarts == 1 and "event loop is closed" in capsys.readouterr().out


class TestAComponentThatIsDeleted:
    """Its compiled copy goes with it: a page that still imports it must fail, not run old code."""

    def _compiled(self) -> None:
        vfs = VFS()
        vfs.write("__nexy__/src/components/Logo.py", "def Logo(): ...\n")
        vfs.write("__nexy__/src/components/Logo.html", "<i></i>")

    def test_its_compiled_files_are_removed(self, reactor):
        self._compiled()
        reactor.react(FileChange("deleted", "src/components/Logo.nexy"))
        assert not VFS().exists("__nexy__/src/components/Logo.py")

    def test_its_compiled_template_is_removed(self, reactor):
        self._compiled()
        reactor.react(FileChange("deleted", "src/components/Logo.nexy"))
        assert not VFS().exists("__nexy__/src/components/Logo.html")

    def test_a_page_that_imports_it_is_forgotten(self, reactor):
        self._compiled()
        VFS().write(
            "__nexy__/src/components/Header.py", "from __nexy__.src.components.Logo import Logo\n"
        )
        sys.modules["__nexy__.src.components.Header"] = types.ModuleType("header")
        reactor.react(FileChange("deleted", "src/components/Logo.nexy"))
        assert "__nexy__.src.components.Header" not in sys.modules

    def test_the_browser_reloads(self, reactor, calls):
        self._compiled()
        reactor.react(FileChange("deleted", "src/components/Logo.nexy"))
        assert calls.broadcasts == ["src/components/Logo.nexy"]
