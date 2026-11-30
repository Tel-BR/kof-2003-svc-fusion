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


def test_alphabet_also_extracts_the_native_w_and_p(roms):
    alphabet = extract_alphabet(*roms)
    assert alphabet["W"].size == (9, 9)
    assert alphabet["P"].size == (8, 9)


def test_one_alphabet_spells_all_three_names_at_their_exact_positions(roms):
    from selection_alphabet import compose_name

    alphabet = extract_alphabet(*roms)
    layouts = {
        "GUILE": (34, 43, 52, 55, 64),
        "DHALSIM": (25, 34, 43, 52, 61, 70, 73),
        "CHUN-LI": (25, 34, 43, 52, 62, 70, 79),
    }
    for text, positions in layouts.items():
        image = compose_name(alphabet, text)
        assert image.mode == "P"
        assert image.size == (112, 16)
        for letter, x in zip(text, positions):
            glyph = alphabet[letter]
            assert image.crop((x, 3, x + glyph.width, 12)).tobytes() == glyph.tobytes()
            assert image.crop((x + glyph.width, 3, x + glyph.width + 1, 12)).getbbox() is None
        assert image.crop((106, 0, 112, 16)).getbbox() is None
        assert render_name(*roms, text).tobytes() == image.tobytes()


def test_hyphen_has_a_two_pixel_stroke_at_the_native_midline(roms):
    alphabet = extract_alphabet(*roms)
    hyphen = alphabet["-"]
    assert hyphen.size == (7, 9)
    assert hyphen.getbbox() == (1, 4, 6, 6)
    assert set(hyphen.getcolors()) == {(53, 0), (10, alphabet["E"].getpixel((0, 0)))}
    name = render_name(*roms, "CHUN-LI")
    assert name.crop((62, 3, 69, 12)).getbbox() == (1, 4, 6, 6)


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


def test_installer_writes_seven_contiguous_name_tiles_using_palette_19(roms):
    from PIL import Image
    from selection_alphabet import compose_name
    from selection_chunli import PROFILE as chunli
    from selection_dhalsim import PROFILE as dhalsim
    from selection_guile import PROFILE as guile
    from selection_install import (
        FRAME_DIRECTORY, LOOKUPS, STEP_DIRECTORY, install_fighter, install_shared, word,
    )
    from selection_source import decode_frame, decode_tile
    from svc_extract import unswap

    # Only the names need ROM artwork. Give the other frame families blank
    # test canvases and a synthetic palette to exercise their normal allocation.
    palette = bytes(range(32))
    assets = {
        "grid": Image.new("P", (24, 16)),
        "icon": Image.new("P", (32, 32)),
        "portrait_layers": [Image.new("P", (112, 128))] * 2,
        "order_layers": [Image.new("P", (32, 112))] * 2,
        "palettes": {"grid": palette, "icon": palette,
                     "portrait": [palette] * 2, "order": [palette] * 2},
        "metadata": {},
    }
    program = install_shared(unswap(roms[0]))
    alphabet = extract_alphabet(program, roms[1])
    added = b""
    for profile in (guile, dhalsim, chunli):
        image = compose_name(alphabet, profile["name"])
        program, added, _ = install_fighter(program, added, assets, image, profile)
        animation = word(program, LOOKUPS["name"] + 2 * profile["slot_id"])
        step = STEP_DIRECTORY + 2 * word(program, STEP_DIRECTORY + 2 * animation)
        frame_index = word(program, step + 6) & 0x3FF
        frame = FRAME_DIRECTORY + 2 * word(program, FRAME_DIRECTORY + 2 * frame_index)
        assert tuple(program[frame:frame + 4]) == (19, 1, 7, 1)
        tilemap = decode_frame(program, frame)
        first = tilemap[0][0]
        assert first is not None and first >= 0x80000
        assert tilemap == [[tile] for tile in range(first, first + 7)]
        for column in range(7):
            stored = decode_tile(added, first + column - 0x80000)
            expected = image.crop((column * 16, 0, (column + 1) * 16, 16))
            # Selection draws its native black background over the portrait.
            expected = expected.point(lambda index: index or 2)
            assert stored.tobytes() == expected.tobytes()
