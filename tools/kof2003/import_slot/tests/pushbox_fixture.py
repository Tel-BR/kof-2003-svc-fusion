"""Invented stand-ins for the stock KOF 2003 universal pushbox set (Action $3FF) and jumps.

Tests pass it wherever the build would pass the set read from the stock program by
kof_compiler.stock_universal_pushbox_set. The values are made up; no game data.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import svc_solo_slice as svc  # noqa: E402
from kof_compiler import GroundMotion, StockGroundReference, StockJump  # noqa: E402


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
# Jumps play stock KOF 2003's shared takeoff and landing effects (Basic Combat 04), never a donor sound.
STOCK_EFFECTS = {None, STOCK_JUMP.takeoff_sound, STOCK_JUMP.landing_sound}
GROUND_REFERENCE = StockGroundReference(PUSHBOX_SET, GroundMotion(1375, -2125, 29501, 431, -1113), STOCK_JUMP)
