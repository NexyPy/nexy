import os
import sys
import textwrap
from pathlib import Path

import pytest

from nexy.core.config import Config
from nexy.helpers.fs.vfs import VFS

# The CLI speaks the language of the shell; the tests read its English messages, whatever the
# locale of the machine that runs them. Set here so subprocesses inherit it too.
os.environ["NEXY_LANG"] = "en"


@pytest.fixture
def nexy_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Scaffold an isolated user project with its own nexyconfig.py.

    Returns a ``configure`` helper: call it with the attribute lines of the
    ``NexyConfig`` class body (e.g. ``"useVite = True"``) BEFORE the first
    ``Config()`` call of the test. The test cwd becomes ``tmp_path``.

    Isolation guarantees:
    - the Config singleton is reset on configure and after the test, so every
      user config stays local to its test;
    - class attributes mutated by Config._load are restored from a snapshot;
    - the synthetic ``nexyconfig`` module is dropped from sys.modules;
    - cached ``src`` and ``__nexy__`` modules and the VFS are cleared between projects.
    """
    class_snapshot = {k: v for k, v in vars(Config).items() if not k.startswith("__")}
    monkeypatch.chdir(tmp_path)

    def clear_project_state() -> None:
        """Drop everything a previous temporary project left behind.

        Compiled pages live in the virtual package, and the VFS indexes ``__nexy__`` paths
        from the cwd when its singleton is created. Keeping either makes the next `nx routes`
        read a source that is no longer in the new project's VFS.
        """
        for name in list(sys.modules):
            if name.split(".", 1)[0] in {"src", "__nexy__"}:
                sys.modules.pop(name, None)
        VFS().clear()

    def configure(attrs: str = "", imports: str = "") -> None:
        clear_project_state()

        Config._instance = None
        Config._loaded = False
        Config._load_error = None
        sys.modules.pop("nexyconfig", None)

        body = textwrap.indent(textwrap.dedent(attrs).strip(), "    ") or "    pass"
        extra_imports = ""
        if imports.strip():
            extra_imports = textwrap.dedent(imports).strip() + "\n"

        (tmp_path / "nexyconfig.py").write_text(
            "from nexy.core.models import NexyConfigModel\n"
            f"{extra_imports}"
            "\n"
            "\n"
            f"class NexyConfig(NexyConfigModel):\n{body}\n",
            encoding="utf-8",
        )
        monkeypatch.syspath_prepend(str(tmp_path))

    yield configure

    clear_project_state()
    sys.modules.pop("nexyconfig", None)

    current_keys = {k for k in vars(Config) if not k.startswith("__")}
    for key, value in class_snapshot.items():
        setattr(Config, key, value)
    for key in current_keys - set(class_snapshot):
        delattr(Config, key)
