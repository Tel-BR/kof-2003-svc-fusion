"""Chun-Li's selection seam, using locally supplied ROMs only."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from selection_chunli import PROFILE, build_assets
from svc_extract import load_svc_rom
from selection_source import decode_tile, render_frame

ROOT = Path(__file__).resolve().parents[4]
DONOR = ROOT / "private/work/decryption-mame/results"


@pytest.fixture(scope="module")
def donor():
    program = DONOR / "svc-program-mame/maincpu.bin"
    graphics = DONOR / "svc-assets-mame/sprites.bin"
    if not program.exists() or not graphics.exists():
        pytest.skip("Owner-supplied decrypted SVC ROMs are unavailable")
    return load_svc_rom(program), graphics.read_bytes()


def test_real_chunli_assets_have_native_selection_dimensions(donor):
    assets = build_assets(*donor)
    assert assets["grid"].size == (24, 16)
    assert tuple(image.size for image in assets["portrait_layers"]) == ((112, 128), (112, 128))
    assert tuple(image.size for image in assets["order_layers"]) == ((32, 112), (32, 112))
    assert assets["icon"].size == (32, 32)
    assert all(image.getbbox() is not None for image in assets["portrait_layers"])


def test_icon_uses_verified_chunli_grid_quadrants_not_ryu_or_cursor(donor):
    assets = build_assets(*donor)
    for source, box in ((0xC201, (0, 0, 16, 16)), (0xC20D, (16, 0, 32, 16)),
                        (0xC202, (0, 16, 16, 32)), (0xC20E, (16, 16, 32, 32))):
        assert assets["icon"].crop(box).tobytes() == decode_tile(donor[1], source).tobytes()


def test_held_victory_layers_preserve_the_39_pixel_offset(donor):
    from selection_chunli import PROFILE
    assets = build_assets(*donor)
    held = render_frame(*donor, 0x3ED618)
    overlay = render_frame(*donor, 0x3ED630)
    assert assets["portrait_layers"][0].tobytes() == held.crop((PROFILE["victory_crop_x"], 0, PROFILE["victory_crop_x"] + 112, 128)).tobytes()
    # Layer 2 begins 39 px after L1, so portrait begins at overlay x = victory_crop_x - dx,
    # and order strip begins at overlay x = order_crop_x - dx.
    dx = PROFILE["victory_dx"]
    port_x = PROFILE["victory_crop_x"] - dx
    assert assets["portrait_layers"][1].tobytes() == overlay.crop((port_x, 0, port_x + 112, 128)).tobytes()
    order_x = PROFILE["order_crop_x"] - dx
    assert assets["order_layers"][1].tobytes() == overlay.crop((order_x, 0, order_x + 32, 112)).tobytes()


def test_chunli_installation_is_idempotent_and_uses_own_bank_entries(donor):
    from selection_alphabet import render_name
    from selection_install import install_fighter, install_shared, LOOKUPS
    program_path = ROOT / "private/work/mvs-control-v0.1.0/roms/271-pd.bin"
    graphics_path = DONOR / "kof2003-mame/sprites.bin"
    if not program_path.exists() or not graphics_path.exists():
        pytest.skip("Owner-supplied decrypted KOF 2003 ROMs are unavailable")
    program = program_path.read_bytes()
    name = render_name(program, graphics_path.read_bytes(), "CHUN-LI")
    assets = build_assets(*donor)
    first, added, metadata = install_fighter(install_shared(program), b"", assets, name, PROFILE)
    again, repeated, _ = install_fighter(first, added, assets, name, PROFILE)
    assert first == again
    assert added == repeated
    for family in ("name", "portrait", "icon", "order"):
        address = LOOKUPS[family] + 2 * 0x32
        assert 512 <= int.from_bytes(first[address:address + 2], "big") < 1024
    assert metadata["vrom_pages"] == 0
    assert metadata["m1_rows"] == 0
