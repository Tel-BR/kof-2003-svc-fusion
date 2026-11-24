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
    assert theme.outline_color == 0x7FFF

    theme_fury = get_theme("fatal_fury")
    assert theme_fury.primary_color == 0x4C00


def test_style_grid_cell():
    theme = get_theme("special_ops")
    raw_crop = Image.new("P", (22, 14), 0)
    # Put a small character head block in the center
    for y in range(4, 10):
        for x in range(6, 16):
            raw_crop.putpixel((x, y), 3)

    raw_pal = bytes(32)
    styled_cell, new_pal = style_grid_cell(raw_crop, raw_pal, theme)

    assert styled_cell.size == (24, 16)
    # Check borders
    for x in range(24):
        assert styled_cell.getpixel((x, 0)) == 15
        assert styled_cell.getpixel((x, 15)) == 15
    for y in range(16):
        assert styled_cell.getpixel((0, y)) == 15
        assert styled_cell.getpixel((23, y)) == 15

    # Check that character pixels preserved
    assert styled_cell.getpixel((7, 5)) == 3
    # Check that contour around character is 15
    assert styled_cell.getpixel((6, 4)) == 15
    # Check that background is 14 (team green)
    assert styled_cell.getpixel((2, 2)) == 14

    # Check palette entries 14 and 15
    pal_words = [int.from_bytes(new_pal[i:i + 2], "big") for i in range(0, 32, 2)]
    assert pal_words[14] == theme.primary_color
    assert pal_words[15] == theme.outline_color


def test_style_team_icon():
    theme = get_theme("special_ops")
    raw_icon = Image.new("P", (32, 32), 0)
    for y in range(8, 24):
        for x in range(8, 24):
            raw_icon.putpixel((x, y), 5)

    raw_pal = bytes(32)
    styled_icon, new_pal = style_team_icon(raw_icon, raw_pal, theme)

    assert styled_icon.size == (48, 32)
    # Character centered at (8, 0), so x=8..23 -> x=16..31
    assert styled_icon.getpixel((16, 8)) == 5
    # Margins should be 14 (team green)
    assert styled_icon.getpixel((0, 0)) == 14
    assert styled_icon.getpixel((47, 31)) == 14
    # Contour should be 15 (white)
    assert styled_icon.getpixel((15, 7)) == 15

    pal_words = [int.from_bytes(new_pal[i:i + 2], "big") for i in range(0, 32, 2)]
    assert pal_words[14] == theme.primary_color
    assert pal_words[15] == theme.outline_color


def test_style_portrait_layers():
    theme = get_theme("special_ops")
    l0 = Image.new("P", (112, 128), 0)
    l1 = Image.new("P", (112, 128), 0)
    for y in range(40, 80):
        for x in range(40, 80):
            l0.putpixel((x, y), 2)

    p0 = bytes(32)
    p1 = bytes(32)
    styled_layers, new_pals = style_portrait_layers((l0, l1), (p0, p1), theme, aura_radius=3)

    assert len(styled_layers) == 2
    assert styled_layers[0].size == (112, 128)
    assert styled_layers[1].size == (112, 128)

    # Contour should be in top layer (l1) with index 15
    assert styled_layers[1].getpixel((39, 39)) == 15
    # Aura should be in top layer (l1) with index 14
    assert styled_layers[1].getpixel((37, 37)) == 14

    top_pal_words = [int.from_bytes(new_pals[1][i:i + 2], "big") for i in range(0, 32, 2)]
    assert top_pal_words[14] == theme.primary_color
    assert top_pal_words[15] == theme.outline_color
