"""Unit tests for scalable selection theme engine."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from PIL import Image
from selection_theme import (
    TeamTheme,
    get_theme,
    neogeo_to_rgb,
    rgb_to_neogeo,
    style_grid_cell,
    style_team_icon,
    style_portrait_layers,
    apply_team_theme,
)


def test_neogeo_color_roundtrip():
    # Ash Green
    rgb = neogeo_to_rgb(0x03B0)
    assert rgb == (49, 180, 0)
    assert rgb_to_neogeo(*rgb) == 0x03B0

    # Pure White
    rgb_w = neogeo_to_rgb(0x7FFF)
    assert rgb_w == (255, 255, 255)
    assert rgb_to_neogeo(*rgb_w) == 0x7FFF


def test_get_theme():
    theme = get_theme("special_ops")
    assert theme.name == "Special Ops"
    assert theme.primary_color == 0x03B0
    assert theme.border_color == 0x7FFF

    theme_fury = get_theme("fatal_fury")
    assert theme_fury.primary_color == 0x4C00


def test_style_grid_cell_preserves_black_and_original_pixels():
    theme = get_theme("special_ops")
    raw_crop = Image.new("P", (22, 14), 0)
    # Put a character head block with eyes in black (15) and face in skin (3)
    for y in range(4, 10):
        for x in range(6, 16):
            raw_crop.putpixel((x, y), 3)
    # Eyes in black (15)
    raw_crop.putpixel((8, 6), 15)
    raw_crop.putpixel((12, 6), 15)

    raw_pal = bytearray(32)
    styled_cell, new_pal = style_grid_cell(raw_crop, bytes(raw_pal), theme)

    assert styled_cell.size == (24, 16)
    # Check borders of rectangle are index 13 (White)
    for x in range(24):
        assert styled_cell.getpixel((x, 0)) == 13
        assert styled_cell.getpixel((x, 15)) == 13
    for y in range(16):
        assert styled_cell.getpixel((0, y)) == 13
        assert styled_cell.getpixel((23, y)) == 13

    # Check that character pixels preserved exactly
    assert styled_cell.getpixel((7, 5)) == 3
    # Check that eyes are preserved as index 15 (black)
    assert styled_cell.getpixel((9, 7)) == 15
    assert styled_cell.getpixel((13, 7)) == 15

    # Check that background is index 14 (team green)
    assert styled_cell.getpixel((2, 2)) == 14

    # Check palette entries: 13=White, 14=Green, 15=Pure Black
    pal_words = [int.from_bytes(new_pal[i:i + 2], "big") for i in range(0, 32, 2)]
    assert pal_words[13] == theme.border_color  # 0x7FFF
    assert pal_words[14] == theme.primary_color  # 0x03B0
    assert pal_words[15] == 0x0000  # PURE BLACK


def test_style_team_icon():
    theme = get_theme("special_ops")
    raw_icon = Image.new("P", (32, 32), 0)
    for y in range(8, 24):
        for x in range(8, 24):
            raw_icon.putpixel((x, y), 5)

    raw_pal = bytes(32)
    styled_icon, new_pal = style_team_icon(raw_icon, raw_pal, theme)

    assert styled_icon.size == (48, 32)
    # Character pasted at (1, 0), so x=8..23 -> x=9..24
    assert styled_icon.getpixel((9, 8)) == 5
    # White 1px border at x=0..33, y=0..31
    for x in range(34):
        assert styled_icon.getpixel((x, 0)) == theme.border_idx
        assert styled_icon.getpixel((x, 31)) == theme.border_idx
    for y in range(32):
        assert styled_icon.getpixel((0, y)) == theme.border_idx
        assert styled_icon.getpixel((33, y)) == theme.border_idx
    # Inside box background is team green (14)
    assert styled_icon.getpixel((2, 2)) == 14
    # Margins outside x=34..47 are transparent (0)
    assert styled_icon.getpixel((40, 16)) == 0

    pal_words = [int.from_bytes(new_pal[i:i + 2], "big") for i in range(0, 32, 2)]
    assert pal_words[13] == theme.border_color
    assert pal_words[14] == theme.primary_color


def test_style_portrait_layers_adds_native_white_frame():
    theme = get_theme("special_ops")
    l0 = Image.new("P", (112, 128), 0)
    l1 = Image.new("P", (112, 128), 0)
    # Add a mock character pixel in L0 and L1
    l0.putpixel((50, 50), 3)
    l1.putpixel((50, 50), 7)
    p0 = bytes(32)
    p1 = bytes(32)
    styled_layers, new_pals = style_portrait_layers((l0, l1), (p0, p1), theme)

    # Layer 0 must remain pure character artwork
    assert styled_layers[0].getpixel((50, 50)) == 3
    # Layer 1 must have 1px white border (index 15) at x=0..105, y=0..112
    for x in range(106):
        assert styled_layers[1].getpixel((x, 0)) == 15
        assert styled_layers[1].getpixel((x, 112)) == 15
    for y in range(113):
        assert styled_layers[1].getpixel((0, y)) == 15
        assert styled_layers[1].getpixel((105, y)) == 15

    # Palette 1 must have index 15 as 0x7FFF (White)
    pal_words = [int.from_bytes(new_pals[1][i:i + 2], "big") for i in range(0, 32, 2)]
    assert pal_words[15] == theme.border_color
