"""The build writes one client entry per CSR route group in a server project."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
NODE = shutil.which("node")


def _report(kind: str) -> dict:
    done = subprocess.run(
        [NODE, str(HERE / "entries.mjs"), kind],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert "@@" in done.stdout, done.stderr[-800:]
    report = json.loads(done.stdout.split("@@")[1])
    assert report["exitCode"] == 0, done.stderr[-800:]
    return report


def test_a_mixed_project_writes_one_entry_for_its_csr_group():
    report = _report("mixed")
    assert [file for file in report["files"] if file.endswith("entry.ts")] == [
        "src/routes/dashboard/entry.ts"
    ]


def test_the_csr_group_entry_imports_its_layout_and_page():
    imports = _report("mixed")["groupImports"]
    assert len(imports) == 2


def test_a_mixed_project_has_no_island_entries_for_the_csr_group():
    files = _report("mixed")["files"]
    assert "src/routes/dashboard/index.Default.tsx" not in files
    assert "src/routes/dashboard/layout.Default.tsx" not in files


def test_a_mixed_project_still_builds_island_entries_outside_the_group():
    files = _report("mixed")["files"]
    assert "src/routes/index.Default.tsx" in files
    assert "src/components/card.Default.tsx" in files


def test_a_client_project_keeps_one_entry_per_component():
    files = _report("global")["files"]
    assert "src/routes/dashboard/entry.ts" not in files
    assert "src/routes/dashboard/index.Default.tsx" in files
