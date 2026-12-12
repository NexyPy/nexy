from __future__ import annotations

import importlib.util
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, PlainTextResponse

from nexy.core.config import Config
from nexy.core.string import StringTransform
from nexy.helpers.fs.vfs import VFS
from nexy.modules.compiler import default_output
from nexy.modules.routers.fbrouter.discovery import RouteDiscovery
from nexy.modules.routers.fbrouter.scanner import RouteScanner, route_clean_path
from nexy.modules.routers.sitemap import page_paths, setup_sitemap
from nexy.modules.runtime.importer import NexyVFSFinder


def test_normalize_namespace_dotted_filename() -> None:
    st = StringTransform()
    assert (
        st.normalize_route_path_for_namespace("src/routes/robots.txt.nexy")
        == "src/routes/robots_txt.nexy"
    )


def test_normalize_namespace_well_known_folder() -> None:
    st = StringTransform()
    assert (
        st.normalize_route_path_for_namespace("src/routes/.well-known/security.txt.py")
        == "src/routes/well_known/security_txt.py"
    )


def test_component_name_dotted_stem() -> None:
    assert StringTransform().get_component_name("robots.txt") == "Robots_txt"


def test_clean_path_dotted_route() -> None:
    assert route_clean_path("src/routes/robots.txt.nexy") == "/robots.txt"


def test_clean_path_well_known_route() -> None:
    assert route_clean_path("src/routes/.well-known/security.txt.py") == "/.well-known/security.txt"


def test_default_output_dotted_route() -> None:
    assert default_output("src/routes/robots.txt.nexy").endswith("src/routes/robots_txt.html")


def test_discovery_allows_well_known_and_skips_other_dotfiles(tmp_path: Path, monkeypatch) -> None:
    routes_dir = tmp_path / "src" / "routes"
    (routes_dir / ".well-known").mkdir(parents=True)
    (routes_dir / ".hidden").mkdir(parents=True)
    (routes_dir / ".well-known" / "security.txt.py").write_text("async def GET(): return 'ok'\n")
    (routes_dir / ".hidden" / "secret.py").write_text("async def GET(): return 'no'\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Config, "ROUTER_PATH", "src/routes")
    assert RouteDiscovery().scan() == [Path("src/routes/.well-known/security.txt.py")]


def test_scanner_imports_dotted_py_route(tmp_path: Path, monkeypatch) -> None:
    routes_dir = tmp_path / "src" / "routes"
    routes_dir.mkdir(parents=True)
    (routes_dir / "robots.txt.py").write_text("async def GET(): return 'custom'\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Config, "ROUTER_PATH", "src/routes")
    result = RouteScanner(RouteDiscovery()).scan()
    assert result.routes[0].pathname == "/robots.txt"


def test_scanner_imports_well_known_py_route(tmp_path: Path, monkeypatch) -> None:
    well_known = tmp_path / "src" / "routes" / ".well-known"
    well_known.mkdir(parents=True)
    (well_known / "security.txt.py").write_text("async def GET(): return 'sec'\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Config, "ROUTER_PATH", "src/routes")
    result = RouteScanner(RouteDiscovery()).scan()
    assert result.routes[0].pathname == "/.well-known/security.txt"


def test_scanner_skips_broken_dotted_route(tmp_path: Path, monkeypatch) -> None:
    routes_dir = tmp_path / "src" / "routes"
    routes_dir.mkdir(parents=True)
    (routes_dir / "ads.txt.py").write_text("raise RuntimeError('boom')\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Config, "ROUTER_PATH", "src/routes")
    assert RouteScanner(RouteDiscovery()).scan().routes == []


def test_scanner_does_not_execute_module_twice_on_missing_dependency(
    tmp_path: Path, monkeypatch
) -> None:
    pkg = tmp_path / "src" / "routes" / "pkg"
    pkg.mkdir(parents=True)
    marker = tmp_path / "marker.txt"
    (pkg / "side_mod.py").write_text(
        f"open({str(marker)!r}, 'a').write('x')\nimport missing_dependency_xyz_123\n"
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    RouteScanner._import(Path("src/routes/pkg/side_mod.py"), "src.routes.pkg.side_mod")
    assert marker.read_text() == "x"


def test_scanner_import_missing_nexy_returns_none() -> None:
    assert RouteScanner._import(Path("src/routes/missing.nexy"), "__nexy__.missing") is None


def test_scanner_import_none_spec_returns_none(tmp_path: Path, monkeypatch) -> None:
    target = tmp_path / "ads.txt.py"
    target.write_text("x = 1\n")
    monkeypatch.setattr(importlib.util, "spec_from_file_location", lambda *_a, **_kw: None)
    assert RouteScanner._import(target, "__nexy__.ads_none_spec") is None


def test_vfs_finder_loads_normalized_dotted_module(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    VFS().write("__nexy__/src/routes/robots_txt.py", "def Robots_txt():\n    return 'ok'\n")
    spec = NexyVFSFinder().find_spec("__nexy__.src.routes.robots_txt", None)
    assert spec is not None and spec.origin == "__nexy__/src/routes/robots_txt.py"


def test_page_paths_excludes_robots_and_sitemap() -> None:
    app = FastAPI()
    app.get("/", response_class=HTMLResponse)(lambda: "<h1>Home</h1>")
    app.get("/robots.txt", response_class=HTMLResponse)(lambda: "User-agent: *")
    app.get("/sitemap.xml")(lambda: PlainTextResponse("<urlset/>"))
    assert page_paths(app.routes) == ["/"]


def test_setup_sitemap_skips_taken_sitemap_route() -> None:
    app = FastAPI()
    app.get("/sitemap.xml")(lambda: PlainTextResponse("<urlset/>"))
    setup_sitemap(app, "https://example.com")
    assert len([r for r in app.routes if getattr(r, "path", None) == "/sitemap.xml"]) == 1
