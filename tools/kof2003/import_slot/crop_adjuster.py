"""Interactive keyboard-driven crop adjuster for KOF 2003 selection artwork.

Allows the owner to interactively adjust and fine-tune character artwork crops:
1. Grid cell head crop (22x14 px) over the idle standing animation.
2. Large portrait crop X (112x128 px) over victory illustration.
3. Order portrait crop X (32x112 px) over victory illustration.

Controls:
- Arrow keys (Up, Down, Left, Right): Move crop by 1 px
- Shift + Arrow keys: Move crop by 5 px
- 1 / 2 / 3 or PageUp / PageDown: Switch character (Guile, Dhalsim, Chun-Li)
- Tab: Switch crop mode (Head Crop, Victory Crop, Order Crop)
- Ctrl+S or Enter or Save button: Write updated values to selection_<fighter>.py
"""
from __future__ import annotations

import importlib
from pathlib import Path
import re
import sys
import tkinter as tk
from tkinter import ttk, messagebox

from PIL import Image, ImageTk

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIVATE = ROOT / "private"
sys.path.insert(0, str(HERE))

from svc_extract import load_svc_rom
from selection_source import render_idle, render_frame, _aligned_crop, PALETTE_BASE
from selection_theme import get_theme, style_grid_cell, style_portrait_layers, style_order_layers, neogeo_to_rgb

FIGHTERS = [
    ("guile", "Guile (Slot $30)"),
    ("dhalsim", "Dhalsim (Slot $31)"),
    ("chunli", "Chun-Li (Slot $32)"),
]


class CropAdjusterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("KOF 2003 × SVC — Ajuste Interativo de Crops")
        self.geometry("980x720")
        self.minsize(800, 600)
        self.configure(bg="#1E1E24")

        self.program_path = PRIVATE / "work/decryption-mame/results/svc-program-mame/maincpu.bin"
        self.graphics_path = PRIVATE / "work/decryption-mame/results/svc-assets-mame/sprites.bin"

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
        self.current_mode = "head"  # 'head', 'victory', 'order'

        self.cached_idle = {}
        self.cached_victory = {}
        self.cached_palettes = {}
        self.profiles = {}

        self.load_all_fighters()
        self.build_ui()
        self.bind_keys()
        self.refresh_display()

    def load_all_fighters(self):
        for key, label in FIGHTERS:
            mod = importlib.import_module("selection_" + key)
            # Create a mutable copy of profile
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

        tk.Label(toolbar, text="Modo de Ajuste:", fg="#E0E0E0", bg="#2A2A32", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=(0, 6))
        self.mode_var = tk.StringVar(value="head")
        for mode_key, mode_label in [("head", "Grade (22×14)"), ("victory", "Retrato Grande (X)"), ("order", "Retrato Ordem (X)")]:
            rb = tk.Radiobutton(
                toolbar,
                text=mode_label,
                value=mode_key,
                variable=self.mode_var,
                command=self.on_mode_changed,
                bg="#2A2A32",
                fg="#FFFFFF",
                selectcolor="#1E1E24",
                activebackground="#2A2A32",
                activeforeground="#4ADE80",
                font=("Segoe UI", 9),
            )
            rb.pack(side=tk.LEFT, padx=4)

        # Save button
        save_btn = tk.Button(
            toolbar,
            text="💾 Salvar Alterações (Enter)",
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

        # Main content area (Left: Full sprite with crop box; Right: Live preview)
        content = tk.Frame(self, bg="#1E1E24")
        content.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        # Left panel: Source Sprite
        left_box = tk.LabelFrame(
            content,
            text=" Sprite de Origem & Área de Corte ",
            fg="#4ADE80",
            bg="#25252D",
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8,
        )
        left_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        self.source_canvas = tk.Canvas(left_box, bg="#141418", highlightthickness=0)
        self.source_canvas.pack(fill=tk.BOTH, expand=True)

        # Right panel: Previews & Info
        right_box = tk.LabelFrame(
            content,
            text=" Visualização em Tempo Real (Padrão KOF 2003) ",
            fg="#4ADE80",
            bg="#25252D",
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8,
            width=360,
        )
        right_box.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(6, 0))
        right_box.pack_propagate(False)

        # Info coordinate label
        self.info_label = tk.Label(
            right_box,
            text="Coordenadas:",
            fg="#FFFFFF",
            bg="#25252D",
            font=("Consolas", 11, "bold"),
            justify=tk.LEFT,
        )
        self.info_label.pack(anchor=tk.W, pady=(0, 10))

        # Preview canvas
        self.preview_canvas = tk.Canvas(right_box, bg="#141418", width=340, height=360, highlightthickness=0)
        self.preview_canvas.pack(pady=10)

        # Help / Instructions box
        help_text = (
            "Atalhos do Teclado:\n"
            " • Setas: Mover corte em 1 px\n"
            " • Shift + Setas: Mover corte em 5 px\n"
            " • Tab: Alternar modo de corte\n"
            " • PageUp / PageDown: Mudar lutador\n"
            " • Enter ou Ctrl+S: Salvar no código\n"
            " • R: Restaurar valores originais"
        )
        help_lbl = tk.Label(
            right_box,
            text=help_text,
            fg="#9CA3AF",
            bg="#1E1E24",
            font=("Segoe UI", 9),
            justify=tk.LEFT,
            padx=8,
            pady=8,
            relief=tk.SUNKEN,
        )
        help_lbl.pack(fill=tk.X, side=tk.BOTTOM, pady=4)

        # Status bar
        self.status_bar = tk.Label(
            self,
            text="Pronto. Use as setas do teclado para ajustar.",
            fg="#A1A1AA",
            bg="#18181B",
            font=("Segoe UI", 9),
            anchor=tk.W,
            padx=12,
            pady=4,
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def bind_keys(self):
        self.bind("<Left>", lambda e: self.move_crop(-1, 0))
        self.bind("<Right>", lambda e: self.move_crop(1, 0))
        self.bind("<Up>", lambda e: self.move_crop(0, -1))
        self.bind("<Down>", lambda e: self.move_crop(0, 1))

        self.bind("<Shift-Left>", lambda e: self.move_crop(-5, 0))
        self.bind("<Shift-Right>", lambda e: self.move_crop(5, 0))
        self.bind("<Shift-Up>", lambda e: self.move_crop(0, -5))
        self.bind("<Shift-Down>", lambda e: self.move_crop(0, 5))

        self.bind("<Prior>", lambda e: self.cycle_fighter(-1))
        self.bind("<Next>", lambda e: self.cycle_fighter(1))
        self.bind("<Tab>", lambda e: self.cycle_mode())
        self.bind("<Return>", lambda e: self.save_current_profile())
        self.bind("<Control-s>", lambda e: self.save_current_profile())
        self.bind("<r>", lambda e: self.reset_current_crop())
        self.bind("<R>", lambda e: self.reset_current_crop())

    def on_fighter_selected(self, event=None):
        self.current_fighter_idx = self.fighter_combo.current()
        self.refresh_display()

    def on_mode_changed(self):
        self.current_mode = self.mode_var.get()
        self.refresh_display()

    def cycle_fighter(self, direction: int):
        self.current_fighter_idx = (self.current_fighter_idx + direction) % len(FIGHTERS)
        self.fighter_combo.current(self.current_fighter_idx)
        self.refresh_display()

    def cycle_mode(self):
        modes = ["head", "victory", "order"]
        idx = (modes.index(self.current_mode) + 1) % len(modes)
        self.current_mode = modes[idx]
        self.mode_var.set(self.current_mode)
        self.refresh_display()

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

    def reset_current_crop(self):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        mod = importlib.import_module("selection_" + fighter_key)
        self.profiles[fighter_key] = dict(mod.PROFILE)
        self.status_bar.config(text="Corte restaurado aos valores do arquivo.")
        self.refresh_display()

    def refresh_display(self):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
        profile = self.profiles[fighter_key]
        theme = get_theme(profile.get("team", "special_ops"))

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
            # Apply palette for display
            rgb_flat = self.cached_palettes[fighter_key]["grid_rgb"]
            full_rgb = rgb_flat + [0] * (768 - len(rgb_flat))
            idle.putpalette(full_rgb)

            disp = idle.convert("RGBA").resize((idle.width * scale, idle.height * scale), Image.NEAREST)
            self._src_photo = ImageTk.PhotoImage(disp)
            self.source_canvas.create_image(20, 20, anchor=tk.NW, image=self._src_photo)

            # Draw bounding box
            x, y, w, h = profile["head_crop"]
            bx0, by0 = 20 + x * scale, 20 + y * scale
            bx1, by1 = bx0 + w * scale, by0 + h * scale
            self.source_canvas.create_rectangle(bx0, by0, bx1, by1, outline="#EF4444", width=2)
            self.source_canvas.create_text(bx0, by0 - 8, text=f"({x}, {y})", fill="#EF4444", anchor=tk.W, font=("Segoe UI", 9, "bold"))
        else:
            # Victory layers composite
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
            self._src_photo = ImageTk.PhotoImage(disp)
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
            # Styled 24x16 grid cell
            x, y, w, h = profile["head_crop"]
            crop = self.cached_idle[fighter_key].crop((x, y, x + w, y + h))
            raw_pal = self.cached_palettes[fighter_key]["grid_raw"]
            styled_cell, new_pal_bytes = style_grid_cell(crop, raw_pal, theme)

            # Palette for preview
            words = [int.from_bytes(new_pal_bytes[i:i + 2], "big") for i in range(0, 32, 2)]
            preview_rgb = []
            for w in words:
                preview_rgb.extend(neogeo_to_rgb(w))
            preview_rgb += [0] * (768 - len(preview_rgb))

            styled_cell.putpalette(preview_rgb)
            zoom = 8
            disp_cell = styled_cell.convert("RGBA").resize((24 * zoom, 16 * zoom), Image.NEAREST)
            self._cell_photo = ImageTk.PhotoImage(disp_cell)

            self.preview_canvas.create_text(170, 30, text="Célula da Grade (Zoom 8x):", fill="#E0E0E0", font=("Segoe UI", 10, "bold"))
            self.preview_canvas.create_image(170, 110, anchor=tk.CENTER, image=self._cell_photo)
            self.preview_canvas.create_text(
                170,
                190,
                text="Moldura Branca + Fundo Verde KOF\n+ Contorno Branco Automático",
                fill="#4ADE80",
                justify=tk.CENTER,
                font=("Segoe UI", 9),
            )
        elif self.current_mode == "victory":
            v_layers = self.cached_victory[fighter_key]
            dx = profile["victory_dx"]
            crop_x = profile["victory_crop_x"]
            cropped_layers = tuple(_aligned_crop(im, x, crop_x, (112, 128)) for im, x in zip(v_layers, (0, dx)))
            raw_pals = self.cached_palettes[fighter_key]["victory_raw"]
            styled_layers, new_pals = style_portrait_layers(cropped_layers, raw_pals, theme, aura_radius=4)

            # Composite for preview
            comp = Image.new("RGBA", (112, 128), (0, 0, 0, 0))
            for l_idx, (layer, pal_bytes) in enumerate(zip(styled_layers, new_pals)):
                words = [int.from_bytes(pal_bytes[i:i + 2], "big") for i in range(0, 32, 2)]
                l_rgb = []
                for w in words:
                    l_rgb.extend(neogeo_to_rgb(w))
                l_rgb += [0] * (768 - len(l_rgb))
                l_img = layer.copy()
                l_img.putpalette(l_rgb)
                rgba = l_img.convert("RGBA")
                comp.paste(rgba, (0, 0), rgba)

            disp_p = comp.resize((112 * 2, 128 * 2), Image.NEAREST)
            self._port_photo = ImageTk.PhotoImage(disp_p)
            self.preview_canvas.create_text(170, 20, text="Retrato de Seleção (112×128):", fill="#E0E0E0", font=("Segoe UI", 10, "bold"))
            self.preview_canvas.create_image(170, 160, anchor=tk.CENTER, image=self._port_photo)
        else:
            v_layers = self.cached_victory[fighter_key]
            dx = profile["victory_dx"]
            crop_x = profile["order_crop_x"]
            cropped_layers = tuple(_aligned_crop(im, x, crop_x, (32, 112)) for im, x in zip(v_layers, (0, dx)))
            raw_pals = self.cached_palettes[fighter_key]["victory_raw"]
            styled_layers, new_pals = style_order_layers(cropped_layers, raw_pals, theme)

            comp = Image.new("RGBA", (32, 112), (0, 0, 0, 0))
            for l_idx, (layer, pal_bytes) in enumerate(zip(styled_layers, new_pals)):
                words = [int.from_bytes(pal_bytes[i:i + 2], "big") for i in range(0, 32, 2)]
                l_rgb = []
                for w in words:
                    l_rgb.extend(neogeo_to_rgb(w))
                l_rgb += [0] * (768 - len(l_rgb))
                l_img = layer.copy()
                l_img.putpalette(l_rgb)
                rgba = l_img.convert("RGBA")
                comp.paste(rgba, (0, 0), rgba)

            disp_o = comp.resize((32 * 2, 112 * 2), Image.NEAREST)
            self._order_photo = ImageTk.PhotoImage(disp_o)
            self.preview_canvas.create_text(170, 20, text="Retrato de Ordem (32×112):", fill="#E0E0E0", font=("Segoe UI", 10, "bold"))
            self.preview_canvas.create_image(170, 160, anchor=tk.CENTER, image=self._order_photo)

    def save_current_profile(self, event=None):
        fighter_key = FIGHTERS[self.current_fighter_idx][0]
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
                roms_msg = "\n✓ ROMs do Ensaio atualizadas automaticamente!"
            except Exception as e:
                roms_msg = f"\n(Aviso ao atualizar ROMs: {e})"

        self.status_bar.config(text=f"✓ Salvo em selection_{fighter_key}.py! [Head: ({hx},{hy}), Vic: {vx}, Ord: {ox}] {roms_msg.strip()}")
        messagebox.showinfo(
            "Corte Salvo",
            f"Configurações de {fighter_key.upper()} salvas com sucesso em:\n{filepath.name}\n\n"
            f"• Head crop: ({hx}, {hy}, {hw}, {hh})\n"
            f"• Victory crop X: {vx}\n"
            f"• Order crop X: {ox}{roms_msg}\n\n"
            "Você já pode abrir o Jogar-Ensaio.cmd para conferir!",
        )


def main():
    app = CropAdjusterApp()
    app.mainloop()


if __name__ == "__main__":
    main()
