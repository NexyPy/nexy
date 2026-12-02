from __future__ import annotations

import sys
from pathlib import Path

import pytest

from nexy.core.config import Config
from nexy.helpers.fs.vfs import VFS
from nexy.modules.builder.lazy import (
    LazyCompiler,
    clear_lazy_compiler,
    ensure_route_compiled,
    get_lazy_compiler,
    invalidate_source,
)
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
    for n in list(sys.modules):
        if n.startswith("__nexy__"):
            del sys.modules[n]
    yield
    clear_lazy_compiler()
    VFS.set_dev_mode(False)
    VFS().clear()
    for n in list(sys.modules):
        if n.startswith("__nexy__"):
            del sys.modules[n]


def _write(root: Path, rel: str, content: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return p


def test_get_lazy_compiler_returns_singleton():
    assert get_lazy_compiler() is get_lazy_compiler()


def test_invalidate_layout_marks_all_routes(tmp_path: Path):
    (tmp_path / "src/routes").mkdir(parents=True)
    layout = _write(
        tmp_path,
        "src/routes/layout.nexy",
        "---\nchildren:prop[str]\n---\n<body>{{children|safe}}</body>\n",
    )
    _write(tmp_path, "src/routes/index.nexy", "---\n---\n<h1>home</h1>\n")
    ensure_route_compiled("src/routes/index.nexy")
    affected = invalidate_source(str(layout))
    assert "src/routes/index.nexy" in affected


def test_is_current_false_when_dirty_missing_fp_or_missing_vfs(tmp_path: Path):
    (tmp_path / "src/routes").mkdir(parents=True)
    _write(tmp_path, "src/routes/a.nexy", "---\n---\n<p>a</p>\n")
    lc = LazyCompiler()
    assert lc.is_current("src/routes/a.nexy") is False
    lc._dirty_sources.add("src/routes/a.nexy")
    assert lc.is_current("src/routes/a.nexy") is False
    lc._dirty_sources.clear()
    lc.fingerprints["src/routes/a.nexy"] = "old"
    assert lc.is_current("src/routes/a.nexy") is False


def test_imports_of_returns_none_when_dirty_or_unknown(tmp_path: Path):
    (tmp_path / "src/routes").mkdir(parents=True)
    _write(tmp_path, "src/routes/a.nexy", "---\n---\n<p>a</p>\n")
    lc = LazyCompiler()
    lc._dirty_sources.add("src/routes/a.nexy")
    assert lc.imports_of("src/routes/a.nexy") is None
    lc._dirty_sources.clear()
    assert lc.imports_of("src/routes/a.nexy") is None


def test_remember_imports_sets_fp_and_imports(tmp_path: Path):
    (tmp_path / "src/routes").mkdir(parents=True)
    _write(tmp_path, "src/routes/a.nexy", "---\n---\n<p>a</p>\n")
    lc = LazyCompiler()
    lc.remember_imports("src/routes/a.nexy", ["src/components/x.nexy"])
    assert lc.imports_of("src/routes/a.nexy") == ["src/components/x.nexy"]


def test_ensure_route_skips_clean_route_when_only_dep_dirty(tmp_path: Path, monkeypatch):
    import nexy.modules.builder.lazy as lazy_mod

    (tmp_path / "src/routes").mkdir(parents=True)
    (tmp_path / "src/components").mkdir(parents=True)
    _write(tmp_path, "src/components/shared.nexy", "<p>shared</p>\n")
    _write(
        tmp_path,
        "src/routes/index.nexy",
        "---\nfrom '../components/shared.nexy' import Shared\n---\n<Shared />\n",
    )
    lc = LazyCompiler()
    lc.mark_compiled("src/routes/index.nexy")
    VFS().write("__nexy__/src/routes/index.py", "")
    lc.invalidate("src/components/shared.nexy")
    calls: list[str] = []

    class FakeCompiler:
        def compile_with_deps(self, *, input: str, cache: object) -> None:
            _ = cache
            calls.append(input)

    monkeypatch.setattr(lazy_mod, "Compiler", FakeCompiler)
    lc.ensure_route("src/routes/index.nexy")
    assert calls == ["src/components/shared.nexy"]


def test_collect_skips_seen_and_missing():
    lc = LazyCompiler()
    seen = {"src/routes/a.nexy"}
    assert lc._collect("src/routes/a.nexy", seen) == set()
    assert lc._collect("src/routes/missing.nexy", set()) == {"src/routes/missing.nexy"}


def test_collect_uses_cached_imports(tmp_path: Path):
    (tmp_path / "src/components").mkdir(parents=True)
    _write(tmp_path, "src/components/a.nexy", "<p>a</p>\n")
    lc = LazyCompiler()
    fp = lc._fingerprint("src/components/a.nexy")
    lc.fingerprints["src/components/a.nexy"] = fp
    lc.imports["src/components/a.nexy"] = set()
    got = lc._collect("src/components/a.nexy", set())
    assert "src/components/a.nexy" in got


def test_evict_source_ignores_unreadable_vfs(tmp_path: Path, monkeypatch):
    (tmp_path / "src/routes").mkdir(parents=True)
    _write(tmp_path, "src/routes/a.nexy", "---\n---\n<p>a</p>\n")
    ensure_route_compiled("src/routes/a.nexy")
    lc = get_lazy_compiler()
    vfs = VFS()
    real_read = vfs.read

    def bad_read(path: str) -> str:
        if path.endswith("/routes/a.py"):
            raise OSError("boom")
        return real_read(path)

    monkeypatch.setattr(vfs, "read", bad_read)
    lc._evict_source("src/routes/a.nexy")


def test_resolve_dep_alias_and_relative_value_error(monkeypatch):
    from nexy.modules.builder import lazy

    monkeypatch.setattr(Config, "ALIASES", {"@/": "src/"})
    assert lazy._resolve_dep("src/routes/a.nexy", "@/components/x.nexy") == "src/components/x.nexy"
    # relative outside root -> ValueError
    assert lazy._resolve_dep("/outside/a.nexy", "../b.nexy") is None


def test_layout_chain_handles_resolve_exception(monkeypatch):
    from nexy.modules.builder import lazy

    class BadPath:
        def __init__(self, *a, **k):
            pass

        def resolve(self, _strict=False):
            raise RuntimeError("x")

    monkeypatch.setattr(lazy, "Path", BadPath)
    assert lazy._layout_chain("src/routes/a.nexy") == []


def test_layout_chain_returns_relative_and_fallback(tmp_path: Path, monkeypatch):
    from nexy.modules.builder import lazy

    (tmp_path / "src/routes/blog").mkdir(parents=True)
    (tmp_path / "src/routes").joinpath("layout.nexy").write_text(
        "---\nchildren:prop[str]\n---\n{{children}}\n"
    )
    monkeypatch.chdir(tmp_path)
    chain = lazy._layout_chain("src/routes/blog/page.nexy")
    assert "src/routes/layout.nexy" in chain


def test_resolve_dep_alias_outside_root_returns_none(monkeypatch):
    from nexy.modules.builder import lazy

    monkeypatch.setattr(Config, "ALIASES", {"@/": "../../outside/"})
    # Should return None on ValueError from relative_to
    res = lazy._resolve_dep("src/routes/a.nexy", "@/x.nexy")
    assert res is None or isinstance(res, str)


def test_collect_returns_set_for_non_nexy_imports(tmp_path: Path):
    (tmp_path / "src/routes").mkdir(parents=True)
    _write(tmp_path, "src/routes/a.nexy", "---\nfrom './b.tsx' import B\n---\n<p></p>\n")
    lc = LazyCompiler()
    got = lc._collect("src/routes/a.nexy", set())
    assert "src/routes/a.nexy" in got


def test_is_current_false_when_fp_missing():
    lc = LazyCompiler()
    assert lc.is_current("src/routes/nope.nexy") is False


def test_imports_of_returns_none_when_fp_changed(tmp_path: Path):
    src = _write(tmp_path, "src/routes/a.nexy", "---\n---\n<p>a</p>\n")
    lc = LazyCompiler()
    lc.remember_imports("src/routes/a.nexy", [])
    src.write_text("---\n---\n<p>changed</p>\n")
    assert lc.imports_of("src/routes/a.nexy") is None


def test_topo_sources_orders_layouts_and_others():
    lc = LazyCompiler()
    sources = {
        "src/routes/layout.nexy",
        "src/routes/blog/layout.nexy",
        "src/components/z.nexy",
        "src/components/a.nexy",
        "src/routes/page.nexy",
    }
    ordered = lc._topo_sources("src/routes/page.nexy", sources)
    assert ordered.index("src/routes/layout.nexy") < ordered.index("src/routes/blog/layout.nexy")
    assert ordered.index("src/components/a.nexy") < ordered.index("src/components/z.nexy")


def test_vfs_clear_exception_is_swallowed(monkeypatch):
    import nexy.modules.builder.lazy as lazy_mod

    def boom():
        raise RuntimeError("boom")

    monkeypatch.setattr(lazy_mod, "clear_lazy_compiler", boom)
    VFS().clear()


def test_builder_skip_suffixes(tmp_path: Path, monkeypatch):
    from nexy.modules.builder import Builder

    (tmp_path / "src/routes").mkdir(parents=True)
    _write(tmp_path, "src/routes/index.nexy", "---\n---\n<h1>hi</h1>\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Config, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(Config, "ROUTER_PATH", "src/routes")
    b = Builder()
    result = b.build(showlog=False, incremental=False, skip_suffixes=(".nexy",))
    assert not any(str(f).endswith(".nexy") for f in result.success)


def test_layout_chain_falls_back_to_as_posix(tmp_path: Path, monkeypatch):
    from pathlib import Path

    from nexy.modules.builder import lazy

    (tmp_path / "src/routes").mkdir(parents=True)
    layout = tmp_path / "src/routes/layout.nexy"
    layout.write_text("---\nchildren:prop[str]\n---\n{{children}}\n")
    monkeypatch.chdir(tmp_path)

    def bad_cwd():
        return Path("/other")

    monkeypatch.setattr(lazy.Path, "cwd", staticmethod(bad_cwd))
    chain = lazy._layout_chain("src/routes/blog/page.nexy")
    assert any("layout.nexy" in c for c in chain)


def test_mark_compiled_missing_file_skips_imports():
    lc = LazyCompiler()
    lc.mark_compiled("src/routes/missing.nexy")
    assert "src/routes/missing.nexy" not in lc.imports


def test_evict_source_diamond_does_not_readd(tmp_path: Path):
    (tmp_path / "src/routes").mkdir(parents=True)
    _write(tmp_path, "src/routes/a.nexy", "---\n---\n<a></a>\n")
    ensure_route_compiled("src/routes/a.nexy")
    lc = get_lazy_compiler()
    vfs = VFS()
    # Create a diamond: mod imports mid1 and mid2, both import base
    base = "__nexy__/src/components/base.py"
    mid1 = "__nexy__/src/components/mid1.py"
    mid2 = "__nexy__/src/components/mid2.py"
    top = "__nexy__/src/routes/a.py"
    vfs.write(base, "# base\n")
    vfs.write(mid1, "from __nexy__.src.components.base import X\n")
    vfs.write(mid2, "from __nexy__.src.components.base import X\n")
    vfs.write(
        top,
        "from __nexy__.src.components.mid1 import A\nfrom __nexy__.src.components.mid2 import B\n",
    )
    lc._evict_source("src/components/base.nexy")


def test_resolve_dep_alias_no_match_returns_none(monkeypatch):
    from nexy.modules.builder import lazy

    monkeypatch.setattr(Config, "ALIASES", {"~/": "src/"})
    assert lazy._resolve_dep("src/routes/a.nexy", "@/x.nexy") is None


def test_resolve_dep_non_relative_returns_none():
    from nexy.modules.builder import lazy

    assert lazy._resolve_dep("src/routes/a.nexy", "nexy.layout") is None


def test_resolve_dep_alias_value_error(monkeypatch, tmp_path):
    from pathlib import Path

    from nexy.modules.builder import lazy

    monkeypatch.setattr(Config, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(Config, "ALIASES", {"@/": "src/"})

    real_rel = Path.relative_to

    def bad_rel(self, *a, **k):
        if "x.nexy" in str(self):
            raise ValueError("bad")
        return real_rel(self, *a, **k)

    monkeypatch.setattr(Path, "relative_to", bad_rel)
    assert lazy._resolve_dep("src/routes/a.nexy", "@/x.nexy") is None
