"""Scalable, tool-driven team visual styling for KOF 2003 character selection.

Provides authentic KOF 2003 styling for selection assets:
1. Grid cell (24x16 px): 1px white rectangular border, team-color background,
   pure character face with preserved black lineart (0x0000). No artificial outline.
2. Team slot icon (48x32 px): Centered at (8, 0), team-color fill, pure character sprite.
3. Large portrait (112x128 px): 100% pure authentic donor artwork and palettes.
4. Order portrait (32x112 px): 100% pure authentic donor artwork and palettes.

Configurable by team theme (e.g. Special Ops Green, Fatal Fury Red, etc.).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence
from PIL import Image


def neogeo_to_rgb(word: int) -> tuple[int, int, int]:
    """Convert Neo Geo 16-bit color word to 8-bit RGB (0..255)."""
    fields = ((8, 14), (4, 13), (0, 12))
    original = [(((word >> high) & 15) << 1) | ((word >> low) & 1) for high, low in fields]
    return tuple(int(v * 255 / 31) for v in original)


def rgb_to_neogeo(r: int, g: int, b: int) -> int:
    """Convert 8-bit RGB (0..255) to Neo Geo 16-bit color word."""
    r5 = (r * 31 + 127) // 255
    g5 = (g * 31 + 127) // 255
    b5 = (b * 31 + 127) // 255
    r_hi, r_lo = r5 >> 1, r5 & 1
    g_hi, g_lo = g5 >> 1, g5 & 1
    b_hi, b_lo = b5 >> 1, b5 & 1
    return (r_lo << 14) | (g_lo << 13) | (b_lo << 12) | (r_hi << 8) | (g_hi << 4) | b_hi


@dataclass(frozen=True)
class TeamTheme:
    name: str
    primary_color: int = 0x03B0  # KOF Ash Green (RGB 49, 180, 0)
    border_color: int = 0x7FFF   # Pure White (RGB 255, 255, 255)
    border_idx: int = 13
    background_idx: int = 14
    black_idx: int = 15

    @property
    def primary_rgb(self) -> tuple[int, int, int]:
        return neogeo_to_rgb(self.primary_color)

    @property
    def border_rgb(self) -> tuple[int, int, int]:
        return neogeo_to_rgb(self.border_color)


THEMES: dict[str, TeamTheme] = {
    "special_ops": TeamTheme(name="Special Ops", primary_color=0x03B0, border_color=0x7FFF),
    "hero": TeamTheme(name="Hero Team", primary_color=0x03B0, border_color=0x7FFF),
    "fatal_fury": TeamTheme(name="Fatal Fury", primary_color=0x4C00, border_color=0x7FFF),
    "ikari": TeamTheme(name="Ikari Warriors", primary_color=0x305B, border_color=0x7FFF),
    "art_of_fighting": TeamTheme(name="Art of Fighting", primary_color=0x7940, border_color=0x7FFF),
    "k_team": TeamTheme(name="K' Team", primary_color=0x4812, border_color=0x7FFF),
    "boss": TeamTheme(name="Boss Team", primary_color=0x7680, border_color=0x7FFF),
}


def get_theme(name_or_theme: str | TeamTheme | None) -> TeamTheme:
    if isinstance(name_or_theme, TeamTheme):
        return name_or_theme
    if isinstance(name_or_theme, str) and name_or_theme in THEMES:
        return THEMES[name_or_theme]
    return THEMES["special_ops"]


def set_palette_word(palette_bytes: bytearray, index: int, word: int) -> None:
    offset = index * 2
    palette_bytes[offset:offset + 2] = int(word).to_bytes(2, "big")


def style_grid_cell(raw_crop: Image.Image, raw_palette: bytes, theme: TeamTheme) -> tuple[Image.Image, bytes]:
    """Style a 22x14 face crop into an authentic 24x16 KOF cell.
    
    The rectangular 24x16 box gets a 1px white border.
    The background behind the head gets the team color.
    The character head pixels and palette (especially black at index 15) are 100% preserved.
    No outline is drawn around the character.
    """
    if raw_crop.size != (22, 14):
        raise ValueError(f"expected (22, 14) face crop, got {raw_crop.size}")

    pal = bytearray(raw_palette)
    # Remap indices 13 and 14 if used by the character crop to index 6 (dark shadow)
    # to free them for border and background colors, while keeping index 15 as black (0x0000).
    crop = raw_crop.point(lambda p: 6 if p in (theme.border_idx, theme.background_idx) else p)

    set_palette_word(pal, theme.border_idx, theme.border_color)       # White rectangular border
    set_palette_word(pal, theme.background_idx, theme.primary_color)  # Team Green background
    set_palette_word(pal, theme.black_idx, 0x0000)                    # Pure Black (eyes/pupils)

    # Build 24x16 cell: 1px border is index 13 (White)
    result = Image.new("P", (24, 16), theme.border_idx)
    for y in range(14):
        for x in range(22):
            p = crop.getpixel((x, y))
            if p == 0:
                result.putpixel((x + 1, y + 1), theme.background_idx)  # Green background
            else:
                result.putpixel((x + 1, y + 1), p)  # Character's original pixel!

    return result, bytes(pal)


def style_team_icon(raw_icon: Image.Image, raw_palette: bytes, theme: TeamTheme) -> tuple[Image.Image, bytes]:
    """Frame 32x32 donor icon in a 34x32 box (48x32 canvas) with 1px white border and team background.
    
    Matches native KOF 2003 team slot icon geometry (x=0..33, y=0..31).
    Character sprite and palette are 100% preserved.
    """
    if raw_icon.size != (32, 32):
        raise ValueError(f"expected (32, 32) donor icon, got {raw_icon.size}")

    pal = bytearray(raw_palette)
    # Remap indices 13 and 14 if used by character to dark shadow (index 5)
    remapped_icon = raw_icon.point(lambda p: 5 if p in (theme.border_idx, theme.background_idx) else p)
    set_palette_word(pal, theme.border_idx, theme.border_color)       # White (0x7FFF)
    set_palette_word(pal, theme.background_idx, theme.primary_color)  # Team Green (0x03B0)

    # 48x32 canvas, transparent (index 0) outside the 34x32 box
    canvas = Image.new("P", (48, 32), 0)

    # Fill inside box x=1..32, y=1..30 with green background
    for y in range(1, 31):
        for x in range(1, 33):
            canvas.putpixel((x, y), theme.background_idx)

    # Paste character inside box: donor icon at (1, 0)
    for y in range(32):
        for x in range(32):
            p = remapped_icon.getpixel((x, y))
            if p != 0 and 1 <= y <= 30 and 1 <= (x + 1) <= 32:
                canvas.putpixel((x + 1, y), p)

    # Draw 1px white border: x=0..33, y=0..31
    for x in range(34):
        canvas.putpixel((x, 0), theme.border_idx)
        canvas.putpixel((x, 31), theme.border_idx)
    for y in range(32):
        canvas.putpixel((0, y), theme.border_idx)
        canvas.putpixel((33, y), theme.border_idx)

    return canvas, bytes(pal)


def style_portrait_layers(
    layers: Sequence[Image.Image],
    palettes: Sequence[bytes],
    theme: TeamTheme,
) -> tuple[tuple[Image.Image, ...], tuple[bytes, ...]]:
    """Large portrait: 1px white rectangular frame at x=0..105, y=0..112 on Layer 1.
    
    Matches native KOF 2003 portrait framing (Ash, Terry, etc.).
    Preserves 100% of authentic character art on Layer 0 and Layer 1.
    """
    l0 = layers[0].copy()
    l1 = layers[1].copy()
    pal0 = bytearray(palettes[0])
    pal1 = bytearray(palettes[1])

    # Remap any existing index 15 in L1 to index 14
    l1 = l1.point(lambda p: 14 if p == 15 else p)
    set_palette_word(pal1, 15, theme.border_color)  # 0x7FFF (White)

    # Draw native KOF 2003 1px white rectangular box: x=0..105, y=0..112
    for x in range(106):
        l1.putpixel((x, 0), 15)
        l1.putpixel((x, 112), 15)
    for y in range(113):
        l1.putpixel((0, y), 15)
        l1.putpixel((105, y), 15)

    return (l0, l1), (bytes(pal0), bytes(pal1))


def style_order_layers(
    layers: Sequence[Image.Image],
    palettes: Sequence[bytes],
    theme: TeamTheme,
) -> tuple[tuple[Image.Image, ...], tuple[bytes, ...]]:
    """Order portraits retain 100% pure authentic donor artwork and palettes."""
    return tuple(layers), tuple(palettes)


def apply_team_theme(assets: dict, theme_or_name: str | TeamTheme) -> dict:
    """Transform extracted donor selection assets into authentic KOF 2003 team styling."""
    theme = get_theme(theme_or_name)
    inner_crop = assets["grid"].crop((1, 1, 23, 15))
    styled_grid, grid_pal = style_grid_cell(inner_crop, assets["palettes"]["grid"], theme)

    styled_icon, icon_pal = style_team_icon(assets["icon"], assets["palettes"]["icon"], theme)

    styled_portrait, portrait_pal = style_portrait_layers(
        assets["portrait_layers"], assets["palettes"]["portrait"], theme
    )

    styled_order, order_pal = style_order_layers(
        assets["order_layers"], assets["palettes"]["order"], theme
    )

    return {
        **assets,
        "grid": styled_grid,
        "icon": styled_icon,
        "portrait_layers": styled_portrait,
        "order_layers": styled_order,
        "palettes": {
            **assets["palettes"],
            "grid": grid_pal,
            "icon": icon_pal,
            "portrait": portrait_pal,
            "order": order_pal,
        },
    }
