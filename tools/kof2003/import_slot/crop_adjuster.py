"""Interactive keyboard-driven crop adjuster and Color Edit tool for KOF 2003 selection artwork.

Allows the owner to interactively adjust and fine-tune character artwork crops:
1. Grid cell head crop (22x14 px) over the idle standing animation.
2. Large portrait crop X (112x128 px) over victory illustration.
3. Order portrait crop X (32x112 px) over victory illustration.
4. Color Edit (C and D): customize the two extra color palettes for KOF 2003 (buttons C and D)
   with live sprite preview and native Neo Geo 5-bit RGB sliders (0..31).

Controls:
- Arrow keys (Up, Down, Left, Right):
  • In Crop Modes: Move crop by 1 px (Shift: 5 px)
  • In Color Edit: Left/Right adjusts active RGB slider (Shift: 5 steps), Up/Down switches R/G/B channel
- Color Edit selection: click a swatch (or the sprite) to select one color; Ctrl+click adds or
  removes it from the group. The HSB sliders shift hue, saturation and brightness of the whole
  group from its starting colors; Apply keeps the adjustment, Cancel or Esc restores it.
- 1 / 2 / 3 or PageUp / PageDown: Switch character (Guile, Dhalsim, Chun-Li)
- Tab: Switch tab (Grade, Retratos, Cores). G / O: choose the large or the order portrait crop
- Ctrl+S or Enter or Save button: Save current crop or the current fighter's private C/D palettes
"""
from __future__ import annotations

import argparse
import importlib
from pathlib import Path
import re
import sys
import tkinter as tk
from dataclasses import replace
from tkinter import filedialog, messagebox, simpledialog, ttk

from PIL import Image, ImageTk

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIVATE = ROOT / "private"
sys.path.insert(0, str(HERE))

from svc_extract import load_svc_rom
from selection_source import render_idle, render_idle_frames, render_frame, _aligned_crop, PALETTE_BASE
from selection_theme import get_theme, style_grid_cell, style_portrait_layers, style_order_layers, neogeo_to_rgb, rgb_to_neogeo
import color_picker
import crop_backgrounds
from crop_backgrounds import CropBackgrounds
from custom_palettes import (
    rgb5_to_neogeo,
    neogeo_to_rgb5,
    neogeo_to_rgb24,
    neogeo_to_hex,
    words_to_rgb_flat,
    lock_palette_file,
    load_custom_palettes,
    save_custom_palettes,
    get_fighter_all_palettes,
    PALETTES_JSON,
)
from palette_library import PaletteLibrary
from group_hsb import GroupAdjustment, HUE_LIMIT, LEVEL_LIMIT, is_neutral

FIGHTERS = [
    ("guile", "Guile (Slot $30)"),
    ("dhalsim", "Dhalsim (Slot $31)"),
    ("chunli", "Chun-Li (Slot $32)"),
]

# One tab per task; the key is the editor's mode, the label is the tab text. The large and the
# order portrait share one tab because they crop the same sprite (see portrait_kind).
MODES = [
    ("head", "Grade"),
    ("portrait", "Retratos"),
    ("color", "Cores"),
]

# Width of the right-hand panel: the crop tabs keep it narrow, the Colors tab gives the
# controls room and leaves the rest of the window to the sprite.
CROP_PANEL_WIDTH = 410
COLOR_PANEL_WIDTH = 470

# Dark theme: three surface levels, one accent. Text on every surface is at least 4.5:1.
BG_WINDOW = "#15151A"     # window
BG_PANEL = "#1E1E25"      # content surfaces
BG_RAISED = "#2B2B35"     # buttons, selected tab, fields
BG_BAR = "#1A1A20"        # status bar
CANVAS_BG = "#0F0F13"     # sprite stage
BORDER = "#34343F"
FG_TEXT = "#ECEDF1"
FG_MUTED = "#A9AEBB"
ACCENT = "#4ADE80"
ACCENT_TEXT = "#06240F"   # text on the accent
CROP_ACTIVE = "#38BDF8"
CROP_IDLE = "#8B93A5"

FONT_UI = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_TAB = ("Segoe UI", 11, "bold")
FONT_MONO = ("Consolas", 11, "bold")
SLIDER_TRACK = "#3A3A47"  # the groove of every slider: lighter than the panel so the handle and the groove read
VARIANT_THUMB = (84, 84)  # largest size of a palette thumbnail in the Colors tab

# Both portrait crops come from the same victory illustration: (profile key, width, height, name).
PORTRAIT_CROPS = {
    "victory": ("victory_crop_x", 112, 128, "Retrato grande"),
    "order": ("order_crop_x", 32, 112, "Retrato de ordem"),
}


def sprite_rgba(image, rgb_flat):
    """A palette sprite in the colors of ``rgb_flat`` with index 0 transparent, as the game draws it."""
    colored = image.copy()
    colored.putpalette(list(rgb_flat) + [0] * (768 - len(rgb_flat)))
    rgba = colored.convert("RGBA")
    rgba.putalpha(Image.frombytes("L", image.size, bytes(255 if value else 0 for value in image.tobytes())))
    return rgba


def styled_scale(parent, color, **options):
    """A horizontal slider whose handle (the widget's bg) is ``color`` and whose groove is visible."""
    return tk.Scale(
        parent, orient=tk.HORIZONTAL, showvalue=0, bg=color, activebackground=lighten(color), troughcolor=SLIDER_TRACK,
        highlightthickness=0, bd=0, sliderrelief=tk.FLAT, sliderlength=22, width=14, **options,
    )


def lighten(hex_color: str, amount: float = 0.14) -> str:
    """The hover shade of a '#RRGGBB' color."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(round(c + (255 - c) * amount) for c in (r, g, b))


class CropAdjusterApp(tk.Tk):
    # Swatch borders: the focused swatch (RGB sliders), the rest of the group, unselected.
    SWATCH_FOCUS = "#F59E0B"
    SWATCH_GROUP = "#38BDF8"
    SWATCH_IDLE = BG_PANEL

    def __init__(self, *, assets_private: Path = PRIVATE, palette_storage: Path | None = None):
        super().__init__()
        self.title("KOF 2003 e SVC - Ajustador de Recorte e Cores")
        self.geometry("1280x880")
        self.minsize(1000, 780)
        self.configure(bg=BG_WINDOW)

        self.assets_private = assets_private
        results = assets_private / "work/decryption-mame/results"
        self.program_path = results / "svc-program-mame/maincpu.bin"
        self.graphics_path = results / "svc-assets-mame/sprites.bin"

        if not self.program_path.exists() or not self.graphics_path.exists():
            messagebox.showerror(
                "ROMs Ausentes",
                f"ROMs descriptografadas do SVC não encontradas em:\n{self.program_path.parent}\n"
                "Certifique-se de que os arquivos existem sob private/.",
            )
            self.destroy()
            return

        self.svc_prog = load_svc_rom(self.program_path)
        self.svc_gfx = self.graphics_path.read_bytes()

        self.current_fighter_idx = 0
        self.current_mode = "head"  # the selected tab: 'head', 'portrait', 'color'
        self.portrait_kind = "victory"  # which crop of the Retratos tab the arrow keys move

        # Color edit state
        storage = palette_storage or PALETTES_JSON.parent
        self.custom_palette_path = storage / "custom_palettes.json"
        self.backgrounds_path = storage / crop_backgrounds.FILE_NAME
        try:
            self.backgrounds = CropBackgrounds.load(self.backgrounds_path)
        except ValueError as exc:
            messagebox.showerror("Fundos dos recortes", f"{exc}\nOs fundos voltam ao padrão.", parent=self)
            self.backgrounds = CropBackgrounds(self.backgrounds_path)
        self.palette_library = PaletteLibrary(storage / "palette-library.json")
        try:
            self.custom_store = self.read_saved_colors()
        except ValueError as exc:
            messagebox.showerror("Paletas C e D", str(exc), parent=self)
            self.destroy()
            return
        self.active_color_variant = "C"   # 'A', 'B', 'C', 'D'
        self.selected_color_idx = 1       # 1..15, the swatch the RGB sliders edit
        self.range_anchor = 1             # where a Shift range starts: the last plain click
        self.selected_indices = (1,)      # the swatch group the HSB sliders shift
        self.group_adjustment = None      # GroupAdjustment while the HSB sliders are away from neutral
        self.multi_select_var = tk.BooleanVar(master=self, value=False)  # a click toggles swatches
        self.adjust_mode = "rgb"          # which sliders show: 'rgb' (one swatch) or 'hsb' (a group)
        self._shown_adjust = None
        self._was_single = True
        self.updating_hsb = False
        self.selected_rgb_channel = 0     # 0: R, 1: G, 2: B
        self.updating_sliders = False     # Guard against feedback loops

        self.cached_idle = {}
        self.cached_victory = {}
        self.cached_palettes = {}
        self.active_palettes = {}
        self.profiles = {}

        self.load_all_fighters()
        self.build_ui()
        self.bind_keys()
        self.refresh_display()

    def read_saved_colors(self):
        return load_custom_palettes(self.custom_palette_path, strict=True)

    def load_all_fighters(self):
        for key, label in FIGHTERS:
            mod = importlib.import_module("selection_" + key)
            self.profiles[key] = dict(mod.PROFILE)
            profile = self.profiles[key]

            # Render idle
            idle = render_idle(self.svc_prog, self.svc_gfx, profile["svc_table"])
            self.cached_idle[key] = idle

            # Render victory frames
            v_layers = [render_frame(self.svc_prog, self.svc_gfx, offset) for offset in profile["victory_frames"]]
            self.cached_victory[key] = v_layers

            # Palettes
            def pal(num):
                offset = PALETTE_BASE + num * 32
                raw = self.svc_prog[offset:offset + 32]
                words = [int.from_bytes(raw[i:i + 2], "big") for i in range(0, 32, 2)]
                rgb_flat = []
                for w in words:
                    rgb_flat.extend(neogeo_to_rgb(w))
                return raw, rgb_flat

            grid_pal_raw, grid_rgb = pal(profile.get("head_source_palette", 0x100 + profile["svc_table"] * 0x80))
            vic_pals_raw = [pal(p)[0] for p in profile["victory_source_palettes"]]
            vic_rgbs = [pal(p)[1] for p in profile["victory_source_palettes"]]

            self.cached_palettes[key] = {
                "grid_raw": grid_pal_raw,
                "grid_rgb": grid_rgb,
                "victory_raw": vic_pals_raw,
                "victory_rgb": vic_rgbs,
            }

            # 4-palette store for Color Edit
            self.active_palettes[key] = get_fighter_all_palettes(
                key, self.svc_prog, profile["svc_table"], self.custom_store
            )

    def build_ui(self):
        self.configure(bg=BG_WINDOW)
        for pattern, value in (("background", BG_RAISED), ("foreground", FG_TEXT),
                               ("selectBackground", ACCENT), ("selectForeground", ACCENT_TEXT)):
            self.option_add(f"*TCombobox*Listbox.{pattern}", value)
        self.option_add("*TCombobox*Listbox.font", FONT_UI)
        self.apply_dark_tab_style()

        # Status bar first, so a small window never clips it.
        self.status_bar = tk.Label(
            self, text="Pronto. Use as abas para ajustar recortes ou editar cores.",
            fg=FG_MUTED, bg=BG_BAR, font=("Segoe UI", 9), anchor=tk.W, padx=16, pady=6,
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # One row: the tabs on the left, the fighter and Save on the right.
        header = tk.Frame(self, bg=BG_WINDOW)
        header.pack(fill=tk.X, side=tk.TOP, padx=16, pady=(12, 0))
        self.tabs = ttk.Notebook(header, style="Editor.TNotebook", takefocus=False)
        self.tabs.pack(side=tk.LEFT)
        self.tab_frames = {}
        for mode_key, mode_label in MODES:
            frame = tk.Frame(self.tabs, bg=BG_WINDOW, height=1)
            self.tabs.add(frame, text=mode_label)
            self.tab_frames[mode_key] = frame
        self.tabs.bind("<<NotebookTabChanged>>", self.on_tab_changed)

        actions = tk.Frame(header, bg=BG_WINDOW)
        actions.pack(side=tk.RIGHT)
        tk.Button(
            actions, text="Salvar", command=self.save_current_profile, bg=ACCENT, fg=ACCENT_TEXT,
            activeforeground=ACCENT_TEXT, font=FONT_BOLD, relief=tk.FLAT, bd=0, padx=20, pady=7, cursor="hand2",
        ).pack(side=tk.RIGHT)
        self.fighter_combo = ttk.Combobox(
            actions, values=[label for _, label in FIGHTERS], state="readonly", width=20, font=FONT_UI,
        )
        self.fighter_combo.current(0)
        self.fighter_combo.bind("<<ComboboxSelected>>", self.on_fighter_selected)
        self.fighter_combo.pack(side=tk.RIGHT, padx=(0, 12))
        tk.Label(actions, text="Lutador", fg=FG_MUTED, bg=BG_WINDOW, font=FONT_UI).pack(side=tk.RIGHT, padx=(0, 8))
        tk.Frame(self, bg=BORDER, height=1).pack(fill=tk.X, side=tk.TOP, padx=16)

        # Content: the sprite stage on the left, the controls of the open tab on the right.
        content = tk.Frame(self, bg=BG_WINDOW)
        content.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)

        self.left_box = tk.Frame(content, bg=BG_PANEL, padx=14, pady=12)
        self.left_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        self.left_title = tk.Label(
            self.left_box, text="Sprite de origem e área de corte", fg=FG_MUTED, bg=BG_PANEL,
            font=FONT_BOLD, anchor=tk.W,
        )
        self.left_title.pack(fill=tk.X, pady=(0, 8))
        self.source_canvas = tk.Canvas(self.left_box, bg=CANVAS_BG, highlightthickness=0)
        self.source_canvas.pack(fill=tk.BOTH, expand=True)
        self.source_canvas.bind("<Configure>", self.on_source_canvas_resized)
        self.source_canvas.bind("<Button-1>", self.on_source_canvas_click)
        self.source_canvas.bind("<Control-Button-1>", lambda e: self.on_source_canvas_click(e, add=True))
        self.source_canvas.bind("<Shift-Button-1>", lambda e: self.on_source_canvas_click(e, span=True))
        self.source_canvas.bind("<Control-Shift-Button-1>", lambda e: self.on_source_canvas_click(e, add=True, span=True))

        self.right_box = tk.Frame(content, bg=BG_PANEL, padx=16, pady=14, width=CROP_PANEL_WIDTH)
        self.right_box.pack(side=tk.RIGHT, fill=tk.Y)
        self.right_box.pack_propagate(False)

        # Crop tabs: which portrait (Retratos only), the numbers, the live preview, the keys.
        self.crop_panel = tk.Frame(self.right_box, bg=BG_PANEL)
        self.kind_bar = tk.Frame(self.crop_panel, bg=BG_PANEL)
        self.kind_buttons = {}
        for kind, (_key, _w, _h, name) in PORTRAIT_CROPS.items():
            button = tk.Button(
                self.kind_bar, text=name, command=lambda k=kind: self.choose_portrait(k),
                relief=tk.FLAT, bd=0, padx=12, pady=6, font=FONT_BOLD, cursor="hand2",
            )
            button.keep_style = True  # its colors follow the choice, not the hover
            button.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6) if kind == "victory" else 0)
            self.kind_buttons[kind] = button
        self.info_label = tk.Label(
            self.crop_panel, text="Coordenadas:", fg=FG_TEXT, bg=BG_PANEL, font=FONT_MONO,
            justify=tk.LEFT, anchor=tk.W,
        )
        self.info_label.pack(fill=tk.X, pady=(0, 10))
        self.bg_bar = tk.Frame(self.crop_panel, bg=BG_PANEL)
        self.bg_bar.pack(fill=tk.X, pady=(0, 8))
        self.bg_label = tk.Label(self.bg_bar, text="Fundo", fg=FG_MUTED, bg=BG_PANEL, font=FONT_UI)
        self.bg_buttons = []
        for slot in (0, 1):
            button = tk.Button(
                self.bg_bar, command=lambda s=slot: self.choose_background(s),
                relief=tk.FLAT, bd=0, padx=12, pady=5, font=FONT_BOLD, cursor="hand2",
            )
            button.keep_style = True  # shows the chosen color, so no hover shade
            self.bg_buttons.append(button)
        self.bg_reset = tk.Button(
            self.bg_bar, text="Padrão", command=self.reset_background, bg=BG_RAISED, fg=FG_TEXT,
            font=("Segoe UI", 9), relief=tk.FLAT, bd=0, padx=10, pady=5, cursor="hand2",
        )
        self.preview_canvas = tk.Canvas(self.crop_panel, bg=CANVAS_BG, width=376, height=330, highlightthickness=0)
        self.preview_canvas.pack(pady=6)
        self.help_lbl = tk.Label(
            self.crop_panel,
            text=(
                "Setas: mover o corte em 1 px (Shift: 5 px)\n"
                "G / O: escolher o retrato grande ou de ordem\n"
                "Tab: trocar de aba    PageUp / PageDown: lutador\n"
                "Enter ou Ctrl+S: salvar    R: restaurar o salvo"
            ),
            fg=FG_MUTED, bg=BG_PANEL, font=("Segoe UI", 9), justify=tk.LEFT, anchor=tk.W, pady=6,
        )
        self.help_lbl.pack(fill=tk.X, side=tk.BOTTOM)

        # Colors tab controls
        self.color_panel = tk.Frame(self.right_box, bg=BG_PANEL)
        self.build_color_edit_panel()
        self.add_button_hover(self)

    def section(self, parent, title: str, color: str = FG_MUTED):
        """A flat titled group: space and a heading, no frame around it."""
        box = tk.Frame(parent, bg=BG_PANEL)
        tk.Label(box, text=title, fg=color, bg=BG_PANEL, font=FONT_BOLD, anchor=tk.W).pack(fill=tk.X, pady=(0, 6))
        return box

    def add_button_hover(self, root):
        """Buttons lighten under the pointer; a disabled one stays put."""
        for widget in self.walk_widgets(root):
            if isinstance(widget, tk.Button) and not getattr(widget, "keep_style", False):
                widget.bind("<Enter>", self._hover_on, add="+")
                widget.bind("<Leave>", self._hover_off, add="+")

    def walk_widgets(self, widget):
        yield widget
        for child in widget.winfo_children():
            yield from self.walk_widgets(child)

    def _hover_on(self, event):
        button = event.widget
        if str(button.cget("state")) == tk.DISABLED:
            return
        button._rest_bg = str(button.cget("bg"))
        button.config(bg=lighten(button._rest_bg))

    def _hover_off(self, event):
        button = event.widget
        rest = getattr(button, "_rest_bg", None)
        if rest:
            button.config(bg=rest)

    def build_color_edit_panel(self):
        """Construct the dedicated Color Edit controls inside self.color_panel."""
        # The four palettes as thumbnails of the Standing Idle: a click opens that palette.
        self.color_variant_var = tk.StringVar(master=self, value="C")
        tiles = tk.Frame(self.color_panel, bg=BG_PANEL)
        tiles.pack(fill=tk.X, pady=(0, 10))
        self.variant_tiles = {}
        self._tile_photos = {}
        self._tile_static = {}
        for column, (code, title) in enumerate((("A", "A  SVC"), ("B", "B  SVC"), ("C", "C  KOF"), ("D", "D  KOF"))):
            tile = tk.Frame(tiles, bg=BG_RAISED, highlightthickness=2, highlightbackground=BG_PANEL, cursor="hand2", padx=4, pady=4)
            tile.grid(row=0, column=column, sticky="nsew", padx=(0, 6) if column < 3 else 0)
            tiles.columnconfigure(column, weight=1, uniform="tile")
            picture = tk.Label(tile, bg=BG_RAISED, bd=0)
            picture.pack()
            caption = tk.Label(tile, text=title, bg=BG_RAISED, fg=FG_TEXT, font=("Segoe UI", 9, "bold"))
            caption.pack(pady=(2, 0))
            for widget in (tile, picture, caption):
                widget.bind("<Button-1>", lambda e, v=code: self.open_variant(v))
            self.variant_tiles[code] = (tile, picture, caption)

        # The library is the main way to bring a saved palette in: a wide, accented button.
        tk.Button(
            self.color_panel, text="Biblioteca de paletas…", command=self.open_palette_library,
            bg=ACCENT, fg=ACCENT_TEXT, activeforeground=ACCENT_TEXT, font=FONT_BOLD, relief=tk.FLAT, bd=0,
            pady=7, cursor="hand2",
        ).pack(fill=tk.X, pady=(0, 8))

        # Quick actions on the open palette
        copy_frame = tk.Frame(self.color_panel, bg=BG_PANEL)
        copy_frame.pack(fill=tk.X, pady=(0, 10))
        small = dict(bg=BG_RAISED, fg=FG_TEXT, font=("Segoe UI", 9), relief=tk.FLAT, bd=0, padx=8, pady=4,
                     cursor="hand2", disabledforeground="#8B909C")
        self.btn_copy_a = tk.Button(copy_frame, text="Copiar de A", command=lambda: self.copy_palette_from("A"), **small)
        self.btn_copy_a.pack(side=tk.LEFT, padx=(0, 6))
        self.btn_copy_b = tk.Button(copy_frame, text="Copiar de B", command=lambda: self.copy_palette_from("B"), **small)
        self.btn_copy_b.pack(side=tk.LEFT)
        self.btn_revert_default = tk.Button(copy_frame, text="Reverter ao padrão", command=self.revert_palette_to_default, **small)
        self.btn_revert_default.pack(side=tk.RIGHT)

        # Swatches frame (3 rows of 5)
        self.swatches_frame = tk.Frame(self.color_panel, bg=BG_PANEL, padx=0, pady=4, relief=tk.FLAT)
        self.swatches_frame.pack(fill=tk.X, pady=(0, 8))

        self.swatch_widgets = []
        for i in range(1, 16):
            r_idx = (i - 1) // 5
            c_idx = (i - 1) % 5
            box = tk.Label(
                self.swatches_frame,
                text=f"#{i}",
                width=6,
                height=1,
                font=("Consolas", 9, "bold"),
                relief=tk.FLAT,
                bd=0,
                highlightthickness=3,
                highlightbackground=self.SWATCH_IDLE,
                cursor="hand2",
            )
            box.grid(row=r_idx, column=c_idx, padx=3, pady=3, sticky="nsew")
            box.bind("<Button-1>", lambda e, idx=i: self.select_color_index(idx, add=self.multi_select_var.get()))
            box.bind("<Control-Button-1>", lambda e, idx=i: self.select_color_index(idx, add=True))
            box.bind("<Shift-Button-1>", lambda e, idx=i: self.select_color_range(idx))
            box.bind("<Control-Shift-Button-1>", lambda e, idx=i: self.select_color_range(idx, keep=True))
            self.swatch_widgets.append(box)

        for col in range(5):
            self.swatches_frame.columnconfigure(col, weight=1)

        # Any group can be built: with "Selecionar várias" on, a click adds or removes a swatch.
        pick = tk.Frame(self.color_panel, bg=BG_PANEL)
        pick.pack(fill=tk.X, pady=(0, 10))
        tk.Checkbutton(
            pick, text="Selecionar várias cores", variable=self.multi_select_var, bg=BG_PANEL, fg=FG_TEXT,
            selectcolor=BG_RAISED, activebackground=BG_PANEL, activeforeground=FG_TEXT, font=FONT_UI,
            bd=0, highlightthickness=0, cursor="hand2",
        ).pack(side=tk.LEFT)
        tk.Button(
            pick, text="Só a atual", command=self.select_only_focus, bg=BG_RAISED, fg=FG_TEXT,
            font=("Segoe UI", 9), relief=tk.FLAT, bd=0, padx=8, pady=3, cursor="hand2",
        ).pack(side=tk.RIGHT)
        tk.Button(
            pick, text="Todas", command=self.select_all_colors, bg=BG_RAISED, fg=FG_TEXT,
            font=("Segoe UI", 9), relief=tk.FLAT, bd=0, padx=8, pady=3, cursor="hand2",
        ).pack(side=tk.RIGHT, padx=(0, 6))

        # One block of sliders at a time: RGB for one swatch, HSB for a group.
        bar = tk.Frame(self.color_panel, bg=BG_PANEL)
        bar.pack(fill=tk.X, pady=(0, 8))
        self.adjust_buttons = {}
        for mode, text in (("rgb", "Uma cor (RGB)"), ("hsb", "Grupo (HSB)")):
            button = tk.Button(
                bar, text=text, command=lambda m=mode: self.set_adjust_mode(m), relief=tk.FLAT, bd=0,
                padx=12, pady=5, font=FONT_BOLD, cursor="hand2", disabledforeground="#8B909C",
            )
            button.keep_style = True
            button.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6) if mode == "rgb" else 0)
            self.adjust_buttons[mode] = button
        self.adjust_area = tk.Frame(self.color_panel, bg=BG_PANEL)
        self.adjust_area.pack(fill=tk.X)

        self.build_group_hsb_box()

        # Color Detail & Sliders Box
        sliders_box = self.section(self.adjust_area, "Ajuste fino de uma amostra (RGB, 0 a 31)", "#F59E0B")
        self.rgb_box = sliders_box

        # Selected color indicator header
        ind_frame = tk.Frame(sliders_box, bg=BG_PANEL)
        ind_frame.pack(fill=tk.X, pady=(0, 6))

        self.color_preview_box = tk.Label(
            ind_frame,
            text="",
            width=8,
            height=2,
            relief=tk.SOLID,
            bd=2,
        )
        self.color_preview_box.config(cursor="hand2")
        self.color_preview_box.bind("<Button-1>", lambda e: self.choose_swatch_color())
        self.color_preview_box.pack(side=tk.LEFT, padx=(0, 10))

        self.color_info_label = tk.Label(
            ind_frame,
            text="Índice #1\nNeoGeo: 0x0000",
            fg="#FFFFFF",
            bg=BG_PANEL,
            font=("Consolas", 10, "bold"),
            justify=tk.LEFT,
        )
        self.color_info_label.pack(side=tk.LEFT, anchor=tk.W)

        # 3 Sliders: R, G, B
        slider_grid = tk.Frame(sliders_box, bg=BG_PANEL)
        slider_grid.pack(fill=tk.X)

        # Red
        self.lbl_r = tk.Label(slider_grid, text="R (Vermelho):", fg="#EF4444", bg=BG_PANEL, font=("Segoe UI", 9, "bold"), width=12, anchor=tk.W)
        self.lbl_r.grid(row=0, column=0, sticky="w", pady=2)
        self.val_r = tk.Label(slider_grid, text="0", fg="#EF4444", bg=BG_PANEL, font=("Consolas", 10, "bold"), width=3)
        self.val_r.grid(row=0, column=1, sticky="w", pady=2)
        self.scale_r = styled_scale(slider_grid, "#EF4444", from_=0, to=31, command=lambda v: self.on_slider_moved(0, int(v)))
        self.scale_r.grid(row=0, column=2, sticky="ew", padx=(4, 0), pady=2)

        # Green
        self.lbl_g = tk.Label(slider_grid, text="G (Verde):", fg="#22C55E", bg=BG_PANEL, font=("Segoe UI", 9, "bold"), width=12, anchor=tk.W)
        self.lbl_g.grid(row=1, column=0, sticky="w", pady=2)
        self.val_g = tk.Label(slider_grid, text="0", fg="#22C55E", bg=BG_PANEL, font=("Consolas", 10, "bold"), width=3)
        self.val_g.grid(row=1, column=1, sticky="w", pady=2)
        self.scale_g = styled_scale(slider_grid, "#22C55E", from_=0, to=31, command=lambda v: self.on_slider_moved(1, int(v)))
        self.scale_g.grid(row=1, column=2, sticky="ew", padx=(4, 0), pady=2)

        # Blue
        self.lbl_b = tk.Label(slider_grid, text="B (Azul):", fg="#38BDF8", bg=BG_PANEL, font=("Segoe UI", 9, "bold"), width=12, anchor=tk.W)
        self.lbl_b.grid(row=2, column=0, sticky="w", pady=2)
        self.val_b = tk.Label(slider_grid, text="0", fg="#38BDF8", bg=BG_PANEL, font=("Consolas", 10, "bold"), width=3)
        self.val_b.grid(row=2, column=1, sticky="w", pady=2)
        self.scale_b = styled_scale(slider_grid, "#38BDF8", from_=0, to=31, command=lambda v: self.on_slider_moved(2, int(v)))
        self.scale_b.grid(row=2, column=2, sticky="ew", padx=(4, 0), pady=2)

        slider_grid.columnconfigure(2, weight=1)

        # Instructions / Help box
        c_help_text = (
            "Ctrl+clique liga/desliga; Shift+clique pega o intervalo.\n"
            "Quadro grande: seletor com conta-gotas. Setas: valor/canal.\n"
            "C / D: paleta. Esc: cancelar o grupo. Enter: salvar."
        )
        c_help_lbl = tk.Label(
            self.color_panel,
            text=c_help_text,
            fg=FG_MUTED,
            bg=BG_WINDOW,
            font=("Segoe UI", 9),
            justify=tk.LEFT,
            anchor=tk.W,
            wraplength=COLOR_PANEL_WIDTH - 60,
            padx=8,
            pady=6,
            relief=tk.FLAT,
        )
        c_help_lbl.pack(fill=tk.X, side=tk.BOTTOM, pady=4)

    def build_group_hsb_box(self):
        """Hue / saturation / brightness sliders that shift the selected swatch group together."""
        box = self.section(self.adjust_area, "Ajuste em grupo: matiz, saturação, brilho", self.SWATCH_GROUP)
        self.hsb_box = box
        self.group_label = tk.Label(box, fg=FG_TEXT, bg=BG_PANEL, font=("Segoe UI", 9), anchor=tk.W, justify=tk.LEFT)
        self.group_label.pack(fill=tk.X)

        grid = tk.Frame(box, bg=BG_PANEL)
        grid.pack(fill=tk.X)
        self.hsb_value_labels = []
        scales = []
        for row, (title, limit, unit) in enumerate(
            (("Matiz", HUE_LIMIT, "°"), ("Saturação", LEVEL_LIMIT, "%"), ("Brilho", LEVEL_LIMIT, "%"))
        ):
            tk.Label(grid, text=title, fg=FG_TEXT, bg=BG_PANEL, font=("Segoe UI", 9, "bold"), width=10, anchor=tk.W).grid(row=row, column=0, sticky="w")
            value = tk.Label(grid, text=f"0{unit}", fg=FG_TEXT, bg=BG_PANEL, font=("Consolas", 10, "bold"), width=5, anchor=tk.E)
            value.grid(row=row, column=1, sticky="e")
            scale = styled_scale(grid, self.SWATCH_GROUP, from_=-limit, to=limit, resolution=1, command=self.on_group_hsb_moved)
            scale.grid(row=row, column=2, sticky="ew", padx=(6, 0))
            scale.bind("<Double-Button-1>", lambda e, s=scale: self.reset_one_hsb_slider(s))
            self.hsb_value_labels.append((value, unit))
            scales.append(scale)
        grid.columnconfigure(2, weight=1)
        self.scale_hue, self.scale_sat, self.scale_bri = scales
        self.hsb_scales = tuple(scales)

        self.group_strip = tk.Canvas(box, height=30, bg=BG_WINDOW, highlightthickness=0)
        self.group_strip.pack(fill=tk.X, pady=(4, 2))

        actions = tk.Frame(box, bg=BG_PANEL)
        actions.pack(fill=tk.X, pady=(2, 0))
        self.btn_group_apply = tk.Button(
            actions, text="Aplicar", command=self.apply_group_adjustment, bg=ACCENT, fg=ACCENT_TEXT,
            disabledforeground="#8B909C", font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=10, cursor="hand2",
        )
        self.btn_group_apply.pack(side=tk.LEFT)
        self.btn_group_cancel = tk.Button(
            actions, text="Cancelar (Esc)", command=self.cancel_group_adjustment, bg=BG_RAISED, fg=FG_TEXT,
            disabledforeground="#8B909C", font=("Segoe UI", 9), relief=tk.FLAT, padx=10, cursor="hand2",
        )
        self.btn_group_cancel.pack(side=tk.LEFT, padx=6)
        self.group_state_label = tk.Label(actions, fg=FG_MUTED, bg=BG_PANEL, font=("Segoe UI", 8), anchor=tk.W, justify=tk.LEFT, wraplength=150)
        self.group_state_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def bind_keys(self):
        self.bind("<Left>", lambda e: self.on_arrow_key(-1, 0))
        self.bind("<Right>", lambda e: self.on_arrow_key(1, 0))
        self.bind("<Up>", lambda e: self.on_arrow_key(0, -1))
        self.bind("<Down>", lambda e: self.on_arrow_key(0, 1))

        self.bind("<Shift-Left>", lambda e: self.on_shift_arrow_key(-5, 0))
        self.bind("<Shift-Right>", lambda e: self.on_shift_arrow_key(5, 0))
        self.bind("<Shift-Up>", lambda e: self.on_shift_arrow_key(0, -5))
        self.bind("<Shift-Down>", lambda e: self.on_shift_arrow_key(0, 5))

        for sequence, step in (("Left", (-1, 0)), ("Right", (1, 0)), ("Up", (0, -1)), ("Down", (0, 1))):
            self.tabs.bind(f"<{sequence}>", lambda e, d=step: (self.on_arrow_key(*d), "break")[1])
            self.tabs.bind(f"<Shift-{sequence}>", lambda e, d=step: (self.on_shift_arrow_key(d[0] * 5, d[1] * 5), "break")[1])

        self.bind("<Prior>", lambda e: self.cycle_fighter(-1))
        self.bind("<Next>", lambda e: self.cycle_fighter(1))
        self.bind("<Tab>", lambda e: self.cycle_mode())
        self.bind("<Return>", lambda e: self.save_current_profile())
        self.bind("<Control-s>", lambda e: self.save_current_profile())
        for letter, kind in (("g", "victory"), ("o", "order")):
            self.bind(f"<{letter}>", lambda e, k=kind: self.choose_portrait(k))
            self.bind(f"<{letter.upper()}>", lambda e, k=kind: self.choose_portrait(k))
        self.bind("<r>", lambda e: self.reset_current_mode())
        self.bind("<R>", lambda e: self.reset_current_mode())

        # Color Edit shortcuts
        self.bind("<c>", lambda e: self.set_color_variant("C"))
        self.bind("<C>", lambda e: self.set_color_variant("C"))
        self.bind("<d>", lambda e: self.set_color_variant("D"))
        self.bind("<D>", lambda e: self.set_color_variant("D"))
        self.bind("<Escape>", lambda e: self.cancel_group_adjustment())

    def on_fighter_selected(self, event=None):
        requested = self.fighter_combo.current()
        if requested != self.current_fighter_idx and not self.resolve_pending_adjustment("trocar de lutador"):
            self.fighter_combo.current(self.current_fighter_idx)
            return
        self.current_fighter_idx = requested
        self.refresh_display()

    def select_tab(self, mode: str) -> bool:
        """Open the tab for ``mode`` ('head', 'victory', 'order' or 'color').

        Returns False when the owner chose to keep a pending group adjustment, so the tab stays.
        """
        if mode not in self.tab_frames:
            raise ValueError(f"unknown tab: {mode!r}")
        if mode != self.current_mode and not self.resolve_pending_adjustment("sair da aba Cores"):
            self.show_current_tab()
            return False
        self.current_mode = mode
        self.show_current_tab()
        self.refresh_display()
        return True

    def show_current_tab(self):
        frame = self.tab_frames[self.current_mode]
        if self.tabs.select() != str(frame):
            self.tabs.select(frame)
        self.focus_set()  # keep the arrow keys on the editor, not on the tab strip

    def on_tab_changed(self, event=None):
        """A mouse click (or Ctrl+Tab) moved the tab strip; follow it through select_tab."""
        index = self.tabs.index(self.tabs.select())
        self.select_tab(MODES[index][0])

    def apply_dark_tab_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        flat = dict(lightcolor=BG_WINDOW, darkcolor=BG_WINDOW, bordercolor=BG_WINDOW)
        style.configure("Editor.TNotebook", background=BG_WINDOW, borderwidth=0, tabmargins=(0, 0, 0, 0), **flat)
        style.configure("Editor.TNotebook.Tab", background=BG_WINDOW, foreground=FG_MUTED, font=FONT_TAB,
                        padding=(22, 10), borderwidth=0, focuscolor=BG_WINDOW, **flat)
        # The selected tab keeps the same padding and no expansion, so it never shrinks (clam's default).
        style.map("Editor.TNotebook.Tab",
                  background=[("selected", BG_RAISED), ("active", BG_PANEL)],
                  foreground=[("selected", FG_TEXT), ("active", FG_TEXT)],
                  padding=[("selected", (22, 10))],
                  expand=[("selected", (0, 0, 0, 0))])
        style.configure("TCombobox", fieldbackground=BG_RAISED, background=BG_RAISED, foreground=FG_TEXT,
                        arrowcolor=FG_TEXT, bordercolor=BORDER, lightcolor=BG_RAISED, darkcolor=BG_RAISED,
                        padding=6)
        style.map("TCombobox", fieldbackground=[("readonly", BG_RAISED)], foreground=[("readonly", FG_TEXT)],
                  selectbackground=[("readonly", BG_RAISED)], selectforeground=[("readonly", FG_TEXT)])
        # The palette library window uses ttk widgets: same surfaces.
        style.configure("TFrame", background=BG_WINDOW)
        style.configure("TLabel", background=BG_WINDOW, foreground=FG_TEXT, font=FONT_UI)
        style.configure("TButton", background=BG_RAISED, foreground=FG_TEXT, bordercolor=BORDER,
                        lightcolor=BG_RAISED, darkcolor=BG_RAISED, padding=(12, 6), font=FONT_UI)
        style.map("TButton", background=[("active", lighten(BG_RAISED))], foreground=[("disabled", "#8B909C")])

    # -------------------------------------------------------------------------
    # Backgrounds of the crops
    # -------------------------------------------------------------------------
    def team_rgb(self, fighter_key: str):
        return get_theme(self.profiles[fighter_key].get("team", "special_ops")).primary_rgb

    def background_colors(self, fighter_key: str, kind: str):
        """The colors behind a crop: one for the head cell, top and bottom for a portrait."""
        return self.backgrounds.colors(fighter_key, kind, self.team_rgb(fighter_key))

    def set_background(self, slot: int, color, kind: str | None = None):
        """Choose a background color ('#RRGGBB' or an RGB tuple) for one slot of a crop (the open one by default)."""
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        kind = kind or self.crop_kind
        rgb = crop_backgrounds.from_hex(color) if isinstance(color, str) else tuple(color)
        self.backgrounds.set(fighter_key, kind, slot, rgb, self.team_rgb(fighter_key))
        self.refresh_display()

    def ask_color(self, initial_hex: str, title: str):
        """The color picker (with eyedropper); '#RRGGBB' or None. A seam for tests."""
        return color_picker.ask_color(self, initial_hex, title, snap=crop_backgrounds.snap)

    def choose_background(self, slot: int):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        current = self.background_colors(fighter_key, self.crop_kind)[slot]
        picked = self.ask_color(crop_backgrounds.to_hex(current), "Cor de fundo")
        if picked:
            self.set_background(slot, picked)

    def reset_background(self):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        self.backgrounds.reset(fighter_key, self.crop_kind)
        self.refresh_display()

    def refresh_background_bar(self):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        kind = self.crop_kind
        colors = self.background_colors(fighter_key, kind)
        labels = ("Cor",) if kind == "head" else ("Topo", "Base")
        for widget in (self.bg_label, *self.bg_buttons, self.bg_reset):
            widget.pack_forget()
        self.bg_label.pack(side=tk.LEFT, padx=(0, 10))
        for button, label, rgb in zip(self.bg_buttons, labels, colors):
            hex_color = crop_backgrounds.to_hex(rgb)
            ink = "#000000" if 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2] > 128 else "#FFFFFF"
            button.config(text=f"{label} {hex_color}", bg=hex_color, fg=ink, activebackground=hex_color, activeforeground=ink)
            button.pack(side=tk.LEFT, padx=(0, 6))
        self.bg_reset.pack(side=tk.RIGHT)

    def choose_portrait(self, kind: str):
        """Pick the large or the order portrait crop; the arrow keys then move that one."""
        if kind not in PORTRAIT_CROPS:
            raise ValueError(f"unknown portrait crop: {kind!r}")
        self.portrait_kind = kind
        if self.current_mode == "portrait":
            self.refresh_display()

    @property
    def crop_kind(self) -> str:
        """The crop the arrow keys move on a crop tab: 'head', 'victory' or 'order'."""
        return "head" if self.current_mode == "head" else self.portrait_kind

    def refresh_kind_bar(self):
        for kind, button in self.kind_buttons.items():
            active = kind == self.portrait_kind
            button.config(bg=ACCENT if active else BG_RAISED, fg=ACCENT_TEXT if active else FG_TEXT,
                          activebackground=ACCENT if active else lighten(BG_RAISED),
                          activeforeground=ACCENT_TEXT if active else FG_TEXT)

    def cycle_fighter(self, direction: int):
        if not self.resolve_pending_adjustment("trocar de lutador"):
            return
        self.current_fighter_idx = (self.current_fighter_idx + direction) % len(FIGHTERS)
        self.fighter_combo.current(self.current_fighter_idx)
        self.refresh_display()

    def cycle_mode(self):
        mode_keys = [k for k, _ in MODES]
        idx = (mode_keys.index(self.current_mode) + 1) % len(mode_keys)
        self.select_tab(mode_keys[idx])

    def on_arrow_key(self, dx: int, dy: int):
        if self.current_mode == "color":
            if dx != 0:
                self.nudge_active_slider(dx)
            elif dy != 0:
                self.cycle_rgb_channel(dy)
        else:
            self.move_crop(dx, dy)

    def on_shift_arrow_key(self, dx: int, dy: int):
        if self.current_mode == "color":
            if dx != 0:
                self.nudge_active_slider(dx)
            elif dy != 0:
                self.cycle_rgb_channel(dy // 5)
        else:
            self.move_crop(dx, dy)

    def move_crop(self, dx: int, dy: int):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        profile = self.profiles[fighter_key]
        kind = self.crop_kind

        if kind == "head":
            x, y, w, h = profile["head_crop"]
            idle = self.cached_idle[fighter_key]
            new_x = max(0, min(idle.width - w, x + dx))
            new_y = max(0, min(idle.height - h, y + dy))
            profile["head_crop"] = (new_x, new_y, w, h)
        else:
            key = PORTRAIT_CROPS[kind][0]
            profile[key] = max(0, profile[key] + dx)

        self.refresh_display()

    def reset_current_mode(self):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        if self.current_mode == "color":
            # Revert custom palettes from file; a pending group adjustment is dropped with them.
            self.cancel_group_adjustment(quiet=True)
            try:
                self.custom_store = self.read_saved_colors()
            except ValueError as exc:
                messagebox.showerror("Paletas C e D", str(exc), parent=self)
                return
            self.active_palettes[fighter_key] = get_fighter_all_palettes(
                fighter_key, self.svc_prog, self.profiles[fighter_key]["svc_table"], self.custom_store
            )
            self.status_bar.config(text=f"Paletas de {fighter_key.upper()} restauradas aos valores do arquivo.")
            self.refresh_display()
        else:
            mod = importlib.import_module("selection_" + fighter_key)
            self.profiles[fighter_key] = dict(mod.PROFILE)
            self.status_bar.config(text="Corte restaurado aos valores do arquivo.")
            self.refresh_display()

    # -------------------------------------------------------------------------
    # Color Edit Operations
    # -------------------------------------------------------------------------
    def open_palette_library(self):
        if not self.resolve_pending_adjustment("abrir a biblioteca"):
            return None
        return PaletteLibraryDialog(self, FIGHTERS[self.current_fighter_idx][0])

    def apply_library_palette(self, variant, words):
        fighter = FIGHTERS[self.current_fighter_idx][0]
        self.active_palettes[fighter][variant] = list(words)
        self.set_color_variant(variant)

    def import_xi_guile_palettes(self, pack):
        frames = render_idle_frames(self.svc_prog, self.svc_gfx, self.profiles["guile"]["svc_table"])
        return self.palette_library.import_xi_guile(pack, frames, self.active_palettes["guile"]["A"])

    def on_color_variant_changed(self):
        requested = self.color_variant_var.get()
        if requested != self.active_color_variant and not self.resolve_pending_adjustment(f"abrir a paleta {requested}"):
            self.color_variant_var.set(self.active_color_variant)
            return
        self.active_color_variant = requested
        self.update_color_edit_states()
        self.refresh_display()

    def update_color_edit_states(self):
        """A and B are read-only; per-swatch RGB waits while a group adjustment is pending."""
        is_custom = self.active_color_variant in ("C", "D")
        pending = self.has_pending_adjustment()
        single = len(self.selected_indices) == 1  # RGB would make every swatch of a group the same color
        rgb_state = tk.NORMAL if is_custom and not pending and single else tk.DISABLED
        for scale in (self.scale_r, self.scale_g, self.scale_b):
            scale.config(state=rgb_state)
        custom_state = tk.NORMAL if is_custom else tk.DISABLED
        for widget in (self.btn_copy_a, self.btn_copy_b, self.btn_revert_default, *self.hsb_scales):
            widget.config(state=custom_state)
        pending_state = tk.NORMAL if pending else tk.DISABLED
        self.btn_group_apply.config(state=pending_state)
        self.btn_group_cancel.config(state=pending_state)
        self.sync_adjust_panel()

    def sync_adjust_panel(self):
        """Show RGB (one swatch) or HSB (a group), never both; a group has no RGB."""
        single = len(self.selected_indices) == 1
        if not single:
            self.adjust_mode = "hsb"
        elif not self._was_single:
            self.adjust_mode = "rgb"  # back to one swatch: its own RGB again
        self._was_single = single
        shown = self.adjust_mode
        if shown != self._shown_adjust:
            self.rgb_box.pack_forget()
            self.hsb_box.pack_forget()
            (self.rgb_box if shown == "rgb" else self.hsb_box).pack(fill=tk.X)
            self._shown_adjust = shown
        for mode, button in self.adjust_buttons.items():
            active = mode == shown
            button.config(
                bg=ACCENT if active else BG_RAISED, fg=ACCENT_TEXT if active else FG_TEXT,
                activebackground=ACCENT if active else lighten(BG_RAISED),
                activeforeground=ACCENT_TEXT if active else FG_TEXT,
                state=tk.DISABLED if (mode == "rgb" and not single) else tk.NORMAL,
            )

    def set_adjust_mode(self, mode: str):
        if mode not in ("rgb", "hsb"):
            raise ValueError(f"unknown adjust mode: {mode!r}")
        if mode == "rgb" and len(self.selected_indices) != 1:
            self.status_bar.config(text="Com várias cores selecionadas só o ajuste em grupo está disponível.")
            return
        self.adjust_mode = mode
        self.sync_adjust_panel()

    def select_all_colors(self):
        self.set_color_group(tuple(range(1, 16)), self.selected_color_idx)

    def select_only_focus(self):
        self.set_color_group((self.selected_color_idx,), self.selected_color_idx)

    def set_color_group(self, group: tuple, focus: int):
        if group != self.selected_indices and not self.resolve_pending_adjustment("mudar o grupo de cores"):
            return
        self.selected_indices, self.selected_color_idx = group, focus
        self.refresh_display()

    def open_variant(self, variant: str):
        """A click on a palette thumbnail."""
        if variant in ("A", "B", "C", "D"):
            self.color_variant_var.set(variant)
            self.on_color_variant_changed()

    def refresh_variant_tiles(self):
        """Redraw the four thumbnails; A and B never change, so they are drawn once per fighter."""
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        idle = self.cached_idle[fighter_key]
        for code, (tile, picture, caption) in self.variant_tiles.items():
            photo = self._tile_static.get((fighter_key, code))
            if photo is None:
                image = color_preview(idle, self.active_palettes[fighter_key][code], 1)
                image.thumbnail(VARIANT_THUMB, Image.Resampling.NEAREST)
                photo = ImageTk.PhotoImage(image, master=self)
                if code in ("A", "B"):
                    self._tile_static[(fighter_key, code)] = photo
            self._tile_photos[code] = photo
            picture.config(image=photo)
            active = code == self.active_color_variant
            tile.config(highlightbackground=ACCENT if active else BG_PANEL)
            caption.config(fg=ACCENT if active else FG_TEXT)

    def revert_palette_to_default(self):
        """C goes back to the SVC's A and D to the SVC's B, after the owner confirms."""
        variant = self.active_color_variant
        if variant not in ("C", "D"):
            return
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        source = "A" if variant == "C" else "B"
        if not self.resolve_pending_adjustment("reverter a paleta"):
            return
        name = self.profiles[fighter_key]["name"]
        if not messagebox.askyesno(
            "Reverter paleta",
            f"Voltar a paleta {variant} de {name} ao padrão, a paleta {source} da SVC?\n\n"
            f"As edições da paleta {variant} que não foram salvas serão perdidas.",
            parent=self,
        ):
            return
        self.active_palettes[fighter_key][variant] = list(self.active_palettes[fighter_key][source])
        self.status_bar.config(text=f"Paleta {variant} de {name} voltou ao padrão ({source} da SVC). Salve para gravar.")
        self.refresh_display()

    def set_color_variant(self, variant: str):
        if self.current_mode == "color" and variant in ("A", "B", "C", "D"):
            self.color_variant_var.set(variant)
            self.on_color_variant_changed()

    def copy_palette_from(self, source_var: str):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        if self.active_color_variant not in ("C", "D"):
            return
        if not self.resolve_pending_adjustment(f"copiar a paleta {source_var}"):
            return
        src_words = self.active_palettes[fighter_key][source_var]
        self.active_palettes[fighter_key][self.active_color_variant] = list(src_words)
        self.status_bar.config(text=f"Paleta {self.active_color_variant} copiada de {source_var} com sucesso!")
        self.refresh_display()

    def select_color_index(self, idx: int, add: bool = False):
        """Click selects one swatch; Ctrl+click (add=True) adds it to the group or removes it."""
        if not 1 <= idx <= 15:
            return
        current = self.selected_indices
        if not add:
            group, focus = (idx,), idx
        elif idx not in current:
            group, focus = tuple(sorted(current + (idx,))), idx
        elif len(current) == 1:
            return  # the group keeps at least one swatch
        else:
            group = tuple(i for i in current if i != idx)
            focus = self.selected_color_idx if self.selected_color_idx != idx else group[-1]
        if group != current and not self.resolve_pending_adjustment("mudar o grupo de cores"):
            return
        self.selected_indices, self.selected_color_idx = group, focus
        if not add:
            self.range_anchor = idx  # a plain click starts a Shift range
        self.refresh_display()

    def select_color_range(self, idx: int, keep: bool = False):
        """Shift+click: every swatch from the last plain click to ``idx`` (``keep``: added to the group)."""
        if not 1 <= idx <= 15:
            return
        anchor = self.range_anchor if 1 <= self.range_anchor <= 15 else self.selected_color_idx
        span = tuple(range(min(anchor, idx), max(anchor, idx) + 1))
        group = tuple(sorted(set(self.selected_indices) | set(span))) if keep else span
        if group != self.selected_indices and not self.resolve_pending_adjustment("mudar o grupo de cores"):
            return
        self.selected_indices, self.selected_color_idx = group, idx
        self.refresh_display()

    # -------------------------------------------------------------------------
    # Group HSB adjustment
    # -------------------------------------------------------------------------
    def group_hsb_values(self) -> tuple[int, int, int]:
        return tuple(int(float(scale.get())) for scale in self.hsb_scales)

    def set_group_hsb(self, hue: int, saturation: int, brightness: int):
        """Move the three group sliders at once, as dragging them would (used by tests and scripts)."""
        self.updating_hsb = True
        for scale, value in zip(self.hsb_scales, (hue, saturation, brightness)):
            scale.set(value)
        self.updating_hsb = False
        self.on_group_hsb_moved()

    def reset_one_hsb_slider(self, scale):
        if str(scale.cget("state")) == tk.NORMAL:
            scale.set(0)
            self.on_group_hsb_moved()

    def has_pending_adjustment(self) -> bool:
        adjustment = self.group_adjustment
        return adjustment is not None and not adjustment.is_neutral(*self.group_hsb_values())

    def on_group_hsb_moved(self, _value=None):
        # Read all three sliders: Tk may deliver a slider's command after it was reset in code.
        if self.updating_hsb or self.current_mode != "color" or self.active_color_variant not in ("C", "D"):
            return
        values = self.group_hsb_values()
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        if self.group_adjustment is None:
            if is_neutral(*values):
                return
            self.group_adjustment = GroupAdjustment(
                self.active_palettes[fighter_key][self.active_color_variant], self.selected_indices
            )
        self.active_palettes[fighter_key][self.active_color_variant] = self.group_adjustment.preview(*values)
        self.update_color_edit_states()
        self.refresh_display_color_edit_fast()

    def _zero_hsb_sliders(self):
        self.updating_hsb = True
        for scale in self.hsb_scales:
            disabled = str(scale.cget("state")) == tk.DISABLED
            if disabled:
                scale.config(state=tk.NORMAL)
            scale.set(0)
            if disabled:
                scale.config(state=tk.DISABLED)
        self.updating_hsb = False

    def apply_group_adjustment(self):
        """Keep the adjusted colors in the open variant (in memory; Save writes them)."""
        if self.group_adjustment is None:
            return
        count = len(self.group_adjustment.indices)
        self.group_adjustment = None
        self._zero_hsb_sliders()
        self.update_color_edit_states()
        self.status_bar.config(text=f"Ajuste em grupo aplicado a {colors_text(count)} da paleta {self.active_color_variant} (ainda não gravado: use Salvar).")
        self.refresh_display_color_edit_fast()

    def cancel_group_adjustment(self, quiet: bool = False):
        """Restore the open variant to its colors at the start of the adjustment."""
        adjustment = self.group_adjustment
        self.group_adjustment = None
        self._zero_hsb_sliders()
        if adjustment is not None:
            fighter_key = FIGHTERS[self.current_fighter_idx][0]
            self.active_palettes[fighter_key][self.active_color_variant] = list(adjustment.baseline)
            if not quiet:
                self.status_bar.config(text="Ajuste em grupo cancelado: cores restauradas.")
        self.update_color_edit_states()
        if self.current_mode == "color" and not quiet:
            self.refresh_display_color_edit_fast()

    def resolve_pending_adjustment(self, action: str) -> bool:
        """Before a context change: apply, discard or keep a pending group adjustment.

        Returns False when the owner chose to keep adjusting, so the caller must not switch.
        """
        if not self.has_pending_adjustment():
            if self.group_adjustment is not None:
                self.cancel_group_adjustment(quiet=True)
            return True
        count = len(self.group_adjustment.indices)
        answer = messagebox.askyesnocancel(
            "Ajuste em grupo pendente",
            f"Há um ajuste de matiz/saturação/brilho ainda não aplicado em {colors_text(count)} "
            f"da paleta {self.active_color_variant}.\n\n"
            f"Aplicar antes de {action}?\n\n"
            "Sim: aplicar o ajuste\nNão: descartar o ajuste\nCancelar: continuar ajustando",
            parent=self,
        )
        if answer is None:
            return False
        if answer:
            self.apply_group_adjustment()
        else:
            self.cancel_group_adjustment()
        return True

    def cycle_rgb_channel(self, step: int):
        self.selected_rgb_channel = (self.selected_rgb_channel + step) % 3
        self.refresh_color_sliders_ui()

    def nudge_active_slider(self, delta: int):
        if len(self.selected_indices) != 1:
            self.status_bar.config(text="Com várias cores selecionadas, use o ajuste em grupo (HSB).")
            return
        if self.has_pending_adjustment():
            self.status_bar.config(text="Aplique ou cancele o ajuste em grupo antes de editar uma cor em RGB.")
            return
        scales = [self.scale_r, self.scale_g, self.scale_b]
        active_scale = scales[self.selected_rgb_channel]
        cur_val = active_scale.get()
        new_val = max(0, min(31, cur_val + delta))
        active_scale.set(new_val)
        self.on_slider_moved(self.selected_rgb_channel, new_val)

    def on_slider_moved(self, channel: int, new_val: int):
        if self.updating_sliders:
            return
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        if self.active_color_variant not in ("C", "D") or self.has_pending_adjustment() or len(self.selected_indices) != 1:
            return
        self.group_adjustment = None  # a neutral group adjustment would start from stale colors

        words = self.active_palettes[fighter_key][self.active_color_variant]
        old_word = words[self.selected_color_idx]
        r5, g5, b5 = neogeo_to_rgb5(old_word)
        dark = (old_word >> 15) & 1

        if channel == 0:
            r5 = new_val
        elif channel == 1:
            g5 = new_val
        elif channel == 2:
            b5 = new_val

        new_word = rgb5_to_neogeo(r5, g5, b5, dark)
        words[self.selected_color_idx] = new_word

        # Fast partial refresh: update preview box and canvas without recreating entire panel
        self.refresh_display_color_edit_fast()

    def set_swatch_color(self, rgb):
        """Give the open swatch the console color nearest to ``rgb`` (C or D, one swatch, no pending group)."""
        if self.active_color_variant not in ("C", "D") or len(self.selected_indices) != 1 or self.has_pending_adjustment():
            self.status_bar.config(text="Abra a paleta C ou D e escolha uma só cor (sem ajuste em grupo pendente).")
            return False
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        self.group_adjustment = None
        self.active_palettes[fighter_key][self.active_color_variant][self.selected_color_idx] = rgb_to_neogeo(*rgb)
        self.refresh_display()
        return True

    def choose_swatch_color(self):
        if self.active_color_variant not in ("C", "D"):
            self.status_bar.config(text="A e B são só para consulta; abra C ou D para trocar uma cor.")
            return
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        word = self.active_palettes[fighter_key][self.active_color_variant][self.selected_color_idx]
        picked = self.ask_color(neogeo_to_hex(word), f"Cor do índice #{self.selected_color_idx}")
        if picked:
            self.set_swatch_color(crop_backgrounds.from_hex(picked))

    def on_source_canvas_click(self, event, add: bool = False, span: bool = False):
        if self.current_mode != "color":
            return
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        idle = self.cached_idle[fighter_key]

        scale = self.color_sprite_scale(idle)
        ox, oy = self.COLOR_SPRITE_ORIGIN
        px = (event.x - ox) // scale
        py = (event.y - oy) // scale

        if 0 <= px < idle.width and 0 <= py < idle.height:
            pixel_val = idle.getpixel((px, py))
            if 1 <= pixel_val <= 15:
                before = self.selected_indices, self.selected_color_idx
                if span:
                    self.select_color_range(pixel_val, keep=add)
                else:
                    self.select_color_index(pixel_val, add=add or self.multi_select_var.get())
                if (self.selected_indices, self.selected_color_idx) != before:
                    self.status_bar.config(text=f"Cor do sprite: índice #{pixel_val}. Grupo: {self.group_text()}")

    # -------------------------------------------------------------------------
    # Display Refresh Logic
    # -------------------------------------------------------------------------
    def refresh_display(self):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        profile = self.profiles[fighter_key]
        theme = get_theme(profile.get("team", "special_ops"))

        if self.current_mode == "color":
            # Switch right panel
            self.crop_panel.pack_forget()
            self.color_panel.pack(fill=tk.BOTH, expand=True)
            self.apply_tab_layout()
            self.left_title.config(text=f" Pose parada de {profile['name']} - aba Cores ")
            self.refresh_color_edit_view()
        else:
            # Switch right panel
            self.color_panel.pack_forget()
            self.crop_panel.pack(fill=tk.BOTH, expand=True)
            self.apply_tab_layout()
            self.left_title.config(text=" Sprite de origem e área de corte ")
            self.refresh_crop_view(fighter_key, profile, theme)

    def apply_tab_layout(self):
        """Each tab claims its own space: Colors gives the sprite the window, controls on the right."""
        width = COLOR_PANEL_WIDTH if self.current_mode == "color" else CROP_PANEL_WIDTH
        if int(self.right_box.cget("width")) != width:
            self.right_box.config(width=width)
        if self.current_mode == "portrait":
            if not self.kind_bar.winfo_manager():
                self.kind_bar.pack(fill=tk.X, pady=(0, 14), before=self.info_label)
            self.refresh_kind_bar()
        else:
            self.kind_bar.pack_forget()
        if self.current_mode != "color":
            self.refresh_background_bar()

    def portrait_composite(self, fighter_key: str, profile: dict, crop_x: int, size: tuple, background=None) -> Image.Image:
        """The victory illustration cropped at ``crop_x`` to ``size``, in its game colors.

        With ``background`` (top, bottom) the portrait sits on that gradient instead of being transparent.
        """
        layers = self.cached_victory[fighter_key]
        palettes = self.cached_palettes[fighter_key]["victory_rgb"]
        comp = Image.new("RGBA", size, (0, 0, 0, 0))
        for layer, palette, origin in zip(layers, palettes, (0, profile["victory_dx"])):
            rgba = sprite_rgba(_aligned_crop(layer, origin, crop_x, size), palette)
            comp.alpha_composite(rgba)
        if background is not None:
            comp = Image.alpha_composite(crop_backgrounds.gradient(*background, size), comp)
        return comp

    def refresh_crop_view(self, fighter_key: str, profile: dict, theme):
        kind = self.crop_kind
        if kind == "head":
            x, y, w, h = profile["head_crop"]
            self.info_label.config(text=f"Grade\nX={x}  Y={y}  ({w}×{h} px)")
        else:
            key, w, h, name = PORTRAIT_CROPS[kind]
            other_key, other_w, other_h, other_name = PORTRAIT_CROPS["order" if kind == "victory" else "victory"]
            self.info_label.config(
                text=f"{name}: X={profile[key]} ({w}×{h} px)\n{other_name}: X={profile[other_key]} ({other_w}×{other_h} px)"
            )

        # Left: the full sprite with the crop rectangle(s), as large as the canvas allows
        self.source_canvas.delete("all")
        if kind == "head":
            idle = self.cached_idle[fighter_key]
            scale = self.crop_scale(idle.width, idle.height, 3)
            sprite = sprite_rgba(idle, self.cached_palettes[fighter_key]["grid_rgb"])
            disp = sprite.resize((idle.width * scale, idle.height * scale), Image.NEAREST)
            self._src_photo = ImageTk.PhotoImage(disp, master=self)
            head_bg = crop_backgrounds.to_hex(self.background_colors(fighter_key, "head")[0])
            self.source_canvas.create_rectangle(20, 20, 20 + disp.width, 20 + disp.height, fill=head_bg, outline="")
            self.source_canvas.create_image(20, 20, anchor=tk.NW, image=self._src_photo)

            x, y, w, h = profile["head_crop"]
            bx0, by0 = 20 + x * scale, 20 + y * scale
            bx1, by1 = bx0 + w * scale, by0 + h * scale
            self.source_canvas.create_rectangle(bx0, by0, bx1, by1, outline="#EF4444", width=2)
            self.source_canvas.create_text(bx0, by0 - 8, text=f"({x}, {y})", fill="#EF4444", anchor=tk.W, font=("Segoe UI", 9, "bold"))
        else:
            v_layers = self.cached_victory[fighter_key]
            dx = profile["victory_dx"]
            total_w = max(v_layers[0].width, v_layers[1].width + dx)
            total_h = max(v_layers[0].height, v_layers[1].height)
            scale = self.crop_scale(total_w, total_h, 2)

            pals = self.cached_palettes[fighter_key]["victory_rgb"]
            comp = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
            for layer, palette, ox in zip(v_layers, pals, (0, dx)):
                comp.alpha_composite(sprite_rgba(layer, palette), (ox, 0))

            disp = comp.resize((comp.width * scale, comp.height * scale), Image.NEAREST)
            self._src_photo = ImageTk.PhotoImage(disp, master=self)
            other = "order" if kind == "victory" else "victory"
            self._stage_backgrounds = []
            for drawn in (other, kind):
                key, w, h, _name = PORTRAIT_CROPS[drawn]
                top, bottom = self.background_colors(fighter_key, drawn)
                photo = ImageTk.PhotoImage(crop_backgrounds.gradient(top, bottom, (w * scale, h * scale)), master=self)
                self._stage_backgrounds.append(photo)
                self.source_canvas.create_image(20 + profile[key] * scale, 20, anchor=tk.NW, image=photo)
            self.source_canvas.create_image(20, 20, anchor=tk.NW, image=self._src_photo)

            # Both crops on the one sprite: the idle one dashed underneath, the one being moved on top.
            for drawn in (other, kind):
                key, w, h, name = PORTRAIT_CROPS[drawn]
                active = drawn == kind
                color = CROP_ACTIVE if active else CROP_IDLE
                crop_x = profile[key]
                bx0, by0 = 20 + crop_x * scale, 20
                bx1, by1 = bx0 + w * scale, by0 + h * scale
                style = {} if active else {"dash": (5, 4)}
                self.source_canvas.create_rectangle(bx0, by0, bx1, by1, outline=color, width=2 if active else 1, **style)
                self.source_canvas.create_text(
                    bx0 + 6, by0 + 10 if active else by1 - 10, text=f"{name}  X={crop_x}",
                    fill=color, anchor=tk.W, font=("Segoe UI", 9, "bold"),
                )

        # Right: live preview, enlarged and at the real size
        self.preview_canvas.delete("all")
        if kind == "head":
            x, y, w, h = profile["head_crop"]
            crop = self.cached_idle[fighter_key].crop((x, y, x + w, y + h))
            raw_pal = self.cached_palettes[fighter_key]["grid_raw"]
            head_rgb = self.background_colors(fighter_key, "head")[0]
            themed = replace(theme, primary_color=rgb_to_neogeo(*head_rgb))  # the cell's background is the chosen color
            styled_cell, new_pal_bytes = style_grid_cell(crop, raw_pal, themed)

            words = [int.from_bytes(new_pal_bytes[i:i + 2], "big") for i in range(0, 32, 2)]
            preview_rgb = []
            for word in words:
                preview_rgb.extend(neogeo_to_rgb(word))
            preview_rgb += [0] * (768 - len(preview_rgb))

            styled_cell.putpalette(preview_rgb)
            cell = styled_cell.convert("RGBA")
            zoom = 8
            self._cell_photo = ImageTk.PhotoImage(cell.resize((24 * zoom, 16 * zoom), Image.NEAREST), master=self)
            self._cell_real = ImageTk.PhotoImage(cell, master=self)

            self.preview_canvas.create_text(188, 18, text="Célula da grade (ampliada 8x)", fill=FG_TEXT, font=FONT_BOLD)
            self.preview_canvas.create_image(188, 100, anchor=tk.CENTER, image=self._cell_photo)
            self.preview_canvas.create_text(188, 190, text="Tamanho real (24×16)", fill=FG_TEXT, font=FONT_BOLD)
            self.preview_canvas.create_image(188, 222, anchor=tk.CENTER, image=self._cell_real)
            self.preview_canvas.create_text(
                188, 285, text="Moldura branca, fundo na cor escolhida\ne contorno branco automático",
                fill=FG_MUTED, justify=tk.CENTER, font=("Segoe UI", 9)
            )
        else:
            key, w, h, name = PORTRAIT_CROPS[kind]
            backdrop = self.background_colors(fighter_key, kind)
            image = self.portrait_composite(fighter_key, profile, profile[key], (w, h), backdrop)
            zoom, top = 2, 14
            self._port_photo = ImageTk.PhotoImage(image.resize((w * zoom, h * zoom), Image.NEAREST), master=self)
            self._port_real = ImageTk.PhotoImage(image, master=self)
            left = 8
            real_left = left + w * zoom + 18
            self.preview_canvas.create_image(left, top, anchor=tk.NW, image=self._port_photo)
            self.preview_canvas.create_rectangle(left - 3, top - 3, left + w * zoom + 3, top + h * zoom + 3, outline=CROP_ACTIVE, width=2)
            self.preview_canvas.create_image(real_left, top, anchor=tk.NW, image=self._port_real)
            self.preview_canvas.create_text(real_left, top + h + 14, text="tamanho real", fill=FG_MUTED, anchor=tk.W, font=("Segoe UI", 9))
            self.preview_canvas.create_text(
                left + w * zoom // 2, top + h * zoom + 22, text=f"{name}  {w}×{h}  (ampliado {zoom}x)",
                fill=CROP_ACTIVE, font=("Segoe UI", 9, "bold"),
            )

    def crop_scale(self, width: int, height: int, fallback: int) -> int:
        """Whole-number zoom that fits a ``width`` x ``height`` sprite in the left canvas; ``fallback`` until it is on screen."""
        canvas_w, canvas_h = self.source_canvas.winfo_width(), self.source_canvas.winfo_height()
        if canvas_w <= 1 or canvas_h <= 1:
            return fallback
        return max(1, min((canvas_w - 40) // width, (canvas_h - 60) // height, 8))

    def refresh_color_edit_view(self):
        """Full refresh for Color Edit mode: renders idle sprite with active palette and updates UI."""
        self.update_color_edit_states()
        self.refresh_color_sprite_on_canvas()
        self.refresh_color_swatches()
        self.refresh_color_sliders_ui()

    COLOR_SPRITE_ORIGIN = (30, 20)
    COLOR_SPRITE_MARGIN = (60, 80)  # room left for the origin and the two caption lines

    def color_sprite_scale(self, idle) -> int:
        """Whole-number zoom that fits the sprite in the canvas; 3 until the canvas is on screen."""
        width, height = self.source_canvas.winfo_width(), self.source_canvas.winfo_height()
        if width <= 1 or height <= 1:
            return 3
        fit = min((width - self.COLOR_SPRITE_MARGIN[0]) // idle.width,
                  (height - self.COLOR_SPRITE_MARGIN[1]) // idle.height)
        return max(1, min(fit, 8))

    def on_source_canvas_resized(self, event):
        if (event.width, event.height) == getattr(self, "_canvas_size", None):
            return
        self._canvas_size = (event.width, event.height)
        if self.current_mode == "color":
            self.refresh_color_sprite_on_canvas()
        else:
            fighter_key = FIGHTERS[self.current_fighter_idx][0]
            profile = self.profiles[fighter_key]
            self.refresh_crop_view(fighter_key, profile, get_theme(profile.get("team", "special_ops")))

    def refresh_color_sprite_on_canvas(self):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        idle = self.cached_idle[fighter_key]
        words = self.active_palettes[fighter_key][self.active_color_variant]
        scale = self.color_sprite_scale(idle)
        self.color_preview_image = color_preview(idle, words, scale)
        self._src_photo = ImageTk.PhotoImage(self.color_preview_image, master=self)

        self.source_canvas.delete("all")
        ox, oy = self.COLOR_SPRITE_ORIGIN
        self.source_canvas.create_image(ox, oy, anchor=tk.NW, image=self._src_photo)

        info_header = f"Pose Parada — Exibindo Paleta {self.active_color_variant}"
        if self.active_color_variant in ("A", "B"):
            info_header += " (Nativa do SVC — Somente Leitura)"
        else:
            info_header += " (KOF Extra — Totalmente Editável)"
        self.source_canvas.create_text(ox, oy + idle.height * scale + 14, text=info_header, fill=ACCENT, anchor=tk.W, font=("Segoe UI", 9, "bold"))
        self.source_canvas.create_text(ox, oy + idle.height * scale + 32, text="Clique no sprite para escolher a cor; com Selecionar várias (ou Ctrl) o clique liga e desliga.", fill="#9CA3AF", anchor=tk.W, font=("Segoe UI", 8))

    def refresh_color_swatches(self):
        self.refresh_variant_tiles()
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        words = self.active_palettes[fighter_key][self.active_color_variant]

        for i, box in enumerate(self.swatch_widgets, start=1):
            w = words[i]
            hex_color = neogeo_to_hex(w)
            r, g, b = neogeo_to_rgb24(w)
            # Choose text color (black or white) for readability
            luminance = 0.299 * r + 0.587 * g + 0.114 * b
            fg_color = "#000000" if luminance > 128 else "#FFFFFF"

            if i == self.selected_color_idx:
                border_color, label = self.SWATCH_FOCUS, f"[{i}]"
            elif i in self.selected_indices:
                border_color, label = self.SWATCH_GROUP, f"+{i}"
            else:
                border_color, label = self.SWATCH_IDLE, f"#{i}"

            box.config(
                text=label,
                bg=hex_color,
                fg=fg_color,
                highlightbackground=border_color,
                highlightcolor=border_color,
            )
        self.refresh_group_panel()

    def group_text(self) -> str:
        return ", ".join(f"#{i}" for i in self.selected_indices)

    def refresh_group_panel(self):
        """Group summary, slider values, before/after strip and the pending state."""
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        words = self.active_palettes[fighter_key][self.active_color_variant]
        count = len(self.selected_indices)
        self.group_label.config(
            text=f"Grupo: {self.group_text()} ({colors_text(count)})"
        )
        for (label, unit), value in zip(self.hsb_value_labels, self.group_hsb_values()):
            label.config(text=f"{value:+d}{unit}" if value else f"0{unit}")

        adjustment = self.group_adjustment
        before = adjustment.baseline if adjustment is not None else words
        strip = self.group_strip
        strip.delete("all")
        width = max(strip.winfo_width(), 300)
        cell = min(36, (width - 44) // max(count, 1))
        strip.create_text(2, 8, text="antes", fill="#9CA3AF", anchor=tk.W, font=("Segoe UI", 7))
        strip.create_text(2, 22, text="agora", fill="#9CA3AF", anchor=tk.W, font=("Segoe UI", 7))
        for n, index in enumerate(self.selected_indices):
            x = 40 + n * cell
            strip.create_rectangle(x, 1, x + cell - 2, 14, fill=neogeo_to_hex(before[index]), outline="")
            strip.create_rectangle(x, 16, x + cell - 2, 29, fill=neogeo_to_hex(words[index]), outline="")

        if self.active_color_variant not in ("C", "D"):
            text, color = "A e B são só para consulta.", "#9CA3AF"
        elif self.has_pending_adjustment():
            text, color = "Pendente: Aplicar ou Cancelar. O RGB volta depois.", self.SWATCH_FOCUS
        else:
            text, color = "Mova um controle para ajustar o grupo. Duplo clique zera.", "#9CA3AF"
        self.group_state_label.config(text=text, fg=color)

    def refresh_color_sliders_ui(self):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        words = self.active_palettes[fighter_key][self.active_color_variant]
        word = words[self.selected_color_idx]
        r5, g5, b5 = neogeo_to_rgb5(word)
        hex_color = neogeo_to_hex(word)

        # Update preview box and text
        self.color_preview_box.config(bg=hex_color)
        channel_names = ["R", "G", "B"]
        self.color_info_label.config(
            text=f"Índice #{self.selected_color_idx} [Canal ativo: {channel_names[self.selected_rgb_channel]}]\n"
                 f"Hex: {hex_color} | NeoGeo: 0x{word:04X}"
        )

        # Highlight active channel label
        self.lbl_r.config(underline=0 if self.selected_rgb_channel == 0 else -1)
        self.lbl_g.config(underline=0 if self.selected_rgb_channel == 1 else -1)
        self.lbl_b.config(underline=0 if self.selected_rgb_channel == 2 else -1)

        # Update sliders and numbers without retriggering callback
        self.updating_sliders = True
        self.scale_r.set(r5)
        self.val_r.config(text=str(r5))
        self.scale_g.set(g5)
        self.val_g.config(text=str(g5))
        self.scale_b.set(b5)
        self.val_b.config(text=str(b5))
        self.updating_sliders = False

    def refresh_display_color_edit_fast(self):
        """Fast update when moving a slider: redraws canvas and swatch without reconstructing frames."""
        self.refresh_color_sprite_on_canvas()
        self.refresh_color_swatches()
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        words = self.active_palettes[fighter_key][self.active_color_variant]
        word = words[self.selected_color_idx]
        r5, g5, b5 = neogeo_to_rgb5(word)
        hex_color = neogeo_to_hex(word)

        self.color_preview_box.config(bg=hex_color)
        channel_names = ["R", "G", "B"]
        self.color_info_label.config(
            text=f"Índice #{self.selected_color_idx} [Canal ativo: {channel_names[self.selected_rgb_channel]}]\n"
                 f"Hex: {hex_color} | NeoGeo: 0x{word:04X}"
        )
        self.val_r.config(text=str(r5))
        self.val_g.config(text=str(g5))
        self.val_b.config(text=str(b5))

    # -------------------------------------------------------------------------
    # Save Logic
    # -------------------------------------------------------------------------
    def save_current_profile(self, event=None):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]

        if self.current_mode == "color":
            if not self.resolve_pending_adjustment("salvar"):
                return
            try:
                with lock_palette_file(self.custom_palette_path):
                    saved = self.read_saved_colors()
                    saved.setdefault(fighter_key, {}).update(
                        {variant: list(self.active_palettes[fighter_key][variant]) for variant in ("C", "D")}
                    )
                    save_custom_palettes(saved, self.custom_palette_path)
            except (OSError, ValueError) as exc:
                messagebox.showerror("Paletas C e D", str(exc), parent=self)
                return
            self.custom_store = saved
            self.status_bar.config(
                text=f"Paletas C e D de {fighter_key.upper()} gravadas no disco; ainda não estão no Ensaio.")
            messagebox.showinfo(
                "Paletas Salvas",
                f"Paletas C e D de {fighter_key.upper()} gravadas no disco em:\n{self.custom_palette_path}\n\n"
                "Elas ainda não estão no Ensaio: o Jogar-Ensaio só as mostra depois que um novo "
                "candidato for montado com elas e publicado.",
            )
            return

        profile = self.profiles[fighter_key]
        filepath = HERE / f"selection_{fighter_key}.py"

        text = filepath.read_text(encoding="utf-8")
        # Update head_crop
        hx, hy, hw, hh = profile["head_crop"]
        text = re.sub(r'("head_crop":\s*)\([^)]+\)', f'\\g<1>({hx}, {hy}, {hw}, {hh})', text)

        # Update victory_crop_x
        vx = profile["victory_crop_x"]
        text = re.sub(r'("victory_crop_x":\s*)\d+', f'\\g<1>{vx}', text)

        # Update order_crop_x
        ox = profile["order_crop_x"]
        text = re.sub(r'("order_crop_x":\s*)\d+', f'\\g<1>{ox}', text)

        filepath.write_text(text, encoding="utf-8")
        try:
            self.backgrounds.save(self.backgrounds_path)
        except OSError as exc:
            messagebox.showerror("Fundos dos recortes", str(exc), parent=self)
            return

        # Automatically rebuild ROMs in the candidate so Jogar-Ensaio is immediately updated
        roms_msg = ""
        prepare_script = PRIVATE / "work/special-ops-trio/cand-selection/prepare.py"
        if prepare_script.exists():
            try:
                import subprocess
                subprocess.run([sys.executable, str(prepare_script)], check=True, capture_output=True)
                roms_msg = "\nROMs do Ensaio atualizadas automaticamente."
            except Exception as e:
                roms_msg = f"\n(Aviso ao atualizar ROMs: {e})"

        self.status_bar.config(text=f"Salvo em selection_{fighter_key}.py! [Head: ({hx},{hy}), Vic: {vx}, Ord: {ox}] {roms_msg.strip()}")
        messagebox.showinfo(
            "Corte Salvo",
            f"Configurações de {fighter_key.upper()} salvas com sucesso em:\n{filepath.name}\n\n"
            f"• Head crop: ({hx}, {hy}, {hw}, {hh})\n"
            f"• Victory crop X: {vx}\n"
            f"• Order crop X: {ox}{roms_msg}\n\n"
            "Os fundos escolhidos foram gravados no editor; o build do jogo ainda não os lê.\n\n"
            "Você já pode abrir o Jogar-Ensaio.cmd para conferir!",
        )


def colors_text(count: int) -> str:
    return f"{count} {'cor' if count == 1 else 'cores'}"


def color_preview(idle, words, scale):
    sprite = idle.copy()
    rgb = words_to_rgb_flat(words)
    sprite.putpalette(rgb + [0] * (768 - len(rgb)))
    sprite.info["transparency"] = 0
    return sprite.convert("RGBA").resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)


class PaletteLibraryDialog(tk.Toplevel):
    """Saved palettes of one fighter as a gallery of thumbnails: click one, then load it in C or D."""

    THUMB = (88, 88)
    COLUMNS = 3

    def __init__(self, editor: CropAdjusterApp, fighter: str):
        super().__init__(editor)
        self.configure(bg=BG_WINDOW)
        self.editor = editor
        self.fighter = fighter
        self.library = editor.palette_library
        self.items = {}
        self.tiles = {}
        self._thumbs = []
        self.preview_image = None
        self.title(f"Biblioteca de paletas - {editor.profiles[fighter]['name']}")
        self.transient(editor)
        self.resizable(False, False)

        body = tk.Frame(self, bg=BG_WINDOW, padx=16, pady=16)
        body.pack(fill=tk.BOTH, expand=True)

        left = tk.Frame(body, bg=BG_WINDOW)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        tk.Label(left, text="Paletas guardadas", fg=FG_MUTED, bg=BG_WINDOW, font=FONT_BOLD, anchor=tk.W).pack(fill=tk.X, pady=(0, 6))
        shell = tk.Frame(left, bg=BG_PANEL)
        shell.pack(fill=tk.BOTH, expand=True)
        self.gallery = tk.Canvas(shell, bg=BG_PANEL, width=self.COLUMNS * (self.THUMB[0] + 30), height=360, highlightthickness=0)
        scrollbar = ttk.Scrollbar(shell, orient=tk.VERTICAL, command=self.gallery.yview)
        self.gallery.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.gallery.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.gallery_inner = tk.Frame(self.gallery, bg=BG_PANEL, padx=8, pady=8)
        self.gallery.create_window((0, 0), window=self.gallery_inner, anchor="nw")
        self.gallery_inner.bind("<Configure>", lambda e: self.gallery.configure(scrollregion=self.gallery.bbox("all")))
        self.gallery.bind("<Enter>", lambda e: self.gallery.bind_all("<MouseWheel>", self.on_wheel))
        self.gallery.bind("<Leave>", lambda e: self.gallery.unbind_all("<MouseWheel>"))

        right = tk.Frame(body, bg=BG_WINDOW, width=260)
        right.grid(row=0, column=1, sticky="new")
        self.preview = tk.Label(right, bg=BG_PANEL)
        self.preview.pack(fill=tk.X, pady=(0, 10))
        self.preset = tk.StringVar(master=self)
        self.selected_name = tk.Label(right, textvariable=self.preset, fg=FG_TEXT, bg=BG_WINDOW, font=FONT_BOLD, wraplength=250, anchor=tk.W, justify=tk.LEFT)
        self.selected_name.pack(fill=tk.X, pady=(0, 8))
        slots = tk.Frame(right, bg=BG_WINDOW)
        slots.pack(fill=tk.X, pady=(0, 10))
        self.load_buttons = {}
        for variant in ("C", "D"):
            button = ttk.Button(slots, text=f"Carregar em {variant}", command=lambda v=variant: self.load_variant(v))
            button.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6) if variant == "C" else 0)
            self.load_buttons[variant] = button
        self.save_button = ttk.Button(right, command=self.save_current)
        self.save_button.pack(fill=tk.X, pady=(0, 6))
        if fighter == "guile":
            ttk.Button(right, text="Importar pacote Guile XI…", command=self.import_pack).pack(fill=tk.X)
        self.notice = tk.Label(right, fg=FG_MUTED, bg=BG_WINDOW, font=("Segoe UI", 9), wraplength=250, anchor=tk.W, justify=tk.LEFT)
        self.notice.pack(fill=tk.X, pady=(12, 0))
        self.reload()
        self.update_idletasks()
        if editor.winfo_viewable():
            self.grab_set()

    def on_wheel(self, event):
        self.gallery.yview_scroll(int(-event.delta / 120), "units")

    def destroy(self):
        try:
            self.gallery.unbind_all("<MouseWheel>")
        except tk.TclError:
            pass
        super().destroy()

    def reload(self, preferred=None):
        try:
            self.items = self.library.entries(self.fighter)
        except (OSError, ValueError) as exc:
            self.notice.config(text=str(exc))
            self.items = {}
        self.build_gallery()
        self.preset.set(preferred if preferred in self.items else next(iter(self.items), ""))
        self.refresh_preview()

    def build_gallery(self):
        for child in self.gallery_inner.winfo_children():
            child.destroy()
        self.tiles, self._thumbs = {}, []
        if not self.items:
            tk.Label(self.gallery_inner, text="Nenhuma paleta guardada ainda.", fg=FG_MUTED, bg=BG_PANEL, font=FONT_UI).grid(row=0, column=0, padx=8, pady=8)
            return
        idle = self.editor.cached_idle[self.fighter]
        for position, (name, words) in enumerate(self.items.items()):
            image = color_preview(idle, words, 1)
            image.thumbnail(self.THUMB, Image.Resampling.NEAREST)
            photo = ImageTk.PhotoImage(image, master=self)
            self._thumbs.append(photo)
            tile = tk.Frame(self.gallery_inner, bg=BG_RAISED, highlightthickness=2, highlightbackground=BG_PANEL, cursor="hand2", padx=4, pady=4)
            tile.grid(row=position // self.COLUMNS, column=position % self.COLUMNS, padx=4, pady=4, sticky="n")
            picture = tk.Label(tile, image=photo, bg=BG_RAISED, bd=0)
            picture.pack()
            caption = tk.Label(tile, text=name, bg=BG_RAISED, fg=FG_TEXT, font=("Segoe UI", 9), wraplength=self.THUMB[0] + 8, width=12)
            caption.pack(pady=(2, 0))
            for widget in (tile, picture, caption):
                widget.bind("<Button-1>", lambda e, n=name: self.select(n))
                widget.bind("<Double-Button-1>", lambda e, n=name: self.select_and_load(n))
            self.tiles[name] = tile

    def select(self, name):
        self.preset.set(name)
        self.refresh_preview()

    def select_and_load(self, name):
        """Double click: load it in the palette that is open in the editor, when that one is C or D."""
        self.select(name)
        variant = self.editor.active_color_variant
        if variant in ("C", "D"):
            self.load_variant(variant)

    def refresh_preview(self):
        words = self.items.get(self.preset.get())
        for button in self.load_buttons.values():
            button.config(state=tk.NORMAL if words else tk.DISABLED)
        for name, tile in self.tiles.items():
            tile.config(highlightbackground=ACCENT if name == self.preset.get() else BG_PANEL)
        variant = self.editor.active_color_variant
        self.save_button.config(
            text=f"Guardar {variant} na biblioteca…",
            state=tk.NORMAL if variant in ("C", "D") else tk.DISABLED,
        )
        # Keep a fixed preview area when opening a fighter with an empty library.
        image = Image.new("RGBA", (240, 250))
        if words:
            idle = color_preview(self.editor.cached_idle[self.fighter], words, 2)
            image.alpha_composite(idle, ((image.width - idle.width) // 2, (image.height - idle.height) // 2))
        self.preview_image = ImageTk.PhotoImage(image, master=self)
        self.preview.config(image=self.preview_image)

    def load_variant(self, variant):
        name = self.preset.get()
        self.editor.apply_library_palette(variant, self.items[name])
        self.refresh_preview()
        self.notice.config(text=f'Paleta "{name}" carregada em {variant}. Use Salvar na aba Cores para gravar.')

    def save_current(self):
        variant = self.editor.active_color_variant
        name = simpledialog.askstring("Guardar paleta", f"Nome para a paleta {variant}", parent=self)
        if name is None:
            return
        try:
            self.library.save(self.fighter, name, self.editor.active_palettes[self.fighter][variant])
        except (OSError, ValueError) as exc:
            self.notice.config(text=str(exc))
            return
        self.reload(name.strip())
        self.notice.config(text="Entrada gravada na biblioteca.")

    def import_pack(self):
        pack = self.editor.assets_private / "mugen" / "XI_Guile" / "XI_Guile"
        initial = pack if pack.is_dir() else self.editor.assets_private
        folder = filedialog.askdirectory(parent=self, title="Pasta do Guile XI com Act e Resources", initialdir=str(initial))
        if not folder:
            return
        try:
            added = self.editor.import_xi_guile_palettes(Path(folder))
        except (OSError, ValueError) as exc:
            self.notice.config(text=str(exc))
            return
        self.reload(added[0] if added else self.preset.get())
        self.notice.config(text=f"{len(added)} paletas novas. {len(self.items)} na biblioteca de Guile.")


def main():
    parser = argparse.ArgumentParser(description="Ajustador de recortes e paletas do Ensaio.")
    parser.add_argument("--assets-private", type=Path, default=PRIVATE, help="Diretório dos insumos privados de origem.")
    args = parser.parse_args()
    app = CropAdjusterApp(assets_private=args.assets_private)
    app.mainloop()


if __name__ == "__main__":
    main()
