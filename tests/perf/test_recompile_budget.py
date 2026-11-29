"""Recompiling an edited page stays inside the reload budget.

`scripts/measure_speed.py` measures this step for the published table. The test uses the same
call on the same kind of project, so a change that slows the Python half of a reload fails here.
"""

from __future__ import annotations

import statistics
import time
from pathlib import Path
from typing import Any

BUDGET_SECONDS = 0.05
RUNS = 5
PAGE = """---
from "../components/header.nexy" import Header
from "../components/card.nexy" import Card
from "../components/footer.nexy" import Footer

title: prop[str] = "Home"
---
<Header /><Card /><Footer /><h1>{{ title }}</h1>
"""
COMPONENTS = {
    "header.nexy": "<header>Header</header>\n",
    "card.nexy": "<article>Card</article>\n",
    "footer.nexy": "<footer>Footer</footer>\n",
}


def _project(root: Path) -> Path:
    page = root / "src/routes/index.nexy"
    page.parent.mkdir(parents=True)
    page.write_text(PAGE, encoding="utf-8")
    components = root / "src/components"
    components.mkdir(parents=True)
    for name, source in COMPONENTS.items():
        (components / name).write_text(source, encoding="utf-8")
    return page


def _recompile(compiler: Any, page: Path, index: int) -> float:
    page.write_text(PAGE.replace("Home", f"Changed {index}"), encoding="utf-8")
    started = time.perf_counter()
    compiler.compile(input=str(page))
    return time.perf_counter() - started


def test_recompile_budget_a_page_with_three_components_stays_under_50_ms(
    tmp_path: Path, nexy_project: Any
) -> None:
    nexy_project("useVite: bool = False")
    page = _project(tmp_path)
    from nexy.modules.compiler import Compiler

    compiler = Compiler()
    compiler.compile(input=str(page))
    median = statistics.median(_recompile(compiler, page, index) for index in range(RUNS))
    assert median < BUDGET_SECONDS, f"median {median * 1000:.1f} ms"
