from __future__ import annotations

from pathlib import Path

import pytest

from nexy.core.config import Config
from nexy.helpers.fs.vfs import VFS
from nexy.modules.builder.lazy import clear_lazy_compiler
from nexy.modules.runtime.importer import install_vfs_importer


@pytest.fixture(autouse=True)
def _clean(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(Config, "PROJECT_ROOT", tmp_path)
    VFS().clear()
    VFS.set_dev_mode(True)
    install_vfs_importer()
    clear_lazy_compiler()
    import sys

    for n in list(sys.modules):
        if n.startswith("__nexy__"):
            del sys.modules[n]
    yield
    clear_lazy_compiler()
    VFS.set_dev_mode(False)
    VFS().clear()


def test_prewarm_index_noop_without_index():
    from nexy.modules.cli.commands.dev import _prewarm_index

    _prewarm_index()


def test_prewarm_index_compiles_index(tmp_path: Path):
    (tmp_path / "src/routes").mkdir(parents=True)
    (tmp_path / "nexyconfig.py").write_text(
        "from nexy.core.models import NexyConfigModel\n\n"
        "class NexyConfig(NexyConfigModel):\n"
        "    useVite: bool = False\n"
    )
    (tmp_path / "src/routes/layout.nexy").write_text(
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n"
    )
    (tmp_path / "src/routes/index.nexy").write_text("---\n---\n<h1>home</h1>\n")
    from nexy.modules.cli.commands.dev import _prewarm_index

    _prewarm_index()
    assert VFS().exists("__nexy__/src/routes/index.py")


def test_prewarm_index_warns_on_failure(tmp_path: Path, monkeypatch):
    (tmp_path / "src/routes").mkdir(parents=True)
    (tmp_path / "src/routes/index.nexy").write_text("---\n---\n<h1>home</h1>\n")
    import importlib

    import nexy.modules.builder.lazy as lazy_mod

    dev_mod = importlib.import_module("nexy.modules.cli.commands.dev")

    def boom(_):
        raise RuntimeError("boom")

    monkeypatch.setattr(lazy_mod, "ensure_route_compiled", boom)
    warnings: list[str] = []
    monkeypatch.setattr(dev_mod, "warning", lambda msg: warnings.append(str(msg)))
    dev_mod._prewarm_index()
    assert warnings


def test_generate_and_compile_prewarms(monkeypatch):
    import importlib
    from dataclasses import dataclass

    dev_mod = importlib.import_module("nexy.modules.cli.commands.dev")

    @dataclass
    class FakeBuildResult:
        errors: list = None

        def __post_init__(self):
            self.errors = self.errors or []

    class FakeFrontend:
        def generate(self):
            return None

    class FakeBuilder:
        def build(self, showlog=False, **kwargs):
            _ = showlog, kwargs
            return FakeBuildResult()

    called = {"prewarm": 0}
    monkeypatch.setattr(dev_mod, "FrontendGenerator", FakeFrontend)
    monkeypatch.setattr(dev_mod, "Builder", FakeBuilder)
    monkeypatch.setattr(dev_mod.ACTION_ENGINE, "refresh_client", lambda: None)
    monkeypatch.setattr(dev_mod, "_await_compile", lambda _b: FakeBuildResult())
    monkeypatch.setattr(
        dev_mod, "_prewarm_index", lambda: called.__setitem__("prewarm", called["prewarm"] + 1)
    )

    class Session:
        vite = None

    cfg_class = type("Cfg", (), {"useVite": False})

    res = dev_mod._generate_and_compile(cfg_class(), 5173, False, Session())
    assert called["prewarm"] == 1
    assert res.errors == []
