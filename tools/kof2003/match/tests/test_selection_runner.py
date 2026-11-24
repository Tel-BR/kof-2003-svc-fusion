import struct
import tempfile
from pathlib import Path
import pytest

from match.input_script import parse
from match.selection_runner import (
    DEFAULT_TRIO_SCRIPT,
    PROOF_SHOTS,
    generate_mame_lua_script,
    verify_proof_png,
    verify_all_proofs,
)


def test_default_trio_script_parses():
    script = parse(DEFAULT_TRIO_SCRIPT)
    transitions = script.transitions()
    frames = [f for f, b in transitions]

    # Verify key milestones in selection script
    assert 1200 in frames  # Coin inserted
    assert 2400 in frames  # Start pressed
    assert 3400 in frames  # Down navigation begins
    assert 3800 in frames  # First pick confirmed (Guile / Chun-Li)
    assert 4050 in frames  # Second pick confirmed (Dhalsim)
    assert 4300 in frames  # Third pick confirmed (Chun-Li / Guile)
    assert 4700 in frames  # Advance to Order Select


def test_proof_shots_contains_canonical_three():
    shots = set(PROOF_SHOTS.values())
    expected = {
        "grid-overview.png",
        "character-select-trio.png",
        "order-select-trio.png",
    }
    assert shots == expected


def test_generate_mame_lua_script(tmp_path):
    lua_path = generate_mame_lua_script(tmp_path)
    assert lua_path.is_file()
    lua_text = lua_path.read_text(encoding="utf-8")
    assert "selection_capture" in lua_text
    assert "register_frame_done" in lua_text
    assert (tmp_path / "transitions.tsv").is_file()
    assert (tmp_path / "shots.tsv").is_file()


def _make_dummy_png(width=304, height=224, payload_size=60_000):
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr_len = struct.pack(">I", 13)
    ihdr_tag = b"IHDR"
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    ihdr_crc = b"\x00\x00\x00\x00"
    payload = b"\x00" * payload_size
    return sig + ihdr_len + ihdr_tag + ihdr_data + ihdr_crc + payload


def test_verify_proof_png(tmp_path):
    valid_png = tmp_path / "valid.png"
    valid_png.write_bytes(_make_dummy_png(width=304, height=224))
    res = verify_proof_png(valid_png)
    assert res["verified"] is True
    assert res["width"] == 304
    assert res["height"] == 224

    # Test size check
    small_png = tmp_path / "small.png"
    small_png.write_bytes(_make_dummy_png(payload_size=100))
    with pytest.raises(ValueError, match="too small"):
        verify_proof_png(small_png)

    # Test bad header
    bad_header = tmp_path / "bad.png"
    bad_header.write_bytes(b"NOT_A_PNG" + b"\x00" * 60_000)
    with pytest.raises(ValueError, match="signature"):
        verify_proof_png(bad_header)


def test_verify_all_proofs(tmp_path):
    for filename in PROOF_SHOTS.values():
        (tmp_path / filename).write_bytes(_make_dummy_png())

    res = verify_all_proofs(tmp_path)
    assert len(res) == 3
    for name in PROOF_SHOTS.values():
        assert res[name]["verified"] is True
