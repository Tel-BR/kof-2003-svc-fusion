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

from collections import Counter
from dataclasses import dataclass, field
import hashlib
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import kof_compiler as compiler
import normal_attacks
import relocate_action_tables as tables
import special_scripts as ss
import svc_extract as E
import svc_solo_slice as S

# --- shared program area (after match_install's voice tables, $0BA300-$0BAAFF) -----------------------
AREA = 0x0BB000
SCRIPT_REDIRECT = AREA               # replaces the table read of $02A5B2
COMMAND_DISPATCH = AREA + 0x40       # a registered import's own command lists
SCRIPT_ROOTS = AREA + 0x100          # 64 longs: special-move root by fighter ID; 0 = the stock table
AREA_END = SCRIPT_ROOTS + 4 * 64
REDIRECT_SITE = 0x02A5B6             # `lea $07DC28.l,a0` (6 bytes) inside $02A5B2
REDIRECT_SITE_HASH = hashlib.sha256(bytes.fromhex('41f90007dc28')).hexdigest()
REDIRECT_RESUME = 0x02A5CC           # $02A5B2 after the root is in a0
COMMAND_MATCHER = 0x029510           # A2 = record list -> D7 = 1 on a match
COMMAND_RETURN = 0x0294B0            # command check epilogue

# --- the stock references ------------------------------------------------------------------------------
REFERENCE_FIGHTER = 0x00             # Ash Crimson
REFERENCE_STATES = {                 # his records for the same commands (Ventose A/C, Nivose B/D)
    ('charge-back-forward', 'a'): 0x083, ('charge-back-forward', 'c'): 0x084,
    ('charge-down-up', 'b'): 0x080, ('charge-down-up', 'd'): 0x081,
}
COMMAND_DIRECTORY = 0x079872         # per-ID word offset -> 8 posture lists (index +$DD & 7)
POSTURES = 8
RECORD = 12
SPECIAL_BODY_KINDS = {1: 0x01, 2: 0x02, 3: 0x03, 4: 0x04}   # SVC and stock bodies both use 3/4 then 1/2
SVC_PROJECTILE_ATTACK_KIND = 24      # the SVC projectile's attack box
SVC_PROJECTILE_CLASH_KIND = 58       # its projectile box
# Action IDs for special bodies and projectiles in the fighter's own step directory; stock fighters keep
# theirs from $0A0 on (Ash's Ventose body $0A0, his projectile $390), and the imports compile nothing there.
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


def stock_specials(program: bytes) -> StockSpecials:
    lists = posture_lists(program, REFERENCE_FIGHTER)
    by_state = {state: key for key, state in REFERENCE_STATES.items()}
    records = tuple(tuple((by_state[record_state(r)], r) for r in records if record_state(r) in by_state)
                    for records in lists)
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
    # The reference's slot, without its bit 15: that bit keeps the projectile behind the thrower ($02A8B2),
    # while most stock projectiles, and SVC's boom, are drawn over the thrower.
    spawn_flags = spawn.params[ss.SPAWN][0] >> 8 & 0x7F
    return StockSpecials(records, first_bits, first.wait, spawn_flags, event_steps[0],
                         _mode(others, 'reference body flags'), kind, index,
                         _majority(clash, 'stock projectile box kind'), _mode(flags, 'stock projectile flags'),
                         properties, offset, wide)


# --- compiling a fighter's specials ----------------------------------------------------------------------

@dataclass
class CompiledSpecials:
    handlers: Dict[int, int]                 # state -> stub address
    actions: Dict[int, bytes]                # action -> step script
    commands: bytes                          # the slot's command directory
    blob: bytes                              # stubs, projectile states, root and scripts
    root: int                                # address of the special-move root
    projectile_states: int                   # address of the projectile state table
    attacks: Dict[int, int] = field(default_factory=dict)   # attack index -> KOF damage


def command_directory(stock: StockSpecials, rows) -> bytes:
    """Own command lists: +0 main subtable offset, +2 cancel subtable offset (0 = none), +4 cancel
    count, then the main subtable (one offset per posture, from the subtable) and the lists."""
    states = {(special.motion, strength.button): strength.state
              for special in rows for strength in special.strengths}
    lists = []
    for records in stock.records:
        out = bytearray()
        for key, record in records:
            if key in states:
                out += record[:10] + states[key].to_bytes(2, 'big')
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


def compile_specials(fighter, svc_program, rows, stock: StockSpecials, *, base, free_actions, sound_words,
                     table) -> CompiledSpecials:
    """Everything a fighter's declared specials need; `base` is where the blob will be placed."""
    actions, handlers, attacks = {}, {}, {}
    free = iter(free_actions)
    move_scripts, projectile_scripts = [], []
    for special in rows:
        index = None
        if special.projectile is not None:
            values = {normal_attacks.svc_damage(svc_program, table, strength.svc_attack_index)
                      for strength in special.strengths}
            if len(values) != 1:
                raise ValueError(f'{special.name}: strengths with different SVC damage need their own index')
            index = stock.projectile_index + len(attacks)
            attacks[index] = normal_attacks.adapted_damage(values.pop(),
                                                           normal_attacks.svc_reference_multiplier(svc_program),
                                                           0x11)
        for strength in special.strengths:
            body = next(free)
            actions[body] = body_action(
                fighter, special, strength, stock, action=body,
                start_sound=_route(sound_words, special.start_sound_row, 'start') if special.start_sound_row else None,
                spawn_sound=_route(sound_words, special.spawn_sound_row, 'spawn') if special.spawn_sound_row else None)
            commands = [ss.command(action=body, extra_bits=stock.first_bits, wait=stock.event_wait)
                        if special.projectile else ss.command(action=body, extra_bits=stock.first_bits,
                                                              wait=(ss.WAIT_STEP, 0))]
            if special.projectile is not None:
                flying = len(projectile_scripts)
                projectile = next(free)
                actions[projectile] = projectile_action(fighter, strength, stock, index, special.projectile,
                                                        action=projectile)
                projectile_scripts.append([ss.command(action=projectile, on_hit=flying + 1, on_guard=flying + 1,
                                                      on_struck=flying + 1, wait=(ss.WAIT_STEP, 0xFF)),
                                           ss.command(end=0xFFFF)])
                projectile_scripts.append([ss.command(end=0xFFFF)])
                # KOF moves the object on the frame that places it; SVC draws it at offset_x first.
                x = special.projectile.offset_x - round(strength.projectile_speed / 0x10000)
                commands.append(ss.command(spawn=((stock.spawn_flags << 8) | flying, x, special.projectile.offset_y),
                                           wait=(ss.WAIT_STEP, 0)))
            commands.append(ss.command(end=0))
            handlers[strength.state] = len(move_scripts)
            move_scripts.append(commands)
    # Layout: move stubs, projectile stubs, projectile state table, root, kind tables, scripts.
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
    root = base + len(blob)
    kinds = 8
    blob += bytes(4 * kinds)
    encoded_moves = [b''.join(c.encode() for c in script) for script in move_scripts]
    encoded_projectiles = [b''.join(c.encode() for c in script) for script in projectile_scripts]
    for kind, scripts in ((ss.KIND_MOVE, encoded_moves), (ss.KIND_PROJECTILE, encoded_projectiles)):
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
                            projectile_table, attacks)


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


def install_shared(data: bytearray, command_lists: int) -> None:
    """Route the stock script lookup through SCRIPT_ROOTS and own command lists through COMMAND_DISPATCH."""
    redirect, dispatch = _redirect_code(), _dispatch_code(command_lists)
    if len(redirect) > COMMAND_DISPATCH - SCRIPT_REDIRECT or len(dispatch) > SCRIPT_ROOTS - COMMAND_DISPATCH:
        raise ValueError('specials routines overflow their area')
    area = bytes(data[AREA:AREA_END])
    expected = bytearray(b'\xff' * (AREA_END - AREA))
    expected[0:len(redirect)] = redirect
    expected[COMMAND_DISPATCH - AREA:COMMAND_DISPATCH - AREA + len(dispatch)] = dispatch
    site = bytes(data[REDIRECT_SITE:REDIRECT_SITE + 6])
    jump = b'\x4e\xf9' + SCRIPT_REDIRECT.to_bytes(4, 'big')
    if area[:SCRIPT_ROOTS - AREA] == bytes(expected[:SCRIPT_ROOTS - AREA]) and site == jump:
        return
    if area != b'\xff' * len(area):
        raise ValueError(f'specials area 0x{AREA:X} is occupied')
    if hashlib.sha256(site).hexdigest() != REDIRECT_SITE_HASH:
        raise ValueError(f'unexpected script lookup at 0x{REDIRECT_SITE:X}')
    data[AREA:SCRIPT_ROOTS] = expected[:SCRIPT_ROOTS - AREA]
    data[SCRIPT_ROOTS:AREA_END] = bytes(AREA_END - SCRIPT_ROOTS)
    data[REDIRECT_SITE:REDIRECT_SITE + 6] = jump
