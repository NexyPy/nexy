"""A reload sent after the server stopped must not crash the watcher thread."""

from __future__ import annotations

import asyncio
import threading
import time

from nexy.modules.cli.devtools.watch import notify
from nexy.modules.runtime.hmr import HMR_MANAGER


def test_reload_with_a_closed_loop_is_ignored():
    loop = asyncio.new_event_loop()
    loop.close()
    HMR_MANAGER.loop = loop
    try:
        notify.broadcast_reload("src/routes/index.nexy")
    finally:
        HMR_MANAGER.loop = None


def test_reload_with_a_running_loop_reaches_the_browsers():
    sent: list[str] = []

    async def record(path: str = "") -> None:
        sent.append(path)

    loop = asyncio.new_event_loop()
    thread = threading.Thread(target=loop.run_forever, daemon=True)
    thread.start()
    HMR_MANAGER.loop = loop
    try:
        notify._run_on_hmr_loop(record("src/routes/index.nexy"))
        deadline = time.time() + 3
        while not sent and time.time() < deadline:
            time.sleep(0.01)
    finally:
        loop.call_soon_threadsafe(loop.stop)
        thread.join(timeout=2)
        loop.close()
        HMR_MANAGER.loop = None
    assert sent == ["src/routes/index.nexy"]
