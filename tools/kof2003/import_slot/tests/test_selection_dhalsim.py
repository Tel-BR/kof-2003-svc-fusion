"""Dhalsim's public asset seam, exercised against owner-supplied donor ROMs."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import tempfile

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import selection_dhalsim as fighter
from svc_extract import load_svc_rom

ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / "private/work/decryption-mame/results"


@pytest.fixture(scope="module")
def donor():
    program = SOURCE / "svc-program-mame/maincpu.bin"
    graphics = SOURCE / "svc-assets-mame/sprites.bin"
    if not program.exists() or not graphics.exists():
        pytest.skip("Owner-supplied decrypted SVC program and graphics required")
    return load_svc_rom(program), graphics.read_bytes()


def test_real_idle_head_fills_bordered_grid_cell(donor):
    assets = fighter.build_assets(*donor)
    image = assets["grid"]
    assert image.size == (24, 16)
    assert all(image.getpixel((x, y)) == 15
               for y in range(16) for x in range(24)
               if x in (0, 23) or y in (0, 15))
    # Independent raw idle-frame crop has visible forehead, eyes and skin tones.
    assert len(set(image.crop((1, 1, 23, 15)).tobytes())) >= 6
    assert assets["palettes"]["grid"] == donor[0][0x578538:0x578558]


def test_team_icon_is_dhalsim_not_the_chunli_icon_mislabelled_in_spec(donor):
    assets = fighter.build_assets(*donor)
    assert assets["icon"].size == (32, 32)
    assert hashlib.sha256(assets["palettes"]["icon"]).hexdigest() == hashlib.sha256(
        donor[0][0x5AFDB8:0x5AFDD8]
    ).hexdigest()
    # The owner identified Dhalsim's red forehead markings, not Sagat's eyepatch.
    assert hashlib.sha256(assets["icon"].tobytes()).hexdigest() == (
        "111b89ee2b936408ebfa2307217adfd5c092fc047d4645b339a23db42754a68d"
    )


def test_held_victory_layers_preserve_the_seven_pixel_remainder(donor):
    assets = fighter.build_assets(*donor)
    assert [image.size for image in assets["portrait_layers"]] == [(112, 128)] * 2
    assert [image.size for image in assets["order_layers"]] == [(32, 112)] * 2
    # Screenshot-inspected source extraction: common origin x=48, L2 x=55.
    assert not any(assets["portrait_layers"][1].crop((0, 0, 7, 128)).tobytes())
    assert [hashlib.sha256(image.tobytes()).hexdigest()
            for image in assets["portrait_layers"]] == [
        "a3c18281e98c9ec431ae325354edd1ec90a2eefd7ff0a71f973c58ddbae74934",
        "f0630e3273ec611e43e55b23f09123411721783411e119515742ad978f4483d5",
    ]
    assert assets["palettes"]["portrait"] == (
        donor[0][0x5AA338:0x5AA358], donor[0][0x5AA358:0x5AA378]
    )


def test_asset_extraction_is_byte_identical_on_repetition(donor):
    first = fighter.build_assets(*donor)
    second = fighter.build_assets(*donor)
    for key in ("grid", "icon"):
        assert first[key].tobytes() == second[key].tobytes()
    for key in ("portrait_layers", "order_layers"):
        assert tuple(image.tobytes() for image in first[key]) == tuple(
            image.tobytes() for image in second[key]
        )
    assert first["palettes"] == second["palettes"]


def test_cli_id_0x31_installs_real_rom_assets_idempotently(donor):
    program = SOURCE / "kof2003-port/271-pd.bin"
    graphics = SOURCE / "kof2003-mame/sprites.bin"
    if not program.exists() or not graphics.exists():
        pytest.skip("Owner-supplied KOF program and graphics required")
    work = ROOT / "private/work/special-ops-selection/dhalsim"
    work.mkdir(parents=True, exist_ok=True)
    environment = {**os.environ, "PYTHONPATH": str(ROOT / "tools/kof2003")}
    with tempfile.TemporaryDirectory(prefix="cli-test-", dir=work) as temporary:
        destination = Path(temporary).resolve()
        assert destination.is_relative_to((ROOT / "private").resolve())
        command = [
            sys.executable, "-m", "import_slot.selection_install", "--id", "0x31",
            "--svc-program", str(SOURCE / "svc-program-mame/maincpu.bin"),
            "--svc-graphics", str(SOURCE / "svc-assets-mame/sprites.bin"),
            "--kof-graphics", str(graphics),
        ]
        first = destination / "first"
        result = subprocess.run(command + ["--program", str(program), "--output", str(first)],
                                env=environment, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        metadata = json.loads((first / "metadata.json").read_text())
        assert metadata["slot_id"] == 0x31
        assert metadata["name"] == "DHALSIM"
        installed = (first / "program.bin").read_bytes()
        # Stage palette 151 must point to the owner-confirmed real Dhalsim palette.
        index = int.from_bytes(installed[0x60F18:0x60F1A], "big")
        assert hashlib.sha256(installed[0x100000 + index * 32:0x100020 + index * 32]).hexdigest() == hashlib.sha256(
            donor[0][0x5AFDB8:0x5AFDD8]
        ).hexdigest()
        second = destination / "second"
        result = subprocess.run(command + ["--program", str(first / "program.bin"),
                                          "--added-graphics", str(first / "added-sprites.bin"),
                                          "--output", str(second)],
                                env=environment, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        for filename in ("program.bin", "added-sprites.bin", "metadata.json"):
            assert hashlib.sha256((first / filename).read_bytes()).hexdigest() == hashlib.sha256(
                (second / filename).read_bytes()
            ).hexdigest()
