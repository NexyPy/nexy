"""Tests for the `nx routes` command."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from nexy.helpers.fs.vfs import VFS
from nexy.modules.cli import CLI

runner = CliRunner()


def test_routes_lists_the_project_routes(
    nexy_project,
    tmp_path: Path,
) -> None:
    nexy_project()

    routes_dir = tmp_path / "src" / "routes"
    routes_dir.mkdir(parents=True)

    (routes_dir / "index.nexy").write_text("<h1>Home</h1>", encoding="utf-8")

    (routes_dir / "users.py").write_text(
        "async def GET():\n    return {'users': []}\n",
        encoding="utf-8",
    )

    result = runner.invoke(CLI, ["routes"])

    assert result.exit_code == 0
    assert "/" in result.stdout
    assert "/users" in result.stdout
    assert "index.nexy" in result.stdout
    assert "users.py" in result.stdout


def test_routes_ignore_a_stale_vfs_index(
    nexy_project,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A `.nexy` page is found after another cwd indexed its own `__nexy__` files."""
    first = tmp_path / "first"
    (first / "__nexy__").mkdir(parents=True)
    (first / "__nexy__" / "__init__.py").write_text("", encoding="utf-8")

    monkeypatch.setattr(VFS, "_instance", None)
    monkeypatch.chdir(first)
    VFS()  # Index `first/__nexy__` paths in the shared singleton.

    second = tmp_path / "second"
    (second / "src" / "routes").mkdir(parents=True)
    (second / "src" / "routes" / "index.nexy").write_text("<h1>Home</h1>", encoding="utf-8")
    monkeypatch.chdir(second)

    nexy_project()
    result = runner.invoke(CLI, ["routes"])

    assert "index.nexy" in result.stdout


def test_routes_are_sorted_by_path(nexy_project, tmp_path: Path) -> None:
    nexy_project()

    routes_dir = tmp_path / "src" / "routes"
    routes_dir.mkdir(parents=True)

    (routes_dir.parent / "__init__.py").touch()
    (routes_dir / "__init__.py").touch()

    (routes_dir / "zebra.py").write_text(
        "async def GET():\n    return {'ok': True}\n",
        encoding="utf-8",
    )

    (routes_dir / "alpha.py").write_text(
        "async def GET():\n    return {'ok': True}\n",
        encoding="utf-8",
    )

    result = runner.invoke(CLI, ["routes"])

    assert result.exit_code == 0
    assert result.stdout.index("/alpha") < result.stdout.index("/zebra")


def test_routes_reports_when_no_routes_exist(nexy_project) -> None:
    nexy_project()

    result = runner.invoke(CLI, ["routes"])

    assert result.exit_code == 0
    assert "No routes found." in result.stdout


def test_get_routes_returns_empty_when_server_is_unavailable() -> None:
    from nexy.modules.cli.commands.routes import _get_routes

    with patch("nexy.modules.routers.app.AppServer") as app_server:
        application = app_server.return_value
        application.server = None

        assert _get_routes() == []

        application.run.assert_called_once()
