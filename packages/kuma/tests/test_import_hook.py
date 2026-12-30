"""Tests for the import hook."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

from kuma import Finder, install, uninstall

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
        assert [item for item in sys.meta_path if isinstance(item, Finder)] == [finder]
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


def test_import_hook_loads_aliases_from_nexyconfig(tmp_path: Path) -> None:
    (tmp_path / "nexyconfig.py").write_text('useAliases = {"@": "src"}\n', encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "data.json").write_text('{"ok": true}', encoding="utf-8")
    (tmp_path / "alias_app.py").write_text('import "@/data.json" as data\n', encoding="utf-8")

    finder = install([tmp_path])
    sys.path.insert(0, str(tmp_path))
    try:
        module = importlib.import_module("alias_app")
        assert module.data == {"ok": True}
    finally:
        sys.path.remove(str(tmp_path))
        uninstall(finder)
        sys.modules.pop("alias_app", None)


def test_import_hook_uses_explicit_aliases(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "data.json").write_text('{"ok": 1}', encoding="utf-8")
    (tmp_path / "explicit_app.py").write_text(
        'import "@components/data.json" as data\n', encoding="utf-8"
    )

    finder = install([tmp_path], aliases={"@components/": "src/"})
    sys.path.insert(0, str(tmp_path))
    try:
        module = importlib.import_module("explicit_app")
        assert module.data == {"ok": 1}
    finally:
        sys.path.remove(str(tmp_path))
        uninstall(finder)
        sys.modules.pop("explicit_app", None)


def test_finder_leaves_builtin_specs_alone(tmp_path: Path) -> None:
    finder = Finder((tmp_path,), tmp_path, {})
    assert finder.find_spec("sys", None) is None
