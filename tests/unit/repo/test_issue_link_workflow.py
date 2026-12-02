"""The Issue link check lets a bot pull request pass and reads what a person wrote."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]


def _script() -> str:
    workflow = yaml.safe_load(
        (ROOT / ".github" / "workflows" / "issue-link.yml").read_text("utf-8")
    )
    step = next(
        step
        for step in workflow["jobs"]["require"]["steps"]
        if step.get("name") == "Check the description"
    )
    return step["run"]


def test_issue_link_workflow_reads_the_author_type():
    assert "--jq .user.type" in _script()


def test_issue_link_workflow_lets_a_bot_author_pass():
    assert 'if [ "$author_type" = "Bot" ]; then' in _script()


def test_issue_link_workflow_still_asks_a_person_for_a_closing_line():
    assert "Closes #123" in _script()
