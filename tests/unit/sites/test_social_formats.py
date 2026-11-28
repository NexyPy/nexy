"""Each network reads a different image for each kind of post: say which, before drawing it."""

from __future__ import annotations

import pytest

from sites.shared.social import formats


def test_a_tiktok_photo_is_a_vertical_image() -> None:
    assert formats.format_of("tiktok", "photo").size == (1080, 1920)


def test_a_whatsapp_status_carries_a_rule_pattern() -> None:
    assert formats.format_of("whatsapp", "status").pattern == "rules"


def test_a_linkedin_document_is_a_four_by_five_card() -> None:
    assert formats.format_of("linkedin", "document").size == (1080, 1350)


def test_an_instagram_story_is_vertical() -> None:
    assert formats.format_of("instagram", "story").size == (1080, 1920)


def test_a_twitter_feed_image_is_sixteen_by_nine() -> None:
    assert formats.format_of("twitter", "feed").size == (1200, 675)


def test_every_platform_has_at_least_one_post_type() -> None:
    assert all(types for types in formats.FORMATS.values())


def test_a_post_type_names_its_pattern() -> None:
    chosen = (kind for types in formats.FORMATS.values() for kind in types.values())
    assert all(kind.pattern in formats.PATTERNS for kind in chosen)


def test_an_unknown_platform_is_refused() -> None:
    with pytest.raises(ValueError, match="'telegram' is not a platform"):
        formats.format_of("telegram", "feed")


def test_a_post_type_a_platform_does_not_accept_is_refused() -> None:
    with pytest.raises(ValueError, match="'document' is not a post type on whatsapp"):
        formats.format_of("whatsapp", "document")


@pytest.mark.parametrize(
    ("platform", "post_type", "size"),
    [
        ("linkedin", "cover", (1200, 630)),
        ("whatsapp", "preview", (1200, 630)),
        ("instagram", "square", (1080, 1080)),
        ("x", "landscape", (1200, 675)),
        ("facebook", "feed", (1200, 630)),
        ("pinterest", "pin", (1000, 1500)),
        ("threads", "portrait", (1080, 1350)),
        ("bluesky", "cover", (1200, 630)),
        ("mastodon", "feed", (1200, 630)),
    ],
)
def test_a_new_network_post_type_has_the_shape_people_expect(
    platform: str, post_type: str, size: tuple[int, int]
) -> None:
    assert formats.format_of(platform, post_type).size == size
