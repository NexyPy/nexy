from __future__ import annotations

from pathlib import Path

import pytest

from nexy.core.config import Config
from nexy.helpers.fs.vfs import VFS
from nexy.modules.compiler import Compiler
from nexy.modules.compiler.dependencies import compile_dependencies
from nexy.modules.runtime.importer import install_vfs_importer


@pytest.fixture(autouse=True)
def _clean(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(Config, "PROJECT_ROOT", tmp_path)
    VFS().clear()
    VFS.set_dev_mode(True)
    install_vfs_importer()
    from nexy.modules.builder.lazy import clear_lazy_compiler

    clear_lazy_compiler()
    import sys

    for n in list(sys.modules):
        if n.startswith("__nexy__"):
            del sys.modules[n]
    yield
    clear_lazy_compiler()
    VFS.set_dev_mode(False)
    VFS().clear()


def _write(root: Path, rel: str, content: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return p


def test_compile_with_deps_marks_cache(tmp_path: Path):
    _write(tmp_path, "src/components/a.nexy", "<p>a</p>\n")
    _write(
        tmp_path, "src/routes/index.nexy", "---\nfrom '../components/a.nexy' import A\n---\n<A />\n"
    )
    from nexy.modules.builder.lazy import get_lazy_compiler

    cache = get_lazy_compiler()
    Compiler().compile_with_deps("src/routes/index.nexy", cache=cache)
    assert cache.is_current("src/routes/index.nexy")
    assert cache.is_current("src/components/a.nexy")


class HitCache:
    def __init__(self, source: str, imports: list[str]):
        self._source = source
        self._imports = imports

    def is_current(self, source: str) -> bool:
        return source == self._source

    def imports_of(self, source: str):
        if source == self._source:
            return list(self._imports)
        return None

    def remember_imports(self, source: str, imports: list[str]) -> None:
        pass


def test_compile_dependencies_cache_hit_skips_read(tmp_path: Path):
    _write(tmp_path, "src/routes/a.nexy", "---\n---\n<p>a</p>\n")
    cache = HitCache("src/routes/a.nexy", [])
    calls: list[str] = []
    compile_dependencies("src/routes/a.nexy", calls.append, cache=cache)
    assert calls == []


def test_compile_dependencies_skips_compile_when_cache_becomes_current(tmp_path: Path, monkeypatch):
    _write(tmp_path, "src/components/a.nexy", "<p>a</p>\n")
    _write(
        tmp_path, "src/routes/index.nexy", "---\nfrom '../components/a.nexy' import A\n---\n<A />\n"
    )

    from nexy.modules.builder.lazy import get_lazy_compiler

    cache = get_lazy_compiler()
    calls: list[str] = []
    seen_checks: dict[str, int] = {}
    real_is_current = cache.is_current

    def fake_is_current(source: str) -> bool:
        seen_checks[source] = seen_checks.get(source, 0) + 1
        # First check: not current (enter compile). After recursion/checks: current.
        if source.endswith("a.nexy") and seen_checks[source] > 1:
            return True
        return real_is_current(source)

    monkeypatch.setattr(cache, "is_current", fake_is_current)
    compile_dependencies("src/routes/index.nexy", calls.append, cache=cache)
    assert not any(c.endswith("a.nexy") for c in calls)
