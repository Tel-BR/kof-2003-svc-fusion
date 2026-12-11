"""KOF 2003's own special-move scripts (docs/specs/special-ops-specials, ticket 01).

Stock specials are data. A special state's handler is a stub that names a kind and a variant
(`move.w #(variant << 8 | kind),d1`) and calls SCRIPT_LOOKUP ($02A5B2), which finds the script in the
fighter's own special-move table: SCRIPT_TABLE ($07DC28) holds a word offset per fighter ID to the
fighter's root, the root a long offset per kind, each kind a long offset per variant. A shared
interpreter then runs it: MOVE_INTERPRETER ($02A600, kind 3) for a fighter's moves,
PROJECTILE_INTERPRETER ($02B07E, kind 7) for its projectiles. A script is a run of commands:

* a 32-bit command word; its bits call parameter readers in a fixed order (PHASE_ONE once when the
  command starts, PHASE_TWO every frame while it waits), each reading the words listed below;
* then, when bit 31 is set, one word: the next state (`$FFFF` deletes a projectile);
* otherwise two bytes, a wait condition (WAIT_* type, parameter) checked every frame.

Measured from the stock program (VERIFIED STATIC; runtime evidence: stock Ash's Ventose, specials
ticket 01). Only addresses, bit numbers and word counts are recorded here.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

SCRIPT_LOOKUP = 0x02A5B2
SCRIPT_TABLE = 0x07DC28
MOVE_INTERPRETER = 0x02A600
PROJECTILE_INTERPRETER = 0x02B07E
EFFECT_INTERPRETER = 0x02B1D2
KIND_MOVE = 3
KIND_PROJECTILE = 7
KIND_EFFECT = 8
PROJECTILE_STATES = 0x079672      # per-ID long: the fighter's projectile state table
EFFECT_STATES = 0x079772          # per-ID long: the fighter's effect state table ($02A4BA)
SPAWN_PROJECTILE = 0x02A820       # bits 24/25 read (flags | variant, x, y)

# (bit, words read) in the order the interpreter reads them ($02A6C4, then $02AA12).
PHASE_ONE = ((19, 0), (13, 0), (28, 1), (29, 1), (9, 0), (30, 1), (12, 0), (1, 0), (25, 3), (24, 3),
             (27, 3), (26, 3), (5, 3), (4, 0), (3, 0), (2, 0), (7, 1))
PHASE_TWO = ((20, 1), (21, 1), (22, 1), (23, 1), (16, None), (0, 1), (15, 2), (14, 2), (11, 0), (10, 0),
             (17, 1), (18, 1), (8, 1), (6, 1))
END = 31
ACTION = 28                       # word: action to play ($0272FC)
SPAWN_EFFECT = 27                 # three words: variant, x, y offsets ($02A8DA, EFFECT S)
SPAWN = 25                        # three words: flags | projectile variant, x, y offsets ($02A010)
ON_HIT = 20                       # word: next state when the attack hits (+$D9 bit 0, not bit 2)
ON_GUARD = 21                     # word: next state when it is blocked (+$D9 bits 0 and 2)
ON_STRUCK = 23                    # word: next state when the object is struck or clashes (+$DB bits 0/1)
FOLLOW_OWNER = 11                 # effect tracks its owner's position (Ash Nivose effect)
CANCEL_INDEX = 0                  # word: cancel-list index written to the command object (+$0A)
WAIT_STEP = 0                     # parameter 0: the action ended; $FF: never; n: step n reached
WAIT_EVENT = 1                    # parameter: the action's step-flag event bits (+$52/+$53 high nibbles)
WAIT_LAND = 2                     # parameter 0: vy < 0 and y <= 0, snap to floor ($02AEB4)
END_CROUCH = 5                    # Crouching Idle state ($005)


@dataclass
class Command:
    word: int
    params: Dict[int, Tuple[int, ...]] = field(default_factory=dict)
    end_state: Optional[int] = None
    wait: Optional[Tuple[int, int]] = None

    def encode(self) -> bytes:
        out = bytearray(self.word.to_bytes(4, 'big'))
        for bit, count in PHASE_ONE + PHASE_TWO:
            if self.word >> bit & 1:
                if count is None:
                    raise ValueError(f'bit {bit} (inline command list) is not supported')
                values = self.params.get(bit, ())
                if len(values) != count:
                    raise ValueError(f'bit {bit} takes {count} word(s)')
                out += b''.join((v & 0xFFFF).to_bytes(2, 'big') for v in values)
        unknown = self.word & ~((1 << END) | sum(1 << b for b, _ in PHASE_ONE + PHASE_TWO))
        if unknown:
            raise ValueError(f'command bits {unknown:#x} are not modelled')
        if self.word >> END & 1:
            out += (self.end_state & 0xFFFF).to_bytes(2, 'big')
        else:
            out += bytes(self.wait)
        return bytes(out)


def command(*, action=None, spawn=None, spawn_effect=None, on_hit=None, on_guard=None, on_struck=None,
            wait=None, end=None, extra_bits=0, extra_params=None) -> Command:
    params = dict(extra_params or {})
    word = extra_bits
    for bit, value in ((ACTION, action), (ON_HIT, on_hit), (ON_GUARD, on_guard), (ON_STRUCK, on_struck)):
        if value is not None:
            word |= 1 << bit
            params[bit] = (value,)
    if spawn is not None:
        word |= 1 << SPAWN
        params[SPAWN] = tuple(spawn)
    if spawn_effect is not None:
        word |= 1 << SPAWN_EFFECT
        params[SPAWN_EFFECT] = tuple(spawn_effect)
    if end is not None:
        word |= 1 << END
    elif wait is None:
        raise ValueError('a command either ends or waits')
    return Command(word, params, end, wait)


def decode(data: bytes, at: int, limit: int = 64) -> List[Command]:
    """Commands from `at` until one ends with bit 31 (or `limit`)."""
    word = lambda a: int.from_bytes(data[a:a + 2], 'big')
    commands = []
    for _ in range(limit):
        value = int.from_bytes(data[at:at + 4], 'big')
        at += 4
        params = {}
        for bit, count in PHASE_ONE + PHASE_TWO:
            if value >> bit & 1:
                if count is None:
                    raise ValueError(f'inline command list at 0x{at:X} is not decoded')
                params[bit] = tuple(word(at + 2 * i) for i in range(count))
                at += 2 * count
        if value >> END & 1:
            commands.append(Command(value, params, end_state=word(at)))
            return commands
        commands.append(Command(value, params, wait=(data[at], data[at + 1])))
        at += 2
    return commands


def script_address(program: bytes, fighter: int, kind: int, variant: int) -> int:
    """Where SCRIPT_LOOKUP finds a stock fighter's script."""
    long = lambda a: int.from_bytes(program[a:a + 4], 'big')
    root = SCRIPT_TABLE + int.from_bytes(program[SCRIPT_TABLE + 2 * fighter:SCRIPT_TABLE + 2 * fighter + 2], 'big')
    kind_base = root + long(root + 4 * kind)
    return kind_base + long(kind_base + 4 * variant)


def state_stub(program: bytes, address: int) -> Optional[Tuple[int, int, int]]:
    """(variant, kind, interpreter) of a stock stub `move.w #vk,d1; jsr $02A5B2; move.l #i,(a4); jmp i`."""
    code = program[address:address + 22]
    if code[:2] != b'\x32\x3c' or code[4:10] != b'\x4e\xb9' + SCRIPT_LOOKUP.to_bytes(4, 'big') or code[10:12] != b'\x28\xbc':
        return None
    vk = int.from_bytes(code[2:4], 'big')
    return vk >> 8, vk & 0xFF, int.from_bytes(code[12:16], 'big')


def stub(variant: int, kind: int, interpreter: int) -> bytes:
    """A state stub in the stock layout (22 bytes)."""
    return (b'\x32\x3c' + ((variant << 8) | kind).to_bytes(2, 'big') + b'\x4e\xb9' + SCRIPT_LOOKUP.to_bytes(4, 'big')
            + b'\x28\xbc' + interpreter.to_bytes(4, 'big') + b'\x4e\xf9' + interpreter.to_bytes(4, 'big'))
