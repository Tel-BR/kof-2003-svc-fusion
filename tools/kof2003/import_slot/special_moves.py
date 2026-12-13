"""Imported specials written in KOF 2003's own special-move format (specials ticket 01).

Owner decision of 2026-12-10 (ADR 0004 amendment): a special state is a stub that names a script, the
stock interpreter runs it, and a projectile is a stock projectile object created by the script. This
module compiles a fighter's declared specials (import_slot/specials.py rows) into that format:

* command records for KOF 2003's own reader, one list per posture index like the stock lists, each record
  taken from the named stock reference (Ash Crimson, KOF 2003's stock charge fighter: his Ventose and
  Nivose records carry the same charge commands) with the imported state put in;
* one stub per special state and per projectile state, the fighter's special-move root, and its move and
  projectile scripts;
* the body action (SVC animation, hurtboxes, the spawn event on the frame SVC spawns) and the projectile
  action (SVC animation, boxes, speed), compiled from the donor;
* the projectile's attack row: damage keeps SVC's fraction of a life bar, every other property follows
  most stock travelling projectiles.

The shared part (install_shared) adds what lets an imported ID use all that: a redirect of the stock
script lookup to a 64-entry table of roots, and the dispatch that reads a registered import's own
command lists in place of the inherited ones. Only addresses, counts and generic 68000 encodings are
written here; every stock value is read from the supplied program.
"""
from __future__ import annotations

import struct
from collections import Counter
from dataclasses import dataclass, field
import hashlib
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import jump_motion
import kof_compiler as compiler
import normal_attacks
import relocate_action_tables as tables
import special_records as records_of
import special_scripts as ss
import svc_extract as E
import svc_solo_slice as S

# --- shared program area (after match_install's voice tables, $0BA300-$0BAAFF) -----------------------
AREA = 0x0BB000
SCRIPT_REDIRECT = AREA               # replaces the table read of $02A5B2
COMMAND_DISPATCH = AREA + 0x40       # a registered import's own command lists
SCRIPT_ROOTS = AREA + 0x100          # 64 longs: special-move root by fighter ID; 0 = the stock table
CANCEL_REDIRECT = SCRIPT_ROOTS + 4 * 64   # replaces the 37-entry table read of $03C6D6
AIR_JUMP_WORD = 0x24                 # root word: state of the row that needs a diagonal jump (0 = none)
CHAIN_MASK_WORD = 0x26               # root word: bit n set = a special-cancelable normal may chain into state $78+n
RUN_STATES = CANCEL_REDIRECT + 0x100 # 64 words: per-ID run-only command state ($023); 0 = none
AREA_END = RUN_STATES + 2 * 64
REDIRECT_SITE = 0x02A5B6             # `lea $07DC28.l,a0` (6 bytes) inside $02A5B2
REDIRECT_SITE_HASH = hashlib.sha256(bytes.fromhex('41f90007dc28')).hexdigest()
REDIRECT_RESUME = 0x02A5CC           # $02A5B2 after the root is in a0
CANCEL_SITE = 0x03C6DC               # `move.l #$ff,d2` (6 bytes) inside $03C6D6, before relocated $03C6E2
CANCEL_SITE_HASH = '061a6389ccbe0972b79e6055bbe4631229e0aaef0a38d1ec1c3809daf7e81c4f'
CANCEL_STOCK_RESUME = 0x03C6E2       # $03C6D6 at `lea <cancel_table>.l,a0`
CANCEL_REFUSE = 0x03C76A             # `move.w #$ffff,d0; movem.l (a7)+,d2-d3/a0-a1; rts`
CANCEL_ALLOW = 0x03C76E              # `movem.l (a7)+,d2-d3/a0-a1; rts` (keeps d0)
COMMAND_MATCHER = 0x029510           # A2 = record list -> D7 = 1 on a match
COMMAND_RETURN = 0x0294B0            # command check epilogue

# --- the stock references ------------------------------------------------------------------------------
REFERENCE_FIGHTER = 0x00             # Ash Crimson
REFERENCE_STATES = {                 # his records for the same commands (Ventose A/C, Nivose B/D)
    ('charge-back-forward', 'a'): 0x083, ('charge-back-forward', 'c'): 0x084,
    ('charge-down-up', 'b'): 0x080, ('charge-down-up', 'd'): 0x081,
}
# Stock ground command-attack records (dir + button), read from the supplied program (ADR 0005).
# (motion, button) -> (stock fighter ID, state, normalize_standalone_byte)
COMMAND_ATTACK_REFS = {
    ('forward', 'b'): (0x02, 0x07A, False),        # Shen Woo fwd+B
    ('back', 'b'): (0x00, 0x079, False),           # Ash back+B
    ('down-forward', 'b'): (0x13, 0x078, False),   # stock df+B
    ('forward', 'd'): (0x02, 0x078, False),        # Shen Woo fwd+D
    ('back', 'd'): (0x00, 0x07A, False),           # Ash back+D
    ('forward', 'c'): (0x03, 0x07B, True),         # Duo Lon fwd+C (standalone header byte from Ash $078)
}
COMMAND_DIRECTORY = 0x079872         # per-ID word offset -> 8 posture lists (index +$DD & 7)
POSTURES = 8
RECORD = 12
SPECIAL_BODY_KINDS = {1: 0x01, 2: 0x02, 3: 0x03, 4: 0x04}   # SVC and stock bodies both use 3/4 then 1/2
AIR_BODY_KINDS = {1: compiler.BOX_KIND_HURT_AIR, 2: compiler.BOX_KIND_HURT_AIR,
                  3: compiler.BOX_KIND_HURT_AIR, 4: compiler.BOX_KIND_HURT_AIR}
# SVC normal/cmd (12-14, 16-17), dive/proj (24), flame/kd (27), Chun-Li's hop kick (30) and Tenshokyaku (39, 41)
SVC_ATTACK_KINDS = (12, 13, 14, 16, 17, 24, 27, 30, 39, 41)
SVC_PROJECTILE_ATTACK_KIND = 24      # the SVC projectile's attack box
SVC_PROJECTILE_CLASH_KIND = 58       # its projectile box
# Action IDs for special bodies, projectiles, effects and command attacks in the fighter's own step directory.
FREE_ACTIONS = tuple(range(0x0A0, 0x150))


def _word(data, at):
    return int.from_bytes(data[at:at + 2], 'big')


def _long(data, at):
    return int.from_bytes(data[at:at + 4], 'big')


def _majority(values, what):
    counts = Counter(values)
    value, count = counts.most_common(1)[0]
    if 2 * count <= sum(counts.values()):
        raise ValueError(f'no majority for {what}: {counts.most_common(3)}')
    return value


def _mode(values, what):
    ranked = Counter(values).most_common(2)
    if not ranked or (len(ranked) == 2 and ranked[0][1] == ranked[1][1]):
        raise ValueError(f'no single most common value for {what}: {ranked}')
    return ranked[0][0]


def posture_lists(program: bytes, fighter: int) -> List[List[bytes]]:
    """A stock fighter's eight main command lists, as 12-byte records."""
    sub = COMMAND_DIRECTORY + _word(program, COMMAND_DIRECTORY + 2 * fighter)
    lists = []
    for posture in range(POSTURES):
        at = sub + _word(program, sub + 2 * posture)
        records = []
        while program[at:at + 4] != b'\xff' * 4:
            records.append(bytes(program[at:at + RECORD]))
            at += RECORD
        lists.append(records)
    return lists


def record_state(record: bytes) -> int:
    return _word(record, 10)


@dataclass(frozen=True)
class AttackProps:
    """Stock KOF 2003 attack table row properties + box kind for one move category (ADR 0005)."""
    properties: Mapping[int, int]    # relocated table address -> byte at the attack index
    damage_offset: int               # alternate damage minus damage at the index
    wide: int                        # wide table byte at the index
    box_kind: int                    # KOF attack box kind byte (e.g. $28 mid, $29/$2A low, $36 knockdown)


@dataclass(frozen=True)
class StockSpecials:
    """What the imported specials take from the supplied program."""
    records: Tuple[Tuple[Tuple[Tuple[str, str], bytes], ...], ...]   # per posture: ((motion, button), record)
    first_bits: int                  # extra bits of the reference move's first command
    event_wait: Tuple[int, int]      # its wait for the spawn event
    spawn_flags: int                 # high byte of its spawn word (draw priority, projectile slot)
    event_flags: bytes               # step flags of the reference body's spawn step
    body_flags: bytes                # the reference body's other steps (most common)
    projectile_kind: int             # attack box kind of most stock travelling projectiles
    projectile_index: int            # their attack index
    clash_kind: int                  # their projectile box kind
    projectile_flags: bytes          # their step flags
    properties: Mapping[int, int]    # relocated table address -> byte at the attack index
    damage_offset: int               # alternate damage minus damage at the index
    wide: int                        # wide table byte at the index
    rising: Optional[AttackProps] = None         # stock rising knockdown special (Ash Nivose)
    command: Optional[AttackProps] = None        # stock mid ground command attack (Ash $078)
    command_low: Optional[AttackProps] = None    # stock low ground command attack (box kind from crouch B)
    command_sweep: Optional[AttackProps] = None  # stock low knockdown sweep command attack (from crouch D)
    air_command: Optional[AttackProps] = None    # stock aerial command attack (Kyo $07B, overhead box kind)
    air_normal: Optional[AttackProps] = None     # stock forward-jump D (Kyo): an air hit the opponent recovers from
    whiff_sound: Optional[int] = None            # stock heavy swing sound for unvoiced command attacks
    land_flags: Optional[bytes] = None           # stock landing recovery step flags (Ash $0A8)
    program: Optional[bytes] = None              # the supplied program, for records built from a motion name
    forms: Optional[records_of.RecordForms] = None   # the stock record forms (special_records)
    multi_hit_kind: Optional[int] = None         # box kind of the non-final hits of stock multi-window actions
    fire_class: int = 0                          # burn class (+$50 bits 3-5) of Kyo's attack steps (red fire)
    special_hit: Optional[AttackProps] = None    # the ordinary ground special's hit: no knockdown, no projectile


def _first_action(program, fighter, kind, variant):
    commands = ss.decode(program, ss.script_address(program, fighter, kind, variant))
    return next((c.params[ss.ACTION][0] for c in commands if ss.ACTION in c.params), None), commands


def _travelling_projectiles(program):
    """(fighter, action) of every stock fighter whose first projectile state sets a speed."""
    found = []
    for fighter in compiler.STOCK_FIGHTER_IDS:
        table = _long(program, ss.PROJECTILE_STATES + 4 * fighter)
        stub = ss.state_stub(program, _long(program, table))
        if not stub or stub[1] != ss.KIND_PROJECTILE:
            continue
        action, _ = _first_action(program, fighter, ss.KIND_PROJECTILE, stub[0])
        if action is None:
            continue
        steps = compiler.stock_action_steps(program, fighter, action)
        if any(step['command'] == S.SET_VELOCITY for step in steps):
            found.append((fighter, action, steps))
    return found


def _attack_props(program: bytes, fighter: int, index: int, box_kind: int) -> AttackProps:
    props = {address: program[address + 64 * fighter + index]
             for address, _ in tables.TABLES
             if address not in (normal_attacks.DAMAGE, normal_attacks.ALT_DAMAGE)}
    offset = program[normal_attacks.ALT_DAMAGE + 64 * fighter + index] - program[normal_attacks.DAMAGE + 64 * fighter + index]
    wide = program[tables.WIDE_TABLE + tables.WIDE_ROW_SIZE * fighter + index]
    return AttackProps(props, offset, wide, box_kind)


def _attack_boxes(program: bytes, fighter: int, action: int) -> List[Tuple[int, int]]:
    """Every active (box_kind, attack_index) in a stock action, in step order."""
    found, boxes = [], {}
    for step in compiler.stock_action_steps(program, fighter, action):
        boxes.update(step['boxes'])
        for slot, box in boxes.items():
            if step['mask'] >> slot & 1 and box[0] & 0x7F >= 0x20:
                found.append((box[0], box[1]))
    if not found:
        raise ValueError(f'stock fighter ${fighter:02X} action ${action:03X} has no attack box')
    return found


MULTI_HIT_ACTIONS = range(0x0A0, 0x200)     # stock actions scanned for attack records sent more than once
FIRE_FIGHTER = 0x1E                           # Kyo: his attack steps burn with the stock red fire
FIRE_ACTIONS = range(0x0A0, 0x400)
STOCK_SCAN_MAX_STEPS = 80                     # longer stock actions are not single moves
BURN_CLASS_SHIFT = 3                          # burn class: bits 3-5 of a step's first flag byte
BURN_CLASS_MASK = 0x07 << BURN_CLASS_SHIFT


def _attacking_steps(steps):
    """Per step, the kinds of the attack boxes that are active in it (box kind 0x20 and up)."""
    boxes, found = {}, []
    for step in steps:
        boxes.update(step['boxes'])
        found.append([box[0] for slot, box in sorted(boxes.items())
                      if step['mask'] >> slot & 1 and box[0] & 0x7F >= 0x20])
    return found


def stock_hit_rules(program: bytes) -> Tuple[int, int]:
    """(multi-hit box kind, fire burn class) as the stock program has them.

    KOF 2003 takes every attack record a step sends as a new hit, so a stock action that sends attack
    records in more than one step hits more than once. The records before the last one use one box kind
    far more than any other: the stock light-hit kind, whose reaction pushes the opponent back slowly
    enough for the next record to land. The burn class is the nonzero class most of Kyo's attack steps carry.
    """
    kinds, classes = Counter(), Counter()
    for fighter in compiler.STOCK_FIGHTER_IDS:
        for action in FIRE_ACTIONS:
            try:
                steps = compiler.stock_action_steps(program, fighter, action)
            except (ValueError, IndexError, KeyError, struct.error):
                continue
            if not steps or len(steps) > STOCK_SCAN_MAX_STEPS:
                continue
            if fighter == FIRE_FIGHTER:
                classes.update(step['flags'][0] >> BURN_CLASS_SHIFT & 7
                               for step, on in zip(steps, _attacking_steps(steps)) if on)
            if action in MULTI_HIT_ACTIONS:
                sent = [[box[0] for box in step['boxes'].values() if box[0] & 0x7F >= 0x20] for step in steps]
                sent = [records for records in sent if records]
                for records in sent[:-1]:
                    kinds.update(records)
    classes.pop(0, None)
    if not kinds or not classes:
        raise ValueError('the stock program has no multi-hit actions or no burning attack steps')
    return _mode(kinds.elements(), 'stock multi-hit box kind'), _mode(classes.elements(), 'stock burn class')


STOCK_SPECIAL_STATES = range(0x080, 0x0C0)


def _special_hit(program, rising_kind, projectile_kind):
    """The hit most stock special states open with, leaving out the rising kind and the projectile kind: the
    properties are each table's most common byte over the states that use that box kind (plan v2)."""
    found = []
    for fighter in compiler.STOCK_FIGHTER_IDS:
        table = _long(program, 0x0704A2 + 4 * fighter)
        for state in STOCK_SPECIAL_STATES:
            try:
                stub = ss.state_stub(program, _long(program, table + 4 * state))
                if not stub or stub[1] != ss.KIND_MOVE:
                    continue
                action, _ = _first_action(program, fighter, stub[1], stub[0])
                if action is None:
                    continue
                kind, index = _attack_boxes(program, fighter, action)[0]
            except (ValueError, IndexError, KeyError):
                continue
            if kind not in (rising_kind, projectile_kind):
                found.append((fighter, kind, index))
    kind = Counter(box_kind for _, box_kind, _ in found).most_common(1)[0][0]    # plurality: 27 of 150 states
    rows = [(fighter, index) for fighter, box_kind, index in found if box_kind == kind]
    props = {address: _mode((program[address + 64 * f + i] for f, i in rows), f'table ${address:05X}')
             for address, _ in tables.TABLES
             if address not in (normal_attacks.DAMAGE, normal_attacks.ALT_DAMAGE)}
    offset = _mode((program[normal_attacks.ALT_DAMAGE + 64 * f + i] - program[normal_attacks.DAMAGE + 64 * f + i]
                    for f, i in rows), 'special hit damage offset')
    wide = _mode((program[tables.WIDE_TABLE + tables.WIDE_ROW_SIZE * f + i] for f, i in rows), 'special hit wide byte')
    return AttackProps(props, offset, wide, kind)


def stock_specials(program: bytes) -> StockSpecials:
    lists = posture_lists(program, REFERENCE_FIGHTER)
    by_state = {state: key for key, state in REFERENCE_STATES.items()}
    # Standalone header byte from Ash's forward+A ($078) so cancel-variant records (e.g. Duo Lon $07B) work standalone.
    ash_standalone_byte = next(r[0] for r in lists[0] if record_state(r) == 0x078)
    cmd_records: List[List[Tuple[Tuple[str, str], bytes]]] = [[] for _ in range(POSTURES)]
    for key, (ref_fighter, ref_state, normalize) in COMMAND_ATTACK_REFS.items():
        ref_lists = posture_lists(program, ref_fighter)
        for posture in range(POSTURES):
            for rec in ref_lists[posture]:
                if record_state(rec) == ref_state:
                    fixed = bytes([ash_standalone_byte]) + rec[1:] if normalize else rec
                    cmd_records[posture].append((key, fixed))
                    break
    records = tuple(
        tuple([(by_state[record_state(r)], r) for r in recs if record_state(r) in by_state] + cmd_records[p])
        for p, recs in enumerate(lists)
    )
    if not any(records):
        raise ValueError('the stock reference has no charge records')
    # The reference move: Ash's Ventose A (its state stub names the script).
    table = _long(program, 0x0704A2 + 4 * REFERENCE_FIGHTER)
    variant, kind, _ = ss.state_stub(program, _long(program, table + 4 * REFERENCE_STATES['charge-back-forward', 'a']))
    body, commands = _first_action(program, REFERENCE_FIGHTER, kind, variant)
    first, spawn = commands[0], next(c for c in commands if ss.SPAWN in c.params)
    first_bits = first.word & ~(1 << ss.ACTION)
    if first.wait[0] != ss.WAIT_EVENT:
        raise ValueError('the reference move does not wait for a spawn event')
    event = first.wait[1]
    steps = compiler.stock_action_steps(program, REFERENCE_FIGHTER, body)
    event_steps = [s['flags'] for s in steps if (s['flags'][2] & 0xF0) & event]
    if len(event_steps) != 1:
        raise ValueError('the reference body does not mark one spawn step')
    others = [s['flags'] for s in steps if not (s['flags'][2] & 0xF0) & event]
    projectiles = _travelling_projectiles(program)
    attack, clash, flags = [], [], []
    for fighter, action, steps in projectiles:
        boxes, attack_box, others_kinds = {}, None, set()
        for step in steps:
            boxes.update(step['boxes'])
            for slot, box in boxes.items():
                if step['mask'] >> slot & 1:
                    if box[0] & 0x7F >= 0x20:
                        attack_box = attack_box or (box[0], box[1])
                    else:
                        others_kinds.add(box[0])
        if attack_box:
            attack.append((fighter, attack_box))
        clash.extend(others_kinds)
        flags.append(steps[0]['flags'])
    # The ordinary fireball: the attack index most travelling projectiles use, then the box kind most of
    # those use. Its properties come from the stock fighters that have both.
    index = _majority((box[1] for _, box in attack), 'stock projectile attack index')
    kind = _majority((box[0] for _, box in attack if box[1] == index), 'stock projectile attack kind')
    fighters = [fighter for fighter, box in attack if box == (kind, index)]
    properties = {address: _mode((program[address + 64 * f + index] for f in fighters), f'table ${address:05X}')
                  for address, _ in tables.TABLES
                  if address not in (normal_attacks.DAMAGE, normal_attacks.ALT_DAMAGE)}
    offset = _mode(((program[normal_attacks.ALT_DAMAGE + 64 * f + index]
                     - program[normal_attacks.DAMAGE + 64 * f + index]) for f in fighters), 'damage offset')
    wide = _mode((program[tables.WIDE_TABLE + tables.WIDE_ROW_SIZE * f + index] for f in fighters), 'wide byte')
    # Rising knockdown special (Ash Nivose B, $080 -> action $0A7 airborne hit, landing action $0A8)
    nv_var, nv_kind, _ = ss.state_stub(program, _long(program, table + 4 * REFERENCE_STATES['charge-down-up', 'b']))
    nv_body, nv_cmds = _first_action(program, REFERENCE_FIGHTER, nv_kind, nv_var)
    rising_kind, rising_index = _attack_boxes(program, REFERENCE_FIGHTER, nv_body)[-1]
    rising = _attack_props(program, REFERENCE_FIGHTER, rising_index, rising_kind)
    nv_land_act = [c.params[ss.ACTION][0] for c in nv_cmds if ss.ACTION in c.params][-1]
    land_flags = compiler.stock_action_steps(program, REFERENCE_FIGHTER, nv_land_act)[0]['flags']
    # Ground command attack (Ash fwd+A, $078 -> action $0A2); low variant borrows crouch B's low box kind.
    cm_var, cm_kind, _ = ss.state_stub(program, _long(program, table + 4 * 0x078))
    cm_body, _ = _first_action(program, REFERENCE_FIGHTER, cm_kind, cm_var)
    cmd_kind, cmd_index = _attack_boxes(program, REFERENCE_FIGHTER, cm_body)[0]
    command = _attack_props(program, REFERENCE_FIGHTER, cmd_index, cmd_kind)
    crouch_b_profile = normal_attacks._stock_profile(program, compiler.ACT_CROUCH_B)
    command_low = AttackProps(command.properties, command.damage_offset, command.wide, crouch_b_profile.kind)
    crouch_d_profile = normal_attacks._stock_profile(program, compiler.ACT_CROUCH_D)
    command_sweep = _attack_props(program, REFERENCE_FIGHTER, crouch_d_profile.index, crouch_d_profile.kind)
    # Aerial command attack (Kyo down+C, $07B -> overhead air box kind $2C).
    kyo_table = _long(program, 0x0704A2 + 4 * 0x1E)
    ac_var, ac_kind, _ = ss.state_stub(program, _long(program, kyo_table + 4 * 0x07B))
    ac_body, _ = _first_action(program, 0x1E, ac_kind, ac_var)
    ac_box_kind, ac_index = _attack_boxes(program, 0x1E, ac_body)[0]
    air_command = _attack_props(program, 0x1E, ac_index, ac_box_kind)
    # A stomp that lands on a jumping opponent does not knock him down in SVC: he recovers in the air and lands
    # on his feet (ticket 03, `cl-stomphit`). Kyo's forward-jump D is that kind of air hit in KOF 2003.
    an_box_kind, an_index = _attack_boxes(program, 0x1E, compiler.ACT_JUMP_D_FWD)[0]
    air_normal = _attack_props(program, 0x1E, an_index, an_box_kind)
    whiff_sound = normal_attacks._stock_profile(program, compiler.ACT_STAND_D_FAR).sound
    multi_hit_kind, fire_class = stock_hit_rules(program)
    # The reference's slot, without its bit 15: that bit keeps the projectile behind the thrower ($02A8B2),
    # while most stock projectiles, and SVC's boom, are drawn over the thrower.
    spawn_flags = spawn.params[ss.SPAWN][0] >> 8 & 0x7F
    return StockSpecials(records, first_bits, first.wait, spawn_flags, event_steps[0],
                         _mode(others, 'reference body flags'), kind, index,
                         _majority(clash, 'stock projectile box kind'), _mode(flags, 'stock projectile flags'),
                         properties, offset, wide,
                         rising=rising, command=command, command_low=command_low,
                         command_sweep=command_sweep, air_command=air_command, air_normal=air_normal,
                         whiff_sound=whiff_sound, land_flags=land_flags,
                         program=program, forms=records_of.stock_forms(program),
                         multi_hit_kind=multi_hit_kind, fire_class=fire_class,
                         special_hit=_special_hit(program, rising.box_kind, kind))


# --- compiling a fighter's specials ----------------------------------------------------------------------

@dataclass
class CompiledSpecials:
    handlers: Dict[int, int]                 # state -> stub address
    actions: Dict[int, bytes]                # action -> step script
    commands: bytes                          # the slot's command directory
    blob: bytes                              # stubs, projectile/effect states, root and scripts
    root: int                                # address of the special-move root
    projectile_states: int                   # address of the projectile state table
    attacks: Dict[int, object] = field(default_factory=dict)  # attack index -> KOF damage or (damage, AttackProps)
    effect_states: Optional[int] = None      # address of the effect state table ($079772)
    run_state: Optional[int] = None          # run-only command state ($023) for RUN_STATES
    attached_contact_wait: bool = False


def _generated_records(stock, rows, donor_keys):
    """Records built from the declared motion for every (motion, button) the donor lists do not hold:
    (motions, command attacks). Two-button and air records are read first, then longer motions, so the
    more specific command wins; command attacks come last (run-only after directional ones)."""
    program, forms = getattr(stock, 'program', None), getattr(stock, 'forms', None)
    motions, commands, run_commands = [], [], []
    if program is None or forms is None:
        return motions, commands
    for special in rows:
        height = special.air_height if special.aerial else None
        for motion in special.motions():
            for strength in special.strengths:
                if not special.aerial and (motion, strength.button) in donor_keys:
                    continue
                if motion in records_of.PATTERN_MOTIONS:
                    record = records_of.special_record(program, forms, motion, strength.button, strength.state,
                                                       air_height=height)
                    rank = (-len(strength.button), 0 if height else 1, -len(records_of.PATTERN_MOTIONS[motion]))
                    motions.append((rank, record))
                elif motion in records_of.DIRECTIONS and special.command_attack:
                    commands.append((0, records_of.command_record(forms, motion, strength.button, strength.state,
                                                                  air_height=height)))
                elif motion == 'run' and special.command_attack:
                    run_commands.append((0, records_of.run_record(forms, strength.button, strength.state)))
                elif motion == 'button' and special.command_attack and special.aerial and special.chain_from is None:
                    run_commands.append((0, records_of.air_button_record(forms, strength.button, strength.state,
                                                                         height)))
    return sorted(motions, key=lambda item: item[0]), commands + run_commands


def cancel_parents(rows):
    """Names of the rows whose cancel list holds chained rows, in order; the position is the cancel-list index."""
    parents = []
    for special in rows:
        if special.chain_from is not None and special.chain_from not in parents:
            parents.append(special.chain_from)
    return parents


def command_directory(stock: StockSpecials, rows) -> bytes:
    """Own command lists: +0 main subtable offset, +2 cancel subtable offset (0 = none), +4 cancel
    count, then the main subtable (one offset per posture, from the subtable) and the lists."""
    # Donor records in stock.records are ground-only; aerial rows always come from _generated_records.
    states = {(motion, strength.button): strength.state
              for special in rows if not special.aerial
              for motion in special.motions() for strength in special.strengths}
    donor_keys = {key for records in stock.records for key, _ in records}
    built = _generated_records(stock, rows, donor_keys)
    lists = []
    for records in stock.records:
        out = bytearray()
        if records:                      # the postures the donor reference is read in
            for _, record in built[0]:
                out += record
        for key, record in records:
            if key in states:
                out += record[:10] + states[key].to_bytes(2, 'big')
        if records:
            for _, record in built[1]:
                out += record
        lists.append(bytes(out) + b'\xff' * 4)
    header = 6
    sub = header
    data = bytearray(header + 2 * POSTURES)
    data[0:2] = sub.to_bytes(2, 'big')
    unique = {}
    for posture, body in enumerate(lists):
        if body not in unique:
            unique[body] = len(data) - sub
            data += body
        data[sub + 2 * posture:sub + 2 * posture + 2] = unique[body].to_bytes(2, 'big')
    if all(body == b'\xff' * 4 for body in lists):
        raise ValueError('no declared special has a stock command record')
    parents = cancel_parents(rows)
    if parents:
        # Cancel lists (+2 subtable, +4 count): list i holds the records of the rows that chain from parent i.
        # They are read only while a move that opened the list is running (its CANCEL_INDEX), never from idle.
        cancel_sub = len(data)
        data += bytes(2 * len(parents))
        for index, parent in enumerate(parents):
            records = b''
            for special in rows:
                if special.chain_from == parent:
                    if special.motion != 'button':
                        raise ValueError(f'{special.name}: only a bare-button row can be chained')
                    for strength in special.strengths:
                        records += records_of.air_button_record(stock.forms, strength.button, strength.state,
                                                                special.air_height, chained=True)
            data[cancel_sub + 2 * index:cancel_sub + 2 * index + 2] = (len(data) - cancel_sub).to_bytes(2, 'big')
            data += records + b'\xff' * 4
        data[2:4] = cancel_sub.to_bytes(2, 'big')
        data[4:6] = len(parents).to_bytes(2, 'big')
    return bytes(data)


def _route(words, row, what):
    if words is None:
        return None
    if row not in words:
        raise ValueError(f'SVC sound row {row} ({what}) has no Route F word')
    return words[row]      # None: the row is declared silent until its sample is routed


def _decoded(script):
    steps, at = [], 0
    while at < len(script):
        step = S.decode_step(script, at)
        steps.append(step)
        at = step['end']
    return steps


def _encoded(steps):
    return b''.join(S.encode_step(step) for step in steps)


def _body_projectile_kinds(animation):
    """The projectile attack and clash boxes that an SVC body animation carries itself (SVC's weak Kikoken keeps
    its hit and clash boxes on Chun-Li's own animation; the drawn ball is a separate object without boxes)."""
    return {box.kind for step in animation.steps if not step.is_frame and step.box
            for box in (step.box,)} & {SVC_PROJECTILE_ATTACK_KIND, SVC_PROJECTILE_CLASH_KIND}


def body_action(fighter, special, strength, stock, *, start_sound, spawn_sound, action, attack_index=None):
    animation = fighter.animations[strength.svc_animation]
    frames = [step for step in animation.steps if step.is_frame]
    event = [index for index, step in enumerate(frames) if step.flags and step.flags[1] & 0x80]
    if special.projectile is not None and len(event) != 1:
        raise ValueError(f'{special.name}: SVC animation ${strength.svc_animation:03X} does not mark one spawn frame')
    kinds = dict(SPECIAL_BODY_KINDS)
    carried = _body_projectile_kinds(animation)
    if SVC_PROJECTILE_ATTACK_KIND in carried:
        kinds[SVC_PROJECTILE_ATTACK_KIND] = stock.projectile_kind
    if SVC_PROJECTILE_CLASH_KIND in carried:
        kinds[SVC_PROJECTILE_CLASH_KIND] = stock.clash_kind
    script = compiler.compile_animation_to_step_script(animation, fighter, action, sound_map={},
                                                       stop_motion=True, box_kinds=kinds)
    steps = _decoded(script)
    shown: Dict[int, bytes] = {}
    attacking = False
    for index, step in enumerate(steps):
        step['flags'] = stock.event_flags if event and index == event[0] else stock.body_flags
        # SVC's weak Kikoken hits once; KOF 2003 lets an attack hit again on each new step unless the step
        # carries the single-hit mark, so every step from the first carried attack has it.
        attacking |= any(box[0] == stock.projectile_kind for box in step['boxes'].values())
        if attacking:
            step['mask'] |= compiler.STEP_SINGLE_HIT
        for slot in list(step['boxes']):
            box = step['boxes'][slot]
            if box[0] == stock.projectile_kind:
                if attack_index is not None:
                    box = box[:1] + bytes([attack_index]) + box[2:]
                # Re-sending an unchanged attack box starts a second hit in KOF 2003 (the weak Kikoken hit twice
                # up close, ticket 03 Rehearsal); the mask keeps the box active instead.
                if shown.get(slot) == box:
                    del step['boxes'][slot]
                    continue
                step['boxes'][slot] = box
            shown[slot] = box
        for slot in list(shown):
            if not step['mask'] >> slot & 1:
                del shown[slot]
    if start_sound is not None:
        steps[0]['sound'] = start_sound
    if spawn_sound is not None and event:
        steps[event[0]]['sound'] = spawn_sound
    return _encoded(steps)


def _tall_box(box, origin, height):
    """The same box, centred and sized to cover (bottom, top) px above the floor."""
    bottom, top = height
    centre, half = (bottom + top) // 2, (top - bottom) // 2
    if (bottom + top) % 2 or (top - bottom) % 2 or (centre - origin) % 2 or not 0 < half < 256:
        raise ValueError(f'clash height {height} cannot be encoded around a projectile at {origin}')
    return box[:3] + ((centre - origin) // 2).to_bytes(1, 'big', signed=True) + box[4:5] + bytes([half])


def projectile_spawn(strength, projectile):
    """(frame, px in front, px above the floor) where this strength's projectile appears."""
    return strength.projectile_spawn or (projectile.spawn_frame, projectile.offset_x, projectile.offset_y)


def projectile_action(fighter, strength, stock, index, projectile, *, action, attack_kind=None,
                      sound_0=None):
    animation = fighter.animations[strength.projectile_animation]
    atk_kind = attack_kind if attack_kind is not None else stock.projectile_kind
    kinds = {SVC_PROJECTILE_ATTACK_KIND: atk_kind, 27: atk_kind, SVC_PROJECTILE_CLASH_KIND: stock.clash_kind}
    stationary = not projectile.follow_owner and not strength.projectile_speed
    if projectile.follow_owner or stationary:
        # An attached flame, or a ball that does not travel (the weak Kikoken): played once, no velocity.
        step_cmds = None
        loop = False
    else:
        speed = round(strength.projectile_speed / 256)          # 16.16 px per frame -> KOF 8.8
        step_cmds = {0: (compiler.CMD_VELOCITY_SET, compiler.struct_pack_velocity(speed, 0))}
        loop = True
    script = compiler.compile_animation_to_step_script(
        animation, fighter, action, loop=loop, box_kinds=kinds,
        stop_motion=projectile.follow_owner or stationary, step_commands=step_cmds)
    steps = _decoded(script)
    flags = bytearray(stock.projectile_flags)
    if projectile.burn:
        flags[0] = flags[0] & ~BURN_CLASS_MASK | stock.fire_class << BURN_CLASS_SHIFT
    for step in steps:
        step['flags'] = bytes(flags)
        for slot, box in step['boxes'].items():
            if box[0] == atk_kind:
                step['boxes'][slot] = box[:1] + bytes([index]) + box[2:]
            elif box[0] == stock.clash_kind and projectile.clash_height:
                step['boxes'][slot] = _tall_box(box, projectile_spawn(strength, projectile)[2],
                                                projectile.clash_height)
    if sound_0 is not None:
        steps[0]['sound'] = sound_0
        steps[0]['control_b'] |= 0x80
    return _encoded(steps)


def _step_action(fighter, anim_id, stock, *, action, attack_kind=None, attack_index=None,
                 stop_motion=True, step_commands=None, sound_0=None, sound_1=None,
                 sound_map=None, mark_event=False, hold_end=False, flags=None, low=False,
                 body_kinds=SPECIAL_BODY_KINDS, preserve_special_cancel=False,
                 final_hit_extra_half_width=0, cancel_from_frame=None, overhead=False, light_multi_hit=True):
    """Compile one SVC animation into a KOF 2003 special/command-attack step script."""
    animation = fighter.animations[anim_id]
    frames = [step for step in animation.steps if step.is_frame]
    event = [index for index, step in enumerate(frames) if step.flags and step.flags[1] & 0x80]
    if mark_event and not event:
        raise ValueError(f'SVC animation ${anim_id:03X} does not mark an event frame')
    kinds = dict(body_kinds)
    if attack_kind is not None:
        for k in SVC_ATTACK_KINDS:
            kinds[k] = attack_kind
    # Translate SVC op=$FB (instant horizontal pixel shift; negative = forward) into KOF 2003
    # step command $04 (CMD_VELOCITY_ADD: facing-aware instant dx, dy in pixels).
    merged_cmds = dict(step_commands) if step_commands else {}
    pending_dx, frame_idx = 0, 0
    for s in animation.steps:
        if not s.is_frame:
            if s.opcode == 0xFB and s.velocity_dx:
                pending_dx += -s.velocity_dx
        else:
            if pending_dx and frame_idx not in merged_cmds:
                merged_cmds[frame_idx] = (compiler.CMD_VELOCITY_ADD, struct.pack('>hh', pending_dx, 0))
            pending_dx = 0
            frame_idx += 1
    script = compiler.compile_animation_to_step_script(
        animation, fighter, action, sound_map=sound_map or {}, stop_motion=stop_motion,
        step_commands=merged_cmds or None, box_kinds=kinds)
    steps = _decoded(script)
    # SVC marks the single-hit bit on frames before the attack is out too (Down-forward + C: frames 3-6 of a
    # move whose box starts on frame 9). KOF 2003 keeps the whole action single-hit once any step has it
    # (`+$0C` bit 2, cleared only by mask bit $10), so only the steps from the first active attack carry it.
    first_attack = None
    if attack_kind is not None:
        shown = {}
        for index, step in enumerate(steps):
            shown.update(step['boxes'])
            if any(step['mask'] >> slot & 1 and box[0] == attack_kind for slot, box in shown.items()):
                first_attack = index
                break
    raw_flags = bytearray(flags if flags is not None else stock.body_flags)
    raw_flags[2] &= 0xF0   # no special-to-special cancel or Super Cancel (ADR 0003)
    if low:
        raw_flags[1] |= 0x40   # KOF 2003 low-attack guard flag (same bit as Crouch B/D)
    if overhead:
        raw_flags[1] |= 0x20   # cannot be guarded crouching ($03D096 tests +$51 bit 5; stock jump attacks, Kyo $0BF)
    base_flags = bytes(raw_flags)
    event_flags = bytearray(stock.event_flags)
    event_flags[2] &= 0xF0
    event_flags_bytes = bytes(event_flags)
    prev_atk: Dict[int, bytes] = {}
    for index, step in enumerate(steps):
        step_flags = bytearray(event_flags_bytes if (mark_event and index == event[0]) else base_flags)
        svc_f0 = frames[index].flags[0] if index < len(frames) and frames[index].flags else 0
        svc_f1 = frames[index].flags[1] if index < len(frames) and frames[index].flags else 0
        if preserve_special_cancel and (svc_f1 & 0x04):
            step_flags[2] = (step_flags[2] & 0xF0) | 0x07
        if cancel_from_frame is not None and index >= cancel_from_frame:
            step_flags[2] = (step_flags[2] & 0xF0) | 0x07     # the chained row's cancel window (ADR 0003 flag)
        step['flags'] = bytes(step_flags)
        if (attack_kind is not None and svc_f0 & compiler.SVC_FRAME_SINGLE_HIT
                and first_attack is not None and index >= first_attack):
            step['mask'] |= compiler.STEP_SINGLE_HIT
        if attack_kind is not None and attack_index is not None:
            for slot in list(step['boxes']):
                box = step['boxes'][slot]
                if box[0] == attack_kind:
                    patched = box[:1] + bytes([attack_index]) + box[2:]
                    # Re-emitting an unchanged attack box in KOF 2003 starts a second hit; keep the slot
                    # active via mask unless SVC explicitly marks a new hit (flags[0] & 0x40).
                    if prev_atk.get(slot) == patched and not (svc_f0 & 0x40):
                        del step['boxes'][slot]
                    else:
                        step['boxes'][slot] = patched
                        prev_atk[slot] = patched
                elif slot in prev_atk:
                    del prev_atk[slot]
            for slot in list(prev_atk):
                if not (step['mask'] >> slot & 1):
                    del prev_atk[slot]
    # A move that hits more than once (no single-hit mark): every hit but the last uses the stock light-hit kind.
    # The command-attack kind pushes the opponent 13.5 px per frame, out of reach before the next window; the
    # light kind pushes 7 px per frame (VERIFIED RUNTIME, specials ticket 02). The last hit keeps the move's own.
    if attack_kind is not None:
        windows = [step for step in steps if any(box[0] == attack_kind for box in step['boxes'].values())]
        if (light_multi_hit and stock.multi_hit_kind is not None
                and not any(step['mask'] & compiler.STEP_SINGLE_HIT for step in steps)):
            for step in windows[:-1]:
                for slot, box in step['boxes'].items():
                    if box[0] == attack_kind:
                        step['boxes'][slot] = bytes([stock.multi_hit_kind]) + box[1:]
        if final_hit_extra_half_width:
            if len(windows) != 2:
                raise ValueError(f'action ${action:03X}: the final-hit allowance requires two attack windows')
            for slot, box in windows[-1]['boxes'].items():
                if box[0] == attack_kind:
                    width = box[4] + final_hit_extra_half_width
                    if not box[4] < width <= 255:
                        raise ValueError(f'action ${action:03X}: invalid final-hit half-width {width}')
                    windows[-1]['boxes'][slot] = box[:4] + bytes([width]) + box[5:]
    if sound_0 is not None:
        steps[0]['sound'] = sound_0
        steps[0]['control_b'] |= 0x80
    if sound_1 is not None and len(steps) > 1:
        steps[1]['sound'] = sound_1
        steps[1]['control_b'] |= 0x80
    if hold_end:
        steps[-1]['control_a'] |= compiler.END_HOLD
    return _encoded(steps)


def _effect_action(fighter, anim_id, stock, *, action):
    """Compile a pure visual effect animation (e.g. Somersault Kick flash arc)."""
    animation = fighter.animations[anim_id]
    script = compiler.compile_animation_to_step_script(
        animation, fighter, action, sound_map={}, stop_motion=True, box_kinds={})
    steps = _decoded(script)
    for step in steps:
        step['flags'] = stock.body_flags
    return _encoded(steps)


def _vanish_action(fighter, anim_id, stock, *, action):
    """A projectile's own vanishing animation: drawn where it ended, no boxes and no speed (it stays)."""
    animation = fighter.animations[anim_id]
    script = compiler.compile_animation_to_step_script(
        animation, fighter, action, sound_map={}, stop_motion=True, box_kinds={})
    steps = _decoded(script)
    for step in steps:
        step['flags'] = stock.projectile_flags
    return _encoded(steps)


def repeat_turns(script, turns, own_kind, light_kind, *, indices=None, light_last=False):
    """One action that plays `script` `turns` times; every hit but the last uses the stock light-hit kind.

    Intent: the knockback of the move's own kind (13.5 px per frame for a command attack) should not carry the
    opponent out of reach of the next turn; the light kind pushes 7 px. HYPOTHESIS: on the replay Spinning Bird D
    still lands 4 of 6 hits with it (ticket 03), so the push is not the whole cause."""
    steps = _decoded(script)
    result = [dict(step, boxes=dict(step['boxes'])) for _ in range(turns) for step in steps]
    # Only the last turn ends the action: an end mark (S.END_RESTART/END_HOLD) inside would stop it after one turn.
    for step in result[:-1]:
        step['control_a'] &= ~(S.END_RESTART | S.END_HOLD)
    if light_kind is not None:
        # each emission of an attack box is one hit; all but the last become the light kind
        emissions = [(index, slot) for index, step in enumerate(result)
                     for slot, box in step['boxes'].items() if box[0] == own_kind]
        for index, slot in (emissions if light_last else emissions[:-1]):
            result[index]['boxes'][slot] = bytes([light_kind]) + result[index]['boxes'][slot][1:]
    if indices is not None:
        # one attack index per hit: SVC scales each later hit of a combo down (Spinning Bird D 10, 5, 2, 1, 1, 1)
        emissions = [(index, slot) for index, step in enumerate(result)
                     for slot, box in step['boxes'].items() if box[0] in (own_kind, light_kind)]
        for (index, slot), attack in zip(emissions, indices):
            box = result[index]['boxes'][slot]
            result[index]['boxes'][slot] = box[:1] + bytes([attack]) + box[2:]
    return _encoded(result)


def trim_ticks(script, ticks):
    """The same step script fitted to `ticks` ticks: cut (the last step shortened) or, when the animation is shorter,
    its last step held until then (df+D: SVC holds $083 until the apex, `$04F1D4`)."""
    steps, used = [], 0
    for step in _decoded(script):
        if used >= ticks:
            break
        step['duration'] = min(step['duration'], ticks - used)
        used += step['duration']
        steps.append(step)
    while used < ticks:
        extra = min(255 - steps[-1]['duration'], ticks - used)
        if extra <= 0:
            raise ValueError(f'cannot hold the last step for {ticks - used} more ticks')
        steps[-1]['duration'] += extra
        used += extra
    if not steps[-1]['control_a'] & (S.END_RESTART | S.END_HOLD):
        steps[-1]['control_a'] |= S.END_HOLD     # the action must end there for a WAIT_STEP 0 to move on
    return _encoded(steps)


def _arc_cmd(vx_16_16: int, vy_16_16: int, gravity_16_16: int) -> Tuple[int, bytes]:
    """CMD_JUMP_ARC_X setting both vx and vy (even when vx == 0) plus gravity."""
    vx = round(vx_16_16 / 256)
    vy = round(vy_16_16 / 256)
    ay = jump_motion.gravity_operand(gravity_16_16) if gravity_16_16 else 0
    return compiler.CMD_JUMP_ARC_X, struct.pack('>hhh', vx, vy, ay)


CMD_HORIZONTAL = 0x14    # vx, ax only ($011320); KOF's vertical twin is CMD_JUMP_ARC $16 ($01135A) (HYPOTHESIS: id)
HIT_FREEZE_COVER = 14    # ticks a hit's freeze can last (stock hitstop is 10-12 frames)


def command_at_tick(script, tick, command):
    """The same step script with `command` (id, operands) run on animation tick `tick`; a step that spans the tick
    is split there (the second part re-sends no box: the mask keeps the box active)."""
    steps, used = [], 0
    for step in _decoded(script):
        start, end = used, used + step['duration']
        used = end
        if start < tick < end:
            first = dict(step, duration=tick - start)
            second = dict(step, duration=end - tick, boxes={}, sound=None)
            first['control_a'] &= 0x0F
            if step['command']:
                raise ValueError(f'tick {tick} splits a step that already runs a command')
            second['command'], second['operands'] = command
            steps += [first, second]
            continue
        if start == tick:
            if step['command']:
                raise ValueError(f'tick {tick} lands on a step that already runs a command')
            step['command'], step['operands'] = command
        steps.append(step)
    if tick >= used:
        raise ValueError(f'tick {tick} is past the action ({used} ticks)')
    return _encoded(steps)


def _vertical_arc_cmd(vy_16_16: int, gravity_16_16: int) -> Tuple[int, bytes]:
    """CMD_JUMP_ARC: vertical speed and gravity only, the horizontal speed kept ($01135A)."""
    return compiler.CMD_JUMP_ARC, struct.pack('>hh', round(vy_16_16 / 256), jump_motion.gravity_operand(gravity_16_16))


def _slide_cmd(vx_16_16: int, x_scale_16: int) -> Tuple[int, bytes]:
    """CMD_LAUNCH_ARC for a decelerating ground slide (KOF x_scale is 1.15; SVC is 0.16)."""
    return compiler.CMD_LAUNCH_ARC, compiler.struct_pack_launch_arc(round(vx_16_16 / 256), x_scale_16 >> 1, 0, 0)


def _anim_sound_map(fighter, anim_id, sound_words):
    """Map internal SVC animation sound cues (e.g. stretch 2636, teleport voice 2578) to Route F words."""
    cues = {s.sound_id for s in fighter.animations[anim_id].steps if s.opcode == E.OP_SOUND and s.sound_id}
    if not cues or sound_words is None:
        return {}
    return {cue: _route(sound_words, cue, f'anim ${anim_id:03X} cue {cue}') for cue in cues}


def compile_specials(fighter, svc_program, rows, stock: StockSpecials, *, base, free_actions, sound_words,
                     table, borrowed=None) -> CompiledSpecials:
    """Everything a fighter's declared specials need; `base` is where the blob will be placed.

    `borrowed` maps (SVC table, animation) to a fighter view whose frames were appended to this fighter
    (borrowed_animation.fighter_view): the vanish a projectile takes from another table."""
    actions, handlers, attacks = {}, {}, {}
    free = iter(free_actions)
    move_scripts, projectile_scripts, effect_scripts = [], [], []
    svc_mult = normal_attacks.svc_reference_multiplier(svc_program)
    run_state = None
    air_fall_action = None
    air_fall_state = None
    bounce_stubs = []

    def alloc_attack(svc_attack_index: int, props: Optional[AttackProps]) -> int:
        dmg = normal_attacks.adapted_damage(normal_attacks.svc_damage(svc_program, table, svc_attack_index),
                                            svc_mult, 0x11)
        val = dmg if props is None else (dmg, props)
        # Reuse an identical (damage, props) slot if already allocated for this fighter.
        for existing, existing_val in attacks.items():
            if existing_val == val:
                return existing
        idx = stock.projectile_index + len(attacks)
        attacks[idx] = val
        return idx

    def alloc_damage(dmg: int, props: AttackProps) -> int:
        for existing, existing_val in attacks.items():
            if existing_val == (dmg, props):
                return existing
        idx = stock.projectile_index + len(attacks)
        attacks[idx] = (dmg, props)
        return idx

    def route_opt(row, label):
        return _route(sound_words, row, label) if row else None

    for special in rows:
        if special.motion == 'run':
            if len(special.strengths) != 1 or run_state is not None:
                raise ValueError(f'{special.name}: only one run-command state per fighter is supported')
            run_state = special.strengths[0].state

        if special.projectile is not None:
            proj = special.projectile
            proj_props = stock.rising if proj.knockdown else None
            vanish = None
            # A vanish from another SVC table needs its frames appended to this fighter (`borrowed`); without
            # them such a projectile is deleted at once.
            if proj.vanish_animation is not None:
                source = fighter if proj.vanish_table is None else (borrowed or {}).get(
                    (proj.vanish_table, proj.vanish_animation))
                if source is not None:
                    vanish = next(free)
                    actions[vanish] = _vanish_action(source, proj.vanish_animation, stock, action=vanish)
            start_snd = route_opt(special.start_sound_row, 'start')
            spawn_snd = route_opt(special.spawn_sound_row, 'spawn')
            extra_spawn_snd = route_opt(special.extra_spawn_sound_row, 'spawn-sfx')
            for strength in special.strengths:
                _, spawn_x, spawn_y = projectile_spawn(strength, proj)
                proj_index = alloc_attack(strength.svc_attack_index, proj_props)
                flying = len(projectile_scripts)
                projectile = next(free)
                atk_kind = proj_props.box_kind if proj_props is not None else stock.projectile_kind
                actions[projectile] = projectile_action(
                    fighter, strength, stock, proj_index, proj, action=projectile,
                    attack_kind=atk_kind, sound_0=extra_spawn_snd if proj.follow_owner else None)
                if proj.follow_owner:
                    # Attached flame (Yoga Flame / Yoga Blast): tracks owner, vanishes on hit/guard/clash,
                    # owner hurt, or normal end of the flame animation.
                    vanish_cmds = ([ss.command(action=vanish, extra_bits=(1 << ss.FOLLOW_OWNER),
                                               wait=(ss.WAIT_STEP, 0)), ss.command(end=0xFFFF)]
                                   if vanish is not None else [ss.command(end=0xFFFF)])
                    projectile_scripts.append([
                        ss.command(action=projectile,
                                   extra_bits=(1 << ss.FOLLOW_OWNER) | (1 << ss.OWNER_HURT),
                                   extra_params={ss.OWNER_HURT: (flying + 1,)},
                                   on_hit=flying + 1, on_guard=flying + 1, on_struck=flying + 1,
                                   wait=(ss.WAIT_STEP, 0)),
                        *vanish_cmds,
                    ])
                    projectile_scripts.append(vanish_cmds)
                    startup = next(free)
                    actions[startup] = _step_action(
                        fighter, strength.svc_animation, stock, action=startup,
                        stop_motion=True, sound_0=start_snd)
                    hold = next(free)
                    actions[hold] = _step_action(
                        fighter, strength.hold_animation, stock, action=hold,
                        stop_motion=True, sound_0=spawn_snd, mark_event=True)
                    recovery = next(free)
                    actions[recovery] = _step_action(
                        fighter, strength.recovery_animation, stock, action=recovery, stop_motion=True)
                    spawn_wait = (ss.WAIT_STEP, 0)
                    if proj.contact_hold_frames is not None:
                        startup_ticks = sum(step['duration'] for step in _decoded(actions[startup]))
                        # The wait sees the clock before the interpreter increments it for recovery.
                        min_tick = startup_ticks + proj.contact_hold_frames
                        if min_tick >= ss.ATTACHED_CONTACT_GUARD:
                            raise ValueError(f'{special.name}: contact hold exceeds the script wait parameter')
                        guard_flag = ss.ATTACHED_CONTACT_GUARD if proj.recover_on_guard else 0
                        spawn_wait = (ss.WAIT_ATTACHED_CONTACT, min_tick | guard_flag)
                    commands = [
                        ss.command(action=startup, extra_bits=stock.first_bits, wait=(ss.WAIT_STEP, 0)),
                        ss.command(action=hold, wait=stock.event_wait),
                        ss.command(spawn=((stock.spawn_flags << 8) | flying, spawn_x, spawn_y),
                                   wait=spawn_wait),
                        ss.command(action=recovery, wait=(ss.WAIT_STEP, 0)),
                        ss.command(end=0),
                    ]
                else:
                    body = next(free)
                    actions[body] = body_action(
                        fighter, special, strength, stock, action=body,
                        start_sound=start_snd, spawn_sound=spawn_snd, attack_index=proj_index)
                    # A travelling ball lives until contact; a stationary one until its animation ends or contact.
                    lifetime = 0 if not strength.projectile_speed else 0xFF
                    projectile_scripts.append([ss.command(action=projectile, on_hit=flying + 1, on_guard=flying + 1,
                                                          on_struck=flying + 1, wait=(ss.WAIT_STEP, lifetime)),
                                               ss.command(end=0xFFFF)])
                    # A stationary ball (the weak Kikoken) is deleted on contact with no burst.
                    burst = vanish if strength.projectile_speed else None
                    projectile_scripts.append([ss.command(action=burst, wait=(ss.WAIT_STEP, 0)), ss.command(end=0xFFFF)]
                                              if burst is not None else [ss.command(end=0xFFFF)])
                    # KOF moves the object on the frame that places it; SVC draws it at offset_x first.
                    x = spawn_x - round((strength.projectile_speed or 0) / 0x10000)
                    commands = [
                        ss.command(action=body, extra_bits=stock.first_bits, wait=stock.event_wait),
                        ss.command(spawn=((stock.spawn_flags << 8) | flying, x, spawn_y),
                                   wait=(ss.WAIT_STEP, 0)),
                        ss.command(end=0),
                    ]
                handlers[strength.state] = len(move_scripts)
                move_scripts.append(commands)
            continue

        start_snd = route_opt(special.start_sound_row, 'start')
        extra_snd = route_opt(special.extra_start_sound_row, 'start-sfx')
        for strength in special.strengths:
            s_start = route_opt(strength.start_sound_row, 'start') if strength.start_sound_row else start_snd
            s_extra = route_opt(strength.extra_start_sound_row, 'start-sfx') if strength.extra_start_sound_row else extra_snd
            if strength.teleport is not None:
                tp = strength.teleport
                # Vanish and hidden phases have no hurtboxes (SVC invulnerability frames 0-45); reappear shifts X.
                vanish = next(free)
                actions[vanish] = _step_action(
                    fighter, strength.svc_animation, stock, action=vanish, stop_motion=True,
                    sound_0=s_start, sound_map=_anim_sound_map(fighter, strength.svc_animation, sound_words),
                    body_kinds={})
                hidden = next(free)
                actions[hidden] = _step_action(
                    fighter, tp.hidden_animation, stock, action=hidden, stop_motion=True, body_kinds={})
                reappear = next(free)
                reappear_snd = route_opt(tp.reappear_sound_row, 'reappear')
                body_kinds = AIR_BODY_KINDS if tp.fall_animation is not None else SPECIAL_BODY_KINDS
                actions[reappear] = _step_action(
                    fighter, tp.reappear_animation, stock, action=reappear, stop_motion=True,
                    step_commands={0: (compiler.CMD_VELOCITY_ADD, struct.pack('>hh', tp.shift_x, 0))},
                    sound_0=reappear_snd, body_kinds=body_kinds)
                if tp.fall_animation is not None:
                    if air_fall_action is None:
                        air_fall_action = next(free)
                        actions[air_fall_action] = _step_action(
                            fighter, tp.fall_animation, stock, action=air_fall_action, stop_motion=False,
                            step_commands={0: _arc_cmd(0, tp.fall_vy, tp.fall_gravity)},
                            hold_end=True, body_kinds=AIR_BODY_KINDS)
                        used = {s.state for sp in rows for s in sp.strengths}
                        air_fall_state = next(st for st in range(0x09F, 0x0D0) if st not in used)
                    end_state = air_fall_state
                else:
                    end_state = 0
                commands = [
                    ss.command(action=vanish, extra_bits=stock.first_bits, wait=(ss.WAIT_STEP, 0)),
                    ss.command(action=hidden, wait=(ss.WAIT_STEP, 0)),
                    ss.command(action=reappear, wait=(ss.WAIT_STEP, 0)),
                    ss.command(end=end_state),
                ]
                handlers[strength.state] = len(move_scripts)
                move_scripts.append(commands)
                continue

            is_kd = special.knockdown if strength.knockdown is None else strength.knockdown
            props = (stock.command_sweep if (is_kd and special.low and special.command_attack)
                     else stock.rising if is_kd
                     else stock.air_normal if (special.aerial and special.command_attack and special.air_normal_hit)
                     else stock.air_command if (special.aerial and special.command_attack)
                     else stock.special_hit if not (special.command_attack or special.aerial)
                     else stock.command_low if special.low
                     else stock.command)
            atk_index = alloc_attack(strength.svc_attack_index, props)
            if strength.spin is not None:
                # Spinning Bird Kick: startup, then one action that plays the spin animation `cycles` times (one
                # turn is 29 ticks with two hits; the speed is set again and the spawn sound plays on each turn,
                # as in SVC), then the recovery.
                vx, cycles = strength.spin
                startup = next(free)
                actions[startup] = _step_action(
                    fighter, strength.svc_animation, stock, action=startup, stop_motion=True, sound_0=s_start)
                spin_sound = route_opt(special.spawn_sound_row, 'spin')
                spin_action = next(free)
                actions[spin_action] = repeat_turns(_step_action(
                    fighter, strength.hold_animation, stock, action=spin_action,
                    attack_kind=props.box_kind, attack_index=atk_index, stop_motion=False, sound_0=spin_sound,
                    step_commands={0: (compiler.CMD_VELOCITY_SET,
                                       compiler.struct_pack_velocity(round(vx / 256), 0))}),
                    cycles, props.box_kind, stock.multi_hit_kind, light_last=True,
                    # SVC's later hits lose damage (combo scaling): each hit gets its own index with SVC's loss
                    # (in 224ths) halved to KOF's 112, at least 1 (HYPOTHESIS: KOF's own scaling on top, ticket 03).
                    indices=None if strength.svc_hit_series is None else
                    [atk_index] + [alloc_damage(max(1, -(-loss // 2)), props) for loss in strength.svc_hit_series[1:]])
                recovery = next(free)
                actions[recovery] = _step_action(
                    fighter, strength.recovery_animation, stock, action=recovery, stop_motion=True)
                commands = [ss.command(action=startup, extra_bits=stock.first_bits, wait=(ss.WAIT_STEP, 0))]
                commands.append(ss.command(action=spin_action, wait=(ss.WAIT_STEP, 0)))
                commands += [ss.command(action=recovery, wait=(ss.WAIT_STEP, 0)), ss.command(end=0)]
            elif strength.slide is not None:
                # Three-phase ground slide (startup -> decelerating slide -> recovery -> crouch idle).
                startup = next(free)
                snd0 = s_start if (strength.start_sound_row or special.start_sound_row) else stock.whiff_sound
                actions[startup] = _step_action(
                    fighter, strength.svc_animation, stock, action=startup, stop_motion=True, sound_0=snd0)
                slide_act = next(free)
                actions[slide_act] = _step_action(
                    fighter, strength.hold_animation, stock, action=slide_act,
                    attack_kind=props.box_kind, attack_index=atk_index, stop_motion=False,
                    step_commands={0: _slide_cmd(*strength.slide)}, low=special.low)
                recovery = next(free)
                actions[recovery] = _step_action(
                    fighter, strength.recovery_animation, stock, action=recovery, stop_motion=True)
                commands = [
                    ss.command(action=startup, extra_bits=stock.first_bits, wait=(ss.WAIT_STEP, 0)),
                    ss.command(action=slide_act, wait=(ss.WAIT_STEP, 0)),
                    ss.command(action=recovery, wait=(ss.WAIT_STEP, 0)),
                    ss.command(end=ss.END_CROUCH if special.crouch_end else 0),
                ]
            elif special.aerial and strength.rise_animation is None:
                # Aerial command attack preserving the current jump arc (Dhalsim air back+A/B/C/D).
                body = next(free)
                snd0 = s_start if (strength.start_sound_row or special.start_sound_row) else (
                    None if special.chain_from else stock.whiff_sound)
                actions[body] = _step_action(
                    fighter, strength.svc_animation, stock, action=body,
                    attack_kind=props.box_kind, attack_index=atk_index,
                    stop_motion=False, sound_0=snd0, hold_end=True, body_kinds=AIR_BODY_KINDS,
                    cancel_from_frame=strength.cancel_from_frame)
                first_bits, first_params = stock.first_bits, None
                if strength.cancel_from_frame is not None and special.name in cancel_parents(rows):
                    # This move opens a cancel list: the chained row's record is read from list `index`.
                    first_bits |= 1 << ss.CANCEL_INDEX
                    first_params = {ss.CANCEL_INDEX: (cancel_parents(rows).index(special.name),)}
                on_hit = None
                if special.bounce is not None:
                    # A landed stomp bounces off the head: the hit sets the bounce state, which plays the bounce
                    # action on the jump the declaration names (a guard or a miss leaves the normal fall).
                    bounce = special.bounce
                    bounce_action = next(free)
                    actions[bounce_action] = _step_action(
                        fighter, bounce.animation, stock, action=bounce_action, stop_motion=False,
                        # The jump's horizontal speed carries on (CMD_JUMP_ARC sets only vy and gravity).
                        step_commands={0: _arc_cmd(bounce.arc.vx, bounce.arc.vy, bounce.arc.gravity)}
                        if not bounce.carry_vx else {0: _vertical_arc_cmd(bounce.arc.vy, bounce.arc.gravity)},
                        hold_end=True, body_kinds=AIR_BODY_KINDS)
                    bounce_stubs.append((bounce.state, bounce_action, bounce.jump_state, bounce.carry_vx))
                    on_hit = bounce.state
                commands = [ss.command(action=body, extra_bits=first_bits, extra_params=first_params,
                                       on_hit=on_hit, wait=(ss.WAIT_LAND, 0))]
                if strength.land_animation is not None:
                    land = next(free)
                    actions[land] = _step_action(
                        fighter, strength.land_animation, stock, action=land,
                        stop_motion=True, flags=stock.land_flags)
                    commands.append(ss.command(action=land, wait=(ss.WAIT_STEP, 0)))
                commands.append(ss.command(end=0))
            elif strength.rise_animation is None:
                # Single-phase grounded command attack (Spin Back Knuckle, Rolling Sobat, Slide Kick, Dhalsim ground cmds)
                body = next(free)
                anim_sounds = _anim_sound_map(fighter, strength.svc_animation, sound_words)
                snd0 = s_start if (strength.start_sound_row or special.start_sound_row) else (None if anim_sounds else stock.whiff_sound)
                actions[body] = _step_action(
                    fighter, strength.svc_animation, stock, action=body,
                    attack_kind=props.box_kind, attack_index=atk_index,
                    stop_motion=True, sound_0=snd0, sound_map=anim_sounds, low=special.low,
                    preserve_special_cancel=special.command_attack,
                    final_hit_extra_half_width=strength.final_hit_extra_half_width)
                commands = [
                    ss.command(action=body, extra_bits=stock.first_bits, wait=(ss.WAIT_STEP, 0)),
                    ss.command(end=ss.END_CROUCH if special.crouch_end else 0),
                ]
            else:
                # Multi-phase rising special (Somersault Kick), hopping command attack (Knee Bazooka), or air dive
                # A rise that is the requested animation itself leaves the ground at once (df+D: SVC `$04F168` sets
                # the arc and plays $083 rising, $084 from the apex): no grounded startup.
                airborne = strength.rise_animation == strength.svc_animation
                startup = None if airborne else next(free)
                body_kinds = AIR_BODY_KINDS if special.aerial else SPECIAL_BODY_KINDS
                has_effect = strength.effect_animation is not None
                # Tenshokyaku: SVC turns the rise into the fall at the apex, and its startup already carries the
                # attack box. A rise with no effect to wait for is cut to the ticks the arc takes to reach the apex.
                apex = strength.fall_animation is not None and not has_effect
                if startup is not None:
                    actions[startup] = _step_action(
                        fighter, strength.svc_animation, stock, action=startup,
                        stop_motion=True, sound_0=s_start, sound_1=s_extra, body_kinds=body_kinds,
                        overhead=special.overhead, light_multi_hit=not is_kd,
                        **(dict(attack_kind=props.box_kind, attack_index=atk_index) if apex else {}))
                rise = next(free)
                arc = strength.arc
                rise_snd = stock.whiff_sound if (special.command_attack and not (strength.start_sound_row or special.start_sound_row)) else None
                if not has_effect and special.spawn_sound_row:
                    rise_snd = route_opt(special.spawn_sound_row, 'rise')
                if airborne:
                    rise_snd = s_start
                windowed = arc.vx_window is not None
                actions[rise] = _step_action(
                    fighter, strength.rise_animation, stock, action=rise,
                    attack_kind=props.box_kind, attack_index=atk_index,
                    stop_motion=False, step_commands={0: _arc_cmd(0 if windowed else arc.vx, arc.vy, arc.gravity)},
                    sound_0=rise_snd, mark_event=has_effect,
                    hold_end=(strength.fall_animation is None), body_kinds=body_kinds,
                    overhead=special.overhead,
                    # A launching move keeps its own kind on every hit, as stock multi-hit risers do (07/$0AB):
                    # the light kind cannot reach the launched opponent (Tenshokyaku D, ticket 03).
                    light_multi_hit=not is_kd)
                if apex:
                    actions[rise] = trim_ticks(actions[rise], arc.vy // arc.gravity)
                if windowed:
                    # x moves only while |vy| <= the window: from tick (vy - window) / g of the rise to tick window / g
                    # of the fall (the speed is set again with the vy the arc has then).
                    opens = -(-(arc.vy - arc.vx_window) // arc.gravity)
                    actions[rise] = command_at_tick(actions[rise], opens,
                                                    _arc_cmd(arc.vx, arc.vy - opens * arc.gravity, arc.gravity))
                first_bits = stock.first_bits
                commands = ([] if startup is None else
                            [ss.command(action=startup, extra_bits=first_bits, wait=(ss.WAIT_STEP, 0))])
                if has_effect:
                    eff_variant = len(effect_scripts)
                    eff_act = next(free)
                    actions[eff_act] = _effect_action(fighter, strength.effect_animation, stock, action=eff_act)
                    effect_scripts.append([
                        ss.command(action=eff_act, extra_bits=(1 << ss.FOLLOW_OWNER), wait=(ss.WAIT_STEP, 0)),
                        ss.command(end=0xFFFF),
                    ])
                    commands.append(ss.command(action=rise, wait=stock.event_wait))
                    commands.append(ss.command(spawn_effect=(eff_variant, 0, 0), wait=(ss.WAIT_STEP, 0)))
                else:
                    commands.append(ss.command(action=rise, extra_bits=first_bits if startup is None else 0,
                                               wait=(ss.WAIT_STEP, 0) if apex else (ss.WAIT_LAND, 0)))
                if strength.fall_animation is not None:
                    fall = next(free)
                    fall_cmds = {0: _arc_cmd(0, 0, arc.gravity)} if arc.stop_vx_at_apex else None
                    # The fall carries the move's attack too (Tenshokyaku D's third hit, df+D's only hit).
                    actions[fall] = _step_action(
                        fighter, strength.fall_animation, stock, action=fall,
                        attack_kind=props.box_kind, attack_index=atk_index,
                        stop_motion=False, step_commands=fall_cmds, hold_end=True, body_kinds=body_kinds,
                        overhead=special.overhead, light_multi_hit=not is_kd)
                    if windowed:
                        # Close the window with CMD_HORIZONTAL (vx and ax only, $011320) from the closing tick on. A
                        # command that falls inside a hit's freeze is skipped ($E bit 5), so the last step is first
                        # played tick by tick with the command, then held (VERIFIED RUNTIME chunli-v10/v11).
                        closes = -(-arc.vx_window // arc.gravity)
                        stop = (CMD_HORIZONTAL, struct.pack('>hh', 0, 0))
                        steps = _decoded(actions[fall])
                        last = steps.pop()
                        repeats = [dict(last, duration=1, boxes={} if i else last['boxes'], sound=None if i else
                                        last['sound'], control_a=last['control_a'] & 0x0F, command=stop[0],
                                        operands=stop[1]) for i in range(HIT_FREEZE_COVER)]
                        before = sum(st['duration'] for st in steps)
                        steps += repeats + [dict(last, boxes={}, sound=None, command=0, operands=b'')]
                        actions[fall] = (command_at_tick(_encoded(steps), closes, stop) if closes < before
                                         else _encoded(steps))
                    commands.append(ss.command(action=fall, wait=(ss.WAIT_LAND, 0)))
                if strength.land_animation is not None:
                    land = next(free)
                    actions[land] = _step_action(
                        fighter, strength.land_animation, stock, action=land,
                        stop_motion=True, flags=stock.land_flags)
                    commands.append(ss.command(action=land, wait=(ss.WAIT_STEP, 0)))
                commands.append(ss.command(end=0))
            handlers[strength.state] = len(move_scripts)
            move_scripts.append(commands)

    # Layout: move stubs, optional air-fall stub, projectile stubs, projectile state table, effect stubs, effect state table, root, kind tables, scripts.
    blob = bytearray()
    stub_size = len(ss.stub(0, 0, 0))
    move_stubs = {state: base + stub_size * variant for state, variant in handlers.items()}
    for variant in range(len(move_scripts)):
        blob += ss.stub(variant, ss.KIND_MOVE, ss.MOVE_INTERPRETER)
    if air_fall_state is not None:
        move_stubs[air_fall_state] = base + len(blob)
        blob += ss.air_fall_stub(air_fall_action)
    for state, action, jump_state, carry_vx in bounce_stubs:
        move_stubs[state] = base + len(blob)
        blob += ss.air_fall_stub(action, jump_state, carry_vx=carry_vx)
    projectile_stubs = []
    for variant in range(len(projectile_scripts)):
        projectile_stubs.append(base + len(blob))
        blob += ss.stub(variant, ss.KIND_PROJECTILE, ss.PROJECTILE_INTERPRETER)
    projectile_table = base + len(blob)
    for address in projectile_stubs or [0]:
        blob += address.to_bytes(4, 'big')
    effect_stubs = []
    for variant in range(len(effect_scripts)):
        effect_stubs.append(base + len(blob))
        blob += ss.stub(variant, ss.KIND_EFFECT, ss.EFFECT_INTERPRETER)
    effect_table = (base + len(blob)) if effect_scripts else None
    if effect_scripts:
        for address in effect_stubs:
            blob += address.to_bytes(4, 'big')
    root = base + len(blob)
    kinds = 10                   # nine script kinds, then the words at AIR_JUMP_WORD and CHAIN_MASK_WORD
    blob += bytes(4 * kinds)
    jumpers = [special for special in rows if special.aerial_jump]
    if len(jumpers) > 1:
        raise ValueError('only one row per fighter can need a diagonal jump')
    if jumpers:
        blob[root - base + AIR_JUMP_WORD:root - base + AIR_JUMP_WORD + 2] = jumpers[0].strengths[0].state.to_bytes(2, 'big')
    chain_mask = 0
    for special in rows:
        if special.normal_chain:
            for strength in special.strengths:
                if not 0x078 <= strength.state <= 0x07F:
                    raise ValueError(f'{special.name}: a normal chains only into command attack states $078-$07F')
                chain_mask |= 1 << (strength.state - 0x078)
    blob[root - base + CHAIN_MASK_WORD:root - base + CHAIN_MASK_WORD + 2] = chain_mask.to_bytes(2, 'big')
    encoded_moves = [b''.join(c.encode() for c in script) for script in move_scripts]
    encoded_projectiles = [b''.join(c.encode() for c in script) for script in projectile_scripts]
    encoded_effects = [b''.join(c.encode() for c in script) for script in effect_scripts]
    for kind, scripts in ((ss.KIND_MOVE, encoded_moves), (ss.KIND_PROJECTILE, encoded_projectiles),
                          (ss.KIND_EFFECT, encoded_effects)):
        if not scripts:
            continue
        kind_table = len(blob)
        blob[root - base + 4 * kind:root - base + 4 * kind + 4] = (base + kind_table - root).to_bytes(4, 'big')
        blob += bytes(4 * len(scripts))
        for variant, script in enumerate(scripts):
            blob[kind_table + 4 * variant:kind_table + 4 * variant + 4] = (len(blob) - kind_table).to_bytes(4, 'big')
            blob += script
            if len(blob) % 2:
                blob += b'\xff'
    return CompiledSpecials(move_stubs, actions, command_directory(stock, rows), bytes(blob), root,
                            projectile_table, attacks, effect_states=effect_table, run_state=run_state,
                            attached_contact_wait=any(s.projectile and s.projectile.contact_hold_frames is not None
                                                      for s in rows))


# --- shared install ---------------------------------------------------------------------------------------

def _redirect_code() -> bytes:
    resume = b'\x4e\xf9' + REDIRECT_RESUME.to_bytes(4, 'big')
    stock = (bytes.fromhex('e248') + b'\x41\xf9' + ss.SCRIPT_TABLE.to_bytes(4, 'big')      # lsr.w #1,d0; lea
             + bytes.fromhex('34300000') + bytes.fromhex('d1c2') + resume)                # move.w (a0,d0),d2; adda.l
    own = bytes.fromhex('2042') + resume                                                  # movea.l d2,a0
    return (bytes.fromhex('7000') + bytes.fromhex('7400')                                 # moveq #0,d0 / d2
            + bytes.fromhex('102c001f') + bytes.fromhex('d040d040')                       # move.b $1f(a4),d0; x4
            + b'\x41\xf9' + SCRIPT_ROOTS.to_bytes(4, 'big')                               # lea roots,a0
            + bytes.fromhex('24300000')                                                   # move.l (a0,d0.w),d2
            + bytes([0x67, len(own)])                                                     # beq.s stock
            + own + stock)


def _dispatch_code(command_lists: int) -> bytes:
    """Entered from the command guard for a registered import, with D0/A0 as the check left them."""
    ret = b'\x4e\xf9' + COMMAND_RETURN.to_bytes(4, 'big')                          # jmp epilogue
    match = b'\x4e\xb9' + COMMAND_MATCHER.to_bytes(4, 'big')                       # jsr matcher
    refuse = bytes.fromhex('7e00') + ret                                            # moveq #0,d7
    done = bytes.fromhex('588f') + ret                                              # addq.l #4,a7
    main = (bytes.fromhex('2457d4d2')                                               # movea.l (a7),a2; adda.w (a2),a2
            + bytes.fromhex('102c00dd02400007d040')                                  # posture index +$DD & 7, x2
            + bytes.fromhex('d4f20000') + match)                                    # adda.w (a2,d0.w),a2
    cancel_head = bytes.fromhex('2457b06a0004')                                     # movea.l (a7),a2; cmp.w 4(a2),d0
    cancel_body = (bytes.fromhex('d4ea0002d040d4f20000') + match                    # cancel subtable, list
                   + bytes.fromhex('4a87'))                                         # tst.l d7
    cancel = (cancel_head + bytes([0x64, len(cancel_body) + 2])                     # bcc.s main
              + cancel_body + bytes([0x66, len(main)]))                             # bne.s done
    check = bytes.fromhex('2f0a3029000a0c40ffff') + bytes([0x67, len(cancel)])      # beq.s main
    body = check + cancel + main + done
    head = (bytes.fromhex('48e78080302c001ed040d040') + b'\x41\xf9' + command_lists.to_bytes(4, 'big')
            + bytes.fromhex('247000004cdf01010c92ffffffff'))                        # cmpi.l #-1,(a2)
    return head + bytes([0x67, len(body)]) + body + refuse


def _cancel_redirect_code(stock_insn: bytes) -> bytes:
    """Replaces $03C6DC (6-byte stock instruction read from the supplied program): stock fighters
    resume at $03C6E2; registered imports with specials allow:
      * run-only command target (RUN_STATES[slot] != 0 and d0 == RUN_STATES[slot]) iff current == $023;
      * any other command from states < $40 (idle, walk, crouch, jumps, run);
      * normal-to-special ($40-$4B) and command-attack-to-special ($78-$7F) cancels (target >= $80)
        where step flag +$52 & 7 permits (SVC flags[1] & 0x04);
      * normal-to-command-attack chains (target $78+n with bit n of the root's CHAIN_MASK_WORD) under the
        same step flag (SVC close C into forward + B, ticket 03);
      * light-punch rapid/chain cancels ($40-$42 -> $40-$45) where step flag +$52 & 8 permits."""
    allow = b'\x4e\xf9' + CANCEL_ALLOW.to_bytes(4, 'big')
    refuse = b'\x4e\xf9' + CANCEL_REFUSE.to_bytes(4, 'big')
    stock = stock_insn + b'\x4e\xf9' + CANCEL_STOCK_RESUME.to_bytes(4, 'big')
    # Build bottom-up so every short branch displacement is exact by construction.
    chain_tail = (
        bytes.fromhex('082c00030052')                      # btst.b #3,$52(a4)
        + bytes([0x66, len(refuse)])                       # bne.s allow
    )
    chain_d0_hi = bytes.fromhex('0c400045') + bytes([0x62, len(chain_tail)])  # cmpi.w #$45,d0; bhi.s refuse
    chain_d0_lo = bytes.fromhex('0c400040') + bytes([0x65, len(chain_d0_hi) + len(chain_tail)])
    chain_d3_hi = bytes.fromhex('0c430042') + bytes([0x62, len(chain_d0_lo) + len(chain_d0_hi) + len(chain_tail)])
    check_chain = chain_d3_hi + chain_d0_lo + chain_d0_hi + chain_tail
    special_check = (
        bytes.fromhex('162c005202430007')                  # move.b $52(a4),d3; andi.w #7,d3
        + bytes([0x66, 2 + len(check_chain) + len(refuse)])  # bne.s allow
        + bytes([0x60, len(check_chain)])                  # bra.s refuse
    )
    # A normal may chain into a command attack its fighter marks (a1 = the fighter's root, set by the gate).
    chain_target = (
        bytes.fromhex('3400')                              # move.w d0,d2
        + bytes.fromhex('04420078')                        # subi.w #$78,d2
        + bytes.fromhex('0c420007')                        # cmpi.w #7,d2
        + bytes([0x62, 4 + 2 + len(special_check)])        # bhi.s check_chain
        + bytes.fromhex('0529') + (CHAIN_MASK_WORD + 1).to_bytes(2, 'big')  # btst d2,mask low byte(a1) (d3 kept)
        + bytes([0x67, len(special_check)])                # beq.s check_chain
    )
    target_branch = bytes.fromhex('0c400080') + bytes([0x64, len(chain_target)])  # cmpi.w #$80,d0; bcc.s special_check
    body_after_d3 = target_branch + chain_target + special_check + check_chain
    # Command-attack special cancel ($78-$7F -> >= $80 only, no chain).
    cmd_tail = (
        bytes.fromhex('0c400080')                          # cmpi.w #$80,d0
        + bytes([0x65, 2 + len(body_after_d3)])            # bcs.s refuse
        + bytes([0x60, len(target_branch) + len(chain_target)])   # bra.s special_check
    )
    cmd_hi = bytes.fromhex('0c43007f') + bytes([0x62, len(cmd_tail) + len(body_after_d3)])  # bhi.s refuse
    cmd_lo = bytes.fromhex('0c430078') + bytes([0x65, len(cmd_hi) + len(cmd_tail) + len(body_after_d3)])  # bcs.s refuse
    cmd_check = cmd_lo + cmd_hi + cmd_tail
    normal_branch = bytes.fromhex('0c43004b') + bytes([0x63, len(cmd_check)])  # cmpi.w #$4b,d3; bls.s body_after_d3
    after_idle = normal_branch + cmd_check + body_after_d3
    not_run = (
        bytes.fromhex('362c0020')                          # move.w $20(a4),d3 (current state)
        + bytes.fromhex('0c430040')                        # cmpi.w #$40,d3
        + bytes([0x65, len(after_idle) + len(refuse)])     # bcs.s allow (idle/walk/crouch/jump/run)
        + after_idle
    )
    # Run-only command gate (RUN_STATES[slot]): on entry d3 = 4 * slot.
    run_tail = (
        bytes.fromhex('0c6c00230020')                      # cmpi.w #$0023,$20(a4)
        + bytes([0x67, 2 + len(not_run) + len(refuse)])    # beq.s allow
        + bytes([0x60, len(not_run)])                      # bra.s refuse
    )
    run_cmp = bytes.fromhex('b043') + bytes([0x66, len(run_tail)])  # cmp.w d3,d0; bne.s not_run
    run_gate = (
        bytes.fromhex('e24b')                              # lsr.w #1,d3 (2 * slot)
        + b'\x41\xf9' + RUN_STATES.to_bytes(4, 'big')      # lea RUN_STATES,a0
        + bytes.fromhex('36303000')                        # move.w (a0,d3.w),d3
        + bytes([0x67, len(run_cmp) + len(run_tail)])      # beq.s not_run
        + run_cmp + run_tail
    )
    # Air-jump gate (root word AIR_JUMP_WORD): the one command that needs a diagonal jump (Youshi Ken) is refused
    # unless the current state is a forward/back air state ($0C $0D $0F $10 $12 $13 $15 $16: $0C + n, n % 3 != 2).
    # On entry a0 = SCRIPT_ROOTS and d3 = 4 * slot; neither is changed.
    gate_refuse = refuse
    gate_checks = (
        bytes.fromhex('342c0020')                          # move.w $20(a4),d2 (current state)
        + bytes.fromhex('0442000c')                        # subi.w #$0C,d2
        + bytes.fromhex('0c42000a')                        # cmpi.w #$0A,d2
        + bytes([0x62, 2 + 4 + 2 + 4 + 2 + 2])             # bhi.s gate_refuse (past ext/divu/swap/cmpi/beq/bra)
        + bytes.fromhex('48c2')                            # ext.l d2: divu divides all 32 bits; the high word held
                                                           # whatever was there (neutral-jump C took Youshi Ken)
        + bytes.fromhex('84fc0003')                        # divu.w #3,d2
        + bytes.fromhex('4842')                            # swap d2 (remainder)
        + bytes.fromhex('0c420002')                        # cmpi.w #2,d2
        + bytes([0x67, 2])                                 # beq.s gate_refuse
        + bytes([0x60, len(gate_refuse)])                  # bra.s on (allowed)
    )
    air_jump_gate = (
        bytes.fromhex('22703000')                          # movea.l (a0,d3.w),a1 (the fighter's root)
        + bytes.fromhex('b069') + AIR_JUMP_WORD.to_bytes(2, 'big')    # cmp.w AIR_JUMP_WORD(a1),d0
        + bytes([0x66, len(gate_checks) + len(gate_refuse)])   # bne.s on
        + gate_checks + gate_refuse
    )
    own = air_jump_gate + run_gate + not_run + refuse + allow
    return (
        bytes.fromhex('162c001fd643d643')                  # move.b $1f(a4),d3; lsl.w #2,d3
        + b'\x41\xf9' + SCRIPT_ROOTS.to_bytes(4, 'big')    # lea SCRIPT_ROOTS,a0
        + bytes.fromhex('4ab03000')                        # tst.l (a0,d3.w)
        + bytes.fromhex('6700') + (len(own) + 2).to_bytes(2, 'big')  # beq.w stock (disp from PC+2)
        + own
        + stock
    )


def install_shared(data: bytearray, command_lists: int) -> None:
    """Route the stock script lookup through SCRIPT_ROOTS, own command lists through COMMAND_DISPATCH,
    and the 37-entry cancel-target check ($03C6D6) through CANCEL_REDIRECT."""
    site = bytes(data[REDIRECT_SITE:REDIRECT_SITE + 6])
    jump = b'\x4e\xf9' + SCRIPT_REDIRECT.to_bytes(4, 'big')
    csite = bytes(data[CANCEL_SITE:CANCEL_SITE + 6])
    cjump = b'\x4e\xf9' + CANCEL_REDIRECT.to_bytes(4, 'big')
    area = bytes(data[AREA:AREA_END])
    redirect, dispatch = _redirect_code(), _dispatch_code(command_lists)
    if site == jump and csite == cjump:
        saved_at = CANCEL_REDIRECT - AREA + len(_cancel_redirect_code(b'\x00' * 6)) - 12
        saved_insn = area[saved_at:saved_at + 6]
        cancel = _cancel_redirect_code(saved_insn)
        if (hashlib.sha256(saved_insn).hexdigest() == CANCEL_SITE_HASH
                and area[:len(redirect)] == redirect
                and area[COMMAND_DISPATCH - AREA:COMMAND_DISPATCH - AREA + len(dispatch)] == dispatch
                and area[CANCEL_REDIRECT - AREA:CANCEL_REDIRECT - AREA + len(cancel)] == cancel):
            return
    if hashlib.sha256(csite).hexdigest() != CANCEL_SITE_HASH:
        raise ValueError(f'unexpected cancel lookup at 0x{CANCEL_SITE:X}')
    cancel = _cancel_redirect_code(csite)
    if (len(redirect) > COMMAND_DISPATCH - SCRIPT_REDIRECT
            or len(dispatch) > SCRIPT_ROOTS - COMMAND_DISPATCH
            or len(cancel) > RUN_STATES - CANCEL_REDIRECT):
        raise ValueError('specials routines overflow their area')
    expected = bytearray(b'\xff' * (AREA_END - AREA))
    expected[0:len(redirect)] = redirect
    expected[COMMAND_DISPATCH - AREA:COMMAND_DISPATCH - AREA + len(dispatch)] = dispatch
    expected[CANCEL_REDIRECT - AREA:CANCEL_REDIRECT - AREA + len(cancel)] = cancel
    if area != b'\xff' * len(area):
        raise ValueError(f'specials area 0x{AREA:X} is occupied')
    if hashlib.sha256(site).hexdigest() != REDIRECT_SITE_HASH:
        raise ValueError(f'unexpected script lookup at 0x{REDIRECT_SITE:X}')
    data[AREA:SCRIPT_ROOTS] = expected[:SCRIPT_ROOTS - AREA]
    data[SCRIPT_ROOTS:CANCEL_REDIRECT] = bytes(CANCEL_REDIRECT - SCRIPT_ROOTS)
    data[CANCEL_REDIRECT:RUN_STATES] = expected[CANCEL_REDIRECT - AREA:RUN_STATES - AREA]
    data[RUN_STATES:AREA_END] = bytes(AREA_END - RUN_STATES)
    data[REDIRECT_SITE:REDIRECT_SITE + 6] = jump
    data[CANCEL_SITE:CANCEL_SITE + 6] = cjump
