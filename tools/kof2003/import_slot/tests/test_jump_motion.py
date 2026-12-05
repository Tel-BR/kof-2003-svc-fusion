"""Tests for jump_motion: SVC's jump arc reproduced with KOF 2003 step-script commands.

Every speed, gravity and pose here is invented; no game data.
"""
import struct
import sys
from dataclasses import replace
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import jump_motion as J  # noqa: E402
import kof_compiler as C  # noqa: E402
import svc_extract as E  # noqa: E402
import svc_solo_slice as S  # noqa: E402
from pushbox_fixture import STOCK_JUMP  # noqa: E402
from test_round_fighter import _synthetic_fighter  # noqa: E402

SVC_PROGRAM = ROOT / 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'
STOCK_PROGRAM = ROOT / 'private/work/decryption-mame/results/kof2003-port/271-pd.bin'


def euler(rise, gravity, count):
    """Heights of an ordinary 16.16 Euler arc: rise by v, then take gravity off v."""
    y, v, heights = 0, rise, []
    for _ in range(count):
        y += v
        v -= gravity
        heights.append(y)
    return heights


def test_svc_arc_takes_two_steps_on_the_frame_its_speed_turns_negative():
    arc = J.svc_arc(0x50000, 0x8000)
    # The speed after the 11th step is -0.5: that frame also takes the 12th step.
    steps = euler(0x50000, 0x8000, 40)
    landed = next(i for i, y in enumerate(steps) if y <= 0)
    expected = steps[:10] + steps[11:landed] + [0]
    assert list(arc.heights) == expected
    assert arc.rise_frames == 10
    assert list(arc.strides) == [1] * 10 + [2] + [1] * (len(expected) - 11)


def test_svc_arc_turns_on_the_frame_after_its_speed_reaches_exactly_zero():
    arc = J.svc_arc(0x40000, 0x10000)
    # Steps of 4, 3, 2, 1 leave the speed at 0; the next frame steps 0 and then -1.
    assert arc.heights[:5] == (0x40000, 0x70000, 0x90000, 0xA0000, 0x90000)
    assert arc.rise_frames == 4 and arc.strides[4] == 2


def test_kof_arc_rises_by_the_command_less_half_gravity_and_turns_below_one_pixel():
    arc = J.kof_arc(0x400, 0x8000, {0: (0x000, 1)})
    # First frame: 4.0 - 0.25. Pending speed drops by 0.5 a frame; the fall action starts on
    # the first frame whose pending speed is below 1.0 and its command replaces that speed.
    assert arc.heights[:3] == (0x3C000, 0x70000, 0x9C000)
    rising = [b - a for a, b in zip((0,) + arc.heights, arc.heights)][:arc.rise_frames]
    assert rising[-1] >= 0x10000 and rising[-1] - 0x8000 < 0x10000
    turn = arc.heights[arc.rise_frames] - arc.heights[arc.rise_frames - 1]
    assert turn == -0x4000
    assert arc.heights[-1] == 0 and all(y > 0 for y in arc.heights[:-1])


def test_kof_arc_lands_below_one_pixel_and_keeps_a_positive_remainder():
    # KOF 2003 is airborne only while the pixel height is positive and clears only a negative
    # height, so a fall that ends at half a pixel lands there and keeps it.
    arc = J.kof_arc(0x180, 0x10000, {0: (0x000, 1)})
    assert arc.heights == (0x10000, 0x8000) and arc.rise_frames == 1


def test_svc_jump_plan_reproduces_a_representable_svc_arc_exactly():
    plan = J.svc_jump_plan(0x50000, 0x8000)
    target = J.svc_arc(0x50000, 0x8000)
    assert plan.launch == 0x540
    assert plan.arc.heights == target.heights
    assert plan.arc.strides == target.strides
    assert plan.rise_frames + plan.turn_frames == target.rise_frames


def test_svc_jump_plan_comes_within_a_sixteenth_of_a_pixel_when_half_gravity_is_finer_than_8_8():
    target = J.svc_arc(0x60000, 0x9100)
    plan = J.svc_jump_plan(0x60000, 0x9100)
    assert len(plan.arc.heights) == len(target.heights)
    assert plan.arc.strides == target.strides
    assert max(abs(a - b) for a, b in zip(plan.arc.heights, target.heights)) <= 0x1000


@pytest.mark.parametrize('rise,gravity', [(0, 0x8000), (0x50000, 0), (0x50000, 0x8008), (0x50000, 0x80000)])
def test_svc_jump_plan_refuses_an_unusable_donor_jump(rise, gravity):
    with pytest.raises(ValueError):
        J.svc_jump_plan(rise, gravity)


def test_hop_plan_turns_like_stock_kof():
    plan = J.hop_plan(0x3F0, 0x8000, fall_rise=0)
    assert plan.launch == 0x3F0
    assert plan.turn_frames == 0
    assert plan.fall == ((0, 0, 1),)
    assert plan.arc == J.kof_arc(0x3F0, 0x8000, {0: (0, 1)})


def frames_of(script):
    poses, steps = [], S.decode_script(script, 0)
    for step in steps:
        poses.extend([step['layers'][0][0] & 0x3FF] * step['duration'])
    return steps, poses


def svc_poses(fighter, anim, count):
    poses = []
    for step in fighter.animations[anim].steps:
        if step.is_frame:
            poses.extend([fighter.records[step.record_index].pose_num] * step.duration_frames)
    return (poses + [poses[-1]] * count)[:count]


def retimed_poses(fighter, anim, source_frames, output_frames):
    source = svc_poses(fighter, anim, source_frames)
    return [source[frame * source_frames // output_frames] for frame in range(output_frames)]


AIR_ANIMS = (0x04, 0x05, 0x08, 0x09, 0x0C, 0x0D)
GROUND_ANIMS = (0x03, 0x06, 0x07, 0x0A, 0x0B, 0x0E)


def jump_fighter():
    """The synthetic fighter with SVC-style boxes: head and body on the ground, head in the air."""
    fighter = _synthetic_fighter()
    for anim_id in AIR_ANIMS + GROUND_ANIMS:
        kinds = (1,) if anim_id in AIR_ANIMS else (1, 2)
        boxes = [E.ScriptStep(step_index=0, cpu_addr=0, file_offset=0, is_frame=False, opcode=E.OP_BOX,
                              box=E.CollisionBox(slot=kind, kind=kind, x=-3, y=-20 * kind, w=10, h=12, raw_hex=''))
                 for kind in kinds]
        fighter.animations[anim_id].steps[:0] = boxes
    return fighter


def test_prejump_and_landing_take_stock_timing_with_donor_poses_and_ground_boxes():
    fighter = jump_fighter()
    actions = J.compile_jump_actions(fighter, STOCK_JUMP)
    for action, anim in ((C.ACT_PREJUMP_NEUTRAL, 0x03), (C.ACT_PREJUMP_FWD, 0x07), (C.ACT_PREJUMP_BACK, 0x0B)):
        steps, poses = frames_of(actions[action])
        assert len(poses) == STOCK_JUMP.prejump_frames
        assert steps[0]['command'] == C.CMD_VELOCITY_ZERO and steps[0]['sound'] is None
        assert steps[-1]['control_a'] & S.END_HOLD
        assert set(poses) <= set(svc_poses(fighter, anim, 99))
    for action, anim in ((C.ACT_LANDING_NEUTRAL, 0x06), (C.ACT_SUPER_JUMP_LAND_B, 0x0E),
                         (C.ACT_HYPER_HOP_LAND_N, 0x06)):
        steps, poses = frames_of(actions[action])
        assert len(poses) == STOCK_JUMP.landing_frames
        assert poses[0] == svc_poses(fighter, anim, 1)[0]
        assert steps[0]['command'] == C.CMD_VELOCITY_ZERO
        assert steps[0]['sound'] == STOCK_JUMP.landing_sound
        assert {box[0] for step in steps for box in step['boxes'].values()} == {C.BOX_KIND_HURT_HIGH, C.BOX_KIND_HURT_LOW}


@pytest.mark.parametrize('table_id,forward,backward', [(18, 0x06, 0x06), (19, 0x06, 0x06), (20, 0x0A, 0x0E)])
def test_directional_hops_land_using_the_fighters_selected_poses(table_id, forward, backward):
    fighter = replace(jump_fighter(), table_id=table_id)
    actions = J.compile_jump_actions(fighter, STOCK_JUMP)
    for action, animation in ((C.ACT_HOP_LAND_F, forward), (C.ACT_HOP_LAND_B, backward)):
        steps, poses = frames_of(actions[action])
        source_frames = sum(step.duration_frames for step in fighter.animations[animation].steps if step.is_frame)
        assert poses == retimed_poses(fighter, animation, source_frames, STOCK_JUMP.landing_frames)
        assert steps[0]['command'] == C.CMD_VELOCITY_ZERO
        assert steps[0]['sound'] == STOCK_JUMP.landing_sound


@pytest.mark.parametrize('anim_id', [0x03, 0x09, 0x0E])
def test_a_donor_sound_in_a_jump_animation_is_refused_not_dropped(anim_id):
    # Jumps play stock KOF effects (owner decision); a donor sound or voice needs a new decision.
    fighter = jump_fighter()
    fighter.animations[anim_id].steps.insert(0, E.ScriptStep(step_index=0, cpu_addr=0, file_offset=0, is_frame=False,
                                                             opcode=E.OP_SOUND, sound_id=0x1234))
    with pytest.raises(ValueError, match='sound'):
        J.compile_jump_actions(fighter, STOCK_JUMP)


def command(step):
    if step['command'] == C.CMD_JUMP_ARC:
        return (0, *struct.unpack('>hh', step['operands']))
    assert step['command'] == C.CMD_JUMP_ARC_X
    return struct.unpack('>hhh', step['operands'])


@pytest.mark.parametrize('rise_action,fall_action,anims,sign,ratio', [
    (C.ACT_JUMP_RISE_NEUTRAL, C.ACT_JUMP_FALL_NEUTRAL, (0x04, 0x05), 0, (1, 1)),
    (C.ACT_JUMP_RISE_FWD, C.ACT_JUMP_FALL_FWD, (0x08, 0x09), 1, (1, 1)),
    (C.ACT_JUMP_RISE_BACK, C.ACT_JUMP_FALL_BACK, (0x0C, 0x0D), -1, (1, 1)),
    (C.ACT_SUPER_JUMP_RISE_F, C.ACT_SUPER_JUMP_FALL_F, (0x08, 0x09), 1, (3, 2)),
    (C.ACT_SUPER_JUMP_RISE_B, C.ACT_SUPER_JUMP_FALL_B, (0x0C, 0x0D), -1, (3, 2)),
])
def test_jumps_play_the_svc_arc_and_poses(rise_action, fall_action, anims, sign, ratio):
    fighter = jump_fighter()
    plan = J.svc_jump_plan(fighter.jump_rise, fighter.jump_gravity)
    actions = J.compile_jump_actions(fighter, STOCK_JUMP)
    speed = sign * ((fighter.walk_speed >> 8) * ratio[0] // ratio[1])
    rise, rise_poses = frames_of(actions[rise_action])
    fall, fall_poses = frames_of(actions[fall_action])
    ay = -(fighter.jump_gravity >> 4)
    assert command(rise[0]) == (speed, plan.launch, ay)
    assert rise[0]['sound'] == STOCK_JUMP.takeoff_sound
    assert all(step['command'] == 0 for step in rise[1:])
    # The rise action covers the frames before the fall action starts; the fall action then
    # shows the rest of the rise animation and the fall animation until touchdown.
    svc_rise = plan.rise_frames + plan.turn_frames
    air = len(plan.arc.heights)
    assert rise_poses == svc_poses(fighter, anims[0], plan.rise_frames)
    assert fall_poses == (svc_poses(fighter, anims[0], svc_rise)[plan.rise_frames:]
                          + svc_poses(fighter, anims[1], air - svc_rise))
    commands, frame = {}, 0
    for step in fall:
        if step['command']:
            commands[frame] = command(step)
        frame += step['duration']
    assert commands == {at: (speed * stride, vy, ay) for at, vy, stride in plan.fall}
    assert rise[-1]['control_a'] & S.END_HOLD and fall[-1]['control_a'] & S.END_HOLD
    boxes = {box[0] for step in rise + fall for box in step['boxes'].values()}
    assert boxes == {C.BOX_KIND_HURT_AIR}


@pytest.mark.parametrize('table_id,rise_action,fall_action,anims,sign,ratio', [
    (19, C.ACT_HOP_RISE_N, C.ACT_HOP_FALL_N, (0x04, 0x05), 0, (1, 1)),
    (19, C.ACT_HOP_RISE_F, C.ACT_HOP_FALL_F, (0x04, 0x05), 1, (1, 1)),
    (19, C.ACT_HOP_RISE_B, C.ACT_HOP_FALL_B, (0x04, 0x05), -1, (1, 1)),
    (18, C.ACT_HOP_RISE_F, C.ACT_HOP_FALL_F, (0x04, 0x05), 1, (1, 1)),
    (18, C.ACT_HOP_RISE_B, C.ACT_HOP_FALL_B, (0x04, 0x05), -1, (1, 1)),
    (20, C.ACT_HOP_RISE_F, C.ACT_HOP_FALL_F, (0x08, 0x09), 1, (1, 1)),
    (20, C.ACT_HOP_RISE_B, C.ACT_HOP_FALL_B, (0x0C, 0x0D), -1, (1, 1)),
    (19, C.ACT_HYPER_HOP_RISE_F, C.ACT_HYPER_HOP_FALL_F, (0x08, 0x09), 1, (3, 2)),
])
def test_hops_follow_stock_rules_with_the_jump_poses_compressed(table_id, rise_action, fall_action, anims, sign, ratio):
    fighter = replace(jump_fighter(), table_id=table_id)
    jump = J.svc_jump_plan(fighter.jump_rise, fighter.jump_gravity)
    launch, gravity = STOCK_JUMP.king_hop if table_id == 18 else (jump.launch * 3 // 4, fighter.jump_gravity)
    hop = J.hop_plan(launch, gravity, STOCK_JUMP.fall_rise)
    actions = J.compile_jump_actions(fighter, STOCK_JUMP)
    speed = sign * ((fighter.walk_speed >> 8) * ratio[0] // ratio[1])
    rise, rise_poses = frames_of(actions[rise_action])
    fall, fall_poses = frames_of(actions[fall_action])
    assert command(rise[0]) == (speed, hop.launch, -(gravity >> 4))
    assert command(fall[0]) == (speed, STOCK_JUMP.fall_rise, -(gravity >> 4))
    assert len(rise_poses) == hop.rise_frames
    assert len(fall_poses) == len(hop.arc.heights) - hop.rise_frames
    svc_rise = jump.rise_frames + jump.turn_frames
    svc_fall = len(jump.arc.heights) - svc_rise
    assert rise_poses == retimed_poses(fighter, anims[0], svc_rise, len(rise_poses))
    assert fall_poses == retimed_poses(fighter, anims[1], svc_fall, len(fall_poses))


def test_round_tables_install_every_jump_state_with_its_native_handler():
    import round_fighter
    from pushbox_fixture import GROUND_REFERENCE
    import match_install as match

    fighter = jump_fighter()
    handlers_blob, _ = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    handlers = [int.from_bytes(handlers_blob[i:i + 4], 'big') for i in range(0, len(handlers_blob), 4)]
    matrix = C.build_universal_state_matrix()
    for state in J.JUMP_STATES:
        assert matrix[state].status is C.MappingStatus.VERIFIED
        assert handlers[state] == matrix[state].canonical_handler
    assert len(handlers) == match.STATE_ENTRIES


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
def test_trio_jump_comes_from_the_svc_jump_table():
    rom = E.load_svc_rom(SVC_PROGRAM)
    for table_id in (19, 20, 18):
        address = E.SVC_JUMP_TABLE + table_id * 8
        fighter = E.extract_fighter(rom, table_id, max_anim_id=0x18)
        assert fighter.jump_rise == int.from_bytes(rom[address:address + 4], 'big')
        assert fighter.jump_gravity == int.from_bytes(rom[address + 4:address + 8], 'big')
        # Every trio jump compiles within the stated precision.
        J.svc_jump_plan(fighter.jump_rise, fighter.jump_gravity)


def _class_program(words):
    program = bytearray(0x20000)
    struct.pack_into('>L', program, C.FIGHTER_EFFECT_TABLES + 4 * 0xD, 0x1F000)
    struct.pack_into(f'>{len(words)}H', program, 0x1F000, *words)
    return bytes(program)


def test_a_fighter_class_word_resolves_to_the_effect_that_fighter_plays():
    program = _class_program([0x0011] * (C.FIGHTER_EFFECT_LAST_ID + 1))
    program = program[:0x1F002] + (0x0022).to_bytes(2, 'big') + program[0x1F004:]
    assert C.fighter_effect(program, 0x310D, 0) == 0x0011
    assert C.fighter_effect(program, 0x310D, 1) == 0x0022
    # A direct effect is already what plays.
    assert C.fighter_effect(program, 0x0123, 1) == 0x0123


def test_a_fighter_class_word_beyond_the_stock_ids_is_refused_because_it_plays_nothing():
    program = _class_program([0x0011] * (C.FIGHTER_EFFECT_LAST_ID + 1))
    with pytest.raises(ValueError, match='plays nothing'):
        C.fighter_effect(program, 0x310D, C.FIGHTER_EFFECT_LAST_ID + 1)


@pytest.mark.skipif(not STOCK_PROGRAM.exists(), reason='stock KOF 2003 program not found in private/')
def test_stock_jump_reference_reads_the_shared_stock_timing_and_sounds():
    program = STOCK_PROGRAM.read_bytes()
    stock = C.stock_jump_motion(program)
    ash = C.stock_action_steps(program, 0, C.ACT_JUMP_RISE_NEUTRAL)[0]
    # The reference is the effect Ash's word plays, which the trio's own ids could not reach.
    assert stock.takeoff_sound == C.fighter_effect(program, ash['sound'], 0) != ash['sound']
    assert stock.takeoff_sound >> 12 == stock.landing_sound >> 12 == 0
    assert stock.prejump_frames > 0 and stock.landing_frames > 0
    # Ash, like most stock fighters, gives every variant the neutral timing and effects.
    assert C._stock_fighter_jump(program, 0).variants_match


def _fighter_jump(**changes):
    base = C.StockFighterJump(prejump_frames=5, landing_frames=2, takeoff_sound=0x1111, landing_sound=0x2222,
                              jump=(0x200, 0x800, -0x400), fall=(0, -0x400), hop=(0x200, 0x600, -0x400),
                              hyper=(0x300, 0x800, -0x400), hyper_hop=(0x300, 0x600, -0x400))
    return replace(base, **changes)


def test_stock_jump_reference_takes_majorities_and_checks_kof_rules():
    fighters = [_fighter_jump()] * 30 + [_fighter_jump(prejump_frames=3, landing_sound=0x3333)] * 5
    stock = C.stock_jump_from_fighters(fighters)
    assert stock == C.StockJump(5, 2, 0x1111, 0x2222, 0)
    broken = [_fighter_jump(hop=(0x200, 0x700, -0x400))] * 20 + [_fighter_jump()] * 15
    with pytest.raises(ValueError):
        C.stock_jump_from_fighters(broken)
    split = [_fighter_jump()] * 18 + [_fighter_jump(landing_frames=3)] * 18
    with pytest.raises(ValueError):
        C.stock_jump_from_fighters(split)


def test_stock_jump_reference_requires_every_variant_to_share_the_neutral_timing_and_sounds():
    # The hop, hyper jump and hyper hop reuse the neutral jump's prejump, landing and effects, so
    # most stock fighters must give every variant the same ones.
    uneven = [_fighter_jump(variants_match=False)] * 20 + [_fighter_jump()] * 15
    with pytest.raises(ValueError, match='variant'):
        C.stock_jump_from_fighters(uneven)
