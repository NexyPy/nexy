"""A value a visitor can set is escaped in a `.nexy` template; the markup Nexy writes is not."""

from __future__ import annotations

from pathlib import Path

import pytest

import nexy.template as template_module
from nexy.core.config import Config
from nexy.testing import render

ATTACK = "<script>alert(1)</script>"

CARD = """---
title: prop[str]
---
<section><h2>{{ title }}</h2><Slot /></section>
"""

PAGE = """---
from "./card.nexy" import Card
---
<main><Card title="a" /></main>
"""


@pytest.fixture
def project(tmp_path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Config, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(template_module, "_SHARED_ENV", None)
    (tmp_path / "src").mkdir()
    return tmp_path


def _write(project: Path, name: str, source: str) -> str:
    path = project / "src" / name
    path.write_text(source, encoding="utf-8")
    return str(path.relative_to(project))


def test_a_value_is_escaped_by_default(project):
    card = _write(project, "card.nexy", CARD)
    assert "&lt;script&gt;" in render(card, title=ATTACK)


def test_a_value_is_not_written_as_markup(project):
    card = _write(project, "card.nexy", CARD)
    assert ATTACK not in render(card, title=ATTACK)


def test_the_children_of_a_component_stay_markup(project):
    card = _write(project, "card.nexy", CARD)
    assert "<p>inside</p>" in render(card, title="t", children="<p>inside</p>")


def test_a_component_inside_a_page_stays_markup(project):
    _write(project, "card.nexy", CARD)
    page = _write(project, "page.nexy", PAGE)
    assert "<section><h2>a</h2></section>" in render(page)


def test_turning_autoescape_off_restores_the_old_behaviour(project, monkeypatch):
    monkeypatch.setattr(Config, "useAutoescape", False)
    card = _write(project, "card.nexy", CARD)
    assert ATTACK in render(card, title=ATTACK)


def test_a_client_component_is_markup_so_a_template_does_not_escape_it():
    from markupsafe import Markup

    from nexy.helpers.imports.component_import import Import

    assert isinstance(Import("a.tsx", "react", "A")(title="x"), Markup)
