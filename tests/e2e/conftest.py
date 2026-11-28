"""E2E harness: boots a real `nexy` dev stack (uvicorn + Vite) once per session.

The stack runs against a temp copy of ``tests/fixtures/client_router`` so tests
can exercise client-side routing in a real browser without touching the repo.

Order matters and mirrors `nexy dev`: generate + build write ``__nexy__`` to
disk first, then Vite starts (it resolves ``./__nexy__/vite`` from disk), then
uvicorn serves the generated routes.
"""

import shutil
import socket
import subprocess  # nosec B404
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from PIL import Image as PillowImage

from nexy.modules.images.generator import prepare_images, write_image_files
from nexy.modules.images.manifest import write_image_typescript, write_manifest

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
FIXTURE_DIR = FIXTURES / "client_router"
MIXED_FIXTURE_DIR = FIXTURES / "mixed_csr"

ACTION_SOURCE = """from nexy.decorators import Action


@Action
async def ping() -> str:
    return "pong"
"""

BASE_CSS = "\nbody { --nexy-e2e: prefixed; }\n"


def _wait_for_port(port: int, host: str = "127.0.0.1", timeout: float = 60.0) -> bool:
    """Wait until *port* accepts TCP connections."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            time.sleep(0.25)
    return False


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _run(project: Path, *args: str) -> None:
    """Run *args* in *project*, surfacing output when the command fails."""
    completed = subprocess.run(  # nosec B603 - fixed argv, no shell
        list(args),
        cwd=project,
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"command {args} failed in {project} (exit {completed.returncode}):\n"
            f"{completed.stdout or ''}{completed.stderr or ''}"
        )


def _install_node_modules(project: Path) -> None:
    pnpm = shutil.which("pnpm") or shutil.which("pnpm.cmd") or "pnpm"
    reported = subprocess.run(  # nosec B603 - fixed argv, no shell
        [pnpm, "--version"],
        check=False,
        capture_output=True,
        text=True,
    )
    if reported.returncode != 0:
        raise RuntimeError(
            f"pnpm --version failed (exit {reported.returncode}): "
            f"{reported.stdout or ''}{reported.stderr or ''}"
        )
    major = int(reported.stdout.strip().split(".")[0])
    # pnpm >= 11 hard-fails on unapproved build scripts (ERR_PNPM_IGNORED_BUILDS);
    # approve esbuild with the install-time flag. pnpm 9 does not know the flag
    # (it runs build scripts by default) and pnpm 10 only warns, so a plain
    # install is correct there.
    args = ["install"]
    if major >= 11:
        args.append("--allow-build=esbuild")
    _run(project, pnpm, *args)


def _generate(project: Path) -> None:
    """Generate + build the project, writing ``__nexy__`` to disk."""
    launcher = (
        "from nexy.modules.frontend import FrontendGenerator\n"
        "from nexy.modules.builder import Builder\n"
        "FrontendGenerator().generate()\n"
        "result = Builder().build(showlog=False)\n"
        "raise SystemExit(1 if result.failed else 0)\n"
    )
    _run(project, sys.executable, "-c", launcher)


def _start_vite(project: Path, port: int) -> subprocess.Popen[bytes]:
    pnpm = shutil.which("pnpm") or shutil.which("pnpm.cmd") or "pnpm"
    return subprocess.Popen(  # nosec B603 - resolved package manager, fixed args
        [pnpm, "dev", "--port", str(port), "--host", "127.0.0.1"],
        cwd=project,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _start_uvicorn(project: Path, port: int) -> subprocess.Popen[bytes]:
    launcher = (
        "import os\n"
        "from nexy.helpers.server.dev_mode import DEV_ENV_VAR\n"
        "os.environ[DEV_ENV_VAR] = '1'\n"
        "import uvicorn\n"
        "from nexy.helpers.server.uvicorn_config import NEXY_LOG_CONFIG\n"
        "uvicorn.run('nexy.modules.routers.app:_server', host='127.0.0.1',"
        f" port={port}, log_config=NEXY_LOG_CONFIG, log_level='warning')\n"
    )
    return subprocess.Popen(  # nosec B603 - argv is sys.executable plus a fixed launcher
        [sys.executable, "-c", launcher],
        cwd=project,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


class DevStack:
    """Handle to the running dev stack used by the browser tests."""

    def __init__(self, server_port: int, client_port: int) -> None:
        self.server_port = server_port
        self.client_port = client_port

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.server_port}"


def _prepare(project: Path, base_path: str = "", fixture: Path = FIXTURE_DIR) -> None:
    """Copy *fixture* and, when asked, give it a public prefix and a probe action."""
    shutil.copytree(fixture, project)
    if not base_path:
        return
    config = project / "nexyconfig.py"
    config.write_text(
        config.read_text(encoding="utf-8") + f"    useBasePath = {base_path!r}\n",
        encoding="utf-8",
    )
    (project / "src" / "actions.py").write_text(ACTION_SOURCE, encoding="utf-8")
    css = project / "src" / "globale.css"
    css.write_text(css.read_text(encoding="utf-8") + BASE_CSS, encoding="utf-8")
    _add_responsive_image(project)


def _add_responsive_image(project: Path) -> None:
    """Give the prefixed stack one local image with two generated widths."""
    (project / "public").mkdir(exist_ok=True)
    PillowImage.new("RGB", (800, 400), "blue").save(project / "public" / "logo.png")
    route = project / "src" / "routes" / "index.tsx"
    if not route.is_file():
        return
    source = route.read_text(encoding="utf-8")
    source = "import { Image } from '@nexy/client'\n\n" + source
    source = source.replace(
        "    </main>",
        '      <Image data-testid="home-image" src="/logo.png" alt="Logo" />\n    </main>',
    )
    route.write_text(source, encoding="utf-8")
    build = prepare_images(project, widths=[320, 640])
    write_manifest(build.manifest, project)
    write_image_files(build, project)
    write_image_typescript(build.manifest, project)


def _serve(project: Path, base_path: str = "", fixture: Path = FIXTURE_DIR) -> Iterator[DevStack]:
    """Boot one dev stack for the lifetime of the requesting fixture."""
    _prepare(project, base_path, fixture)
    _install_node_modules(project)
    _generate(project)
    server_port = _free_port()
    client_port = _free_port()
    nexy_dir = project / "__nexy__"
    (nexy_dir / "client.port").write_text(str(client_port), encoding="utf-8")
    (nexy_dir / "server.port").write_text(str(server_port), encoding="utf-8")

    vite_proc = _start_vite(project, client_port)
    server_proc = _start_uvicorn(project, server_port)

    from nexy.helpers.server.server import Server

    try:
        if not _wait_for_port(client_port):
            raise RuntimeError("Vite did not start")
        if not _wait_for_port(server_port):
            raise RuntimeError("uvicorn did not start")
        yield DevStack(server_port, client_port)
    finally:
        Server.stop_process(vite_proc)
        Server.stop_process(server_proc)


@pytest.fixture(scope="session")
def dev_stack(tmp_path_factory: pytest.TempPathFactory) -> Iterator[DevStack]:
    """Boot one dev stack for the whole E2E session."""
    yield from _serve(tmp_path_factory.mktemp("nexy_e2e") / "app")


@pytest.fixture(scope="session")
def base_path_stack(tmp_path_factory: pytest.TempPathFactory) -> Iterator[DevStack]:
    """Boot a dev stack whose whole application lives under `/app`."""
    yield from _serve(tmp_path_factory.mktemp("nexy_base_path") / "app", "/app")


@pytest.fixture(scope="session")
def mixed_stack(tmp_path_factory: pytest.TempPathFactory) -> Iterator[DevStack]:
    """Boot a server project with one opted CSR route group."""
    yield from _serve(tmp_path_factory.mktemp("nexy_mixed") / "app", fixture=MIXED_FIXTURE_DIR)


@pytest.fixture(scope="session")
def mixed_base_path_stack(tmp_path_factory: pytest.TempPathFactory) -> Iterator[DevStack]:
    """Boot the mixed project under `/app`."""
    yield from _serve(
        tmp_path_factory.mktemp("nexy_mixed_base_path") / "app", "/app", MIXED_FIXTURE_DIR
    )
