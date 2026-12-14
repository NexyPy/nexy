"""What `nx new` tells the developer to do next: a project with an ORM has tables to create."""

from __future__ import annotations

import re

import pytest

from nexy.modules.cli.init import template_setup
from nexy.modules.i18n import _detect_locale


@pytest.fixture
def english(monkeypatch):
    monkeypatch.setenv("NEXY_LANG", "en")
    _detect_locale.cache_clear()
    yield
    _detect_locale.cache_clear()


@pytest.fixture
def commands(monkeypatch):
    shown: list[str] = []
    monkeypatch.setattr(template_setup.launcher, "step", lambda command, *_: shown.append(command))
    return shown


def test_a_project_with_an_orm_is_told_to_create_its_tables(commands):
    template_setup.print_success_message("demo", orm="SQLModel")
    assert 'nexy migrate -m "create tables"' in commands and "nexy migrate --upgrade" in commands


def test_the_tables_come_before_the_dev_server(commands):
    template_setup.print_success_message("demo", orm="Tortoise-ORM")
    assert commands.index("nexy migrate --upgrade") < commands.index("nexy dev")


def test_a_project_without_an_orm_has_nothing_to_migrate(commands):
    template_setup.print_success_message("demo", orm="None")
    assert not any("migrate" in command for command in commands)


def test_the_old_call_without_an_orm_still_works(commands):
    template_setup.print_success_message("demo")
    assert "nexy dev" in commands


def test_a_project_whose_tables_exist_is_not_told_to_migrate(commands):
    template_setup.print_success_message("demo", orm="SQLModel", migrated=True)
    assert not any("migrate" in command for command in commands)


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/NexyPy/nexy",
        "https://www.linkedin.com/company/nexy-dev/",
        "https://www.reddit.com/r/nexyframework/",
    ],
)
def test_the_success_message_invites_the_developer_to_follow_the_project(url, capsys):
    template_setup.print_success_message("demo")
    assert url in capsys.readouterr().out


@pytest.mark.usefixtures("english")
def test_the_footer_invites_the_developer_to_share_the_project(capsys):
    template_setup.print_success_message("demo")
    assert "Star Nexy on GitHub, follow us on LinkedIn and help it grow." in capsys.readouterr().out


def test_the_descriptions_line_up_on_the_longest_command(capsys):
    template_setup.print_success_message("demo", orm="SQLModel")
    described = [re.match(r"  (\S.*?)\s{2,}(\S.*)$", line) for line in _lines(capsys)]
    assert len({match.start(2) for match in described if match}) == 1


def _lines(capsys) -> list[str]:
    """The next-step lines: indented entries, without the community links below them."""
    return [
        line
        for line in capsys.readouterr().out.splitlines()
        if line.startswith("  ") and "https://" not in line
    ]
