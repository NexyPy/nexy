"""Anonymous CLI usage events, kept in the user's home and sent only to an explicit endpoint."""

from __future__ import annotations

import json
import os
import platform
import sys
import threading
from typing import TYPE_CHECKING, Any

from nexy.__version__ import __version__
from nexy.helpers.common.home import nexy_home

if TYPE_CHECKING:
    from pathlib import Path

DISABLED_ENV = "NEXY_TELEMETRY_DISABLED"
DEBUG_ENV = "NEXY_TELEMETRY_DEBUG"
ENDPOINT_ENV = "NEXY_TELEMETRY_ENDPOINT"


def _directory() -> Path:
    return nexy_home()


def _settings() -> Path:
    return _directory() / "telemetry.json"


def _events() -> Path:
    return _directory() / "telemetry.jsonl"


def _flag(name: str) -> bool:
    return os.getenv(name, "").strip().lower() in {"1", "true", "yes"}


def _endpoint() -> str | None:
    """Only an explicit http(s) URL is a destination; anything else is ignored."""
    value = os.getenv(ENDPOINT_ENV, "").strip()
    return value if value.startswith(("http://", "https://")) else None


def _post(endpoint: str, payload: dict[str, Any]) -> None:
    """One best-effort POST; a network failure never reaches the command that sent it."""
    import httpx

    try:
        httpx.post(endpoint, json=payload, timeout=2.0)
    except httpx.HTTPError:
        return


def _launch(endpoint: str, payload: dict[str, Any]) -> None:
    """Send off the command's path, without making the command wait for the network."""
    threading.Thread(target=_post, args=(endpoint, payload), daemon=True).start()


def is_enabled() -> bool:
    """The environment variable wins, then the saved choice; on by default."""
    if _flag(DISABLED_ENV):
        return False
    try:
        saved = json.loads(_settings().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return True
    if not isinstance(saved, dict):
        return True
    return saved.get("enabled", True) is not False


def set_enabled(enabled: bool) -> None:
    """Persist the choice next to the events."""
    _directory().mkdir(parents=True, exist_ok=True)
    _settings().write_text(json.dumps({"enabled": enabled}) + "\n", encoding="utf-8")


def record(event: str, **fields: Any) -> None:
    """Append one JSON line, or only print it in debug mode."""
    if not is_enabled():
        return
    payload = {"event": event, "version": __version__, "os": platform.system(), **fields}
    if _flag(DEBUG_ENV):
        print(f"[telemetry] {json.dumps(payload, sort_keys=True)}", file=sys.stderr)
        return
    directory = _directory()
    directory.mkdir(parents=True, exist_ok=True)
    with _events().open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(payload, sort_keys=True) + "\n")
    if endpoint := _endpoint():
        _launch(endpoint, payload)
