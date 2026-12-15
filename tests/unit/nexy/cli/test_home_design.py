"""The home page of a new project: one design for every framework and style, nothing unstyled."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

from nexy.modules.cli.init.template_setup import _render_local_template
from nexy.vite import _BOOT_GATE, _development_tags

FRAMEWORKS = [("none", False), ("react", False), ("react", True), ("vue", True), ("svelte", True)]
ROUTE_EXT = {"none": "nexy", "react": "tsx", "vue": "vue", "svelte": "svelte"}


def _scaffold(dest: Path, framework: str, use_csr: bool, style: str = "tailwind") -> Path:
    config = {
        "client_framework": framework,
        "FBRouter": True,
        "project_type": "web",
        "orm": "None",
        "useCSR": use_csr,
        "style": style,
    }
    _render_local_template("web-fbr", dest, config, "demo")
    return dest


# The `nx-*` starter ships in plain CSS; Tailwind and UnoCSS get the utility starter.
LEGACY_STYLE = "vanilla"


def _home(dest: Path, framework: str, use_csr: bool) -> str:
    ext = ROUTE_EXT[framework] if use_csr or framework == "none" else "nexy"
    return (dest / "src" / "routes" / f"index.{ext}").read_text(encoding="utf-8")


@pytest.mark.parametrize(("framework", "use_csr"), FRAMEWORKS)
class TestHome:
    def test_the_hero_says_what_nexy_is(self, tmp_path, framework, use_csr):
        _scaffold(tmp_path, framework, use_csr, LEGACY_STYLE)
        assert "The Python framework for the whole web app." in _home(tmp_path, framework, use_csr)

    def test_the_page_sells_it_does_not_teach_how_to_install(self, tmp_path, framework, use_csr):
        _scaffold(tmp_path, framework, use_csr, LEGACY_STYLE)
        home = _home(tmp_path, framework, use_csr)
        assert "nx new" not in home and "nx build" not in home and "nx dev" not in home

    def test_the_page_names_what_the_product_gives(self, tmp_path, framework, use_csr):
        _scaffold(tmp_path, framework, use_csr, LEGACY_STYLE)
        home = _home(tmp_path, framework, use_csr)
        assert "Less glue, more product." in home and "Ready for production" in home

    def test_each_benefit_has_an_icon(self, tmp_path, framework, use_csr):
        _scaffold(tmp_path, framework, use_csr, LEGACY_STYLE)
        home = _home(tmp_path, framework, use_csr)
        assert all(f"nx-icon-{name}" in home for name in ("server", "frontend", "bolt", "shield"))

    def test_both_illustrations_ship_with_the_project(self, tmp_path, framework, use_csr):
        _scaffold(tmp_path, framework, use_csr, LEGACY_STYLE)
        home = _home(tmp_path, framework, use_csr)
        public = tmp_path / "public"
        for name in ("hero-light.svg", "hero-dark.svg"):
            assert name in home and (public / name).is_file()

    def test_no_utility_class_is_needed_to_look_right(self, tmp_path, framework, use_csr):
        _scaffold(tmp_path, framework, use_csr, LEGACY_STYLE)
        home = _home(tmp_path, framework, use_csr)
        assert "text-foreground-second" not in home and "max-w-5xl" not in home
        assert "style=" not in home

    def test_the_page_is_not_dark_before_the_theme_is_known(self, tmp_path, framework, use_csr):
        _scaffold(tmp_path, framework, use_csr, LEGACY_STYLE)
        layout = next((tmp_path / "src" / "routes").glob("layout.*"))
        assert 'class="dark"' not in layout.read_text(encoding="utf-8")

    def test_the_layout_loads_the_fonts_the_design_uses(self, tmp_path, framework, use_csr):
        _scaffold(tmp_path, framework, use_csr, LEGACY_STYLE)
        layout = next((tmp_path / "src" / "routes").glob("layout.*"))
        assert "Bricolage+Grotesque" in layout.read_text(encoding="utf-8")


@pytest.mark.parametrize("style", ["vanilla", "other"])
class TestStylesheet:
    def test_every_style_gets_the_same_starter_classes(self, tmp_path, style):
        _scaffold(tmp_path, "react", True, style)
        css = (tmp_path / "src" / "globale.css").read_text(encoding="utf-8")
        names = (".nx-hero", ".nx-bento", ".nx-icon", ".nx-switch", ".btn-primary")
        assert all(name in css for name in names)

    def test_changing_page_feels_like_changing_a_tab(self, tmp_path, style):
        _scaffold(tmp_path, "react", True, style)
        css = (tmp_path / "src" / "globale.css").read_text(encoding="utf-8")
        assert "@view-transition" in css and "::view-transition-new(root)" in css

    def test_buttons_have_no_shadow(self, tmp_path, style):
        _scaffold(tmp_path, "react", True, style)
        css = (tmp_path / "src" / "globale.css").read_text(encoding="utf-8")
        buttons = css[css.index(".btn-primary,") : css.index(".nx-hero-wrap {")]
        assert "box-shadow" not in buttons

    def test_the_page_is_not_black_in_the_dark(self, tmp_path, style):
        _scaffold(tmp_path, "react", True, style)
        css = (tmp_path / "src" / "globale.css").read_text(encoding="utf-8")
        assert "#0e0e10" in css and "#000000" not in css.lower()

    def test_the_dark_theme_is_a_class_on_the_page(self, tmp_path, style):
        _scaffold(tmp_path, "react", True, style)
        css = (tmp_path / "src" / "globale.css").read_text(encoding="utf-8")
        assert ".dark {" in css and ":root.dark .nx-switch-thumb" in css

    def test_on_a_phone_no_dot_ends_a_line_of_the_strip(self, tmp_path, style):
        _scaffold(tmp_path, "react", True, style)
        css = (tmp_path / "src" / "globale.css").read_text(encoding="utf-8")
        assert "@media (max-width: 40rem) {\n    .nx-sep-dot {\n      display: none;" in css

    def test_the_pattern_of_the_band_never_runs_under_its_text(self, tmp_path, style):
        _scaffold(tmp_path, "react", True, style)
        css = (tmp_path / "src" / "globale.css").read_text(encoding="utf-8")
        assert "@media (max-width: 60rem) {\n    .nx-band::before {\n      display: none;" in css

    def test_motion_is_switched_off_for_people_who_ask(self, tmp_path, style):
        _scaffold(tmp_path, "react", True, style)
        css = (tmp_path / "src" / "globale.css").read_text(encoding="utf-8")
        assert "prefers-reduced-motion: no-preference" in css


class TestSwitch:
    @pytest.mark.parametrize(("framework", "use_csr"), FRAMEWORKS)
    def test_it_is_an_accessible_switch(self, tmp_path, framework, use_csr):
        _scaffold(tmp_path, framework, use_csr)
        components = tmp_path / "src" / "shared" / "components"
        toggles = [*components.rglob("theme-toggle.*"), *components.rglob("ThemeToggle.*")]
        holder = toggles[0] if toggles else components / "layout" / "header.nexy"
        text = holder.read_text(encoding="utf-8")
        assert 'role="switch"' in text and "aria-checked" in text and "aria-label" in text


class TestNoFlashOfUnstyledPage:
    def test_the_fallback_gate_hides_the_page(self):
        assert "visibility:hidden" in _BOOT_GATE

    def test_the_fallback_gate_always_has_a_way_out(self):
        assert "setTimeout" in _BOOT_GATE

    @staticmethod
    def _project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        monkeypatch.chdir(tmp_path)
        (tmp_path / "src").mkdir(exist_ok=True)
        (tmp_path / "src" / "globale.css").write_text("body{}", encoding="utf-8")
        return tmp_path

    def test_development_links_the_stylesheet_before_the_scripts(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._project(tmp_path, monkeypatch)

        tags = _development_tags()

        assert tags.index('rel="stylesheet"') < tags.index("/@vite/client")

    def test_the_link_asks_vite_for_css_and_not_a_module(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._project(tmp_path, monkeypatch)

        tags = _development_tags()

        assert 'href="/src/globale.css?direct"' in tags

    def test_a_render_blocking_link_replaces_the_script_gate(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._project(tmp_path, monkeypatch)

        tags = _development_tags()

        assert "visibility:hidden" not in tags

    def test_unocss_keeps_the_gate_until_its_virtual_stylesheet_is_in(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        (project / "uno.config.ts").write_text("export default {}", encoding="utf-8")

        tags = _development_tags()

        assert "visibility:hidden" in tags

    def test_a_project_without_a_stylesheet_gets_no_link(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)

        tags = _development_tags()

        assert "stylesheet" not in tags


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_the_script_of_the_head_is_valid_javascript():
    from nexy.modules.cli.constants import TEMPLATES_DIR

    script = TEMPLATES_DIR / "_partials" / "theme_script.js"
    done = subprocess.run(["node", "--check", str(script)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


HEX = re.compile(r"#([0-9a-fA-F]{6})")


def _is_grey(code: str) -> bool:
    red, green, blue = (int(code[i : i + 2], 16) for i in (0, 2, 4))
    return max(red, green, blue) - min(red, green, blue) <= 12


class TestBlackAndWhite:
    """Nexy's look is black and white: no hue in the stylesheet, the images or the toolbar."""

    @pytest.mark.parametrize("style", ["tailwind", "unocss", "vanilla"])
    def test_the_stylesheet_has_no_colour_besides_the_accents(self, tmp_path, style):
        _scaffold(tmp_path, "react", True, style)
        css = (tmp_path / "src" / "globale.css").read_text(encoding="utf-8")
        colours = ("--accent:", "--signal:")
        css = " ".join(line for line in css.splitlines() if not any(c in line for c in colours))
        assert [code for code in HEX.findall(css) if not _is_grey(code)] == []

    def test_the_images_are_grey(self, tmp_path):
        _scaffold(tmp_path, "none", False)
        colours = []
        for image in (tmp_path / "public").glob("*.svg"):
            colours += HEX.findall(image.read_text(encoding="utf-8"))
        assert colours and [code for code in colours if not _is_grey(code)] == []

    def test_the_dev_toolbar_is_grey_apart_from_its_signals(self):
        from nexy.helpers.server import devtools

        css = (Path(devtools.__file__).parent / "toolbar.css").read_text(encoding="utf-8")
        signals = ("--bad", "--warn", "--good", "#ff7b7b", "#ffb3b3", "#4a2121", "#c62828")
        lines = [line for line in css.splitlines() if not any(mark in line for mark in signals)]
        assert [code for code in HEX.findall(" ".join(lines)) if not _is_grey(code)] == []
