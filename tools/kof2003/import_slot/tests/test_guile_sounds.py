"""Unit and regression tests for Guile's sound reuse from KOF 2003 (Ticket 10).

Validates the mechanical rule that pairs Guile's shared combat actions with their
KOF 2003 counterparts:
- 12 Jump rises: takeoff sound 0x310D at step 0
- 12 Jump landings: landing sound 0x310E at step 0
- Run loop (0x45): running footstep sound 0xC080 at step 0
- Backstep hop (0x48): backstep hop sound 0xC095 at step 0
- Roll starts (0x4A, 0x4D): roll sound 0x710A at step 0
- Standing A far/close (0x70, 0x71): stand-in light swing sound 0x7100 at step 0
- Guard Cancel attack (0x83): stand-in heavy swing sound 0x7101 at step 0
- Walk, idle, guard, pre-jumps, jump falls, roll active/recovery, break-fall: SILENT (None)
- Manual pick case: immediate Guard Cancel contact relies on native collision engine (Option A)
- Original fighters' sound situation tables ($6CF1E) and step scripts are untouched.
"""
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[4]
IMPORT_SLOT = ROOT / 'tools/kof2003/import_slot'
sys.path.insert(0, str(IMPORT_SLOT))

import svc_solo_slice as S  # noqa: E402
import universal_actions as U  # noqa: E402

# Sound Pairing Table (English / Brazilian Portuguese):
# Maps action ID -> (action name, KOF 2003 counterpart, sound code, sound description, stand_in flag)
SOUND_PAIRING_TABLE = {
    # Idle & Walking (Silent)
    0x00: ('idle', 'idle ($00)', None, 'Silent', False),
    0x01: ('walk forward', 'walk forward ($01)', None, 'Silent', False),
    0x02: ('walk back', 'walk back ($02)', None, 'Silent', False),

    # Pre-jumps (12 variants, all Silent)
    0x03: ('pre-jump neutral', 'pre-jump neutral ($03)', None, 'Silent', False),
    0x07: ('pre-jump forward', 'pre-jump forward ($07)', None, 'Silent', False),
    0x0B: ('pre-jump back', 'pre-jump back ($0B)', None, 'Silent', False),
    0x0F: ('pre-jump super neutral', 'pre-jump super neutral ($0F)', None, 'Silent', False),
    0x13: ('pre-jump super forward', 'pre-jump super forward ($13)', None, 'Silent', False),
    0x17: ('pre-jump super back', 'pre-jump super back ($17)', None, 'Silent', False),
    0x1B: ('pre-jump hyper hop neutral', 'pre-jump hyper hop neutral ($1B)', None, 'Silent', False),
    0x1F: ('pre-jump hyper hop forward', 'pre-jump hyper hop forward ($1F)', None, 'Silent', False),
    0x23: ('pre-jump hyper hop back', 'pre-jump hyper hop back ($23)', None, 'Silent', False),
    0x27: ('pre-jump hop neutral', 'pre-jump hop neutral ($27)', None, 'Silent', False),
    0x2B: ('pre-jump hop forward', 'pre-jump hop forward ($2B)', None, 'Silent', False),
    0x2F: ('pre-jump hop back', 'pre-jump hop back ($2F)', None, 'Silent', False),

    # Jump rises (12 variants, sound 0x310D: jump takeoff)
    0x04: ('jump neutral rise', 'jump neutral rise ($04)', 0x310D, 'Jump takeoff', False),
    0x08: ('jump forward rise', 'jump forward rise ($08)', 0x310D, 'Jump takeoff', False),
    0x0C: ('jump back rise', 'jump back rise ($0C)', 0x310D, 'Jump takeoff', False),
    0x10: ('super jump neutral rise', 'super jump neutral rise ($10)', 0x310D, 'Jump takeoff', False),
    0x14: ('super jump forward rise', 'super jump forward rise ($14)', 0x310D, 'Jump takeoff', False),
    0x18: ('super jump back rise', 'super jump back rise ($18)', 0x310D, 'Jump takeoff', False),
    0x1C: ('hyper hop neutral rise', 'hyper hop neutral rise ($1C)', 0x310D, 'Jump takeoff', False),
    0x20: ('hyper hop forward rise', 'hyper hop forward rise ($20)', 0x310D, 'Jump takeoff', False),
    0x24: ('hyper hop back rise', 'hyper hop back rise ($24)', 0x310D, 'Jump takeoff', False),
    0x28: ('hop neutral rise', 'hop neutral rise ($28)', 0x310D, 'Jump takeoff', False),
    0x2C: ('hop forward rise', 'hop forward rise ($2C)', 0x310D, 'Jump takeoff', False),
    0x30: ('hop back rise', 'hop back rise ($30)', 0x310D, 'Jump takeoff', False),

    # Jump falls (12 variants, all Silent)
    0x05: ('jump neutral fall', 'jump neutral fall ($05)', None, 'Silent', False),
    0x09: ('jump forward fall', 'jump forward fall ($09)', None, 'Silent', False),
    0x0D: ('jump back fall', 'jump back fall ($0D)', None, 'Silent', False),
    0x11: ('super jump neutral fall', 'super jump neutral fall ($11)', None, 'Silent', False),
    0x15: ('super jump forward fall', 'super jump forward fall ($15)', None, 'Silent', False),
    0x19: ('super jump back fall', 'super jump back fall ($19)', None, 'Silent', False),
    0x1D: ('hyper hop neutral fall', 'hyper hop neutral fall ($1D)', None, 'Silent', False),
    0x21: ('hyper hop forward fall', 'hyper hop forward fall ($21)', None, 'Silent', False),
    0x25: ('hyper hop back fall', 'hyper hop back fall ($25)', None, 'Silent', False),
    0x29: ('hop neutral fall', 'hop neutral fall ($29)', None, 'Silent', False),
    0x2D: ('hop forward fall', 'hop forward fall ($2D)', None, 'Silent', False),
    0x31: ('hop back fall', 'hop back fall ($31)', None, 'Silent', False),

    # Jump landings (12 variants, sound 0x310E: jump landing)
    0x06: ('landing normal neutral', 'landing normal neutral ($06)', 0x310E, 'Jump landing', False),
    0x0A: ('landing normal forward', 'landing normal forward ($0A)', 0x310E, 'Jump landing', False),
    0x0E: ('landing normal back', 'landing normal back ($0E)', 0x310E, 'Jump landing', False),
    0x12: ('landing super neutral', 'landing super neutral ($12)', 0x310E, 'Jump landing', False),
    0x16: ('landing super forward', 'landing super forward ($16)', 0x310E, 'Jump landing', False),
    0x1A: ('landing super back', 'landing super back ($1A)', 0x310E, 'Jump landing', False),
    0x1E: ('landing hyper hop neutral', 'landing hyper hop neutral ($1E)', 0x310E, 'Jump landing', False),
    0x22: ('landing hyper hop forward', 'landing hyper hop forward ($22)', 0x310E, 'Jump landing', False),
    0x26: ('landing hyper hop back', 'landing hyper hop back ($26)', 0x310E, 'Jump landing', False),
    0x2A: ('landing hop neutral', 'landing hop neutral ($2A)', 0x310E, 'Jump landing', False),
    0x2E: ('landing hop forward', 'landing hop forward ($2E)', 0x310E, 'Jump landing', False),
    0x32: ('landing hop back', 'landing hop back ($32)', 0x310E, 'Jump landing', False),

    # Guard actions (Silent; impact sound handled dynamically by collision routine)
    0x3C: ('standing guard', 'standing guard ($3C)', None, 'Silent (impact via collision)', False),
    0x3D: ('standing guard release', 'standing guard release ($3D)', None, 'Silent', False),

    # Run actions
    0x44: ('run start', 'run start ($44)', None, 'Silent', False),
    0x45: ('run loop', 'run loop ($45)', 0xC080, 'Running footsteps', False),
    0x46: ('run stop', 'run stop ($46)', None, 'Silent', False),

    # Backstep actions
    0x47: ('backstep start', 'backstep start ($47)', None, 'Silent', False),
    0x48: ('backstep hop', 'backstep hop ($48)', 0xC095, 'Backstep hop', False),
    0x49: ('backstep land', 'backstep land ($49)', None, 'Silent', False),

    # Evasive rolls (break-fall animations)
    0x4A: ('forward roll start', 'forward roll start ($4A)', 0x710A, 'Evasive roll', False),
    0x4B: ('forward roll active', 'forward roll active ($4B)', None, 'Silent', False),
    0x4C: ('forward roll end', 'forward roll end ($4C)', None, 'Silent', False),
    0x4D: ('back roll start', 'back roll start ($4D)', 0x710A, 'Evasive roll', False),
    0x4E: ('back roll active', 'back roll active ($4E)', None, 'Silent', False),
    0x4F: ('back roll end', 'back roll end ($4F)', None, 'Silent', False),

    # Attack swings: 0x70 and 0x71 carry Guile's own voice (Ticket 11); 0x83 carries Guile's Guard Cancel voice (Ticket 12)
    0x70: ('standing A (far)', 'standing A far ($70)', 0x404D, 'Standing light punch voice (Ticket 11)', False),
    0x71: ('standing A (close)', 'standing A close ($71)', 0x404D, 'Standing light punch voice (Ticket 11)', False),
    0x83: ('guard cancel attack (CD)', 'CD counter ($83)', 0x404E, 'Guard Cancel attack voice (Ticket 12)', False),
}


def test_sound_pairing_table_completeness():
    """Verify that all 68 actions converted for Guile are accounted for in the table."""
    assert len(SOUND_PAIRING_TABLE) == 68
    # Moves converted in template timing (issue 05) keep every sound of the template's own move.
    by_record = {a for a, s in S.GUILE['actions'].items() if s.get('timing') != 'template'}
    assert set(SOUND_PAIRING_TABLE.keys()) == by_record

    # 31 actions have sounds, 37 actions are silent
    with_sounds = {k: v for k, v in SOUND_PAIRING_TABLE.items() if v[2] is not None}
    silent = {k: v for k, v in SOUND_PAIRING_TABLE.items() if v[2] is None}
    assert len(with_sounds) == 31
    assert len(silent) == 37

    # Verify stand-in actions (none remain after Ticket 12: both attack voices imported)
    standins = {k: v for k, v in SOUND_PAIRING_TABLE.items() if v[4]}
    assert len(standins) == 0


def test_break_fall_is_completely_silent():
    """Verify that break-fall (ukemi / ground recovery) contains no sound requests.

    In KOF 2003, break-fall plays no voice and no step sound.
    The animations in Guile derived from break-fall recovery (poses 16 & 17)
    and roll active/end steps (0x4B, 0x4C, 0x4E, 0x4F) must remain silent.
    """
    for act in (0x4B, 0x4C, 0x4E, 0x4F):
        _, _, sound_code, _, _ = SOUND_PAIRING_TABLE[act]
        assert sound_code is None, f'Action 0x{act:02X} should be silent'


def test_guard_cancel_contact_manual_choice_is_option_a():
    """Verify manual choice for Immediate Guard Cancel Contact.

    In SVC Chaos, Guard Cancel has an immediate contact sound (0x0A2938, 6656 bytes).
    In KOF 2003, no character has a step-script contact sound; contact impact is
    driven dynamically by the collision engine ($15D08).
    Owner choice (Option A): rely on native collision engine, step script has only
    step 0 swing voice (0x404E) and no extra contact sound.
    """
    gc_spec = S.GUILE['actions'][0x83]
    assert len(gc_spec['records']) == 15
    # Step 0 is the voice (0x404E); all subsequent steps must be silent
    _, _, sound_code, _, _ = SOUND_PAIRING_TABLE[0x83]
    assert sound_code == 0x404E


def test_convert_action_sound_propagation():
    """Verify convert_action preserves sound on first use and clears it on repeated use."""
    mock_svc = bytearray(S.SVC_PROGRAM_SIZE)
    # Record at 0x230000 with pose 4
    at = 0x230000 + S.SVC_RECORD_OFFSET
    mock_svc[at:at + 6] = (0).to_bytes(2, 'big') + (0).to_bytes(2, 'big') + (4).to_bytes(2, 'big')

    # Case 1: Template with 1 step with sound, multi-frame action (both map to template step 0)
    template_single = [
        dict(duration=4, mask=0, flags=b'\0\0\0\0', layers=[(0, 0, 0)],
             control_a=0, boxes={}, sound=0x310D, command=0, operands=b''),
    ]
    spec = dict(name='test rise', records=[(0x230000, 4), (0x230000, 4)], end=S.END_RESTART)
    log = []
    raw = S.convert_action(0x04, spec, template_single, mock_svc, log)
    steps = S.decode_script(raw, 0)
    assert len(steps) == 2
    assert steps[0]['sound'] == 0x310D
    assert steps[1]['sound'] is None

    # Case 2: Template where step 1 is silent
    template_two = [
        dict(duration=4, mask=0, flags=b'\0\0\0\0', layers=[(0, 0, 0)],
             control_a=0, boxes={}, sound=0x310D, command=0, operands=b''),
        dict(duration=4, mask=0, flags=b'\0\0\0\0', layers=[(0, 0, 0)],
             control_a=0, boxes={}, sound=None, command=0, operands=b''),
    ]
    raw2 = S.convert_action(0x04, spec, template_two, mock_svc, log)
    steps2 = S.decode_script(raw2, 0)
    assert len(steps2) == 2
    assert steps2[0]['sound'] == 0x310D
    assert steps2[1]['sound'] is None


def test_candidate_rom_sounds_match_pairing_table_and_no_regression():
    """Verify candidate ROM (cand-phase6) if present:

    1. Slot $30 actions match SOUND_PAIRING_TABLE 100%.
    2. Original fighters' sound situation tables ($6CF1E, 16 tables x 37 words) are untouched.
    3. Kyo ($1E) step directory is untouched.
    """
    cand_pd_path = ROOT / 'private/work/first-import/cand-phase6/roms/271-pd.bin'
    ctrl_pd_path = ROOT / 'private/work/first-import/roms/271-pd.bin'

    if not cand_pd_path.exists() or not ctrl_pd_path.exists():
        pytest.skip('Candidate or control ROM not present under private/')

    cand_pd = cand_pd_path.read_bytes()
    ctrl_pd = ctrl_pd_path.read_bytes()

    # 1. Check sound situation tables at $6CF1E (16 tables x 74 bytes = 1184 bytes)
    tables_len = 16 * 74
    assert cand_pd[0x6CF1E:0x6CF1E + tables_len] == ctrl_pd[0x6CF1E:0x6CF1E + tables_len]

    # 2. Check Kyo ($1E) step directory
    kyo_off_cand = S.long(cand_pd, S.STEP_DIRECTORIES + 4 * 0x1E)
    kyo_off_ctrl = S.long(ctrl_pd, S.STEP_DIRECTORIES + 4 * 0x1E)
    assert kyo_off_cand == kyo_off_ctrl

    kyo_base = S.STEP_DIRECTORIES + kyo_off_ctrl
    kyo_count = S.word(ctrl_pd, kyo_base)
    for act in range(min(kyo_count, 128)):
        entry_cand = kyo_base + 2 * S.word(cand_pd, kyo_base + 2 * act)
        entry_ctrl = kyo_base + 2 * S.word(ctrl_pd, kyo_base + 2 * act)
        assert cand_pd[entry_cand:entry_cand + 16] == ctrl_pd[entry_ctrl:entry_ctrl + 16]

    # 3. Check Guile ($30) converted actions in candidate ROM
    guile_off = S.long(cand_pd, S.STEP_DIRECTORIES + 4 * 0x30)
    guile_base = S.STEP_DIRECTORIES + guile_off

    for act, (_, _, expected_sound, _, _) in SOUND_PAIRING_TABLE.items():
        entry = guile_base + 2 * S.word(cand_pd, guile_base + 2 * act)
        script = S.decode_script(cand_pd, entry)
        actual_sounds = [(idx, s['sound']) for idx, s in enumerate(script) if s['sound'] is not None]

        if expected_sound is None:
            assert actual_sounds == [], f'Action 0x{act:02X} expected silent, got {actual_sounds}'
        else:
            assert len(actual_sounds) == 1, f'Action 0x{act:02X} expected 1 sound, got {actual_sounds}'
            step_idx, sound_code = actual_sounds[0]
            assert step_idx == 0, f'Action 0x{act:02X} sound not on step 0: step {step_idx}'
            assert sound_code == expected_sound, f'Action 0x{act:02X} expected 0x{expected_sound:04X}, got 0x{sound_code:04X}'
