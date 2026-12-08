"""/sitemap.xml and /robots.txt, written from the routes of the application (#84)."""

from __future__ import annotations

import importlib
import inspect
import re
from collections.abc import Iterable
from html import escape
from typing import Any, TypeGuard
from urllib.parse import quote

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, PlainTextResponse, Response
from fastapi.routing import APIRoute
from starlette.routing import BaseRoute

from nexy.core.config import Config
from nexy.helpers.common.console import console
from nexy.modules.routers.base_path import normalize_base_path

SITEMAP_NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"

_PARAMETER = re.compile(r"\{(\w+)(?::(\w+))?\}")


def _is_html_get(route: BaseRoute) -> TypeGuard[APIRoute]:
    """A GET route that answers HTML and is not hidden from the schema."""
    if not isinstance(route, APIRoute) or "GET" not in (route.methods or ()):
        return False
    answers_html = isinstance(route.response_class, type) and issubclass(
        route.response_class, HTMLResponse
    )
    return answers_html and route.include_in_schema


def _is_page(route: BaseRoute) -> TypeGuard[APIRoute]:
    """An HTML page on a fixed path."""
    return (
        _is_html_get(route)
        and "{" not in route.path
        and route.path not in ("/sitemap.xml", "/robots.txt")
    )


def _is_dynamic_page(route: BaseRoute) -> TypeGuard[APIRoute]:
    """An HTML page whose path has a parameter."""
    return _is_html_get(route) and "{" in route.path


def page_paths(routes: Iterable[BaseRoute]) -> list[str]:
    """The paths of the static pages, sorted, each once."""
    return sorted({route.path for route in routes if _is_page(route)})


def fill_path(path: str, params: dict[str, Any]) -> str:
    """*path* with each `{name}` replaced by its value; a `{name:path}` keeps its slashes."""

    def value(match: re.Match[str]) -> str:
        safe = "/" if match[2] == "path" else ""
        return quote(str(params[match[1]]), safe=safe)

    return _PARAMETER.sub(value, path)


async def static_params_of(route: APIRoute) -> list[dict[str, Any]]:
    """What `static_params()` of the module of a page returns; empty when it has none."""
    module_name = getattr(route.endpoint, "__nexy_module__", None)
    function = (
        getattr(importlib.import_module(module_name), "static_params", None)
        if module_name
        else None
    )
    if function is None:
        return []
    if inspect.iscoroutinefunction(function):
        return list(await function())
    # A sync function may wait on a database: in a thread, it does not stall other requests.
    return list(await run_in_threadpool(function))


async def _paths_of(route: APIRoute, reported: set[str]) -> list[str]:
    try:
        return [fill_path(route.path, params) for params in await static_params_of(route)]
    except Exception as error:  # noqa: BLE001  # user code: a failure must not break the sitemap
        if route.path not in reported:
            reported.add(route.path)
            console.print(
                f"  [yellow]WARN[/yellow] Sitemap left out '{route.path}' - "
                f"static_params failed: {error}",
                markup=True,
                highlight=False,
            )
        return []


async def dynamic_paths(routes: Iterable[BaseRoute], reported: set[str]) -> list[str]:
    """The paths that the `static_params()` of the dynamic pages give."""
    paths: list[str] = []
    for route in routes:
        if _is_dynamic_page(route):
            paths += await _paths_of(route, reported)
    return paths


def sitemap_xml(site_url: str, paths: Iterable[str]) -> str:
    """A sitemap that gives each path as an absolute URL on *site_url*."""
    origin = site_url.rstrip("/")
    urls = "".join(f"<url><loc>{escape(origin + path, quote=False)}</loc></url>" for path in paths)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="{SITEMAP_NAMESPACE}">{urls}</urlset>\n'
    )


def robots_txt(site_url: str) -> str:
    """Every crawler may read every page; the sitemap tells them which pages there are."""
    return f"User-agent: *\nAllow: /\n\nSitemap: {site_url.rstrip('/')}/sitemap.xml\n"


def _taken(server: FastAPI, path: str) -> bool:
    return any(getattr(route, "path", None) == path for route in server.routes)


def setup_sitemap(server: FastAPI, site_url: str) -> None:
    """Serve /sitemap.xml and /robots.txt, unless the project already answers them.

    The sitemap reads the routes on each request, so it lists every page the application has.
    A file in `public/` is served before any route, so it wins too. A dynamic page is listed
    when its module defines `static_params()`; one that fails is left out and reported once.
    """
    base = normalize_base_path(Config().useBasePath)
    reported: set[str] = set()
    if not _taken(server, "/sitemap.xml"):

        @server.get("/sitemap.xml", include_in_schema=False)
        async def sitemap() -> Response:
            found = page_paths(server.routes) + await dynamic_paths(server.routes, reported)
            paths = [base + path for path in sorted(set(found))]
            return Response(sitemap_xml(site_url, paths), media_type="application/xml")

    if not _taken(server, "/robots.txt"):

        @server.get("/robots.txt", include_in_schema=False)
        def robots() -> Response:
            return PlainTextResponse(robots_txt(site_url + base))
