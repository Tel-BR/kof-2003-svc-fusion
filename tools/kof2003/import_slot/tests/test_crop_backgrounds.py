"""Background colors of the crops: pure logic, no window needed."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from crop_backgrounds import CropBackgrounds, default_colors, from_hex, gradient, snap, to_hex

TEAM = (49, 180, 0)


def test_snap_lands_on_a_color_the_hardware_can_show():
    assert snap(snap((18, 52, 86))) == snap((18, 52, 86))
    assert snap((0, 0, 0)) == (0, 0, 0)
    assert snap((255, 255, 255)) == (255, 255, 255)


def test_hex_round_trip_and_bad_input():
    assert to_hex(from_hex("#0A141E")) == "#0A141E"
    for bad in ("0A141E", "#12345", "#GG0000", None, 5):
        with pytest.raises(ValueError):
            from_hex(bad)


def test_defaults_follow_the_team_color_and_portraits_fade_darker():
    assert default_colors("head", TEAM) == (snap(TEAM),)
    top, bottom = default_colors("victory", TEAM)
    assert top == snap(TEAM) and sum(bottom) < sum(top)


def test_gradient_runs_from_top_to_bottom_and_is_opaque():
    image = gradient((200, 0, 0), (0, 0, 100), (4, 11))
    assert image.size == (4, 11)
    assert image.getpixel((2, 0)) == (200, 0, 0, 255) and image.getpixel((2, 10)) == (0, 0, 100, 255)
    assert image.getpixel((0, 5)) == image.getpixel((3, 5)) == (100, 0, 50, 255)
    assert gradient((9, 9, 9), (9, 9, 9), (3, 1)).getpixel((1, 0)) == (9, 9, 9, 255)


def test_choices_override_the_defaults_per_fighter_and_kind(tmp_path):
    store = CropBackgrounds(tmp_path / "crop_backgrounds.json")
    store.set("guile", "victory", 1, (10, 20, 30), TEAM)
    assert store.colors("guile", "victory", TEAM)[0] == default_colors("victory", TEAM)[0]
    assert store.colors("guile", "victory", TEAM)[1] == snap((10, 20, 30))
    assert store.colors("guile", "order", TEAM) == default_colors("order", TEAM)
    assert store.colors("dhalsim", "victory", TEAM) == default_colors("victory", TEAM)
    store.reset("guile", "victory")
    assert store.colors("guile", "victory", TEAM) == default_colors("victory", TEAM)
    with pytest.raises(ValueError):
        store.set("guile", "head", 1, (0, 0, 0), TEAM)


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "crop_backgrounds.json"
    store = CropBackgrounds(path)
    store.set("chunli", "head", 0, (200, 30, 30), TEAM)
    store.set("chunli", "order", 0, (1, 2, 3), TEAM)
    store.save()
    loaded = CropBackgrounds.load(path)
    assert loaded.colors("chunli", "head", TEAM) == store.colors("chunli", "head", TEAM)
    assert loaded.colors("chunli", "order", TEAM) == store.colors("chunli", "order", TEAM)
    assert not (tmp_path / "crop_backgrounds.json.tmp").exists()


def test_missing_file_is_empty_and_a_bad_file_is_reported(tmp_path):
    assert CropBackgrounds.load(tmp_path / "nothing.json").chosen == {}
    bad = tmp_path / "bad.json"
    bad.write_text('{"guile": {"head": ["#12"]}}', encoding="utf-8")
    with pytest.raises(ValueError):
        CropBackgrounds.load(bad)
    bad.write_text("not json", encoding="utf-8")
    with pytest.raises(ValueError):
        CropBackgrounds.load(bad)
