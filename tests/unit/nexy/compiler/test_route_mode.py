"""One route opts into client navigation with a frontmatter literal or a source marker."""

from pathlib import Path

from nexy.core.config import Config
from nexy.modules.compiler.route_mode import resolved_route_is_csr, route_is_csr

_REACT = "from nexy.frontend import react"


def _route(tmp_path: Path, name: str, source: str) -> Path:
    path = tmp_path / name
    path.write_text(source, encoding="utf-8")
    return path


def test_nexy_frontmatter_opt_in_is_csr(tmp_path):
    path = _route(tmp_path, "index.nexy", "---\ncsr = True\n---\n<h1>Home</h1>\n")
    assert route_is_csr(path) is True


def test_nexy_without_opt_in_is_server_mode(tmp_path):
    path = _route(tmp_path, "index.nexy", "---\n---\n<h1>Home</h1>\n")
    assert route_is_csr(path) is False


def test_nexy_csr_false_is_server_mode(tmp_path):
    path = _route(tmp_path, "index.nexy", "---\ncsr = False\n---\n<h1>Home</h1>\n")
    assert route_is_csr(path) is False


def test_nexy_marker_in_template_is_not_a_mode(tmp_path):
    path = _route(tmp_path, "index.nexy", "---\n---\n<p>@nexy csr</p>\n")
    assert route_is_csr(path) is False


def test_framework_marker_opt_in_is_csr(tmp_path):
    path = _route(tmp_path, "dashboard.tsx", "// @nexy csr\nexport default function Page() {}\n")
    assert route_is_csr(path) is True


def test_framework_route_without_marker_is_server_mode(tmp_path):
    path = _route(tmp_path, "dashboard.tsx", "export default function Page() {}\n")
    assert route_is_csr(path) is False


def test_broken_frontmatter_is_server_mode(tmp_path):
    path = _route(tmp_path, "index.nexy", "---\ncsr = ((\n---\n<h1>Home</h1>\n")
    assert route_is_csr(path) is False


def test_unclosed_frontmatter_is_server_mode(tmp_path):
    path = _route(tmp_path, "index.nexy", "---\ncsr = True\n<h1>Home</h1>\n")
    assert route_is_csr(path) is False


def test_missing_route_is_server_mode(tmp_path):
    assert route_is_csr(tmp_path / "gone.tsx") is False


class TestResolvedMode:
    def test_a_marked_route_is_csr_in_a_server_project(self, tmp_path, nexy_project):
        nexy_project("useFF = react()", imports=_REACT)
        path = _route(tmp_path, "index.nexy", "---\ncsr = True\n---\n<h1>Home</h1>\n")
        assert resolved_route_is_csr(path) is True

    def test_an_unmarked_route_is_server_in_a_server_project(self, tmp_path, nexy_project):
        nexy_project("useFF = react()", imports=_REACT)
        path = _route(tmp_path, "index.tsx", "export default null\n")
        assert resolved_route_is_csr(path) is False

    def test_every_route_is_csr_in_a_client_project(self, tmp_path, nexy_project):
        nexy_project("useCSR = True\nuseFF = react()", imports=_REACT)
        Config()
        path = _route(tmp_path, "index.tsx", "export default null\n")
        assert resolved_route_is_csr(path) is True

    def test_a_server_project_stays_the_default(self, tmp_path, nexy_project):
        nexy_project("useFF = react()", imports=_REACT)
        Config()
        path = _route(tmp_path, "index.tsx", "export default null\n")
        assert resolved_route_is_csr(path) is False
