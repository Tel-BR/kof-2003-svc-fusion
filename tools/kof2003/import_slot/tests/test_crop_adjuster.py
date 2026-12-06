"""Integration and regression test for CropAdjusterApp and Color Edit module."""
import os
from pathlib import Path
import sys
import tkinter as tk
from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from crop_adjuster import CropAdjusterApp, FIGHTERS, MODES, color_preview
from custom_palettes import neogeo_to_rgb5, rgb5_to_neogeo
from palette_library import PaletteLibrary


ROOT = Path(__file__).resolve().parents[4]
ASSETS = Path(os.environ.get("SVC_EDITOR_TEST_ASSETS", ROOT / "private"))
PROGRAM = ASSETS / "work/decryption-mame/results/svc-program-mame/maincpu.bin"
GRAPHICS = ASSETS / "work/decryption-mame/results/svc-assets-mame/sprites.bin"


@pytest.fixture
def headless_app():
    if not PROGRAM.exists() or not GRAPHICS.exists():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    try:
        app = CropAdjusterApp(assets_private=ASSETS)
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


def test_color_edit_loads_c_and_d_from_the_library_and_reopens(tmp_path, monkeypatch):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    red, blue = (0x4F00,) * 16, (0x100F,) * 16
    library = PaletteLibrary(tmp_path / "palette-library.json")
    library.save("guile", "Vermelha", red)
    library.save("guile", "Azul", blue)
    monkeypatch.setattr("crop_adjuster.messagebox.showinfo", lambda *args, **kwargs: None)
    monkeypatch.setattr("crop_adjuster.simpledialog.askstring", lambda *args, **kwargs: "Azul retocada")

    try:
        app = CropAdjusterApp(assets_private=ASSETS, palette_storage=tmp_path)
    except tk.TclError as exc:
        if "no display name" in str(exc):
            pytest.skip(f"Tkinter unavailable: {exc}")
        raise
    try:
        app.withdraw()
        app.mode_var.set("color")
        app.on_mode_changed()
        dialog = app.open_palette_library()
        dialog.preset.set("Vermelha")
        dialog.refresh_preview()
        assert dialog.preview_image is not None
        dialog.load_buttons["C"].invoke()
        dialog.preset.set("Azul")
        dialog.refresh_preview()
        dialog.load_buttons["D"].invoke()
        assert tuple(app.active_palettes["guile"]["C"]) == red
        assert tuple(app.active_palettes["guile"]["D"]) == blue
        dialog.destroy()
        app.select_color_index(1)
        app.on_slider_moved(0, 17)
        dialog = app.open_palette_library()
        dialog.save_button.invoke()
        dialog.destroy()
        app.save_current_profile()
        assert library.entries("guile")["Azul"] == blue
        assert neogeo_to_rgb5(library.entries("guile")["Azul retocada"][1])[0] == 17
    finally:
        app.destroy()

    reopened = CropAdjusterApp(assets_private=ASSETS, palette_storage=tmp_path)
    try:
        reopened.withdraw()
        assert tuple(reopened.active_palettes["guile"]["C"]) == red
        assert neogeo_to_rgb5(reopened.active_palettes["guile"]["D"][1])[0] == 17
    finally:
        reopened.destroy()


def test_preview_shows_the_native_dark_bit_and_transparent_index():
    sprite = Image.frombytes("P", (3, 1), bytes((0, 1, 2)))
    preview = color_preview(sprite, (0xFFFF, 0x0F00, 0x8F00), 1)
    assert preview.getpixel((0, 0))[3] == 0
    assert preview.getpixel((1, 0)) == (246, 4, 4, 255)
    assert preview.getpixel((2, 0)) == (242, 0, 0, 255)


def test_saving_one_fighter_keeps_the_other_and_says_it_is_not_yet_in_the_rehearsal(tmp_path, monkeypatch):
    """crop-adjuster-color-edit 01: one private store, per-fighter saves, disk write != publication."""
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    from custom_palettes import load_custom_palettes, save_custom_palettes

    guile = {"C": [0x0A80] + [0x8123] * 15, "D": [0x0A80] + [0x0456] * 15}
    save_custom_palettes({"guile": guile}, tmp_path / "custom_palettes.json")
    messages = []
    monkeypatch.setattr("crop_adjuster.messagebox.showinfo", lambda title, text, **kwargs: messages.append(text))
    try:
        app = CropAdjusterApp(assets_private=ASSETS, palette_storage=tmp_path)
    except tk.TclError as exc:
        pytest.skip(f"Tkinter unavailable: {exc}")
    try:
        app.withdraw()
        assert app.active_palettes["guile"]["C"] == guile["C"]
        assert app.active_palettes["guile"]["D"] == guile["D"]
        app.mode_var.set("color")
        app.on_mode_changed()
        app.current_fighter_idx = 1                      # Dhalsim
        app.set_color_variant("C")
        app.copy_palette_from("A")
        generated_d = list(app.active_palettes["dhalsim"]["D"])
        app.save_current_profile()
    finally:
        app.destroy()

    saved = load_custom_palettes(tmp_path / "custom_palettes.json", strict=True)
    assert saved["guile"] == guile
    assert saved["dhalsim"]["D"] == generated_d
    assert len(messages) == 1
    assert "disco" in messages[0] and "ainda não" in messages[0] and "Ensaio" in messages[0]
