from contextlib import suppress
from importlib.metadata import PackageNotFoundError

import pytest
import typer
from typer.testing import CliRunner

from nexy.modules.cli import CLI
from nexy.modules.cli.init import project


@pytest.mark.parametrize("version", [(3, 12, 0), (3, 13, 0), (3, 14, 0)])
def test_supported_python_version_is_allowed(version):
    assert project.require_supported_python(version) is None


def test_unsupported_python_version_is_refused():
    with pytest.raises(typer.Exit):
        project.require_supported_python((3, 11, 0))


def test_unsupported_python_version_exits_with_one():
    with pytest.raises(typer.Exit) as failure:
        project.require_supported_python((3, 11, 0))

    assert failure.value.exit_code == 1


def test_error_shows_current_version(capsys):
    with pytest.raises(typer.Exit):
        project.require_supported_python((3, 11, 0))

    assert "3.11.0" in capsys.readouterr().out


def test_error_shows_required_version(capsys):
    with pytest.raises(typer.Exit):
        project.require_supported_python((3, 11, 0))

    assert ">=3.12" in capsys.readouterr().out


def test_error_shows_install_command(capsys):
    with pytest.raises(typer.Exit):
        project.require_supported_python((3, 11, 0))

    assert "uv python install 3.12" in capsys.readouterr().out


def test_unsupported_python_creates_no_directory(tmp_path, monkeypatch):
    guard = project.require_supported_python
    destination = tmp_path / "demo"

    monkeypatch.setattr(
        project,
        "require_supported_python",
        lambda: guard((3, 11, 0)),
    )
    monkeypatch.setattr(
        project.InitProject,
        "_from_template",
        lambda *_args, **_kwargs: None,
    )

    with suppress(typer.Exit):
        project.InitProject().run(
            project_dir=str(destination),
            template="web-fbr",
            show_title=False,
        )

    assert not destination.exists()


def _run_unsupported(tmp_path, monkeypatch, args):
    guard = project.require_supported_python
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        project,
        "require_supported_python",
        lambda: guard((3, 11, 0)),
    )
    return CliRunner().invoke(CLI, args)


@pytest.mark.parametrize("args", [["new", "demo"], ["init"]])
def test_unsupported_cli_exits_with_one(tmp_path, monkeypatch, args):
    result = _run_unsupported(tmp_path, monkeypatch, args)
    assert result.exit_code == 1


@pytest.mark.parametrize("args", [["new", "demo"], ["init"]])
def test_unsupported_cli_shows_one_error(tmp_path, monkeypatch, args):
    result = _run_unsupported(tmp_path, monkeypatch, args)
    assert result.output.count("error:") == 1


def test_unsupported_new_preserves_existing_directory(tmp_path, monkeypatch):
    destination = tmp_path / "demo"
    destination.mkdir()
    existing = destination / "important.txt"
    existing.write_text("keep me", encoding="utf-8")

    _run_unsupported(tmp_path, monkeypatch, ["new", "demo"])

    assert existing.read_text(encoding="utf-8") == "keep me"


def test_compound_requirement_allows_supported_python(monkeypatch):
    monkeypatch.setattr(project, "metadata", lambda _: {"Requires-Python": ">=3.12,<4"})
    assert project.require_supported_python((3, 13, 0)) is None


def test_compound_requirement_refuses_old_python(monkeypatch):
    monkeypatch.setattr(project, "metadata", lambda _: {"Requires-Python": ">=3.12,<4"})
    with pytest.raises(typer.Exit):
        project.require_supported_python((3, 11, 0))


@pytest.mark.parametrize("required", ["~=3.12", "!=3.13", ">=invalid"])
def test_unknown_requirement_does_not_crash(monkeypatch, required):
    monkeypatch.setattr(project, "metadata", lambda _: {"Requires-Python": required})
    assert project.require_supported_python((3, 13, 0)) is None


def test_missing_requirement_does_not_crash(monkeypatch):
    monkeypatch.setattr(project, "metadata", lambda _: {"Requires-Python": None})
    assert project.require_supported_python((3, 13, 0)) is None


def test_missing_package_metadata_does_not_crash(monkeypatch):
    def missing(_name):
        raise PackageNotFoundError("nexy")

    monkeypatch.setattr(project, "metadata", missing)
    assert project.require_supported_python((3, 13, 0)) is None
