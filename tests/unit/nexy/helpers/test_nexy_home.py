"""The per-user Nexy directory is `.nexy` in the home of the user."""

from __future__ import annotations

from pathlib import Path

import pytest

from nexy.helpers.common.home import nexy_home


def test_nexy_home_is_the_nexy_folder_of_the_user_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    assert nexy_home() == tmp_path / ".nexy"
