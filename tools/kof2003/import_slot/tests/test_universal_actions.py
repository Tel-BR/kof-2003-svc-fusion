"""Unit tests for universal combat actions (issue 04, phase 5).

Covers 100% of the universal actions conversions:
- Run and Backstep (Wayfinder 09)
- Four Jumps: Normal Jump, Super Jump, Hop, Hyper Hop (Wayfinder 10)
- Evasive Rolls and Guard Cancel Roll (ADR 0002 & Wayfinder 17)
- Guard Cancel Attack (CD counter) (Wayfinder 11)
- Sprite flip flag (0x8000) mapping in convert_action
- Integration into GUILE['actions'] and install_slice
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
IMPORT_SLOT = ROOT / 'tools/kof2003/import_slot'
sys.path.insert(0, str(IMPORT_SLOT))

import universal_actions as U  # noqa: E402
import svc_solo_slice as S  # noqa: E402

MOCK_TEMPLATE_STEP = dict(
    duration=7, mask=0x06, flags=bytes.fromhex('00030000'),
    layers=[(0x8005, -21, 56)], control_a=0x00,
    boxes={1: bytes.fromhex('01ff00100810')},
    sound=0x1234, command=0x02, operands=b'',
)


def test_universal_actions_total_count():
    actions = U.build_universal_actions()
    # 3 run + 3 backstep + 48 jumps + 6 rolls + 1 GC attack = 61 actions
    assert len(actions) == 61
    assert set(U.RUN_ACTIONS) == {0x44, 0x45, 0x46}
    assert set(U.BACKSTEP_ACTIONS) == {0x47, 0x48, 0x49}
    assert set(U.ROLL_ACTIONS) == {0x4A, 0x4B, 0x4C, 0x4D, 0x4E, 0x4F}
    assert U.GUARD_CANCEL_ATTACK == 0x83
    assert len(U.JUMP_ACTIONS) == 48


def test_run_actions_candidate_a():
    actions = U.build_universal_actions()
    # Run start (0x44): 1 step, duration 3, END_HOLD
    start = actions[U.RUN_START]
    assert len(start['records']) == 1
    assert start['records'][0] == (0x230F36, 3)
    assert start['end'] == U.END_HOLD

    # Run loop (0x45): Candidate A per Wayfinder 09: 6 poses of 4 frames = 24 frames, END_RESTART
    loop = actions[U.RUN_LOOP]
    assert len(loop['records']) == 6
    assert [dur for _, dur in loop['records']] == [4, 4, 4, 4, 4, 4]
    assert sum(dur for _, dur in loop['records']) == 24
    assert loop['records'][0][0] == 0x230F3C
    assert loop['records'][-1][0] == 0x230F5A
    assert loop['end'] == U.END_RESTART

    # Run stop (0x46): 1 step, duration 3, END_HOLD
    stop = actions[U.RUN_STOP]
    assert len(stop['records']) == 1
    assert stop['records'][0] == (0x230F5A, 3)
    assert stop['end'] == U.END_HOLD


def test_backstep_actions_retiming():
    actions = U.build_universal_actions()
    # Backstep start (0x47): 1 step, duration 2, END_HOLD
    start = actions[U.BACKSTEP_START]
    assert len(start['records']) == 1
    assert start['records'][0] == (0x230F60, 2)
    assert start['end'] == U.END_HOLD

    # Backstep hop (0x48): 5 air poses, durations [3, 2, 4, 9, 2] = 20 frames, END_HOLD
    hop = actions[U.BACKSTEP_HOP]
    assert len(hop['records']) == 5
    assert [dur for _, dur in hop['records']] == [3, 2, 4, 9, 2]
    assert sum(dur for _, dur in hop['records']) == 20
    assert hop['records'][0][0] == 0x230F66
    assert hop['records'][-1][0] == 0x230F7E
    assert hop['end'] == U.END_HOLD

    # Backstep land (0x49): 1 step, duration 3, END_HOLD
    land = actions[U.BACKSTEP_LAND]
    assert len(land['records']) == 1
    assert land['records'][0] == (0x230F84, 3)
    assert land['end'] == U.END_HOLD


def test_four_jumps_action_structure():
    actions = U.build_universal_actions()

    # Pre-jumps: all 12 variants share duration 4 and take-off pose 16 (0x230D2C)
    for act in U.PREJUMP_ACTIONS:
        spec = actions[act]
        assert len(spec['records']) == 1
        assert spec['records'][0] == (0x230D2C, 4)
        assert spec['end'] == U.END_HOLD

    # Landings: all 12 variants share duration 3 and landing pose 18 (0x230D38)
    for act in U.LANDING_ACTIONS:
        spec = actions[act]
        assert len(spec['records']) == 1
        assert spec['records'][0] == (0x230D38, 3)
        assert spec['end'] == U.END_HOLD

    # Normal Jump air (neutral 0x04/0x05, forward 0x08/0x09, back 0x0C/0x0D)
    assert [dur for _, dur in actions[0x04]['records']] == [7, 4, 4, 2]
    assert [dur for _, dur in actions[0x05]['records']] == [4, 4, 4, 2]
    assert [dur for _, dur in actions[0x08]['records']] == [6, 4, 4, 2]
    assert [dur for _, dur in actions[0x09]['records']] == [2, 4, 4, 2]
    assert [dur for _, dur in actions[0x0C]['records']] == [6, 4, 4, 2]
    assert [dur for _, dur in actions[0x0D]['records']] == [2, 4, 4, 5]

    # Super Jump air (neutral 0x10/0x11, forward 0x14/0x15, back 0x18/0x19)
    assert [dur for _, dur in actions[0x10]['records']] == [7, 4, 4, 2]
    assert [dur for _, dur in actions[0x11]['records']] == [4, 4, 4, 2]
    assert [dur for _, dur in actions[0x14]['records']] == [7, 4, 4, 2]
    assert [dur for _, dur in actions[0x15]['records']] == [4, 4, 4, 2]
    assert [dur for _, dur in actions[0x18]['records']] == [6, 4, 4, 2]
    assert [dur for _, dur in actions[0x19]['records']] == [2, 4, 4, 5]

    # Hop air (neutral 0x28/0x29, forward 0x2C/0x2D, back 0x30/0x31)
    # Proportional retiming: [3, 3, 3, 2] for rise and fall
    for act in (0x28, 0x29, 0x2C, 0x2D, 0x30, 0x31):
        assert [dur for _, dur in actions[act]['records']] == [3, 3, 3, 2]
        assert actions[act]['end'] == U.END_RESTART

    # Hyper Hop air (neutral 0x1C/0x1D, forward 0x20/0x21, back 0x24/0x25)
    for act in (0x1C, 0x1D, 0x20, 0x21, 0x24, 0x25):
        assert [dur for _, dur in actions[act]['records']] == [3, 3, 3, 2]
        assert actions[act]['end'] == U.END_RESTART


def test_evasive_rolls_and_guard_cancel_roll():
    actions = U.build_universal_actions()

    # Backward roll ($4D, $4E, $4F) plays break-fall forward:
    # 0x23105C (pose 16) then 0x231062 (pose 17)
    b_start = actions[U.BACK_ROLL_START]
    assert b_start['records'] == [(0x23105C, 3), (0x231062, 3)]
    assert b_start['end'] == U.END_HOLD

    b_act = actions[U.BACK_ROLL_ACTIVE]
    assert b_act['records'] == [(0x23105C, 10), (0x231062, 10)]
    assert sum(dur for _, dur in b_act['records']) == 20
    assert b_act['end'] == U.END_HOLD

    b_end = actions[U.BACK_ROLL_END]
    assert b_end['records'] == [(0x231062, 3), (0x23105C, 3)]
    assert b_end['end'] == U.END_HOLD

    # Forward roll ($4A, $4B, $4C) plays break-fall in REVERSE per ADR 0002:
    # 0x231062 (pose 17) then 0x23105C (pose 16)
    f_start = actions[U.FORWARD_ROLL_START]
    assert f_start['records'] == [(0x231062, 3), (0x23105C, 3)]
    assert f_start['end'] == U.END_HOLD

    f_act = actions[U.FORWARD_ROLL_ACTIVE]
    assert f_act['records'] == [(0x231062, 10), (0x23105C, 10)]
    assert sum(dur for _, dur in f_act['records']) == 20
    assert f_act['end'] == U.END_HOLD

    f_end = actions[U.FORWARD_ROLL_END]
    assert f_end['records'] == [(0x23105C, 3), (0x231062, 3)]
    assert f_end['end'] == U.END_HOLD

    # Total roll duration in both directions matches KOF 2003 (6 + 20 + 6 = 32 frames)
    total_f = sum(dur for act in (U.FORWARD_ROLL_START, U.FORWARD_ROLL_ACTIVE, U.FORWARD_ROLL_END)
                  for _, dur in actions[act]['records'])
    total_b = sum(dur for act in (U.BACK_ROLL_START, U.BACK_ROLL_ACTIVE, U.BACK_ROLL_END)
                  for _, dur in actions[act]['records'])
    assert total_f == 32
    assert total_b == 32


def test_guard_cancel_attack():
    actions = U.build_universal_actions()
    gc = actions[U.GUARD_CANCEL_ATTACK]
    # Guile's SVC Guard Cancel attack: 15 poses over 42 frames per Wayfinder 11
    assert len(gc['records']) == 15
    expected_durs = [2, 2, 2, 2, 2, 2, 13, 2, 2, 2, 2, 2, 2, 2, 3]
    assert [dur for _, dur in gc['records']] == expected_durs
    assert sum(expected_durs) == 42
    assert gc['records'][0][0] == 0x231644
    assert gc['records'][-1][0] == 0x231698
    assert gc['end'] == U.END_HOLD


def test_convert_action_handles_hflip_flag():
    # Forward jump air records in SVC use 0x8000 (H-flip bit 15)
    svc = bytearray(S.SVC_PROGRAM_SIZE)
    # Record at 0x230000 with pose 0x801C (H-flip bit 15 set, pose index 28)
    at = 0x230000 + S.SVC_RECORD_OFFSET
    svc[at:at + 6] = (-56 & 0xFFFF).to_bytes(2, 'big') + (-127 & 0xFFFF).to_bytes(2, 'big') + (0x801C).to_bytes(2, 'big')

    template = [S.decode_step(S.encode_step(dict(MOCK_TEMPLATE_STEP, layers=[(0x0005, 0, 0)])), 0)]
    spec = dict(name='jump forward rise', records=[(0x230000, 6)], end=S.END_RESTART)
    log = []

    # Palette mock: pose 28 has palette offset 0x10
    block = S.convert_action(0x08, spec, template, svc, log, palette_of=lambda pose: 0x10)
    steps = S.decode_script(block, 0)
    # Frame word must carry 0x8000 and pose 28 (0x1C) -> 0x801C
    assert steps[0]['layers'][0][0] == 0x801C
    assert steps[0]['duration'] == 6
    assert steps[0]['control_a'] & S.END_RESTART


def test_convert_action_unmapped_flags_refused():
    svc = bytearray(S.SVC_PROGRAM_SIZE)
    at = 0x230000 + S.SVC_RECORD_OFFSET
    # Set bit 13 (0x2000), which is outside the mapped flip flags (0xC000)
    svc[at:at + 6] = (0).to_bytes(2, 'big') + (0).to_bytes(2, 'big') + (0x201C).to_bytes(2, 'big')
    template = [S.decode_step(S.encode_step(MOCK_TEMPLATE_STEP), 0)]
    spec = dict(name='bad flags', records=[(0x230000, 6)], end=S.END_RESTART)
    log = []
    try:
        S.convert_action(0x08, spec, template, svc, log)
    except ValueError as err:
        assert 'flags the converter does not map' in str(err)
    else:
        raise AssertionError('Unmapped flag 0x2000 was accepted')


def test_universal_actions_installed_in_guile():
    # 68 actions of issue 04 (7 basic + 61 universal) plus the 28 moveset actions of issue 05
    assert len(S.GUILE['actions']) == 68 + 28
    assert len([a for a, s in S.GUILE['actions'].items() if s.get('timing') != 'template']) == 68
    for act in U.RUN_ACTIONS:
        assert act in S.GUILE['actions']
    for act in U.BACKSTEP_ACTIONS:
        assert act in S.GUILE['actions']
    for act in U.JUMP_ACTIONS:
        assert act in S.GUILE['actions']
    for act in U.ROLL_ACTIONS:
        assert act in S.GUILE['actions']
    assert U.GUARD_CANCEL_ATTACK in S.GUILE['actions']
