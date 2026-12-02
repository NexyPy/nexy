"""Dev compiles only what a request needs (#735)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from nexy.core.config import Config
from nexy.helpers.fs.vfs import VFS
from nexy.modules.runtime.importer import install_vfs_importer


@pytest.fixture(autouse=True)
def _clean(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(Config, "PROJECT_ROOT", tmp_path)
    VFS().clear()
    VFS.set_dev_mode(True)
    install_vfs_importer()
    from nexy.modules.builder.lazy import clear_lazy_compiler

    clear_lazy_compiler()
    for name in list(sys.modules):
        if name.startswith("__nexy__"):
            del sys.modules[name]
    yield
    clear_lazy_compiler()
    VFS.set_dev_mode(False)
    VFS().clear()
    for name in list(sys.modules):
        if name.startswith("__nexy__"):
            del sys.modules[name]


def _write(root: Path, rel: str, content: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _project(root: Path) -> None:
    _write(
        root,
        "nexyconfig.py",
        "from nexy.core.models import NexyConfigModel\n\n\n"
        "class NexyConfig(NexyConfigModel):\n    useVite: bool = False\n",
    )
    (root / "src/routes").mkdir(parents=True, exist_ok=True)
    (root / "src/components").mkdir(parents=True, exist_ok=True)


def _app() -> TestClient:
    from nexy.modules.routers.fbrouter import FBRouter

    app = FastAPI()
    FBRouter(router=app.router).register_on(app)
    return TestClient(app)


def _compiled_paths() -> set[str]:
    return {p for p in VFS().list_files() if p.endswith(".py")}


def test_a_request_compiles_only_its_imports_and_layout(tmp_path: Path) -> None:
    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/components/shared.nexy", "<i>shared</i>\n")
    _write(tmp_path, "src/components/only_about.nexy", "<b>about-only</b>\n")
    _write(tmp_path, "src/routes/index.nexy", "---\n---\n<h1>home</h1>\n")
    _write(
        tmp_path,
        "src/routes/about.nexy",
        "---\n"
        "from '../components/shared.nexy' import Shared\n"
        "from '../components/only_about.nexy' import Only_about\n"
        "---\n<main><Shared /><Only_about /></main>\n",
    )

    client = _app()
    compiled_before = _compiled_paths()
    assert not any("about" in p for p in compiled_before)

    response = client.get("/about")
    assert response.status_code == 200
    assert "shared" in response.text
    assert "about-only" in response.text

    compiled = _compiled_paths()
    assert any(p.endswith("/routes/about.py") for p in compiled)
    assert any(p.endswith("/components/shared.py") for p in compiled)
    assert any(p.endswith("/components/only_about.py") for p in compiled)
    assert any(p.endswith("/routes/layout.py") for p in compiled)
    assert not any(p.endswith("/routes/index.py") for p in compiled)


def test_a_second_request_to_the_same_route_compiles_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/routes/about.nexy", "---\n---\n<p>about</p>\n")

    client = _app()
    assert client.get("/about").status_code == 200

    from nexy.modules.compiler import Compiler

    calls: list[str] = []
    real = Compiler.compile

    def spy(self: Compiler, input: str, output: str | None = None) -> None:
        calls.append(input)
        real(self, input, output)

    monkeypatch.setattr(Compiler, "compile", spy)
    assert client.get("/about").status_code == 200
    assert calls == []


def test_editing_a_shared_component_invalidates_only_routes_that_use_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    shared = _write(tmp_path, "src/components/shared.nexy", "<i>v1</i>\n")
    _write(
        tmp_path,
        "src/routes/with_shared.nexy",
        "---\nfrom '../components/shared.nexy' import Shared\n---\n<main><Shared /></main>\n",
    )
    _write(tmp_path, "src/routes/no_shared.nexy", "---\n---\n<main>alone</main>\n")

    client = _app()
    assert "v1" in client.get("/with_shared").text
    assert "alone" in client.get("/no_shared").text

    shared.write_text("<i>v2</i>\n", encoding="utf-8")

    from nexy.modules.compiler import Compiler

    calls: list[str] = []
    real = Compiler.compile

    def spy(self: Compiler, input: str, output: str | None = None) -> None:
        calls.append(input)
        real(self, input, output)

    monkeypatch.setattr(Compiler, "compile", spy)

    # Invalidate as watcher would do; next request should recompile affected route only.
    from nexy.modules.builder.lazy import invalidate_source

    invalidate_source("src/components/shared.nexy")

    assert "v2" in client.get("/with_shared").text
    assert any("shared.nexy" in c for c in calls)
    assert not any("no_shared.nexy" in c for c in calls)

    calls.clear()
    assert "alone" in client.get("/no_shared").text
    assert calls == []


def test_lazy_special_error_page_is_compiled_on_demand(tmp_path: Path) -> None:
    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/routes/index.nexy", "---\n---\n<h1>home</h1>\n")
    _write(tmp_path, "src/routes/notfound.nexy", "---\n---\n<h1>missing</h1>\n")

    client = _app()
    before = _compiled_paths()
    assert not any(p.endswith("/routes/notfound.py") for p in before)
    response = client.get("/nope")
    assert response.status_code == 404
    assert "missing" in response.text


def test_notify_compile_page_invalidates_in_dev(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/routes/index.nexy", "---\n---\n<h1>home</h1>\n")
    from nexy.modules.builder.lazy import ensure_route_compiled, get_lazy_compiler
    from nexy.modules.cli.devtools.watch import notify
    from nexy.modules.compiler import Compiler

    ensure_route_compiled("src/routes/index.nexy")
    calls: list[str] = []

    def fake_compile(_self: Compiler, input: str, output: str | None = None) -> None:
        _ = output
        calls.append(input)

    monkeypatch.setattr(Compiler, "compile", fake_compile)
    notify.compile_page(Compiler(), "src/routes/index.nexy")
    assert "src/routes/index.nexy" in calls
    assert "src/routes/index.nexy" not in get_lazy_compiler()._dirty_sources


def test_lazy_special_error_pages_all_types(tmp_path: Path) -> None:
    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/routes/index.nexy", "---\n---\n<h1>home</h1>\n")
    _write(tmp_path, "src/routes/errors.nexy", "---\n---\n<h1>err</h1>\n")
    _write(tmp_path, "src/routes/forbidden.nexy", "---\n---\n<h1>forbid</h1>\n")
    _write(tmp_path, "src/routes/unauthorized.nexy", "---\n---\n<h1>unauth</h1>\n")
    _write(tmp_path, "src/routes/loading.nexy", "---\n---\n<h1>load</h1>\n")
    client = _app()
    # trigger notfound to ensure special pages registered; main check is scan compiled them lazily
    r = client.get("/nope")
    assert r.status_code == 404


def test_lazy_component_without_original_raises_on_missing(tmp_path: Path) -> None:
    from nexy.modules.routers.fbrouter.handlers import lazy_component

    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/routes/a.nexy", "---\n---\n<p>a</p>\n")
    from nexy.modules.builder.lazy import ensure_route_compiled

    ensure_route_compiled("src/routes/a.nexy")
    fn = lazy_component("__nexy__.src.routes.a", "Missing", None, "src/routes/a.nexy")
    with pytest.raises(RuntimeError):
        fn()


def test_dev_lazy_handler_missing_component(tmp_path: Path) -> None:
    from nexy.modules.routers.fbrouter.handlers import make_dev_lazy_page_handler

    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/routes/a.nexy", "---\n---\n<p>a</p>\n")
    handler = make_dev_lazy_page_handler("__nexy__.src.routes.a", "Missing", "src/routes/a.nexy")
    from starlette.requests import Request

    scope = {
        "type": "http",
        "method": "GET",
        "path": "/a",
        "headers": [],
        "query_string": b"",
        "app": FastAPI(),
    }
    req = Request(scope)
    import asyncio

    with pytest.raises(RuntimeError):
        asyncio.run(handler(req))


def test_dev_lazy_handler_isr_revalidate(tmp_path: Path) -> None:
    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/routes/a.nexy", "---\nrevalidate = 1\n---\n<p>a</p>\n")
    client = _app()
    r = client.get("/a")
    assert r.status_code == 200


def test_source_fingerprint_missing_file() -> None:
    from nexy.modules.routers.fbrouter.handlers import _source_fingerprint

    assert _source_fingerprint("/no/such/file.nexy") == ""


def test_lazy_component_without_original_success(tmp_path: Path) -> None:
    from nexy.modules.routers.fbrouter.handlers import lazy_component

    _project(tmp_path)
    _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/routes/a.nexy", "---\n---\n<p>a</p>\n")
    from nexy.modules.builder.lazy import ensure_route_compiled

    ensure_route_compiled("src/routes/a.nexy")
    fn = lazy_component("__nexy__.src.routes.a", "A", None, "src/routes/a.nexy")
    assert "<p>a</p>" in fn()
    assert fn.__name__ == "A"


def test_error_pages_render_lazy_import_failure() -> None:
    from nexy.modules.routers.fbrouter.error_pages import SpecialPage, render

    page = SpecialPage("/", None, "Missing", "__nexy__.src.routes.nope", "src/routes/nope.nexy")
    resp = render(page, 404)
    assert resp.status_code == 404


def test_error_pages_render_lazy_non_nexy_source() -> None:
    from nexy.modules.routers.fbrouter.error_pages import SpecialPage, render

    # not .nexy, so should skip ensure_route_compiled branch
    page = SpecialPage("/", None, "Missing", "__nexy__.src.routes.nope", "src/routes/nope.py")
    resp = render(page, 500)
    assert resp.status_code == 500


def test_error_pages_render_with_existing_module() -> None:
    import types

    from nexy.modules.routers.fbrouter.error_pages import SpecialPage, render

    mod = types.ModuleType("m")
    mod.Page = lambda: "<h1>ok</h1>"
    resp = render(SpecialPage("/", mod, "Page", "", ""), 500)
    assert resp.status_code == 500


def test_error_pages_render_lazy_no_import_path() -> None:
    from nexy.modules.routers.fbrouter.error_pages import SpecialPage, render

    resp = render(SpecialPage("/", None, "Missing", "", "src/routes/x.nexy"), 404)
    assert resp.status_code == 404
