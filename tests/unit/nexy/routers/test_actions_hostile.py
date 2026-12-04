"""An action answers a hostile request with a refusal, never with a crash or a redirect away."""

from __future__ import annotations

import pytest
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.testclient import TestClient

from nexy.modules.routers.actions.endpoint import make_endpoint
from nexy.modules.routers.actions.spec import build_spec

CALLS: list[str] = []


def _client() -> TestClient:
    def rename(name: str) -> dict[str, str]:
        CALLS.append(name)
        return {"name": name}

    spec = build_spec("app.rename", rename)
    app = Starlette(routes=[Route("/_nexy/actions/rename", make_endpoint(spec), methods=["POST"])])
    return TestClient(app, base_url="http://shop.example", raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def _reset(monkeypatch):
    CALLS.clear()
    monkeypatch.delenv("NEXY_ALLOWED_ORIGINS", raising=False)


def _post(headers: dict[str, str], **kwargs):
    return _client().post("/_nexy/actions/rename", headers=headers, **kwargs)


FOREIGN_ORIGINS = [
    "https://evil.example",
    "null",
    "http://shop.example.evil.example",
    "http://evil.example/shop.example",
    "http://shop.example@evil.example",
    "",
]


@pytest.mark.parametrize("origin", FOREIGN_ORIGINS)
def test_another_origin_is_refused_and_the_action_does_not_run(origin):
    response = _post({"origin": origin, "content-type": "application/json"}, content='{"name":"x"}')
    assert (response.status_code, CALLS) == (403, [])


def test_a_cross_site_request_without_an_origin_is_refused():
    headers = {"sec-fetch-site": "cross-site", "content-type": "application/json"}
    assert _post(headers, content='{"name":"x"}').status_code == 403


def test_the_same_origin_runs_the_action():
    headers = {"origin": "http://shop.example", "content-type": "application/json"}
    assert _post(headers, content='{"name":"x"}').status_code == 200 and CALLS == ["x"]


JSON = {"content-type": "application/json"}


@pytest.mark.parametrize(
    "body",
    ["[" * 100_000, "[1, 2]", '"text"', "{", "\xff\xfe"],
    ids=["deep", "array", "string", "truncated", "bytes"],
)
def test_a_malformed_json_body_is_a_client_error_not_a_crash(body):
    assert _post(JSON, content=body.encode("latin-1")).status_code in (400, 422)


def test_a_body_nested_beyond_the_parser_is_a_client_error(monkeypatch):
    def too_deep(_body):
        raise RecursionError

    monkeypatch.setattr("nexy.modules.routers.actions.endpoint.json.loads", too_deep)
    assert _post(JSON, content=b"[[1]]").status_code == 400


def test_a_form_that_is_not_utf8_is_a_client_error():
    headers = {"content-type": "application/x-www-form-urlencoded"}
    assert _post(headers, content=b"name=\xff\xfe").status_code in (400, 422)


@pytest.mark.parametrize(
    "referer",
    [
        "http://shop.example//evil.example",
        "http://shop.example/\\evil.example",
        "http://shop.example.evil.example/page",
        "https://evil.example/page",
    ],
)
def test_a_form_never_redirects_to_another_site(referer):
    headers = {"referer": referer, "content-type": "application/x-www-form-urlencoded"}
    response = _post(headers, content=b"name=x", follow_redirects=False)
    assert response.headers["location"] == "/"


def test_a_form_returns_to_the_page_it_came_from():
    headers = {
        "referer": "http://shop.example/cart?a=1",
        "content-type": "application/x-www-form-urlencoded",
    }
    assert _post(headers, content=b"name=x", follow_redirects=False).headers["location"] == (
        "/cart?a=1"
    )
