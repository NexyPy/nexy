"""Every answer identifies Nexy, including a .nexy page with no client router."""

from __future__ import annotations

import asyncio

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from fastapi.testclient import TestClient

from nexy.__version__ import __version__


def _client() -> TestClient:
    from nexy.helpers.server.powered_by import PoweredByMiddleware

    app = FastAPI()
    app.add_middleware(PoweredByMiddleware)

    @app.get("/")
    def home() -> str:
        return "ok"

    @app.get("/own")
    def own() -> PlainTextResponse:
        return PlainTextResponse("x", headers={"x-powered-by": "Other"})

    return TestClient(app)


def test_powered_by_header_names_the_framework():
    assert _client().get("/").headers["x-powered-by"] == f"Nexy {__version__}"


def test_powered_by_header_keeps_the_applications_own_value():
    assert _client().get("/own").headers.get_list("x-powered-by") == ["Other"]


def test_powered_by_header_skips_non_http_scopes():
    from nexy.helpers.server.powered_by import PoweredByMiddleware

    seen: list[str] = []

    async def app(scope, _receive, _send) -> None:
        seen.append(scope["type"])

    async def receive() -> dict:
        return {}

    async def send(_message) -> None:
        pass

    asyncio.run(PoweredByMiddleware(app)({"type": "websocket"}, receive, send))
    assert seen == ["websocket"]


class TestAssembledApp:
    """The setting read from nexyconfig.py mounts the middleware on the real application."""

    def _client(self, nexy_project, attrs: str = "") -> TestClient:
        from nexy.modules.routers.app import AppServer

        nexy_project(attrs)
        return TestClient(AppServer().run(), raise_server_exceptions=False)

    def test_a_nexy_page_is_identified(self, nexy_project):
        with self._client(nexy_project) as client:
            assert client.get("/").headers["x-powered-by"] == f"Nexy {__version__}"

    def test_the_header_can_be_turned_off(self, nexy_project):
        with self._client(nexy_project, "usePoweredByHeader = False") as client:
            assert "x-powered-by" not in client.get("/").headers
