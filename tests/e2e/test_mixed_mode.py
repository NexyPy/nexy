"""A server project can opt one framework route group into client navigation."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, Response, expect

BASE = "http://127.0.0.1"


def _status(response: Response | None) -> int:
    if response is None:
        raise RuntimeError("The navigation did not return a response")
    return response.status


def _visit(stack, page: Page, path: str) -> Response | None:
    return page.goto(f"{BASE}:{stack.server_port}{path}")


def _action(page: Page, prefix: str = "") -> list[object]:
    return page.evaluate(
        """async (prefix) => {
          const actions = await import(prefix + '/__nexy__/src/actions.ts');
          return [await actions.ping(), actions.ping.url.startsWith(prefix + '/_nx_')];
        }""",
        prefix,
    )


def _first_html(stack, page: Page, path: str, marker: str) -> None:
    assert _status(_visit(stack, page, path)) == 200
    assert f'data-testid="{marker}"' in page.content()


@pytest.mark.e2e
def test_a_server_page_links_to_the_csr_page(mixed_stack, page: Page):
    _visit(mixed_stack, page, "/")
    expect(page.get_by_test_id("home")).to_be_visible()
    page.click("a[href='/dashboard']")
    expect(page.get_by_test_id("dashboard")).to_be_visible()
    assert page.url.endswith("/dashboard")


@pytest.mark.e2e
def test_the_csr_page_links_back_to_the_server_page(mixed_stack, page: Page):
    _visit(mixed_stack, page, "/dashboard")
    expect(page.get_by_test_id("dashboard")).to_be_visible()
    page.click("a[href='/']")
    expect(page.get_by_test_id("home")).to_be_visible()
    assert page.url.endswith("/")


@pytest.mark.e2e
def test_both_first_documents_contain_real_html(mixed_stack, page: Page):
    _first_html(mixed_stack, page, "/", "home")
    _first_html(mixed_stack, page, "/dashboard", "dashboard")


@pytest.mark.e2e
def test_an_action_works_on_both_pages(mixed_stack, page: Page):
    _visit(mixed_stack, page, "/")
    assert _action(page) == ["pong", True]
    _visit(mixed_stack, page, "/dashboard")
    assert _action(page) == ["pong", True]


@pytest.mark.e2e
def test_prefixed_navigation_reaches_the_csr_page(mixed_base_path_stack, page: Page):
    _visit(mixed_base_path_stack, page, "/app/")
    expect(page.get_by_test_id("home")).to_be_visible()
    page.click("a[href='/app/dashboard']")
    expect(page.get_by_test_id("dashboard")).to_be_visible()
    assert page.url.endswith("/app/dashboard")


@pytest.mark.e2e
def test_prefixed_navigation_returns_to_the_server_page(mixed_base_path_stack, page: Page):
    _visit(mixed_base_path_stack, page, "/app/dashboard")
    expect(page.get_by_test_id("dashboard")).to_be_visible()
    page.click("a[href='/app/']")
    expect(page.get_by_test_id("home")).to_be_visible()
    assert page.url.endswith("/app/")


@pytest.mark.e2e
def test_prefixed_actions_work_on_both_pages(mixed_base_path_stack, page: Page):
    _visit(mixed_base_path_stack, page, "/app/")
    assert _action(page, "/app") == ["pong", True]
    _visit(mixed_base_path_stack, page, "/app/dashboard")
    assert _action(page, "/app") == ["pong", True]


@pytest.mark.e2e
def test_prefixed_first_documents_contain_real_html(mixed_base_path_stack, page: Page):
    _first_html(mixed_base_path_stack, page, "/app/", "home")
    _first_html(mixed_base_path_stack, page, "/app/dashboard", "dashboard")


@pytest.mark.e2e
def test_the_root_outside_the_prefix_is_not_found(mixed_base_path_stack, page: Page):
    assert _status(_visit(mixed_base_path_stack, page, "/")) == 404
