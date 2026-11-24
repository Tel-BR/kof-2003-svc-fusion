"""Selection seam for Guile; real donor binaries remain private."""
from pathlib import Path
import sys
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from selection_guile import PROFILE, build_assets
from selection_source import decode_frame, encode_tiles, prepare_assets
ROOT = Path(__file__).resolve().parents[4]
PROGRAM = ROOT / "private/work/decryption-mame/results/svc-program-mame/maincpu.bin"
GRAPHICS = ROOT / "private/work/decryption-mame/results/svc-assets-mame/sprites.bin"

@pytest.fixture(scope="module")
def donor():
    if not PROGRAM.exists() or not GRAPHICS.exists():
        pytest.skip("bring your own decrypted SVC ROMs")
    from svc_extract import load_svc_rom
    return load_svc_rom(PROGRAM), GRAPHICS.read_bytes()

def test_guile_real_selection_art(donor):
    program, graphics = donor
    assets = build_assets(program, graphics)
    assert assets["grid"].size == (24, 16)
    assert [im.size for im in assets["portrait_layers"]] == [(112,128)] * 2
    assert [im.size for im in assets["order_layers"]] == [(32,112)] * 2
    assert assets["icon"].size == (32,32)
    # Palette address from the specification, independent of extraction internals.
    assert assets["palettes"]["icon"] == program[0x5AFD98:0x5AFDB8]
    assert assets["grid"].getpixel((0,0)) == 15
    assert assets["grid"].getpixel((23,15)) == 15
    assert any(assets["grid"].crop((1,1,23,15)).tobytes())
    assert any(assets["portrait_layers"][0].tobytes())
    assert any(assets["portrait_layers"][1].tobytes())

def test_guile_prepacking_preserves_table40_alignment(donor):
    program, graphics = donor
    # Test with base crop x48 to verify Table 40 2-pixel leading gap
    test_profile = dict(PROFILE, victory_crop_x=48)
    assets = prepare_assets(test_profile, program, graphics)
    # L1 col3 is at x48; L2 starts at x50: two-pixel leading gap.
    assert not any(assets["portrait_layers"][1].crop((0,0,2,128)).tobytes())
    assert any(assets["portrait_layers"][1].crop((2,0,112,96)).tobytes())
    assert assets["portrait_layers"][1].getbbox()[3] <= 96

def test_guile_assets_are_deterministic(donor):
    first=build_assets(*donor)
    second=build_assets(*donor)
    for key in ("grid", "icon"):
        assert first[key].tobytes() == second[key].tobytes()
    for key in ("portrait_layers", "order_layers"):
        assert [im.tobytes() for im in first[key]] == [im.tobytes() for im in second[key]]


def test_guile_installation_is_idempotent_in_real_rom(donor):
    from selection_install import install_shared, install_fighter, LOOKUPS, STEP_DIRECTORY, FRAME_DIRECTORY
    from selection_alphabet import render_name
    program_path = ROOT / "private/work/mvs-control-v0.1.0/roms/271-pd.bin"
    graphics_path = ROOT / "private/work/decryption-mame/results/kof2003-mame/sprites.bin"
    if not program_path.exists() or not graphics_path.exists():
        pytest.skip("bring your own decrypted KOF 2003 ROMs")
    program = program_path.read_bytes()
    glyphs = render_name(program,graphics_path.read_bytes(),"GUILE")
    assets = build_assets(*donor)
    prepared = install_shared(program)
    first, graphics, metadata = install_fighter(prepared,b"",assets,glyphs,PROFILE)
    again, repeated_graphics, repeated_metadata = install_fighter(first,graphics,assets,glyphs,PROFILE)
    assert again == first
    assert repeated_graphics == graphics
    for family in ("name","portrait","icon","order"):
        address = LOOKUPS[family] + 2*0x30
        animation = int.from_bytes(first[address:address+2],"big")
        assert 512 <= animation < 1024
        step_dir = 0x730000
        step = step_dir + 2 * int.from_bytes(first[step_dir + 2*animation:step_dir + 2*animation + 2], 'big')
        layer_count = 2 if family in ('portrait', 'order') else 1
        control = step + 6 + 4 * layer_count
        assert int.from_bytes(first[control:control + 2], 'big') == (0x9000 if family == 'name' else 0x8000)
        # Engine index zero doubles as the directory extent; indices are direct.
        pointer = int.from_bytes(first[STEP_DIRECTORY+2*animation:STEP_DIRECTORY+2*(animation+1)],"big")
        step = STEP_DIRECTORY + 2*pointer
        frame = int.from_bytes(first[step+6:step+8],"big") & 0x3FF
        frame_pointer = int.from_bytes(first[FRAME_DIRECTORY+2*frame:FRAME_DIRECTORY+2*(frame+1)],"big")
        record = FRAME_DIRECTORY + 2*frame_pointer
        expected_palette = {"name":19,"portrait":140,"icon":150,"order":116}[family]
        assert first[record] == expected_palette
        assert first[record+1] == 1


def test_guile_icon_matches_real_tilemap_order_and_unmodified_tiles(donor):
    program, donor_graphics = donor
    assets = build_assets(*donor)
    # Native SVC map entries measured at TL, BL, TR, BR (column-major).
    locations = (0x2AFD10,0x2AFD14,0x2AFD44,0x2AFD48)
    tiles = tuple(int.from_bytes(program[offset:offset+2],"big") for offset in locations)
    assert tiles == (0xC219,0xC21A,0xC225,0xC226)
    expected = b"".join(donor_graphics[tile*128:tile*128+128] for tile in tiles)
    assert encode_tiles(assets["icon"]) == expected
