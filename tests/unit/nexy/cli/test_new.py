import importlib
from unittest.mock import Mock

import pytest

from nexy.modules.cli.init import GitClone
from nexy.modules.cli.init.prompts import validate_project_name as _validate_name


def test_git_clone_targets_repository_default_branch() -> None:
    assert GitClone().branch == "main"


def test_validate_name_empty_returns_error() -> None:
    assert isinstance(_validate_name("   "), str)


def test_validate_name_must_start_with_letter() -> None:
    assert isinstance(_validate_name("3app"), str)


def test_validate_name_rejects_invalid_chars() -> None:
    assert isinstance(_validate_name("my app!"), str)


def test_validate_name_accepts_valid_name(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    assert _validate_name("my-app") is True


def test_validate_name_rejects_existing_dir(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "taken").mkdir()
    assert isinstance(_validate_name("taken"), str)


class TestBadProjectName:
    """A name that cannot be a Python package is refused before anything is created."""

    def _run(self, tmp_path, monkeypatch, name):
        from typer.testing import CliRunner

        from nexy.modules.cli import CLI

        monkeypatch.chdir(tmp_path)
        return CliRunner().invoke(CLI, ["new", name, "--template", "web-fbr"])

    def test_the_exit_code_is_one(self, tmp_path, monkeypatch):
        assert self._run(tmp_path, monkeypatch, "My App").exit_code == 1

    def test_the_name_is_named_in_the_error(self, tmp_path, monkeypatch):
        result = self._run(tmp_path, monkeypatch, "My App")
        assert "error: 'My App' is not a valid project name." in result.output

    def test_the_reason_is_given_as_a_hint(self, tmp_path, monkeypatch):
        result = self._run(tmp_path, monkeypatch, "My App")
        assert "hint: Use only letters, numbers, hyphens, underscores." in result.output

    def test_no_directory_is_left_behind(self, tmp_path, monkeypatch):
        self._run(tmp_path, monkeypatch, "My App")
        assert not (tmp_path / "My App").exists()


class TestNoTerminal:
    """Without a terminal the questions say so, instead of failing with EOFError."""

    def _run(self, tmp_path, monkeypatch, *args):
        from typer.testing import CliRunner

        from nexy.modules.cli import CLI

        monkeypatch.chdir(tmp_path)
        return CliRunner().invoke(CLI, ["new", *args])

    def test_asking_the_project_name_says_it_plainly(self, tmp_path, monkeypatch):
        result = self._run(tmp_path, monkeypatch)
        assert "error: The questions need a terminal." in result.output

    def test_no_eoferror_leaks(self, tmp_path, monkeypatch):
        result = self._run(tmp_path, monkeypatch)
        assert "EOFError" not in result.output

    def test_the_questionnaire_says_it_plainly(self, tmp_path, monkeypatch):
        result = self._run(tmp_path, monkeypatch, "demo")
        assert "error: The questions need a terminal." in result.output

    def test_no_directory_is_created_for_the_questionnaire(self, tmp_path, monkeypatch):
        self._run(tmp_path, monkeypatch, "demo")
        assert not (tmp_path / "demo").exists()

    def test_a_terminal_does_not_stop(self, monkeypatch):
        from types import SimpleNamespace

        from nexy.modules.cli.init import prompts

        monkeypatch.setattr(prompts.sys, "stdin", SimpleNamespace(isatty=lambda: True))
        prompts.require_terminal()


class TestFailure:
    """A project that cannot be created ends with one clear line, not a Python traceback."""

    def _run(self, tmp_path, monkeypatch, error):
        from typer.testing import CliRunner

        from nexy.modules.cli import CLI

        new_module = importlib.import_module("nexy.modules.cli.commands.new")

        def failing(*_args, **_kwargs):
            raise error

        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(new_module.InitProject, "run", failing)
        return CliRunner().invoke(CLI, ["new", "demo", "--template", "web-fbr"])

    def test_the_exit_code_is_one(self, tmp_path, monkeypatch):
        assert self._run(tmp_path, monkeypatch, RuntimeError("no network")).exit_code == 1

    def test_the_reason_is_shown(self, tmp_path, monkeypatch):
        result = self._run(tmp_path, monkeypatch, RuntimeError("no network"))
        assert "no network" in result.output

    def test_the_failure_is_an_error_line_with_its_cause(self, tmp_path, monkeypatch):
        result = self._run(tmp_path, monkeypatch, RuntimeError("no network"))
        assert "error: Could not create the project\n  cause: no network\n" in result.output

    def test_an_unknown_template_is_an_error(self, tmp_path, monkeypatch):
        from typer.testing import CliRunner

        from nexy.modules.cli import CLI

        monkeypatch.chdir(tmp_path)
        result = CliRunner().invoke(CLI, ["new", "demo", "--template", "no-such-template"])
        assert "error: Unknown template 'no-such-template'." in result.output

    def test_no_traceback_is_shown(self, tmp_path, monkeypatch):
        result = self._run(tmp_path, monkeypatch, RuntimeError("no network"))
        assert "Traceback" not in result.output and "site-packages" not in result.output

    def test_the_half_created_directory_is_removed(self, tmp_path, monkeypatch):
        def create_then_fail(*_args, **_kwargs):
            (tmp_path / "demo").mkdir()
            raise RuntimeError("boom")

        from typer.testing import CliRunner

        from nexy.modules.cli import CLI

        new_module = importlib.import_module("nexy.modules.cli.commands.new")

        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(new_module.InitProject, "run", create_then_fail)
        CliRunner().invoke(CLI, ["new", "demo", "--template", "web-fbr"])
        assert not (tmp_path / "demo").exists()


@pytest.mark.parametrize("target", ["prompt", "banner"])
def test_unsupported_python_skips_new_interaction(tmp_path, monkeypatch, target):
    from typer.testing import CliRunner

    from nexy.modules.cli import CLI
    from nexy.modules.cli.init import project

    new_module = importlib.import_module("nexy.modules.cli.commands.new")
    guard = project.require_supported_python
    mocks = {"prompt": Mock(return_value="demo"), "banner": Mock()}

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(new_module, "ask_project_name", mocks["prompt"])
    monkeypatch.setattr(new_module.launcher, "banner", mocks["banner"])
    monkeypatch.setattr(project, "require_supported_python", lambda: guard((3, 11, 0)))

    CliRunner().invoke(CLI, ["new"])
    mocks[target].assert_not_called()
