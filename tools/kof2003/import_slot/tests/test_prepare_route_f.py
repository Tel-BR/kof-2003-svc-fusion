"""Public CLI tests with synthetic donor files, all generated at runtime."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

import pytest

ROOT = Path(__file__).resolve().parents[4]
CLI = ROOT / "tools/kof2003/import_slot/prepare_route_f.py"


def digest(data):
    return hashlib.sha256(data).hexdigest()


@pytest.fixture
def candidate():
    private = ROOT / "private"
    private.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="route-f-test-", dir=private) as temp:
        root = Path(temp)
        (root / "candidate" / "roms").mkdir(parents=True)
        yield root


def prepare(candidate, entries, v1, m1, *overrides):
    (candidate / "v1").write_bytes(v1)
    (candidate / "m1").write_bytes(m1)
    (candidate / "manifest.json").write_text(json.dumps(entries), encoding="utf-8")
    return subprocess.run([
        sys.executable, str(CLI),
        "--manifest", str(candidate / "manifest.json"),
        "--donor-v1", str(candidate / "v1"), "--v1-sha256", digest(v1),
        "--donor-m1", str(candidate / "m1"), "--m1-sha256", digest(m1),
        "--rom-dir", str(candidate / "candidate/roms"), *overrides,
    ], capture_output=True, text=True, timeout=15)


def sample(sample_id, offset, address, payload, **optional):
    return dict(sample_id=sample_id, slot=0x30, fighter="Synthetic", role="test voice",
                category="voice", offset=offset, length=len(payload), sha256=digest(payload),
                descriptor_address=address, **optional)


def test_preparation_writes_the_same_sorted_little_endian_pack_twice(candidate):
    first = bytes([0x17]) * 256
    second = bytes([0x9A]) * 256
    m1 = bytes(6) + struct.pack("<BHHB", 0, 1, 1, 0xD7) + struct.pack("<BHHB", 0, 2, 2, 0xDF)
    entries = [sample(4094, 512, 12, second, gain_trim_db=6.020599913279624),
               sample(1, 256, 6, first)]
    pack = candidate / "candidate/roms/route-f.bin"

    result = prepare(candidate, entries, bytes(256) + first + second, m1)
    assert result.returncode == 0, result.stderr
    initial = pack.read_bytes()
    result = prepare(candidate, entries, bytes(256) + first + second, m1)
    assert result.returncode == 0, result.stderr
    assert pack.read_bytes() == initial

    assert struct.unpack_from("<4sHHI", initial) == (b"RTF\x00", 1, 2, 52)
    assert struct.unpack_from("<HBBB3xIII", initial, 12) == (1, 0x30, 0, 0xD7, 7680, 52, 256)
    assert struct.unpack_from("<HBBB3xIII", initial, 32) == (4094, 0x30, 0, 0xDF, 30720, 308, 256)
    assert initial[52:] == first + second

@pytest.mark.parametrize(("problem", "diagnostic"), [
    ("sample", "sample 1: SHA-256 mismatch"),
    ("donor", "donor M1 SHA-256 mismatch"),
    ("descriptor", "M1 descriptor page bounds mismatch"),
    ("input", "path must resolve inside private/"),
    ("output", "path must resolve inside private/"),
    ("duplicate-field", "duplicate manifest field"),
])
def test_preparation_rejects_unverified_data_without_writing_a_pack(candidate, problem, diagnostic):
    payload = bytes([0x28]) * 256
    m1 = struct.pack("<BHHB", 0, 0, 1 if problem == "descriptor" else 0, 0xDF)
    entry = sample(1, 0, 0, payload)
    changes = {
        "donor": ("--m1-sha256", "0" * 64),
        "input": ("--donor-v1", str(CLI)),
        "output": ("--rom-dir", str(CLI.parent)),
    }
    if problem == "sample":
        entry["sha256"] = "0" * 64
    if problem == "duplicate-field":
        manifest = candidate / "duplicate.json"
        manifest.write_text(json.dumps([entry]).replace('"slot": 48', '"slot": 48, "slot": 48'))
        changes[problem] = ("--manifest", str(manifest))

    result = prepare(candidate, [entry], payload, m1, *changes.get(problem, ()))

    assert result.returncode != 0
    assert diagnostic in result.stderr
    assert not (candidate / "candidate/roms/route-f.bin").exists()


def test_a_sample_past_eight_mebibytes_is_read_from_the_second_donor_v_rom(candidate):
    # SVC maps 269-v2.v2 right after the 8 MiB 269-v1.v1, so page $8000 starts V2.
    payload = bytes([0x5C]) * 512
    v1 = bytes(0x800000)
    v2 = bytes(256) + payload
    m1 = struct.pack("<BHHB", 0, 0x8001, 0x8002, 0xDF)
    (candidate / "v2").write_bytes(v2)
    entry = sample(7, 0x800100, 0, payload)
    v2_args = ("--donor-v2", str(candidate / "v2"), "--v2-sha256", digest(v2))

    without = prepare(candidate, [entry], v1, m1)
    assert without.returncode != 0
    assert "offset must be an integer" in without.stderr

    result = prepare(candidate, [entry], v1, m1, *v2_args)
    assert result.returncode == 0, result.stderr
    pack = (candidate / "candidate/roms/route-f.bin").read_bytes()
    assert pack[32:] == payload

    short = prepare(candidate, [sample(1, 0, 0, bytes(256))], bytes(256), m1, *v2_args)
    assert short.returncode != 0
    assert "V1 must be 8 MiB" in short.stderr


def test_the_trio_manifest_names_each_slots_attack_voices_and_move_effects():
    sys.path.insert(0, str(CLI.parent))
    import prepare_route_f

    assert [prepare_route_f.trio_attack_voices(slot) for slot in (0x30, 0x31, 0x32)] == [
        (0xE007, 0xE008), (0xE009, 0xE00A), (0xE00B, 0xE00C)]
    assert prepare_route_f.trio_sfx_word(0x31, "stretch") == 0xE00D
    with pytest.raises(ValueError, match="expected one Route F stretch sfx"):
        prepare_route_f.trio_sfx_word(0x30, "stretch")


def test_the_trio_manifest_routes_each_svc_win_sound_row():
    """Basic Combat 02: every sound row of the trio's SVC win animations has one Route F sample."""
    sys.path.insert(0, str(CLI.parent))
    import prepare_route_f

    assert prepare_route_f.trio_win_sounds(0x30) == {0x9CC: 0xE019, 0x9CB: 0xE01A}
    assert prepare_route_f.trio_win_sounds(0x31) == {0xA19: 0xE01B}
    assert prepare_route_f.trio_win_sounds(0x32) == {0x980: 0xE01C, 0x999: 0xE01D, 0x99A: 0xE01E}
