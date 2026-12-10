"""Tests for round_fighter.round_tables and kof_compiler posture/switch step scripts."""
import sys
from dataclasses import replace
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import kof_compiler as compiler  # noqa: E402
import mugen_run  # noqa: E402
import round_fighter  # noqa: E402
import svc_extract  # noqa: E402
import svc_solo_slice as svc  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE, PUSHBOX_SET  # noqa: E402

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
        **{anim: (False, [2, 3]) for anim in compiler.SVC_GUARD_ANIMATIONS},
        0x111: (False, [4] * 10),
        0x2D: (False, [2]),
        0x2E: (False, [4, 4]),
        0x2F: (False, [2]),
        0x30: (False, [2]),
        0x31: (False, [6, 6]),
        0x32: (False, [2]),
        0x11B: (False, [9, 2]),
        0x11F: (False, [4, 2]),
        0x135: (False, [4]),
        0x139: (False, [2]),
        0x148: (False, [9]),
        348: (False, [6, 6]),
        # Jumps (Basic Combat 04): prejump, rise, fall and landing for each direction.
        0x03: (False, [2, 2]),
        0x07: (False, [2, 2]),
        0x08: (False, [4, 3, 3]),
        0x09: (False, [3, 3]),
        0x0A: (False, [2, 1]),
        0x0B: (False, [2, 2]),
        0x0D: (False, [3, 2]),
        0x0E: (False, [2, 1]),
        # Ground normals (Basic Combat 05): close/far and crouching A, B, C, D.
        **{anim: (False, [2, 3]) for anim in (0x50, 0x51, 0x58, 0x59, 0x5A, 0x61,
                                              0x62, 0x63, 0x6A, 0x6B, 0x6C, 0x73)},
        # Aerial normals (Basic Combat 06): neutral/forward/back rise & fall A, B, C, D.
        **{anim: (False, [2, 3]) for _, _, anims in compiler.SVC_AIR_NORMAL_TABLES for anim in anims},
        # Hit reactions (Basic Combat 07): ground ($100..$10F, $118) & air ($11B..$11E, $134, $117).
        **{anim: (False, [2, 3, 4]) for anim in (*range(0x100, 0x110), 0x118)},
        **{anim: (False, [3, 3]) for anim in (0x11C, 0x11D, 0x11E, 0x134)},
        0x117: (False, [3]),
        # Knockdown, wake-up, safe-fall & dizzy (Basic Combat 08).
        0x45: (False, [3, 3]),
        0x47: (True, [8, 8, 8]),
        0x48: (False, [4, 4, 4]),
        0x49: (False, [4, 4, 4]),
        **{anim: (False, [4, 4]) for anim in (
            0x113, 0x114, 0x115, 0x116,
            0x120, 0x121, 0x122, 0x123, 0x124, 0x125, 0x126,
            0x129, 0x12A, 0x12B, 0x12C, 0x12D, 0x12E, 0x12F, 0x130, 0x131, 0x132,
            0x133, 0x136, 0x137, 0x138, 0x13A, 0x13B, 0x13C, 0x13D, 0x13E,
            0x13F, 0x140, 0x141, 0x142, 0x143, 0x144, 0x145,
        )},
        0x146: (False, [9]),
        0x149: (False, [17]),
        0x14B: (False, [13]),
        0x14D: (False, [13]),
        0x14E: (False, [21]),
        # Throw victims (ticket 13): throw-only SVC victim poses and the escaping victim $04C.
        0x19C: (False, [2]),
        0x1A0: (False, [2]),
        0x04C: (False, [4, 4, 4]),
        # Win poses (Basic Combat 02): two SVC pairs, each a pose and its hold.
        0x150: (False, [3, 3]), 0x151: (False, [21]), 0x152: (False, [3, 3]), 0x153: (True, [5, 5]),
        0x158: (False, [4, 4]), 0x159: (False, [2]),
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
        table_id=19,
        name='Synthetic',
        record_table_cpu=0,
        record_table_file=0,
        records=records,
        pose_pointers=[0] * len(records),
        pose_rows=[4] * len(records),  # throw victims draw some poses upside down (ADR 0009 copies)
        animations=animations,
        walk_speed=0x29900,
        jump_rise=0x50000,
        jump_gravity=0x8000,
    )


def test_turn_actions_hold_on_completion_while_idle_postures_loop():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)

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


@pytest.mark.parametrize('use_mugen', (False, True), ids=('svc', 'mugen'))
def test_running_preserves_poses_and_stock_sound_cadence(use_mugen):
    fighter = _synthetic_fighter()
    # A deliberately different period from the eight-tick pose cycle.
    stock = replace(GROUND_REFERENCE.motion, run_sound=1234, run_sound_period=7, backstep_sound=1235)
    if use_mugen:
        pose = mugen_run.Pose(1, 1, -4, -8, bytes(256))
        run_art = mugen_run.Run((pose, pose), pose_ticks=4)
        expected_poses = [700, 701]
    else:
        run_art = None
        expected_poses = [fighter.records[step.record_index].pose_num
                          for step in fighter.animations[0x2E].steps if step.is_frame]
    _, scripts = round_fighter.round_tables(
        fighter, 348, ground=replace(GROUND_REFERENCE, motion=stock),
        mugen_run=run_art, mugen_first_frame=700,
    )
    run = decode_action(scripts, compiler.ACT_RUN_LOOP)
    played = []
    poses = []
    for step in run:
        if step['sound'] is not None:
            played.append((len(poses), step['sound']))
        poses.extend([step['layers'][0][0] & 0x3FF] * step['duration'])
    assert poses == ([expected_poses[0]] * 4 + [expected_poses[1]] * 4) * 7
    assert played == [(tick, 1234) for tick in range(0, 56, 7)]
    assert run[-1]['control_a'] & svc.END_RESTART
    hop = decode_action(scripts, compiler.ACT_BACKSTEP_HOP)
    assert [(step['command'], step['sound']) for step in hop] == [(compiler.CMD_LAUNCH_ARC, 1235), (0, None)]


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
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    assert_stationary_scripts(steps_blob)


def test_walk_actions_set_the_donor_walk_speed_in_kof_units():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    compiled = compiler.compile_fighter_universal_states(fighter)
    for walk_action, sign in ((compiler.ACT_WALK_FWD, 1), (compiler.ACT_WALK_BACK, -1)):
        expected = (sign * 0x0299 & 0xFFFF).to_bytes(2, 'big') + b'\x00\x00'
        for decoded in (decode_action(steps_blob, walk_action),
                        svc.decode_script(compiled.actions[walk_action], 0)):
            assert decoded[0]['command'] == compiler.CMD_VELOCITY_SET
            assert decoded[0]['operands'] == expected
            assert all(step['command'] == 0x00 for step in decoded[1:])


@pytest.mark.parametrize('speed', [0, 0x29901, 0x800000])
def test_walk_velocity_refuses_a_missing_or_unrepresentable_donor_speed(speed):
    fighter = _synthetic_fighter()
    fighter.walk_speed = speed
    with pytest.raises(ValueError):
        compiler.walk_velocity(fighter)


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
def test_trio_walk_speed_comes_from_the_svc_walk_table():
    rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    for table_id in (19, 20, 18):
        address = 0x0A695E + table_id * 4
        expected = int.from_bytes(rom[address:address + 4], 'big')
        assert svc_extract.extract_fighter(rom, table_id).walk_speed == expected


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
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=intro_anim, ground=GROUND_REFERENCE)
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
        fighter, intro_animation=intro_anim, ko_sound_word=ko_word, ground=GROUND_REFERENCE)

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
        (0x130, compiler.reaction_handler(0x130)),
    ):
        assert int.from_bytes(state_blob[4 * state_id:4 * state_id + 4], 'big') == handler

    air = decode_action(steps_blob, 0x19E)
    assert script_poses(0x19E) == poses_of(0x11B) + poses_of(0x11F)
    assert (air[0]['command'], air[0]['operands']) == compiler.KO_LAUNCH_CMD
    assert (air[1]['command'], air[1]['operands']) == compiler.KO_FALL_GRAVITY_CMD
    # Stock KOF 2003 $19E emits no KO scream on DOWN; final K.O. voice ($3106) is dispatched in ticket 02.
    assert air[0]['sound'] is None
    assert air[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD) == svc.END_RESTART

    bounce = decode_action(steps_blob, 0x19F)
    assert script_poses(0x19F) == poses_of(0x135) + poses_of(0x139)
    assert (bounce[0]['command'], bounce[0]['operands']) == compiler.KO_BOUNCE_CMD
    assert bounce[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD) == svc.END_RESTART

    settle = decode_action(steps_blob, 0x1A0)
    assert script_poses(0x1A0) == poses_of(0x148)
    assert settle[0]['command'] == compiler.CMD_VELOCITY_ZERO
    assert sum(st['duration'] for st in settle) == 9
    assert settle[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD) == svc.END_RESTART

    assert script_poses(compiler.ACT_KO_LIE_FACEUP) == poses_of(0x148)
    assert script_poses(compiler.ACT_KO_LIE_FACEDOWN) == poses_of(0x14E)
    collapse_poses = poses_of(0x111)
    if table_id == 20:
        collapse_poses.append(collapse_poses[-1])
    assert script_poses(compiler.ACT_KO_LIE_ALT) == collapse_poses

    assert script_poses(compiler.ACT_TAG_KO_NEXT_ENTRY) == poses_of(0x05)
    land = decode_action(steps_blob, compiler.ACT_TAG_KO_NEXT_LAND)
    assert script_poses(compiler.ACT_TAG_KO_NEXT_LAND) == poses_of(0x06)
    assert sum(st['duration'] for st in land) == 3
    assert land[0]['command'] == compiler.CMD_VELOCITY_ZERO
    assert land[-1]['control_a'] & svc.END_HOLD


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
@pytest.mark.parametrize(('table_id', 'intro_anim'), [(19, 348), (20, 348), (18, 352)],
                         ids=['guile', 'dhalsim', 'chunli'])
def test_trio_compiles_both_guard_variants_for_every_phase(table_id, intro_anim):
    fighter = svc_extract.extract_fighter(svc_extract.load_svc_rom(SVC_PROGRAM), table_id)
    handlers, actions = round_fighter.round_tables(fighter, intro_animation=intro_anim, ground=GROUND_REFERENCE)
    for offset, (handler, action, animation) in enumerate((
            (compiler.H_GUARD_START, 0x038, 0x1A), (compiler.H_GUARD_ACTIVE, 0x039, 0x1B),
            (compiler.H_GUARD_RELEASE, 0x03A, 0x1C), (compiler.H_GUARD_START, 0x03E, 0x20),
            (compiler.H_GUARD_ACTIVE, 0x03F, 0x21), (compiler.H_GUARD_RELEASE, 0x040, 0x22))):
        state = 0x029 + offset
        assert svc.long(handlers, 4 * state) == handler
        for variant in (0, 3):
            donor = fighter.animations[animation + variant]
            expected = [fighter.records[step.record_index].pose_num for step in donor.steps if step.is_frame]
            steps = decode_action(actions, action + variant)
            assert [step['layers'][0][0] & 0x3FF for step in steps] == expected
            assert {box[0] for step in steps for box in step['boxes'].values()} == {0x1C + (offset >= 3)}


def _with_idle_boxes(fighter, *boxes):
    """Put SVC box commands before the first display frame of Standing Idle $00."""
    animation = fighter.animations[0x00]
    commands = [svc_extract.ScriptStep(step_index=0, cpu_addr=0, file_offset=0, is_frame=False,
                                       opcode=svc_extract.OP_BOX, box=box) for box in boxes]
    animation.steps[:0] = commands
    return fighter


def test_round_tables_declares_the_stock_pushbox_set_unchanged():
    _, steps_blob = round_fighter.round_tables(_synthetic_fighter(), intro_animation=348,
                                               ground=GROUND_REFERENCE)
    offset = 2 * svc.word(steps_blob, 2 * compiler.ACT_PUSHBOX_SET)
    assert steps_blob[offset:offset + len(PUSHBOX_SET)] == PUSHBOX_SET


def test_round_tables_mirror_svc_hurt_boxes_into_kof_space():
    fighter = _with_idle_boxes(
        _synthetic_fighter(),
        svc_extract.CollisionBox(slot=1, kind=1, x=-7, y=-49, w=15, h=13, raw_hex=''),
        svc_extract.CollisionBox(slot=3, kind=2, x=11, y=-23, w=19, h=43, raw_hex=''),
    )
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    boxes = decode_action(steps_blob, compiler.ACT_IDLE)[0]['boxes']
    assert boxes[1] == bytes([compiler.BOX_KIND_HURT_HIGH, 0xFF, 7, 49, 15, 13])
    assert boxes[3] == bytes([compiler.BOX_KIND_HURT_LOW, 0xFF, (-11) & 0xFF, 23, 19, 43])


def test_round_tables_refuse_an_svc_attack_box_in_an_installed_state():
    fighter = _with_idle_boxes(
        _synthetic_fighter(),
        svc_extract.CollisionBox(slot=0, kind=12, x=-27, y=-31, w=19, h=17, raw_hex=''),
    )
    with pytest.raises(ValueError, match='kind 12'):
        round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
@pytest.mark.parametrize(('table_id', 'intro_anim'), [(19, 348), (20, 348), (18, 352)],
                         ids=['guile', 'dhalsim', 'chunli'])
def test_trio_ko_boxes_take_the_stock_ko_kinds(table_id, intro_anim):
    fighter = svc_extract.extract_fighter(svc_extract.load_svc_rom(SVC_PROGRAM), table_id)
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=intro_anim,
                                               ground=GROUND_REFERENCE)
    settle = set(compiler.SVC_KO_SETTLE_KINDS.values())
    expected = {0x19E: set(compiler.SVC_KO_AIR_KINDS.values()),
                0x19F: set(compiler.SVC_KO_AIR_KINDS.values()),
                0x1A0: settle, compiler.ACT_KO_LIE_FACEUP: settle,
                compiler.ACT_KO_LIE_FACEDOWN: settle, compiler.ACT_KO_LIE_ALT: {compiler.BOX_KIND_HURT_HIGH}}
    for action, kinds in expected.items():
        found = {box[0] for step in decode_action(steps_blob, action) for box in step['boxes'].values()}
        assert found and found <= kinds, f'${action:03X}: {sorted(found)}'


# Dhalsim's stretched C and D (SVC animations $62, $63, $6B, $6C) cue SVC sound row 2636 mid-swing.
DHALSIM_STRETCH_CUE = 2636
DHALSIM_STRETCHES = (compiler.ACT_STAND_C_CLOSE, compiler.ACT_STAND_C_FAR,
                     compiler.ACT_STAND_D_CLOSE, compiler.ACT_STAND_D_FAR)


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
@pytest.mark.parametrize(('move_sounds', 'cue'), [(None, None), ({DHALSIM_STRETCH_CUE: 0xE00D}, 0xE00D)],
                         ids=['control', 'voiced'])
def test_a_donor_move_cue_plays_its_mapped_effect_and_never_a_second_stock_swing(move_sounds, cue):
    fighter = svc_extract.extract_fighter(svc_extract.load_svc_rom(SVC_PROGRAM), 20)
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE,
                                               move_sounds=move_sounds)
    for action in DHALSIM_STRETCHES:
        sounds = [step['sound'] for step in decode_action(steps_blob, action)]
        swing = GROUND_REFERENCE.normals.profiles[action].sound
        assert sounds[0] == swing
        assert [sound for sound in sounds[1:] if sound is not None] == ([cue] if cue else [])


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
def test_a_voiced_build_refuses_a_donor_move_cue_it_does_not_route():
    fighter = svc_extract.extract_fighter(svc_extract.load_svc_rom(SVC_PROGRAM), 20)
    with pytest.raises(ValueError, match=f'SVC sound cue {DHALSIM_STRETCH_CUE}'):
        round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE, move_sounds={})


def test_the_sound_declaration_routes_attack_voices_through_the_kof_swing_rows():
    blob, meta = round_fighter.sound_declaration(
        0x59000, intro=0xE001, ko=0xE004, attack_voices=(0xE007, 0xE008), move_sounds={2636: 0xE00D},
        voice=True)
    words = [int.from_bytes(blob[i:i + 2], 'big') for i in range(0, len(blob), 2)]
    assert words == [0xE001, 0xE004, 0xE007, 0xE008, 0xE00D, 0xFFFF]
    assert meta == {'at': 0x59000 + 0x2C04, 'universal_voices': {
        str(round_fighter.match.VOICE_SLOT_ATTACK_LIGHT): 0xE007,
        str(round_fighter.match.VOICE_SLOT_ATTACK_HEAVY): 0xE008,
        str(round_fighter.match.VOICE_SLOT_KO): 0xE004,
        str(round_fighter.match.VOICE_SLOT_KO_ALT): 0xE004}}

    # The unvoiced control still declares every request but routes no universal voice.
    control_blob, control_meta = round_fighter.sound_declaration(
        0x59000, intro=0xE001, ko=0xE004, attack_voices=(0xE007, 0xE008), move_sounds={2636: 0xE00D},
        voice=False)
    assert control_blob == blob
    assert control_meta == {'at': 0x59000 + 0x2C04}


WIN_SOUNDS = {
    19: {0x9CC: 0xE019, 0x9CB: 0xE01A},
    20: {0xA19: 0xE01B},
    18: {0x980: 0xE01C, 0x999: 0xE01D, 0x99A: 0xE01E},
}


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
@pytest.mark.parametrize(('table_id', 'intro_anim'), [(19, 348), (20, 348), (18, 352)],
                         ids=['guile', 'dhalsim', 'chunli'])
def test_trio_win_poses_play_the_svc_win_animations_and_route_their_sounds(table_id, intro_anim):
    """$0C3 plays SVC $150/$152 as $360/$362 and their holds $151/$153 as $361/$363 (Basic Combat 02)."""
    fighter = svc_extract.extract_fighter(svc_extract.load_svc_rom(SVC_PROGRAM), table_id)
    sounds = WIN_SOUNDS[table_id]
    state_blob, steps_blob = round_fighter.round_tables(
        fighter, intro_animation=intro_anim, ground=GROUND_REFERENCE, win_sounds=sounds)
    assert int.from_bytes(state_blob[4 * 0x0C3:4 * 0x0C3 + 4], 'big') == compiler.H_WIN_POSE

    for action, anim_id in zip((0x360, 0x361, 0x362, 0x363), (0x150, 0x151, 0x152, 0x153)):
        animation = fighter.animations[anim_id]
        decoded = decode_action(steps_blob, action)
        assert [st['layers'][0][0] & 0x3FF for st in decoded] == [
            fighter.records[st.record_index].pose_num for st in animation.steps if st.is_frame]
        assert sum(st['duration'] for st in decoded) == animation.total_duration_frames
        assert decoded[0]['command'] == compiler.CMD_VELOCITY_ZERO
        end = decoded[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD)
        # The stock handler waits for $360/$362 to end, so a pose holds; a hold may loop as in SVC.
        assert end == (svc.END_RESTART if animation.is_loop and action in (0x361, 0x363) else svc.END_HOLD)
        cues = [st.sound_id for st in animation.steps
                if st.opcode == svc_extract.OP_SOUND and st.sound_id]
        assert [st['sound'] for st in decoded if st['sound'] is not None] == [sounds[cue] for cue in cues]

    # The unvoiced control keeps every win cue silent; a voiced build refuses an unrouted cue.
    _, silent = round_fighter.round_tables(fighter, intro_animation=intro_anim, ground=GROUND_REFERENCE)
    for action in (0x360, 0x361, 0x362, 0x363):
        assert all(st['sound'] is None for st in decode_action(silent, action))
    first_cue = min(sounds)
    with pytest.raises(ValueError, match=f'SVC sound cue {first_cue}'):
        round_fighter.round_tables(fighter, intro_animation=intro_anim, ground=GROUND_REFERENCE,
                                   win_sounds={cue: word for cue, word in sounds.items() if cue != first_cue})


def test_the_sound_declaration_lists_the_win_sounds():
    blob, meta = round_fighter.sound_declaration(
        0x59000, intro=0xE001, ko=0xE004, win_sounds={0x9CC: 0xE019, 0x9CB: 0xE01A}, voice=True)
    words = [int.from_bytes(blob[i:i + 2], 'big') for i in range(0, len(blob), 2)]
    assert words == [0xE001, 0xE004, 0xE019, 0xE01A, 0xFFFF]


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
@pytest.mark.parametrize(('table_id', 'intro_anim'), [(19, 348), (20, 348), (18, 352)],
                         ids=['guile', 'dhalsim', 'chunli'])
def test_trio_time_over_loss_plays_the_svc_loss_pose(table_id, intro_anim):
    """$0C4 plays SVC $158 as $368 and its hold $159 as $369, silent as in SVC (Basic Combat 02)."""
    fighter = svc_extract.extract_fighter(svc_extract.load_svc_rom(SVC_PROGRAM), table_id)
    state_blob, steps_blob = round_fighter.round_tables(
        fighter, intro_animation=intro_anim, ground=GROUND_REFERENCE, win_sounds=WIN_SOUNDS[table_id])
    assert int.from_bytes(state_blob[4 * 0x0C4:4 * 0x0C4 + 4], 'big') == compiler.H_TIME_OVER_LOSS
    for action, anim_id in ((0x368, 0x158), (0x369, 0x159)):
        animation = fighter.animations[anim_id]
        decoded = decode_action(steps_blob, action)
        assert [st['layers'][0][0] & 0x3FF for st in decoded] == [
            fighter.records[st.record_index].pose_num for st in animation.steps if st.is_frame]
        assert sum(st['duration'] for st in decoded) == animation.total_duration_frames
        assert decoded[0]['command'] == compiler.CMD_VELOCITY_ZERO
        assert all(st['sound'] is None for st in decoded)
        end = decoded[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD)
        assert end == (svc.END_RESTART if animation.is_loop and action == 0x369 else svc.END_HOLD)
