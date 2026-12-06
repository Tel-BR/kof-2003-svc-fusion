"""Invented stand-ins for the stock KOF 2003 universal pushbox set (Action $3FF) and jumps.

Tests pass it wherever the build would pass the set read from the stock program by
kof_compiler.stock_universal_pushbox_set. The values are made up; no game data.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import svc_solo_slice as svc  # noqa: E402
from kof_compiler import AttackProfile, GroundMotion, StockGroundReference, StockJump  # noqa: E402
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
    thresholds={fighter: bytes([40 + fighter % 7, 41, 42, 43]) for fighter in normal_attacks.ORIGINAL_IDS})
# Jumps play stock KOF 2003's shared takeoff and landing effects (Basic Combat 04) and ground
# normals its swing sounds (Basic Combat 05), never a donor sound.
STOCK_EFFECTS = {None, STOCK_JUMP.takeoff_sound, STOCK_JUMP.landing_sound,
                 *(profile.sound for profile in STOCK_NORMALS.profiles.values())}
GROUND_REFERENCE = StockGroundReference(PUSHBOX_SET, GroundMotion(1375, -2125, 29501, 431, -1113), STOCK_JUMP,
                                        STOCK_NORMALS)
