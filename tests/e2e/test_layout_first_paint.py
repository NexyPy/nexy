"""Baseline numbers for a layout's first paint, before any layout fix.

A page with a layout is not only HTML: in dev a boot style keeps it hidden until the client has
loaded its CSS, and an HMR message can replace the whole body. This test records what the browser
actually measures through the real dev stack, so a later fix can be compared to a number instead
of an impression. The same project serves a server page and a client page under the same root
layout, which keeps the layout constant and changes only the render mode.
"""

from __future__ import annotations

import pytest
from playwright.sync_api import Page

# Installed before any page script: the paint and shift observers see the whole load.
_PROBE = """
(() => {
  const probe = { fcp: null, cls: 0, bodySwaps: 0, gateAt: null, revealAt: null };
  window.__nexyLayoutProbe = probe;
  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.name === 'first-contentful-paint') probe.fcp = entry.startTime;
      }
    }).observe({ type: 'paint', buffered: true });
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (!entry.hadRecentInput) probe.cls += entry.value;
      }
    }).observe({ type: 'layout-shift', buffered: true });
  } catch (error) {}
  // Module scripts run before DOMContentLoaded, so the observer must start at the
  // document root from the init script to see the boot style being added and removed.
  new MutationObserver((records) => {
    for (const record of records) {
      if (record.target === document.body && record.addedNodes.length &&
          record.removedNodes.length) probe.bodySwaps += 1;
      for (const node of record.addedNodes) {
        if (node.nodeType === 1 && node.id === 'nexy-boot') probe.gateAt = performance.now();
      }
      for (const node of record.removedNodes) {
        if (node.nodeType === 1 && node.id === 'nexy-boot' && probe.revealAt === null) {
          probe.revealAt = performance.now();
        }
      }
    }
  }).observe(document, { childList: true, subtree: true });
})();
"""


def _measure(page: Page, url: str, marker: str) -> dict[str, float | int | None]:
    page.add_init_script(_PROBE)
    page.goto(url)
    page.wait_for_function("t => document.body.innerText.includes(t)", arg=marker)
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(500)
    numbers = page.evaluate("() => window.__nexyLayoutProbe")
    gate, reveal = numbers["gateAt"], numbers["revealAt"]
    numbers["gateDelay"] = round(reveal - gate, 1) if gate is not None and reveal else None
    return numbers


def _ms(value: float | int | None) -> str:
    return f"{value:.0f} ms" if value is not None else "n/a"


def _report(name: str, numbers: dict[str, float | int | None]) -> None:
    cls = f"{numbers['cls']:.3f}" if numbers["cls"] is not None else "n/a"
    print(
        f"\n{name}: FCP {_ms(numbers['fcp'])}, CLS {cls}, body replacements "
        f"{numbers['bodySwaps']}, boot gate {_ms(numbers['gateDelay'])}"
    )


@pytest.mark.e2e
def test_server_layout_first_paint_baseline(mixed_stack, page: Page) -> None:
    numbers = _measure(page, mixed_stack.base_url + "/", "Home")
    _report("server layout", numbers)
    assert numbers["fcp"] is not None


@pytest.mark.e2e
def test_client_layout_first_paint_baseline(mixed_stack, page: Page) -> None:
    numbers = _measure(page, mixed_stack.base_url + "/dashboard", "Dashboard")
    _report("client layout", numbers)
    assert numbers["fcp"] is not None
