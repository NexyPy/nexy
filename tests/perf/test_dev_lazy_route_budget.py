"""A dev route compiles on first use and costs nothing on second use (#735)."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from nexy.core.config import Config
from nexy.helpers.fs.vfs import VFS
from nexy.modules.builder.lazy import clear_lazy_compiler
from nexy.modules.runtime.importer import install_vfs_importer

COLD_BUDGET_SECONDS = 0.5
WARM_BUDGET_SECONDS = 0.05


def _project(root: Path) -> None:
    (root / "src/routes").mkdir(parents=True)
    (root / "src/components").mkdir(parents=True)
    (root / "nexyconfig.py").write_text(
        "from nexy.core.models import NexyConfigModel\n\n\n"
        "class NexyConfig(NexyConfigModel):\n    useVite: bool = False\n",
        encoding="utf-8",
    )
    (root / "src/routes/layout.nexy").write_text(
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n", encoding="utf-8"
    )
    (root / "src/components/shared.nexy").write_text("<p>shared</p>\n", encoding="utf-8")
    (root / "src/routes/about.nexy").write_text(
        "---\nfrom '../components/shared.nexy' import Shared\n---\n<main><Shared />about</main>\n",
        encoding="utf-8",
    )


def _clean() -> None:
    VFS().clear()
    VFS.set_dev_mode(True)
    install_vfs_importer()
    clear_lazy_compiler()
    for name in list(sys.modules):
        if name.startswith("__nexy__"):
            del sys.modules[name]


def test_dev_lazy_route_cold_and_warm_budgets(tmp_path, monkeypatch):
    import time

    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(Config, "PROJECT_ROOT", tmp_path)
    _project(tmp_path)
    _clean()
    try:
        from nexy.modules.routers.fbrouter import FBRouter

        app = FastAPI()
        FBRouter(router=app.router).register_on(app)
        client = TestClient(app)

        started = time.perf_counter()
        first = client.get("/about")
        cold = time.perf_counter() - started
        assert first.status_code == 200
        assert cold < COLD_BUDGET_SECONDS

        started = time.perf_counter()
        second = client.get("/about")
        warm = time.perf_counter() - started
        assert second.status_code == 200
        assert warm < WARM_BUDGET_SECONDS
    finally:
        VFS.set_dev_mode(False)
        VFS().clear()
        clear_lazy_compiler()
        for name in list(sys.modules):
            if name.startswith("__nexy__"):
                del sys.modules[name]
