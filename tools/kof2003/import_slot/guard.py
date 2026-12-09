"""Compile SVC guard drawings with stock KOF 2003 guard timing and collision rules."""
from dataclasses import dataclass

import kof_compiler as compiler
import svc_extract as svc_extractor
import svc_solo_slice as script


@dataclass(frozen=True)
class StockGuard:
    timing: dict[int, int]
    flags: dict[int, bytes]
    collapse: tuple[dict, ...]


def stock_guard(program: bytes) -> StockGuard:
    actions = range(compiler.ACT_STAND_GUARD_START, compiler.ACT_CROUCH_GUARD_END + 4)
    timing, flags = {}, {}
    for action in actions:
        samples = [compiler.stock_action_steps(program, fighter, action)
                   for fighter in compiler.STOCK_FIGHTER_IDS]
        timing[action] = compiler._strict_majority(
            [sum(step['duration'] for step in steps) for steps in samples], f'guard ${action:03X} duration')
        flags[action] = compiler._strict_majority(
            [steps[0]['flags'] for steps in samples], f'guard ${action:03X} flags')
    # The collapse has the same mechanics for all stock fighters. Extract the shared data
    # without the layer records, which are supplied by the imported fighter.
    fields = ('duration', 'flags', 'mask', 'control_a', 'command', 'operands', 'sound')
    collapse = []
    for fighter in compiler.STOCK_FIGHTER_IDS:
        steps = compiler.stock_action_steps(program, fighter, compiler.ACT_KO_LIE_ALT)
        collapse.append(tuple((tuple(step[key] for key in fields), tuple(sorted(step['boxes'].items())))
                              for step in steps))
    common = compiler._strict_majority(collapse, 'guarding KO collapse')
    return StockGuard(timing, flags, tuple(dict(zip(fields, values), boxes=dict(boxes))
                                           for values, boxes in common))


def _compile_guard(fighter, action, animation_id, guard_kind, stock):
    animation = fighter.animations[animation_id]
    if any(step.opcode == svc_extractor.OP_SOUND and step.sound_id for step in animation.steps):
        raise ValueError(f'{fighter.name}: SVC guard ${animation_id:03X} needs a sound route')
    # SVC uses its guard envelope (kind 10), plus a body slot (kind 2) when standing.
    # KOF assigns a single contact class to all of a guard's active boxes, by stance.
    blob = compiler.compile_animation_to_step_script(
        animation, fighter, action, sound_map={}, stop_motion=True, box_kinds={2: guard_kind, 10: guard_kind})
    steps = script.decode_script(blob, 0)
    total = sum(step['duration'] for step in steps)
    remaining = stock.timing[action] - len(steps)
    if remaining < 0:
        raise ValueError(f'{fighter.name}: too many poses for guard ${action:03X}')
    elapsed = boundary = 0
    for step in steps:
        elapsed += step['duration']
        next_boundary = round(elapsed * remaining / total)
        step['duration'] = 1 + next_boundary - boundary
        step['flags'] = stock.flags[action]
        boundary = next_boundary
    return b''.join(script.encode_step(step) for step in steps)


def _compile_collapse(fighter, choreography):
    action = compiler.ACT_KO_LIE_ALT
    animation = fighter.animations[compiler.SVC_GUARD_KO_ANIMATION]
    blob = compiler.compile_animation_to_step_script(animation, fighter, action, sound_map={})
    poses = script.decode_script(blob, 0)
    if not len(choreography) - 1 <= len(poses) <= len(choreography):
        raise ValueError(f'{fighter.name}: unexpected pose count in the guarding KO collapse')
    # Dhalsim has one fewer pose. Keep its settled pose through the stock terminal step.
    return b''.join(script.encode_step(dict(step, layers=poses[min(index, len(poses) - 1)]['layers']))
                    for index, step in enumerate(choreography))


def compile_guard_actions(fighter, stock: StockGuard | None, matrix) -> dict[int, bytes]:
    if stock is None:
        raise ValueError('the stock reference has no guard actions')
    actions = {compiler.ACT_KO_LIE_ALT: _compile_collapse(fighter, stock.collapse)}
    for state in compiler.GUARD_STATES:
        spec = matrix[state]
        guard_kind = 0x1C if state < 0x02C else 0x1D
        for action, animation in zip(spec.actions, spec.svc_anim_ids, strict=True):
            actions[action] = _compile_guard(fighter, action, animation, guard_kind, stock)
    return actions
