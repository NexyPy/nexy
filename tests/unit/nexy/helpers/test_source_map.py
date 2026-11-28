"""A generated template frame points back to the .nexy source the developer edits."""

from pathlib import Path

import pytest

from nexy.helpers.common import source_map

GENERATED = "__nexy__/src/components/Header.html"
SOURCE = "src/components/Header.nexy"
BODY = "---\nfrom './Logo.nexy' import Logo\n---\n<header>\n  <Logo />\n</header>\n"
HTML = "<header>\n  {{ Logo() }}\n</header>\n"


class _FakeVFS:
    def __init__(self, files: dict[str, str]):
        self.files = files

    def read(self, path: str) -> str:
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
