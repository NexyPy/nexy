"""Only opted routes pre-render a document in a server project."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
NODE = shutil.which("node")


def _written(kind: str) -> list[str]:
    done = subprocess.run(
        [NODE, str(HERE / "mixed_documents.mjs"), kind],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert "@@" in done.stdout, done.stderr[-800:]
    report = json.loads(done.stdout.split("@@")[1])
    assert report["error"] is None, report["error"]
    return report["written"]


def test_a_marked_route_pre_renders_its_document():
    assert _written("marked") == ["src/routes/dashboard/index.document.html"]


def test_a_server_project_without_a_marked_route_pre_renders_nothing():
    assert _written("none") == []
