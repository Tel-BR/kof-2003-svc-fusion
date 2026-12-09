"""Invented stand-ins for the stock KOF 2003 universal pushbox set (Action $3FF) and jumps.

Tests pass it wherever the build would pass the set read from the stock program by
kof_compiler.stock_universal_pushbox_set. The values are made up; no game data.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import svc_solo_slice as svc  # noqa: E402
import guard  # noqa: E402
import hit_reactions  # noqa: E402
import throw_victims  # noqa: E402
from kof_compiler import (AttackProfile, CMD_ACCEL_SET, CMD_BOUNCE_DUST, CMD_JUMP_ARC, CMD_VELOCITY_ZERO,  # noqa: E402
                          CMD_JUMP_ARC_X, CMD_LAUNCH_ARC, GroundMotion, StockGroundReference,
                          StockJump, struct_pack_accel, struct_pack_bounce_dust, struct_pack_launch_arc)
import normal_attacks  # noqa: E402
import relocate_action_tables as tables  # noqa: E402


def pushbox_step(widths=(11, 12, 13, 14), kind=0x00, pose=(0x0000, 0, 0), duration=1, flags=bytes(4), command=0x00):
    return {
        'duration': duration,
        'mask': 0x0F,
        'flags': flags,
        'layers': [pose],
        'control_a': svc.END_HOLD | 0x0F,
        'control_b': 0x00,
        'boxes': {slot: bytes([kind, 0xFF, 0, 7 + slot, width, 9 + slot])
                  for slot, width in enumerate(widths)},
        'sound': None,
        'command': command,
        'operands': b'',
    }


PUSHBOX_SET = svc.encode_step(pushbox_step())
STOCK_JUMP = StockJump(prejump_frames=5, landing_frames=2, takeoff_sound=0x1234, landing_sound=0x1235,
                      fall_rise=0, king_hop=(0x600, 0x8000))
# Ground + aerial normals: SVC and KOF 2003 share the attack index layout (ground: 0,1,5, 6,7,11,
# 12,13,17, 18,19,23; aerial: 2,3,4, 8,9,10, 14,15,16, 20,21,22); kinds, flags, sounds, properties
# and close distances are invented.
NORMAL_INDICES = (0, 1, 5, 6, 7, 11, 12, 13, 17, 18, 19, 23)
AERIAL_NORMAL_INDICES = (2, 3, 4, 8, 9, 10, 14, 15, 16, 20, 21, 22)
ALL_NORMAL_INDICES = tuple(range(24))
_GROUND_PROFILES = {
    action: AttackProfile(index=index, kind=0x20 + (number >= 6), first=bytes([0, 1, 0, number]),
                          startup=bytes([0, 1, 0, 0]), active=bytes([1, 1, 2, 0]),
                          recovery=bytes([0, 1, 4, 0]), sound=0x2340 + number)
    for number, ((action, _), index) in enumerate(zip(normal_attacks.NORMALS.values(), NORMAL_INDICES))
}
_AERIAL_PROFILES = {
    action: AttackProfile(
        index=index, kind=0x20 + (number >= 6), first=bytes([0, 3, 0, 0]),
        startup=bytes([0, 3, 0, 0]), active=bytes([0, 0x23, 0, 0]),
        recovery=bytes([0, 3, 0x20, 0]), sound=0x2350 + (number >= 6),
        active_hurt_kind=0x07 if action in spec.hop_actions else None,
    )
    for number, (spec, index) in enumerate(zip(normal_attacks.AERIAL_NORMALS.values(), AERIAL_NORMAL_INDICES))
    for action in spec.actions
}
STOCK_NORMALS = normal_attacks.StockNormals(
    profiles={**_GROUND_PROFILES, **_AERIAL_PROFILES},
    properties={table: {index: 3 + position for index in ALL_NORMAL_INDICES}
                for position, (table, _) in enumerate(tables.TABLES)
                if table not in (normal_attacks.DAMAGE, normal_attacks.ALT_DAMAGE)},
    damage_offsets={index: 1 for index in ALL_NORMAL_INDICES},
    wide={index: 9 for index in ALL_NORMAL_INDICES},
    defence=20,
    thresholds={fighter: bytes([40 + fighter % 7, 41, 42, 43]) for fighter in normal_attacks.ORIGINAL_IDS},
    small_defence=bytes((0x11, 0x27, 0x01, 0x23)),
    small_guard=bytes((0x0C, 0x01, 0x10, 0x05)))
_GROUND_HIT_DURATIONS = {
    0x180: 11, 0x181: 11, 0x182: 19, 0x183: 19, 0x184: 23, 0x185: 23,
    0x186: 11, 0x187: 11, 0x188: 19, 0x189: 19, 0x18A: 23, 0x18B: 23,
    0x18C: 11, 0x18D: 11, 0x18E: 19, 0x18F: 19, 0x190: 11, 0x191: 11,
    0x192: 11, 0x193: 11, 0x194: 33, 0x195: 33,
}
STOCK_HIT_REACTIONS = hit_reactions.StockHitReactions(
    ground={
        spec.action: hit_reactions.GroundHitProfile(
            duration=_GROUND_HIT_DURATIONS[spec.action],
            pushback_operands=struct_pack_launch_arc(-0x0700 if _GROUND_HIT_DURATIONS[spec.action] == 11 else -0x0D80,
                                                     0x6A00, 0, 0),
            flags=bytes((0x00, 0x03, 0x00, 0x00)),
        )
        for spec in hit_reactions.GROUND_HIT_SPECS
    },
    air={
        spec.air_action: hit_reactions.AirHitProfile(
            launch_operands=struct_pack_launch_arc(-0x0480, 0x7D00, 0x0700, -0x08C0),
            jugglable_flags=bytes((0x00, 0x03, 0x00, 0x08)),
            invuln_flags=bytes((0x00, 0x03, 0x00, 0x0F)),
            land_duration=3,
        )
        for spec in hit_reactions.AIR_HIT_SPECS
    },
    knockdowns={
        spec.state: hit_reactions.KnockdownProfile(
            air_commands=(
                (0, CMD_JUMP_ARC_X, struct.pack('>hhh', -0x01C0, 0x0C80, -0x1800)) if spec.state in (0x120, 0x121)
                else (0, CMD_LAUNCH_ARC, struct_pack_launch_arc(-0x0E00, 0x6800, 0x0700, -0x0800)),
                (1, CMD_ACCEL_SET, struct_pack_accel(0, -0x0800)),
            ),
            air_flags=bytes((0x00, 0x03, 0x00, 0x08 if spec.state in (0x0FC, 0x0FD, 0x0FE, 0x0FF, 0x102, 0x103) else 0x0F)),
            air_end_flags=bytes((0x00, 0x03, 0x00, 0x08 if spec.state in (0x0FE, 0x0FF) else 0x0F)),
            bounce_commands=tuple(
                ((0, CMD_BOUNCE_DUST, struct_pack_bounce_dust(0x0200, -0x0800, 0, 0x0018)),) if i == 0
                else ((0, CMD_JUMP_ARC, struct.pack('>hh', 0x0280, -0x0A00)),)
                for i in range(len(spec.bounce_actions))
            ),
            bounce_flags=bytes((0x00, 0x03, 0x00, 0x0F)),
            bounce_end_flags=bytes((0x00, 0x03, 0x00, 0x0F)),
            settle_duration={
                0x0F6: 17, 0x0F7: 21, 0x0F8: 17, 0x0F9: 21,
                0x11C: 17, 0x11D: 21, 0x11E: 36, 0x11F: 32,
                0x126: 20, 0x127: 24, 0x12C: 32,
            }.get(spec.state, 13 if spec.next_state == 0x0D6 else 9),
            settle_flags=bytes((0x00, 0x03, 0x00, 0x0F)),
        )
        for spec in hit_reactions.KNOCKDOWN_SPECS
    },
)
# Jumps play stock KOF 2003's shared takeoff and landing effects (Basic Combat 04), ground
# normals its swing sounds (Basic Combat 05), and dizzy its stock $C08B sound (Basic Combat 08).
STOCK_EFFECTS = {None, STOCK_JUMP.takeoff_sound, STOCK_JUMP.landing_sound, hit_reactions.STOCK_DIZZY_SOUND,
                 *(profile.sound for profile in STOCK_NORMALS.profiles.values())}
# Throw victims (ticket 13): invented boxless steps with an attacker-relative placement each.
STOCK_THROW_VICTIMS = throw_victims.StockThrowVictims(
    {action: tuple(
        throw_victims.VictimStep(3 + index % 4, 0x04, struct.pack('>hh', -30 + 7 * index, 4 * index),
                                 bytes((0x00, 0x03, 0x00, 0x00)), 0x80 if index == len(sources) - 1 else 0x00)
        for index in range(len(sources)))
     for action, sources in throw_victims.THROW_VICTIM_STEPS.items()},
    throw_victims.EscapeProfile(32, bytes((0x00, 0x03, 0x00, 0x0F)), 0x02, b'', 0xC08A, 0x80),
)
STOCK_GUARD = guard.StockGuard(
    timing=dict.fromkeys(range(0x038, 0x044), 12),
    flags=dict.fromkeys(range(0x038, 0x044), bytes(4)),
    collapse=(dict(pushbox_step(duration=6, command=CMD_VELOCITY_ZERO),
                   control_a=0, boxes={1: pushbox_step(kind=1)['boxes'][1]}, mask=2),)
             + tuple(dict(pushbox_step(duration=6), control_a=0, boxes={}, mask=0) for _ in range(8))
             + (dict(pushbox_step(duration=6), boxes={}, mask=0),),
)
GROUND_REFERENCE = StockGroundReference(PUSHBOX_SET, GroundMotion(1375, -2125, 29501, 431, -1113), STOCK_JUMP,
                                        STOCK_NORMALS, STOCK_HIT_REACTIONS, STOCK_THROW_VICTIMS, STOCK_GUARD)
