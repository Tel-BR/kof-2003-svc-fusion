"""Unit tests for custom_palettes module."""
import json
from pathlib import Path
import sys
import tempfile
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from custom_palettes import (
    rgb5_to_neogeo,
    neogeo_to_rgb5,
    neogeo_to_rgb24,
    rgb24_to_rgb5,
    neogeo_to_hex,
    words_to_rgb_flat,
    load_custom_palettes,
    save_custom_palettes,
    get_fighter_all_palettes,
    PALETTE_BASE,
)


def test_rgb5_neogeo_roundtrip():
    for r in (0, 1, 15, 30, 31):
        for g in (0, 5, 20, 31):
            for b in (0, 10, 25, 31):
                for dark in (0, 1):
                    w = rgb5_to_neogeo(r, g, b, dark)
                    r_out, g_out, b_out = neogeo_to_rgb5(w)
                    assert (r, g, b) == (r_out, g_out, b_out)
                    assert ((w >> 15) & 1) == dark


def test_neogeo_to_rgb24_and_hex():
    # Pure white (31, 31, 31)
    w_white = rgb5_to_neogeo(31, 31, 31)
    assert neogeo_to_rgb24(w_white) == (255, 255, 255)
    assert neogeo_to_hex(w_white) == "#FFFFFF"
    assert neogeo_to_rgb24(0xFFFF) == (250, 250, 250)

    # Pure black (0, 0, 0)
    w_black = rgb5_to_neogeo(0, 0, 0, dark=1)
    assert neogeo_to_rgb24(w_black) == (0, 0, 0)
    assert neogeo_to_hex(w_black) == "#000000"


def test_load_and_save_custom_palettes():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpfile = Path(tmpdir) / "test_palettes.json"
        assert load_custom_palettes(tmpfile) == {}

        sample_data = {
            "guile": {
                "C": [0x800A, 0x1234, 0x5678] + [0] * 13,
                "D": [0x900A, 0x4321, 0x8765] + [0] * 13,
            }
        }
        save_custom_palettes(sample_data, tmpfile)
        assert tmpfile.exists()

        loaded = load_custom_palettes(tmpfile)
        assert "guile" in loaded
        assert loaded["guile"]["C"] == sample_data["guile"]["C"]
        assert loaded["guile"]["D"] == sample_data["guile"]["D"]


def test_words_to_rgb_flat():
    words = [rgb5_to_neogeo(0, 0, 0), rgb5_to_neogeo(31, 0, 0)]
    flat = words_to_rgb_flat(words)
    assert flat == [4, 4, 4, 255, 4, 4]


def test_get_fighter_all_palettes_fallback():
    # Build dummy svc_prog
    prog = bytearray(PALETTE_BASE + 0x2000 * 32)
    num_a = 0x100 + 19 * 0x80
    num_b = 0x100 + 19 * 0x80 + 0x10

    # Write dummy palette A
    offset_a = PALETTE_BASE + num_a * 32
    for i in range(16):
        prog[offset_a + i * 2:offset_a + i * 2 + 2] = (0x1000 + i).to_bytes(2, "big")

    # Write dummy palette B
    offset_b = PALETTE_BASE + num_b * 32
    for i in range(16):
        prog[offset_b + i * 2:offset_b + i * 2 + 2] = (0x2000 + i).to_bytes(2, "big")

    palettes = get_fighter_all_palettes("guile", bytes(prog), 19, custom_store={})
    assert len(palettes["A"]) == 16
    assert len(palettes["B"]) == 16
    assert len(palettes["C"]) == 16
    assert len(palettes["D"]) == 16
    # Without a saved variant, C and D preview the build's generated colours (test_saved_palettes).
    assert palettes["C"][0] == palettes["A"][0]
    assert palettes["D"][0] == palettes["B"][0]
