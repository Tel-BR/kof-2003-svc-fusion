"""Standing and crouching normals of an imported fighter (Basic Combat 05).

Timing and boxes come from the SVC donor's own animations; damage keeps the fraction of a
life bar each normal takes in SVC; every other attack property, the step flags and the
swing sound follow what most stock KOF 2003 fighters do for the same normal.

Measured facts (SVC program, byte-swapped; KOF 2003 271-pd.bin):

- KOF dispatch is native: INPUT_SCAN indexes $024D26 (standing) and $024D36 (crouching) by
  the newest button and $024C92 adds one, giving the far state, when |dx| ($027514) is at
  least the attacker's pair-matrix threshold for that button. So $040/$043/$046/$049 are
  close and $041/$044/$047/$04A far. $025B54 plays action $025BBC[state - $40].
- SVC picks its normal in $02A3CC (standing, close while the threshold copied by $017CC0 from
  $0AB92A + table*168 + opponent*4 is above |dx|) and $02A5C6 (crouching); $019C40 reads the
  attack index from $019C7E[animation - $50], in the same layout as KOF's.
- SVC damage: $019F1E copies $0A712A[table*64 + index] to +$A2; $01A0BE scales it by the
  defender's multiplier ($0A6F46[table*4], $017DC2) less 8 above half life ($01A27C), plus
  (rnd & 15) with the sign of its low bit, over 256. Life is 224 ($017C9E).
- KOF damage ($028CF8): E1 ($70FE2) times 256 minus the defender's +$2D ($77A22 byte 0)
  plus (rnd & $1F) / 2 with the sign of its low bit, over 256, at least 1; life is 112.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Dict, Iterable, Mapping, Sequence, Tuple

import kof_compiler as compiler
import relocate_action_tables as tables

# KOF state -> (action, SVC animation). Close, far and crouching A, B, C and D.
NORMALS: Dict[int, Tuple[int, int]] = {
    0x040: (compiler.ACT_STAND_A_CLOSE, 0x50), 0x041: (compiler.ACT_STAND_A_FAR, 0x51),
    0x042: (compiler.ACT_CROUCH_A, 0x58),
    0x043: (compiler.ACT_STAND_B_CLOSE, 0x59), 0x044: (compiler.ACT_STAND_B_FAR, 0x5A),
    0x045: (compiler.ACT_CROUCH_B, 0x61),
    0x046: (compiler.ACT_STAND_C_CLOSE, 0x62), 0x047: (compiler.ACT_STAND_C_FAR, 0x63),
    0x048: (compiler.ACT_CROUCH_C, 0x6A),
    0x049: (compiler.ACT_STAND_D_CLOSE, 0x6B), 0x04A: (compiler.ACT_STAND_D_FAR, 0x6C),
    0x04B: (compiler.ACT_CROUCH_D, 0x73),
}
NORMAL_STATES = tuple(NORMALS)

SVC_FIRST_NORMAL = 0x50
SVC_ATTACK_INDEX_TABLE = 0x019C7E
SVC_DAMAGE_TABLE = 0x0A712A
SVC_CLOSE_TABLE = 0x0AB92A
SVC_CLOSE_STRIDE = 168
SVC_OPPONENTS = SVC_CLOSE_STRIDE // 4
SVC_DEFENCE_TABLE = 0x0A6F46
SVC_DEFENDERS = 36
SVC_FULL_LIFE_GUTS = 8
SVC_MAX_HP = 0xE0
KOF_MAX_HP = 0x70

# relocate_action_tables.TABLES, by original address.
REACTION, DAMAGE, ALT_DAMAGE = 0x706A2, 0x70FE2, 0x71922
KOF_DEFENCE_TABLE = tables.SMALL_TABLES[0][0]
STOCK_FIGHTER_IDS = compiler.STOCK_FIGHTER_IDS
ORIGINAL_IDS = range(0x25)
ID_COUNT = 64


def _byte(program: bytes, address: int) -> int:
    return program[address]


def _majority(values: Iterable, what: str):
    counts = Counter(values)
    value, count = counts.most_common(1)[0]
    if 2 * count <= sum(counts.values()):
        raise ValueError(f'no majority for {what}: {counts.most_common(3)}')
    return value


def _mode(values: Iterable, what: str):
    ranked = Counter(values).most_common(2)
    if len(ranked) == 2 and ranked[0][1] == ranked[1][1]:
        raise ValueError(f'no single most common value for {what}: {ranked}')
    return ranked[0][0]


# --- SVC side -----------------------------------------------------------------------------

def svc_attack_index(program: bytes, animation: int) -> int:
    return _byte(program, SVC_ATTACK_INDEX_TABLE + animation - SVC_FIRST_NORMAL)


def svc_damage(program: bytes, table: int, index: int) -> int:
    return _byte(program, SVC_DAMAGE_TABLE + table * 64 + index)


def svc_close_thresholds(program: bytes, table: int) -> bytes:
    """The donor's A, B, C, D close distances against most SVC opponents.

    KOF 2003 keeps one row per attacker for every opponent; SVC varies a few opponents, and
    the value that holds for most of them stands for all.
    """
    base = SVC_CLOSE_TABLE + table * SVC_CLOSE_STRIDE
    rows = [bytes(program[base + 4 * opponent:base + 4 * opponent + 4]) for opponent in range(SVC_OPPONENTS)]
    return _majority(rows, f'SVC table {table} close distances')


def svc_reference_multiplier(program: bytes) -> int:
    """The damage multiplier of most SVC defenders at full life."""
    values = [_byte(program, SVC_DEFENCE_TABLE + 4 * table) for table in range(SVC_DEFENDERS)]
    return _mode(values, 'SVC defence multipliers') - SVC_FULL_LIFE_GUTS


def svc_expected_loss(value: int, multiplier: int) -> float:
    """Mean HP an SVC hit takes over its 16 random multiplier offsets ($01A16A)."""
    total = 0
    for random in range(16):
        offset = -random if random & 1 else random
        loss = (value << 8) * max(1, multiplier + offset) >> 16
        total += max(loss, 1) if value else 0
    return total / 16


def kof_loss_range(damage: int, defence: int) -> Tuple[int, int]:
    losses = [_kof_loss(damage, defence, random) for random in range(32)]
    return min(losses), max(losses)


def _kof_loss(damage: int, defence: int, random: int) -> int:
    half = random >> 1
    value = (defence - half if random & 1 else defence + half) & 0xFFFF
    if value & 0xFF == 0:
        value = 1
    loss = ((damage << 8) * ((0x100 - value) & 0xFFFF) & 0xFFFFFFFF) >> 16
    return max(loss, 1) if damage else 0


def kof_expected_loss(damage: int, defence: int) -> float:
    return sum(_kof_loss(damage, defence, random) for random in range(32)) / 32


def adapted_damage(value: int, multiplier: int, defence: int) -> int:
    """KOF base damage whose mean share of a life bar is closest to the SVC hit's.

    Ties take the stronger value.
    """
    share = svc_expected_loss(value, multiplier) / SVC_MAX_HP
    return min(range(1, 128), key=lambda damage: (abs(kof_expected_loss(damage, defence) / KOF_MAX_HP - share),
                                                   -damage))


# --- stock side ---------------------------------------------------------------------------

@dataclass(frozen=True)
class StockNormals:
    """What most stock KOF 2003 fighters do for each ground normal."""
    profiles: Mapping[int, compiler.AttackProfile]   # by action
    properties: Mapping[int, Mapping[int, int]]      # table address -> attack index -> byte
    damage_offsets: Mapping[int, int]                # attack index -> E2 - E1
    wide: Mapping[int, int]                          # attack index -> wide table byte
    defence: int                                     # stock +$2D
    thresholds: Mapping[int, bytes]                  # stock attacker -> its A, B, C, D row


def _active_slots(step: dict, boxes: Dict[int, bytes]) -> set:
    return {slot for slot, box in boxes.items() if step['mask'] >> slot & 1 and box[0] & 0x7F >= 0x20}


def _stock_profile(program: bytes, action: int) -> compiler.AttackProfile:
    """One vote per stock fighter: the flags of the first step of each phase.

    The flag bytes differ from fighter to fighter after the first step, so they take the most
    common value; the attack kind, index and swing sound take a majority.
    """
    phases = {'first': [], 'startup': [], 'active': [], 'recovery': []}
    sounds, kinds, indices = [], [], []
    for fighter in STOCK_FIGHTER_IDS:
        boxes: Dict[int, bytes] = {}
        seen, voted = False, set()
        for number, step in enumerate(compiler.stock_action_steps(program, fighter, action)):
            boxes.update(step['boxes'])
            attacking = _active_slots(step, boxes)
            kinds.extend(boxes[slot][0] for slot in attacking)
            indices.extend(boxes[slot][1] for slot in attacking)
            seen |= bool(attacking)
            if number == 0:
                phase = 'first'
                sounds.append(step['sound'])
            else:
                phase = 'active' if attacking else 'recovery' if seen else 'startup'
            if phase not in voted:
                voted.add(phase)
                phases[phase].append(step['flags'])
    name = f'stock action ${action:03X}'
    flags = {phase: _mode(values, f'{name} {phase} flags') for phase, values in phases.items()}
    return compiler.AttackProfile(
        index=_majority(indices, f'{name} attack index'), kind=_majority(kinds, f'{name} attack kind'),
        sound=_majority(sounds, f'{name} swing sound'), **flags)


def stock_normals(program: bytes) -> StockNormals:
    """Read the stock majorities for the ground normals."""
    profiles = {action: _stock_profile(program, action) for action, _ in NORMALS.values()}
    indices = sorted(profile.index for profile in profiles.values())
    properties = {
        table: {index: _mode((program[table + 64 * fighter + index] for fighter in STOCK_FIGHTER_IDS),
                             f'table ${table:05X} index {index}')
                for index in indices}
        for table, _ in tables.TABLES if table not in (DAMAGE, ALT_DAMAGE)
    }
    offsets = {index: _mode(((program[ALT_DAMAGE + 64 * fighter + index]
                                  - program[DAMAGE + 64 * fighter + index]) for fighter in STOCK_FIGHTER_IDS),
                                f'alternate damage offset at index {index}')
               for index in indices}
    wide = {index: _mode((program[tables.WIDE_TABLE + tables.WIDE_ROW_SIZE * fighter + index]
                              for fighter in STOCK_FIGHTER_IDS), f'wide table index {index}')
            for index in indices}
    defence = _mode((program[KOF_DEFENCE_TABLE + 4 * fighter] for fighter in STOCK_FIGHTER_IDS),
                        'stock defence')
    thresholds = {}
    for fighter in ORIGINAL_IDS:
        base = tables.MATRIX + fighter * tables.OLD_MATRIX_STRIDE
        rows = {bytes(program[base + 4 * opponent:base + 4 * opponent + 4]) for opponent in ORIGINAL_IDS}
        if len(rows) != 1:
            raise ValueError(f'stock fighter ${fighter:02X} close distances vary by opponent')
        thresholds[fighter] = rows.pop()
    return StockNormals(profiles, properties, offsets, wide, defence, thresholds)


# --- the slot's rows ----------------------------------------------------------------------

@dataclass(frozen=True)
class NormalDamage:
    state: int
    action: int
    index: int
    svc_value: int
    svc_mean_loss: float
    kof_damage: int
    kof_mean_loss: float
    kof_range: Tuple[int, int]


def damage_table(svc_program: bytes, table: int, stock: StockNormals) -> Sequence[NormalDamage]:
    multiplier = svc_reference_multiplier(svc_program)
    rows = []
    for state, (action, animation) in NORMALS.items():
        index = svc_attack_index(svc_program, animation)
        if index != stock.profiles[action].index:
            raise ValueError(f'SVC animation ${animation:02X} attacks with index {index}, '
                             f'stock action ${action:03X} with {stock.profiles[action].index}')
        value = svc_damage(svc_program, table, index)
        damage = adapted_damage(value, multiplier, stock.defence)
        rows.append(NormalDamage(state, action, index, value, svc_expected_loss(value, multiplier), damage,
                                 kof_expected_loss(damage, stock.defence), kof_loss_range(damage, stock.defence)))
    return rows


def slot_rows(svc_program: bytes, table: int, stock: StockNormals) -> bytes:
    """The slot's rows resource, in match_install._action_entries order.

    Only the normals' attack indices are filled; the defence bytes, which only matter when the
    imported fighter is hit, stay zero until its reactions are adapted.
    """
    damage = {row.index: row.kof_damage for row in damage_table(svc_program, table, stock)}
    out = bytearray()
    for address, _ in tables.TABLES:
        row = bytearray(tables.ROW_SIZE)
        for index in damage:
            if address == DAMAGE:
                row[index] = damage[index]
            elif address == ALT_DAMAGE:
                row[index] = damage[index] + stock.damage_offsets[index]
            else:
                row[index] = stock.properties[address][index]
        out += row
    out += bytes(4 * len(tables.SMALL_TABLES))
    wide = bytearray(tables.WIDE_ROW_SIZE)
    for index in damage:
        wide[index] = stock.wide[index]
    out += wide
    out += svc_close_thresholds(svc_program, table) * ID_COUNT
    for fighter in ORIGINAL_IDS:
        out += stock.thresholds[fighter]
    return bytes(out)
