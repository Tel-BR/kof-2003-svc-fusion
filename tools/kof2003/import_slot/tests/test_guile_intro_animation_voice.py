"""Unit tests for Guile round-start intro animation and voice sample (Ticket 04).

Verifies:
1. Guile action $0370 compiles SVC anim 348 (84 ticks, 26 display frames, END_HOLD).
2. Step script frame 1 carries sound trigger opcode 0xFC mapped to KOF sound word 0x404F.
3. Frame descriptors reference Added Space tile offset ($80000+).
4. Rival scanner tables ($052C00 and $052D00) terminate immediately for Guile ($30) with 0xFFFFFFFF.
5. Voice 3 (round-start intro voice) adheres to Route B Safe VROM page ledger (Run 61, 29 pages, 7,424 bytes).
6. M1 descriptor at $4416 and validity bit 6 ($40) at $3F04.
7. 68000 sound table at $16CC2 entry 0x4F mapped to command 0x1A01.
"""
import hashlib
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[4]
IMPORT_SLOT = ROOT / 'tools/kof2003/import_slot'
sys.path.insert(0, str(IMPORT_SLOT))

import kof_compiler as C  # noqa: E402
import map_intro_opponent as M  # noqa: E402
import patch_voice_sample as P  # noqa: E402
import svc_extract as E  # noqa: E402
import svc_solo_slice as S  # noqa: E402


def test_guile_intro_constants_and_ledger():
    """Verify Voice 3 constants adhere to Route B safe runs."""
    assert P.VOICE3_SIZE == 7424
    assert P.VOICE3_START_PAGE == 0xCDAA
    assert P.VOICE3_END_PAGE == 0xCDC6
    assert P.VOICE3_END_PAGE - P.VOICE3_START_PAGE + 1 == 29
    assert 29 * 256 == P.VOICE3_SIZE
    assert P.VOICE3_START_PAGE * 256 == 0xCDAA00
    assert (P.VOICE3_END_PAGE + 1) * 256 == 0xCDC700
    assert P.VOICE3_V2_OFFSET == 0xCDAA00 - 0x800000
    assert P.VOICE3_V2_OFFSET == 0x4DAA00

    # M1 and 68K mapping
    assert P.VOICE3_M1_VALIDITY_BIT == 0x40  # bit 6 for Group 1, index 1
    assert P.VOICE3_M1_DESCRIPTOR_OFFSET == 0x4416  # Group 1, index 1
    assert P.VOICE3_M1_DESCRIPTOR_BYTES == bytes([0x70, 0xAA, 0xCD, 0xC6, 0xCD, 0xDA])
    assert P.VOICE3_SOUND_INDEX_68K == 0x4F
    assert P.VOICE3_SOUND_CMD_68K == 0x1A01
    assert P.VOICE3_SOUND_WORD_STEP == 0x404F

    # Route B Ledger accounting
    assert P.ROUTE_B_SAFE_PAGES == 269
    assert P.ROUTE_B_TRIO_BUDGET_PAGES == 131
    assert P.ROUTE_B_RUN61_PAGES == 29
    assert P.ROUTE_B_RUN61_START == 0xCDAA00
    assert P.ROUTE_B_RUN61_END == 0xCDC700


def test_universal_state_intro_action_and_sound_trigger():
    """Verify Guile universal state 0x0C0 maps to action 0x370 and anim 348 with sound trigger."""
    svc_rom_path = ROOT / 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'
    if not svc_rom_path.exists():
        pytest.skip('SVC decrypted binary not found in private/')

    svc_rom = E.load_svc_rom(svc_rom_path)
    guile = E.extract_fighter(svc_rom, 19)

    assert 348 in guile.animations
    guile_anim = guile.animations[348]

    # Verify anim 348 structure
    # 26 display frames, 1 sound opcode (0xFC), 1 OP_HOLD (0xFE) -> total 28 steps
    assert len(guile_anim.steps) == 28
    assert guile_anim.frames_count == 26
    assert guile_anim.is_hold is True
    total_ticks = sum(s.duration_frames for s in guile_anim.steps if s.is_frame)
    assert total_ticks == 84

    # Check sound opcode step
    snd_steps = [s for s in guile_anim.steps if not s.is_frame and s.opcode == E.OP_SOUND]
    assert len(snd_steps) == 1
    assert snd_steps[0].sound_id == 0x09CA

    # Compile with sound mapping {0x09CA: 0x404F}
    sound_map = {0x09CA: P.VOICE3_SOUND_WORD_STEP}
    script_bytes = C.compile_animation_to_step_script(guile_anim, guile, action_id=0x0370, sound_map=sound_map)

    # Decode compiled step script
    assert len(script_bytes) > 0
    # First step (frame 0) has duration 7 ticks
    step0 = S.decode_step(script_bytes, 0)
    assert step0['duration'] == 7

    # Second step (frame 1) has duration 3 ticks and sound word 0x404F
    step1 = S.decode_step(script_bytes, step0['end'])
    assert step1['duration'] == 3
    assert step1['control_b'] & 0x80 != 0
    assert step1['sound'] == P.VOICE3_SOUND_WORD_STEP

    # Universal state matrix mapping for Guile (table_id 19)
    state_matrix = C.build_universal_state_matrix()
    assert 0x0370 in state_matrix[0x0C0].actions
    assert 348 in state_matrix[0x0C0].svc_anim_ids

    compiled = C.compile_fighter_universal_states(guile)
    assert compiled.state_coverage[0x0C0] is True
    assert 0x0370 in compiled.actions

    # Check compiled action 0x370 has step 1 with sound 0x404F
    act370_steps = S.decode_script(compiled.actions[0x0370], 0)
    assert len(act370_steps) == 26
    assert act370_steps[0]['duration'] == 7
    assert act370_steps[1]['duration'] == 3
    assert act370_steps[1]['control_b'] & 0x80 != 0
    assert act370_steps[1]['sound'] == P.VOICE3_SOUND_WORD_STEP


def test_rival_scanner_generic_tables():
    """Verify Guile entry in rival scanner tables ($052C00 and $052D00) is 0xFFFFFFFF."""
    mock_pd = bytearray(0x900000)
    table_p1 = 0x052C00
    table_p2 = 0x052D00

    # Fill tables with dummy data
    mock_pd[table_p1:table_p1 + 0x40 * 4] = b'\x11' * (0x40 * 4)
    mock_pd[table_p2:table_p2 + 0x40 * 4] = b'\x22' * (0x40 * 4)

    patched = M.map_generic_rival_tables(mock_pd, fighter_id=0x30)

    # Check Guile ($30) row in both tables
    row_p1 = patched[table_p1 + 0x30 * 4:table_p1 + 0x30 * 4 + 4]
    row_p2 = patched[table_p2 + 0x30 * 4:table_p2 + 0x30 * 4 + 4]
    assert row_p1 == b'\xff\xff\xff\xff'
    assert row_p2 == b'\xff\xff\xff\xff'

    # Check other rows were untouched
    assert patched[table_p1:table_p1 + 4] == b'\x11\x11\x11\x11'
    assert patched[table_p2:table_p2 + 4] == b'\x22\x22\x22\x22'


def test_voice3_patching_mocks():
    """Verify Voice 3 patching for V2 safe pages, M1 descriptor/bit, and 68K sound table."""
    # 1. V2 sample placement in Route B safe pages
    mock_v2 = bytearray(0x800000)
    mock_sample = b'\x77' * P.VOICE3_SIZE
    patched_v2 = P.patch_v2_sample(mock_v2, mock_sample, P.VOICE3_V2_OFFSET)
    assert patched_v2[P.VOICE3_V2_OFFSET:P.VOICE3_V2_OFFSET + P.VOICE3_SIZE] == mock_sample

    # 2. M1 descriptor and validity bit 6
    mock_m1 = bytearray(0x80000)
    mock_m1[P.M1_NMI_FIX_OFFSET:P.M1_NMI_FIX_OFFSET + len(P.M1_NMI_OLD_BYTES)] = P.M1_NMI_OLD_BYTES
    mock_m1[P.M1_VALIDITY_OFFSET] = 0x0F
    patched_m1 = P.patch_m1_program(mock_m1)
    assert patched_m1[P.M1_VALIDITY_OFFSET] & P.VOICE3_M1_VALIDITY_BIT == P.VOICE3_M1_VALIDITY_BIT
    assert (
        patched_m1[P.VOICE3_M1_DESCRIPTOR_OFFSET:P.VOICE3_M1_DESCRIPTOR_OFFSET + 6]
        == P.VOICE3_M1_DESCRIPTOR_BYTES
    )

    # 3. 68K sound table mapping
    mock_pd = bytearray(0x900000)
    offset = P.SOUND_TABLE_68K_BASE + P.VOICE3_SOUND_INDEX_68K * 2
    mock_pd[offset:offset + 2] = b'\x00\x00'
    patched_pd = P.patch_68k_sound_table(mock_pd)
    assert patched_pd[offset:offset + 2] == (P.VOICE3_SOUND_CMD_68K).to_bytes(2, 'big')


def test_real_voice3_extraction_if_available():
    """Verify extracting Voice 3 sample from real SVC V1 dump if present."""
    svc_v1_path = ROOT / 'private/work/decryption-mame/results/svc-port/269-v1.v1'
    if not svc_v1_path.exists():
        pytest.skip('SVC V1 ROM not found in private/')

    svc_v1 = svc_v1_path.read_bytes()
    sample3 = P.extract_sample_from_svc_v1(
        svc_v1, P.VOICE3_SVC_OFFSET, P.VOICE3_SIZE, P.VOICE3_SHA256
    )
    assert len(sample3) == P.VOICE3_SIZE
    assert hashlib.sha256(sample3).hexdigest() == P.VOICE3_SHA256
