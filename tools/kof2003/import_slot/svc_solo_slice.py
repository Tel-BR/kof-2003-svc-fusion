"""Replace the Kyo rehearsal at ID $30 with an SVC fighter's minimum solo slice (issue 04, phase 3).

Takes the program image after the whole rehearsal chain (frames in their own bank,
palettes, selection, lookups, victory, intro, handlers, opponent rows, hit-box kinds)
and SVC Chaos's decrypted program (MAME export, every 16-bit word byte-swapped), and
writes a new private image in which ID $30 draws the SVC fighter:

* **Frames.** The SVC fighter's pose table becomes $30's frame directory, in the bank the
  rehearsal gave $30 (the Kyo copy there is cleared). SVC frame records use KOF 2003's
  record formats, so each record is copied whole; only bit 19 of its tile numbers is set,
  which moves it from the SVC graphics pair it came from to the same tiles one 512 Ki-tile
  half higher (the Added Space). Pose index N becomes frame N. One blank frame follows the
  poses and every unused entry up to 1,024 shows pose 0.
* **Step scripts.** $30 gets its own step directory, a copy of the source fighter's whole
  directory in free banked space. Every step of every copied script is redirected to pose
  0 (first layer) or to the blank frame (extra layers), so actions not converted yet show
  the SVC fighter standing still with the source fighter's timing and boxes. The actions
  in the slice are rewritten from the SVC fighter's animation records: one KOF step per
  record, with the measured duration, the record's pose and offset, and everything SVC
  does not state (active-box mask, flag bytes, boxes, command, sound) taken from the
  source fighter's step at the same relative position. Walking speed is set from the
  measured SVC travel. Every value and the rule that produced it is written to a log.
* **Moves on the template's code (issue 05).** Actions with `timing='template'` keep every
  step of the template fighter's own action (duration, boxes, flags, command, sound) and draw
  the SVC pose shown at the same point of the animation (convert_on_template).
* **Palettes.** All 16 slots ($10-$1F) of $30's four 16-slot palette blocks receive
  the SVC fighter's colour sets, then slots 8-11 ($18-$1B) are overwritten with the fighter's
  SVC effect palettes (ID x $40 + $1300 + 0..3, unshifted; issue 05): variants 0 (A) and 1 (B) take SVC sets 0 and 1
  verbatim; variants 2 (C) and 3 (D) apply the approved hue shift (delta = -3 for C,
  delta = +3 for D) to cool saturated colours per Wayfinder 16, leaving neutrals,
  skin tones and transparent colour 0 untouched. Frame headers referencing slots
  $10-$1F (including the 33 poses with upper offsets $18-$1B) are accepted and
  verified.

Nothing in this module carries game data: it holds addresses, sizes, counts and timings
of the slice and reads every byte from the user's own files under private/.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import relocate_frames  # noqa: E402
import guile_moveset  # noqa: E402
import hugo_moveset   # noqa: E402
import universal_actions  # noqa: E402

PRIVATE = Path(__file__).resolve().parents[3] / 'private'
PROGRAM_SIZE = 0x900000
IMPORTED_ID = 0x30

# KOF 2003 program layout (file offsets of the validated decrypted program).
FRAME_DIRECTORIES = 0x200000          # table of long offsets by ID, frame bank
STEP_DIRECTORIES = 0x380000           # table of long offsets by ID (file = table + offset)
BANK_TABLE = relocate_frames.TABLE    # per-ID frame bank values written by relocate_frames
PALETTE_TABLES = (0x6090A, 0x6098A, 0x60A0A, 0x60A8A)
PALETTE_BANK, PALETTE_SIZE, PALETTE_SLOTS = 0x100000, 32, 16
VERIFIED_SLOTS = 16                   # All 16 slots $10-$1F verified and mapped (issue 04, phase 4)
FIRST_SLOT_OFFSET = 0x10              # palette offset of slot 0 in a frame header
EFFECT_SLOT, EFFECT_PALETTES = 8, 4      # palette offsets $18-$1B take the SVC effect palettes
HUE_SHIFT_DELTAS = (0, 0, -3, 3)      # Button A (orig), B (orig), C (shift -3), D (shift +3) (Wayfinder 16)
STEP_WINDOW = 0x1FFFE                 # scripts must start within this of their directory
FRAME_ENTRIES = 1024
BLANK_FRAME = bytes.fromhex('1001 0101 0000 0000 00 00')  # format 1, one column, no tile drawn

# SVC Chaos program layout (offsets in the byte-swapped MAME export, once swapped back).
SVC_PROGRAM_SIZE = 0x800000
SVC_TABLE_LIST = 0x0A172C             # 42 pose-table pointers by table id (research 21)
SVC_WINDOW_OFFSET = 0x100000          # pose tables and frame records: file = CPU + this
SVC_RECORD_OFFSET = 0x300000          # animation records: file = CPU + this (research 05)
SVC_PAIR_TILES = 0x20000              # tiles per graphics pair (two 8 MiB chips)
SVC_PALETTES = 0x562538               # palette number N is read at this + 32 x N (ticket 28, 2.9)
ADDED_SPACE_SHIFT = 0x80000           # bit 19 of a tile number

# Operand bytes of each step command (research 20, table $010EBC); others take none.
COMMAND_OPERANDS = {
    0x01: 4, 0x03: 4, 0x04: 4, 0x06: 4, 0x12: 4, 0x14: 4, 0x16: 4, 0x18: 4, 0x20: 4,
    0x05: 6, 0x08: 6, 0x0A: 6, 0x0F: 6, 0x11: 6, 0x1C: 6, 0x1E: 6, 0x24: 6,
    0x07: 8, 0x0C: 8, 0x13: 8, 0x15: 8, 0x17: 8, 0x19: 8, 0x1A: 8, 0x21: 8, 0x22: 8,
    0x09: 10, 0x0B: 10, 0x1D: 10, 0x1F: 10, 0x25: 10, 0x0D: 12, 0x1B: 12, 0x23: 12,
    0x0E: 2, 0x10: 2,
}
SET_VELOCITY = 0x06
END_RESTART, END_HOLD, LOOP_POINT = 0x40, 0x80, 0x20

# Whether SVC has separate close and far standing A is open (ticket 28); both use one sequence.
STANDING_A = [(0x2311FA, 2), (0x231200, 3), (0x231206, 7)]

# Guile, SVC table 19, in KOF 2003's issue 04 phase 3 slice. Records are SVC CPU addresses;
# durations were measured in MAME (research 05; standing A from the ticket 03 capture
# anim-idle-a). KOF action numbers were read from the clone's per-frame trace.
GUILE = {
    'table': 19,
    'actions': {
        0x00: dict(name='idle', records=[(0x230CB4 + 6 * i, 5) for i in range(8)], end=END_RESTART),
        0x01: dict(name='walk forward', records=[(0x230CE4 + 6 * i, 5) for i in range(6)],
                   end=END_RESTART, travel=(92, 30)),
        0x02: dict(name='walk back', records=[(0x230D08 + 6 * i, 6) for i in range(6)],
                   end=END_RESTART, travel=(-111, 36)),
        0x3C: dict(name='standing guard', records=[(0x230ED0, 4), (0x230EE2, 16)], end=END_HOLD),
        0x3D: dict(name='standing guard release', records=[(0x230EE8, 3), (0x230EEE, 3), (0x230EF4, 3)],
                   end=END_HOLD),
        0x70: dict(name='standing A (far)', records=STANDING_A, end=END_HOLD, sound=0x404D),
        0x71: dict(name='standing A (close)', records=STANDING_A, end=END_HOLD, sound=0x404D),
    },
}
GUILE['actions'].update(universal_actions.UNIVERSAL_ACTIONS)
GUILE['actions'].update(guile_moveset.MOVESET)

GUILE_V2 = {
    'table': guile_moveset.TABLE,
    'actions': dict(guile_moveset.GUILE_ACTIONS),
}

HUGO = {
    'table': hugo_moveset.TABLE,
    'actions': dict(hugo_moveset.HUGO_ACTIONS),
}


def word(data, offset):
    return int.from_bytes(data[offset:offset + 2], 'big')


def long(data, offset):
    return int.from_bytes(data[offset:offset + 4], 'big')


def signed16(value):
    return value - 0x10000 if value & 0x8000 else value


def signed8(value):
    return value - 0x100 if value & 0x80 else value


def unswap(raw):
    """MAME's export stores each 16-bit word with its two bytes swapped."""
    data = bytearray(len(raw))
    data[0::2], data[1::2] = raw[1::2], raw[0::2]
    return bytes(data)


# ---------------------------------------------------------------- step scripts

def decode_step(data, at):
    """One step record of research 20 as a dict; 'end' is the offset after it."""
    step = dict(at=at, duration=data[at], mask=data[at + 1], flags=bytes(data[at + 2:at + 6]), layers=[])
    p = at + 6
    for _ in range(3):
        frame_word = word(data, p)
        step['layers'].append((frame_word, signed8(data[p + 2]), signed8(data[p + 3])))
        p += 4
        if not frame_word & 0x800:
            break
    else:
        raise ValueError(f'step at 0x{at:X} has more than three layers')
    step['control_a'], step['control_b'] = data[p], data[p + 1]
    p += 2
    step['boxes'] = {}
    for slot in range(4):
        if step['control_a'] & (1 << slot):
            step['boxes'][slot] = bytes(data[p:p + 6])
            p += 6
    step['sound'] = None
    if step['control_b'] & 0x80:
        step['sound'] = word(data, p)
        p += 2
    command = step['control_b'] & 0x3F
    size = COMMAND_OPERANDS.get(command, 0)
    step['command'], step['operands'] = command, bytes(data[p:p + size])
    step['end'] = p + size
    return step


def decode_script(data, at, limit=1000):
    steps = []
    while len(steps) < limit:
        step = decode_step(data, at)
        steps.append(step)
        if step['control_a'] & (END_RESTART | END_HOLD):
            return steps
        at = step['end']
    raise ValueError('script does not end')


def encode_step(step):
    layers = step['layers']
    if not 1 <= len(layers) <= 3:
        raise ValueError('a step has one to three layers')
    out = bytearray([step['duration'], step['mask']]) + step['flags']
    for index, (frame_word, x, y) in enumerate(layers):
        more = 0x800 if index + 1 < len(layers) else 0
        out += ((frame_word & ~0x800) | more).to_bytes(2, 'big') + bytes([x & 0xFF, y & 0xFF])
    boxes = step['boxes']
    control_a = (step['control_a'] & 0xF0) | sum(1 << slot for slot in boxes)
    control_b = (0x80 if step['sound'] is not None else 0) | step['command']
    out += bytes([control_a, control_b])
    for slot in sorted(boxes):
        out += boxes[slot]
    if step['sound'] is not None:
        out += step['sound'].to_bytes(2, 'big')
    if len(step['operands']) != COMMAND_OPERANDS.get(step['command'], 0):
        raise ValueError('command operands do not match the command')
    out += step['operands']
    return bytes(out)


def redirect_frames(data, steps, first_frame, other_frame):
    """Point every layer of the given steps at placeholder frames, in place (sizes unchanged)."""
    for step in steps:
        p = step['at'] + 6
        for index, (frame_word, _, _) in enumerate(step['layers']):
            frame = first_frame if index == 0 else other_frame
            data[p:p + 2] = ((frame_word & ~0x3FF) | frame).to_bytes(2, 'big')
            p += 4


def velocity(travel):
    pixels, frames = travel
    value = round(pixels * 256 / frames)
    return value.to_bytes(2, 'big', signed=True) + b'\x00\x00'


def _record_frame(svc, address, source, palette_of, chain_bit=0):
    """(frame word, KOF x, KOF y, pose) for one SVC record drawn over a template step."""
    x, y, pose_word = svc_record(svc, address)
    pose_word &= ~chain_bit
    if pose_word & 0x3C00:
        raise ValueError(f'SVC record 0x{address:X} carries flags the converter does not map')
    pose_num = pose_word & 0x3FF
    if palette_of is not None:
        offset = palette_of(pose_num)
        if not FIRST_SLOT_OFFSET <= offset < FIRST_SLOT_OFFSET + VERIFIED_SLOTS:
            raise ValueError(f'pose {pose_num} uses palette offset 0x{offset:X}, outside the verified slots')
    flags = (pose_word & 0xC000) if (pose_word & 0xC000) else (source['layers'][0][0] & 0xC000)
    kof_x, kof_y = round(x / 2), round(-y / 2)
    if not (-128 <= kof_x < 128 and -128 <= kof_y < 128):
        raise ValueError(f'SVC record 0x{address:X} offset does not fit a step')
    return flags | pose_num, kof_x, kof_y, (x, y, pose_num)


def convert_on_template(action, spec, template, svc, log, palette_of=None, blank_frame=None):
    """KOF steps for a move that runs on the template fighter's code (ticket 05).

    One step per template step: duration, mask, flags (the projectile-spawn and cancel triggers
    the move script waits for), boxes, sound, command and loop bits stay the template's, so the
    move collides, damages, spawns and cancels exactly like the template's. Only the drawn pose
    and its offset change: the SVC record shown at the same point of the animation, with the SVC
    timeline scaled onto the template's. Extra template layers (the template's own effects) are dropped.
    """
    records = spec['records']
    svc_total = sum(duration for _, duration in records)
    template_total = sum(step['duration'] for step in template)
    if not svc_total or not template_total:
        raise ValueError(f'action 0x{action:X} has no frames to convert')
    starts, elapsed = [], 0
    for _, duration in records:
        starts.append(elapsed)
        elapsed += duration
    steps, time = [], 0
    for index, source in enumerate(template):
        at = time * svc_total / template_total
        k = max(i for i, start in enumerate(starts) if start <= at)
        address = records[k][0]
        layers, chained = [], address
        if address is None:
            # No art of the fighter for this template effect: keep its timing, draw nothing.
            if blank_frame is None:
                raise ValueError(f'action 0x{action:X} asks for the blank frame but none was given')
            layers = [((source['layers'][0][0] & 0xC000) | blank_frame, 0, 0)]
            x = y = 0
            pose_num = blank_frame
        while address is not None:
            # Bit 13 of an SVC pose word chains the next record as one more layer (up to three).
            pose_word = svc_record(svc, chained)[2]
            frame_word, kof_x, kof_y, described = _record_frame(svc, chained, source, palette_of,
                                                                 chain_bit=0x2000)
            layers.append((frame_word, kof_x, kof_y))
            if len(layers) == 1:  # the first layer names the step in the log
                x, y, pose_num = described
            if not pose_word & 0x2000:
                break
            if len(layers) == 3:
                raise ValueError(f'SVC record 0x{address:X} chains more than three layers')
            chained += 6
        flags = source['flags']
        if not spec.get('cancels', True):
            # ADR 0003: drop the template's cancel permissions (low nibble of the third flag byte);
            # keep the move-script triggers in the high nibbles.
            flags = flags[:2] + bytes([flags[2] & 0xF0]) + flags[3:]
        step = dict(duration=source['duration'], mask=source['mask'], flags=flags,
                    layers=layers, control_a=source['control_a'] & LOOP_POINT,
                    boxes=dict(source['boxes']), sound=source['sound'],
                    command=source['command'], operands=source['operands'])
        if index == 0 and 'sound' in spec:
            step['sound'] = spec['sound']
        if index + 1 == len(template):
            step['control_a'] |= spec['end']
        steps.append(step)
        origin = 'the blank frame' if address is None else f'SVC record 0x{address:X}'
        log.append(f'action 0x{action:03X} {spec["name"]} template step {index}: pose {pose_num} and offset '
                   f'({x},{y}) px from {origin} (SVC frame {at:.1f} of {svc_total}); '
                   f'duration, mask, flags, boxes, sound and command from the template step')
        time += source['duration']
    return b''.join(encode_step(step) for step in steps)


def convert_action(action, spec, template, svc, log, palette_of=None, blank_frame=None):
    """KOF steps for one action: SVC records for pose, offset and duration; template for the rest."""
    if spec.get('timing') == 'template':
        return convert_on_template(action, spec, template, svc, log, palette_of, blank_frame)
    records = spec['records']
    steps, used = [], set()
    for index, (address, duration) in enumerate(records):
        x, y, pose_word = svc_record(svc, address)
        if pose_word & 0x3C00:
            raise ValueError(f'SVC record 0x{address:X} carries flags the converter does not map')
        pose_num = pose_word & 0x3FF
        if palette_of is not None:
            offset = palette_of(pose_num)
            if not FIRST_SLOT_OFFSET <= offset < FIRST_SLOT_OFFSET + VERIFIED_SLOTS:
                raise ValueError(f'pose {pose_num} uses palette offset 0x{offset:X}, outside the verified slots')
        j = min(index * len(template) // len(records), len(template) - 1)
        source = template[j]
        first_use = j not in used
        used.add(j)
        flags = (pose_word & 0xC000) if (pose_word & 0xC000) else (source['layers'][0][0] & 0xC000)
        frame_word = flags | pose_num
        kof_x, kof_y = round(x / 2), round(-y / 2)
        if not (-128 <= kof_x < 128 and -128 <= kof_y < 128):
            raise ValueError(f'SVC record 0x{address:X} offset does not fit a step')
        step = dict(duration=duration, mask=source['mask'], flags=source['flags'],
                    layers=[(frame_word, kof_x, kof_y)],
                    control_a=source['control_a'] & LOOP_POINT,
                    boxes=dict(source['boxes']) if first_use else {},
                    sound=(spec['sound'] if index == 0 else None) if 'sound' in spec else (source['sound'] if first_use else None),
                    command=source['command'] if first_use else 0,
                    operands=source['operands'] if first_use else b'')
        rules = [f'pose {pose_num} and offset ({x},{y}) px from SVC record 0x{address:X}',
                 f'duration {duration} measured',
                 f'mask/flags/boxes from source step {j}' + ('' if first_use else ' (boxes, sound and command kept from the earlier step)')]
        if 'travel' in spec and index == 0:
            step['command'], step['operands'] = SET_VELOCITY, velocity(spec['travel'])
            rules.append(f'velocity {spec["travel"][0]} px / {spec["travel"][1]} frames measured in SVC')
        if index + 1 == len(records):
            step['control_a'] |= spec['end']
        steps.append(step)
        log.append(f'action 0x{action:03X} {spec["name"]} step {index}: ' + '; '.join(rules))
    return b''.join(encode_step(step) for step in steps)


# ---------------------------------------------------------------- SVC side

def svc_record(svc, address):
    at = address + SVC_RECORD_OFFSET
    return signed16(word(svc, at)), signed16(word(svc, at + 2)), word(svc, at + 4)


def svc_pose_table(svc, table_id):
    """(pointer-table file offset, list of record file offsets, records block start)."""
    table = long(svc, SVC_TABLE_LIST + 4 * table_id) + SVC_WINDOW_OFFSET
    following = long(svc, SVC_TABLE_LIST + 4 * (table_id + 1)) + SVC_WINDOW_OFFSET
    poses = []
    at = table
    while at < len(svc):
        pointer = long(svc, at) + SVC_WINDOW_OFFSET
        if pointer == following:  # the table's last long links to the next table's records
            break
        poses.append(pointer)
        at += 4
    if not poses or not all(p < table for p in poses):
        raise ValueError('unexpected SVC pose table layout')
    return table, poses, min(poses)


def frame_tiles(data, start):
    """Tile numbers drawn by one frame record (KOF 2003 / SVC record formats 0-$A)."""
    fmt, columns, rows = data[start + 1], data[start + 2], data[start + 3]
    p, tiles = start + 4, []

    def three(odd):
        nonlocal p
        if not odd:
            tile, attribute = word(data, p), data[p + 2]
        else:
            attribute, tile = data[p], word(data, p + 1)
        p += 3
        return tile | ((attribute >> 4) << 16)

    if fmt in (0, 1):
        high, low = word(data, p), word(data, p + 2)
        p += 4
        tile = ((high & 0xF) << 16) | low
        for _ in range(columns):
            mask, top = (word(data, p), 0x8000) if fmt == 0 else (data[p], 0x80)
            p += 2 if fmt == 0 else 1
            for r in range(rows):
                if mask & (top >> r):
                    tiles.append(tile)
                    tile += 1
    elif fmt == 2:
        tiles = [three(k & 1) for k in range(columns * rows)]
    elif fmt == 3:
        header = word(data, p)
        p += 2
        tiles = [word(data, p + 2 * k) | (((header >> 4) & 0xF) << 16) for k in range(columns * rows)]
    elif fmt == 4:
        high, attribute = data[p], data[p + 1]
        p += 2
        tiles = [data[p + k] | (high << 8) | ((attribute >> 4) << 16) for k in range(columns * rows)]
    else:
        if fmt in (7, 8):
            header = word(data, p)
            p += 2
            msb = (header >> 4) & 0xF
        if fmt in (9, 10):
            high, attribute = data[p], data[p + 1]
            p += 2
            msb = attribute >> 4
        if fmt in (5, 7, 9):
            masks, top = [word(data, p + 2 * c) for c in range(columns)], 0x8000
            p += 2 * columns
        else:
            masks, top = list(data[p:p + columns]), 0x80
            p += columns if fmt == 10 else (columns + 1) & ~1
        k = 0
        for c in range(columns):
            for r in range(rows):
                if masks[c] & (top >> r):
                    if fmt in (5, 6):
                        tiles.append(three(k & 1))
                        k += 1
                    elif fmt in (7, 8):
                        tiles.append(word(data, p) | (msb << 16))
                        p += 2
                    else:
                        tiles.append(data[p] | (high << 8) | (msb << 16))
                        p += 1
    return tiles


def build_frame_directory(svc, table_id, *, allow_multiple_pairs=False, upright=None):
    """KOF frame directory bytes for the SVC pose table, tiles moved to the Added Space.

    upright maps pose numbers to the frame numbers (after the blank frame) of their upright copies,
    as svc_extract.upright_frames gives them.
    """
    upright = dict(upright or {})
    table, poses, block = svc_pose_table(svc, table_id)
    if len(poses) >= FRAME_ENTRIES:
        raise ValueError('too many poses for one frame directory')
    if block % 2 or any(p % 2 for p in poses):
        raise ValueError('SVC frame records must start at even offsets')
    tiles = sorted({t for p in poses for t in frame_tiles(svc, p)})
    if not tiles or tiles[-1] >= ADDED_SPACE_SHIFT:
        raise ValueError('the poses must draw tiles below the Added Space')
    if not allow_multiple_pairs and tiles[0] // SVC_PAIR_TILES != tiles[-1] // SVC_PAIR_TILES:
        raise ValueError('the poses must draw tiles from one graphics pair below the Added Space')
    head = 2 * FRAME_ENTRIES
    # Frame 0's record must come first (its offset is the count), so it leads, copied once more
    # if it is not already the first record of the block.
    starts = sorted(set(poses)) + [table]
    first = svc[poses[0]:starts[starts.index(poses[0]) + 1]] if poses[0] != block else b''
    records = bytearray(first) + svc[block:table] + BLANK_FRAME
    blank = head + len(first) + (table - block)
    offsets = [head + len(first) + (p - block) for p in poses] + [blank]
    offsets[0] = head
    offsets += [head] * (FRAME_ENTRIES - len(offsets))
    if any(not len(poses) < frame < FRAME_ENTRIES for frame in upright.values()) or \
            len(set(upright.values())) != len(upright):
        raise ValueError('upright copies need distinct frame numbers after the blank frame')
    if any(not 0 <= number < len(poses) for number in upright):
        raise ValueError('upright copies name a pose the table does not have')
    upright_at = []
    for number, frame in sorted(upright.items(), key=lambda item: item[1]):
        record = relocate_frames.upright_frame(svc[poses[number]:starts[starts.index(poses[number]) + 1]])
        offsets[frame] = head + len(records)
        upright_at.append((offsets[frame], len(record)))
        records += record + bytes(len(record) % 2)
    if max(offsets) // 2 > 0xFFFF:
        raise ValueError('frame directory too large for word offsets')
    # The first word is both the entry count and the word offset of frame 0's record.
    directory = bytearray(b''.join((o // 2).to_bytes(2, 'big') for o in offsets))
    if word(directory, 0) != FRAME_ENTRIES:
        raise ValueError('frame 0 must follow the offset table')
    directory += records
    unique = sorted(set(offsets[:len(poses)]))
    for index, offset in enumerate(unique):
        limit = unique[index + 1] if index + 1 < len(unique) else blank
        relocate_frames.move_frame(directory, offset, limit)
    for offset, length in upright_at:
        relocate_frames.move_frame(directory, offset, offset + length)
    return bytes(directory), len(poses), (tiles[0], tiles[-1])


# ---------------------------------------------------------------- the whole slice

def find_free(data, start, length, end=PROGRAM_SIZE):
    """First 4 KiB-aligned offset at or after start where `length` bytes are unused ($FF)."""
    at = start
    while at + length <= end:
        if data[at:at + length] == b'\xff' * length:
            return at
        at += 0x1000
    raise ValueError('no free banked space for the step directory')


def install_slice(data, svc, source_id, spec=GUILE, step_offset=None):
    if len(data) != PROGRAM_SIZE:
        raise ValueError('unexpected program size')
    if len(svc) != SVC_PROGRAM_SIZE:
        raise ValueError('unexpected SVC program size')
    log = []
    result = bytearray(data)

    # Frames: replace the rehearsal copy in $30's own bank.
    bank = long(data, BANK_TABLE + 4 * IMPORTED_ID)
    if bank <= relocate_frames.FRAME_BANK_VALUE:
        raise ValueError('ID $30 has no frame bank of its own; run relocate_frames.py first')
    frames_at = bank + 0x100000
    old_length = (long(data, FRAME_DIRECTORIES + 4 * (source_id + 1)) -
                  long(data, FRAME_DIRECTORIES + 4 * source_id))
    if not 0 < old_length <= relocate_frames.WINDOW_DATA:
        raise ValueError('unexpected source frame directory size')
    directory, poses, tiles = build_frame_directory(svc, spec['table'])
    if len(directory) > relocate_frames.WINDOW_DATA:
        raise ValueError('frame directory does not fit below the NEO-PVC RAM')
    result[frames_at:frames_at + old_length] = b'\xff' * old_length
    if result[frames_at:frames_at + len(directory)] != b'\xff' * len(directory):
        raise ValueError('frame bank space after the rehearsal copy is not empty')
    result[frames_at:frames_at + len(directory)] = directory
    log.append(f'frames: {poses} poses of SVC table {spec["table"]} at file 0x{frames_at:X}, '
               f'{len(directory)} bytes; tiles 0x{tiles[0]:X}-0x{tiles[1]:X} read from the Added Space '
               f'as 0x{tiles[0] | ADDED_SPACE_SHIFT:X}-0x{tiles[1] | ADDED_SPACE_SHIFT:X}; frame {poses} is blank')

    # Step scripts: own directory, copied from the source fighter and redirected.
    source_base = STEP_DIRECTORIES + long(data, STEP_DIRECTORIES + 4 * source_id)
    if long(data, STEP_DIRECTORIES + 4 * IMPORTED_ID) != long(data, STEP_DIRECTORIES + 4 * source_id):
        raise ValueError('ID $30 does not use the source fighter\'s step directory')
    count = word(data, source_base)
    entries = [source_base + 2 * word(data, source_base + 2 * k) for k in range(count)]
    scripts = {start: decode_script(data, start) for start in set(entries)}
    span = max(steps[-1]['end'] for steps in scripts.values()) - source_base
    templates = {action: decode_script(data, entries[action]) for action in spec['actions']}
    _, pose_records, _ = svc_pose_table(svc, spec['table'])
    upper = sum(1 for p in pose_records if svc[p] >= FIRST_SLOT_OFFSET + 8)
    log.append(f'frames: {upper} poses use upper palette offsets $18-$1B; all {VERIFIED_SLOTS} palette slots mapped and verified')
    converted = {action: convert_action(action, action_spec, templates[action], svc, log,
                                        lambda pose: svc[pose_records[pose]], blank_frame=poses)
                 for action, action_spec in spec['actions'].items()}
    total = span + sum(len(block) for block in converted.values()) + 2
    if step_offset is None:
        step_offset = find_free(result, frames_at + ((len(directory) + 0xFFFF) & ~0xFFFF), total)
    if step_offset % 2 or result[step_offset:step_offset + total] != b'\xff' * total:
        raise ValueError('step directory space is not empty')
    copy = bytearray(data[source_base:source_base + span])
    for start, steps in scripts.items():
        shifted = [dict(step, at=step['at'] - source_base) for step in steps]
        redirect_frames(copy, shifted, 0, poses)
    cursor = span + (span & 1)
    blob = bytearray(copy) + b'\xff' * (cursor - span)
    for action, block in converted.items():
        if cursor // 2 > 0xFFFF or cursor > STEP_WINDOW:
            raise ValueError('converted scripts fall outside the step window')
        blob[2 * action:2 * action + 2] = (cursor // 2).to_bytes(2, 'big')
        blob += block
        cursor += len(block)
    result[step_offset:step_offset + len(blob)] = blob
    relative = (step_offset - STEP_DIRECTORIES) & 0xFFFFFFFF
    result[STEP_DIRECTORIES + 4 * IMPORTED_ID:STEP_DIRECTORIES + 4 * IMPORTED_ID + 4] = relative.to_bytes(4, 'big')
    log.append(f'steps: {len(scripts)} source scripts copied to file 0x{step_offset:X} ({span} bytes) and '
               f'redirected to frame 0 / frame {poses}; converted actions '
               + ', '.join(f'0x{a:03X}' for a in converted))

    # Palettes: the four colour variants into $30's four blocks.
    # Variants 0 (A) and 1 (B) take SVC sets 0 and 1 verbatim.
    # Variants 2 (C) and 3 (D) apply the approved hue shift (delta = -3 for C, +3 for D).
    sets = svc_colour_sets(svc, spec)
    effect_numbers, effects = svc_effect_palettes(svc, spec)
    for variant, table in enumerate(PALETTE_TABLES):
        index = word(data, table + 2 * IMPORTED_ID)
        if index == word(data, table + 2 * source_id):
            raise ValueError('ID $30 still shares its source fighter\'s palettes; run rehearsal_palettes.py first')
        target = PALETTE_BANK + index * PALETTE_SIZE
        colours = sets[variant % 2]
        delta = HUE_SHIFT_DELTAS[variant]
        for slot in range(VERIFIED_SLOTS):
            at = target + slot * PALETTE_SIZE
            for col in range(1, 16):
                src_color = word(colours, slot * PALETTE_SIZE + 2 * col)
                color = adjust_color(src_color, delta) if delta != 0 else src_color
                result[at + 2 * col:at + 2 * col + 2] = color.to_bytes(2, 'big')
        desc = 'original' if delta == 0 else f'hue shift {delta:+d}'
        log.append(f'palettes: block {variant} (index 0x{index:X}) <- SVC set {"AB"[variant % 2]}, colours 1-15 of slots 0-15 ({desc})')
        for k, effect in enumerate(effects):
            at = target + (EFFECT_SLOT + k) * PALETTE_SIZE
            result[at + 2:at + PALETTE_SIZE] = effect[2:]
        log.append(f'palettes: block {variant} slots {EFFECT_SLOT}-{EFFECT_SLOT + len(effects) - 1} <- SVC effect '
                   f'palettes 0x{effect_numbers[0]:X}-0x{effect_numbers[-1]:X} (unshifted)')
    return bytes(result), log


def adjust_color(w, delta):
    """Adjust a 16-bit Neo Geo color word by hue shift delta (+/-3 levels) per Wayfinder 16."""
    channels = ((8, 14), (4, 13), (0, 12))
    values = [(((w >> hi) & 0xF) << 1) | ((w >> lo) & 1) for hi, lo in channels]
    if delta != 0:
        r, g, b = [v / 31.0 for v in values]
        high, low = max(r, g, b), min(r, g, b)
        spread = high - low
        if spread >= 0.16 and high > 0:
            if high == r:
                h = ((g - b) / spread) % 6.0
            elif high == g:
                h = (b - r) / spread + 2.0
            else:
                h = (r - g) / spread + 4.0
            h = h * 60.0
            if 60.0 <= h <= 300.0:
                shifted = (h + (30.0 if delta > 0 else -30.0)) % 360.0
                c = spread
                x = spread * (1.0 - abs((shifted / 60.0) % 2.0 - 1.0))
                if shifted < 60.0:
                    rr, gg, bb = c, x, 0.0
                elif shifted < 120.0:
                    rr, gg, bb = x, c, 0.0
                elif shifted < 180.0:
                    rr, gg, bb = 0.0, c, x
                elif shifted < 240.0:
                    rr, gg, bb = 0.0, x, c
                elif shifted < 300.0:
                    rr, gg, bb = x, 0.0, c
                else:
                    rr, gg, bb = c, 0.0, x
                m = high - c
                candidates = [rr + m, gg + m, bb + m]
                for i in range(3):
                    target = int(candidates[i] * 31.0 + 0.5)
                    values[i] = max(0, min(31, max(values[i] - abs(delta), min(values[i] + abs(delta), target))))
    result = w & 0x8000
    for val, (hi, lo) in zip(values, channels):
        result |= ((val >> 1) << hi) | ((val & 1) << lo)
    return result


def svc_effect_palettes(svc, spec):
    """The fighter's SVC effect palettes, loaded into hardware palettes $18-$1B during a fight:
    numbers ID x $40 + $1300 + 0..3 (the routine at $0034DC; matched against MAME palette RAM
    during the Sonic Boom, the Somersault Kick and both supers, ticket 05)."""
    numbers = [spec['table'] * 0x40 + 0x1300 + k for k in range(EFFECT_PALETTES)]
    blocks = []
    for number in numbers:
        start = SVC_PALETTES + number * PALETTE_SIZE
        block = svc[start:start + PALETTE_SIZE]
        if word(block, 0) != number:
            raise ValueError('SVC effect palette headers do not match their numbers')
        blocks.append(block)
    return numbers, blocks


def svc_colour_sets(svc, spec):
    """The fighter's two SVC colour sets: palette number ID x $80 + colour x $10 + $100, read at SVC_PALETTES + 32 x number."""
    sets = []
    for colour in (0, 1):
        number = spec['table'] * 0x80 + colour * 0x10 + 0x100
        start = SVC_PALETTES + number * PALETTE_SIZE
        block = svc[start:start + PALETTE_SLOTS * PALETTE_SIZE]
        if any(word(block, slot * PALETTE_SIZE) != number + slot for slot in range(PALETTE_SLOTS)):
            raise ValueError('SVC palette headers do not match their numbers')
        sets.append(block)
    return sets


# ---------------------------------------------------------------- graphics and descriptor

def write_tile_pair(odd_chip, even_chip, first, last):
    """Two chip images of one pair holding only tiles first..last (both in the same SVC pair)."""
    if first // SVC_PAIR_TILES != last // SVC_PAIR_TILES:
        raise ValueError('tile range spans two graphics pairs')
    chip = SVC_PAIR_TILES * 64
    if len(odd_chip) != chip or len(even_chip) != chip:
        raise ValueError('unexpected graphics chip size')
    lo, hi = (first % SVC_PAIR_TILES) * 64, (last % SVC_PAIR_TILES + 1) * 64
    out = []
    for source in (odd_chip, even_chip):
        image = bytearray(chip)
        image[lo:hi] = source[lo:hi]
        out.append(bytes(image))
    return out


PAIRS = re.compile(rb'(\.crom_pairs\s*=\s*\{)(.*?)(\r?\n\s*\},)', re.DOTALL)
PAIR = re.compile(rb'\{\s*"[^"]+"\s*,\s*"[^"]+"\s*\}')


def replace_descriptor_pair(text, index, odd_name, even_name):
    """Swap graphics pair `index` of a 128 MiB descriptor (eight pairs) for the given files."""
    if not re.search(rb'\.crom_size\s*=\s*0[xX]8000000\b', text):
        raise ValueError('expected a 128 MiB descriptor')
    if not 0 <= index < 8:
        raise ValueError('graphics pair index must be 0 through 7')
    lists = list(PAIRS.finditer(text))
    if len(lists) != 1:
        raise ValueError('expected one graphics-pair list')
    pairs = list(PAIR.finditer(lists[0].group(2)))
    if len(pairs) != 8:
        raise ValueError('expected eight graphics pairs')
    for name in (odd_name, even_name):
        if not re.fullmatch(r'[A-Za-z0-9._-]+', name):
            raise ValueError('graphics file names must be plain file names')
    target = pairs[index]
    base = lists[0].start(2)
    new = b'{"' + odd_name.encode() + b'", "' + even_name.encode() + b'"}'
    return text[:base + target.start()] + new + text[base + target.end():]


# ---------------------------------------------------------------- command

def _inside_private(*paths):
    private = PRIVATE.resolve(strict=True)
    for path in paths:
        if not path.resolve().is_relative_to(private):
            raise ValueError('every input and output must be inside private/')


def prepare(source, destination, expected_hash, svc_program, svc_hash, source_id, log_path=None, spec=GUILE):
    _inside_private(source, destination, svc_program, *([log_path] if log_path is not None else []))
    if log_path is not None and log_path.exists():
        raise ValueError('the log file already exists')
    data = source.read_bytes()
    if len(data) != PROGRAM_SIZE or hashlib.sha256(data).hexdigest() != expected_hash.lower():
        raise ValueError('program size or SHA-256 does not match the supplied identity')
    raw = svc_program.read_bytes()
    if hashlib.sha256(raw).hexdigest() != svc_hash.lower():
        raise ValueError('SVC program SHA-256 does not match the supplied identity')
    result, log = install_slice(data, unswap(raw), source_id, spec=spec)
    with destination.open('xb') as output:
        output.write(result)
    if log_path is not None:
        with log_path.open('x', encoding='utf-8') as output:
            output.write('\n'.join(log) + '\n')
    return hashlib.sha256(result).hexdigest(), log


def _read_checked(path, expected_hash, what):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_hash.lower():
        raise ValueError(f'{what} SHA-256 does not match the supplied identity')
    return data


def prepare_graphics(svc_odd, svc_even, out_odd, out_even, svc_program, svc_hash, odd_hash, even_hash, table=None):
    if table is None:
        table = GUILE['table']
    _inside_private(svc_odd, svc_even, out_odd, out_even, svc_program)
    raw = _read_checked(svc_program, svc_hash, 'SVC program')
    odd, even = _read_checked(svc_odd, odd_hash, 'graphics chip'), _read_checked(svc_even, even_hash, 'graphics chip')
    _, _, (first, last) = build_frame_directory(unswap(raw), table)
    images = write_tile_pair(odd, even, first, last)
    for path, image in zip((out_odd, out_even), images):
        with path.open('xb') as output:
            output.write(image)
    return first, last


def prepare_descriptor(source, destination, expected_hash, index, odd_name, even_name):
    _inside_private(source, destination)
    text = source.read_bytes()
    if hashlib.sha256(text).hexdigest() != expected_hash.lower():
        raise ValueError('descriptor SHA-256 does not match the supplied identity')
    result = replace_descriptor_pair(text, index, odd_name, even_name)
    with destination.open('xb') as output:
        output.write(result)
    return hashlib.sha256(result).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('program', help='write the program image with the slice at $30')
    p.add_argument('source', type=Path)
    p.add_argument('destination', type=Path)
    p.add_argument('--sha256', required=True)
    p.add_argument('--svc-program', required=True, type=Path)
    p.add_argument('--svc-sha256', required=True)
    p.add_argument('--source-id', required=True, type=lambda v: int(v, 0),
                   help='the original fighter the rehearsal cloned (templates for unstated values)')
    p.add_argument('--log', type=Path)
    g = sub.add_parser('graphics', help='write the graphics pair that holds the fighter\'s tiles')
    g.add_argument('svc_odd', type=Path)
    g.add_argument('svc_even', type=Path)
    g.add_argument('out_odd', type=Path)
    g.add_argument('out_even', type=Path)
    g.add_argument('--svc-program', required=True, type=Path)
    g.add_argument('--svc-sha256', required=True)
    g.add_argument('--odd-sha256', required=True)
    g.add_argument('--even-sha256', required=True)
    d = sub.add_parser('descriptor', help='swap one graphics pair of a 128 MiB descriptor')
    d.add_argument('source', type=Path)
    d.add_argument('destination', type=Path)
    d.add_argument('--sha256', required=True)
    d.add_argument('--pair', required=True, type=int)
    d.add_argument('--files', required=True, nargs=2)
    args = parser.parse_args()
    try:
        if args.command == 'program':
            digest, log = prepare(args.source, args.destination, args.sha256, args.svc_program,
                                  args.svc_sha256, args.source_id, args.log)
            print(f'Installed the solo slice at ID $30 ({len(log)} log lines); SHA-256 {digest}. Rebuild native code.')
        elif args.command == 'graphics':
            first, last = prepare_graphics(args.svc_odd, args.svc_even, args.out_odd, args.out_even,
                                           args.svc_program, args.svc_sha256, args.odd_sha256, args.even_sha256)
            print(f'Wrote the graphics pair with tiles 0x{first:X}-0x{last:X}.')
        else:
            digest = prepare_descriptor(args.source, args.destination, args.sha256, args.pair, *args.files)
            print(f'Wrote the descriptor; SHA-256 {digest}. Compile it with the player.')
    except (OSError, ValueError) as error:
        print(f'Cannot prepare the solo slice: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
