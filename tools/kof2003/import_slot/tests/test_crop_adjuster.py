"""Integration and regression test for CropAdjusterApp and Color Edit module."""
from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from crop_adjuster import CropAdjusterApp, FIGHTERS, MODES
from custom_palettes import neogeo_to_rgb5, rgb5_to_neogeo


ROOT = Path(__file__).resolve().parents[4]
PROGRAM = ROOT / "private/work/decryption-mame/results/svc-program-mame/maincpu.bin"
GRAPHICS = ROOT / "private/work/decryption-mame/results/svc-assets-mame/sprites.bin"


@pytest.fixture(scope="module")
def headless_app():
    if not PROGRAM.exists() or not GRAPHICS.exists():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    try:
        app = CropAdjusterApp()
        app.withdraw()
        yield app
        app.destroy()
    except Exception as e:
        pytest.skip(f"Tkinter environment not available: {e}")


def test_crop_adjuster_modes(headless_app):
    app = headless_app
    mode_keys = [k for k, _ in MODES]
    assert "color" in mode_keys
    assert "head" in mode_keys
    assert "victory" in mode_keys
    assert "order" in mode_keys

    for mode in mode_keys:
        app.mode_var.set(mode)
        app.on_mode_changed()
        assert app.current_mode == mode


def test_color_edit_palette_manipulation(headless_app):
    app = headless_app
    app.mode_var.set("color")
    app.on_mode_changed()

    fighter_key = FIGHTERS[0][0]  # guile
    app.set_color_variant("C")
    assert app.active_color_variant == "C"

    # Copy from A
    app.copy_palette_from("A")
    words_a = app.active_palettes[fighter_key]["A"]
    words_c = app.active_palettes[fighter_key]["C"]
    assert words_c == words_a

    # Select color index 2 and tweak red channel
    app.select_color_index(2)
    assert app.selected_color_idx == 2

    # Move slider
    app.on_slider_moved(0, 25)
    r5, g5, b5 = neogeo_to_rgb5(app.active_palettes[fighter_key]["C"][2])
    assert r5 == 25
