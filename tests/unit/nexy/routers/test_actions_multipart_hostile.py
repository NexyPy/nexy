"""A multipart form that is hostile is answered with a refusal, never with a crash."""

from __future__ import annotations

import pytest
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.testclient import TestClient

from nexy.modules.routers.actions.endpoint import make_endpoint
from nexy.modules.routers.actions.spec import build_spec

BOUNDARY = "XbX"
HEADERS = {
    "origin": "http://shop.example",
    "content-type": f"multipart/form-data; boundary={BOUNDARY}",
}


def _post(body: bytes, headers: dict[str, str] | None = None):
    def rename(name: str) -> dict[str, str]:
        return {"name": name}

    spec = build_spec("app.rename", rename)
    app = Starlette(routes=[Route("/a", make_endpoint(spec), methods=["POST"])])
    client = TestClient(app, base_url="http://shop.example", raise_server_exceptions=False)
    return client.post("/a", headers=headers or HEADERS, content=body, follow_redirects=False)


def _field(name: str, value: str = "x", filename: str | None = None) -> str:
    extra = f'; filename="{filename}"' if filename is not None else ""
    return (
        f'--{BOUNDARY}\r\nContent-Disposition: form-data; name="{name}"{extra}\r\n\r\n{value}\r\n'
    )


def _body(parts: list[str]) -> bytes:
    return ("".join(parts) + f"--{BOUNDARY}--\r\n").encode()


def test_a_valid_multipart_form_runs_the_action():
    assert _post(_body([_field("name")])).status_code == 303


@pytest.mark.parametrize(
    "body",
    [
        pytest.param(b"--XbX\r\nbroken", id="broken-part"),
        pytest.param(_body([_field("a\x00b", filename="../../x\x00")]), id="nul-in-names"),
        pytest.param(_body([_field(f"n{i}") for i in range(2000)]), id="too-many-fields"),
        pytest.param(
            _body([_field("f", filename=f"a{i}") for i in range(1100)]), id="too-many-files"
        ),
    ],
)
def test_a_hostile_multipart_body_is_a_client_error(body):
    assert _post(body).status_code in (400, 422)


def test_a_multipart_form_without_a_boundary_is_a_client_error():
    headers = {"origin": "http://shop.example", "content-type": "multipart/form-data"}
    assert _post(b"x", headers).status_code == 400
