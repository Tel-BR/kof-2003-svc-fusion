"""Background colors the owner picks for the Grid head cell and the two portraits.

Editor side only: the colors are snapped to what the Neo Geo can show, kept per fighter in a private
JSON next to the palette store, and drawn behind the crops. The head cell takes one color; each
portrait takes a top and a bottom color blended into a vertical gradient.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re

from PIL import Image

from selection_theme import neogeo_to_rgb, rgb_to_neogeo

FILE_NAME = "crop_backgrounds.json"
SLOTS = {"head": 1, "victory": 2, "order": 2}  # colors per crop kind
_HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")

Rgb = tuple[int, int, int]


def snap(rgb: Rgb) -> Rgb:
    """The color the hardware shows for ``rgb`` (5 bits per channel plus the dark bit)."""
    return tuple(neogeo_to_rgb(rgb_to_neogeo(*rgb)))


def to_hex(rgb: Rgb) -> str:
    return "#%02X%02X%02X" % tuple(rgb)


def from_hex(text: str) -> Rgb:
    if not isinstance(text, str) or not _HEX.match(text):
        raise ValueError(f"not a #RRGGBB color: {text!r}")
    return tuple(int(text[i:i + 2], 16) for i in (1, 3, 5))


def default_colors(kind: str, team_rgb: Rgb) -> tuple[Rgb, ...]:
    """Head: the team color. Portraits: the team color fading to a darker shade."""
    base = snap(team_rgb)
    if kind == "head":
        return (base,)
    return (base, snap(tuple(int(c * 0.45) for c in base)))


def gradient(top: Rgb, bottom: Rgb, size: tuple[int, int]) -> Image.Image:
    """An opaque vertical gradient from ``top`` to ``bottom``."""
    width, height = size
    column = Image.new("RGBA", (1, height))
    for y in range(height):
        t = y / (height - 1) if height > 1 else 0
        column.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)) + (255,))
    return column.resize((width, height), Image.NEAREST)


class CropBackgrounds:
    """The owner's choices; anything not chosen follows the defaults."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.chosen: dict[str, dict[str, list[Rgb]]] = {}

    @classmethod
    def load(cls, path: Path) -> "CropBackgrounds":
        store = cls(path)
        if not store.path.exists():
            return store
        try:
            data = json.loads(store.path.read_text(encoding="utf-8"))
            for fighter, kinds in data.items():
                for kind, colors in kinds.items():
                    if kind not in SLOTS or not isinstance(colors, list) or len(colors) != SLOTS[kind]:
                        raise ValueError(f"{fighter}/{kind}: expected {SLOTS.get(kind)} colors")
                    store.chosen.setdefault(fighter, {})[kind] = [snap(from_hex(c)) for c in colors]
        except (OSError, ValueError, AttributeError) as exc:
            raise ValueError(f"{store.path.name}: {exc}") from exc
        return store

    def colors(self, fighter: str, kind: str, team_rgb: Rgb) -> tuple[Rgb, ...]:
        """The colors in use for a crop: the chosen ones over the defaults."""
        merged = list(default_colors(kind, team_rgb))
        for slot, rgb in enumerate(self.chosen.get(fighter, {}).get(kind, [])):
            merged[slot] = rgb
        return tuple(merged)

    def set(self, fighter: str, kind: str, slot: int, rgb: Rgb, team_rgb: Rgb) -> Rgb:
        """Choose ``rgb`` for one slot (snapped to the hardware); returns what was stored."""
        if kind not in SLOTS or not 0 <= slot < SLOTS[kind]:
            raise ValueError(f"no slot {slot} for {kind!r}")
        current = list(self.colors(fighter, kind, team_rgb))
        current[slot] = snap(tuple(rgb))
        self.chosen.setdefault(fighter, {})[kind] = current
        return current[slot]

    def reset(self, fighter: str, kind: str):
        self.chosen.get(fighter, {}).pop(kind, None)

    def save(self, path: Path | None = None):
        target = Path(path or self.path)
        data = {
            fighter: {kind: [to_hex(c) for c in colors] for kind, colors in kinds.items()}
            for fighter, kinds in self.chosen.items() if kinds
        }
        temporary = target.with_name(target.name + ".tmp")
        temporary.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(temporary, target)
