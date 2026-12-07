"""Standing, crouching and air hit reactions of an imported fighter (Basic Combat 07).

Standing ($0E0-$0EB, $0F0-$0F1, $0F4-$0F5), crouching ($0EC-$0EF, $0F2-$0F3) and non-knockdown
air hit reactions ($122-$125) all run stock KOF 2003 reaction-script handlers ($03DC4E-$03DDC8,
$03E0F2-$03E128 -> $03F59A), which exit through $04055E and clear hitstop/lock flags (handoff P6).

Measured facts (SVC Chaos maincpu.bin + MAME 0.289; stock KOF 2003 271-pd.bin, 36/36 fighters):
- SVC's shared reaction animation offset table lives at $0AF4C0 (loaded into +$C2(a4) at $02DF5C).
  Ground hit reactions request word 0 at $02BA82 (rx $00-$0F -> $100-$10F, rx $14 -> $118); air
  hit reactions (rx $42-$45 -> $0AF79C/$0AF7A2/$0AF7A8/$0AF7AE) request launch/flip/landing at
  $02CF3A/$02CFD0/$02D00C ($11B/$11C/$11D/$11E -> $134 -> $117).
- Pushback physics match bit-for-bit across both games: ground light (-7.0 px/f, $6A00 = $D400/2),
  heavy (-13.5 px/f, $6A00), super-heavy (-18.0 px/f, $6A00); air hit (-4.5 px/f, $7D00 = $FA00/2,
  vy=+7.0 px/f, ay=-0.546875 px/f^2).
- By owner decision (2026-12-06), ground hitstun matches KOF 2003's unanimous 36-fighter standard
  (11/19/23/33 frames) by adjusting only the final recovery step of each verified SVC animation.
- Knockdown $0FE (whose next state is wake-up $0D7) stays guarded for ticket 08 while $0DA keeps
  its verified KO fall scripts ($1AA-$1AC).

Zero copyrighted game data: holds only addresses, layout specs, and compilation logic.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Dict, Iterable, Mapping, Tuple

import kof_compiler as compiler
import svc_extract as E
import svc_solo_slice as S

# Verified SVC Chaos reaction animation table & engine request sites (maincpu.bin).
SVC_REACTION_ANIM_TABLE = compiler.SVC_REACTION_ANIM_TABLE
SVC_REACTION_TABLE_LOAD = compiler.SVC_REACTION_TABLE_LOAD
SVC_GROUND_HIT_SITE = compiler.SVC_GROUND_HIT_SITE
SVC_AIR_HIT_SITES = compiler.SVC_AIR_HIT_SITES

# SVC rx index in $0AF4C0 -> verified ground hit animation ID (word 0 at $0AF4C0 + off).
SVC_GROUND_RX_ANIMS: Dict[int, int] = {
    **{rx: 0x100 + rx for rx in range(0x10)},
    0x14: 0x118,
}
# SVC rx index in $0AF4C0 -> verified 3-word air hit sequence (launch, flip $134, landing $117).
SVC_AIR_RX_ANIMS: Dict[int, Tuple[int, int, int]] = {
    0x42: (0x11B, 0x134, 0x117),
    0x43: (0x11C, 0x134, 0x117),
    0x44: (0x11D, 0x134, 0x117),
    0x45: (0x11E, 0x134, 0x117),
}

# Stock KOF 2003 reaction handler base: states $0E0..$14B step by $12 bytes from $03DC4E.
H_HIT_BASE = compiler.H_HIT_BASE
H_HIT_STRIDE = compiler.H_HIT_STRIDE
reaction_handler = compiler.reaction_handler


@dataclass(frozen=True)
class GroundHitSpec:
    state: int
    action: int
    handler: int
    name: str
    svc_anim: int
    svc_rx: int
    next_state: int


@dataclass(frozen=True)
class AirHitSpec:
    state: int
    air_action: int
    land_action: int
    handler: int
    name: str
    svc_launch: int
    svc_flip: int
    svc_land: int
    svc_rx: int
    jugglable: bool


GROUND_HIT_SPECS: Tuple[GroundHitSpec, ...] = tuple(
    GroundHitSpec(state, action, reaction_handler(state), name, svc_anim, svc_rx, next_state)
    for state, action, name, svc_anim, svc_rx, next_state in compiler.GROUND_HIT_LAYOUT
)

AIR_HIT_SPECS: Tuple[AirHitSpec, ...] = tuple(
    AirHitSpec(state, air_act, land_act, reaction_handler(state), name, svc_launch, svc_flip,
               svc_land, svc_rx, jugglable)
    for state, air_act, land_act, name, svc_launch, svc_flip, svc_land, svc_rx, jugglable
    in compiler.AIR_HIT_LAYOUT
)

GROUND_HIT_STATES: Tuple[int, ...] = tuple(spec.state for spec in GROUND_HIT_SPECS)
AIR_HIT_STATES: Tuple[int, ...] = tuple(spec.state for spec in AIR_HIT_SPECS)
ALL_HIT_REACTION_STATES: Tuple[int, ...] = GROUND_HIT_STATES + AIR_HIT_STATES

# Box kind mapping for air-hit launch/flip steps: SVC kind 1 (short-hop jugglable launch $11C/$11E)
# becomes KOF BOX_KIND_HURT_AIR ($05); SVC kind 23 (non-jugglable air reel $11B/$11D/$134) becomes BOX_KIND_HURT_REEL ($0E).
SVC_AIR_HIT_BOX_KINDS: Dict[int, int] = {
    1: compiler.BOX_KIND_HURT_AIR,
    23: compiler.BOX_KIND_HURT_REEL,
}


@dataclass(frozen=True)
class GroundHitProfile:
    """Stock KOF 2003 ground hitstun duration, pushback command and step flags."""
    duration: int
    pushback_operands: bytes
    flags: bytes
    end_control: int = S.END_RESTART | S.LOOP_POINT


@dataclass(frozen=True)
class AirHitProfile:
    """Stock KOF 2003 air-hit launch arc, jugglable/invulnerable flags and landing timing."""
    launch_operands: bytes
    jugglable_flags: bytes
    invuln_flags: bytes
    land_duration: int
    air_end_control: int = S.END_RESTART | S.LOOP_POINT
    land_end_control: int = S.END_RESTART


@dataclass(frozen=True)
class StockHitReactions:
    ground: Mapping[int, GroundHitProfile]  # action -> GroundHitProfile
    air: Mapping[int, AirHitProfile]        # air_action -> AirHitProfile


def _majority(values: Iterable, what: str):
    counts = Counter(values)
    value, count = counts.most_common(1)[0]
    if 2 * count <= sum(counts.values()):
        raise ValueError(f'no majority for {what}: {counts.most_common(3)}')
    return value


def stock_hit_reactions(program: bytes) -> StockHitReactions:
    """Read stock KOF 2003 hitstun, pushback and air-hit profiles across all 36 stock fighters."""
    ground: Dict[int, GroundHitProfile] = {}
    for spec in GROUND_HIT_SPECS:
        durations, cmds, flags, ends = [], [], [], []
        for fighter in compiler.STOCK_FIGHTER_IDS:
            steps = compiler.stock_action_steps(program, fighter, spec.action)
            durations.append(sum(step['duration'] for step in steps))
            if steps[0]['command'] != compiler.CMD_LAUNCH_ARC:
                raise ValueError(f'stock fighter ${fighter:02X} action ${spec.action:03X} '
                                 f'uses command ${steps[0]["command"]:02X}, expected CMD_LAUNCH_ARC')
            cmds.append(steps[0]['operands'])
            flags.append(steps[0]['flags'])
            ends.append(steps[-1]['control_a'] & 0xF0)
        name = f'stock action ${spec.action:03X}'
        ground[spec.action] = GroundHitProfile(
            duration=_majority(durations, f'{name} duration'),
            pushback_operands=_majority(cmds, f'{name} pushback'),
            flags=_majority(flags, f'{name} flags'),
            end_control=_majority(ends, f'{name} end control'),
        )

    air: Dict[int, AirHitProfile] = {}
    for spec in AIR_HIT_SPECS:
        launches, jug_flags, inv_flags, air_ends, land_durs, land_ends = [], [], [], [], [], []
        for fighter in compiler.STOCK_FIGHTER_IDS:
            air_steps = compiler.stock_action_steps(program, fighter, spec.air_action)
            land_steps = compiler.stock_action_steps(program, fighter, spec.land_action)
            if air_steps[0]['command'] != compiler.CMD_LAUNCH_ARC:
                raise ValueError(f'stock fighter ${fighter:02X} action ${spec.air_action:03X} '
                                 f'uses command ${air_steps[0]["command"]:02X}, expected CMD_LAUNCH_ARC')
            launches.append(air_steps[0]['operands'])
            if spec.jugglable:
                jug_flags.append(air_steps[0]['flags'])
            inv_flags.append(air_steps[-1]['flags'])
            air_ends.append(air_steps[-1]['control_a'] & 0xF0)
            land_durs.append(sum(step['duration'] for step in land_steps))
            land_ends.append(land_steps[-1]['control_a'] & 0xF0)
        name = f'stock action ${spec.air_action:03X}'
        inv = _majority(inv_flags, f'{name} invulnerable flags')
        jug = _majority(jug_flags, f'{name} jugglable flags') if jug_flags else inv
        air[spec.air_action] = AirHitProfile(
            launch_operands=_majority(launches, f'{name} launch'),
            jugglable_flags=jug,
            invuln_flags=inv,
            land_duration=_majority(land_durs, f'stock action ${spec.land_action:03X} duration'),
            air_end_control=_majority(air_ends, f'{name} end control'),
            land_end_control=_majority(land_ends, f'stock action ${spec.land_action:03X} end control'),
        )
    return StockHitReactions(ground=ground, air=air)


def _retime_final_step(steps: list[dict], target_duration: int, label: str) -> None:
    """Adjust only the final step's duration so total hitstun matches stock KOF 2003."""
    current = sum(step['duration'] for step in steps)
    delta = target_duration - current
    new_last = steps[-1]['duration'] + delta
    if not 1 <= new_last <= 255:
        raise ValueError(f'{label}: cannot retime {current}f to {target_duration}f '
                         f'(final step {steps[-1]["duration"]}f -> {new_last}f)')
    steps[-1]['duration'] = new_last


def _apply_end_control(steps: list[dict], end_control: int) -> None:
    steps[-1]['control_a'] = (steps[-1]['control_a'] & 0x0F) | (end_control & 0xF0)


def compile_ground_hit_action(fighter: E.FighterData, spec: GroundHitSpec,
                              profile: GroundHitProfile) -> bytes:
    """Compile one ground hit reaction action ($180..$195) from its verified SVC animation."""
    animation = fighter.animations[spec.svc_anim]
    raw = compiler.compile_animation_to_step_script(
        animation, fighter, spec.action, loop=False, sound_map={},
        step_commands={0: (compiler.CMD_LAUNCH_ARC, profile.pushback_operands)},
        box_kinds=compiler.SVC_HURT_KINDS,
    )
    decoded = S.decode_script(raw, 0)
    _retime_final_step(decoded, profile.duration, f'{fighter.name} ${spec.action:03X}')
    for step in decoded:
        step['flags'] = profile.flags
    _apply_end_control(decoded, profile.end_control)
    return b''.join(S.encode_step(step) for step in decoded)


def compile_air_hit_pair(fighter: E.FighterData, spec: AirHitSpec,
                         profile: AirHitProfile) -> Tuple[bytes, bytes]:
    """Compile one air-hit flip ($216/$218/$21A/$21C) and its boxless 3f landing ($217/$219/$21B/$21D)."""
    launch_anim = fighter.animations[spec.svc_launch]
    launch_frames = sum(1 for st in launch_anim.steps if st.is_frame)
    combined = compiler._concat_svc_animations(fighter, (spec.svc_launch, spec.svc_flip))
    raw_air = compiler.compile_animation_to_step_script(
        combined, fighter, spec.air_action, loop=False, sound_map={},
        step_commands={0: (compiler.CMD_LAUNCH_ARC, profile.launch_operands)},
        box_kinds=SVC_AIR_HIT_BOX_KINDS,
    )
    air_steps = S.decode_script(raw_air, 0)
    for index, step in enumerate(air_steps):
        if spec.jugglable and index < launch_frames:
            step['flags'] = profile.jugglable_flags
        else:
            step['flags'] = profile.invuln_flags
    _apply_end_control(air_steps, profile.air_end_control)

    # Boxless 3-frame landing (matching 36/36 stock KOF 2003 fighters; Chun-Li's SVC $117 carries
    # ground boxes [1, 2] which are cleared here so air-hit landing recovery matches stock rules).
    land_anim = fighter.animations[spec.svc_land]
    raw_land = compiler.compile_animation_to_step_script(
        land_anim, fighter, spec.land_action, loop=False, sound_map={},
        stop_motion=True, box_kinds=compiler.SVC_HURT_KINDS,
    )
    land_steps = S.decode_script(raw_land, 0)
    _retime_final_step(land_steps, profile.land_duration, f'{fighter.name} ${spec.land_action:03X}')
    for step in land_steps:
        step['mask'] = 0x00
        step['boxes'] = {}
        step['control_a'] &= 0xF0
        step['flags'] = profile.invuln_flags
    _apply_end_control(land_steps, profile.land_end_control)
    return (
        b''.join(S.encode_step(step) for step in air_steps),
        b''.join(S.encode_step(step) for step in land_steps),
    )


def compile_hit_reaction_actions(fighter: E.FighterData,
                                 stock_hits: StockHitReactions) -> Dict[int, bytes]:
    """Compile all 22 ground hit actions ($180..$195) and 8 air-hit actions ($216..$21D)."""
    actions: Dict[int, bytes] = {}
    for spec in GROUND_HIT_SPECS:
        actions[spec.action] = compile_ground_hit_action(fighter, spec, stock_hits.ground[spec.action])
    for spec in AIR_HIT_SPECS:
        air_script, land_script = compile_air_hit_pair(fighter, spec, stock_hits.air[spec.air_action])
        actions[spec.air_action] = air_script
        actions[spec.land_action] = land_script
    return actions
