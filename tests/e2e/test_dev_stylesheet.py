"""Dev pages get their stylesheet before the first paint.

The old boot gate hid the page until the CSS imports in main.ts had run. A blocking stylesheet
link in the document head gives the same result without hiding content, so these tests check the
real dev stack: the link must be there, and no gate may appear at any point in the load.
"""

from __future__ import annotations

import pytest
from playwright.sync_api import Page

_GATE_PROBE = """
(() => {
  window.__nexySawBootGate = false;
  new MutationObserver((records) => {
    for (const record of records) {
      for (const node of record.addedNodes) {
        if (node.nodeType === 1 && node.id === 'nexy-boot') window.__nexySawBootGate = true;
      }
    }
  }).observe(document, { childList: true, subtree: true });
})();
"""


@pytest.mark.e2e
def test_dev_page_links_the_stylesheet(mixed_stack, page: Page) -> None:
    page.goto(mixed_stack.base_url + "/")
    page.wait_for_function("() => document.body.innerText.includes('Home')")
    href = page.evaluate(
        """() => {
          const link = document.querySelector('link[rel="stylesheet"]');
          return link ? link.getAttribute('href') : null;
        }"""
    )
    assert href == "/src/globale.css?direct"


@pytest.mark.e2e
def test_dev_page_never_hides_behind_the_boot_gate(mixed_stack, page: Page) -> None:
    page.add_init_script(_GATE_PROBE)
    page.goto(mixed_stack.base_url + "/")
    page.wait_for_function("() => document.body.innerText.includes('Home')")
    assert page.evaluate("() => window.__nexySawBootGate") is False
