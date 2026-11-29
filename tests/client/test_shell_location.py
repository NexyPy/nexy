"""The shell of a dynamic client route never ships a route pattern in a link."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
NODE = shutil.which("node")


def _shell_hrefs() -> list[str]:
    done = subprocess.run(
        [NODE, str(HERE / "shell_location.mjs")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
        cwd=HERE,
    )
    assert "@@" in done.stdout, (done.stdout + done.stderr)[-1500:]
    report = json.loads(done.stdout.split("@@")[1])
    assert report["error"] is None, report["error"]
    return report["hrefs"]


def test_dynamic_route_shell_has_no_route_placeholder():
    assert all("{" not in href and "}" not in href for href in _shell_hrefs())
