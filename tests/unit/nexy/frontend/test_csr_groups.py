"""The build publishes which route groups are client-routed in a server project."""

from pathlib import Path

from nexy.modules.frontend.csr_groups import csr_groups

_REACT = "from nexy.frontend import react"


def _write(root: Path, rel: str, content: str = "export default null\n") -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def test_a_marked_route_and_its_layout_form_a_csr_group(tmp_path, nexy_project) -> None:
    nexy_project("useFF = react()", imports=_REACT)
    _write(tmp_path, "src/routes/dashboard/layout.tsx")
    _write(tmp_path, "src/routes/dashboard/index.tsx", "// @nexy csr\nexport default null\n")
    group = csr_groups()
    assert group.routes == ("/src/routes/dashboard/index.tsx",)
    assert group.layouts == ("/src/routes/dashboard/layout.tsx",)


def test_a_marked_layout_is_published_without_a_route(tmp_path, nexy_project) -> None:
    nexy_project("useFF = react()", imports=_REACT)
    _write(tmp_path, "src/routes/layout.tsx", "// @nexy csr\nexport default null\n")
    group = csr_groups()
    assert group.layouts == ("/src/routes/layout.tsx",)


def test_an_unmarked_framework_route_is_not_a_csr_group(tmp_path, nexy_project) -> None:
    nexy_project("useFF = react()", imports=_REACT)
    _write(tmp_path, "src/routes/dashboard/index.tsx")
    group = csr_groups()
    assert group.routes == ()


def test_a_csr_nexy_page_needs_no_client_group(tmp_path, nexy_project) -> None:
    nexy_project("useFF = react()", imports=_REACT)
    _write(tmp_path, "src/routes/index.nexy", "---\ncsr = True\n---\n<h1>Home</h1>\n")
    group = csr_groups()
    assert group.routes == () and group.layouts == ()


def test_a_client_project_publishes_every_framework_route(tmp_path, nexy_project) -> None:
    nexy_project("useCSR = True\nuseFF = react()", imports=_REACT)
    _write(tmp_path, "src/routes/layout.tsx")
    _write(tmp_path, "src/routes/index.tsx")
    group = csr_groups()
    assert group.routes == ("/src/routes/index.tsx",)
    assert group.layouts == ("/src/routes/layout.tsx",)


def test_a_project_without_routes_has_no_csr_group(nexy_project) -> None:
    nexy_project("useFF = react()", imports=_REACT)
    group = csr_groups()
    assert group.routes == () and group.layouts == ()
