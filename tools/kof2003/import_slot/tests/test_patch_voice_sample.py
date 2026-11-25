"""Unit tests for imported voice sample patching (Tickets 11 and 12)."""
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
    # Voice 1: Standing light punch
    assert P.VOICE1_SIZE == 1792
    assert P.VOICE1_END_PAGE - P.VOICE1_START_PAGE + 1 == 7
    assert 7 * 256 == P.VOICE1_SIZE
    assert P.VOICE1_START_PAGE * 256 == 0xFFC000
    assert (P.VOICE1_END_PAGE + 1) * 256 == 0xFFC700
    assert P.VOICE1_V2_OFFSET == 0xFFC000 - 0x800000
    assert P.VOICE1_V2_OFFSET == 0x7FC000
    assert P.VOICE1_M1_VALIDITY_BIT == 0x20  # bit 5 for index 2
    assert P.VOICE1_M1_DESCRIPTOR_OFFSET == 0x441C  # Group 1, index 2
    assert P.VOICE1_M1_DESCRIPTOR_BYTES == bytes([0x70, 0xC0, 0xFF, 0xC6, 0xFF, 0xDA])
    assert P.VOICE1_SOUND_INDEX_68K == 0x4D
    assert P.VOICE1_SOUND_CMD_68K == 0x1A02
    assert P.VOICE1_SOUND_WORD_STEP == 0x404D
    assert P.VOICE1_ACTIONS == (0x70, 0x71)

    # Voice 2: Guard Cancel attack (Ticket 12)
    assert P.VOICE2_SIZE == 2048
    assert P.VOICE2_END_PAGE - P.VOICE2_START_PAGE + 1 == 8
    assert 8 * 256 == P.VOICE2_SIZE
    assert P.VOICE2_START_PAGE * 256 == 0xFFC700
    assert (P.VOICE2_END_PAGE + 1) * 256 == 0xFFCF00
    assert P.VOICE2_V2_OFFSET == 0xFFC700 - 0x800000
    assert P.VOICE2_V2_OFFSET == 0x7FC700
    assert P.VOICE2_M1_VALIDITY_BIT == 0x10  # bit 4 for index 3
    assert P.VOICE2_M1_DESCRIPTOR_OFFSET == 0x4422  # Group 1, index 3
    assert P.VOICE2_M1_DESCRIPTOR_BYTES == bytes([0x70, 0xC7, 0xFF, 0xCE, 0xFF, 0xDA])
    assert P.VOICE2_SOUND_INDEX_68K == 0x4E
    assert P.VOICE2_SOUND_CMD_68K == 0x1A03
    assert P.VOICE2_SOUND_WORD_STEP == 0x404E
    assert P.VOICE2_ACTIONS == (0x83,)

    # Ledger space accounting
    assert P.V_TAIL_TOTAL_SIZE == 16384
    assert P.V_TAIL_USED_SIZE == 1792 + 2048 == 3840
    assert P.V_TAIL_REMAINING_SIZE == 12544
    assert P.V_TAIL_TOTAL_SIZE - P.V_TAIL_USED_SIZE == P.V_TAIL_REMAINING_SIZE

    # Shared parameters
    assert P.M1_VALIDITY_OFFSET == 0x3F04
    assert P.SOUND_TABLE_68K_BASE == 0x16CC2
    assert P.GUILE_FIGHTER_ID == 0x30


def test_extract_samples_from_svc_v1_mock():
    """Verify extraction validates length and expected SHA-256 for both voices."""
    # Voice 1 mock errors
    short_buf = b'\x00' * (P.VOICE1_SVC_OFFSET + 10)
    with pytest.raises(ValueError, match='too short'):
        P.extract_sample_from_svc_v1(short_buf, P.VOICE1_SVC_OFFSET, P.VOICE1_SIZE, P.VOICE1_SHA256)

    bad_buf = bytearray(P.VOICE1_SVC_OFFSET + P.VOICE1_SIZE)
    with pytest.raises(ValueError, match='hash mismatch'):
        P.extract_sample_from_svc_v1(bad_buf, P.VOICE1_SVC_OFFSET, P.VOICE1_SIZE, P.VOICE1_SHA256)

    # Voice 2 mock errors
    short_buf2 = b'\x00' * (P.VOICE2_SVC_OFFSET + 10)
    with pytest.raises(ValueError, match='too short'):
        P.extract_sample_from_svc_v1(short_buf2, P.VOICE2_SVC_OFFSET, P.VOICE2_SIZE, P.VOICE2_SHA256)

    bad_buf2 = bytearray(P.VOICE2_SVC_OFFSET + P.VOICE2_SIZE)
    with pytest.raises(ValueError, match='hash mismatch'):
        P.extract_sample_from_svc_v1(bad_buf2, P.VOICE2_SVC_OFFSET, P.VOICE2_SIZE, P.VOICE2_SHA256)


def test_patch_v2_tail_mock():
    """Verify sample placement in V2 tail with padding checks for both voices."""
    mock_sample1 = b'\x55' * P.VOICE1_SIZE
    mock_sample2 = b'\x66' * P.VOICE2_SIZE
    mock_v2 = bytearray(0x800000)

    # Set both tail slots to expected padding (0x08)
    mock_v2[P.VOICE1_V2_OFFSET:P.VOICE1_V2_OFFSET + P.VOICE1_SIZE] = bytes([P.V2_PADDING_BYTE] * P.VOICE1_SIZE)
    mock_v2[P.VOICE2_V2_OFFSET:P.VOICE2_V2_OFFSET + P.VOICE2_SIZE] = bytes([P.V2_PADDING_BYTE] * P.VOICE2_SIZE)

    # Patch voice 1
    patched = P.patch_v2_tail(mock_v2, mock_sample1, P.VOICE1_V2_OFFSET)
    assert patched[P.VOICE1_V2_OFFSET:P.VOICE1_V2_OFFSET + P.VOICE1_SIZE] == mock_sample1

    # Patch voice 2
    patched = P.patch_v2_tail(patched, mock_sample2, P.VOICE2_V2_OFFSET)
    assert patched[P.VOICE2_V2_OFFSET:P.VOICE2_V2_OFFSET + P.VOICE2_SIZE] == mock_sample2

    # Idempotent re-patching
    re_patched = P.patch_v2_tail(patched, mock_sample1, P.VOICE1_V2_OFFSET)
    re_patched = P.patch_v2_tail(re_patched, mock_sample2, P.VOICE2_V2_OFFSET)
    assert re_patched[P.VOICE1_V2_OFFSET:P.VOICE1_V2_OFFSET + P.VOICE1_SIZE] == mock_sample1
    assert re_patched[P.VOICE2_V2_OFFSET:P.VOICE2_V2_OFFSET + P.VOICE2_SIZE] == mock_sample2

    # Dirty tail (non-padding, non-sample) must raise
    dirty_v2 = bytearray(mock_v2)
    dirty_v2[P.VOICE2_V2_OFFSET] = 0xFF
    with pytest.raises(ValueError, match='not free padding'):
        P.patch_v2_tail(dirty_v2, mock_sample2, P.VOICE2_V2_OFFSET)


def test_patch_m1_program_mock():
    """Verify M1 validity bits (bits 6, 5 and 4), descriptors at $4416, $441C and $4422, and NMI fix."""
    mock_m1 = bytearray(0x80000)
    mock_m1[P.M1_NMI_FIX_OFFSET:P.M1_NMI_FIX_OFFSET + len(P.M1_NMI_OLD_BYTES)] = P.M1_NMI_OLD_BYTES
    mock_m1[P.M1_VALIDITY_OFFSET] = 0x0F  # stock validity byte for Group 1
    mock_m1[P.VOICE3_M1_DESCRIPTOR_OFFSET:P.VOICE3_M1_DESCRIPTOR_OFFSET + 6] = bytes.fromhex('0100000000dc')
    mock_m1[P.VOICE1_M1_DESCRIPTOR_OFFSET:P.VOICE1_M1_DESCRIPTOR_OFFSET + 6] = bytes.fromhex('0100000000dc')
    mock_m1[P.VOICE2_M1_DESCRIPTOR_OFFSET:P.VOICE2_M1_DESCRIPTOR_OFFSET + 6] = bytes.fromhex('0100000000dc')

    patched = P.patch_m1_program(mock_m1)
    # Bits 6, 5 and 4 must be enabled: 0x0F | 0x40 | 0x20 | 0x10 = 0x7F
    assert patched[P.M1_VALIDITY_OFFSET] == 0x7F
    # Descriptor 3 at 0x4416
    assert patched[P.VOICE3_M1_DESCRIPTOR_OFFSET:P.VOICE3_M1_DESCRIPTOR_OFFSET + 6] == P.VOICE3_M1_DESCRIPTOR_BYTES
    # Descriptor 1 at 0x441C
    assert patched[P.VOICE1_M1_DESCRIPTOR_OFFSET:P.VOICE1_M1_DESCRIPTOR_OFFSET + 6] == P.VOICE1_M1_DESCRIPTOR_BYTES
    # Descriptor 2 at 0x4422
    assert patched[P.VOICE2_M1_DESCRIPTOR_OFFSET:P.VOICE2_M1_DESCRIPTOR_OFFSET + 6] == P.VOICE2_M1_DESCRIPTOR_BYTES
    # NMI handler argument pass-through fix
    assert patched[P.M1_NMI_FIX_OFFSET:P.M1_NMI_FIX_OFFSET + len(P.M1_NMI_NEW_BYTES)] == P.M1_NMI_NEW_BYTES


def test_patch_68k_sound_table_mock():
    """Verify 68000 sound table entries at index 0x4D, 0x4E and 0x4F are set correctly."""
    mock_pd = bytearray(0x900000)
    offset1 = P.SOUND_TABLE_68K_BASE + P.VOICE1_SOUND_INDEX_68K * 2
    offset2 = P.SOUND_TABLE_68K_BASE + P.VOICE2_SOUND_INDEX_68K * 2
    offset3 = P.SOUND_TABLE_68K_BASE + P.VOICE3_SOUND_INDEX_68K * 2
    mock_pd[offset1:offset1 + 2] = b'\x00\x00'
    mock_pd[offset2:offset2 + 2] = b'\x00\x00'
    mock_pd[offset3:offset3 + 2] = b'\x00\x00'

    patched = P.patch_68k_sound_table(mock_pd)
    assert patched[offset1:offset1 + 2] == (P.VOICE1_SOUND_CMD_68K).to_bytes(2, 'big')
    assert patched[offset2:offset2 + 2] == (P.VOICE2_SOUND_CMD_68K).to_bytes(2, 'big')
    assert patched[offset3:offset3 + 2] == (P.VOICE3_SOUND_CMD_68K).to_bytes(2, 'big')

    # Non-free entry must raise
    busy_pd = bytearray(mock_pd)
    busy_pd[offset2:offset2 + 2] = b'\x12\x34'
    with pytest.raises(ValueError, match='not free'):
        P.patch_68k_sound_table(busy_pd)


def test_real_roms_extraction_and_patching_if_available():
    """End-to-end verification using local private dumps if present."""
    svc_v1_path = ROOT / 'private/work/decryption-mame/results/svc-port/269-v1.v1'
    ctrl_v2_path = ROOT / 'private/work/mvs-control-v0.1.0/roms/271-v2c.v2'
    ctrl_m1_path = ROOT / 'private/work/mvs-control-v0.1.0/roms/271-m1c.m1'

    if not svc_v1_path.exists() or not ctrl_v2_path.exists() or not ctrl_m1_path.exists():
        pytest.skip('Required source ROMs not found in private/')

    # 1. Extract samples from real SVC V1
    svc_v1 = svc_v1_path.read_bytes()
    sample1 = P.extract_sample_from_svc_v1(svc_v1, P.VOICE1_SVC_OFFSET, P.VOICE1_SIZE, P.VOICE1_SHA256)
    sample2 = P.extract_sample_from_svc_v1(svc_v1, P.VOICE2_SVC_OFFSET, P.VOICE2_SIZE, P.VOICE2_SHA256)
    assert len(sample1) == P.VOICE1_SIZE
    assert hashlib.sha256(sample1).hexdigest() == P.VOICE1_SHA256
    assert len(sample2) == P.VOICE2_SIZE
    assert hashlib.sha256(sample2).hexdigest() == P.VOICE2_SHA256

    # 2. Patch V2 tail
    ctrl_v2 = ctrl_v2_path.read_bytes()
    patched_v2 = P.patch_v2_tail(ctrl_v2, sample1, P.VOICE1_V2_OFFSET)
    patched_v2 = P.patch_v2_tail(patched_v2, sample2, P.VOICE2_V2_OFFSET)
    assert patched_v2[P.VOICE1_V2_OFFSET:P.VOICE1_V2_OFFSET + P.VOICE1_SIZE] == sample1
    assert patched_v2[P.VOICE2_V2_OFFSET:P.VOICE2_V2_OFFSET + P.VOICE2_SIZE] == sample2

    # 3. Patch M1
    ctrl_m1 = ctrl_m1_path.read_bytes()
    assert ctrl_m1[P.M1_VALIDITY_OFFSET] == 0x0F
    patched_m1 = P.patch_m1_program(ctrl_m1)
    assert patched_m1[P.M1_VALIDITY_OFFSET] == 0x7F
    assert patched_m1[P.VOICE1_M1_DESCRIPTOR_OFFSET:P.VOICE1_M1_DESCRIPTOR_OFFSET + 6] == P.VOICE1_M1_DESCRIPTOR_BYTES
    assert patched_m1[P.VOICE2_M1_DESCRIPTOR_OFFSET:P.VOICE2_M1_DESCRIPTOR_OFFSET + 6] == P.VOICE2_M1_DESCRIPTOR_BYTES
    assert patched_m1[P.VOICE3_M1_DESCRIPTOR_OFFSET:P.VOICE3_M1_DESCRIPTOR_OFFSET + 6] == P.VOICE3_M1_DESCRIPTOR_BYTES
