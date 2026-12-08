"""Received grabs (ticket 13): KOF 2003 throw-victim states and actions drawn with SVC victim poses.

Mechanics stay stock KOF 2003 (victim state handler, step timing, position command $04 relative
to the attacker, flags, release); only each step's drawing comes from SVC's universal single-frame
throw-victim poses. Only ids, frame counts and addresses appear here; no game bytes.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import kof_compiler as compiler  # noqa: E402
import round_fighter  # noqa: E402
import stage_guard  # noqa: E402
import svc_extract  # noqa: E402
import throw_victims  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE  # noqa: E402
from test_round_fighter import _synthetic_fighter, decode_action  # noqa: E402

PRIVATE = ROOT / 'private/work/decryption-mame/results'
SVC_PROGRAM = PRIVATE / 'svc-program-mame/maincpu.bin'
KOF_PROGRAM = PRIVATE / 'kof2003-port/271-pd.bin'
TRIO_TABLES = (19, 20, 18)
KYO_THROW_DURATIONS = (3, 16, 5, 5, 4, 5, 9, 4, 4, 17)


def test_throw_victim_states_are_verified_and_installed_with_stock_handlers():
    fighter = _synthetic_fighter()
    state_blob, _ = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    matrix = compiler.build_universal_state_matrix()
    assert {0x17C, 0x17D} <= set(throw_victims.THROW_VICTIM_STATES)
    for state in throw_victims.THROW_VICTIM_STATES:
        assert state in round_fighter.POSTURE_AND_TAG_STATES
        spec = matrix[state]
        assert spec.status is compiler.MappingStatus.VERIFIED and spec.evidence
        installed = int.from_bytes(state_blob[4 * state:4 * state + 4], 'big')
        assert installed == spec.canonical_handler != stage_guard.FALLBACK_HANDLER
    assert matrix[0x17C].canonical_handler == 0x03E75E
    assert matrix[0x17D].canonical_handler == 0x03E770


def _pieces_per_stock_step(steps, stock):
    """Group compiled steps by the stock step they fill (multi-frame SVC poses split a step)."""
    groups, index = [], 0
    for step in stock:
        group, left = [], step.duration
        while left > 0:
            group.append(steps[index])
            left -= steps[index]['duration']
            index += 1
        assert left == 0, 'a stock step was not filled exactly'
        groups.append(group)
    assert index == len(steps)
    return groups


def test_victim_action_keeps_kof_timing_and_positions_and_takes_svc_poses():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    stock = GROUND_REFERENCE.throw_victims.actions[0x28C]
    steps = decode_action(steps_blob, 0x28C)
    groups = _pieces_per_stock_step(steps, stock)
    assert len(groups[throw_victims.THROW_VICTIM_ACTIONS[0x28C][0].index(0x1B4)]) == 2
    for group, stock_step in zip(groups, stock):
        for step in group:
            assert (step['command'], step['operands'], step['flags']) == (
                stock_step.command, stock_step.operands, stock_step.flags)
            assert not step['boxes'] and step['sound'] is None
    assert all(step['control_a'] & 0xF0 == 0 for step in steps[:-1])
    assert steps[-1]['control_a'] & 0xF0 == stock[-1].end_control


def test_victim_poses_must_match_the_kof_step_count():
    fighter = _synthetic_fighter()
    stock = GROUND_REFERENCE.throw_victims.actions[0x28C]
    with pytest.raises(ValueError, match='poses'):
        throw_victims.compile_victim_action(fighter, 0x28C, stock, (0x1A0,) * (len(stock) - 1))


@pytest.mark.skipif(not (SVC_PROGRAM.exists() and KOF_PROGRAM.exists()), reason='private ROMs not found')
def test_kyo_throw_victim_matches_stock_kof_on_the_trio():
    kof = KOF_PROGRAM.read_bytes()
    svc_rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    ground = compiler.stock_ground_reference(kof)
    stock = ground.throw_victims.actions[0x28C]
    assert tuple(s.duration for s in stock) == KYO_THROW_DURATIONS
    assert all(s.command == compiler.CMD_VELOCITY_ADD for s in stock)
    for table in TRIO_TABLES:
        fighter = svc_extract.extract_fighter(svc_rom, table)
        _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=ground)
        steps = decode_action(steps_blob, 0x28C)
        assert tuple(step['duration'] for step in steps) == KYO_THROW_DURATIONS
        assert [step['operands'] for step in steps] == [s.operands for s in stock]
        poses = throw_victims.THROW_VICTIM_ACTIONS[0x28C][0]
        for step, pose in zip(steps, poses):
            expected = compiler.compile_animation_to_step_script(
                fighter.animations[pose], fighter, 0x28C, sound_map={}, stop_motion=True,
                drop_unmapped_boxes=True)
            assert step['layers'] == throw_victims.S.decode_script(expected, 0)[0]['layers']
