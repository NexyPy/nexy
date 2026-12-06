"""Headers every production response should carry, unless the application set its own."""

from __future__ import annotations

from collections.abc import Iterable

from starlette.types import ASGIApp, Message, Receive, Scope, Send

DEFAULT_HEADERS = {
    # A file is read as the type it was sent with: an upload cannot turn into a script.
    "x-content-type-options": "nosniff",
    # Other sites see where the visitor came from only as an origin, and never on a downgrade.
    "referrer-policy": "strict-origin-when-cross-origin",
    # Another site cannot put a page in a frame to trick a click (clickjacking).
    "x-frame-options": "SAMEORIGIN",
    # A page cannot use the camera, the microphone or the location until the application asks.
    "permissions-policy": "camera=(), microphone=(), geolocation=()",
    # A page opened by another site loses its link to it; the popups the page opens keep theirs.
    "cross-origin-opener-policy": "same-origin-allow-popups",
}
# Sent on HTTPS only: on plain HTTP it would pin a site that has no certificate.
HSTS = ("strict-transport-security", "max-age=31536000")


_RAW_DEFAULTS = [
    (name.encode("latin-1"), value.encode("latin-1")) for name, value in DEFAULT_HEADERS.items()
]


_RAW_HSTS = (HSTS[0].encode("latin-1"), HSTS[1].encode("latin-1"))


def with_defaults(
    headers: Iterable[tuple[bytes, bytes]], secure: bool = False
) -> list[tuple[bytes, bytes]]:
    """*headers*, then each default header whose name they do not already carry, in any case."""
    own = list(headers)
    present = {name.lower() for name, _value in own}
    wanted = [*_RAW_DEFAULTS, *([_RAW_HSTS] if secure else [])]
    return own + [header for header in wanted if header[0] not in present]


class SecurityHeadersMiddleware:
    """Pure ASGI middleware adding `DEFAULT_HEADERS` to every HTTP response."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        secure = scope.get("scheme") == "https"

        async def with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = with_defaults(message.get("headers", ()), secure)
                message = {**message, "headers": headers}
            await send(message)

        await self.app(scope, receive, with_headers)
