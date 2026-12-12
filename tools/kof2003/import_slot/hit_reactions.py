"""Hit reactions, knockdowns, wake-up, safe-fall and dizzy (Basic Combat 07 & 08).

Standing ($0E0-$0EB, $0F0-$0F1, $0F4-$0F5), crouching ($0EC-$0EF, $0F2-$0F3), non-knockdown
air hit reactions ($122-$125), knockdowns ($0FA-$117, $120-$121), safe-fall ($0D5),
wake-up ($0D6/$0D7) and dizzy ($0D8/$0D9) all run stock KOF 2003 reaction-script handlers
($03DB30-$03DDC8, $03DE1E-$03E128 -> $03F59A / $03FEB0), exiting through $04055E with hitstop
and lock flags cleared (handoff P6).

Measured facts (SVC Chaos maincpu.bin + MAME 0.289; stock KOF 2003 271-pd.bin, 36/36 fighters):
- SVC's shared reaction animation offset table lives at $0AF4C0 (loaded into +$C2(a4) at $02DF5C).
  Ground hit reactions request word 0 at $02BA82 (rx $00-$0F -> $100-$10F, rx $14 -> $118); air
  hit reactions (rx $42-$45 -> $0AF79C/$0AF7A2/$0AF7A8/$0AF7AE) request launch/flip/landing at
  $02CF3A/$02CFD0/$02D00C ($11B/$11C/$11D/$11E -> $134 -> $117).
- Knockdown reactions share the exact same rx numbering ($0E0 + svc_rx) and bit-for-bit identical
  launch/sweep/bounce physics and ground settle timing (9f face-up $148, 13f face-down $14D):
  rx $1A-$37 ($0FA-$117, $02D3CC/$02D5CA/$02C56A/$02C392) and rx $40-$41 ($120-$121, $02C85A).
  Word 5 ($02D556, $02C9B2, $02C6BC, $02C540) selects wake-up $048 (face-up -> $059/$0D7)
  or $049 (face-down -> $05A/$0D6).
- Safe fall ($0D5, $03DB30 -> $056) uses SVC break-fall $045 ($02DE64 inside $02DE18) with KOF
  2003's boxless invulnerable backward slide and Route F break-fall voices for Dhalsim ($E017)
  and Chun-Li ($E018; Guile is silent, matching SVC $0B0416[19] shared SFX).
- Dizzy ($0D8 $03DBAE -> $0D9 $03DBC6/$03FEB0 -> $000) uses KOF 2003's stun gauge and 240f timer,
  waking via $059/$05A into SVC standing dizzy loop $047 ($0301E2/$030258 -> $058) with stock $C08B.

Zero copyrighted game data: holds only addresses, layout specs, and compilation logic.
"""
from __future__ import annotations

import struct
from collections import Counter
from dataclasses import dataclass, field, replace
from typing import Dict, Iterable, Mapping, Optional, Tuple

import kof_compiler as compiler
import svc_extract as E
import svc_solo_slice as S

# Owner decision (specials ticket 02, 2026-12-11): the stock light-hit push is scaled down so the
# non-final hits of multi-hit command attacks keep the opponent inside the next window's reach on
# BOTH sides. With the stock light push, Dhalsim's back+C second hit lands on P1 by ~0.4 px, but on
# P2 the engine's mirrored-position rounding loses one pixel and it misses at every gap (VERIFIED
# RUNTIME, qwen-02 exactx.py: the second-window gap is 58.5914 px on both sides, truncating to 58 on
# P1 and 59 on P2). SVC does not push the opponent before the second hit. Only the light level
# (7 px/frame) is scaled; the heavy (13.5) and launcher (18) pushes are unchanged.
LIGHT_HIT_PUSHBACK_SCALE = 0.95
LIGHT_HIT_PUSHBACK_VX = 0x0700      # stock light-hit push speed (8.8); the level this scales


def scaled_light_pushback(operands: bytes) -> bytes:
    """The ground-hit pushback operands with the light-hit level scaled (owner, specials ticket 02)."""
    vx, x_scale, vy, ay = struct.unpack('>hHhh', operands)
    if abs(vx) == LIGHT_HIT_PUSHBACK_VX:
        vx = round(vx * LIGHT_HIT_PUSHBACK_SCALE)
    return struct.pack('>hHhh', vx, x_scale, vy, ay)

# Verified SVC Chaos reaction animation table & engine request sites (maincpu.bin).
SVC_REACTION_ANIM_TABLE = compiler.SVC_REACTION_ANIM_TABLE
SVC_REACTION_TABLE_LOAD = compiler.SVC_REACTION_TABLE_LOAD
SVC_GROUND_HIT_SITE = compiler.SVC_GROUND_HIT_SITE
SVC_AIR_HIT_SITES = compiler.SVC_AIR_HIT_SITES

# Stock KOF 2003 standing dizzy loop sound word (35/36 stock fighters on Action $058 step 0).
STOCK_DIZZY_SOUND = 0xC08B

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


@dataclass(frozen=True)
class KnockdownSpec:
    state: int
    air_action: int
    bounce_actions: Tuple[int, ...]
    settle_action: int
    handler: int
    name: str
    svc_air_anims: Tuple[int, ...]
    svc_bounce_anims: Tuple[Tuple[int, ...], ...]
    svc_settle_anims: Tuple[int, ...]
    svc_rx: int
    next_state: int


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

KNOCKDOWN_SPECS: Tuple[KnockdownSpec, ...] = tuple(
    KnockdownSpec(state, air_act, bounce_acts, settle_act, reaction_handler(state), name,
                  svc_air, svc_bounces,
                  svc_settle if isinstance(svc_settle, tuple) else (svc_settle,),
                  svc_rx, next_state)
    for state, air_act, bounce_acts, settle_act, name, svc_air, svc_bounces, svc_settle, svc_rx, next_state
    in compiler.KNOCKDOWN_LAYOUT
)

GROUND_HIT_STATES: Tuple[int, ...] = tuple(spec.state for spec in GROUND_HIT_SPECS)
AIR_HIT_STATES: Tuple[int, ...] = tuple(spec.state for spec in AIR_HIT_SPECS)
ALL_HIT_REACTION_STATES: Tuple[int, ...] = GROUND_HIT_STATES + AIR_HIT_STATES
KNOCKDOWN_STATES: Tuple[int, ...] = tuple(spec.state for spec in KNOCKDOWN_SPECS)
WAKEUP_AND_DIZZY_STATES: Tuple[int, ...] = (0x0D5, 0x0D6, 0x0D7, 0x0D8, 0x0D9)
ALL_KNOCKDOWN_AND_DIZZY_STATES: Tuple[int, ...] = WAKEUP_AND_DIZZY_STATES + KNOCKDOWN_STATES

# Box kind mapping for air-hit launch/flip steps: SVC kind 1 (short-hop jugglable launch $11C/$11E)
# becomes KOF BOX_KIND_HURT_AIR ($05); SVC kind 23 (non-jugglable air reel $11B/$11D/$134) becomes BOX_KIND_HURT_REEL ($0E).
SVC_AIR_HIT_BOX_KINDS: Dict[int, int] = {
    1: compiler.BOX_KIND_HURT_AIR,
    23: compiler.BOX_KIND_HURT_REEL,
}
# Box kind mapping for knockdown air falls ($11B..$133): jugglable falls also carry SVC kind 7 -> KOF $0C.
SVC_KNOCKDOWN_AIR_BOX_KINDS: Dict[int, int] = {
    1: compiler.BOX_KIND_HURT_AIR,
    7: compiler.BOX_KIND_HURT_JUGGLE,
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
class KnockdownProfile:
    """Stock KOF 2003 knockdown air arc, bounce dust/arc commands, settle timing and flags."""
    air_commands: Tuple[Tuple[int, int, bytes], ...]                   # (step_index, cmd_id, operands)
    air_flags: bytes
    air_end_flags: bytes
    bounce_commands: Tuple[Tuple[Tuple[int, int, bytes], ...], ...]    # per bounce action: ((step_idx, cmd_id, ops), ...)
    bounce_flags: bytes
    bounce_end_flags: bytes
    settle_duration: int
    settle_flags: bytes
    settle_commands: Tuple[Tuple[int, int, bytes], ...] = ((0, compiler.CMD_VELOCITY_ZERO, b''),)
    settle_end_flags: Optional[bytes] = None
    air_end_control: int = S.END_RESTART | S.LOOP_POINT
    bounce_end_control: int = S.END_RESTART | S.LOOP_POINT
    settle_end_control: int = S.END_RESTART


@dataclass(frozen=True)
class WakeupProfile:
    """Stock KOF 2003 boxless invulnerable wake-up profile ($059/$05A)."""
    flags: bytes = bytes((0x00, 0x03, 0x00, 0x0F))
    end_control: int = S.END_HOLD


@dataclass(frozen=True)
class SafeFallProfile:
    """Stock KOF 2003 boxless invulnerable safe-fall backward slide ($056)."""
    slide_operands: bytes = compiler.struct_pack_launch_arc(-0x0C00, 0x6800, 0, 0)
    flags: bytes = bytes((0x00, 0x03, 0x00, 0x0F))
    end_control: int = S.END_HOLD


@dataclass(frozen=True)
class DizzyProfile:
    """Stock KOF 2003 standing dizzy loop profile ($058)."""
    flags: bytes = bytes((0x00, 0x03, 0x00, 0x00))
    sound: int = STOCK_DIZZY_SOUND
    end_control: int = S.END_RESTART


@dataclass(frozen=True)
class StockHitReactions:
    ground: Mapping[int, GroundHitProfile]                    # action -> GroundHitProfile
    air: Mapping[int, AirHitProfile]                          # air_action -> AirHitProfile
    knockdowns: Mapping[int, KnockdownProfile] = field(default_factory=dict)  # state -> KnockdownProfile
    wakeup: WakeupProfile = field(default_factory=WakeupProfile)
    safe_fall: SafeFallProfile = field(default_factory=SafeFallProfile)
    dizzy: DizzyProfile = field(default_factory=DizzyProfile)


def _majority(values: Iterable, what: str):
    counts = Counter(values)
    value, count = counts.most_common(1)[0]
    if 2 * count <= sum(counts.values()):
        raise ValueError(f'no majority for {what}: {counts.most_common(3)}')
    return value


def _extract_step_commands(steps: list[dict]) -> Tuple[Tuple[int, int, bytes], ...]:
    return tuple(
        (idx, step['command'], step['operands'])
        for idx, step in enumerate(steps) if step['command']
    )


def stock_hit_reactions(program: bytes) -> StockHitReactions:
    """Read stock KOF 2003 hitstun, pushback, air-hit, knockdown, wake-up, safe-fall and dizzy profiles."""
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

    knockdowns: Dict[int, KnockdownProfile] = {}
    default_invuln = bytes((0x00, 0x03, 0x00, 0x0F))
    for spec in KNOCKDOWN_SPECS:
        has_air = spec.air_action != spec.settle_action
        air_cmds_list, air_fl0, air_fll, air_ends = [], [], [], []
        bounce_cmds_lists = [[] for _ in spec.bounce_actions]
        bounce_fl0, bounce_fll, bounce_ends = [], [], []
        settle_durs, settle_cmds_list, settle_fl0, settle_fll, settle_ends = [], [], [], [], []
        for fighter in compiler.STOCK_FIGHTER_IDS:
            if has_air:
                a_steps = compiler.stock_action_steps(program, fighter, spec.air_action)
                air_cmds_list.append(_extract_step_commands(a_steps))
                air_fl0.append(a_steps[0]['flags'])
                air_fll.append(a_steps[-1]['flags'])
                air_ends.append(a_steps[-1]['control_a'] & 0xF0)

            for b_idx, b_act in enumerate(spec.bounce_actions):
                b_steps = compiler.stock_action_steps(program, fighter, b_act)
                bounce_cmds_lists[b_idx].append(_extract_step_commands(b_steps))
                if b_idx == 0:
                    bounce_fl0.append(b_steps[0]['flags'])
                    bounce_fll.append(b_steps[-1]['flags'])
                    bounce_ends.append(b_steps[-1]['control_a'] & 0xF0)

            s_steps = compiler.stock_action_steps(program, fighter, spec.settle_action)
            settle_durs.append(sum(step['duration'] for step in s_steps))
            settle_cmds_list.append(_extract_step_commands(s_steps))
            settle_fl0.append(s_steps[0]['flags'])
            settle_fll.append(s_steps[-1]['flags'])
            settle_ends.append(s_steps[-1]['control_a'] & 0xF0)

        label = f'stock knockdown ${spec.state:03X}'
        knockdowns[spec.state] = KnockdownProfile(
            air_commands=_majority(air_cmds_list, f'{label} air commands') if has_air else (),
            air_flags=_majority(air_fl0, f'{label} air flags') if has_air else default_invuln,
            air_end_flags=_majority(air_fll, f'{label} air end flags') if has_air else default_invuln,
            bounce_commands=tuple(
                _majority(cmds, f'{label} bounce {b_idx} command')
                for b_idx, cmds in enumerate(bounce_cmds_lists)
            ),
            bounce_flags=_majority(bounce_fl0, f'{label} bounce flags') if bounce_fl0 else default_invuln,
            bounce_end_flags=_majority(bounce_fll, f'{label} bounce end flags') if bounce_fll else default_invuln,
            settle_duration=_majority(settle_durs, f'{label} settle duration'),
            settle_flags=_majority(settle_fl0, f'{label} settle flags'),
            settle_commands=_majority(settle_cmds_list, f'{label} settle commands'),
            settle_end_flags=_majority(settle_fll, f'{label} settle end flags'),
            air_end_control=_majority(air_ends, f'{label} air end control') if has_air else (S.END_RESTART | S.LOOP_POINT),
            bounce_end_control=_majority(bounce_ends, f'{label} bounce end control') if bounce_ends else (S.END_RESTART | S.LOOP_POINT),
            settle_end_control=_majority(settle_ends, f'{label} settle end control'),
        )

    wakeup_fl, wakeup_end = [], []
    for fighter in compiler.STOCK_FIGHTER_IDS:
        w_steps = compiler.stock_action_steps(program, fighter, compiler.ACT_WAKEUP_1)
        wakeup_fl.append(w_steps[0]['flags'])
        wakeup_end.append(w_steps[-1]['control_a'] & 0xF0)
    wakeup = WakeupProfile(
        flags=_majority(wakeup_fl, 'stock wake-up flags'),
        end_control=_majority(wakeup_end, 'stock wake-up end control'),
    )

    sf_ops, sf_fl, sf_end = [], [], []
    for fighter in compiler.STOCK_FIGHTER_IDS:
        sf_steps = compiler.stock_action_steps(program, fighter, compiler.ACT_TECH_ROLL)
        if sf_steps[0]['command'] == compiler.CMD_LAUNCH_ARC:
            sf_ops.append(sf_steps[0]['operands'])
        sf_fl.append(sf_steps[0]['flags'])
        sf_end.append(sf_steps[-1]['control_a'] & 0xF0)
    safe_fall = SafeFallProfile(
        slide_operands=_majority(sf_ops, 'stock safe-fall slide'),
        flags=_majority(sf_fl, 'stock safe-fall flags'),
        end_control=_majority(sf_end, 'stock safe-fall end control'),
    )

    dz_fl, dz_snd, dz_end = [], [], []
    for fighter in compiler.STOCK_FIGHTER_IDS:
        dz_steps = compiler.stock_action_steps(program, fighter, compiler.ACT_DIZZY_LOOP)
        dz_fl.append(dz_steps[0]['flags'])
        dz_snd.append(dz_steps[0]['sound'])
        dz_end.append(dz_steps[-1]['control_a'] & 0xF0)
    dizzy = DizzyProfile(
        flags=_majority(dz_fl, 'stock dizzy flags'),
        sound=_majority(dz_snd, 'stock dizzy sound'),
        end_control=_majority(dz_end, 'stock dizzy end control'),
    )

    return StockHitReactions(
        ground=ground, air=air, knockdowns=knockdowns,
        wakeup=wakeup, safe_fall=safe_fall, dizzy=dizzy,
    )


def _retime_final_step(steps: list[dict], target_duration: int, label: str) -> None:
    """Adjust only the final step's duration so total hitstun/ground time matches stock KOF 2003."""
    current = sum(step['duration'] for step in steps)
    delta = target_duration - current
    new_last = steps[-1]['duration'] + delta
    if not 1 <= new_last <= 255:
        raise ValueError(f'{label}: cannot retime {current}f to {target_duration}f '
                         f'(final step {steps[-1]["duration"]}f -> {new_last}f)')
    steps[-1]['duration'] = new_last


def _apply_end_control(steps: list[dict], end_control: int) -> None:
    steps[-1]['control_a'] = (steps[-1]['control_a'] & 0x0F) | (end_control & 0xF0)


def _clear_boxes(steps: list[dict]) -> None:
    for step in steps:
        step['mask'] = 0x00
        step['boxes'] = {}
        step['control_a'] &= 0xF0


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
    _clear_boxes(land_steps)
    for step in land_steps:
        step['flags'] = profile.invuln_flags
    _apply_end_control(land_steps, profile.land_end_control)
    return (
        b''.join(S.encode_step(step) for step in air_steps),
        b''.join(S.encode_step(step) for step in land_steps),
    )


def _step_commands_for(commands: Tuple[Tuple[int, int, bytes], ...],
                       frame_count: int) -> Dict[int, Tuple[int, bytes]]:
    return {
        step_idx: (cmd_id, operands)
        for step_idx, cmd_id, operands in commands
        if step_idx < frame_count
    }


def compile_knockdown_actions(fighter: E.FighterData, spec: KnockdownSpec,
                              profile: KnockdownProfile) -> Dict[int, bytes]:
    """Compile one knockdown's air fall, bounce(s) and ground settle scripts from verified SVC animations."""
    out: Dict[int, bytes] = {}

    if spec.air_action != spec.settle_action:
        air_anim = compiler._concat_svc_animations(fighter, spec.svc_air_anims)
        air_frame_count = sum(1 for st in air_anim.steps if st.is_frame)
        air_cmds = _step_commands_for(profile.air_commands, air_frame_count)
        raw_air = compiler.compile_animation_to_step_script(
            air_anim, fighter, spec.air_action, loop=False, sound_map={},
            step_commands=air_cmds, box_kinds=SVC_KNOCKDOWN_AIR_BOX_KINDS,
        )
        air_steps = S.decode_script(raw_air, 0)
        for idx, step in enumerate(air_steps):
            step['flags'] = profile.air_end_flags if idx == len(air_steps) - 1 else profile.air_flags
        _apply_end_control(air_steps, profile.air_end_control)
        out[spec.air_action] = b''.join(S.encode_step(step) for step in air_steps)

    for b_act, b_anims, b_cmds_spec in zip(spec.bounce_actions, spec.svc_bounce_anims, profile.bounce_commands):
        bounce_anim = compiler._concat_svc_animations(fighter, b_anims)
        bounce_frame_count = sum(1 for st in bounce_anim.steps if st.is_frame)
        bounce_cmds = _step_commands_for(b_cmds_spec, bounce_frame_count)
        raw_bounce = compiler.compile_animation_to_step_script(
            bounce_anim, fighter, b_act, loop=False, sound_map={},
            step_commands=bounce_cmds, box_kinds=compiler.SVC_KO_AIR_KINDS,
        )
        bounce_steps = S.decode_script(raw_bounce, 0)
        for idx, step in enumerate(bounce_steps):
            step['flags'] = profile.bounce_end_flags if idx == len(bounce_steps) - 1 else profile.bounce_flags
        _apply_end_control(bounce_steps, profile.bounce_end_control)
        out[b_act] = b''.join(S.encode_step(step) for step in bounce_steps)

    settle_anim = (
        fighter.animations[spec.svc_settle_anims[0]]
        if len(spec.svc_settle_anims) == 1
        else compiler._concat_svc_animations(fighter, spec.svc_settle_anims)
    )
    settle_frame_count = sum(1 for st in settle_anim.steps if st.is_frame)
    settle_cmds = _step_commands_for(profile.settle_commands, settle_frame_count)
    raw_settle = compiler.compile_animation_to_step_script(
        settle_anim, fighter, spec.settle_action, loop=False, sound_map={},
        stop_motion=not settle_cmds, step_commands=settle_cmds,
        box_kinds=compiler.SVC_KO_SETTLE_KINDS,
    )
    settle_steps = S.decode_script(raw_settle, 0)
    _retime_final_step(settle_steps, profile.settle_duration, f'{fighter.name} ${spec.settle_action:03X}')
    settle_end_flags = profile.settle_end_flags if profile.settle_end_flags is not None else profile.settle_flags
    for idx, step in enumerate(settle_steps):
        step['flags'] = settle_end_flags if idx == len(settle_steps) - 1 else profile.settle_flags
    _apply_end_control(settle_steps, profile.settle_end_control)
    out[spec.settle_action] = b''.join(S.encode_step(step) for step in settle_steps)

    return out


def compile_wakeup_action(fighter: E.FighterData, action_id: int, svc_anim: int,
                          profile: WakeupProfile) -> bytes:
    """Compile one boxless, invulnerable wake-up action ($059 from SVC $048 or $05A from SVC $049)."""
    animation = fighter.animations[svc_anim]
    raw = compiler.compile_animation_to_step_script(
        animation, fighter, action_id, loop=False, sound_map={},
        stop_motion=True, box_kinds=compiler.SVC_HURT_KINDS,
    )
    steps = S.decode_script(raw, 0)
    _clear_boxes(steps)
    for step in steps:
        step['flags'] = profile.flags
        step['sound'] = None
        step['control_b'] &= 0x7F
    _apply_end_control(steps, profile.end_control)
    return b''.join(S.encode_step(step) for step in steps)


def compile_safe_fall_action(fighter: E.FighterData, profile: SafeFallProfile,
                             *, sound_word: Optional[int] = None) -> bytes:
    """Compile Safe Fall / Break-Fall ($056 from SVC $045): boxless, invulnerable backward slide."""
    animation = fighter.animations[0x45]
    raw = compiler.compile_animation_to_step_script(
        animation, fighter, compiler.ACT_TECH_ROLL, loop=False, sound_map={},
        sound_override=sound_word,
        step_commands={0: (compiler.CMD_LAUNCH_ARC, profile.slide_operands)},
        box_kinds=compiler.SVC_HURT_KINDS,
    )
    steps = S.decode_script(raw, 0)
    # 36/36 stock KOF 2003 fighters are boxless during $056; Guile's SVC $045 carries [1, 2] boxes.
    _clear_boxes(steps)
    for step in steps:
        step['flags'] = profile.flags
    _apply_end_control(steps, profile.end_control)
    return b''.join(S.encode_step(step) for step in steps)


def compile_dizzy_action(fighter: E.FighterData, profile: DizzyProfile) -> bytes:
    """Compile Standing Dizzy Loop ($058 from SVC $047): vulnerable standing loop with stock $C08B sound."""
    animation = fighter.animations[0x47]
    raw = compiler.compile_animation_to_step_script(
        animation, fighter, compiler.ACT_DIZZY_LOOP, loop=True, sound_map={},
        sound_override=profile.sound, stop_motion=True,
        box_kinds=compiler.SVC_HURT_KINDS,
    )
    steps = S.decode_script(raw, 0)
    for step in steps:
        step['flags'] = profile.flags
    _apply_end_control(steps, profile.end_control)
    return b''.join(S.encode_step(step) for step in steps)


def compile_hit_reaction_actions(fighter: E.FighterData,
                                 stock_hits: StockHitReactions,
                                 *, safe_fall_voice: Optional[int] = None) -> Dict[int, bytes]:
    """Compile ground/air hit reactions, knockdowns, wake-ups ($059/$05A), safe-fall ($056) and dizzy ($058)."""
    actions: Dict[int, bytes] = {}
    for spec in GROUND_HIT_SPECS:
        profile = replace(stock_hits.ground[spec.action],
                          pushback_operands=scaled_light_pushback(stock_hits.ground[spec.action].pushback_operands))
        actions[spec.action] = compile_ground_hit_action(fighter, spec, profile)
    for spec in AIR_HIT_SPECS:
        air_script, land_script = compile_air_hit_pair(fighter, spec, stock_hits.air[spec.air_action])
        actions[spec.air_action] = air_script
        actions[spec.land_action] = land_script
    for spec in KNOCKDOWN_SPECS:
        if spec.state in stock_hits.knockdowns:
            actions.update(compile_knockdown_actions(fighter, spec, stock_hits.knockdowns[spec.state]))
    actions[compiler.ACT_WAKEUP_1] = compile_wakeup_action(fighter, compiler.ACT_WAKEUP_1, 0x48, stock_hits.wakeup)
    actions[compiler.ACT_WAKEUP_2] = compile_wakeup_action(fighter, compiler.ACT_WAKEUP_2, 0x49, stock_hits.wakeup)
    actions[compiler.ACT_TECH_ROLL] = compile_safe_fall_action(fighter, stock_hits.safe_fall, sound_word=safe_fall_voice)
    actions[compiler.ACT_DIZZY_LOOP] = compile_dizzy_action(fighter, stock_hits.dizzy)
    return actions
