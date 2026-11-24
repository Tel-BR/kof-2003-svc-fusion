"""Scalable, tool-driven team visual styling for KOF 2003 character selection.

Provides automated, authentic KOF 2003 styling for selection assets:
1. Grid cell (24x16 px): 1px white border, team-color background, 1px white contour.
2. Team slot icon (48x32 px): Centered at (8, 0), team-color fill, 1px white contour.
3. Large portrait (112x128 px): 1px white outline and team-color backdrop/aura.
4. Order portrait (32x112 px): Matching 1px white outline and team-color styling.

Configurable by team theme (e.g. Special Ops Green, Fatal Fury Red, etc.).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence
from PIL import Image, ImageChops, ImageFilter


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
    outline_color: int = 0x7FFF  # Pure White (RGB 255, 255, 255)
    background_idx: int = 14
    outline_idx: int = 15

    @property
    def primary_rgb(self) -> tuple[int, int, int]:
        return neogeo_to_rgb(self.primary_color)

    @property
    def outline_rgb(self) -> tuple[int, int, int]:
        return neogeo_to_rgb(self.outline_color)


THEMES: dict[str, TeamTheme] = {
    "special_ops": TeamTheme(name="Special Ops", primary_color=0x03B0, outline_color=0x7FFF),
    "hero": TeamTheme(name="Hero Team", primary_color=0x03B0, outline_color=0x7FFF),
    "fatal_fury": TeamTheme(name="Fatal Fury", primary_color=0x4C00, outline_color=0x7FFF),
    "ikari": TeamTheme(name="Ikari Warriors", primary_color=0x305B, outline_color=0x7FFF),
    "art_of_fighting": TeamTheme(name="Art of Fighting", primary_color=0x7940, outline_color=0x7FFF),
    "k_team": TeamTheme(name="K' Team", primary_color=0x4812, outline_color=0x7FFF),
    "boss": TeamTheme(name="Boss Team", primary_color=0x7680, outline_color=0x7FFF),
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
    """Style a 22x14 face crop into an authentic 24x16 KOF cell."""
    if raw_crop.size != (22, 14):
        raise ValueError(f"expected (22, 14) face crop, got {raw_crop.size}")

    # Build mask of character pixels (non-zero)
    char_mask = Image.frombytes("L", (22, 14), bytes(255 if p else 0 for p in raw_crop.get_flattened_data()))
    dilated = char_mask.filter(ImageFilter.MaxFilter(3))
    contour = ImageChops.subtract(dilated, char_mask)

    # Build 24x16 cell with 1px border
    result = Image.new("P", (24, 16), 15)  # Border is index 15 (white)
    for y in range(14):
        for x in range(22):
            if char_mask.getpixel((x, y)):
                result.putpixel((x + 1, y + 1), raw_crop.getpixel((x, y)))
            elif contour.getpixel((x, y)):
                result.putpixel((x + 1, y + 1), theme.outline_idx)
            else:
                result.putpixel((x + 1, y + 1), theme.background_idx)

    pal = bytearray(raw_palette)
    set_palette_word(pal, theme.background_idx, theme.primary_color)
    set_palette_word(pal, theme.outline_idx, theme.outline_color)
    return result, bytes(pal)


def style_team_icon(raw_icon: Image.Image, raw_palette: bytes, theme: TeamTheme) -> tuple[Image.Image, bytes]:
    """Center a 32x32 donor icon in a 48x32 KOF slot with team background and white contour."""
    if raw_icon.size != (32, 32):
        raise ValueError(f"expected (32, 32) donor icon, got {raw_icon.size}")

    # Remap indices 14 and 15 in donor icon if present, to free them for theme colors
    pal_words = [int.from_bytes(raw_palette[i:i + 2], "big") for i in range(0, 32, 2)]
    pal_rgbs = [neogeo_to_rgb(w) for w in pal_words]

    remap_table = list(range(16))
    for target in (theme.background_idx, theme.outline_idx):
        target_rgb = pal_rgbs[target]
        best = min(range(1, 14), key=lambda i: sum((pal_rgbs[i][c] - target_rgb[c]) ** 2 for c in range(3)))
        remap_table[target] = best

    remapped_icon = raw_icon.point(lambda p: remap_table[p] if 0 <= p < 16 else p)

    # 48x32 canvas, icon centered at (8, 0)
    canvas = Image.new("P", (48, 32), 0)
    canvas.paste(remapped_icon, (8, 0))

    # Mask of character pixels
    char_mask = Image.frombytes("L", (48, 32), bytes(255 if p else 0 for p in canvas.get_flattened_data()))
    dilated = char_mask.filter(ImageFilter.MaxFilter(3))
    contour = ImageChops.subtract(dilated, char_mask)

    result = Image.new("P", (48, 32), theme.background_idx)
    for y in range(32):
        for x in range(48):
            if char_mask.getpixel((x, y)):
                result.putpixel((x, y), canvas.getpixel((x, y)))
            elif contour.getpixel((x, y)):
                result.putpixel((x, y), theme.outline_idx)
            else:
                result.putpixel((x, y), theme.background_idx)

    pal = bytearray(raw_palette)
    set_palette_word(pal, theme.background_idx, theme.primary_color)
    set_palette_word(pal, theme.outline_idx, theme.outline_color)
    return result, bytes(pal)


def style_portrait_layers(
    layers: Sequence[Image.Image],
    palettes: Sequence[bytes],
    theme: TeamTheme,
    aura_radius: int = 4,
) -> tuple[tuple[Image.Image, ...], tuple[bytes, ...]]:
    """Apply white outline and team-color aura to 112x128 selection portrait layers."""
    if not layers:
        raise ValueError("empty layers")
    width, height = layers[0].size

    # Combine silhouette from all layers
    combined = Image.new("L", (width, height), 0)
    for layer in layers:
        flat = bytes(255 if p else 0 for p in layer.get_flattened_data())
        mask = Image.frombytes("L", (width, height), flat)
        combined = ImageChops.lighter(combined, mask)

    # 1px contour
    dilated1 = combined.filter(ImageFilter.MaxFilter(3))
    outline = ImageChops.subtract(dilated1, combined)

    # Team color aura (if radius > 0)
    filter_size = max(3, aura_radius * 2 + 1)
    dilated_aura = combined.filter(ImageFilter.MaxFilter(filter_size))
    aura = ImageChops.subtract(dilated_aura, dilated1)

    # Layer 0: base art. Layer 1: overlay art + outline + aura
    out_layers = [layer.copy() for layer in layers]
    top_layer = out_layers[-1]

    for y in range(height):
        for x in range(width):
            if outline.getpixel((x, y)):
                top_layer.putpixel((x, y), theme.outline_idx)
            elif aura.getpixel((x, y)) and top_layer.getpixel((x, y)) == 0 and out_layers[0].getpixel((x, y)) == 0:
                top_layer.putpixel((x, y), theme.background_idx)

    out_pals = [bytearray(p) for p in palettes]
    # Set theme colors on the top layer's palette
    set_palette_word(out_pals[-1], theme.background_idx, theme.primary_color)
    set_palette_word(out_pals[-1], theme.outline_idx, theme.outline_color)

    return tuple(out_layers), tuple(bytes(p) for p in out_pals)


def style_order_layers(
    layers: Sequence[Image.Image],
    palettes: Sequence[bytes],
    theme: TeamTheme,
) -> tuple[tuple[Image.Image, ...], tuple[bytes, ...]]:
    """Apply white outline to 32x112 order portrait layers."""
    return style_portrait_layers(layers, palettes, theme, aura_radius=2)


def apply_team_theme(assets: dict, theme_or_name: str | TeamTheme) -> dict:
    """Transform extracted donor selection assets into authentic KOF 2003 team styling."""
    theme = get_theme(theme_or_name)
    inner_crop = assets["grid"].crop((1, 1, 23, 15))
    styled_grid, grid_pal = style_grid_cell(inner_crop, assets["palettes"]["grid"], theme)

    styled_icon, icon_pal = style_team_icon(assets["icon"], assets["palettes"]["icon"], theme)

    styled_portrait, portrait_pal = style_portrait_layers(
        assets["portrait_layers"], assets["palettes"]["portrait"], theme, aura_radius=4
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

