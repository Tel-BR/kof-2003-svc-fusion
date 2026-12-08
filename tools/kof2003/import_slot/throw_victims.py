"""Received grabs (ticket 13): stock KOF 2003 throw victims drawn with SVC's universal victim poses.

Mechanics are stock KOF 2003. A victim state handler ($17C, $17D, ...) sets a reaction number and
runs the shared reaction-script runner $03F572, whose script plays the victim actions (for Kyo's
close throw: $28C, then knockdown bounce/settle $1C3/$1C4 and wake-up $0D7). Each victim action
step keeps its stock duration, its command $04 (the attacker-relative placement), its flags and its
end control; it is boxless and silent, as in 33/36 stock fighters.

Drawings come from SVC Chaos. In SVC the thrower drives the victim through universal single-frame
hold animations (ids around $178-$1C6, identical across donors), so a victim action maps step by
step onto a sequence of SVC victim poses. THROW_VICTIM_ACTIONS is that declarative table; each row
cites its evidence and must list exactly one pose per stock step. A future SVC import gets every
received grab from the same table with no per-fighter choice.

Zero copyrighted game data: holds only ids, addresses and compilation logic.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Dict, Mapping, Optional, Tuple

import kof_compiler as compiler
import svc_extract as E
import svc_solo_slice as S

THROW_VICTIM_STATES: Dict[int, Tuple[int, str, Tuple[int, ...]]] = {
    state: (handler, name, actions) for state, handler, name, actions in compiler.THROW_VICTIM_STATE_LAYOUT
}
THROW_VICTIM_ACTIONS: Dict[int, Tuple[Tuple[int, ...], str]] = dict(compiler.THROW_VICTIM_ACTION_LAYOUT)


@dataclass(frozen=True)
class VictimStep:
    """One stock KOF 2003 throw-victim step (majority across the stock fighters)."""
    duration: int
    command: int
    operands: bytes
    flags: bytes
    end_control: int


@dataclass(frozen=True)
class StockThrowVictims:
    actions: Mapping[int, Tuple[VictimStep, ...]]


def _signature(steps: list[dict]) -> Tuple[VictimStep, ...]:
    return tuple(VictimStep(step['duration'], step['command'], step['operands'], step['flags'],
                            step['control_a'] & 0xF0) for step in steps)


def stock_throw_victims(program: bytes) -> StockThrowVictims:
    """Read every tabled victim action from stock KOF 2003; the majority choreography wins."""
    actions = {}
    for action in THROW_VICTIM_ACTIONS:
        counts = Counter(_signature(compiler.stock_action_steps(program, fighter, action))
                         for fighter in compiler.STOCK_FIGHTER_IDS)
        steps, count = counts.most_common(1)[0]
        if 2 * count <= sum(counts.values()):
            raise ValueError(f'no majority choreography for victim action ${action:03X}')
        actions[action] = steps
    return StockThrowVictims(actions)


def _pose_layers(fighter: E.FighterData, pose: int, action: int) -> list[Tuple[int, list]]:
    """(duration, layers) for every frame of one SVC victim pose."""
    if pose not in fighter.animations:
        raise ValueError(f'{fighter.name} has no SVC victim pose ${pose:03X}')
    raw = compiler.compile_animation_to_step_script(
        fighter.animations[pose], fighter, action, sound_map={}, stop_motion=True,
        drop_unmapped_boxes=True)
    return [(step['duration'], step['layers']) for step in S.decode_script(raw, 0)]


def compile_victim_action(fighter: E.FighterData, action: int, stock: Tuple[VictimStep, ...],
                          poses: Tuple[int, ...]) -> bytes:
    """Compile one victim action: stock KOF timing, placement and flags; SVC pose drawings."""
    if len(poses) != len(stock):
        raise ValueError(f'victim action ${action:03X} has {len(stock)} stock steps but '
                         f'{len(poses)} SVC poses')
    out = []
    for index, (step, pose) in enumerate(zip(stock, poses)):
        frames = _pose_layers(fighter, pose, action)
        # A multi-frame SVC pose plays its own frame timing inside the KOF step; the last frame
        # takes what is left. The placement command repeats on each piece (it is idempotent).
        pieces, left = [], step.duration
        for frame_index, (duration, layers) in enumerate(frames):
            if left <= 0:
                break
            take = left if frame_index == len(frames) - 1 else min(duration, left)
            pieces.append((take, layers))
            left -= take
        for piece_index, (duration, layers) in enumerate(pieces):
            last = index == len(stock) - 1 and piece_index == len(pieces) - 1
            out.append(S.encode_step(dict(
                duration=duration, mask=0x00, flags=step.flags, layers=layers,
                control_a=step.end_control if last else 0x00, boxes={}, sound=None,
                command=step.command, operands=step.operands)))
    return b''.join(out)


def compile_throw_victim_actions(fighter: E.FighterData,
                                 stock: Optional[StockThrowVictims]) -> Dict[int, bytes]:
    if stock is None:
        raise ValueError('the stock reference has no throw victims')
    return {action: compile_victim_action(fighter, action, stock.actions[action], poses)
            for action, (poses, _evidence) in THROW_VICTIM_ACTIONS.items()}
