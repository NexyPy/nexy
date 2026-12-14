import contextlib

import pytest

from nexy.modules.cli.init.project import AlreadyInitializedError, InitProject
from nexy.modules.cli.init.registry import GITHUB_TEMPLATES
from nexy.modules.cli.init.resolver import TemplateResolver
from nexy.modules.cli.init.template_setup import generate_init_files


def test_ensure_ready_skips_for_new_project(tmp_path) -> None:
    project = InitProject()
    project._ensure_ready(tmp_path, project_dir="myapp")


def test_ensure_ready_raises_when_nexyconfig_present(tmp_path) -> None:
    (tmp_path / "nexyconfig.py").write_text("")
    project = InitProject()
    with pytest.raises(AlreadyInitializedError):
        project._ensure_ready(tmp_path, None)


def test_ensure_ready_raises_when_nexy_dir_present(tmp_path) -> None:
    (tmp_path / "__nexy__").mkdir()
    project = InitProject()
    with pytest.raises(AlreadyInitializedError):
        project._ensure_ready(tmp_path, None)


def test_generate_init_files_creates_for_python_dirs(tmp_path) -> None:
    (tmp_path / "src" / "models").mkdir(parents=True)
    (tmp_path / "src" / "models" / "user_model.py").write_text("")
    generate_init_files(tmp_path / "src")
    assert (tmp_path / "src" / "__init__.py").exists()
    assert (tmp_path / "src" / "models" / "__init__.py").exists()


def test_generate_init_files_creates_for_nexy_dirs(tmp_path) -> None:
    (tmp_path / "src" / "routes").mkdir(parents=True)
    (tmp_path / "src" / "routes" / "index.nexy").write_text("")
    generate_init_files(tmp_path / "src")
    assert (tmp_path / "src" / "routes" / "__init__.py").exists()


def test_generate_init_files_skips_asset_only_dirs(tmp_path) -> None:
    (tmp_path / "src" / "public").mkdir(parents=True)
    (tmp_path / "src" / "public" / "logo.svg").write_text("")
    generate_init_files(tmp_path / "src")
    assert (tmp_path / "src" / "__init__.py").exists()
    assert not (tmp_path / "src" / "public" / "__init__.py").exists()


def test_ensure_ready_says_an_initialized_folder_is_an_error(tmp_path, capsys) -> None:
    (tmp_path / "nexyconfig.py").write_text("", encoding="utf-8")
    with contextlib.suppress(AlreadyInitializedError):
        InitProject()._ensure_ready(tmp_path, None)
    assert capsys.readouterr().out == "error: Project already initialized here\n"


def _rendered_by_name(name: str, tmp_path, monkeypatch) -> list[tuple]:
    """What `nexy new -t <name>` hands to the template setup, without rendering anything."""
    from nexy.modules.cli.init import project as project_module

    seen: list[tuple] = []
    monkeypatch.setattr(
        project_module, "initialize_from_template", lambda *args, **kw: seen.append((args, kw))
    )
    InitProject()._from_template(name, tmp_path, agents=False)
    return seen


@pytest.mark.parametrize("name", sorted(GITHUB_TEMPLATES))
def test_a_named_template_renders_the_starter_of_the_package(name, tmp_path, monkeypatch) -> None:
    config = {**TemplateResolver.config_for(name), "agents": False}
    expected = [((TemplateResolver.resolve(config), tmp_path, config), {})]
    assert _rendered_by_name(name, tmp_path, monkeypatch) == expected


def test_a_template_skips_the_questionnaire_and_its_terminal_check(tmp_path, monkeypatch) -> None:
    from nexy.modules.cli.init import project as project_module

    def no_terminal() -> None:
        raise AssertionError("a template must not ask for a terminal")

    rendered: list[str] = []
    monkeypatch.setattr(project_module, "require_terminal", no_terminal)
    monkeypatch.setattr(
        project_module.InitProject, "_from_template", lambda _self, name, *_a: rendered.append(name)
    )
    InitProject().run(project_dir=str(tmp_path), template="web-fbr", show_title=False)
    assert rendered == ["web-fbr"]


@pytest.mark.parametrize(("flag", "expected"), [(False, False), (None, True)])
def test_the_agents_flag_overrides_the_questionnaire(flag, expected, tmp_path, monkeypatch) -> None:
    from types import SimpleNamespace

    from nexy.modules.cli.init import project as project_module

    monkeypatch.setattr(project_module, "require_terminal", lambda: None)
    monkeypatch.setattr(project_module.ProjectPrompter, "ask_all", lambda _self: {"agents": True})
    monkeypatch.setattr(
        project_module, "tui", SimpleNamespace(transcript=SimpleNamespace(erase_all=lambda: None))
    )
    monkeypatch.setattr(project_module.TemplateResolver, "resolve", lambda _config: "starter")
    seen: list[dict] = []
    monkeypatch.setattr(
        project_module, "initialize_from_template", lambda *args: seen.append(args[2])
    )
    InitProject().run(project_dir=str(tmp_path), show_title=False, agents=flag)
    assert seen[0]["agents"] is expected
