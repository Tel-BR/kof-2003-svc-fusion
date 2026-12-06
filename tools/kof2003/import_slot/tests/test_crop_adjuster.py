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


# --- crop-adjuster-color-edit 02: group HSB editing, with synthetic colors -------------------

from custom_palettes import load_custom_palettes, neogeo_to_hex, neogeo_to_rgb24, save_custom_palettes
from group_hsb import shift_word

GROUP_C = [0x0A80, rgb5_to_neogeo(31, 0, 0), rgb5_to_neogeo(15, 0, 0, 1), rgb5_to_neogeo(4, 8, 24)] + [
    rgb5_to_neogeo(i, 31 - i, i // 2) for i in range(4, 16)
]
GROUP_D = [0x0A80] + [rgb5_to_neogeo(3, 20, 9)] * 15


def synthetic_app(tmp_path):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    path = tmp_path / "custom_palettes.json"
    if not path.exists():
        save_custom_palettes({"guile": {"C": GROUP_C, "D": GROUP_D}}, path)
    try:
        app = CropAdjusterApp(assets_private=ASSETS, palette_storage=tmp_path)
    except tk.TclError as exc:
        pytest.skip(f"Tkinter unavailable: {exc}")
    app.withdraw()
    app.mode_var.set("color")
    app.on_mode_changed()
    app.set_color_variant("C")
    return app


def assert_preview_matches(app, words, indices):
    """The Standing Idle preview shows each index in the hardware's RGB levels."""
    pixels = app.cached_idle["guile"].tobytes()
    width = app.cached_idle["guile"].width
    checked = [i for i in indices if i in pixels]
    assert checked, "none of these indices is drawn in the Standing Idle frame"
    for index in checked:
        spot = pixels.index(index)
        x, y = spot % width, spot // width
        assert app.color_preview_image.getpixel((x * 3, y * 3))[:3] == neogeo_to_rgb24(words[index])


def answer_pending(monkeypatch, answer):
    asked = []
    monkeypatch.setattr(
        "crop_adjuster.messagebox.askyesnocancel",
        lambda title, text, **kwargs: asked.append(text) or answer,
    )
    return asked


def test_click_selects_one_swatch_and_ctrl_click_adds_or_removes_it(tmp_path):
    app = synthetic_app(tmp_path)
    try:
        assert app.swatch_widgets[0].bind("<Control-Button-1>")
        app.select_color_index(3)
        app.select_color_index(5, add=True)
        app.select_color_index(7, add=True)
        app.select_color_index(5, add=True)
        assert app.selected_indices == (3, 7)
        assert app.selected_color_idx == 7
        marks = [str(box.cget("highlightbackground")) for box in app.swatch_widgets]
        assert marks[6] == app.SWATCH_FOCUS and marks[2] == app.SWATCH_GROUP
        assert marks[4] == marks[0] == app.SWATCH_IDLE
        app.select_color_index(7, add=True)
        app.select_color_index(3, add=True)          # the last swatch stays selected
        assert app.selected_indices == (3,)
        app.select_color_index(9)
        assert app.selected_indices == (9,)
        # Per-swatch RGB still edits the focused swatch only.
        app.on_slider_moved(1, 30)
        assert neogeo_to_rgb5(app.active_palettes["guile"]["C"][9])[1] == 30
        assert app.active_palettes["guile"]["C"][8] == GROUP_C[8]
    finally:
        app.destroy()


def test_group_hsb_previews_hardware_colors_live_and_keeps_everything_else(tmp_path):
    app = synthetic_app(tmp_path)
    try:
        app.select_color_index(1)
        app.select_color_index(2, add=True)
        app.select_color_index(3, add=True)
        app.set_group_hsb(120, 0, 0)
        words = app.active_palettes["guile"]["C"]
        assert words[1:4] == [shift_word(GROUP_C[i], 120) for i in (1, 2, 3)]
        assert neogeo_to_rgb5(words[1]) == (0, 31, 0) and neogeo_to_rgb5(words[2]) == (0, 15, 0)
        assert words[2] >> 15 == 1
        assert words[0] == GROUP_C[0] and words[4:] == GROUP_C[4:]
        assert app.active_palettes["guile"]["D"] == GROUP_D
        assert app.has_pending_adjustment()
        assert str(app.scale_r.cget("state")) == tk.DISABLED
        assert_preview_matches(app, words, (1, 2, 3))
        app.set_group_hsb(0, 0, 0)
        assert app.active_palettes["guile"]["C"] == GROUP_C
        assert not app.has_pending_adjustment()
    finally:
        app.destroy()


def test_apply_commits_the_group_and_cancel_restores_its_starting_values(tmp_path):
    app = synthetic_app(tmp_path)
    try:
        app.select_color_index(4)
        app.select_color_index(6, add=True)
        app.set_group_hsb(-90, 40, -25)
        app.cancel_group_adjustment()
        assert app.active_palettes["guile"]["C"] == GROUP_C
        assert app.group_hsb_values() == (0, 0, 0)
        assert str(app.scale_r.cget("state")) == tk.NORMAL

        app.set_group_hsb(-90, 40, -25)
        expected = list(app.active_palettes["guile"]["C"])
        app.apply_group_adjustment()
        assert app.active_palettes["guile"]["C"] == expected != GROUP_C
        assert app.group_hsb_values() == (0, 0, 0) and not app.has_pending_adjustment()
        # A new adjustment starts from the applied colours.
        app.set_group_hsb(30, 0, 0)
        assert app.active_palettes["guile"]["C"][4] == shift_word(expected[4], 30)
    finally:
        app.destroy()


def test_a_pending_adjustment_is_resolved_before_changing_fighter_variant_or_group(tmp_path, monkeypatch):
    app = synthetic_app(tmp_path)
    try:
        app.select_color_index(1)
        app.select_color_index(3, add=True)
        app.set_group_hsb(60, 0, 0)
        pending = list(app.active_palettes["guile"]["C"])

        asked = answer_pending(monkeypatch, None)        # keep adjusting
        app.cycle_fighter(1)
        app.set_color_variant("D")
        app.select_color_index(5)
        app.save_current_profile()
        assert len(asked) == 4
        assert app.current_fighter_idx == 0 and app.active_color_variant == "C"
        assert app.selected_indices == (1, 3) and app.active_palettes["guile"]["C"] == pending
        assert load_custom_palettes(tmp_path / "custom_palettes.json", strict=True)["guile"]["C"] == GROUP_C

        answer_pending(monkeypatch, False)               # discard, then switch
        app.set_color_variant("D")
        assert app.active_color_variant == "D"
        assert app.active_palettes["guile"]["C"] == GROUP_C and not app.has_pending_adjustment()

        app.select_color_index(2)
        app.set_group_hsb(0, 0, -50)
        answer_pending(monkeypatch, True)                # apply, then switch
        app.cycle_fighter(1)
        assert app.current_fighter_idx == 1
        assert app.active_palettes["guile"]["D"][2] == shift_word(GROUP_D[2], 0, 0, -50)
    finally:
        app.destroy()


def test_a_and_b_stay_read_only_for_group_edits(tmp_path):
    app = synthetic_app(tmp_path)
    try:
        app.set_color_variant("A")
        native = list(app.active_palettes["guile"]["A"])
        app.select_color_index(1)
        app.select_color_index(2, add=True)
        app.set_group_hsb(90, 0, 0)
        assert app.active_palettes["guile"]["A"] == native and not app.has_pending_adjustment()
        assert str(app.scale_hue.cget("state")) == tk.DISABLED
    finally:
        app.destroy()


def test_a_group_edit_is_saved_reset_and_reopened(tmp_path, monkeypatch):
    monkeypatch.setattr("crop_adjuster.messagebox.showinfo", lambda *args, **kwargs: None)
    app = synthetic_app(tmp_path)
    try:
        app.select_color_index(1)
        app.select_color_index(3, add=True)
        app.set_group_hsb(150, -30, 20)
        app.apply_group_adjustment()
        applied = list(app.active_palettes["guile"]["C"])
        app.save_current_profile()
        app.set_group_hsb(-40, 0, 0)                     # pending, then Reset drops it
        app.reset_current_mode()
        assert app.active_palettes["guile"]["C"] == applied and not app.has_pending_adjustment()
    finally:
        app.destroy()

    saved = load_custom_palettes(tmp_path / "custom_palettes.json", strict=True)
    assert saved["guile"] == {"C": applied, "D": GROUP_D}
    reopened = synthetic_app(tmp_path)
    try:
        assert reopened.active_palettes["guile"]["C"] == applied
        assert reopened.active_palettes["guile"]["D"] == GROUP_D
        reopened.select_color_index(1)
        reopened.refresh_display()
        assert reopened.swatch_widgets[0].cget("bg").upper() == neogeo_to_hex(applied[1]).upper()
        assert_preview_matches(reopened, applied, range(1, 16))
    finally:
        reopened.destroy()
