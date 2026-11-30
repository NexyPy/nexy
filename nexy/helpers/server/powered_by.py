"""Framework identification on every HTTP response, the way Next.js does it."""

from __future__ import annotations

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from nexy.__version__ import __version__

_HEADER = (b"x-powered-by", f"Nexy {__version__}".encode("latin-1"))


class PoweredByMiddleware:
    """Adds the framework name and version to every HTTP response."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def with_header(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = message.get("headers", ())
                if not any(name.lower() == _HEADER[0] for name, _ in headers):
                    message = {**message, "headers": [*headers, _HEADER]}
            await send(message)

        await self.app(scope, receive, with_header)
