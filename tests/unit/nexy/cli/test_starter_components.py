"""The theme switch and the current-link mark belong to the project, not the runtime."""

from __future__ import annotations

from pathlib import Path

import pytest

from nexy.modules.cli.init.template_setup import _render_local_template
from nexy.modules.frontend.vite_entry import write_main_file

CSR = [("react", "tsx"), ("preact", "tsx"), ("solid", "tsx"), ("vue", "vue"), ("svelte", "svelte")]


def _scaffold(dest: Path, framework: str, use_csr: bool) -> Path:
    config = {
        "client_framework": framework,
        "FBRouter": True,
        "project_type": "web",
        "orm": "None",
        "useCSR": use_csr,
        "style": "vanilla",
    }
    _render_local_template("web-fbr", dest, config, "demo")
    return dest


@pytest.mark.parametrize(("framework", "ext"), CSR)
class TestClientRouted:
    def test_the_theme_toggle_is_a_switch_component_of_the_project(self, tmp_path, framework, ext):
        _scaffold(tmp_path, framework, True)
        component = tmp_path / "src" / "shared" / "components" / "theme" / f"theme-toggle.{ext}"
        text = component.read_text(encoding="utf-8")
        assert 'role="switch"' in text and "data-theme-toggle" in text

    def test_the_layout_sets_the_theme_before_the_page_paints(self, tmp_path, framework, ext):
        _scaffold(tmp_path, framework, True)
        routes, components = tmp_path / "src" / "routes", tmp_path / "src" / "shared" / "components"
        layout = next(routes.glob("layout.*"))
        holder = components / "theme" / "theme-script.tsx" if ext == "tsx" else layout
        text = holder.read_text(encoding="utf-8")
        assert 'localStorage.setItem(KEY, dark ? "dark" : "light")' in text
        assert "html.dark{background:" in text

    def test_the_layout_uses_it(self, tmp_path, framework, ext):
        _scaffold(tmp_path, framework, True)
        layout = next((tmp_path / "src" / "routes").glob("layout.*"))
        text = layout.read_text(encoding="utf-8")
        if ext == "tsx":
            assert "<Header />" in text and "<Footer />" in text and "<ThemeScript />" in text
        else:
            assert f"theme-toggle.{ext}" in text and "<ThemeToggle" in text

    def test_no_jinja_is_left_in_the_component(self, tmp_path, framework, ext):
        _scaffold(tmp_path, framework, True)
        component = tmp_path / "src" / "shared" / "components" / "theme" / f"theme-toggle.{ext}"
        assert "{%" not in component.read_text(encoding="utf-8")


@pytest.mark.parametrize("framework", ["none", "react", "vue"])
class TestServerRendered:
    def test_no_framework_component_is_shipped_for_the_toggle(self, tmp_path, framework):
        _scaffold(tmp_path, framework, False)
        assert list((tmp_path / "src" / "shared" / "components" / "theme").glob("theme-toggle.*")) == []

    def test_the_header_component_carries_the_switch_and_marks_the_current_page(
        self, tmp_path, framework
    ):
        _scaffold(tmp_path, framework, False)
        header = (tmp_path / "src" / "shared" / "components" / "layout" / "header.nexy").read_text(encoding="utf-8")
        assert 'role="switch"' in header and "data-theme-toggle" in header
        assert "aria-current" in header

    def test_the_layout_sets_the_theme_before_the_page_paints(self, tmp_path, framework):
        _scaffold(tmp_path, framework, False)
        layout = (tmp_path / "src" / "routes" / "layout.nexy").read_text(encoding="utf-8")
        assert layout.index("html.dark{background:") < layout.index("<Vite />")
        assert 'localStorage.setItem(KEY, dark ? "dark" : "light")' in layout


def test_the_generated_entry_imports_styles_before_the_runtime(tmp_path):
    src = tmp_path / "__nexy__" / "src"
    src.mkdir(parents=True)
    write_main_file(src, set())
    main = (src / "main.ts").read_text(encoding="utf-8")
    assert main.index('import "/src/globale.css"') < main.index('import "@nexy/runtime.ts"')


def test_the_generated_entry_can_still_reveal_a_gated_page(tmp_path):
    src = tmp_path / "__nexy__" / "src"
    src.mkdir(parents=True)
    write_main_file(src, set())
    main = (src / "main.ts").read_text(encoding="utf-8")
    assert 'getElementById("nexy-boot")?.remove()' in main


def test_the_generated_entry_has_no_ui_runtime(tmp_path):
    src = tmp_path / "__nexy__" / "src"
    src.mkdir(parents=True)
    write_main_file(src, set())
    main = (src / "main.ts").read_text(encoding="utf-8")
    assert "startUi" not in main and "ui.ts" not in main


def test_the_react_hook_is_installed_before_the_client_runtime(tmp_path):
    src = tmp_path / "__nexy__" / "src"
    src.mkdir(parents=True)
    write_main_file(src, {"react"})
    main = (src / "main.ts").read_text(encoding="utf-8")
    assert main.index('import "virtual:nexy-react-preamble"') < main.index(
        'import "@nexy/runtime.ts"'
    )


def test_the_react_hook_is_no_longer_installed_async(tmp_path):
    src = tmp_path / "__nexy__" / "src"
    src.mkdir(parents=True)
    write_main_file(src, {"react"})
    main = (src / "main.ts").read_text(encoding="utf-8")
    assert "/@react-refresh" not in main
