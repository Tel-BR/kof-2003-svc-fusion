"""The reusable name alphabet is extracted at build time, never checked in."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from selection_alphabet import extract_alphabet, render_name

ROOT = Path(__file__).resolve().parents[4]
ROM_DIR = ROOT / "private/work/decryption-mame/results/kof2003-mame"


@pytest.fixture(scope="module")
def roms():
    if not (ROM_DIR / "maincpu.bin").exists() or not (ROM_DIR / "sprites.bin").exists():
        pytest.skip("Owner-supplied decrypted KOF 2003 ROMs are unavailable")
    return (ROM_DIR / "maincpu.bin").read_bytes(), (ROM_DIR / "sprites.bin").read_bytes()


def test_alphabet_reads_glyphs_for_all_first_and_second_round_names(roms):
    alphabet = extract_alphabet(*roms)
    assert set("GUILEDHASMCNRYUK-") <= alphabet.keys()
    assert alphabet["I"].width < alphabet["M"].width
    assert all(glyph.getbbox() is not None for glyph in alphabet.values())


@pytest.mark.parametrize("text", ["GUILE", "DHALSIM", "CHUN-LI"])
def test_real_names_fit_seven_tiles_without_losing_hyphen(roms, text):
    image = render_name(*roms, text)
    assert image.mode == "P"
    assert image.size == (112, 16)
    assert image.getbbox() is not None
    assert render_name(*roms, text).tobytes() == image.tobytes()


def test_unknown_letters_fail_instead_of_using_another_fighters_plate(roms):
    with pytest.raises(ValueError, match="glyph"):
        render_name(*roms, "GUILE?")


def test_reusable_alphabet_reproduces_a_native_font_specimen(roms):
    from selection_source import render_frame
    from svc_extract import unswap
    # The independently measured SHEN label is frame $2D6170. A generated
    # word must reproduce its complete glyph area, with no neighbouring label.
    native = render_frame(unswap(roms[0]), roms[1], 0x2D6170)
    generated = render_name(*roms, "SHEN")
    assert generated.crop((35, 3, 71, 12)).tobytes() == native.crop((35, 3, 71, 12)).tobytes()
