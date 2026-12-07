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


def test_string_transform_dotted_and_well_known() -> None:
    st = StringTransform()
    assert st.normalize_route_path_for_namespace("src/routes/robots.txt.nexy") == (
        "src/routes/robots_txt.nexy"
    )
    assert st.normalize_route_path_for_namespace("src/routes/.well-known/security.txt.py") == (
        "src/routes/well_known/security_txt.py"
    )
    assert st.get_component_name("robots.txt") == "Robots_txt"
    assert route_clean_path("src/routes/robots.txt.nexy") == "/robots.txt"
    assert route_clean_path("src/routes/.well-known/security.txt.py") == "/.well-known/security.txt"
    assert default_output("src/routes/robots.txt.nexy").endswith("src/routes/robots_txt.html")


def test_discovery_allows_well_known_and_skips_other_dotfiles(tmp_path: Path, monkeypatch) -> None:
    routes_dir = tmp_path / "src" / "routes"
    well_known = routes_dir / ".well-known"
    hidden = routes_dir / ".hidden"
    well_known.mkdir(parents=True)
    hidden.mkdir(parents=True)

    sec_file = well_known / "security.txt.py"
    sec_file.write_text("async def GET(): return 'ok'\n", encoding="utf-8")
    hidden_file = hidden / "secret.py"
    hidden_file.write_text("async def GET(): return 'no'\n", encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Config, "ROUTER_PATH", "src/routes")
    found = RouteDiscovery().scan()
    assert found == [Path("src/routes/.well-known/security.txt.py")]


def test_scanner_imports_dotted_py_and_well_known_routes(tmp_path: Path, monkeypatch) -> None:
    routes_dir = tmp_path / "src" / "routes"
    well_known = routes_dir / ".well-known"
    well_known.mkdir(parents=True)

    robots_file = routes_dir / "robots.txt.py"
    robots_file.write_text(
        "from fastapi.responses import PlainTextResponse\n"
        "async def GET(): return PlainTextResponse('custom-robots')\n",
        encoding="utf-8",
    )
    sec_file = well_known / "security.txt.py"
    sec_file.write_text(
        "from fastapi.responses import PlainTextResponse\n"
        "async def GET(): return PlainTextResponse('Contact: security@example.com')\n",
        encoding="utf-8",
    )

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Config, "ROUTER_PATH", "src/routes")
    result = RouteScanner(RouteDiscovery()).scan()
    by_path = {r.pathname: r for r in result.routes}

    assert "/robots.txt" in by_path
    assert "/.well-known/security.txt" in by_path
    assert by_path["/robots.txt"].module is not None
    assert by_path["/.well-known/security.txt"].module is not None


def test_scanner_handles_broken_and_missing_dotted_routes(tmp_path: Path, monkeypatch) -> None:
    routes_dir = tmp_path / "src" / "routes"
    routes_dir.mkdir(parents=True)
    broken = routes_dir / "ads.txt.py"
    broken.write_text("raise RuntimeError('boom')\n", encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Config, "ROUTER_PATH", "src/routes")
    result = RouteScanner(RouteDiscovery()).scan()
    assert result.routes == []
    assert RouteScanner._import(Path("src/routes/missing.nexy"), "__nexy__.missing") is None
    assert RouteScanner._import(Path("src/routes/missing.py"), "__nexy__.missing_py") is None

    monkeypatch.setattr(importlib.util, "spec_from_file_location", lambda *_a, **_kw: None)
    assert RouteScanner._import(broken, "__nexy__.ads_none_spec") is None


def test_vfs_finder_loads_normalized_dotted_module(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    vfs = VFS()
    vfs.write("__nexy__/src/routes/robots_txt.py", "def Robots_txt():\n    return 'ok'\n")

    finder = NexyVFSFinder()
    spec = finder.find_spec("__nexy__.src.routes.robots_txt", None)
    assert spec is not None
    assert spec.origin == "__nexy__/src/routes/robots_txt.py"


def test_sitemap_skips_taken_and_excludes_robots_and_sitemap() -> None:
    app = FastAPI()

    @app.get("/", response_class=HTMLResponse)
    def home() -> str:
        return "<h1>Home</h1>"

    @app.get("/robots.txt", response_class=HTMLResponse)
    def custom_robots() -> str:
        return "User-agent: *"

    @app.get("/sitemap.xml")
    def custom_sitemap() -> PlainTextResponse:
        return PlainTextResponse("<urlset/>")

    assert page_paths(app.routes) == ["/"]
    setup_sitemap(app, "https://example.com")
    sitemap_routes = [r for r in app.routes if getattr(r, "path", None) == "/sitemap.xml"]
    assert len(sitemap_routes) == 1
