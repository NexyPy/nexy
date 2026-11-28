"""The media of a COM item is drawn from text, at the sizes the brand pins."""

from __future__ import annotations

import html
import importlib.util
import sys
import types
from pathlib import Path

import pytest
from PIL import Image, ImageChops

SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "make_com_media.py"


def _load() -> types.ModuleType:
    spec = importlib.util.spec_from_file_location("make_com_media", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["make_com_media"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(name="media")
def media_fixture() -> types.ModuleType:
    return _load()


def test_a_terminal_capture_is_a_sixteen_by_nine_image(
    media: types.ModuleType, tmp_path: Path
) -> None:
    spec = media.SPECS["2026-11-page-in-1-6-ms"]
    media.draw(spec, tmp_path)
    with Image.open(tmp_path / "image.png") as image:
        assert (image.width, image.height) == (1200, 675)


def test_a_blog_cover_is_the_open_graph_size(media: types.ModuleType, tmp_path: Path) -> None:
    spec = media.SPECS["2026-11-why-a-file-is-a-route"]
    media.draw(spec, tmp_path)
    with Image.open(tmp_path / "cover.png") as image:
        assert (image.width, image.height) == (1200, 630)


def test_a_carousel_is_one_card_per_idea(media: types.ModuleType, tmp_path: Path) -> None:
    spec = media.SPECS["2026-11-six-routes"]
    names = media.draw(spec, tmp_path)
    assert len(names) == len(spec.cards) == 6


def test_every_card_is_four_by_five(media: types.ModuleType, tmp_path: Path) -> None:
    spec = media.SPECS["2026-11-six-routes"]
    media.draw(spec, tmp_path)
    with Image.open(tmp_path / "carousel" / "01.png") as image:
        assert (image.width, image.height) == (1080, 1350)


def test_the_ground_of_a_card_can_be_chosen(media: types.ModuleType, tmp_path: Path) -> None:
    spec = media.SPECS["2026-11-six-routes"]
    media.draw(spec, tmp_path / "paper", "paper")
    media.draw(spec, tmp_path / "signal", "signal")
    with (
        Image.open(tmp_path / "paper" / "carousel" / "01.png") as paper,
        Image.open(tmp_path / "signal" / "carousel" / "01.png") as signal,
    ):
        assert paper.getpixel((0, 0)) != signal.getpixel((0, 0))


def test_a_card_carries_its_headline(media: types.ModuleType) -> None:
    spec = media.SPECS["2026-11-six-routes"]
    markup = media._card(spec.cards[0], 0, len(spec.cards), spec, "paper")
    assert html.escape(spec.cards[0].headline) in markup


def test_every_item_slug_is_a_folder_name_com_accepts(media: types.ModuleType) -> None:
    from sites.shared.social import com

    # The repository banner is not a COM item, so it keeps a name of its own.
    assert all(com.SLUG.match(slug) for slug in media.SPECS if slug != "repo-banner")


def test_a_card_can_be_drawn_at_a_tiktok_photo_size(
    media: types.ModuleType, tmp_path: Path
) -> None:
    spec = media.SPECS["2026-11-six-routes"]
    media.draw(spec, tmp_path, platform="tiktok", post_type="photo")
    with Image.open(tmp_path / "carousel" / "01.png") as image:
        assert (image.width, image.height) == (1080, 1920)


def test_a_card_can_be_drawn_at_a_whatsapp_feed_size(
    media: types.ModuleType, tmp_path: Path
) -> None:
    spec = media.SPECS["2026-11-six-routes"]
    media.draw(spec, tmp_path, platform="whatsapp", post_type="feed")
    with Image.open(tmp_path / "carousel" / "01.png") as image:
        assert (image.width, image.height) == (1080, 1080)


def test_a_wide_image_can_be_drawn_for_a_linkedin_feed(
    media: types.ModuleType, tmp_path: Path
) -> None:
    spec = media.SPECS["2026-11-page-in-1-6-ms"]
    media.draw(spec, tmp_path, platform="linkedin", post_type="feed")
    with Image.open(tmp_path / "image.png") as image:
        assert (image.width, image.height) == (1200, 675)


def test_a_post_type_a_platform_does_not_accept_is_refused(
    media: types.ModuleType, tmp_path: Path
) -> None:
    spec = media.SPECS["2026-11-six-routes"]
    with pytest.raises(ValueError, match="'story' is not a post type on linkedin"):
        media.draw(spec, tmp_path, platform="linkedin", post_type="story")


def test_the_command_accepts_a_platform_and_a_post_type(media: types.ModuleType) -> None:
    args = media._parser().parse_args(
        ["--slug", "2026-11-six-routes", "--platform", "whatsapp", "--post-type", "status"]
    )
    assert (args.platform, args.post_type) == ("whatsapp", "status")


def test_the_format_pattern_is_written_on_the_card(media: types.ModuleType) -> None:
    spec = media.SPECS["2026-11-six-routes"]
    sheets = media._sheets(spec, "paper", media.format_of("whatsapp", "status"))
    assert 'class="pattern-rules' in sheets[0].markup


def test_two_patterns_change_the_rendered_ground(media: types.ModuleType, tmp_path: Path) -> None:
    spec = media.SPECS["2026-11-page-in-1-6-ms"]
    media.draw(spec, tmp_path / "grid", platform="bluesky", post_type="feed")
    media.draw(spec, tmp_path / "rules", platform="twitter", post_type="feed")
    with (
        Image.open(tmp_path / "grid" / "image.png") as grid,
        Image.open(tmp_path / "rules" / "image.png") as rules,
    ):
        assert ImageChops.difference(grid, rules).getbbox() is not None
