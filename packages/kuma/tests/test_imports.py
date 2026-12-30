"""Tests for string-path imports in Kuma."""

from __future__ import annotations

from pathlib import Path

import pytest
from kuma import TransformError, transform
from kuma.assets import import_asset


def test_python_import_is_unchanged() -> None:
    source = "import json\nfrom pathlib import Path\nfrom components.hero import Hero"
    assert transform(source, root="/project") == source


def test_import_json_string_path_loads_data() -> None:
    result = transform('import "data.json" as data', root="/project")
    assert result == (
        "from kuma.assets import import_asset as _kuma_import; "
        "data = _kuma_import('/data.json', 'default', '/project')"
    )
    compile(result, "<test>", "exec")


def test_transformed_json_import_executes(tmp_path: Path) -> None:
    (tmp_path / "data.json").write_text('{"name": "Ada"}', encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(transform('import "data.json" as data', root=tmp_path), namespace)
    assert namespace["data"] == {"name": "Ada"}


def test_import_css_and_image_return_project_paths() -> None:
    assert import_asset("/src/app.css", "default", "/project") == "/src/app.css"
    assert import_asset("/src/logo.svg", "default", "/project") == "/src/logo.svg"


def test_import_tsx_returns_client_component_proxy() -> None:
    component = import_asset("/src/components/herosection.tsx", "Herosection", "/project")
    markup = component(title="Hi")
    assert 'data-nexy-fw="react"' in markup
    assert 'data-nexy-path="/src/components/herosection.tsx"' in markup
    assert 'data-nexy-symbol="Herosection"' in markup
    assert 'data-nexy-props="{&quot;title&quot;: &quot;Hi&quot;}"' in markup


def test_from_json_import_binds_field(tmp_path: Path) -> None:
    (tmp_path / "data.json").write_text('{"items": [1, 2]}', encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(transform('from "data.json" import items', root=tmp_path), namespace)
    assert namespace["items"] == [1, 2]


def test_from_tsx_import_renders_in_jsx() -> None:
    source = 'from "@components/herosection.tsx" import Herosection\nx = <Herosection title="Hi" />'
    namespace: dict[str, object] = {}
    exec(
        transform(
            source,
            "src/pages/home.py",
            root="/project",
            aliases={"@components/": "src/components/"},
        ),
        namespace,
    )
    assert 'data-nexy-symbol="Herosection"' in namespace["x"]


def test_from_py_import_uses_python_module(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "utils_from.py").write_text("VALUE = 42\n", encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(transform('from "utils_from.py" import VALUE', root=tmp_path), namespace)
    assert namespace["VALUE"] == 42


def test_import_py_string_path_uses_python_module(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "utils_as.py").write_text("VALUE = 7\n", encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(transform('import "utils_as.py" as utils', root=tmp_path), namespace)
    assert namespace["utils"].VALUE == 7


def test_import_py_without_alias_imports_module(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "utils_plain.py").write_text("VALUE = 9\n", encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(transform('import "utils_plain.py"', root=tmp_path), namespace)
    assert namespace["utils_plain"].VALUE == 9


def test_absolute_and_relative_paths_resolve_from_root_and_file(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "data.json").write_text('{"a": 1}', encoding="utf-8")
    (tmp_path / "src" / "local.json").write_text('{"b": 2}', encoding="utf-8")
    source = 'import "/src/data.json" as root_data\nimport "../local.json" as local_data'
    namespace: dict[str, object] = {}
    exec(transform(source, "src/pages/home.py", root=tmp_path), namespace)
    assert namespace["root_data"] == {"a": 1}
    assert namespace["local_data"] == {"b": 2}


def test_alias_with_bare_at_resolves_from_config(tmp_path: Path) -> None:
    (tmp_path / "src" / "data.json").parent.mkdir()
    (tmp_path / "src" / "data.json").write_text('{"a": 1}', encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(
        transform(
            'import "@/data.json" as data',
            root=tmp_path,
            aliases={"@": "src"},
        ),
        namespace,
    )
    assert namespace["data"] == {"a": 1}


def test_unconfigured_alias_is_refused() -> None:
    with pytest.raises(TransformError, match="alias"):
        transform('import "@unknown/data.json" as data', root="/project")


def test_path_traversal_outside_root_is_refused(tmp_path: Path) -> None:
    with pytest.raises(TransformError, match="outside"):
        transform(
            'import "../../../secret.json" as data',
            "src/pages/home.py",
            root=tmp_path,
        )


def test_multiline_from_import_preserves_line_count() -> None:
    source = 'from "ui.tsx" import (\n    Button,\n    Card,\n)'
    result = transform(source, root="/project")
    assert result.count("\n") == source.count("\n")
    namespace: dict[str, object] = {}
    exec(result, namespace)
    assert 'data-nexy-symbol="Button"' in namespace["Button"]()
    assert 'data-nexy-symbol="Card"' in namespace["Card"]()


def test_import_asset_refuses_parent_traversal(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="outside the project root"):
        import_asset("/../secret.json", "default", str(tmp_path))


def test_import_asset_refuses_symlink_escape(tmp_path: Path) -> None:
    outside = tmp_path.parent / "kuma_asset_secret.json"
    outside.write_text('{"secret": true}', encoding="utf-8")
    (tmp_path / "link.json").symlink_to(outside)
    try:
        with pytest.raises(ValueError, match="outside the project root"):
            import_asset("/link.json", "default", str(tmp_path))
    finally:
        outside.unlink(missing_ok=True)


def test_unsupported_extension_is_refused() -> None:
    with pytest.raises(ValueError, match="unsupported asset extension"):
        import_asset("/src/readme.md", "default", "/project")


def test_load_aliases_reads_annotated_use_aliases(tmp_path: Path) -> None:
    from kuma.imports import load_aliases

    (tmp_path / "nexyconfig.py").write_text(
        'useAliases: dict[str, str] | None = {"@": "src"}\n', encoding="utf-8"
    )
    assert load_aliases(tmp_path) == {"@": "src"}


def test_load_aliases_reads_aliases_constant(tmp_path: Path) -> None:
    from kuma.imports import load_aliases

    (tmp_path / "nexyconfig.py").write_text('ALIASES = {"@ui/": "src/ui/"}\n', encoding="utf-8")
    assert load_aliases(tmp_path) == {"@ui/": "src/ui/"}


def test_load_aliases_ignores_broken_config(tmp_path: Path) -> None:
    from kuma.imports import load_aliases

    (tmp_path / "nexyconfig.py").write_text("useAliases = {broken\n", encoding="utf-8")
    assert load_aliases(tmp_path) == {}


def test_load_aliases_ignores_non_dict_value(tmp_path: Path) -> None:
    from kuma.imports import load_aliases

    (tmp_path / "nexyconfig.py").write_text("useAliases = 42\n", encoding="utf-8")
    assert load_aliases(tmp_path) == {}


def test_load_aliases_ignores_unrelated_statements(tmp_path: Path) -> None:
    from kuma.imports import load_aliases

    (tmp_path / "nexyconfig.py").write_text('FRAMEWORK = "react"\n', encoding="utf-8")
    assert load_aliases(tmp_path) == {}


def test_longest_alias_match_falls_back_to_shorter_alias(tmp_path: Path) -> None:
    (tmp_path / "src" / "data.json").parent.mkdir()
    (tmp_path / "src" / "data.json").write_text('{"ok": 1}', encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(
        transform(
            'import "@/data.json" as data',
            root=tmp_path,
            aliases={"@components/": "src/components/", "@": "src"},
        ),
        namespace,
    )
    assert namespace["data"] == {"ok": 1}


def test_from_star_json_binds_stem(tmp_path: Path) -> None:
    (tmp_path / "data.json").write_text('{"ok": 1}', encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(transform('from "data.json" import *', root=tmp_path), namespace)
    assert namespace["data"] == {"ok": 1}


def test_from_import_alias_renames_binding() -> None:
    namespace: dict[str, object] = {}
    exec(transform('from "ui.tsx" import Button as Btn', root="/project"), namespace)
    assert 'data-nexy-symbol="Button"' in namespace["Btn"]()


def test_from_py_import_alias_renames_binding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "utils_aliased.py").write_text("VALUE = 11\n", encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(transform('from "utils_aliased.py" import VALUE as V', root=tmp_path), namespace)
    assert namespace["V"] == 11


def test_absolute_filename_resolves_relative_import(tmp_path: Path) -> None:
    (tmp_path / "src" / "data.json").parent.mkdir(parents=True)
    (tmp_path / "src" / "data.json").write_text('{"ok": 1}', encoding="utf-8")
    namespace: dict[str, object] = {}
    exec(
        transform(
            'import "../data.json" as data',
            str(tmp_path / "src" / "pages" / "home.py"),
            root=tmp_path,
        ),
        namespace,
    )
    assert namespace["data"] == {"ok": 1}


def test_exact_alias_key_imports_target() -> None:
    result = transform('import "@" as src_pkg', root="/project", aliases={"@": "src"})
    assert result == "import src as src_pkg"


def test_invalid_module_path_is_refused() -> None:
    with pytest.raises(TransformError, match="invalid Python module path"):
        transform('import "my-bad.py" as mod', root="/project")


def test_invalid_import_target_is_refused() -> None:
    with pytest.raises(TransformError, match="invalid import target"):
        transform('from "ui.tsx" import 1bad', root="/project")
