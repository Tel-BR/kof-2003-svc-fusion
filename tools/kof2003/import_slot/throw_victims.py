"""Received grabs (ticket 13): stock KOF 2003 throw victims, drawn the KOF way with the trio's own reactions.

Mechanics are stock KOF 2003. A victim state handler ($140-$22F) sets a reaction number and runs the
shared reaction-script runner $03F572, whose script plays the victim actions (for Kyo's close throw:
$28C, then knockdown bounce/settle $1C3/$1C4 and wake-up $0D7). Each victim step keeps its stock
duration, its command (the attacker-relative placement $04 while held), its flags and its end
control and any defensive boxes required for follow-up hits. The victim steps stay silent.

Drawings follow KOF 2003's own method. Stock KOF draws 98% of its 1,645 victim steps with the
victim's ordinary reaction frames (hit-reel, knockdown, lying), sometimes mirrored or upside down.
throw_victim_layout.py (generated from the stock program) names, for every step, the stock reaction
action and step it reuses and the flips. Here each step draws the imported fighter's frame of that
same reaction, which the hit-reaction and knockdown stages already compile from SVC, with the same
flips. Mirroring uses frame bit 12. Imported frames carry no bit 13 (ADR 0009): the frame directory
gets a copy stored upside down. Align the copy to the stock frame after the renderer applies any
reflections. The few throw-only steps take an SVC universal victim pose chosen by posture group
(THROW_ONLY_POSES).
Every fighter with the basic reactions gets every received grab from these tables.

Throw escape: the victim's $0D0/$0D1 (action $05D, stock 32f and sound) draws SVC's universal
escaping-victim animation $04C (handler $026CE6), retimed to KOF.

Zero copyrighted game data: holds only ids, addresses and compilation logic.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from typing import Dict, List, Mapping, Optional, Tuple

import hit_reactions as hits
import kof_compiler as compiler
import svc_extract as E
import svc_solo_slice as S
import throw_victim_layout as layout

THROW_VICTIM_STATES: Dict[int, Tuple[int, str, Tuple[int, ...]]] = {
    state: (handler, name, actions) for state, handler, name, actions in layout.THROW_VICTIM_STATES
}
THROW_VICTIM_STEPS = layout.THROW_VICTIM_STEPS
KOF_FLIP_V = 0x2000

# Throw-only victim steps (no stock reaction frame) -> SVC universal victim pose of the same posture
# group (SVC palette, ticket 13; representatives without donor differences). Decided by the agent
# from the stock contact sheets, for the owner's review in the clips:
THROW_ONLY_POSES: Dict[int, int] = {
    0x2E4: 0x19C,  # Mary: victim lying face up under a leg lock -> P12 lying face up
    0x2E5: 0x19C,  # Mary: same hold, mirrored -> P12 lying face up
    0x324: 0x1A0,  # Mukai/Adelheid: victim held upright, slightly lifted -> P01 standing held
    0x33F: 0x1A0,  # Mukai/Adelheid: victim held standing (petrified) -> P01 standing held
    0x340: 0x1A0,  # Mukai/Adelheid: same, alternating with hit-reel frames -> P01 standing held
}
# Stock reaction a few victims reuse that the imported fighters do not install (guard-crush reel
# $22F, 5 steps) -> the installed reaction drawn instead.
SOURCE_SUBSTITUTES: Dict[int, int] = {0x22F: 0x182}

ESCAPE_STATES: Tuple[Tuple[int, int, str], ...] = (
    (0x0D0, 0x03D996, 'Throw Escape (C)'),
    (0x0D1, 0x03D9E2, 'Throw Escape (D)'),
)
ESCAPE_ACTION = 0x05D
SVC_ESCAPE_ANIMATION = 0x04C
WIRE_KNOCKDOWN_STATE = 0x130  # ends some victim scripts; plays $234, already compiled for $0DD
# Every state this module installs (its actions compile here or already exist).
INSTALLED_STATES: Tuple[int, ...] = (*THROW_VICTIM_STATES, *(state for state, _, _ in ESCAPE_STATES),
                                     WIRE_KNOCKDOWN_STATE)


@dataclass(frozen=True)
class StockFrame:
    """Where stock KOF draws one victim step: its layers as (frame word, x, y, tile columns, tile rows)."""
    layers: Tuple[Tuple[int, int, int, int, int], ...]


@dataclass(frozen=True)
class VictimStep:
    """One stock KOF 2003 throw-victim step (most common across the stock fighters)."""
    duration: int
    command: int
    operands: bytes
    flags: bytes
    end_control: int
    frame: Optional[StockFrame] = None  # None: no stock geometry (synthetic fixtures), nothing to align to
    boxes: Tuple[Tuple[int, bytes], ...] = ()
    box_mask: int = 0


@dataclass(frozen=True)
class EscapeProfile:
    duration: int
    flags: bytes
    first_command: int
    first_operands: bytes
    sound: Optional[int]
    end_control: int


@dataclass(frozen=True)
class StockThrowVictims:
    actions: Mapping[int, Tuple[VictimStep, ...]]
    escape: Optional[EscapeProfile] = None


def _signature(steps: list[dict]) -> Tuple[VictimStep, ...]:
    return tuple(VictimStep(step['duration'], step['command'], step['operands'], step['flags'],
                            step['control_a'] & 0xF0) for step in steps)


def _stock_frame(program: bytes, fighter: int, step: dict) -> StockFrame:
    """The frame geometry of one stock step: every layer's word, offsets and tile size."""
    base = S.FRAME_DIRECTORIES + S.long(program, S.FRAME_DIRECTORIES + 4 * fighter)
    layers = []
    for word, x, y in step['layers']:
        record = base + 2 * S.word(program, base + 2 * (word & 0x3FF))
        layers.append((word, x, y, program[record + 2], program[record + 3]))
    return StockFrame(tuple(layers))


def stock_throw_victims(program: bytes) -> StockThrowVictims:
    """Read every victim choreography and the escape from stock KOF 2003.

    A few victims carry their own timing for some choreographies (11 of 201 have no strict
    majority); the most common one wins, as for every victim KOF draws with the shared table.
    """
    actions = {}
    for action in THROW_VICTIM_STEPS:
        scripts = {fighter: compiler.stock_action_steps(program, fighter, action)
                   for fighter in compiler.STOCK_FIGHTER_IDS}
        counts = Counter(_signature(steps) for steps in scripts.values())
        common = counts.most_common(1)[0][0]
        # Geometry comes from the first stock fighter that carries the most common choreography.
        reference = next(fighter for fighter, steps in scripts.items() if _signature(steps) == common)
        actions[action] = tuple(replace(step, frame=_stock_frame(program, reference, raw),
                                        boxes=tuple(sorted(raw['boxes'].items())), box_mask=raw['mask'])
                                for step, raw in zip(common, scripts[reference]))
    escapes = Counter()
    for fighter in compiler.STOCK_FIGHTER_IDS:
        steps = compiler.stock_action_steps(program, fighter, ESCAPE_ACTION)
        escapes[EscapeProfile(sum(step['duration'] for step in steps), steps[0]['flags'],
                              steps[0]['command'], steps[0]['operands'], steps[0]['sound'],
                              steps[-1]['control_a'] & 0xF0)] += 1
    return StockThrowVictims(actions, escapes.most_common(1)[0][0])


def reaction_animations() -> Dict[int, Tuple[int, ...]]:
    """KOF reaction action -> the SVC animations its imported script is compiled from (round_fighter order)."""
    out: Dict[int, Tuple[int, ...]] = {}
    for action in compiler.KO_FALL_AIR_ACTIONS:
        out[action] = (0x11B, 0x11F)
    for action in compiler.KO_FALL_BOUNCE_ACTIONS:
        out[action] = (0x135, 0x139)
    for action in compiler.KO_FALL_SETTLE_ACTIONS:
        out[action] = (0x148,)
    out[compiler.ACT_KO_LIE_ALT] = (0x148,)
    for spec in hits.GROUND_HIT_SPECS:
        out[spec.action] = (spec.svc_anim,)
    for spec in hits.AIR_HIT_SPECS:
        out[spec.air_action] = (spec.svc_launch, spec.svc_flip)
        out[spec.land_action] = (spec.svc_land,)
    for spec in hits.KNOCKDOWN_SPECS:
        if spec.air_action != spec.settle_action:
            out[spec.air_action] = tuple(spec.svc_air_anims)
        for action, anims in zip(spec.bounce_actions, spec.svc_bounce_anims):
            out[action] = tuple(anims)
        out[spec.settle_action] = tuple(spec.svc_settle_anims)
    out[compiler.ACT_WAKEUP_1] = (0x48,)
    out[compiler.ACT_WAKEUP_2] = (0x49,)
    out[compiler.ACT_DIZZY_LOOP] = (0x47,)
    out[compiler.ACT_TECH_ROLL] = (0x45,)
    return out


REACTION_ANIMATIONS = reaction_animations()


def _frame_records(fighter: E.FighterData, step: E.ScriptStep) -> List[E.PoseRecord]:
    index = step.record_index if step.record_index is not None else 0
    records = [fighter.records[index]]
    while records[-1].chain_layer and len(records) < 3 and index + 1 < len(fighter.records):
        index += 1
        records.append(fighter.records[index])
    return records


def _frames(fighter: E.FighterData, anims: Tuple[int, ...]) -> List[E.ScriptStep]:
    return [step for anim in anims for step in fighter.animations[anim].steps if step.is_frame]


def _frame_dims(fighter: E.FighterData, step: E.ScriptStep) -> Tuple[int, int]:
    """(tile columns, tile rows) of a script frame's first pose; (0, 0) when the fighter has no sizes."""
    pose = fighter.records[step.record_index if step.record_index is not None else 0].pose_num
    if pose >= len(fighter.pose_cols) or pose >= len(fighter.pose_rows):
        return 0, 0
    return fighter.pose_cols[pose], fighter.pose_rows[pose]


def pick_frame_index(dims: List[Tuple[int, int]], target: int, horizontal: bool) -> int:
    """The frame to draw: the one at the same point in time, unless its orientation (wider than tall, or
    not) differs from the stock frame's. Then the nearest frame of the stock orientation, earlier first.

    SVC's reactions run longer or shorter than KOF's, so picking by time alone drew a standing frame where
    KOF lies down (633 of 4,854 steps for the trio), the victim turned 90 degrees. Sizes unknown, or no frame
    of that orientation in the animation: the time choice stands.
    """
    if not dims or not 0 <= target < len(dims) or 0 in dims[target]:
        return target
    matches = [i for i, (cols, rows) in enumerate(dims) if 0 not in (cols, rows) and (cols > rows) == horizontal]
    if not matches or (target in matches):
        return target
    return min(matches, key=lambda i: (abs(i - target), i))


def _layer_bounds(layers, dims) -> Tuple[int, int, int, int]:
    """Drawn bounds (left, bottom, right, top) in pixels relative to the object."""
    boxes = []
    for (word, x, y), (cols, rows) in zip(layers, dims):
        width, height = 16 * cols, 16 * rows
        # The renderer reflects the whole rectangle, with a one-pixel correction
        # on each reflected axis. Stock layers can still carry the vertical bit.
        left = 1 - 2 * x - width if word & compiler.KOF_FLIP_H else 2 * x
        bottom = 1 - 2 * y if word & KOF_FLIP_V else 2 * y - height
        boxes.append((left, bottom, left + width, bottom + height))
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def align_layers(layers: List[Tuple[int, int, int]], dims: List[Tuple[int, int]],
                 stock: StockFrame) -> List[Tuple[int, int, int]]:
    """Move a step's imported layers, all by the same amount, so the drawing stands where stock KOF draws it.

    KOF places a victim frame by the step's attacker-relative command plus the frame's own offsets. SVC frames
    have other sizes and anchors, so their own offsets landed up to 152 px away (the owner's 90-degree
    sprites). The rule: same center column and same floor line as the stock frame, to within 1 px.
    """
    want = _layer_bounds([layer[:3] for layer in stock.layers], [layer[3:] for layer in stock.layers])
    have = _layer_bounds(layers, dims)
    shift_x = round(((want[0] + want[2]) - (have[0] + have[2])) / 4)  # center column, in offset units
    shift_y = round((want[1] - have[1]) / 2)                          # floor line, in offset units
    return [(word, max(-128, min(127, x + (-shift_x if word & compiler.KOF_FLIP_H else shift_x))),
             max(-128, min(127, y + shift_y))) for word, x, y in layers]


def step_records(fighter: E.FighterData, action: int, index: int) -> List[E.PoseRecord]:
    """The imported fighter's pose records for one victim step, flips applied (not yet upright-copied)."""
    source = THROW_VICTIM_STEPS[action][index]
    if source is None:
        frames = _frames(fighter, (THROW_ONLY_POSES[action],))
        return _frame_records(fighter, frames[0])
    src_action, src_step, src_steps, mirrored, upside_down, horizontal = source
    src_action = SOURCE_SUBSTITUTES.get(src_action, src_action)
    if src_action not in REACTION_ANIMATIONS:
        raise ValueError(f'victim action ${action:03X} step {index} reuses ${src_action:03X}, '
                         f'which the imported fighters do not install')
    frames = _frames(fighter, REACTION_ANIMATIONS[src_action])
    # The imported reaction has its own frame count: take the frame at the same point in time.
    target = min(len(frames) - 1, src_step * len(frames) // src_steps)
    frame = frames[pick_frame_index([_frame_dims(fighter, step) for step in frames], target, horizontal)]
    return [replace(record, h_flip=record.h_flip ^ mirrored, v_flip=record.v_flip ^ upside_down)
            for record in _frame_records(fighter, frame)]


def victim_layer(record: E.PoseRecord, fighter: E.FighterData, upright: Dict[int, int], *,
                 upside_down: bool) -> Tuple[int, int, int]:
    """KOF layer of a victim step's record; a victim turned upside down is turned over in place."""
    if not upside_down:
        return compiler.kof_layer(record, fighter, upright)
    # step_records toggled v_flip: undo it to read the frame's own upright placement.
    original = replace(record, v_flip=not record.v_flip)
    if original.v_flip:
        # An SVC pose already drawn upside down turns back upright: its plain frame, same box.
        word, x, y = compiler.kof_layer(original, fighter, upright)
        return (word & ~0x3FF) | (record.pose_num & 0x3FF), x, y
    word, x, y = compiler.kof_layer(original, fighter, upright)
    return (word & ~0x3FF) | upright[record.pose_num], x, y


def upside_down_poses(fighter: E.FighterData) -> frozenset:
    """Poses that victim steps draw upside down: they need ADR 0009 upright copies."""
    cached = fighter.__dict__.get('_victim_upside_down')
    if cached is None:
        poses = set()
        for action, steps in THROW_VICTIM_STEPS.items():
            for index in range(len(steps)):
                try:
                    records = step_records(fighter, action, index)
                except (KeyError, IndexError):  # a fighter without that reaction (synthetic fixtures)
                    continue
                poses.update(record.pose_num for record in records if record.v_flip)
        cached = frozenset(poses)
        fighter.__dict__['_victim_upside_down'] = cached
    return cached


def upright_frames(fighter: E.FighterData) -> Dict[int, int]:
    """svc_extract.upright_frames plus the poses received grabs draw upside down."""
    return E.upright_frames(fighter, extra=upside_down_poses(fighter))


def compile_victim_action(fighter: E.FighterData, action: int, stock: Tuple[VictimStep, ...]) -> bytes:
    """One victim action: stock KOF timing, placement and flags; the fighter's reaction frames, KOF flips."""
    sources = THROW_VICTIM_STEPS[action]
    if len(sources) != len(stock):
        raise ValueError(f'victim action ${action:03X} has {len(stock)} stock steps but '
                         f'{len(sources)} frame sources')
    upright = upright_frames(fighter)
    out = []
    for index, step in enumerate(stock):
        records = step_records(fighter, action, index)
        layers = [victim_layer(record, fighter, upright, upside_down=bool(sources[index] and sources[index][4]))
                  for record in records]
        if step.frame is not None and fighter.pose_cols:
            dims = [(fighter.pose_cols[record.pose_num], fighter.pose_rows[record.pose_num]) for record in records]
            if all(0 not in dim for dim in dims):
                layers = align_layers(layers, dims, step.frame)
        boxes = dict(step.boxes)
        out.append(S.encode_step(dict(
            duration=step.duration, mask=step.box_mask, flags=step.flags, layers=layers,
            control_a=step.end_control if index == len(stock) - 1 else 0x00,
            boxes=boxes, sound=None,
            command=step.command, operands=step.operands)))
    return b''.join(out)


def _retime_total(steps: list[dict], target: int, label: str) -> None:
    """Fit the steps to the stock total, one frame at a time from the longest step (each keeps 1f)."""
    if not len(steps) <= target <= 255 * len(steps):
        raise ValueError(f'{label}: cannot fit {len(steps)} steps into {target}f')
    while sum(step['duration'] for step in steps) != target:
        grow = sum(step['duration'] for step in steps) < target
        pick = (min if grow else max)(range(len(steps)), key=lambda i: (steps[i]['duration'], -i))
        steps[pick]['duration'] += 1 if grow else -1


def compile_escape_action(fighter: E.FighterData, profile: EscapeProfile) -> bytes:
    """Throw escape ($05D): SVC $04C drawings, stock KOF duration, flags, first command and sound."""
    raw = compiler.compile_animation_to_step_script(
        fighter.animations[SVC_ESCAPE_ANIMATION], fighter, ESCAPE_ACTION, sound_map={},
        stop_motion=True, drop_unmapped_boxes=True)
    steps = S.decode_script(raw, 0)
    _retime_total(steps, profile.duration, f'{fighter.name} ${ESCAPE_ACTION:03X}')
    hits._clear_boxes(steps)
    for index, step in enumerate(steps):
        step['flags'] = profile.flags
        step['sound'] = profile.sound if index == 0 else None
        step['command'], step['operands'] = ((profile.first_command, profile.first_operands)
                                             if index == 0 else (compiler.CMD_NONE, b''))
    hits._apply_end_control(steps, profile.end_control)
    return b''.join(S.encode_step(step) for step in steps)


def compile_throw_victim_actions(fighter: E.FighterData,
                                 stock: Optional[StockThrowVictims]) -> Dict[int, bytes]:
    if stock is None:
        raise ValueError('the stock reference has no throw victims')
    actions = {action: compile_victim_action(fighter, action, stock.actions[action])
               for action in THROW_VICTIM_STEPS}
    if stock.escape is not None:
        actions[ESCAPE_ACTION] = compile_escape_action(fighter, stock.escape)
    return actions
