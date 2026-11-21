"""Unit tests for imported voice sample patching (Ticket 11)."""
import hashlib
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[4]
IMPORT_SLOT = ROOT / 'tools/kof2003/import_slot'
sys.path.insert(0, str(IMPORT_SLOT))

import patch_voice_sample as P  # noqa: E402
import svc_solo_slice as S  # noqa: E402


def test_constants_and_address_boundaries():
    """Verify all addresses, offsets, sizes and descriptor layouts comply with approved specs."""
    assert P.SAMPLE_SIZE == 1792
    assert P.V_END_PAGE - P.V_START_PAGE + 1 == 7
    assert 7 * 256 == P.SAMPLE_SIZE

    # Logical V boundary: [$FFC000, $FFC700)
    assert P.V_START_PAGE * 256 == 0xFFC000
    assert (P.V_END_PAGE + 1) * 256 == 0xFFC700

    # Physical offset in 271-v2c.v2 (second 8 MiB)
    assert P.V2_TAIL_OFFSET == 0xFFC000 - 0x800000
    assert P.V2_TAIL_OFFSET == 0x7FC000

    # M1 parameters
    assert P.M1_VALIDITY_OFFSET == 0x3F04
    assert P.M1_VALIDITY_BIT == 0x20  # bit 5 for index 2
    assert P.M1_DESCRIPTOR_OFFSET == 0x441C  # Group 1, index 2
    # Descriptor: b0=0x70, start=0xFFC0 (C0 FF), end=0xFFC6 (C6 FF), b5=0xDA
    assert P.M1_DESCRIPTOR_BYTES == bytes([0x70, 0xC0, 0xFF, 0xC6, 0xFF, 0xDA])

    # 68000 parameters
    assert P.SOUND_TABLE_68K_BASE == 0x16CC2
    assert P.SOUND_INDEX_68K == 0x4D
    assert P.SOUND_CMD_68K == 0x1A02
    assert P.SOUND_WORD_STEP == 0x404D  # 0x4000 | 0x4D
    assert P.GUILE_FIGHTER_ID == 0x30
    assert P.GUILE_ACTIONS == (0x70, 0x71)


def test_extract_sample_from_svc_v1_mock():
    """Verify extraction validates length and expected SHA-256."""
    # Too short
    short_buf = b'\x00' * (P.SAMPLE_SVC_OFFSET + 10)
    with pytest.raises(ValueError, match='too short'):
        P.extract_sample_from_svc_v1(short_buf)

    # Corrupt data
    bad_buf = bytearray(P.SAMPLE_SVC_OFFSET + P.SAMPLE_SIZE)
    with pytest.raises(ValueError, match='hash mismatch'):
        P.extract_sample_from_svc_v1(bad_buf)


def test_patch_v2_tail_mock():
    """Verify sample placement in V2 tail with padding checks."""
    mock_sample = b'\x55' * P.SAMPLE_SIZE
    mock_v2 = bytearray(0x800000)
    # Set tail to expected padding (0x08)
    mock_v2[P.V2_TAIL_OFFSET:P.V2_TAIL_OFFSET + P.SAMPLE_SIZE] = bytes([P.V2_PADDING_BYTE] * P.SAMPLE_SIZE)

    # Patch
    patched = P.patch_v2_tail(mock_v2, mock_sample)
    assert patched[P.V2_TAIL_OFFSET:P.V2_TAIL_OFFSET + P.SAMPLE_SIZE] == mock_sample

    # Idempotent re-patching
    re_patched = P.patch_v2_tail(patched, mock_sample)
    assert re_patched[P.V2_TAIL_OFFSET:P.V2_TAIL_OFFSET + P.SAMPLE_SIZE] == mock_sample

    # Dirty tail (non-padding, non-sample) must raise
    dirty_v2 = bytearray(0x800000)
    dirty_v2[P.V2_TAIL_OFFSET] = 0xFF
    with pytest.raises(ValueError, match='not free padding'):
        P.patch_v2_tail(dirty_v2, mock_sample)


def test_patch_m1_program_mock():
    """Verify M1 validity bit and descriptor table entry modification."""
    mock_m1 = bytearray(0x80000)
    mock_m1[P.M1_VALIDITY_OFFSET] = 0x0F  # stock validity byte for Group 1
    mock_m1[P.M1_DESCRIPTOR_OFFSET:P.M1_DESCRIPTOR_OFFSET + 6] = bytes.fromhex('0100000000dc')

    patched = P.patch_m1_program(mock_m1)
    # Bit 5 must be enabled (0x0F | 0x20 = 0x2F)
    assert patched[P.M1_VALIDITY_OFFSET] == 0x2F
    # Descriptor at 0x441C
    assert patched[P.M1_DESCRIPTOR_OFFSET:P.M1_DESCRIPTOR_OFFSET + 6] == P.M1_DESCRIPTOR_BYTES


def test_patch_68k_sound_table_mock():
    """Verify 68000 sound table entry at index 0x4D is set to 0x1A00."""
    mock_pd = bytearray(0x900000)
    offset = P.SOUND_TABLE_68K_BASE + P.SOUND_INDEX_68K * 2
    mock_pd[offset:offset + 2] = b'\x00\x00'

    patched = P.patch_68k_sound_table(mock_pd)
    assert patched[offset:offset + 2] == (P.SOUND_CMD_68K).to_bytes(2, 'big')

    # Non-free entry must raise
    busy_pd = bytearray(mock_pd)
    busy_pd[offset:offset + 2] = b'\x12\x34'
    with pytest.raises(ValueError, match='not free'):
        P.patch_68k_sound_table(busy_pd)


def test_real_roms_extraction_and_patching_if_available():
    """End-to-end verification using local private dumps if present."""
    svc_v1_path = ROOT / 'private/work/decryption-mame/results/svc-port/269-v1.v1'
    ctrl_v2_path = ROOT / 'private/work/mvs-control-v0.1.0/roms/271-v2c.v2'
    ctrl_m1_path = ROOT / 'private/work/mvs-control-v0.1.0/roms/271-m1c.m1'

    if not svc_v1_path.exists() or not ctrl_v2_path.exists() or not ctrl_m1_path.exists():
        pytest.skip('Required source ROMs not found in private/')

    # 1. Extract sample from real SVC V1
    svc_v1 = svc_v1_path.read_bytes()
    sample = P.extract_sample_from_svc_v1(svc_v1)
    assert len(sample) == P.SAMPLE_SIZE
    assert hashlib.sha256(sample).hexdigest() == P.SAMPLE_SHA256

    # 2. Patch V2 tail
    ctrl_v2 = ctrl_v2_path.read_bytes()
    patched_v2 = P.patch_v2_tail(ctrl_v2, sample)
    assert patched_v2[P.V2_TAIL_OFFSET:P.V2_TAIL_OFFSET + P.SAMPLE_SIZE] == sample

    # 3. Patch M1
    ctrl_m1 = ctrl_m1_path.read_bytes()
    assert ctrl_m1[P.M1_VALIDITY_OFFSET] == 0x0F
    patched_m1 = P.patch_m1_program(ctrl_m1)
    assert patched_m1[P.M1_VALIDITY_OFFSET] == 0x2F
    assert patched_m1[P.M1_DESCRIPTOR_OFFSET:P.M1_DESCRIPTOR_OFFSET + 6] == P.M1_DESCRIPTOR_BYTES
