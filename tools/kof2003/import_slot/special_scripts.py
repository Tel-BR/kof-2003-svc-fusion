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
# +$D9 after a contact ($02364C): bits 0/1 = contact, bits 2/3 = the defender did NOT guard ($03D096 returns
# a guard state only for a guarded hit). So the bit-20 reader ($02AB24: bit 0 and not bit 2) is the guard
# branch and the bit-21 reader ($02AB56: bits 0 and 2) the hit branch (VERIFIED STATIC; VERIFIED RUNTIME,
# specials ticket 03: a landed stomp leaves +$D9 = $0F).
ON_HIT = 21                       # word: next state when the attack hits (+$D9 bits 0 and 2)
ON_GUARD = 20                     # word: next state when it is blocked (+$D9 bit 0, not bit 2)
ON_STRUCK = 23                    # word: next state when the object is struck or clashes (+$DB bits 0/1)
FOLLOW_OWNER = 11                 # effect/projectile tracks its owner's position (Ash Nivose, Kyo flame)
OWNER_HURT = 17                   # word: next projectile state when owner is hurt/interrupted ($02AD52)
CANCEL_INDEX = 0                  # word: cancel-list index written to the command object (+$0A)
WAIT_STEP = 0                     # parameter 0: the action ended; $FF: never; n: step n reached
WAIT_EVENT = 1                    # parameter: the action's step-flag event bits (+$52/+$53 high nibbles)
WAIT_LAND = 2                     # parameter 0: vy < 0 and y <= 0, snap to floor ($02AEB4)
WAIT_ATTACHED_CONTACT = 31        # unused stock wait alias, opt-in for a spawn + wait command
ATTACHED_CONTACT_GUARD = 0x80     # parameter bit 7 allows guard; bits 0–6 are earliest move tick
ATTACHED_CONTACT_WAIT_PC = 0x0BB380
WAIT_TABLE = 0x02ADE8
WAIT_STEP_PC = 0x02AE68
END_CROUCH = 5                    # Crouching Idle state ($005)
NEUTRAL_JUMP = 0x00B              # Neutral Jump state ($00B -> handler $025E2C, fall loop $025E92)
JUMP_SETUP = 0x026EDC
START_ACTION = 0x0272FC
JUMP_FALL_LOOP = 0x025E92
JUMP_TICK = 0x025ECC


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


def install_attached_contact_wait(data: bytearray) -> None:
    """Place the native dispatch entry, with a normal step-end wait for the interpreter."""
    slot = WAIT_TABLE + 4 * WAIT_ATTACHED_CONTACT
    target = ATTACHED_CONTACT_WAIT_PC.to_bytes(4, 'big')
    fallback = bytes.fromhex('74004ef9') + WAIT_STEP_PC.to_bytes(4, 'big')  # moveq #0,d2; jmp WAIT_STEP
    pc = ATTACHED_CONTACT_WAIT_PC
    current = data[slot:slot + 4]
    if current == target and data[pc:pc + len(fallback)] == fallback:
        return
    if current != WAIT_STEP_PC.to_bytes(4, 'big') or data[pc:pc + len(fallback)] != b'\xff' * len(fallback):
        raise ValueError('attached projectile wait slot or routine space is occupied')
    data[pc:pc + len(fallback)] = fallback
    data[slot:slot + 4] = target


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


def air_fall_stub(fall_action: int, jump_state: int = NEUTRAL_JUMP, *, carry_vx: int = 0) -> bytes:
    """State stub (52 bytes) that enters KOF 2003's Neutral Jump fall loop ($025E92) with `fall_action`.

    Used by Air Yoga Teleport (specials ticket 02, owner decision 3): mirrors $025E2C's flag setup, sets
    state $00B so landing ($025EA2) enters Neutral Jump Landing ($017), starts `fall_action` (SVC $09C
    with vy=-2, g=0.5), and hands off to $025E92/$025ECC so KOF 2003 natively accepts air normals and
    aerial command attacks during the fall. `jump_state` is the jump the fall borrows its landing and its
    accepted commands from ($00B neutral; a stomp's bounce uses the forward jump $00C). The teleport leaves `+$D6` set, whose bit 2 the input scan
    ($024B40) reads as "an attack already started", so the stub clears it as a fresh jump's fall has it.
    """
    # carry_vx (16.16): a fighter still moving sideways gains this much forward speed (SVC's stomp bounce
    # `$04F2C2`: the jump's own vx plus one pixel forward; a neutral jump stays vertical). +$34 is vx, forward-positive.
    carry = (bytes.fromhex('4aac0034') + bytes([0x67, 8])                       # tst.l $34(a4); beq.s +8
             + bytes.fromhex('06ac') + carry_vx.to_bytes(4, 'big') + bytes.fromhex('0034')  # addi.l #v,$34(a4)
             ) if carry_vx else b''
    return (
        carry
        + b'\x4e\xb9' + JUMP_SETUP.to_bytes(4, 'big')             # jsr $026edc.l
        + bytes.fromhex('02acffbffeff00d4')                       # andi.l #$ffbffeff,$d4(a4)
        + bytes.fromhex('422c00d6')                               # clr.b $d6(a4)
        + bytes.fromhex('08ec000300d7')                           # bset.b #3,$d7(a4)
        + bytes.fromhex('397c') + jump_state.to_bytes(2, 'big') + bytes.fromhex('0020')  # move.w #jump,$20(a4)
        + b'\x30\x3c' + (fall_action & 0xFFFF).to_bytes(2, 'big')  # move.w #fall_action,d0
        + b'\x4e\xb9' + START_ACTION.to_bytes(4, 'big')           # jsr $0272fc.l
        + b'\x28\xbc' + JUMP_FALL_LOOP.to_bytes(4, 'big')         # move.l #$025e92,(a4)
        + b'\x4e\xf9' + JUMP_TICK.to_bytes(4, 'big')              # jmp $025ecc.l
    )
