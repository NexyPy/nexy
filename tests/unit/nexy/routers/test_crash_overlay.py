"""The development crash page is a dialog over the page the visitor came from."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from nexy.helpers.server.dev_mode import DEV_ENV_VAR
from nexy.modules.routers.crash import handle_crash


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setenv(DEV_ENV_VAR, "1")
    app = FastAPI()
    app.add_exception_handler(Exception, handle_crash)

    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError("kaput")

    return TestClient(app, raise_server_exceptions=False, base_url="http://testserver")


def _page(client: TestClient, referer: str | None) -> str:
    headers = {"accept": "text/html"}
    if referer:
        headers["referer"] = referer
    return client.get("/boom", headers=headers).text


def test_the_dialog_sits_over_the_previous_page(client):
    assert '<iframe class=behind src="/docs?a=1"' in _page(client, "http://testserver/docs?a=1")


def test_a_foreign_referer_is_not_framed(client):
    assert "<iframe" not in _page(client, "https://evil.example/docs")


def test_no_referer_means_no_frame(client):
    assert "<iframe" not in _page(client, None)


def test_the_page_that_crashed_is_not_framed_in_itself(client):
    assert "<iframe" not in _page(client, "http://testserver/boom")


def test_the_dialog_can_be_closed(client):
    assert 'aria-label="Close"' in _page(client, None)


def test_the_dialog_is_labelled_for_screen_readers(client):
    assert "role=dialog aria-modal=true" in _page(client, None)
