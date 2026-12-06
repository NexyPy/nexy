"""`public/` serves its own files and nothing else, whatever path a client sends."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from nexy.modules.routers.static_assets import PublicFilesMiddleware

SECRET = "TOP-SECRET-OUTSIDE-PUBLIC"


@pytest.fixture
def client(tmp_path: Path, monkeypatch) -> TestClient:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "public").mkdir()
    (tmp_path / "public" / "logo.svg").write_text("<svg/>", encoding="utf-8")
    (tmp_path / "public" / ".env").write_text(SECRET, encoding="utf-8")
    (tmp_path / "secret.txt").write_text(SECRET, encoding="utf-8")
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside" / "key.txt").write_text(SECRET, encoding="utf-8")
    os.symlink(tmp_path / "outside", tmp_path / "public" / "link")
    app = FastAPI()
    app.add_middleware(PublicFilesMiddleware, directory="public")
    return TestClient(app)


HOSTILE = [
    "/../secret.txt",
    "/%2e%2e/secret.txt",
    "/..%2fsecret.txt",
    "/%2e%2e%2fsecret.txt",
    "/....//secret.txt",
    "/public/../secret.txt",
    "/public/%2e%2e/secret.txt",
    "/logo.svg%00.png",
    "/.env",
    "/public/.env",
    "/link/key.txt",
    "/public/link/key.txt",
    "/\\..\\secret.txt",
]


def test_the_public_file_is_served(client):
    assert client.get("/logo.svg").text == "<svg/>"


@pytest.mark.parametrize("path", HOSTILE)
def test_a_hostile_path_never_reaches_a_file_outside_public(client, path):
    assert SECRET not in client.get(path).text
