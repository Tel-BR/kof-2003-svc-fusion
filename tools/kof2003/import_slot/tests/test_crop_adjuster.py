"""Integration and regression test for CropAdjusterApp and Color Edit module."""
import os
from pathlib import Path
import sys
import tkinter as tk
from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from crop_adjuster import ACCENT, CropAdjusterApp, FIGHTERS, MODES, color_preview
from editor_harness import open_editor, set_crops
from custom_palettes import neogeo_to_rgb5, rgb5_to_neogeo
from palette_library import PaletteLibrary


ROOT = Path(__file__).resolve().parents[4]
ASSETS = Path(os.environ.get("SVC_EDITOR_TEST_ASSETS", ROOT / "private"))
PROGRAM = ASSETS / "work/decryption-mame/results/svc-program-mame/maincpu.bin"
GRAPHICS = ASSETS / "work/decryption-mame/results/svc-assets-mame/sprites.bin"


@pytest.fixture
def headless_app():
    app = open_editor()
    try:
        yield app
    finally:
        app.destroy()


def test_three_tabs_replace_the_mode_row(headless_app):
    app = headless_app
    assert [label for _, label in MODES] == ["Grade", "Retratos", "Cores"]
    assert [app.tabs.tab(frame, "text") for frame in app.tabs.tabs()] == [label for _, label in MODES]
    assert not hasattr(app, "mode_var")

    for mode, _ in MODES:
        assert app.select_tab(mode)
        assert app.current_mode == mode
        assert app.tabs.select() == str(app.tab_frames[mode])


def test_the_mode_key_cycles_the_tabs_in_order(headless_app):
    app = headless_app
    seen = []
    for _ in MODES:
        app.cycle_mode()
        seen.append(app.current_mode)
        assert app.tabs.select() == str(app.tab_frames[app.current_mode])
    assert seen == ["portrait", "color", "head"]


def test_a_click_on_a_tab_opens_the_same_task_as_select_tab(headless_app):
    app = headless_app
    app.tabs.select(app.tab_frames["portrait"])      # what a click does
    app.on_tab_changed()
    assert app.current_mode == "portrait"


def test_labels_are_plain_text_without_emoji(headless_app):
    app = headless_app
    for mode, _ in MODES:
        app.select_tab(mode)
        app.update_idletasks()
        for widget in walk(app):
            if isinstance(widget, (tk.Label, tk.Button, tk.Radiobutton, tk.LabelFrame)):
                text = str(widget.cget("text"))
                assert all(ord(ch) < 0x2190 or ch in "…•—×" for ch in text), text   # no arrows, ticks, pictographs
    app.select_tab("color")
    app.select_color_index(1)
    app.select_color_index(2, add=True)
    assert [box.cget("text") for box in app.swatch_widgets[:3]] == ["+1", "[2]", "#3"]


def walk(widget):
    yield widget
    for child in widget.winfo_children():
        yield from walk(child)


def test_colors_tab_gives_the_sprite_the_room_and_crop_tabs_keep_their_panel(headless_app):
    from crop_adjuster import COLOR_PANEL_WIDTH, CROP_PANEL_WIDTH
    app = headless_app
    app.select_tab("head")
    assert int(app.right_box.cget("width")) == CROP_PANEL_WIDTH
    app.select_tab("color")
    assert int(app.right_box.cget("width")) == COLOR_PANEL_WIDTH
    assert COLOR_PANEL_WIDTH > CROP_PANEL_WIDTH
    assert app.color_panel.winfo_manager() == "pack" and app.crop_panel.winfo_manager() == ""


def test_the_colors_sprite_zooms_to_fit_its_canvas(headless_app):
    app = headless_app
    app.select_tab("color")
    idle = app.cached_idle["guile"]
    assert app.color_sprite_scale(idle) == 3          # canvas not on screen yet
    app.source_canvas.config(width=900, height=640)
    app.deiconify()
    app.update()
    fitted = app.color_sprite_scale(idle)
    assert fitted >= 3
    assert idle.width * fitted <= app.source_canvas.winfo_width()
    assert idle.height * fitted <= app.source_canvas.winfo_height()


def test_arrow_keys_still_move_the_crop_on_each_crop_tab(headless_app):
    app = headless_app
    set_crops(app, "guile", head=(10, 10, 22, 14), victory_x=40, order_x=20)
    app.select_tab("head")
    app.on_arrow_key(1, 0)
    app.on_shift_arrow_key(0, 5)
    assert app.profiles["guile"]["head_crop"] == (11, 15, 22, 14)
    app.select_tab("portrait")
    app.choose_portrait("victory")
    app.on_arrow_key(1, 0)
    app.on_shift_arrow_key(5, 0)
    assert app.profiles["guile"]["victory_crop_x"] == 46
    assert app.profiles["guile"]["order_crop_x"] == 20
    app.choose_portrait("order")
    app.on_arrow_key(-1, 0)
    assert app.profiles["guile"]["order_crop_x"] == 19
    assert app.profiles["guile"]["victory_crop_x"] == 46


def test_the_portraits_tab_shows_both_crops_and_the_buttons_follow_the_choice(headless_app):
    from crop_adjuster import ACCENT
    app = headless_app
    app.select_tab("portrait")
    assert app.kind_bar.winfo_manager() == "pack"
    app.choose_portrait("order")
    assert app.crop_kind == "order"
    assert app.kind_buttons["order"].cget("bg") == ACCENT
    assert app.kind_buttons["victory"].cget("bg") != ACCENT
    assert "Retrato grande" in app.info_label.cget("text") and "Retrato de ordem" in app.info_label.cget("text")
    with pytest.raises(ValueError):
        app.choose_portrait("head")
    app.select_tab("head")
    assert app.crop_kind == "head" and app.kind_bar.winfo_manager() == ""


def test_the_fighter_and_save_share_the_row_of_the_tabs(headless_app):
    app = headless_app
    header = app.tabs.master
    assert app.fighter_combo.master.master is header


def test_the_selected_tab_keeps_the_size_of_the_others(headless_app):
    from tkinter import ttk
    style = ttk.Style(app := headless_app)
    name = "Editor.TNotebook.Tab"
    assert str(style.lookup(name, "padding", ["selected"])) == str(style.lookup(name, "padding", []))


def test_restore_reloads_the_saved_crop_on_a_crop_tab(headless_app):
    app = headless_app
    saved = dict(app.profiles["guile"])
    set_crops(app, "guile", head=(1, 1, 22, 14), victory_x=3, order_x=4)
    app.select_tab("portrait")
    app.choose_portrait("victory")
    app.reset_current_mode()
    assert app.profiles["guile"]["victory_crop_x"] == saved["victory_crop_x"]
    assert app.profiles["guile"]["head_crop"] == saved["head_crop"]


def test_a_pending_group_adjustment_keeps_the_colors_tab_when_cancelled(headless_app, monkeypatch):
    app = headless_app
    app.select_tab("color")
    app.set_color_variant("C")
    app.set_group_hsb(90, 0, 0)
    monkeypatch.setattr("crop_adjuster.messagebox.askyesnocancel", lambda *a, **k: None)
    assert app.select_tab("head") is False
    assert app.current_mode == "color"
    assert app.tabs.select() == str(app.tab_frames["color"])
    monkeypatch.setattr("crop_adjuster.messagebox.askyesnocancel", lambda *a, **k: False)
    assert app.select_tab("head") is True
    assert app.current_mode == "head"


def test_color_edit_palette_manipulation(headless_app):
    app = headless_app
    app.select_tab("color")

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

    app = open_editor(tmp_path)
    try:
        app.select_tab("color")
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

    reopened = open_editor(tmp_path)
    try:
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
    app = open_editor(tmp_path)
    try:
        assert app.active_palettes["guile"]["C"] == guile["C"]
        assert app.active_palettes["guile"]["D"] == guile["D"]
        app.select_tab("color")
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
    app = open_editor(tmp_path)
    app.select_tab("color")
    app.set_color_variant("C")
    return app


def assert_preview_matches(app, words, indices):
    """The Standing Idle preview shows each index in the hardware's RGB levels."""
    pixels = app.cached_idle["guile"].tobytes()
    width = app.cached_idle["guile"].width
    scale = app.color_sprite_scale(app.cached_idle["guile"])
    checked = [i for i in indices if i in pixels]
    assert checked, "none of these indices is drawn in the Standing Idle frame"
    for index in checked:
        spot = pixels.index(index)
        x, y = spot % width, spot // width
        assert app.color_preview_image.getpixel((x * scale, y * scale))[:3] == neogeo_to_rgb24(words[index])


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
        assert str(app.scale_r.cget("state")) == tk.DISABLED   # two swatches: RGB would make them equal
        app.select_only_focus()
        assert str(app.scale_r.cget("state")) == tk.NORMAL
        app.select_color_index(4)
        app.select_color_index(6, add=True)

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


# --- Colors tab: one block of sliders at a time, any group of swatches -------------------------

def test_the_colors_tab_shows_one_block_of_sliders_and_they_fit_the_window(tmp_path):
    app = synthetic_app(tmp_path)
    try:
        app.deiconify()
        app.update()
        app.select_color_index(3)
        app.update()
        assert app.adjust_mode == "rgb" and app.rgb_box.winfo_ismapped() and not app.hsb_box.winfo_ismapped()
        floor = app.right_box.winfo_rooty() + app.right_box.winfo_height()
        for scale in (app.scale_r, app.scale_g, app.scale_b):
            assert scale.winfo_ismapped() and scale.winfo_rooty() + scale.winfo_height() <= floor
        app.select_color_index(5, add=True)
        app.update()
        assert app.adjust_mode == "hsb" and app.hsb_box.winfo_ismapped() and not app.rgb_box.winfo_ismapped()
        for scale in app.hsb_scales:
            assert scale.winfo_ismapped() and scale.winfo_rooty() + scale.winfo_height() <= floor
    finally:
        app.destroy()


def test_selecting_several_swatches_turns_rgb_off_and_one_swatch_turns_it_back(tmp_path):
    app = synthetic_app(tmp_path)
    try:
        app.select_color_index(2)
        app.multi_select_var.set(True)                    # "Selecionar várias cores": no Ctrl needed
        app.select_color_index(4, add=app.multi_select_var.get())
        app.select_color_index(7, add=app.multi_select_var.get())
        assert app.selected_indices == (2, 4, 7)
        assert str(app.scale_r.cget("state")) == tk.DISABLED
        assert str(app.adjust_buttons["rgb"].cget("state")) == tk.DISABLED
        before = list(app.active_palettes["guile"]["C"])
        app.on_slider_moved(0, 31)                       # RGB would turn all three the same: refused
        app.nudge_active_slider(1)
        assert app.active_palettes["guile"]["C"] == before
        app.set_adjust_mode("rgb")
        assert app.adjust_mode == "hsb"
        app.select_color_index(4, add=True)               # deselect one, still a group
        assert app.selected_indices == (2, 7)
        app.select_only_focus()
        assert len(app.selected_indices) == 1 and app.adjust_mode == "rgb"
        assert str(app.scale_r.cget("state")) == tk.NORMAL
        app.select_all_colors()
        assert app.selected_indices == tuple(range(1, 16)) and app.adjust_mode == "hsb"
    finally:
        app.destroy()


def test_a_group_built_by_hand_takes_hsb_without_being_saved(tmp_path):
    app = synthetic_app(tmp_path)
    try:
        for index in (1, 5, 9):
            app.select_color_index(index, add=index != 1)
        app.set_group_hsb(60, 0, 0)
        app.apply_group_adjustment()
        words = app.active_palettes["guile"]["C"]
        assert [words[i] for i in (1, 5, 9)] == [shift_word(GROUP_C[i], 60) for i in (1, 5, 9)]
        assert [words[i] for i in (2, 3, 4)] == [GROUP_C[i] for i in (2, 3, 4)]
        assert not hasattr(app, "saved_groups")
    finally:
        app.destroy()


# --- backgrounds of the crops -----------------------------------------------------------------

def test_background_choice_is_snapped_drawn_and_reset(headless_app):
    from crop_backgrounds import to_hex, snap
    app = headless_app
    app.select_tab("head")
    default = app.background_colors("guile", "head")
    app.set_background(0, "#123456")
    chosen = app.background_colors("guile", "head")[0]
    assert chosen == snap((0x12, 0x34, 0x56)) and chosen != default[0]
    assert app.bg_buttons[0].cget("bg") == to_hex(chosen)
    app.select_tab("portrait")
    app.choose_portrait("order")
    app.set_background(0, "#FF0000")
    app.set_background(1, "#0000FF")
    top, bottom = app.background_colors("guile", "order")
    assert top[0] > 200 and bottom[2] > 200
    assert app.background_colors("guile", "victory") != (top, bottom)
    assert [str(b.winfo_manager()) for b in app.bg_buttons] == ["pack", "pack"]
    app.reset_background()
    assert app.background_colors("guile", "order") == app.backgrounds.colors("guile", "order", app.team_rgb("guile"))
    assert app.background_colors("guile", "head")[0] == chosen            # the head keeps its own
    app.select_tab("head")
    assert [str(b.winfo_manager()) for b in app.bg_buttons] == ["pack", ""]


def test_the_head_preview_uses_the_chosen_background(headless_app):
    from crop_backgrounds import snap
    app = headless_app
    app.select_tab("head")
    app.set_background(0, "#C81E1E")
    expected = snap((0xC8, 0x1E, 0x1E))
    items = app.source_canvas.find_all()
    fills = [app.source_canvas.itemcget(i, "fill") for i in items if app.source_canvas.type(i) == "rectangle"]
    assert "#%02X%02X%02X" % expected in fills


def test_saved_backgrounds_come_back_when_the_editor_reopens(tmp_path, monkeypatch):
    monkeypatch.setattr("crop_adjuster.messagebox.showinfo", lambda *a, **k: None)
    app = open_editor(tmp_path)
    try:
        app.select_tab("portrait")
        app.choose_portrait("victory")
        app.set_background(0, "#204060")
        app.set_background(1, "#802010")
        chosen = app.background_colors("guile", "victory")
        app.backgrounds.save(app.backgrounds_path)        # what Save writes beside the crops
    finally:
        app.destroy()
    reopened = open_editor(tmp_path)
    try:
        assert reopened.background_colors("guile", "victory") == chosen
    finally:
        reopened.destroy()


def test_palette_tiles_replace_the_radios_and_open_each_palette(tmp_path):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    app = open_editor(tmp_path)
    try:
        app.select_tab("color")
        assert set(app.variant_tiles) == {"A", "B", "C", "D"}
        app.open_variant("D")
        assert app.active_color_variant == "D"
        tile, _, caption = app.variant_tiles["D"]
        assert str(tile.cget("highlightbackground")) == ACCENT
        assert str(app.variant_tiles["C"][0].cget("highlightbackground")) != ACCENT
        app.open_variant("A")
        assert app.btn_revert_default.cget("state") == "disabled"
    finally:
        app.destroy()


def test_revert_to_default_asks_first_and_copies_a_into_c_and_b_into_d(tmp_path, monkeypatch):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    app = open_editor(tmp_path)
    try:
        app.select_tab("color")
        palettes = app.active_palettes["guile"]
        palettes["C"] = [0x4F00] * 16
        palettes["D"] = [0x100F] * 16
        app.open_variant("C")
        monkeypatch.setattr("crop_adjuster.messagebox.askyesno", lambda *a, **k: False)
        app.revert_palette_to_default()
        assert palettes["C"] == [0x4F00] * 16  # declined: nothing changes
        monkeypatch.setattr("crop_adjuster.messagebox.askyesno", lambda *a, **k: True)
        app.revert_palette_to_default()
        assert palettes["C"] == palettes["A"]
        app.open_variant("D")
        app.revert_palette_to_default()
        assert palettes["D"] == palettes["B"]
    finally:
        app.destroy()


def test_library_dialog_is_a_gallery_of_thumbnails(tmp_path):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    library = PaletteLibrary(tmp_path / "palette-library.json")
    library.save("guile", "Vermelha", (0x4F00,) * 16)
    library.save("guile", "Azul", (0x100F,) * 16)
    app = open_editor(tmp_path)
    try:
        app.select_tab("color")
        dialog = app.open_palette_library()
        assert set(dialog.tiles) == {"Vermelha", "Azul"}
        dialog.select("Azul")
        assert dialog.preset.get() == "Azul"
        app.open_variant("D")
        dialog.select_and_load("Vermelha")
        assert tuple(app.active_palettes["guile"]["D"]) == (0x4F00,) * 16
        dialog.destroy()
    finally:
        app.destroy()


def test_each_crop_keeps_its_own_background_and_reset_only_clears_the_open_one(tmp_path):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    import crop_backgrounds
    app = open_editor(tmp_path)
    try:
        app.select_tab("head")
        app.set_background(0, "#C81E1E")
        app.select_tab("portrait")
        app.choose_portrait("victory")
        app.set_background(0, "#204060")
        app.choose_portrait("order")
        app.set_background(1, "#802010")
        assert app.background_colors("guile", "head")[0] == crop_backgrounds.snap((200, 30, 30))
        assert app.background_colors("guile", "victory")[0] == crop_backgrounds.snap((32, 64, 96))
        assert app.background_colors("guile", "order")[0] != app.background_colors("guile", "victory")[0]
        app.reset_background()
        assert app.background_colors("guile", "order") == crop_backgrounds.default_colors("order", app.team_rgb("guile"))
        assert app.background_colors("guile", "victory")[0] == crop_backgrounds.snap((32, 64, 96))
    finally:
        app.destroy()


def test_sprite_rgba_makes_index_zero_transparent_in_every_layer():
    from crop_adjuster import sprite_rgba
    sprite = Image.frombytes("P", (3, 1), bytes((0, 1, 2)))
    rgba = sprite_rgba(sprite, [9, 9, 9, 10, 20, 30, 40, 50, 60])
    assert rgba.getpixel((0, 0))[3] == 0
    assert rgba.getpixel((1, 0)) == (10, 20, 30, 255)
    assert rgba.getpixel((2, 0)) == (40, 50, 60, 255)


def test_chosen_background_shows_behind_the_sprite_and_both_victory_layers_are_drawn(tmp_path):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    app = open_editor(tmp_path)
    try:
        profile = app.profiles["guile"]
        app.set_background(0, "#FF0000", kind="victory")
        app.set_background(1, "#FF0000", kind="victory")
        image = app.portrait_composite("guile", profile, profile["victory_crop_x"], (112, 128), app.background_colors("guile", "victory"))
        assert image.getpixel((0, 0))[:3] != (0, 0, 0)  # the gradient, not an opaque layer, is at the corner
        bare = app.portrait_composite("guile", profile, profile["victory_crop_x"], (112, 128))
        assert bare.getbbox() is not None and bare.getpixel((0, 0))[3] == 0  # no backdrop: the corner is empty
    finally:
        app.destroy()


def test_shift_click_selects_the_range_and_ctrl_shift_adds_it(tmp_path):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    app = open_editor(tmp_path)
    try:
        app.select_tab("color")
        app.select_color_index(3)
        app.select_color_range(7)
        assert app.selected_indices == (3, 4, 5, 6, 7)
        app.select_color_range(1)  # the anchor stays the plain click
        assert app.selected_indices == (1, 2, 3)
        app.select_color_index(10)
        app.select_color_range(12, keep=True)
        assert app.selected_indices == (1, 2, 3, 10, 11, 12)
    finally:
        app.destroy()


def test_big_swatch_opens_the_picker_and_sets_the_console_color(tmp_path, monkeypatch):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    app = open_editor(tmp_path)
    try:
        app.select_tab("color")
        app.open_variant("C")
        app.select_color_index(2)
        monkeypatch.setattr(app, "ask_color", lambda initial, title: "#F80000")
        app.choose_swatch_color()
        r5, g5, b5 = neogeo_to_rgb5(app.active_palettes["guile"]["C"][2])
        assert r5 >= 30 and g5 == 0 and b5 == 0
        app.open_variant("A")
        before = list(app.active_palettes["guile"]["A"])
        app.choose_swatch_color()
        assert app.active_palettes["guile"]["A"] == before
    finally:
        app.destroy()


def test_slider_handle_is_not_the_panel_color(tmp_path):
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")
    from crop_adjuster import BG_PANEL
    app = open_editor(tmp_path)
    try:
        for scale in (app.scale_r, app.scale_g, app.scale_b, *app.hsb_scales):
            assert str(scale.cget("bg")).upper() != BG_PANEL.upper()
            assert str(scale.cget("troughcolor")).upper() != str(scale.cget("bg")).upper()
    finally:
        app.destroy()
