"""A small dark color picker with an eyedropper, used for backgrounds and for single palette swatches."""
from __future__ import annotations

import re
import time
import tkinter as tk

from PIL import Image, ImageTk

_HEX = re.compile(r"^#?[0-9A-Fa-f]{6}$")
BG, PANEL, RAISED, TEXT, MUTED, ACCENT = "#15151A", "#1E1E25", "#2B2B35", "#E8E8EE", "#9CA3AF", "#4ADE80"


def parse_hex(text: str):
    """'#RRGGBB' (the # is optional) as an RGB tuple, or None when it is not a color."""
    if not _HEX.match(text.strip()):
        return None
    text = text.strip().lstrip("#")
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))


def sample_screen(shot: Image.Image, x: int, y: int, screen_size: tuple) -> tuple:
    """The color under screen point (x, y); the screenshot may be larger than Tk's screen on scaled displays."""
    px = min(shot.width - 1, max(0, int(x * shot.width / screen_size[0])))
    py = min(shot.height - 1, max(0, int(y * shot.height / screen_size[1])))
    return tuple(shot.convert("RGB").getpixel((px, py)))


class ColorPickerDialog(tk.Toplevel):
    """Modal picker: three sliders, a hex field and an eyedropper. ``result`` is '#RRGGBB' or None."""

    def __init__(self, parent, initial: str, title: str = "Escolher cor", snap=None):
        super().__init__(parent)
        self.configure(bg=BG)
        self.title(title)
        self.transient(parent)
        self.resizable(False, False)
        self.result = None
        self.snap = snap  # maps an RGB tuple to what the console can show
        self.initial = parse_hex(initial) or (0, 0, 0)
        self.rgb = list(self.initial)
        self._busy = False
        self._shot = None

        body = tk.Frame(self, bg=PANEL, padx=16, pady=14)
        body.pack(fill=tk.BOTH, expand=True)
        boxes = tk.Frame(body, bg=PANEL)
        boxes.pack(fill=tk.X, pady=(0, 10))
        self.boxes = {}
        for name in ("Atual", "Novo", "No console"):
            cell = tk.Frame(boxes, bg=PANEL)
            cell.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
            swatch = tk.Label(cell, width=10, height=2, bd=0)
            swatch.pack()
            tk.Label(cell, text=name, bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack()
            self.boxes[name] = swatch
        self.boxes["Atual"].config(bg=self._hex(self.initial))

        self.scales, self.values = [], []
        for channel, color in enumerate(("#EF4444", "#22C55E", "#38BDF8")):
            row = tk.Frame(body, bg=PANEL)
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text="RGB"[channel], bg=PANEL, fg=color, font=("Segoe UI", 10, "bold"), width=2).pack(side=tk.LEFT)
            scale = tk.Scale(
                row, from_=0, to=255, orient=tk.HORIZONTAL, showvalue=0, length=240, width=14, sliderlength=22,
                bg=color, activebackground=color, troughcolor="#3A3A47", highlightthickness=0, bd=0, sliderrelief=tk.FLAT,
                command=lambda v, c=channel: self.on_scale(c, int(float(v))),
            )
            scale.pack(side=tk.LEFT, padx=6)
            value = tk.Label(row, bg=PANEL, fg=TEXT, font=("Consolas", 10, "bold"), width=4)
            value.pack(side=tk.LEFT)
            self.scales.append(scale)
            self.values.append(value)

        line = tk.Frame(body, bg=PANEL)
        line.pack(fill=tk.X, pady=(10, 0))
        tk.Label(line, text="Hex", bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.hex_var = tk.StringVar(master=self)
        entry = tk.Entry(line, textvariable=self.hex_var, width=9, bg=RAISED, fg=TEXT, insertbackground=TEXT, relief=tk.FLAT, font=("Consolas", 11))
        entry.pack(side=tk.LEFT, padx=6, ipady=3)
        entry.bind("<Return>", lambda e: self.on_hex())
        entry.bind("<FocusOut>", lambda e: self.on_hex())
        self.dropper = tk.Button(line, text="Conta-gotas", command=self.eyedropper, bg=RAISED, fg=TEXT, relief=tk.FLAT, bd=0, padx=10, pady=4, cursor="hand2")
        self.dropper.pack(side=tk.RIGHT)

        actions = tk.Frame(body, bg=PANEL)
        actions.pack(fill=tk.X, pady=(14, 0))
        self.ok_button = tk.Button(actions, text="OK", command=self.accept, bg=ACCENT, fg="#06210F", relief=tk.FLAT, bd=0, padx=18, pady=6, font=("Segoe UI", 10, "bold"), cursor="hand2")
        self.ok_button.pack(side=tk.RIGHT)
        tk.Button(actions, text="Cancelar", command=self.destroy, bg=RAISED, fg=TEXT, relief=tk.FLAT, bd=0, padx=14, pady=6, cursor="hand2").pack(side=tk.RIGHT, padx=8)

        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Return>", lambda e: self.accept())
        self.set_rgb(self.initial)
        self.update_idletasks()
        if parent.winfo_viewable():
            self.grab_set()
        entry.focus_set()

    @staticmethod
    def _hex(rgb) -> str:
        return "#%02X%02X%02X" % tuple(rgb)

    def set_rgb(self, rgb):
        self.rgb = [int(c) for c in rgb]
        self._busy = True
        for scale, label, value in zip(self.scales, self.values, self.rgb):
            scale.set(value)
            label.config(text=str(value))
        self._busy = False
        self.hex_var.set(self._hex(self.rgb))
        self.boxes["Novo"].config(bg=self._hex(self.rgb))
        shown = tuple(self.snap(tuple(self.rgb))) if self.snap else tuple(self.rgb)
        self.boxes["No console"].config(bg=self._hex(shown))

    def on_scale(self, channel: int, value: int):
        if self._busy:
            return
        rgb = list(self.rgb)
        rgb[channel] = value
        self.set_rgb(rgb)

    def on_hex(self):
        parsed = parse_hex(self.hex_var.get())
        if parsed is None:
            self.hex_var.set(self._hex(self.rgb))
        elif list(parsed) != self.rgb:
            self.set_rgb(parsed)

    def accept(self):
        self.on_hex()
        self.result = self._hex(self.rgb)
        self.destroy()

    # -- eyedropper: freeze the screen, let the owner click a pixel -------------------------------
    def eyedropper(self):
        from PIL import ImageGrab
        self.withdraw()
        self.update()
        time.sleep(0.2)
        try:
            self._shot = ImageGrab.grab()
        except Exception as exc:  # no screen access (permissions, headless)
            self.deiconify()
            self.dropper.config(text="Sem acesso à tela")
            return
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        overlay = tk.Toplevel(self)
        overlay.overrideredirect(True)
        overlay.geometry(f"{sw}x{sh}+0+0")
        overlay.attributes("-topmost", True)
        canvas = tk.Canvas(overlay, width=sw, height=sh, highlightthickness=0, cursor="crosshair")
        canvas.pack()
        photo = ImageTk.PhotoImage(self._shot.convert("RGB").resize((sw, sh)), master=self)
        canvas.create_image(0, 0, anchor=tk.NW, image=photo)
        canvas.image = photo
        loupe = canvas.create_rectangle(0, 0, 0, 0, outline="#FFFFFF", width=2)
        label = canvas.create_text(0, 0, text="", fill="#FFFFFF", font=("Consolas", 10, "bold"), anchor=tk.W)

        def move(event):
            color = sample_screen(self._shot, event.x, event.y, (sw, sh))
            canvas.coords(loupe, event.x + 14, event.y + 14, event.x + 44, event.y + 44)
            canvas.itemconfig(loupe, fill=self._hex(color))
            canvas.coords(label, event.x + 50, event.y + 30)
            canvas.itemconfig(label, text=self._hex(color))

        def finish(color=None):
            overlay.destroy()
            self.deiconify()
            self.grab_set()
            if color is not None:
                self.set_rgb(color)

        canvas.bind("<Motion>", move)
        canvas.bind("<Button-1>", lambda e: finish(sample_screen(self._shot, e.x, e.y, (sw, sh))))
        overlay.bind("<Escape>", lambda e: finish())
        overlay.bind("<Button-3>", lambda e: finish())
        overlay.focus_force()
        overlay.grab_set()


def ask_color(parent, initial: str, title: str = "Escolher cor", snap=None):
    """Open the picker and wait; returns '#RRGGBB' or None."""
    dialog = ColorPickerDialog(parent, initial, title, snap)
    parent.wait_window(dialog)
    return dialog.result
