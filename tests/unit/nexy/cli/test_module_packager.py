"""Publishing a module archives only the files its manifest declares."""

from __future__ import annotations

import hashlib
import io
import tarfile
from pathlib import Path

import pytest

from nexy.modules.cli.add.manifest import ManifestError
from nexy.modules.cli.publish.packager import PackageError, package

MANIFEST = """
name = "@acme/auth"
version = "1.2.0"
kind = "source"

[compatibility]
nexy = ">=2.0.0"
python = ">=3.12"

[dependencies]
python = []
node = []

[source]
files = ["src/auth.py"]
"""


def project(tmp_path: Path, manifest: str = MANIFEST) -> Path:
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "nx.toml").write_text(manifest, encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src/auth.py").write_text("token = 1\n", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("private\n", encoding="utf-8")
    return tmp_path


def names(archive: bytes) -> tuple[str, ...]:
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        return tuple(tar.getnames())


def test_package_reads_the_manifest(tmp_path):
    built = package(project(tmp_path))
    assert built.manifest.name == "@acme/auth"


def test_package_archives_only_declared_files(tmp_path):
    built = package(project(tmp_path))
    assert names(built.archive) == ("nx.toml", "src/auth.py")


def test_package_computes_the_checksum_of_the_archive(tmp_path):
    built = package(project(tmp_path))
    assert built.checksum == hashlib.sha256(built.archive).hexdigest()


def test_package_keeps_the_manifest_text(tmp_path):
    root = project(tmp_path)
    built = package(root)
    assert built.manifest_text == (root / "nx.toml").read_text(encoding="utf-8")


PYPROJECT_PACKAGE = """
[project]
name = "acme-auth"
version = "1.2.0"

[tool.nexy]
name = "@acme/auth"
kind = "package"

[tool.nexy.compatibility]
nexy = ">=2.0.0"
python = ">=3.12"

[tool.nexy.dependencies]
python = ["httpx"]
node = []

[tool.nexy.source]
package = "acme-auth"
"""

PYPROJECT_RICH = """
[project]
name = "acme-auth"
version = "1.2.0"

[tool.nexy]
name = "@acme/auth"
version = "2.0.0"
kind = "source"

[tool.nexy.dependencies]
python = ["httpx"]
node = ["vue"]

[tool.nexy.source]
files = ["src/auth.py"]

[tool.nexy.config.nexyconfig]
useTitle = "Acme"
usePort = 3000
useVite = true
useRTL = false
useImageWidths = [640, 1024]
useRatio = 1.5

[tool.nexy.config.package_json]
vue = "^3.0.0"

[[tool.nexy.migrations]]
argv = ["nx", "migrate"]
"""


def pyproject_project(tmp_path: Path, text: str) -> Path:
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "src").mkdir()
    (tmp_path / "pyproject.toml").write_text(text, encoding="utf-8")
    (tmp_path / "src/auth.py").write_text("token = 1\n", encoding="utf-8")
    return tmp_path


def test_package_reads_the_manifest_from_pyproject(tmp_path):
    built = package(pyproject_project(tmp_path, PYPROJECT_PACKAGE))
    assert built.manifest.name == "@acme/auth"
    assert built.manifest.version == "1.2.0"
    assert built.manifest.kind == "package"
    assert built.manifest.package == "acme-auth"


def test_package_from_pyproject_archives_a_generated_manifest(tmp_path):
    built = package(pyproject_project(tmp_path, PYPROJECT_PACKAGE))
    assert names(built.archive) == ("nx.toml",)
    assert 'name = "@acme/auth"' in built.manifest_text
    assert 'version = "1.2.0"' in built.manifest_text


def test_package_from_pyproject_keeps_an_explicit_version(tmp_path):
    built = package(pyproject_project(tmp_path, PYPROJECT_RICH))
    assert built.manifest.version == "2.0.0"
    assert built.manifest.files == ("src/auth.py",)
    assert built.manifest.migrations == (("nx", "migrate"),)
    assert built.manifest.config["nexyconfig"]["useTitle"] == "Acme"
    assert built.manifest.config["nexyconfig"]["usePort"] == 3000
    assert built.manifest.config["nexyconfig"]["useVite"] is True
    assert built.manifest.config["nexyconfig"]["useRTL"] is False
    assert built.manifest.config["nexyconfig"]["useImageWidths"] == [640, 1024]


def test_package_reports_a_pyproject_without_nexy_table(tmp_path):
    root = pyproject_project(tmp_path, '[project]\nname = "x"\nversion = "1.0.0"\n')
    with pytest.raises(PackageError, match=r"pyproject\.toml has no \[tool\.nexy\] table"):
        package(root)


def test_package_reports_a_scalar_nexy_value(tmp_path):
    root = pyproject_project(tmp_path, "[tool]\nnexy = 1\n")
    with pytest.raises(PackageError, match=r"pyproject\.toml has no \[tool\.nexy\] table"):
        package(root)


def test_package_reports_an_invalid_pyproject(tmp_path):
    root = pyproject_project(tmp_path, "[project\n")
    with pytest.raises(PackageError, match="pyproject.toml is not valid TOML"):
        package(root)


def test_package_reports_a_missing_manifest(tmp_path):
    with pytest.raises(PackageError, match="nx.toml is missing"):
        package(tmp_path)


def test_package_reports_a_missing_declared_file(tmp_path):
    root = project(tmp_path)
    (root / "src/auth.py").unlink()
    with pytest.raises(PackageError, match="src/auth.py is missing"):
        package(root)


def test_package_refuses_a_symlinked_declared_file(tmp_path):
    root = project(tmp_path / "module")
    (tmp_path / "outside.py").write_text("secret = 1\n", encoding="utf-8")
    (root / "src/auth.py").unlink()
    (root / "src/auth.py").symlink_to(tmp_path / "outside.py")
    with pytest.raises(PackageError, match="src/auth.py is not a regular file"):
        package(root)


def test_package_refuses_a_dangling_symlink(tmp_path):
    root = project(tmp_path)
    (root / "src/auth.py").unlink()
    (root / "src/auth.py").symlink_to(root / "src/gone.py")
    with pytest.raises(PackageError, match="src/auth.py is not a regular file"):
        package(root)


def test_package_propagates_an_invalid_manifest(tmp_path):
    root = project(tmp_path, MANIFEST.replace("@acme/auth", "@Acme/auth"))
    with pytest.raises(ManifestError, match="name must be"):
        package(root)


def test_package_refuses_a_declared_directory(tmp_path):
    root = project(tmp_path, MANIFEST.replace('["src/auth.py"]', '["src"]'))
    with pytest.raises(PackageError, match="src is not a regular file"):
        package(root)


def test_package_refuses_a_declared_file_through_a_symlinked_directory(tmp_path):
    root = project(tmp_path / "module", MANIFEST.replace("src/auth.py", "linked/secret.txt"))
    (tmp_path / "secret.txt").write_text("private\n", encoding="utf-8")
    (root / "src/auth.py").unlink()
    (root / "linked").symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(PackageError, match="linked/secret.txt is not a regular file"):
        package(root)
