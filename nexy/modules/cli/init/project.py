import re
import sys
from importlib.metadata import PackageNotFoundError, metadata
from pathlib import Path
from typing import Any

import typer

from nexy.__version__ import __version__
from nexy.helpers.common import launcher
from nexy.helpers.common.messages import error, hint
from nexy.modules.cli import tui
from nexy.modules.i18n import t

from .prompts import ProjectPrompter, require_terminal
from .registry import template_source
from .resolver import TemplateResolver
from .template_setup import initialize_from_template


def _minimum_python_requirement() -> tuple[str, str] | None:
    try:
        required = metadata("nexy").get("Requires-Python")
    except PackageNotFoundError:
        return None

    if required is None:
        return None

    match = re.match(r"^\s*>=\s*(\d+(?:\.\d+){1,2})(?=\s*(?:,|$))", required)
    if match is None:
        return None

    return required, match[1]


def require_supported_python(
    version: tuple[int, ...] = sys.version_info[:3],
) -> None:
    requirement = _minimum_python_requirement()
    if requirement is None:
        return

    required, minimum = requirement
    if version >= tuple(map(int, minimum.split("."))):
        return

    current = ".".join(map(str, version))
    message = t(
        "cli.init.python_unsupported",
        "Python {current} is unsupported. Required: {required}.",
    )
    error(message.format(current=current, required=required))
    hint(t("cli.init.python_install", "Run: uv python install {minimum}").format(minimum=minimum))
    raise typer.Exit(code=1)


class AlreadyInitializedError(Exception):
    """Raised when the target directory already contains a Nexy project."""


class InitProject:
    """Orchestrates the project initialization process."""

    def __init__(self) -> None:
        self.version = __version__

    def run(
        self,
        template: str | None = None,
        project_dir: str | None = None,
        command: str = "init",
        show_title: bool = True,
        agents: bool | None = None,
    ) -> None:
        """Main execution flow for project initialization."""
        require_supported_python()
        if template is None:
            # Before the directory exists: a missing terminal must leave nothing behind.
            require_terminal()
        dest = self._destination(project_dir)
        if show_title:
            launcher.banner(command, self.version)
        self._ensure_ready(dest, project_dir)
        if template:
            self._from_template(template, dest, agents)
            return
        config = ProjectPrompter().ask_all()
        if agents is not None:
            config["agents"] = agents
        tui.transcript.erase_all()
        initialize_from_template(TemplateResolver.resolve(config), dest, config)

    @staticmethod
    def _destination(project_dir: str | None) -> Path:
        dest = Path(project_dir or ".").resolve()
        if project_dir:
            dest.mkdir(parents=True, exist_ok=True)
        return dest

    @staticmethod
    def _from_template(template: str, dest: Path, agents: bool | None = None) -> None:
        """Render the starter shipped in the package, with the config the prompts would give.

        A framework name such as `web-fbr-vue` is `web-fbr` with Vue: the repository no longer
        holds a folder per name to fetch, and the starter is the one of the installed version.
        """
        template_source(template)  # an unknown name is refused here
        config: dict[str, Any] = TemplateResolver.config_for(template)
        config["agents"] = True if agents is None else agents
        initialize_from_template(TemplateResolver.resolve(config), dest, config)

    def _ensure_ready(self, dest: Path, project_dir: str | None) -> None:
        """Guard against initializing inside an existing Nexy project.

        Skipped when a fresh project directory was created (`new` command).
        """
        if project_dir:
            return

        already = (
            (dest / "__nexy__").exists()
            or (dest / "nexyconfig.py").exists()
            or (dest / "vite.config.ts").exists()
        )
        if already:
            error(t("init.already", "Project already initialized here"))
            raise AlreadyInitializedError
