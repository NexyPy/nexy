"""A layout change reloads the page, so the head cannot stay stale.

The partial HMR path only swaps document.body. That is fine for a page fragment, but a layout also
owns the head. CSS changes are handled by Vite's own client and do not go through this path.
The test watches the page's load counter: a body swap leaves it at 1, a full reload raises it to 2.
"""

from __future__ import annotations

import shutil
import subprocess  # nosec B404
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import pytest
from playwright.sync_api import Page

from nexy.helpers.server.server import Server
from tests.e2e.conftest import MIXED_FIXTURE_DIR, _free_port, _install_node_modules, _wait_for_port

NX = "import sys; from nexy.modules.cli import CLI; sys.argv[0] = 'nx'; CLI()"
LAYOUT_MARKER = '<p id="layout-marker">layout v0</p>'
_COUNT_LOADS = """
(() => {
  const count = Number(sessionStorage.getItem('nexyLoadCount') || 0) + 1;
  sessionStorage.setItem('nexyLoadCount', String(count));
  window.__nexyLoadCount = count;
})();
"""


class HmrApp(NamedTuple):
    """The dev server URL and the project the watcher observes."""

    url: str
    project: Path


@pytest.fixture(scope="module")
def hmr_app(tmp_path_factory: pytest.TempPathFactory) -> Iterator[HmrApp]:
    project = tmp_path_factory.mktemp("hmr_head") / "app"
    shutil.copytree(MIXED_FIXTURE_DIR, project)
    layout = project / "src" / "routes" / "layout.nexy"
    layout.write_text(
        layout.read_text(encoding="utf-8").replace("<body>", f"<body>{LAYOUT_MARKER}"),
        encoding="utf-8",
    )
    _install_node_modules(project)
    port = _free_port()
    server = subprocess.Popen(  # nosec B603 - sys.executable with a fixed launcher
        [sys.executable, "-c", NX, "dev", "--port", str(port)],
        cwd=project,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        assert _wait_for_port(port), "nx dev did not listen"
        yield HmrApp(f"http://127.0.0.1:{port}", project)
    finally:
        Server.stop_process(server)


def _open(page: Page, url: str) -> None:
    page.add_init_script(_COUNT_LOADS)
    page.goto(url)
    page.wait_for_function("t => document.body.innerText.includes(t)", arg="layout v0")
    page.wait_for_load_state("networkidle")


def _assert_reloaded(page: Page) -> None:
    page.wait_for_function("() => window.__nexyLoadCount >= 2", timeout=15000)
    assert page.evaluate("() => window.__nexyLoadCount") >= 2


@pytest.mark.e2e
def test_a_layout_change_reloads_the_page(page: Page, hmr_app: HmrApp) -> None:
    _open(page, hmr_app.url)
    layout = hmr_app.project / "src" / "routes" / "layout.nexy"
    layout.write_text(
        layout.read_text(encoding="utf-8").replace("layout v0", "layout v1"), encoding="utf-8"
    )
    _assert_reloaded(page)
