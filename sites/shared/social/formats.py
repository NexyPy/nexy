"""The image a network reads for one kind of post: its pixel size and its ground pattern.

A TikTok photo is not a LinkedIn document, and neither is a WhatsApp status. The table is the one
place that says so: the renderer draws at the size it gives, and the card CSS draws the pattern it
names. Sizes are the ones the networks publish for an image a person actually sees in a feed.

Nothing here opens a file or sends a post: it is the shared vocabulary of the renderer, the checker
and the dry run.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["FORMATS", "PATTERNS", "Format", "format_of"]

PATTERNS = ("grid", "dots", "rules")


@dataclass(frozen=True)
class Format:
    """One image accepted by a network, at one size, on one background pattern."""

    size: tuple[int, int]
    pattern: str


FORMATS: dict[str, dict[str, Format]] = {
    "tiktok": {
        "photo": Format((1080, 1920), "grid"),
        "cover": Format((1080, 1920), "dots"),
    },
    "linkedin": {
        "feed": Format((1200, 675), "dots"),
        "document": Format((1080, 1350), "grid"),
        "cover": Format((1200, 630), "rules"),
    },
    "whatsapp": {
        "status": Format((1080, 1920), "rules"),
        "feed": Format((1080, 1080), "dots"),
        "preview": Format((1200, 630), "rules"),
    },
    "instagram": {
        "feed": Format((1080, 1350), "grid"),
        "carousel": Format((1080, 1350), "dots"),
        "square": Format((1080, 1080), "dots"),
        "story": Format((1080, 1920), "rules"),
    },
    "facebook": {
        "feed": Format((1200, 630), "grid"),
        "story": Format((1080, 1920), "dots"),
    },
    "twitter": {
        "feed": Format((1200, 675), "rules"),
        "cover": Format((1200, 630), "dots"),
    },
    "x": {
        "landscape": Format((1200, 675), "rules"),
        "cover": Format((1200, 630), "dots"),
    },
    "pinterest": {
        "pin": Format((1000, 1500), "grid"),
    },
    "threads": {
        "portrait": Format((1080, 1350), "dots"),
    },
    "bluesky": {
        "feed": Format((1200, 675), "grid"),
        "cover": Format((1200, 630), "rules"),
    },
    "mastodon": {
        "feed": Format((1200, 630), "dots"),
    },
}


def format_of(platform: str, post_type: str) -> Format:
    """The format of one post, or an error that names the choices a person has."""
    choices = FORMATS.get(platform)
    if choices is None:
        raise ValueError(f"{platform!r} is not a platform with image formats")
    found = choices.get(post_type)
    if found is None:
        options = ", ".join(choices)
        raise ValueError(f"{post_type!r} is not a post type on {platform}; use {options}")
    return found
