import html
import json

from markupsafe import Markup

from nexy.modules.routers.base_path import public_url


def link(
    href: str,
    children: str = "",
    class_name: str | None = None,
    prefetch: bool = True,
    **kwargs: str | bool,
) -> str:
    """Render a client-side `<a>` link with optional prefetch hooks.

    Args:
        href: Target URL handled by the client router (`data-nexy-link`).
        children: Inner text of the anchor.
        class_name: CSS classes added to the anchor.
        prefetch: Attach mouseenter/touchstart listeners to the built-in
            prefetch pipeline.
        **kwargs: Extra attributes merged into the anchor.

    Returns:
        The `<a>` HTML markup ready to embed.
    """
    target = public_url(href)
    attrs: dict[str, str | bool] = {"href": target, "data-nexy-link": "true"}
    if class_name:
        attrs["class"] = class_name
    if prefetch:
        # The href is data, not code: a JSON string literal cannot end the JS string early.
        call = f"window.__nexy_prefetch && window.__nexy_prefetch({json.dumps(target)})"
        attrs["onmouseenter"] = call
        attrs["ontouchstart"] = call
    attrs.update(kwargs)

    attr_str = " ".join(f'{k}="{html.escape(str(v), quote=True)}"' for k, v in attrs.items())

    return Markup(f"<a {attr_str}>{children}</a>")  # nosec B704 - attributes escaped above
