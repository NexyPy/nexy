"""`useSiteUrl` serves /sitemap.xml and /robots.txt on the assembled application (#84)."""

from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient


def _client(nexy_project, attrs: str = 'useSiteUrl = "https://example.com"') -> TestClient:
    from nexy.modules.routers.app import AppServer

    nexy_project(attrs)
    routes = Path("src/routes")
    (routes / "api").mkdir(parents=True)
    (routes / "about.nexy").write_text("<p>About</p>\n", encoding="utf-8")
    (routes / "api" / "users.py").write_text("def GET():\n    return []\n", encoding="utf-8")
    return TestClient(AppServer().run(), raise_server_exceptions=False)


def test_the_sitemap_lists_a_page_of_the_project(nexy_project):
    assert "<loc>https://example.com/about</loc>" in _client(nexy_project).get("/sitemap.xml").text


def test_the_sitemap_uses_the_base_path(nexy_project):
    attrs = 'useSiteUrl = "https://example.com"\nuseBasePath = "/app"'
    client = _client(nexy_project, attrs)
    assert "<loc>https://example.com/app/about</loc>" in client.get("/app/sitemap.xml").text


def test_robots_txt_points_at_the_prefixed_sitemap(nexy_project):
    attrs = 'useSiteUrl = "https://example.com"\nuseBasePath = "/app"'
    client = _client(nexy_project, attrs)
    assert "Sitemap: https://example.com/app/sitemap.xml" in client.get("/app/robots.txt").text


def test_the_sitemap_leaves_an_api_route_out(nexy_project):
    assert "/api/users" not in _client(nexy_project).get("/sitemap.xml").text


def test_robots_txt_points_to_the_sitemap(nexy_project):
    robots = _client(nexy_project).get("/robots.txt").text
    assert "Sitemap: https://example.com/sitemap.xml" in robots


def test_nothing_is_served_without_a_site_url(nexy_project):
    assert _client(nexy_project, "").get("/sitemap.xml").status_code == 404


def test_a_file_in_public_wins(nexy_project):
    Path("public").mkdir()
    Path("public/robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    assert "Disallow: /" in _client(nexy_project).get("/robots.txt").text


def _sitemap(nexy_project, frontmatter: str, attrs: str = 'useSiteUrl = "https://example.com"'):
    """A client whose project has a dynamic page `blog/[slug]` with the given frontmatter."""
    from nexy.modules.routers.app import AppServer

    _client(nexy_project, attrs)
    page = Path("src/routes/blog")
    page.mkdir(parents=True)
    source = "---\n" + frontmatter + "---\n<p>post</p>\n"
    (page / "[slug].nexy").write_text(source, encoding="utf-8")
    return TestClient(AppServer().run(), raise_server_exceptions=False)


SLUGS = "def static_params():\n    return [{'slug': 'hello'}, {'slug': 'second-post'}]\n"
FAILING = "def static_params():\n    raise RuntimeError('no database')\n"


def _locs(client: TestClient, url: str = "/sitemap.xml") -> list[str]:
    return re.findall(r"<loc>(.*?)</loc>", client.get(url).text)


def test_the_sitemap_lists_each_set_of_static_params(nexy_project):
    locs = _locs(_sitemap(nexy_project, SLUGS))
    assert [loc for loc in locs if "/blog/" in loc] == [
        "https://example.com/blog/hello",
        "https://example.com/blog/second-post",
    ]


def test_the_sitemap_answers_when_static_params_raises(nexy_project):
    assert _sitemap(nexy_project, FAILING).get("/sitemap.xml").status_code == 200


def test_the_sitemap_leaves_out_a_page_whose_static_params_raises(nexy_project):
    assert "/blog/" not in _sitemap(nexy_project, FAILING).get("/sitemap.xml").text


def test_the_sitemap_awaits_an_async_static_params(nexy_project):
    source = "async def static_params():\n    return [{'slug': 'later'}]\n"
    assert "https://example.com/blog/later" in _locs(_sitemap(nexy_project, source))


ON_THE_LOOP = """import asyncio


def static_params():
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return [{'slug': 'in-a-thread'}]
    return [{'slug': 'on-the-loop'}]
"""


def test_the_sitemap_runs_a_sync_static_params_in_a_thread(nexy_project):
    assert "https://example.com/blog/in-a-thread" in _locs(_sitemap(nexy_project, ON_THE_LOOP))


def test_the_sitemap_encodes_a_value_for_a_url(nexy_project):
    source = "def static_params():\n    return [{'slug': 'a b/c'}]\n"
    assert "https://example.com/blog/a%20b%2Fc" in _locs(_sitemap(nexy_project, source))


def test_the_sitemap_leaves_out_a_dynamic_page_without_static_params(nexy_project):
    assert "/blog/" not in _sitemap(nexy_project, "x = 1\n").get("/sitemap.xml").text


def test_the_sitemap_lists_static_params_under_the_base_path(nexy_project):
    attrs = 'useSiteUrl = "https://example.com"\nuseBasePath = "/app"'
    client = _sitemap(nexy_project, SLUGS, attrs)
    assert "https://example.com/app/blog/hello" in _locs(client, "/app/sitemap.xml")


def test_a_failing_static_params_is_reported_once(nexy_project, capsys):
    client = _sitemap(nexy_project, FAILING)
    capsys.readouterr()
    client.get("/sitemap.xml")
    client.get("/sitemap.xml")
    assert capsys.readouterr().out.count("static_params failed") == 1
