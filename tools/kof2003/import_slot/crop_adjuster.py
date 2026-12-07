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
- Tab: Switch tab (Grade, Retrato grande, Retrato de ordem, Cores)
- Ctrl+S or Enter or Save button: Save current crop or the current fighter's private C/D palettes
"""
from __future__ import annotations

import argparse
import importlib
from pathlib import Path
import re
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from PIL import Image, ImageTk

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIVATE = ROOT / "private"
sys.path.insert(0, str(HERE))

from svc_extract import load_svc_rom
from selection_source import render_idle, render_idle_frames, render_frame, _aligned_crop, PALETTE_BASE
from selection_theme import get_theme, style_grid_cell, style_portrait_layers, style_order_layers, neogeo_to_rgb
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

# One tab per task; the key is the editor's mode, the label is the tab text.
MODES = [
    ("head", "Grade"),
    ("victory", "Retrato grande"),
    ("order", "Retrato de ordem"),
    ("color", "Cores"),
]

# Width of the right-hand panel: the crop tabs keep it narrow, the Colors tab gives the
# controls room and leaves the rest of the window to the sprite.
CROP_PANEL_WIDTH = 380
COLOR_PANEL_WIDTH = 470

# Dark theme (text on these backgrounds is at least WCAG AA, 4.5:1).
BG_WINDOW = "#1E1E24"
BG_BAR = "#2A2A32"
FG_TEXT = "#F3F4F6"
FG_MUTED = "#B4B8C2"


class CropAdjusterApp(tk.Tk):
    # Swatch borders: the focused swatch (RGB sliders), the rest of the group, unselected.
    SWATCH_FOCUS = "#F59E0B"
    SWATCH_GROUP = "#38BDF8"
    SWATCH_IDLE = "#1E1E24"

    def __init__(self, *, assets_private: Path = PRIVATE, palette_storage: Path | None = None):
        super().__init__()
        self.title("KOF 2003 e SVC - Ajustador de Recorte e Cores")
        self.geometry("1280x860")
        self.minsize(1000, 700)
        self.configure(bg="#1E1E24")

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
        self.current_mode = "head"  # the selected tab: 'head', 'victory', 'order', 'color'

        # Color edit state
        storage = palette_storage or PALETTES_JSON.parent
        self.custom_palette_path = storage / "custom_palettes.json"
        self.palette_library = PaletteLibrary(storage / "palette-library.json")
        try:
            self.custom_store = self.read_saved_colors()
        except ValueError as exc:
            messagebox.showerror("Paletas C e D", str(exc), parent=self)
            self.destroy()
            return
        self.active_color_variant = "C"   # 'A', 'B', 'C', 'D'
        self.selected_color_idx = 1       # 1..15, the swatch the RGB sliders edit
        self.selected_indices = (1,)      # the swatch group the HSB sliders shift
        self.group_adjustment = None      # GroupAdjustment while the HSB sliders are away from neutral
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
        # Top toolbar
        toolbar = tk.Frame(self, bg="#2A2A32", pady=8, padx=12)
        toolbar.pack(fill=tk.X, side=tk.TOP)

        tk.Label(toolbar, text="Lutador:", fg="#E0E0E0", bg="#2A2A32", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=(0, 6))
        self.fighter_combo = ttk.Combobox(
            toolbar,
            values=[label for _, label in FIGHTERS],
            state="readonly",
            width=22,
            font=("Segoe UI", 10),
        )
        self.fighter_combo.current(0)
        self.fighter_combo.bind("<<ComboboxSelected>>", self.on_fighter_selected)
        self.fighter_combo.pack(side=tk.LEFT, padx=(0, 16))

        # Save button
        save_btn = tk.Button(
            toolbar,
            text="Salvar (Enter)",
            command=self.save_current_profile,
            bg="#16A34A",
            fg="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=12,
            pady=4,
            cursor="hand2",
        )
        save_btn.pack(side=tk.RIGHT, padx=6)

        # Tabs: each one lays out the content area below it (see apply_tab_layout).
        self.apply_dark_tab_style()
        self.tabs = ttk.Notebook(self, style="Editor.TNotebook", takefocus=False)
        self.tabs.pack(fill=tk.X, side=tk.TOP, padx=12, pady=(10, 0))
        self.tab_frames = {}
        for mode_key, mode_label in MODES:
            frame = tk.Frame(self.tabs, bg=BG_WINDOW, height=1)
            self.tabs.add(frame, text=mode_label)
            self.tab_frames[mode_key] = frame
        self.tabs.bind("<<NotebookTabChanged>>", self.on_tab_changed)

        # Main content area (Left: Full sprite; Right: Live preview or the Colors controls)
        content = tk.Frame(self, bg="#1E1E24")
        content.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        # Left panel: Source Sprite
        self.left_box = tk.LabelFrame(
            content,
            text=" Sprite de origem e área de corte ",
            fg="#4ADE80",
            bg="#25252D",
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8,
        )
        self.left_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        self.source_canvas = tk.Canvas(self.left_box, bg="#141418", highlightthickness=0)
        self.source_canvas.pack(fill=tk.BOTH, expand=True)
        self.source_canvas.bind("<Configure>", self.on_source_canvas_resized)
        self.source_canvas.bind("<Button-1>", self.on_source_canvas_click)
        self.source_canvas.bind("<Control-Button-1>", lambda e: self.on_source_canvas_click(e, add=True))

        # Right panel: Previews & Info
        self.right_box = tk.LabelFrame(
            content,
            text=" Visualização em tempo real ",
            fg="#4ADE80",
            bg="#25252D",
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8,
            width=CROP_PANEL_WIDTH,
        )
        self.right_box.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(6, 0))
        self.right_box.pack_propagate(False)

        # Container 1: Crop controls panel
        self.crop_panel = tk.Frame(self.right_box, bg="#25252D")

        self.info_label = tk.Label(
            self.crop_panel,
            text="Coordenadas:",
            fg="#FFFFFF",
            bg="#25252D",
            font=("Consolas", 11, "bold"),
            justify=tk.LEFT,
        )
        self.info_label.pack(anchor=tk.W, pady=(0, 10))

        self.preview_canvas = tk.Canvas(self.crop_panel, bg="#141418", width=340, height=360, highlightthickness=0)
        self.preview_canvas.pack(pady=10)

        help_text = (
            "Atalhos do Teclado:\n"
            " • Setas: Mover corte em 1 px\n"
            " • Shift + Setas: Mover corte em 5 px\n"
            " • Tab: Alternar aba\n"
            " • PageUp / PageDown: Mudar lutador\n"
            " • Enter ou Ctrl+S: Salvar no código\n"
            " • R: Restaurar valores originais"
        )
        self.help_lbl = tk.Label(
            self.crop_panel,
            text=help_text,
            fg=FG_MUTED,
            bg="#1E1E24",
            font=("Segoe UI", 9),
            justify=tk.LEFT,
            padx=8,
            pady=8,
            relief=tk.SUNKEN,
        )
        self.help_lbl.pack(fill=tk.X, side=tk.BOTTOM, pady=4)

        # Container 2: Color Edit panel
        self.color_panel = tk.Frame(self.right_box, bg="#25252D")
        self.build_color_edit_panel()

        # Status bar
        self.status_bar = tk.Label(
            self,
            text="Pronto. Use as abas para ajustar crops ou editar cores.",
            fg=FG_MUTED,
            bg="#18181B",
            font=("Segoe UI", 9),
            anchor=tk.W,
            padx=12,
            pady=4,
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def build_color_edit_panel(self):
        """Construct the dedicated Color Edit controls inside self.color_panel."""
        # Top title & variant selector
        v_frame = tk.Frame(self.color_panel, bg="#25252D")
        v_frame.pack(fill=tk.X, pady=(0, 8))

        tk.Label(v_frame, text="Paleta em edição:", fg="#E0E0E0", bg="#25252D", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0, 4))

        var_subframe = tk.Frame(v_frame, bg="#25252D")
        var_subframe.pack(fill=tk.X)

        self.color_variant_var = tk.StringVar(master=self, value="C")
        for v_code, v_title in [("A", "A (SVC)"), ("B", "B (SVC)"), ("C", "C (KOF)"), ("D", "D (KOF)")]:
            rb = tk.Radiobutton(
                var_subframe,
                text=v_title,
                value=v_code,
                variable=self.color_variant_var,
                command=self.on_color_variant_changed,
                bg="#25252D",
                fg="#FFFFFF",
                selectcolor="#1E1E24",
                activebackground="#25252D",
                activeforeground="#F59E0B",
                font=("Segoe UI", 9, "bold" if v_code in ("C", "D") else "normal"),
            )
            rb.pack(side=tk.LEFT, padx=2)

        # Quick Copy buttons
        copy_frame = tk.Frame(self.color_panel, bg="#25252D")
        copy_frame.pack(fill=tk.X, pady=(0, 8))

        self.btn_copy_a = tk.Button(
            copy_frame,
            text="Copiar da paleta A",
            command=lambda: self.copy_palette_from("A"),
            bg="#374151",
            fg="#FFFFFF",
            font=("Segoe UI", 8),
            relief=tk.FLAT,
            padx=6,
            pady=2,
            cursor="hand2",
        )
        self.btn_copy_a.pack(side=tk.LEFT, padx=(0, 4))

        self.btn_copy_b = tk.Button(
            copy_frame,
            text="Copiar da paleta B",
            command=lambda: self.copy_palette_from("B"),
            bg="#374151",
            fg="#FFFFFF",
            font=("Segoe UI", 8),
            relief=tk.FLAT,
            padx=6,
            pady=2,
            cursor="hand2",
        )
        self.btn_copy_b.pack(side=tk.LEFT, padx=4)
        tk.Button(
            copy_frame, text="Biblioteca de paletas…", command=self.open_palette_library,
            bg="#374151", fg="#FFFFFF", font=("Segoe UI", 8),
            relief=tk.FLAT, padx=6, pady=2, cursor="hand2",
        ).pack(side=tk.LEFT, padx=4)

        # Swatches grid title
        tk.Label(
            self.color_panel,
            text="Cartela de cores (índices 1 a 15):",
            fg="#4ADE80",
            bg="#25252D",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor=tk.W, pady=(4, 2))

        # Swatches frame (3 rows of 5)
        self.swatches_frame = tk.Frame(self.color_panel, bg="#1E1E24", padx=6, pady=6, relief=tk.SUNKEN)
        self.swatches_frame.pack(fill=tk.X, pady=(0, 8))

        self.swatch_widgets = []
        for i in range(1, 16):
            r_idx = (i - 1) // 5
            c_idx = (i - 1) % 5
            box = tk.Label(
                self.swatches_frame,
                text=f"#{i}",
                width=5,
                height=2,
                font=("Consolas", 8, "bold"),
                relief=tk.FLAT,
                bd=0,
                highlightthickness=3,
                highlightbackground=self.SWATCH_IDLE,
                cursor="hand2",
            )
            box.grid(row=r_idx, column=c_idx, padx=3, pady=3, sticky="nsew")
            box.bind("<Button-1>", lambda e, idx=i: self.select_color_index(idx))
            box.bind("<Control-Button-1>", lambda e, idx=i: self.select_color_index(idx, add=True))
            self.swatch_widgets.append(box)

        for col in range(5):
            self.swatches_frame.columnconfigure(col, weight=1)

        self.build_group_hsb_box()

        # Color Detail & Sliders Box
        sliders_box = tk.LabelFrame(
            self.color_panel,
            text=" Ajuste fino de uma amostra — RGB555 (0 a 31) ",
            fg="#F59E0B",
            bg="#25252D",
            font=("Segoe UI", 9, "bold"),
            padx=8,
            pady=6,
        )
        sliders_box.pack(fill=tk.X, pady=(0, 4))

        # Selected color indicator header
        ind_frame = tk.Frame(sliders_box, bg="#25252D")
        ind_frame.pack(fill=tk.X, pady=(0, 6))

        self.color_preview_box = tk.Label(
            ind_frame,
            text="",
            width=8,
            height=2,
            relief=tk.SOLID,
            bd=2,
        )
        self.color_preview_box.pack(side=tk.LEFT, padx=(0, 10))

        self.color_info_label = tk.Label(
            ind_frame,
            text="Índice #1\nNeoGeo: 0x0000",
            fg="#FFFFFF",
            bg="#25252D",
            font=("Consolas", 10, "bold"),
            justify=tk.LEFT,
        )
        self.color_info_label.pack(side=tk.LEFT, anchor=tk.W)

        # 3 Sliders: R, G, B
        slider_grid = tk.Frame(sliders_box, bg="#25252D")
        slider_grid.pack(fill=tk.X)

        # Red
        self.lbl_r = tk.Label(slider_grid, text="R (Vermelho):", fg="#EF4444", bg="#25252D", font=("Segoe UI", 9, "bold"), width=12, anchor=tk.W)
        self.lbl_r.grid(row=0, column=0, sticky="w", pady=2)
        self.val_r = tk.Label(slider_grid, text="0", fg="#EF4444", bg="#25252D", font=("Consolas", 10, "bold"), width=3)
        self.val_r.grid(row=0, column=1, sticky="w", pady=2)
        self.scale_r = tk.Scale(
            slider_grid, from_=0, to=31, orient=tk.HORIZONTAL, showvalue=0, bg="#25252D", fg="#EF4444",
            activebackground="#EF4444", highlightthickness=0, command=lambda v: self.on_slider_moved(0, int(v))
        )
        self.scale_r.grid(row=0, column=2, sticky="ew", padx=(4, 0), pady=2)

        # Green
        self.lbl_g = tk.Label(slider_grid, text="G (Verde):", fg="#22C55E", bg="#25252D", font=("Segoe UI", 9, "bold"), width=12, anchor=tk.W)
        self.lbl_g.grid(row=1, column=0, sticky="w", pady=2)
        self.val_g = tk.Label(slider_grid, text="0", fg="#22C55E", bg="#25252D", font=("Consolas", 10, "bold"), width=3)
        self.val_g.grid(row=1, column=1, sticky="w", pady=2)
        self.scale_g = tk.Scale(
            slider_grid, from_=0, to=31, orient=tk.HORIZONTAL, showvalue=0, bg="#25252D", fg="#22C55E",
            activebackground="#22C55E", highlightthickness=0, command=lambda v: self.on_slider_moved(1, int(v))
        )
        self.scale_g.grid(row=1, column=2, sticky="ew", padx=(4, 0), pady=2)

        # Blue
        self.lbl_b = tk.Label(slider_grid, text="B (Azul):", fg="#38BDF8", bg="#25252D", font=("Segoe UI", 9, "bold"), width=12, anchor=tk.W)
        self.lbl_b.grid(row=2, column=0, sticky="w", pady=2)
        self.val_b = tk.Label(slider_grid, text="0", fg="#38BDF8", bg="#25252D", font=("Consolas", 10, "bold"), width=3)
        self.val_b.grid(row=2, column=1, sticky="w", pady=2)
        self.scale_b = tk.Scale(
            slider_grid, from_=0, to=31, orient=tk.HORIZONTAL, showvalue=0, bg="#25252D", fg="#38BDF8",
            activebackground="#38BDF8", highlightthickness=0, command=lambda v: self.on_slider_moved(2, int(v))
        )
        self.scale_b.grid(row=2, column=2, sticky="ew", padx=(4, 0), pady=2)

        slider_grid.columnconfigure(2, weight=1)

        # Instructions / Help box
        c_help_text = (
            "Clique escolhe a cor; Ctrl+clique põe ou tira do grupo.\n"
            "Setas ←/→ mudam o canal RGB (Shift: 5); ↑/↓ trocam o canal.\n"
            "C / D trocam a paleta. Esc cancela o ajuste em grupo.\n"
            "Enter grava C e D no disco (não publica no Ensaio)."
        )
        c_help_lbl = tk.Label(
            self.color_panel,
            text=c_help_text,
            fg=FG_MUTED,
            bg="#1E1E24",
            font=("Segoe UI", 9),
            justify=tk.LEFT,
            anchor=tk.W,
            wraplength=COLOR_PANEL_WIDTH - 60,
            padx=8,
            pady=6,
            relief=tk.SUNKEN,
        )
        c_help_lbl.pack(fill=tk.X, side=tk.BOTTOM, pady=4)

    def build_group_hsb_box(self):
        """Hue / saturation / brightness sliders that shift the selected swatch group together."""
        box = tk.LabelFrame(
            self.color_panel,
            text=" Ajuste em grupo — Matiz, Saturação, Brilho ",
            fg=self.SWATCH_GROUP,
            bg="#25252D",
            font=("Segoe UI", 9, "bold"),
            padx=8,
            pady=4,
        )
        box.pack(fill=tk.X, pady=(0, 8))
        self.group_label = tk.Label(box, fg="#E0E0E0", bg="#25252D", font=("Segoe UI", 9), anchor=tk.W, justify=tk.LEFT)
        self.group_label.pack(fill=tk.X)

        grid = tk.Frame(box, bg="#25252D")
        grid.pack(fill=tk.X)
        self.hsb_value_labels = []
        scales = []
        for row, (title, limit, unit) in enumerate(
            (("Matiz", HUE_LIMIT, "°"), ("Saturação", LEVEL_LIMIT, "%"), ("Brilho", LEVEL_LIMIT, "%"))
        ):
            tk.Label(grid, text=title, fg="#E0E0E0", bg="#25252D", font=("Segoe UI", 9, "bold"), width=10, anchor=tk.W).grid(row=row, column=0, sticky="w")
            value = tk.Label(grid, text=f"0{unit}", fg="#E0E0E0", bg="#25252D", font=("Consolas", 10, "bold"), width=5, anchor=tk.E)
            value.grid(row=row, column=1, sticky="e")
            scale = tk.Scale(
                grid, from_=-limit, to=limit, orient=tk.HORIZONTAL, showvalue=0, resolution=1,
                bg="#25252D", fg="#E0E0E0", activebackground=self.SWATCH_GROUP, highlightthickness=0,
                command=self.on_group_hsb_moved,
            )
            scale.grid(row=row, column=2, sticky="ew", padx=(6, 0))
            scale.bind("<Double-Button-1>", lambda e, s=scale: self.reset_one_hsb_slider(s))
            self.hsb_value_labels.append((value, unit))
            scales.append(scale)
        grid.columnconfigure(2, weight=1)
        self.scale_hue, self.scale_sat, self.scale_bri = scales
        self.hsb_scales = tuple(scales)

        self.group_strip = tk.Canvas(box, height=30, bg="#1E1E24", highlightthickness=0)
        self.group_strip.pack(fill=tk.X, pady=(4, 2))

        actions = tk.Frame(box, bg="#25252D")
        actions.pack(fill=tk.X, pady=(2, 0))
        self.btn_group_apply = tk.Button(
            actions, text="Aplicar", command=self.apply_group_adjustment, bg="#16A34A", fg="#FFFFFF",
            disabledforeground="#8B909C", font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=10, cursor="hand2",
        )
        self.btn_group_apply.pack(side=tk.LEFT)
        self.btn_group_cancel = tk.Button(
            actions, text="Cancelar (Esc)", command=self.cancel_group_adjustment, bg="#374151", fg="#FFFFFF",
            disabledforeground="#8B909C", font=("Segoe UI", 9), relief=tk.FLAT, padx=10, cursor="hand2",
        )
        self.btn_group_cancel.pack(side=tk.LEFT, padx=6)
        self.group_state_label = tk.Label(actions, fg=FG_MUTED, bg="#25252D", font=("Segoe UI", 8), anchor=tk.W, justify=tk.LEFT, wraplength=150)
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
        style.configure("Editor.TNotebook", background=BG_WINDOW, borderwidth=0, tabmargins=(0, 0, 0, 0))
        style.configure("Editor.TNotebook.Tab", background=BG_BAR, foreground=FG_MUTED,
                        padding=(18, 8), font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Editor.TNotebook.Tab",
                  background=[("selected", "#16A34A"), ("active", "#3B3B46")],
                  foreground=[("selected", "#FFFFFF"), ("active", FG_TEXT)])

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

        if self.current_mode == "head":
            x, y, w, h = profile["head_crop"]
            idle = self.cached_idle[fighter_key]
            new_x = max(0, min(idle.width - w, x + dx))
            new_y = max(0, min(idle.height - h, y + dy))
            profile["head_crop"] = (new_x, new_y, w, h)
        elif self.current_mode == "victory":
            profile["victory_crop_x"] = max(0, profile["victory_crop_x"] + dx)
        elif self.current_mode == "order":
            profile["order_crop_x"] = max(0, profile["order_crop_x"] + dx)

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
        rgb_state = tk.NORMAL if is_custom and not pending else tk.DISABLED
        for scale in (self.scale_r, self.scale_g, self.scale_b):
            scale.config(state=rgb_state)
        custom_state = tk.NORMAL if is_custom else tk.DISABLED
        for widget in (self.btn_copy_a, self.btn_copy_b, *self.hsb_scales):
            widget.config(state=custom_state)
        pending_state = tk.NORMAL if pending else tk.DISABLED
        self.btn_group_apply.config(state=pending_state)
        self.btn_group_cancel.config(state=pending_state)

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
        if self.active_color_variant not in ("C", "D") or self.has_pending_adjustment():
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

    def on_source_canvas_click(self, event, add: bool = False):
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
                self.select_color_index(pixel_val, add=add)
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
            self.left_box.config(text=f" Pose parada de {profile['name']} - aba Cores ")
            self.refresh_color_edit_view()
        else:
            # Switch right panel
            self.color_panel.pack_forget()
            self.crop_panel.pack(fill=tk.BOTH, expand=True)
            self.apply_tab_layout()
            self.left_box.config(text=" Sprite de origem e área de corte ")
            self.refresh_crop_view(fighter_key, profile, theme)

    def apply_tab_layout(self):
        """Each tab claims its own space: Colors gives the sprite the window, controls on the right."""
        width = COLOR_PANEL_WIDTH if self.current_mode == "color" else CROP_PANEL_WIDTH
        if int(self.right_box.cget("width")) != width:
            self.right_box.config(width=width)

    def refresh_crop_view(self, fighter_key: str, profile: dict, theme):
        # Update info text
        if self.current_mode == "head":
            x, y, w, h = profile["head_crop"]
            self.info_label.config(text=f"Head Crop (Grade):\nX={x}, Y={y} (Tam: {w}×{h} px)")
        elif self.current_mode == "victory":
            x = profile["victory_crop_x"]
            self.info_label.config(text=f"Retrato Grande (X):\nX={x} (Tam: 112×128 px)")
        else:
            x = profile["order_crop_x"]
            self.info_label.config(text=f"Retrato de Ordem (X):\nX={x} (Tam: 32×112 px)")

        # Render Left: Source canvas
        self.source_canvas.delete("all")
        scale = 3
        if self.current_mode == "head":
            idle = self.cached_idle[fighter_key].copy()
            rgb_flat = self.cached_palettes[fighter_key]["grid_rgb"]
            full_rgb = rgb_flat + [0] * (768 - len(rgb_flat))
            idle.putpalette(full_rgb)

            disp = idle.convert("RGBA").resize((idle.width * scale, idle.height * scale), Image.NEAREST)
            self._src_photo = ImageTk.PhotoImage(disp, master=self)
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

            pals = self.cached_palettes[fighter_key]["victory_rgb"]
            comp = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))

            for l_idx, (layer, ox) in enumerate(zip(v_layers, (0, dx))):
                l_img = layer.copy()
                l_rgb = pals[l_idx] + [0] * (768 - len(pals[l_idx]))
                l_img.putpalette(l_rgb)
                rgba = l_img.convert("RGBA")
                comp.paste(rgba, (ox, 0), rgba)

            disp = comp.resize((comp.width * 2, comp.height * 2), Image.NEAREST)
            self._src_photo = ImageTk.PhotoImage(disp, master=self)
            self.source_canvas.create_image(20, 20, anchor=tk.NW, image=self._src_photo)

            crop_x = profile["victory_crop_x"] if self.current_mode == "victory" else profile["order_crop_x"]
            crop_w = 112 if self.current_mode == "victory" else 32
            crop_h = 128 if self.current_mode == "victory" else 112

            bx0, by0 = 20 + crop_x * 2, 20
            bx1, by1 = bx0 + crop_w * 2, by0 + crop_h * 2
            self.source_canvas.create_rectangle(bx0, by0, bx1, by1, outline="#38BDF8", width=2)
            self.source_canvas.create_text(bx0, by0 + 8, text=f"X={crop_x}", fill="#38BDF8", anchor=tk.W, font=("Segoe UI", 9, "bold"))

        # Render Right: Live Preview
        self.preview_canvas.delete("all")
        if self.current_mode == "head":
            x, y, w, h = profile["head_crop"]
            crop = self.cached_idle[fighter_key].crop((x, y, x + w, y + h))
            raw_pal = self.cached_palettes[fighter_key]["grid_raw"]
            styled_cell, new_pal_bytes = style_grid_cell(crop, raw_pal, theme)

            words = [int.from_bytes(new_pal_bytes[i:i + 2], "big") for i in range(0, 32, 2)]
            preview_rgb = []
            for w in words:
                preview_rgb.extend(neogeo_to_rgb(w))
            preview_rgb += [0] * (768 - len(preview_rgb))

            styled_cell.putpalette(preview_rgb)
            zoom = 8
            disp_cell = styled_cell.convert("RGBA").resize((24 * zoom, 16 * zoom), Image.NEAREST)
            self._cell_photo = ImageTk.PhotoImage(disp_cell, master=self)

            self.preview_canvas.create_text(170, 30, text="Célula da Grade (Zoom 8x):", fill="#E0E0E0", font=("Segoe UI", 10, "bold"))
            self.preview_canvas.create_image(170, 110, anchor=tk.CENTER, image=self._cell_photo)
            self.preview_canvas.create_text(
                170, 190, text="Moldura Branca + Fundo Verde KOF\n+ Contorno Branco Automático",
                fill="#4ADE80", justify=tk.CENTER, font=("Segoe UI", 9)
            )
        elif self.current_mode == "victory":
            v_layers = self.cached_victory[fighter_key]
            dx = profile["victory_dx"]
            crop_x = profile["victory_crop_x"]
            cropped_layers = tuple(_aligned_crop(im, x, crop_x, (112, 128)) for im, x in zip(v_layers, (0, dx)))
            pals = self.cached_palettes[fighter_key]["victory_rgb"]

            comp = Image.new("RGBA", (112, 128), (0, 0, 0, 0))
            for l_idx, (layer, ox) in enumerate(zip(cropped_layers, (0, dx))):
                l_rgb = pals[l_idx] + [0] * (768 - len(pals[l_idx]))
                l_img = layer.copy()
                l_img.putpalette(l_rgb)
                rgba = l_img.convert("RGBA")
                comp.paste(rgba, (0, 0), rgba)

            disp_p = comp.resize((112 * 2, 128 * 2), Image.NEAREST)
            self._port_photo = ImageTk.PhotoImage(disp_p, master=self)
            self.preview_canvas.create_text(170, 20, text="Retrato de Seleção (112×128):", fill="#E0E0E0", font=("Segoe UI", 10, "bold"))
            self.preview_canvas.create_image(170, 160, anchor=tk.CENTER, image=self._port_photo)
        else:
            v_layers = self.cached_victory[fighter_key]
            dx = profile["victory_dx"]
            crop_x = profile["order_crop_x"]
            cropped_layers = tuple(_aligned_crop(im, x, crop_x, (32, 112)) for im, x in zip(v_layers, (0, dx)))
            pals = self.cached_palettes[fighter_key]["victory_rgb"]

            comp = Image.new("RGBA", (32, 112), (0, 0, 0, 0))
            for l_idx, (layer, ox) in enumerate(zip(cropped_layers, (0, dx))):
                l_rgb = pals[l_idx] + [0] * (768 - len(pals[l_idx]))
                l_img = layer.copy()
                l_img.putpalette(l_rgb)
                rgba = l_img.convert("RGBA")
                comp.paste(rgba, (0, 0), rgba)

            disp_o = comp.resize((32 * 2, 112 * 2), Image.NEAREST)
            self._order_photo = ImageTk.PhotoImage(disp_o, master=self)
            self.preview_canvas.create_text(170, 20, text="Retrato de Ordem (32×112):", fill="#E0E0E0", font=("Segoe UI", 10, "bold"))
            self.preview_canvas.create_image(170, 160, anchor=tk.CENTER, image=self._order_photo)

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
        if self.current_mode == "color" and (event.width, event.height) != getattr(self, "_canvas_size", None):
            self._canvas_size = (event.width, event.height)
            self.refresh_color_sprite_on_canvas()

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
        self.source_canvas.create_text(ox, oy + idle.height * scale + 14, text=info_header, fill="#4ADE80", anchor=tk.W, font=("Segoe UI", 9, "bold"))
        self.source_canvas.create_text(ox, oy + idle.height * scale + 32, text="Clique no sprite para escolher a cor; Ctrl+clique põe ou tira a cor do grupo.", fill="#9CA3AF", anchor=tk.W, font=("Segoe UI", 8))

    def refresh_color_swatches(self):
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
            text=f"Grupo: {self.group_text()} ({colors_text(count)}) · Ctrl+clique põe ou tira"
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
    def __init__(self, editor: CropAdjusterApp, fighter: str):
        super().__init__(editor)
        self.editor = editor
        self.fighter = fighter
        self.library = editor.palette_library
        self.items = {}
        self.preview_image = None
        self.title(f"Biblioteca de paletas — {editor.profiles[fighter]['name']}")
        self.transient(editor)
        self.resizable(False, False)

        body = ttk.Frame(self, padding=16)
        body.pack(fill=tk.BOTH, expand=True)
        self.preview = tk.Label(body, bg="#25252D")
        self.preview.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        controls = ttk.Frame(body)
        controls.grid(row=0, column=1, sticky="new")

        ttk.Label(controls, text="Paletas guardadas").pack(anchor=tk.W)
        self.preset = tk.StringVar(master=self)
        self.picker = ttk.Combobox(controls, state="readonly", width=33, textvariable=self.preset)
        self.picker.pack(fill=tk.X, pady=(4, 8))
        self.picker.bind("<<ComboboxSelected>>", lambda _event: self.refresh_preview())

        slots = ttk.Frame(controls)
        slots.pack(fill=tk.X, pady=(0, 10))
        self.load_buttons = {}
        for variant in ("C", "D"):
            button = ttk.Button(slots, text=f"Carregar em {variant}", command=lambda v=variant: self.load_variant(v))
            button.pack(side=tk.LEFT, padx=(0, 6))
            self.load_buttons[variant] = button
        self.save_button = ttk.Button(controls, command=self.save_current)
        self.save_button.pack(fill=tk.X, pady=(0, 6))
        if fighter == "guile":
            ttk.Button(controls, text="Importar pacote Guile XI…", command=self.import_pack).pack(fill=tk.X)
        self.notice = ttk.Label(controls, wraplength=255)
        self.notice.pack(anchor=tk.W, pady=(12, 0))
        self.reload()
        self.update_idletasks()
        if editor.winfo_viewable():
            self.grab_set()

    def reload(self, preferred=None):
        try:
            self.items = self.library.entries(self.fighter)
        except (OSError, ValueError) as exc:
            self.notice.config(text=str(exc))
            self.items = {}
        self.picker.config(values=tuple(self.items))
        self.preset.set(preferred if preferred in self.items else next(iter(self.items), ""))
        self.refresh_preview()

    def refresh_preview(self):
        words = self.items.get(self.preset.get())
        for button in self.load_buttons.values():
            button.config(state=tk.NORMAL if words else tk.DISABLED)
        variant = self.editor.active_color_variant
        self.save_button.config(
            text=f"Guardar {variant} na biblioteca…",
            state=tk.NORMAL if variant in ("C", "D") else tk.DISABLED,
        )
        # Keep a fixed preview area when opening a fighter with an empty library.
        image = Image.new("RGBA", (220, 250))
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
