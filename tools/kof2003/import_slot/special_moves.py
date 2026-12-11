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
AREA_END = CANCEL_REDIRECT + 0x80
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
SVC_ATTACK_KINDS = (16, 27)          # SVC normal/command-normal (16) and special knockdown (27) attack boxes
SVC_PROJECTILE_ATTACK_KIND = 24      # the SVC projectile's attack box
SVC_PROJECTILE_CLASH_KIND = 58       # its projectile box
# Action IDs for special bodies, projectiles, effects and command attacks in the fighter's own step directory.
FREE_ACTIONS = tuple(range(0x0A0, 0x0C0))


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
    whiff_sound: Optional[int] = None            # stock heavy swing sound for unvoiced command attacks
    land_flags: Optional[bytes] = None           # stock landing recovery step flags (Ash $0A8)
    program: Optional[bytes] = None              # the supplied program, for records built from a motion name
    forms: Optional[records_of.RecordForms] = None   # the stock record forms (special_records)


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
    whiff_sound = normal_attacks._stock_profile(program, compiler.ACT_STAND_D_FAR).sound
    # The reference's slot, without its bit 15: that bit keeps the projectile behind the thrower ($02A8B2),
    # while most stock projectiles, and SVC's boom, are drawn over the thrower.
    spawn_flags = spawn.params[ss.SPAWN][0] >> 8 & 0x7F
    return StockSpecials(records, first_bits, first.wait, spawn_flags, event_steps[0],
                         _mode(others, 'reference body flags'), kind, index,
                         _majority(clash, 'stock projectile box kind'), _mode(flags, 'stock projectile flags'),
                         properties, offset, wide,
                         rising=rising, command=command, command_low=command_low,
                         whiff_sound=whiff_sound, land_flags=land_flags,
                         program=program, forms=records_of.stock_forms(program))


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


def _generated_records(stock, rows, donor_keys):
    """Records built from the declared motion for every (motion, button) the donor lists do not hold:
    (motions, command attacks). Two-button and air records are read first, then longer motions, so the
    more specific command wins; command attacks come last, as in the stock lists."""
    program, forms = getattr(stock, 'program', None), getattr(stock, 'forms', None)
    motions, commands = [], []
    if program is None or forms is None:
        return motions, commands
    for special in rows:
        height = special.air_height if special.aerial else None
        for motion in special.motions():
            for strength in special.strengths:
                if (motion, strength.button) in donor_keys:
                    continue
                if motion in records_of.PATTERN_MOTIONS:
                    record = records_of.special_record(program, forms, motion, strength.button, strength.state,
                                                       air_height=height)
                    rank = (-len(strength.button), 0 if height else 1, -len(records_of.PATTERN_MOTIONS[motion]))
                    motions.append((rank, record))
                elif motion in records_of.DIRECTIONS and special.command_attack:
                    commands.append((0, records_of.command_record(forms, motion, strength.button, strength.state,
                                                                  air_height=height)))
    return sorted(motions, key=lambda item: item[0]), commands


def command_directory(stock: StockSpecials, rows) -> bytes:
    """Own command lists: +0 main subtable offset, +2 cancel subtable offset (0 = none), +4 cancel
    count, then the main subtable (one offset per posture, from the subtable) and the lists."""
    states = {(motion, strength.button): strength.state
              for special in rows for motion in special.motions() for strength in special.strengths}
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
    return bytes(data)


def _route(words, row, what):
    if words is None:
        return None
    if row not in words:
        raise ValueError(f'SVC sound row {row} ({what}) has no Route F word')
    return words[row]


def _decoded(script):
    steps, at = [], 0
    while at < len(script):
        step = S.decode_step(script, at)
        steps.append(step)
        at = step['end']
    return steps


def _encoded(steps):
    return b''.join(S.encode_step(step) for step in steps)


def body_action(fighter, special, strength, stock, *, start_sound, spawn_sound, action):
    animation = fighter.animations[strength.svc_animation]
    frames = [step for step in animation.steps if step.is_frame]
    event = [index for index, step in enumerate(frames) if step.flags and step.flags[1] & 0x80]
    if special.projectile is not None and len(event) != 1:
        raise ValueError(f'{special.name}: SVC animation ${strength.svc_animation:03X} does not mark one spawn frame')
    script = compiler.compile_animation_to_step_script(animation, fighter, action, sound_map={},
                                                       stop_motion=True, box_kinds=SPECIAL_BODY_KINDS)
    steps = _decoded(script)
    for index, step in enumerate(steps):
        step['flags'] = stock.event_flags if event and index == event[0] else stock.body_flags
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


def projectile_action(fighter, strength, stock, index, projectile, *, action):
    animation = fighter.animations[strength.projectile_animation]
    kinds = {SVC_PROJECTILE_ATTACK_KIND: stock.projectile_kind, SVC_PROJECTILE_CLASH_KIND: stock.clash_kind}
    speed = round(strength.projectile_speed / 256)          # 16.16 px per frame -> KOF 8.8
    script = compiler.compile_animation_to_step_script(
        animation, fighter, action, loop=True, box_kinds=kinds,
        step_commands={0: (compiler.CMD_VELOCITY_SET, compiler.struct_pack_velocity(speed, 0))})
    steps = _decoded(script)
    for step in steps:
        step['flags'] = stock.projectile_flags
        for slot, box in step['boxes'].items():
            if box[0] == stock.projectile_kind:
                step['boxes'][slot] = box[:1] + bytes([index]) + box[2:]
            elif box[0] == stock.clash_kind and projectile.clash_height:
                step['boxes'][slot] = _tall_box(box, projectile.offset_y, projectile.clash_height)
    return _encoded(steps)


def _step_action(fighter, anim_id, stock, *, action, attack_kind=None, attack_index=None,
                 stop_motion=True, step_commands=None, sound_0=None, sound_1=None,
                 mark_event=False, hold_end=False, flags=None, low=False):
    """Compile one SVC animation into a KOF 2003 special/command-attack step script."""
    animation = fighter.animations[anim_id]
    frames = [step for step in animation.steps if step.is_frame]
    event = [index for index, step in enumerate(frames) if step.flags and step.flags[1] & 0x80]
    if mark_event and len(event) != 1:
        raise ValueError(f'SVC animation ${anim_id:03X} does not mark one event frame')
    kinds = dict(SPECIAL_BODY_KINDS)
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
        animation, fighter, action, sound_map={}, stop_motion=stop_motion,
        step_commands=merged_cmds or None, box_kinds=kinds)
    steps = _decoded(script)
    raw_flags = bytearray(flags if flags is not None else stock.body_flags)
    raw_flags[2] &= 0xF0   # no special-to-special cancel or Super Cancel (ADR 0003)
    if low:
        raw_flags[1] |= 0x40   # KOF 2003 low-attack guard flag (same bit as Crouch B/D)
    base_flags = bytes(raw_flags)
    event_flags = bytearray(stock.event_flags)
    event_flags[2] &= 0xF0
    event_flags_bytes = bytes(event_flags)
    prev_atk: Dict[int, bytes] = {}
    for index, step in enumerate(steps):
        step['flags'] = event_flags_bytes if (mark_event and index == event[0]) else base_flags
        svc_f0 = frames[index].flags[0] if index < len(frames) and frames[index].flags else 0
        if attack_kind is not None and svc_f0 & compiler.SVC_FRAME_SINGLE_HIT:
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


def _arc_cmd(vx_16_16: int, vy_16_16: int, gravity_16_16: int) -> Tuple[int, bytes]:
    """CMD_JUMP_ARC_X setting both vx and vy (even when vx == 0) plus gravity."""
    vx = round(vx_16_16 / 256)
    vy = round(vy_16_16 / 256)
    ay = jump_motion.gravity_operand(gravity_16_16)
    return compiler.CMD_JUMP_ARC_X, struct.pack('>hhh', vx, vy, ay)


def compile_specials(fighter, svc_program, rows, stock: StockSpecials, *, base, free_actions, sound_words,
                     table) -> CompiledSpecials:
    """Everything a fighter's declared specials need; `base` is where the blob will be placed."""
    actions, handlers, attacks = {}, {}, {}
    free = iter(free_actions)
    move_scripts, projectile_scripts, effect_scripts = [], [], []
    svc_mult = normal_attacks.svc_reference_multiplier(svc_program)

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

    for special in rows:
        if special.projectile is not None:
            values = {normal_attacks.svc_damage(svc_program, table, strength.svc_attack_index)
                      for strength in special.strengths}
            if len(values) != 1:
                raise ValueError(f'{special.name}: strengths with different SVC damage need their own index')
            proj_index = alloc_attack(special.strengths[0].svc_attack_index, None)
            vanish = None
            if special.projectile.vanish_animation is not None:
                vanish = next(free)
                actions[vanish] = _vanish_action(fighter, special.projectile.vanish_animation, stock, action=vanish)
            for strength in special.strengths:
                body = next(free)
                actions[body] = body_action(
                    fighter, special, strength, stock, action=body,
                    start_sound=_route(sound_words, special.start_sound_row, 'start') if special.start_sound_row else None,
                    spawn_sound=_route(sound_words, special.spawn_sound_row, 'spawn') if special.spawn_sound_row else None)
                flying = len(projectile_scripts)
                projectile = next(free)
                actions[projectile] = projectile_action(fighter, strength, stock, proj_index, special.projectile,
                                                        action=projectile)
                projectile_scripts.append([ss.command(action=projectile, on_hit=flying + 1, on_guard=flying + 1,
                                                      on_struck=flying + 1, wait=(ss.WAIT_STEP, 0xFF)),
                                           ss.command(end=0xFFFF)])
                projectile_scripts.append([ss.command(action=vanish, wait=(ss.WAIT_STEP, 0)), ss.command(end=0xFFFF)]
                                          if vanish is not None else [ss.command(end=0xFFFF)])
                # KOF moves the object on the frame that places it; SVC draws it at offset_x first.
                x = special.projectile.offset_x - round(strength.projectile_speed / 0x10000)
                commands = [
                    ss.command(action=body, extra_bits=stock.first_bits, wait=stock.event_wait),
                    ss.command(spawn=((stock.spawn_flags << 8) | flying, x, special.projectile.offset_y),
                               wait=(ss.WAIT_STEP, 0)),
                    ss.command(end=0),
                ]
                handlers[strength.state] = len(move_scripts)
                move_scripts.append(commands)
            continue

        props = (stock.rising if special.knockdown
                 else stock.command_low if special.low
                 else stock.command)
        start_snd = _route(sound_words, special.start_sound_row, 'start') if special.start_sound_row else None
        extra_snd = (_route(sound_words, special.extra_start_sound_row, 'start-sfx')
                     if special.extra_start_sound_row else None)
        for strength in special.strengths:
            atk_index = alloc_attack(strength.svc_attack_index, props)
            if strength.rise_animation is None:
                # Single-phase grounded command attack (Spin Back Knuckle, Rolling Sobat, Slide Kick)
                body = next(free)
                snd0 = start_snd if special.start_sound_row else stock.whiff_sound
                actions[body] = _step_action(
                    fighter, strength.svc_animation, stock, action=body,
                    attack_kind=props.box_kind, attack_index=atk_index,
                    stop_motion=True, sound_0=snd0, low=special.low)
                commands = [
                    ss.command(action=body, extra_bits=stock.first_bits, wait=(ss.WAIT_STEP, 0)),
                    ss.command(end=ss.END_CROUCH if special.crouch_end else 0),
                ]
            else:
                # Multi-phase rising special (Somersault Kick) or hopping command attack (Knee Bazooka)
                startup = next(free)
                actions[startup] = _step_action(
                    fighter, strength.svc_animation, stock, action=startup,
                    stop_motion=True, sound_0=start_snd, sound_1=extra_snd)
                rise = next(free)
                arc = strength.arc
                rise_snd = stock.whiff_sound if special.command_attack else None
                has_effect = strength.effect_animation is not None
                actions[rise] = _step_action(
                    fighter, strength.rise_animation, stock, action=rise,
                    attack_kind=props.box_kind, attack_index=atk_index,
                    stop_motion=False, step_commands={0: _arc_cmd(arc.vx, arc.vy, arc.gravity)},
                    sound_0=rise_snd, mark_event=has_effect,
                    hold_end=(strength.fall_animation is None))
                commands = [ss.command(action=startup, extra_bits=stock.first_bits, wait=(ss.WAIT_STEP, 0))]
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
                    commands.append(ss.command(action=rise, wait=(ss.WAIT_LAND, 0)))
                if strength.fall_animation is not None:
                    fall = next(free)
                    fall_cmds = {0: _arc_cmd(0, 0, arc.gravity)} if arc.stop_vx_at_apex else None
                    actions[fall] = _step_action(
                        fighter, strength.fall_animation, stock, action=fall,
                        stop_motion=False, step_commands=fall_cmds, hold_end=True)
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

    # Layout: move stubs, projectile stubs, projectile state table, effect stubs, effect state table, root, kind tables, scripts.
    blob = bytearray()
    stub_size = len(ss.stub(0, 0, 0))
    move_stubs = {state: base + stub_size * variant for state, variant in handlers.items()}
    for variant in range(len(move_scripts)):
        blob += ss.stub(variant, ss.KIND_MOVE, ss.MOVE_INTERPRETER)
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
    kinds = 9
    blob += bytes(4 * kinds)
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
                            projectile_table, attacks, effect_states=effect_table)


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
      * normal-to-special cancels (target >= $80) where step flag +$52 & 7 permits (SVC flags[1] & 0x04);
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
    target_branch = bytes.fromhex('0c400080') + bytes([0x65, len(special_check)])  # cmpi.w #$80,d0; bcs.s check_chain
    body_after_d3 = target_branch + special_check + check_chain
    # On entry: d3 = 0, d0 = target state, a4 = fighter.
    own = (
        bytes.fromhex('362c0020')                          # move.w $20(a4),d3 (current state)
        + bytes.fromhex('0c430040')                        # cmpi.w #$40,d3
        + bytes([0x65, 6 + len(body_after_d3) + len(refuse)])  # bcs.s allow (idle/walk/crouch)
        + bytes.fromhex('0c43004b')                        # cmpi.w #$4b,d3
        + bytes([0x62, len(body_after_d3)])                # bhi.s refuse (not a ground normal)
        + body_after_d3
        + refuse
        + allow
    )
    return (
        bytes.fromhex('162c001fd643d643')                  # move.b $1f(a4),d3; lsl.w #2,d3
        + b'\x41\xf9' + SCRIPT_ROOTS.to_bytes(4, 'big')    # lea SCRIPT_ROOTS,a0
        + bytes.fromhex('4ab03000')                        # tst.l (a0,d3.w)
        + bytes([0x67, len(own)])                          # beq.s stock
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
            or len(cancel) > AREA_END - CANCEL_REDIRECT):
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
    data[CANCEL_REDIRECT:AREA_END] = expected[CANCEL_REDIRECT - AREA:]
    data[REDIRECT_SITE:REDIRECT_SITE + 6] = jump
    data[CANCEL_SITE:CANCEL_SITE + 6] = cjump
