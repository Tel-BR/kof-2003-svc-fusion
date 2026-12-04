"""Tests for round_fighter.round_tables and kof_compiler posture/switch step scripts."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import kof_compiler as compiler  # noqa: E402
import round_fighter  # noqa: E402
import svc_extract  # noqa: E402
import svc_solo_slice as svc  # noqa: E402

SVC_PROGRAM = ROOT / 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'


def decode_action(steps_blob: bytes, action_id: int) -> list[dict]:
    offset = 2 * svc.word(steps_blob, 2 * action_id)
    return svc.decode_script(steps_blob, offset)


def _synthetic_fighter() -> svc_extract.FighterData:
    records = [
        svc_extract.PoseRecord(
            index=index,
            cpu_addr=0x200000 + index * 6,
            file_offset=index * 6,
            x=-20,
            y=-100,
            pose_num=index,
            chain_layer=False,
            v_flip=False,
            h_flip=False,
            raw_hex='',
        )
        for index in range(16)
    ]
    required_anims = {
        0x00: (True, [5, 5]),
        0x01: (True, [4, 4]),
        0x02: (True, [4, 4]),
        0x04: (False, [3, 3]),
        0x05: (False, [3, 3]),
        0x06: (False, [3]),
        0x0C: (False, [3, 3]),
        0x15: (False, [4]),
        0x16: (False, [4]),
        0x17: (True, [7]),
        0x18: (False, [5, 5]),
        0x19: (False, [3, 4]),
        0x11B: (False, [9, 2]),
        0x11F: (False, [4, 2]),
        0x135: (False, [4]),
        0x139: (False, [2]),
        0x148: (False, [9]),
        348: (False, [6, 6]),
    }
    animations = {}
    for index, (anim_id, (is_loop, durations)) in enumerate(required_anims.items()):
        steps = [
            svc_extract.ScriptStep(
                step_index=step_idx,
                cpu_addr=0x220000 + step_idx * 6,
                file_offset=step_idx * 6,
                is_frame=True,
                duration_frames=duration,
                record_index=(index + step_idx) % len(records),
            )
            for step_idx, duration in enumerate(durations)
        ]
        steps.append(
            svc_extract.ScriptStep(
                step_index=len(steps),
                cpu_addr=0x220000 + len(steps) * 6,
                file_offset=len(steps) * 6,
                is_frame=False,
                opcode=svc_extract.OP_LOOP if is_loop else svc_extract.OP_HOLD,
            )
        )
        animations[anim_id] = svc_extract.Animation(
            anim_id=anim_id,
            script_index=anim_id,
            cpu_addr=0x220000,
            file_offset=0,
            steps=steps,
            is_loop=is_loop,
        )
    return svc_extract.FighterData(
        table_id=99,
        name='Synthetic',
        record_table_cpu=0,
        record_table_file=0,
        records=records,
        animations=animations,
        walk_speed=0x31500,
    )


def test_turn_actions_hold_on_completion_while_idle_postures_loop():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348)

    stand_idle = decode_action(steps_blob, compiler.ACT_IDLE)
    crouch_idle = decode_action(steps_blob, compiler.ACT_CROUCH_IDLE)
    stand_turn = decode_action(steps_blob, compiler.ACT_STAND_TURN)
    crouch_turn = decode_action(steps_blob, compiler.ACT_CROUCH_TURN)

    assert stand_idle[-1]['control_a'] & svc.END_RESTART
    assert crouch_idle[-1]['control_a'] & svc.END_RESTART
    assert stand_turn[-1]['control_a'] & svc.END_HOLD
    assert not (stand_turn[-1]['control_a'] & svc.END_RESTART)
    assert crouch_turn[-1]['control_a'] & svc.END_HOLD
    assert not (crouch_turn[-1]['control_a'] & svc.END_RESTART)
    assert [step['duration'] for step in crouch_turn] == [3, 4]

    compiled = compiler.compile_fighter_universal_states(fighter)
    compiled_stand_turn = svc.decode_script(compiled.actions[compiler.ACT_STAND_TURN], 0)
    compiled_crouch_turn = svc.decode_script(compiled.actions[compiler.ACT_CROUCH_TURN], 0)
    assert compiled_stand_turn[-1]['control_a'] & svc.END_HOLD
    assert compiled_crouch_turn[-1]['control_a'] & svc.END_HOLD
    assert [step['duration'] for step in compiled_crouch_turn] == [3, 4]


# Fighters keep the horizontal speed of the tag-in leap when it lands, so every stationary
# action (and the landing itself) must start by zeroing velocity; otherwise an incoming
# fighter drifts across the opponent and the idle handler turns it around again and again.
STATIONARY_ACTIONS = (
    compiler.ACT_IDLE,
    compiler.ACT_STAND_TO_CROUCH,
    compiler.ACT_CROUCH_TO_STAND,
    compiler.ACT_CROUCH_IDLE,
    compiler.ACT_STAND_TURN,
    compiler.ACT_CROUCH_TURN,
    compiler.ACT_TAG_IN_LAND,
    compiler.ACT_TAG_KO_NEXT_LAND,
    compiler.ACT_KO_LIE_FACEUP,
    compiler.ACT_KO_LIE_FACEDOWN,
    compiler.ACT_KO_LIE_ALT,
)
# The approved tag choreography takes its speed from the native handler: leave it alone.
CHOREOGRAPHED_ACTIONS = (
    compiler.ACT_TAG_OUT_LEAP,
    compiler.ACT_TAG_OUT_AIR,
    compiler.ACT_TAG_OUT_OFFSCREEN,
    compiler.ACT_TAG_IN_LEAP,
    compiler.ACT_TAG_KO_NEXT_ENTRY,
    compiler.ACT_TEAMMATE_STANDBY,
    compiler.ACT_TEAMMATE_JUMP_OUT,
)


def assert_stationary_scripts(steps_blob):
    for action_id in STATIONARY_ACTIONS:
        decoded = decode_action(steps_blob, action_id)
        assert decoded[0]['command'] == compiler.CMD_VELOCITY_ZERO, f'${action_id:03X} must zero velocity'
        assert decoded[0]['operands'] == b''
        assert all(step['command'] == 0x00 for step in decoded[1:])
    for action_id in CHOREOGRAPHED_ACTIONS:
        decoded = decode_action(steps_blob, action_id)
        assert all(step['command'] == 0x00 for step in decoded), f'${action_id:03X} must keep its approved motion'


def test_stationary_actions_zero_velocity_and_choreography_is_untouched():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348)
    assert_stationary_scripts(steps_blob)


def test_walk_actions_set_the_donor_walk_speed_in_kof_units():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348)
    compiled = compiler.compile_fighter_universal_states(fighter)
    for walk_action, sign in ((compiler.ACT_WALK_FWD, 1), (compiler.ACT_WALK_BACK, -1)):
        expected = (sign * 0x0315 & 0xFFFF).to_bytes(2, 'big') + b'\x00\x00'
        for decoded in (decode_action(steps_blob, walk_action),
                        svc.decode_script(compiled.actions[walk_action], 0)):
            assert decoded[0]['command'] == compiler.CMD_VELOCITY_SET
            assert decoded[0]['operands'] == expected
            assert all(step['command'] == 0x00 for step in decoded[1:])


@pytest.mark.parametrize('speed', [0, 0x31501, 0x800000])
def test_walk_velocity_refuses_a_missing_or_unrepresentable_donor_speed(speed):
    fighter = _synthetic_fighter()
    fighter.walk_speed = speed
    with pytest.raises(ValueError):
        compiler.walk_velocity(fighter)


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
def test_trio_walk_speed_comes_from_the_svc_walk_table():
    rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    speeds = {table_id: svc_extract.extract_fighter(rom, table_id).walk_speed for table_id in (19, 20, 18)}
    # Measured in MAME 0.289 (16.16): Guile 3.082 px/frame, Dhalsim 2.0, Chun-Li 3.3125.
    assert speeds == {19: 0x31500, 20: 0x20000, 18: 0x35000}


def test_universal_compile_zeroes_velocity_for_stationary_actions():
    compiled = compiler.compile_fighter_universal_states(_synthetic_fighter())
    for action_id in STATIONARY_ACTIONS:
        decoded = svc.decode_script(compiled.actions[action_id], 0)
        assert decoded[0]['command'] == compiler.CMD_VELOCITY_ZERO


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
@pytest.mark.parametrize(('table_id', 'intro_anim'), [(19, 348), (20, 348), (18, 352)],
                         ids=['guile', 'dhalsim', 'chunli'])
def test_trio_round_tables_brake_landing_and_hold_turns(table_id, intro_anim):
    rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    fighter = svc_extract.extract_fighter(rom, table_id)
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=intro_anim)
    assert_stationary_scripts(steps_blob)

    for turn_action in (compiler.ACT_STAND_TURN, compiler.ACT_CROUCH_TURN):
        decoded = decode_action(steps_blob, turn_action)
        assert decoded[-1]['control_a'] & svc.END_HOLD
        assert not (decoded[-1]['control_a'] & svc.END_RESTART)


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
@pytest.mark.parametrize(('table_id', 'intro_anim', 'ko_word'), [
    (19, 348, 0xE004), (20, 348, 0xE005), (18, 352, 0xE006),
], ids=['guile', 'dhalsim', 'chunli'])
def test_trio_ko_and_entry_scripts_use_verified_svc_poses_and_physics(table_id, intro_anim, ko_word):
    rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    fighter = svc_extract.extract_fighter(rom, table_id)
    state_blob, steps_blob = round_fighter.round_tables(
        fighter, intro_animation=intro_anim, ko_sound_word=ko_word)

    def poses_of(anim_id):
        return [fighter.records[st.record_index].pose_num
                for st in fighter.animations[anim_id].steps if st.is_frame]

    def script_poses(action_id):
        return [st['layers'][0][0] & 0x3FF for st in decode_action(steps_blob, action_id)]

    for state_id, handler in (
        (0x03F, compiler.H_TAG_KO_ENTRY),
        (0x0DA, compiler.H_KO_FALL),
        (0x0DB, compiler.H_KO_LIE_FACEDOWN),
        (0x0DC, compiler.H_KO_LIE_FACEUP),
        (0x0DD, compiler.H_KO_LIE_ALT),
    ):
        assert int.from_bytes(state_blob[4 * state_id:4 * state_id + 4], 'big') == handler

    air = decode_action(steps_blob, 0x19E)
    assert script_poses(0x19E) == poses_of(0x11B) + poses_of(0x11F)
    assert (air[0]['command'], air[0]['operands']) == compiler.KO_LAUNCH_CMD
    assert (air[1]['command'], air[1]['operands']) == compiler.KO_FALL_GRAVITY_CMD
    # Stock KOF 2003 $19E emits no KO scream on DOWN; final K.O. voice ($3106) is dispatched in ticket 02.
    assert air[0]['sound'] is None
    assert air[-1]['control_a'] & svc.END_HOLD

    bounce = decode_action(steps_blob, 0x19F)
    assert script_poses(0x19F) == poses_of(0x135) + poses_of(0x139)
    assert (bounce[0]['command'], bounce[0]['operands']) == compiler.KO_BOUNCE_CMD
    assert bounce[-1]['control_a'] & svc.END_HOLD

    settle = decode_action(steps_blob, 0x1A0)
    assert script_poses(0x1A0) == poses_of(0x148)
    assert settle[0]['command'] == compiler.CMD_VELOCITY_ZERO
    assert sum(st['duration'] for st in settle) == 9
    assert settle[-1]['control_a'] & svc.END_HOLD

    for lie_act in (compiler.ACT_KO_LIE_FACEUP, compiler.ACT_KO_LIE_FACEDOWN, compiler.ACT_KO_LIE_ALT):
        assert script_poses(lie_act) == poses_of(0x148)

    assert script_poses(compiler.ACT_TAG_KO_NEXT_ENTRY) == poses_of(0x05)
    land = decode_action(steps_blob, compiler.ACT_TAG_KO_NEXT_LAND)
    assert script_poses(compiler.ACT_TAG_KO_NEXT_LAND) == poses_of(0x06)
    assert sum(st['duration'] for st in land) == 3
    assert land[0]['command'] == compiler.CMD_VELOCITY_ZERO
    assert land[-1]['control_a'] & svc.END_HOLD
