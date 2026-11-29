import json
from pathlib import Path

import pytest

from nexy.vite import Vite


@pytest.fixture
def vite_project(nexy_project, tmp_path: Path) -> Path:
    nexy_project("useVite = True")
    (tmp_path / "vite.config.ts").write_text("", encoding="utf-8")
    (tmp_path / "src").mkdir(exist_ok=True)
    (tmp_path / "src" / "globale.css").write_text("body{}", encoding="utf-8")
    return tmp_path


def _write_manifest(project: Path, payload: dict) -> None:
    manifest = project / "__nexy__" / "client" / ".vite" / "manifest.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(payload), encoding="utf-8")


def test_dev_without_vite_config_serves_the_reload_channel(nexy_project) -> None:
    """No vite.config.ts: pages still get the reload WebSocket, not the Vite client."""
    nexy_project("useVite = True")
    markup = Vite()
    assert "_nexy/hmr" in markup
    assert "/@vite/client" not in markup


def test_the_reload_socket_carries_the_prefix(nexy_project) -> None:
    nexy_project('useVite = True\nuseBasePath = "/app"')

    assert "/app/_nexy/hmr" in Vite()


def test_dev_with_vite_disabled_serves_the_reload_channel(nexy_project, tmp_path: Path) -> None:
    """Vite off: the project still gets live reload for every kind of file."""
    nexy_project("useVite = False")
    (tmp_path / "vite.config.ts").write_text("", encoding="utf-8")
    markup = Vite()
    assert "_nexy/hmr" in markup
    assert "/@vite/client" not in markup


@pytest.mark.usefixtures("vite_project")
def test_dev_mode_serves_hmr_script() -> None:
    assert "/@vite/client" in Vite()


@pytest.mark.usefixtures("vite_project")
def test_dev_mode_links_the_project_stylesheet() -> None:
    assert '<link rel="stylesheet" href="/src/globale.css?direct" />' in Vite()


@pytest.mark.usefixtures("vite_project")
def test_dev_mode_links_the_stylesheet_before_the_scripts() -> None:
    markup = Vite()
    assert markup.index("<link") < markup.index("<script")


@pytest.mark.usefixtures("vite_project")
def test_dev_mode_does_not_hide_the_page() -> None:
    assert "visibility:hidden" not in Vite()


def test_dev_mode_keeps_the_gate_when_unocss_is_used(vite_project: Path) -> None:
    (vite_project / "uno.config.ts").write_text("", encoding="utf-8")
    assert "nexy-boot" in Vite()


def test_prod_mode_requires_manifest(vite_project: Path) -> None:
    (vite_project / "__nexy__" / "nexy.prod").parent.mkdir()
    (vite_project / "__nexy__" / "nexy.prod").write_text("", encoding="utf-8")
    assert Vite() == ""


def test_prod_mode_without_entry_returns_empty(vite_project: Path) -> None:
    (vite_project / "__nexy__" / "nexy.prod").parent.mkdir()
    (vite_project / "__nexy__" / "nexy.prod").write_text("", encoding="utf-8")
    _write_manifest(vite_project, {"other": {"file": "x.js"}})
    assert Vite() == ""


def test_prod_mode_links_built_client(vite_project: Path) -> None:
    client = vite_project / "__nexy__" / "client"
    (client / "assets").mkdir(parents=True)
    (client / "assets" / "main.js").write_text("", encoding="utf-8")
    (client / "assets" / "main.css").write_text("", encoding="utf-8")
    (vite_project / "__nexy__" / "nexy.prod").write_text("", encoding="utf-8")
    _write_manifest(
        vite_project,
        {"__nexy__/main.ts": {"file": "assets/main.js", "css": ["assets/main.css"]}},
    )
    markup = Vite()
    assert 'src="/assets/main.js"' in markup
    assert 'href="/assets/main.css"' in markup


def test_prod_mode_links_built_client_under_the_prefix(nexy_project, tmp_path: Path) -> None:
    nexy_project('useVite = True\nuseBasePath = "/app"')
    (tmp_path / "vite.config.ts").write_text("", encoding="utf-8")
    client = tmp_path / "__nexy__" / "client" / "assets"
    client.mkdir(parents=True)
    (client / "main.js").write_text("", encoding="utf-8")
    (client / "main.css").write_text("", encoding="utf-8")
    (tmp_path / "__nexy__" / "nexy.prod").write_text("", encoding="utf-8")
    _write_manifest(
        tmp_path,
        {"__nexy__/main.ts": {"file": "assets/main.js", "css": ["assets/main.css"]}},
    )

    markup = Vite()

    assert 'src="/app/assets/main.js"' in markup and 'href="/app/assets/main.css"' in markup


def test_prod_mode_inlines_built_client(
    vite_project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = vite_project / "__nexy__" / "client"
    (client / "assets").mkdir(parents=True)
    (client / "assets" / "main.js").write_text("console.log(1)", encoding="utf-8")
    (client / "assets" / "main.css").write_text("body{}", encoding="utf-8")
    (vite_project / "__nexy__" / "nexy.prod").write_text("", encoding="utf-8")
    monkeypatch.setenv("NEXY_INLINE_CLIENT", "1")
    _write_manifest(
        vite_project,
        {"__nexy__/main.ts": {"file": "assets/main.js", "css": ["assets/main.css"]}},
    )
    markup = Vite()
    assert "<style>body{}</style>" in markup
    assert "console.log(1)" in markup


def test_prod_mode_malformed_manifest_returns_empty(vite_project: Path) -> None:
    client = vite_project / "__nexy__" / "client"
    (client / ".vite").mkdir(parents=True)
    (client / ".vite" / "manifest.json").write_text("{not json", encoding="utf-8")
    (vite_project / "__nexy__" / "nexy.prod").write_text("", encoding="utf-8")
    assert Vite() == ""


def test_prod_mode_without_vite_serves_nothing(nexy_project, tmp_path: Path) -> None:
    """Prod without Vite: no client bundle and no dev reload channel."""
    nexy_project("useVite = False")
    (tmp_path / "__nexy__" / "nexy.prod").parent.mkdir()
    (tmp_path / "__nexy__" / "nexy.prod").write_text("", encoding="utf-8")
    assert Vite() == ""
