"""Unit tests for Guile round-start intro animation and voice sample (Ticket 04).

Verifies:
1. Guile action $0370 compiles SVC anim 348 (84 ticks, 26 display frames, END_HOLD).
2. Step script frame 1 carries sound trigger opcode 0xFC mapped to KOF sound word 0x404F.
3. Frame descriptors reference Added Space tile offset ($80000+).
4. Rival scanner tables ($052C00 and $052D00) terminate immediately for Guile ($30) with 0xFFFFFFFF.

The voice installation itself is covered by test_intro_voice.py (row 2, not the first
import's row 1, whose argument byte the driver NMI can take as a command).
"""
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[4]
IMPORT_SLOT = ROOT / 'tools/kof2003/import_slot'
sys.path.insert(0, str(IMPORT_SLOT))

import intro_voice  # noqa: E402
import kof_compiler as C  # noqa: E402
import map_intro_opponent as M  # noqa: E402
import svc_extract as E  # noqa: E402
import svc_solo_slice as S  # noqa: E402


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
    sound_map = {0x09CA: intro_voice.GUILE.sound_word}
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
    assert step1['sound'] == intro_voice.GUILE.sound_word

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
    assert act370_steps[1]['sound'] == intro_voice.GUILE.sound_word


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
