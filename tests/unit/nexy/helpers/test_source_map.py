"""A generated frame points back to the .nexy source the developer edits."""

from pathlib import Path

import pytest

from nexy.helpers.common import source_map

GENERATED = "__nexy__/src/components/Header.html"
SOURCE = "src/components/Header.nexy"
BODY = "---\nfrom './Logo.nexy' import Logo\n---\n<header>\n  <Logo />\n</header>\n"
HTML = "<header>\n  {{ Logo() }}\n</header>\n"

MODULE = "__nexy__/src/routes/blog/slug_catch_all.py"
PAGE = "src/routes/blog/[slug].nexy"
PAGE_BODY = "---\ndef get_data():\n    raise ValueError('boom')\n---\n<p></p>\n"
MODULE_TEXT = (
    "# nexy-source: src/routes/blog/[slug].nexy\n"
    "from typing import *\n"
    "def Slug_catch_all(caller: Any = None, children: str = '') -> str:\n"
    "    Slot = caller\n"
    "    def get_data():\n"
    "        raise ValueError('boom')\n"
    "\n"
    "    context = {}\n"
)


class _FakeVFS:
    def __init__(self, files: dict[str, str]):
        self.files = files

    def read(self, path: str) -> str:
        if path not in self.files:
            raise FileNotFoundError(path)
        return self.files[path]


class _MissingVFS:
    def read(self, _path: str) -> str:
        raise FileNotFoundError("gone")


@pytest.fixture
def project(tmp_path: Path, monkeypatch) -> Path:
    source = tmp_path / SOURCE
    source.parent.mkdir(parents=True)
    source.write_text(BODY, encoding="utf-8")
    monkeypatch.setattr(source_map, "VFS", lambda: _FakeVFS({GENERATED: HTML}))
    return tmp_path


def test_a_generated_html_frame_maps_to_the_nexy_line(project: Path) -> None:
    assert source_map.nexy_source(GENERATED, 2, project) == (SOURCE, 5)


def test_a_line_inside_a_matching_block_maps_directly(project: Path) -> None:
    assert source_map.nexy_source(GENERATED, 1, project) == (SOURCE, 4)


def test_a_non_generated_path_is_not_mapped(project: Path) -> None:
    assert source_map.nexy_source(SOURCE, 1, project) is None


def test_a_missing_generated_file_is_not_mapped(project: Path, monkeypatch) -> None:
    monkeypatch.setattr(source_map, "VFS", lambda: _MissingVFS())
    assert source_map.nexy_source(GENERATED, 2, project) is None


def test_an_unmatched_generated_line_keeps_its_number(project: Path, monkeypatch) -> None:
    monkeypatch.setattr(source_map, "VFS", lambda: _FakeVFS({GENERATED: "<div>\n" + HTML}))
    assert source_map.nexy_source(GENERATED, 1, project) == (SOURCE, 1)


def test_a_generated_frame_without_a_nexy_source_is_not_mapped(project: Path) -> None:
    assert source_map.nexy_source("__nexy__/src/components/Ghost.html", 2, project) is None


def test_a_generated_python_frame_maps_to_the_nexy_line(tmp_path: Path, monkeypatch) -> None:
    source = tmp_path / PAGE
    source.parent.mkdir(parents=True)
    source.write_text(PAGE_BODY, encoding="utf-8")
    monkeypatch.setattr(source_map, "VFS", lambda: _FakeVFS({MODULE: MODULE_TEXT}))

    assert source_map.nexy_source(MODULE, 6, tmp_path) == (PAGE, 3)


def test_a_python_module_without_a_marker_is_not_mapped(tmp_path: Path, monkeypatch) -> None:
    source = tmp_path / PAGE
    source.parent.mkdir(parents=True)
    source.write_text(PAGE_BODY, encoding="utf-8")
    monkeypatch.setattr(source_map, "VFS", lambda: _FakeVFS({MODULE: "from typing import *\n"}))

    assert source_map.nexy_source(MODULE, 1, tmp_path) is None


def test_an_empty_python_module_is_not_mapped(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(source_map, "VFS", lambda: _FakeVFS({MODULE: ""}))

    assert source_map.nexy_source(MODULE, 1, tmp_path) is None


def test_a_marker_without_its_nexy_source_is_not_mapped(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(source_map, "VFS", lambda: _FakeVFS({MODULE: MODULE_TEXT}))

    assert source_map.nexy_source(MODULE, 6, tmp_path) is None


def test_a_generated_file_of_another_kind_is_not_mapped(project: Path) -> None:
    assert source_map.nexy_source("__nexy__/src/main.ts", 1, project) is None
