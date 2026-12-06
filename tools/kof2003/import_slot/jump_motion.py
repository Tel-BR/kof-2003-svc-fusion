"""Jumps for imported fighters (Basic Combat 04): SVC's arc played with KOF 2003 commands.

SVC moves a jumping fighter by its speed and then takes gravity off the speed, every frame
(SVC_JUMP_TABLE). On the frame the speed turns negative SVC switches to the fall animation
and runs that frame's movement twice, so the apex frame moves two steps in both x and y.

KOF 2003 sets a jump's speed with a step command (CMD_JUMP_ARC, CMD_JUMP_ARC_X): on that frame
the fighter rises by the command's speed less half the gravity, and by gravity less on every
later frame. The air handler starts the fall action on the first frame whose pending speed is
below one pixel, which can come before SVC's apex. The fall action therefore keeps showing the
rise animation until SVC's apex, and three of its steps set the speed again: when it starts,
on the apex (with the horizontal speed doubled) and after it. With 8.8 commands every arc lands
on the same frame as SVC's and within a sixteenth of a pixel of it.

KOF's own jumps follow the stock program instead (StockJump): takeoff and landing length and
sounds for every jump, and the hop and hyper hop, which SVC does not have, by KOF's rules with
the jump's poses compressed into their shorter flight.

Zero game data: holds only algorithms and the stock command layout.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from itertools import product
from typing import Dict, List, Mapping, Optional, Tuple

import kof_compiler as C
import svc_extract as E
import svc_solo_slice as S

JUMP_STATES = range(0x008, 0x023)
ONE_PIXEL = 0x10000
PRECISION = 0x1000          # largest height difference from SVC's arc, 16.16
MAX_AIR_FRAMES = 1000

AIR_VARIANTS = {
    C.H_JUMP_AIR: 'jump',
    C.H_SUPER_JUMP_AIR: 'hyper',
    C.H_SHORT_HOP_AIR: 'hop',
    C.H_HYPER_HOP_AIR: 'hyper-hop',
}
LANDING_HANDLERS = {C.H_JUMP_LAND, C.H_SUPER_JUMP_LAND, C.H_SHORT_HOP_LAND, C.H_HYPER_HOP_LAND}
DIRECTIONS = (0, 1, -1)     # neutral, forward, back: the order of every jump row group
CHUN_LI_SVC_TABLE = 18


@dataclass(frozen=True)
class Arc:
    heights: Tuple[int, ...]    # 16.16 height on each frame from takeoff to touchdown (0)
    strides: Tuple[int, ...]    # horizontal steps on each of those frames
    rise_frames: int            # frames before the fall: SVC's rise animation or KOF's rise action


@dataclass(frozen=True)
class JumpPlan:
    launch: int                 # 8.8 speed of the rise action's command
    fall: Tuple[Tuple[int, int, int], ...]  # fall action (frame, 8.8 speed, stride) commands
    rise_frames: int            # frames of the rise action
    turn_frames: int            # frames of the fall action that still show the rise animation
    arc: Arc                    # what KOF 2003 plays


def svc_arc(rise: int, gravity: int) -> Arc:
    """The donor's jump: per-frame heights from takeoff to touchdown, as SVC moves them."""
    y, speed, heights, strides, turn = 0, rise, [], [], None
    while len(heights) < MAX_AIR_FRAMES:
        y, speed, stride = y + speed, speed - gravity, 1
        if turn is None and speed < 0:
            turn = len(heights)
            y, speed, stride = y + speed, speed - gravity, 2
        strides.append(stride)
        if y <= 0:
            heights.append(0)
            return Arc(tuple(heights), tuple(strides), turn)
        heights.append(y)
    raise ValueError('the jump never lands')


def kof_arc(launch: int, gravity: int, fall: Mapping[int, Tuple[int, int]]) -> Arc:
    """KOF 2003 playing a rise command and fall-action commands {frame: (speed, stride)}."""
    y, pending, stride, heights, strides, turn = 0, 0, 1, [], [], None
    while len(heights) < MAX_AIR_FRAMES:
        if not heights:
            speed = (launch << 8) - gravity // 2
        else:
            speed = pending
            if turn is None and pending < ONE_PIXEL:
                turn = len(heights)
            if turn is not None and len(heights) - turn in fall:
                rise, stride = fall[len(heights) - turn]
                speed = (rise << 8) - gravity // 2
        y, pending = y + speed, speed - gravity
        strides.append(stride)
        # KOF 2003 stays airborne only while the pixel height is positive, and clears only a
        # negative height: a fall that ends inside the first pixel lands there and keeps it.
        if y < ONE_PIXEL:
            heights.append(max(y, 0))
            if turn is None:
                raise ValueError('the jump lands before it falls')
            return Arc(tuple(heights), tuple(strides), turn)
        heights.append(y)
    raise ValueError('the jump never lands')


def gravity_operand(gravity: int) -> int:
    """The stock ay operand for a 16.16 gravity; refuses one KOF cannot hold."""
    if not 0 < gravity < 0x80000 or gravity & 0xF:
        raise ValueError(f'gravity 0x{gravity:X} is not a KOF 2003 jump gravity')
    return -(gravity >> 4)


def _operand_choices(speed: int, gravity: int) -> Tuple[int, ...]:
    exact = speed + gravity // 2
    return tuple(sorted({exact >> 8, -(-exact >> 8)}))


def svc_jump_plan(rise: int, gravity: int) -> JumpPlan:
    """Commands that make KOF 2003 play SVC's jump; refuses one it cannot match."""
    gravity_operand(gravity)
    if not 0 < rise < 0x800000:
        raise ValueError(f'jump speed 0x{rise:X} is not a KOF 2003 jump speed')
    target = svc_arc(rise, gravity)
    launch = (rise + gravity // 2 + 0x7F) >> 8
    rise_frames = kof_arc(launch, gravity, {0: (0, 1)}).rise_frames
    turn = target.rise_frames - rise_frames
    if turn < 0 or len(target.heights) < target.rise_frames + 3:
        raise ValueError('the donor jump turns before KOF 2003 can start its fall action')
    moves = [b - a for a, b in zip((0,) + target.heights, target.heights)]
    frames = ([0] if turn else []) + [turn, turn + 1]
    choices = [_operand_choices(moves[rise_frames + frame], gravity) for frame in frames]
    strides = {frame: target.strides[rise_frames + frame] for frame in frames}
    best: Optional[Tuple[int, Tuple[Tuple[int, int, int], ...], Arc]] = None
    for speeds in product(*choices):
        fall = tuple((frame, speed, strides[frame]) for frame, speed in zip(frames, speeds))
        arc = kof_arc(launch, gravity, {frame: (speed, stride) for frame, speed, stride in fall})
        if (len(arc.heights), arc.strides, arc.rise_frames) != (len(target.heights), target.strides, rise_frames):
            continue
        error = max(abs(a - b) for a, b in zip(arc.heights, target.heights))
        if best is None or error < best[0]:
            best = (error, fall, arc)
    if best is None or best[0] > PRECISION:
        raise ValueError('KOF 2003 commands cannot play the donor jump closely enough')
    return JumpPlan(launch, best[1], rise_frames, turn, best[2])


def hop_plan(launch: int, gravity: int, fall_rise: int) -> JumpPlan:
    """A stock-style jump: one rise command, and the stock fall command when it turns."""
    gravity_operand(gravity)
    arc = kof_arc(launch, gravity, {0: (fall_rise, 1)})
    return JumpPlan(launch, ((0, fall_rise, 1),), arc.rise_frames, 0, arc)


# -----------------------------------------------------------------------------
# Step scripts
# -----------------------------------------------------------------------------
def _frames(fighter: E.FighterData, anim_id: int, action: int, kinds: Mapping[int, int],
            count: Optional[int] = None) -> List[dict]:
    """One decoded step per frame of an SVC animation, holding its last frame past the end.

    Jumps play the stock KOF effects (owner decision), so a donor sound or voice in a jump
    animation is refused rather than dropped: it needs its own decision.
    """
    anim = fighter.animations[anim_id]
    if any(step.opcode == E.OP_SOUND for step in anim.steps):
        raise ValueError(f'{fighter.name}: SVC jump animation 0x{anim_id:02X} has a donor sound')
    script = C.compile_animation_to_step_script(anim, fighter, action, loop=False, sound_map={}, box_kinds=kinds)
    frames = [dict(step, duration=1) for step in S.decode_script(script, 0) for _ in range(step['duration'])]
    if count is None:
        return frames
    return (frames + [frames[-1]] * count)[:count]


def _sample(frames: List[dict], count: int) -> List[dict]:
    """Proportional retiming: frame j of `count` shows the source frame at the same moment."""
    if count <= 0:
        raise ValueError('a retimed action needs at least one frame')
    return [frames[j * len(frames) // count] for j in range(count)]


def _encode(frames: List[dict], commands: Mapping[int, Tuple[int, bytes]],
            sounds: Mapping[int, int]) -> bytes:
    steps: List[dict] = []
    for index, frame in enumerate(frames):
        command, operands = commands.get(index, (C.CMD_NONE, b''))
        sound = sounds.get(index)
        look = (frame['layers'], sorted(frame['boxes'].items()), frame['mask'], frame['flags'])
        if steps and command == C.CMD_NONE and sound is None and steps[-1]['look'] == look:
            steps[-1]['duration'] += 1
            continue
        steps.append(dict(frame, look=look, duration=1, command=command, operands=operands, sound=sound,
                          control_b=(0x80 if sound is not None else 0) | command,
                          control_a=frame['mask'] & 0x0F))
    steps[-1]['control_a'] |= C.END_HOLD
    for step in steps:
        if step['duration'] > 255:
            raise ValueError('a jump step is longer than 255 frames')
        del step['look']
    return b''.join(S.encode_step(step) for step in steps)


@dataclass(frozen=True)
class JumpKinematics:
    """Resolved launch, gravity and horizontal speeds for a fighter's four KOF jump variants."""
    jump: JumpPlan
    hop: HopPlan
    gravity: int
    hop_gravity: int
    walk: int
    hyper_walk: int


def fighter_jump_kinematics(fighter: E.FighterData, stock: C.StockJump) -> JumpKinematics:
    """Shared vertical and horizontal kinematics for jump actions and aerial normals."""
    gravity = fighter.jump_gravity
    jump = svc_jump_plan(fighter.jump_rise, gravity)
    hop_launch = jump.launch * C.HOP_RISE_RATIO[0] // C.HOP_RISE_RATIO[1]
    hop_gravity = gravity
    if fighter.table_id == CHUN_LI_SVC_TABLE:
        # King's original hop peaks at about 50 px with the stock median of 25 frames at 1 px or above.
        if stock.king_hop is None:
            raise ValueError("Chun-Li's short hops require King's stock vertical reference")
        hop_launch, hop_gravity = stock.king_hop
    hop = hop_plan(hop_launch, hop_gravity, stock.fall_rise)
    walk = C.walk_velocity(fighter)
    hyper_walk = walk * C.HYPER_SPEED_RATIO[0] // C.HYPER_SPEED_RATIO[1]
    return JumpKinematics(jump=jump, hop=hop, gravity=gravity, hop_gravity=hop_gravity,
                          walk=walk, hyper_walk=hyper_walk)


def arc_command(speed: int, rise: int, gravity: int) -> Tuple[int, bytes]:
    ay = gravity_operand(gravity)
    if speed:
        return C.CMD_JUMP_ARC_X, struct.pack('>hhh', speed, rise, ay)
    return C.CMD_JUMP_ARC, struct.pack('>hh', rise, ay)


_arc_command = arc_command


def _rows(matrix: Mapping[int, C.UniversalStateSpec], handlers) -> List[C.UniversalStateSpec]:
    return [matrix[state] for state in JUMP_STATES if matrix[state].canonical_handler in handlers]


def compile_jump_actions(fighter: E.FighterData, stock: C.StockJump) -> Dict[int, bytes]:
    """Every prejump, air and landing action of KOF 2003's four jumps, from the donor's jump."""
    matrix = C.build_universal_state_matrix(svc_table_id=fighter.table_id)
    kin = fighter_jump_kinematics(fighter, stock)
    jump, hop = kin.jump, kin.hop
    gravity, hop_gravity = kin.gravity, kin.hop_gravity
    walk, hyper_walk = kin.walk, kin.hyper_walk
    svc_rise = jump.rise_frames + jump.turn_frames
    svc_fall = len(jump.arc.heights) - svc_rise
    actions: Dict[int, bytes] = {}

    stop = {0: (C.CMD_VELOCITY_ZERO, b'')}
    for spec in _rows(matrix, {C.H_PREJUMP}):
        action, anim = spec.actions[0], spec.svc_anim_ids[0]
        frames = _sample(_frames(fighter, anim, action, C.SVC_HURT_KINDS), stock.prejump_frames)
        actions[action] = _encode(frames, stop, {})
    for spec in _rows(matrix, LANDING_HANDLERS):
        action, anim = spec.actions[0], spec.svc_anim_ids[0]
        frames = _sample(_frames(fighter, anim, action, C.SVC_HURT_KINDS), stock.landing_frames)
        actions[action] = _encode(frames, stop, {0: stock.landing_sound})

    for handler, variant in AIR_VARIANTS.items():
        plan = hop if variant in ('hop', 'hyper-hop') else jump
        arc_gravity = hop_gravity if plan is hop else gravity
        speed = hyper_walk if variant in ('hyper', 'hyper-hop') else walk
        for direction, spec in zip(DIRECTIONS, _rows(matrix, {handler})):
            (rise_action, fall_action), (rise_anim, fall_anim) = spec.actions, spec.svc_anim_ids[:2]
            kinds = C.SVC_AIR_HURT_KINDS
            rise_source = _frames(fighter, rise_anim, rise_action, kinds, svc_rise)
            fall_source = _frames(fighter, fall_anim, fall_action, kinds, svc_fall)
            air = len(plan.arc.heights)
            if plan is jump:
                rise_frames = rise_source[:plan.rise_frames]
                fall_frames = rise_source[plan.rise_frames:] + fall_source
            else:
                rise_frames = _sample(rise_source, plan.rise_frames)
                fall_frames = _sample(fall_source, air - plan.rise_frames)
            vx = direction * speed
            actions[rise_action] = _encode(
                rise_frames, {0: _arc_command(vx, plan.launch, arc_gravity)}, {0: stock.takeoff_sound})
            actions[fall_action] = _encode(
                fall_frames, {frame: _arc_command(vx * stride, rise, arc_gravity)
                              for frame, rise, stride in plan.fall}, {})
    return actions
