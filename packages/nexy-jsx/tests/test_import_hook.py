"""Tests for the JSX import hook."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

from nexy_jsx import JsxFinder, install, uninstall

MODULE_SOURCE = """\
name = "World"


def View(**props):
    return ("View", props)


def App():
    return <View>Hello {name}</View>
"""


def test_import_hook(tmp_path: Path) -> None:
    module_path = tmp_path / "jsx_app.py"
    module_path.write_text(MODULE_SOURCE, encoding="utf-8")

    finder = install([tmp_path])
    sys.path.insert(0, str(tmp_path))
    try:
        module = importlib.import_module("jsx_app")
        assert module.App() == ("View", {"children": ["Hello ", "World"]})
    finally:
        sys.path.remove(str(tmp_path))
        uninstall(finder)
        sys.modules.pop("jsx_app", None)


def test_install_is_idempotent(tmp_path: Path) -> None:
    finder = install([tmp_path])
    try:
        assert install([tmp_path]) is finder
        assert [item for item in sys.meta_path if isinstance(item, JsxFinder)] == [finder]
    finally:
        uninstall(finder)


def test_import_hook_is_scoped_to_roots(tmp_path: Path) -> None:
    module_path = tmp_path / "plain_app.py"
    module_path.write_text("VALUE = 1\n", encoding="utf-8")

    finder = install([tmp_path / "elsewhere"])
    sys.path.insert(0, str(tmp_path))
    try:
        module = importlib.import_module("plain_app")
        assert module.VALUE == 1
    finally:
        sys.path.remove(str(tmp_path))
        uninstall(finder)
        sys.modules.pop("plain_app", None)
