"""Unit tests for Dhalsim round-start intro animation (Ticket 05, animation half).

The intro voice is deferred to ticket 10: the 71-page sample (row 0x0A18) does not
fit any contiguous safe VROM run (largest 58 pages). Until the owner chooses a
placement route, the compiled intro step script must be silent.

Verifies:
1. Dhalsim action $0370 compiles SVC anim 348 (130 ticks, 28 display frames, END_HOLD).
2. No step of the compiled intro carries a sound trigger (voice deferred to ticket 10).
3. Rival scanner tables ($052C00 and $052D00) terminate immediately for Dhalsim ($31)
   with 0xFFFFFFFF, leaving other rows untouched.
4. Frame relocation can give ID $31 its own bank (imported_id parameter).
5. install_fighter_slice places frames and steps in free Added Space for $31 without
   colliding with existing data, and is byte-identical when repeated.
6. The shared sound whitelist policy: a provided sound_map silences unmapped SVC ids
   (or falls back to the override), so no raw id leaks into the KOF sound word space.
"""
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[4]
IMPORT_SLOT = ROOT / 'tools/kof2003/import_slot'
sys.path.insert(0, str(IMPORT_SLOT))

import kof_compiler as C  # noqa: E402
import map_intro_opponent as M  # noqa: E402
import svc_extract as E  # noqa: E402
import svc_solo_slice as S  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE, PUSHBOX_SET  # noqa: E402

SVC_PROGRAM = ROOT / 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'


def _dhalsim():
    if not SVC_PROGRAM.exists():
        pytest.skip('SVC decrypted binary not found in private/')
    return E.extract_fighter(E.load_svc_rom(SVC_PROGRAM), 20)


def test_dhalsim_intro_anim_structure_from_donor():
    """Authentic SVC anim 348 structure, read from the donor (independent truth)."""
    dhalsim = _dhalsim()
    assert 348 in dhalsim.animations
    anim = dhalsim.animations[348]

    # 28 display frames + leading OP_SOUND (0xFC) + trailing OP_HOLD (0xFE) = 30 steps.
    assert len(anim.steps) == 30
    assert anim.frames_count == 28
    assert anim.is_hold is True
    assert sum(s.duration_frames for s in anim.steps if s.is_frame) == 130

    snd_steps = [s for s in anim.steps if not s.is_frame and s.opcode == E.OP_SOUND]
    assert len(snd_steps) == 1
    assert snd_steps[0].sound_id == 0x0A18
    # The sound opcode precedes the first display frame: a future voice (ticket 10)
    # would fire on frame 0, unlike Guile's frame 1.
    assert anim.steps[0] is snd_steps[0]
    assert anim.steps[-1].opcode == 0xFE

    frames = [s for s in anim.steps if s.is_frame]
    assert frames[0].duration_frames == 5
    assert frames[-1].duration_frames == 11


def test_dhalsim_intro_compiles_silent():
    """State $0C0 dispatches action $0370 (anim 348) with NO sound trigger.

    The voice is deferred to ticket 10; the raw SVC sound id 0x0A18 must not leak
    into the KOF sound word space.
    """
    dhalsim = _dhalsim()

    state_matrix = C.build_universal_state_matrix()
    assert 0x0370 in state_matrix[0x0C0].actions
    assert 348 in state_matrix[0x0C0].svc_anim_ids

    compiled = C.compile_fighter_universal_states(dhalsim)
    assert compiled.state_coverage[0x0C0] is True
    assert 0x0370 in compiled.actions

    steps = S.decode_script(compiled.actions[0x0370], 0)
    assert len(steps) == 28
    assert steps[0]['duration'] == 5
    assert steps[-1]['duration'] == 11
    assert steps[-1]['control_a'] & S.END_HOLD
    assert all(s['control_b'] & 0x80 == 0 for s in steps)
    assert all(s['sound'] is None for s in steps)


def test_dhalsim_intro_rival_tables():
    """Rival scanner rows for $31 dispatch to generic action $0370; others untouched."""
    mock_pd = bytearray(0x900000)
    table_p1, table_p2 = 0x052C00, 0x052D00
    mock_pd[table_p1:table_p1 + 0x40 * 4] = b'\x11' * (0x40 * 4)
    mock_pd[table_p2:table_p2 + 0x40 * 4] = b'\x22' * (0x40 * 4)

    patched = M.map_generic_rival_tables(mock_pd, fighter_id=0x31)

    assert patched[table_p1 + 0x31 * 4:table_p1 + 0x31 * 4 + 4] == b'\xff\xff\xff\xff'
    assert patched[table_p2 + 0x31 * 4:table_p2 + 0x31 * 4 + 4] == b'\xff\xff\xff\xff'
    # Guile's row ($30) and every other row stay untouched.
    assert patched[table_p1 + 0x30 * 4:table_p1 + 0x30 * 4 + 4] == b'\x11\x11\x11\x11'
    assert patched[table_p2 + 0x30 * 4:table_p2 + 0x30 * 4 + 4] == b'\x22\x22\x22\x22'
    assert patched[table_p1:table_p1 + 4] == b'\x11\x11\x11\x11'


def test_relocate_frames_gives_dhalsim_own_bank():
    """place_frames can tag ID $31 with its own bank, leaving $30 on the frame bank."""
    import relocate_frames as R
    from test_relocate_frames import invented_program, MOVED

    data = invented_program()
    # Slot $31 points to source fighter 5's directory, as wire_slot_lookups would set.
    data[R.BANK + 0x31 * 4:R.BANK + 0x31 * 4 + 4] = (0x10000).to_bytes(4, 'big')

    count, out = R.place_frames(data, 5, 0x700000, imported_id=0x31)

    assert count == 1
    assert out[0x700000:0x700010] == MOVED
    banks = [int.from_bytes(out[R.TABLE + 4 * i:R.TABLE + 4 * i + 4], 'big') for i in range(64)]
    assert banks[0x31] == 0x700000 - 0x100000
    assert banks[0x30] == R.FRAME_BANK_VALUE
    assert all(bank == R.FRAME_BANK_VALUE for i, bank in enumerate(banks) if i != 0x31)
    assert out[R.BANK_ROUTINE:R.BANK_ROUTINE + len(R.ROUTINES)] == R.ROUTINES


def _mock_program():
    """Free-space program with a $31 own bank, palette indices and dummy rival rows."""
    prom = bytearray(b'\xff' * 0x900000)
    prom[S.BANK_TABLE + 4 * 0x31:S.BANK_TABLE + 4 * 0x31 + 4] = (0x600000).to_bytes(4, 'big')
    prom[S.BANK_TABLE + 4 * 0x30:S.BANK_TABLE + 4 * 0x30 + 4] = (0x100000).to_bytes(4, 'big')
    for table in S.PALETTE_TABLES:
        prom[table + 2 * 0x31:table + 2 * 0x31 + 2] = b'\x00\x00'
    prom[0x52C00:0x52C00 + 0x100] = b'\x11' * 0x100
    prom[0x52D00:0x52D00 + 0x100] = b'\x22' * 0x100
    return prom


def test_dhalsim_install_slice_free_space_and_idempotence():
    """Frames and steps for $31 land in free Added Space; repeats are byte-identical."""
    _dhalsim()  # skip when the donor is absent
    svc_raw = SVC_PROGRAM.read_bytes()

    prom = _mock_program()
    prom[0x710000:0x711000] = b'\x00' * 0x1000  # occupied run the installer must skip
    before = bytes(prom)  # install_fighter_slice mutates in place; keep the pre-state
    result, log, compiled = C.install_fighter_slice(prom, svc_raw, table_id=20, fighter_id=0x31,
                                                   pushbox_set=PUSHBOX_SET, ground_motion=GROUND_REFERENCE.motion)

    # Frames occupy the fighter's own bank window, not the shared frame bank.
    assert result[0x700000:0x700100] != b'\xff' * 0x100
    assert result[0x200000:0x300000] == before[0x200000:0x300000]

    # Steps sit in space that was free before the install, past the obstruction.
    relative = int.from_bytes(result[S.STEP_DIRECTORIES + 4 * 0x31:S.STEP_DIRECTORIES + 4 * 0x31 + 4], 'big')
    step_at = S.STEP_DIRECTORIES + relative
    assert step_at % 2 == 0
    assert before[step_at:step_at + len(compiled.script_blob)] == b'\xff' * len(compiled.script_blob)
    assert result[step_at:step_at + len(compiled.script_blob)] == compiled.script_blob
    assert result[0x710000:0x711000] == b'\x00' * 0x1000

    # Rival rows: $31 generic, $30 and neighbours untouched.
    assert result[0x52C00 + 0x31 * 4:0x52C00 + 0x31 * 4 + 4] == b'\xff\xff\xff\xff'
    assert result[0x52D00 + 0x31 * 4:0x52D00 + 0x31 * 4 + 4] == b'\xff\xff\xff\xff'
    assert result[0x52C00 + 0x30 * 4:0x52C00 + 0x30 * 4 + 4] == b'\x11\x11\x11\x11'
    assert result[0x52D00 + 0x30 * 4:0x52D00 + 0x30 * 4 + 4] == b'\x22\x22\x22\x22'
    # $30 keeps its frame-bank value and step pointer.
    assert result[S.BANK_TABLE + 4 * 0x30:S.BANK_TABLE + 4 * 0x30 + 4] == (0x100000).to_bytes(4, 'big')
    assert result[S.STEP_DIRECTORIES + 4 * 0x30:S.STEP_DIRECTORIES + 4 * 0x30 + 4] == b'\xff\xff\xff\xff'

    # A fresh identical input produces a byte-identical image (deterministic install).
    prom2 = _mock_program()
    prom2[0x710000:0x711000] = b'\x00' * 0x1000
    result2, _, _ = C.install_fighter_slice(prom2, svc_raw, table_id=20, fighter_id=0x31, pushbox_set=PUSHBOX_SET, ground_motion=GROUND_REFERENCE.motion)
    assert bytes(result2) == bytes(result)


def test_sound_whitelist_policy():
    """Pin the contract Dhalsim's silent intro relies on, across all sound_map callers.

    Uses Guile's anim 348 (sound id 0x09CA before frame 1) as a real donor fixture:
    empty whitelist -> silent; populated -> mapped word; unmapped + override -> override.
    """
    if not SVC_PROGRAM.exists():
        pytest.skip('SVC decrypted binary not found in private/')
    guile = E.extract_fighter(E.load_svc_rom(SVC_PROGRAM), 19)
    anim = guile.animations[348]

    silent = C.compile_animation_to_step_script(anim, guile, action_id=0x0370, sound_map={})
    assert all(s['sound'] is None for s in S.decode_script(silent, 0))

    mapped = C.compile_animation_to_step_script(
        anim, guile, action_id=0x0370, sound_map={0x09CA: 0x404F})
    assert S.decode_script(mapped, 0)[1]['sound'] == 0x404F

    overridden = C.compile_animation_to_step_script(
        anim, guile, action_id=0x0370, sound_map={}, sound_override=0x404D)
    steps = S.decode_script(overridden, 0)
    assert steps[0]['sound'] == 0x404D
    assert all(s['sound'] in (None, 0x404D) for s in steps)
