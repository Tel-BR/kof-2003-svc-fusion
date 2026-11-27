"""Match Import Stage: shared match structures on top of Selection, then one slot.

Takes a program that already carries the Selection Import Stage
(`selection_install.py`), installs the shared match structures once and registers
one Imported Character slot (`$30`, `$31` or `$32`) from its Fighter Declaration.
Nothing is copied from a Template Fighter: every slot entry points at data the
declaration supplies, and a declaration that names a template, leaves a required
routing out or reuses an original fighter's state or routine table is refused.

Ownership:

* Selection owns its storage, its presentation lookups and its frame-bank helper.
  This stage checks them and leaves them as they are. It takes over the six
  frame-bank sites the helper is called from, and falls back to the helper for
  every ID without its own bank, so Group `$2C` keeps the selection bank.
* The shared match setup (once per image) relocates the 37-row tables and the
  fighter-pair matrix to 64 rows, raises the ID guards in front of them, installs
  the per-ID frame-bank readers and the match registry at `$55600`-`$55FFF`.
  Original rows, cells and entries keep their values.
* A slot registration writes the slot's declared resources into the placements
  it declares and fills only that slot's entries: state directory, both routine
  tables, the four palette tables, step directory, frame bank, command list and
  sound routing, its rows in every relocated table, its pair-matrix row and its
  column for original fighters.

The whole placement plan is checked before anything is written: fixed resources
must sit in the free fixed slot space, the frame directory at the start of its own
bank beyond the frame bank, the step directory inside the readable part of that
window, palettes in palette storage, tiles in the Added Space; nothing may overlap
another declared resource or storage owned by Selection or this stage, and every
target byte must be empty. Each frame tile is resolved through the declared tile
ranges before placement. A legacy {first, count} object describes tiles already
at their destination. A list of {source_first, first, count} objects describes
source-to-destination mappings. Any failure prints a diagnostic and publishes nothing.

The native announcer and the 68000 sound table are not touched. The command and
sound lists are registered in this stage's own per-ID tables (`COMMAND_LISTS`,
`SOUND_ROUTES`) for the slot's native readers; no original game code reads those
tables, and the engine's own command directories (`$79872`, `$798F2`) and
command-to-action header (`$B3204`) are left as they are. See ticket 01 of
docs/specs/special-ops-trio-composition for what this leaves open.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

import map_fighter_handlers as handlers  # noqa: E402
import rehearsal_palettes  # noqa: E402
import relocate_action_tables as tables  # noqa: E402
import relocate_frames as frames  # noqa: E402
import selection_install as selection  # noqa: E402
import wire_slot_lookups  # noqa: E402
from selection_install import long, put_long, put_word, word  # noqa: E402

PRIVATE = selection.PRIVATE
PROGRAM_SIZE = selection.PROGRAM_SIZE
SLOTS = (0x30, 0x31, 0x32)
ORIGINAL_IDS = range(0x25)
ID_COUNT = 64

# Match-owned fixed storage, right after the selection's.
AREA, AREA_END = 0x55600, 0x56000
MARKER = AREA
SIGNATURE = b'MATCH-STAGE-V1'
REGISTRY = AREA + 0x10                  # 64 bytes: 1 = slot registered
FRAME_BANKS = REGISTRY + ID_COUNT       # 64 longs: own bank value, 0 = none
COMMAND_LISTS = FRAME_BANKS + 4 * ID_COUNT  # 64 longs: command record list, 0 = none
SOUND_ROUTES = COMMAND_LISTS + 4 * ID_COUNT  # 64 longs: sound request list, 0 = none
CODE = SOUND_ROUTES + 4 * ID_COUNT

# Free fixed space for per-slot resources (unread filler in the stock image).
FIXED_RANGES = ((0x56000, 0x60000),)
FIXED_LIMIT = 0x100000                  # pointers below this are in the fixed area

STATE_DIRECTORY = tables.DIRECTORIES[0][0]   # $704A2, 4 bytes per ID
STATE_ENTRIES = 0x2D1                        # states $000-$2D0
STEP_DIRECTORY = 0x380000                    # long offsets by ID, file = table + offset
DIRECTORY_ENTRIES = 1024                     # frame and step directories: word count, then word offsets
ROUTINE_TABLES = (handlers.TABLE1, handlers.TABLE2)
ROUTINE_DEFAULTS = (handlers.DEFAULT_TABLE1, handlers.DEFAULT_TABLE2)
PALETTE_TABLES = rehearsal_palettes.TABLES
PALETTE_BANK, PALETTE_BANK_END = 0x100000, 0x200000
PALETTE_BYTES = 4 * 16 * 32                  # four variants of 16 palettes
GUARDS = wire_slot_lookups.GUARDS
ADDED_SPACE = (0x80000, 0x100000)
SELECTION_TILES = (0x80000, 0x80000 + len(SLOTS) * 256)

# Relocated tables, in the layout relocate_action_tables.py established.
def relocated_table(index):
    """File offset of relocated 64-row table `index` of relocate_action_tables.TABLES."""
    return tables.DESTINATION + index * tables.ROW_SIZE * tables.ROWS


SMALL_BASE = relocated_table(len(tables.TABLES))


def relocated_small_table(index):
    """File offset of relocated 64-entry table `index` of relocate_action_tables.SMALL_TABLES."""
    return SMALL_BASE + index * 4 * tables.ROWS


WIDE_BASE = relocated_small_table(len(tables.SMALL_TABLES))
MATRIX_BASE = WIDE_BASE + tables.WIDE_ROW_SIZE * tables.ROWS
RELOCATION_END = MATRIX_BASE + tables.NEW_MATRIX_STRIDE * tables.ROWS
ROWS_SIZE = (len(tables.TABLES) * tables.ROW_SIZE + len(tables.SMALL_TABLES) * 4
             + tables.WIDE_ROW_SIZE + 4 * ID_COUNT + 4 * len(ORIGINAL_IDS))

# Frame-bank readers. The selection helper stays the fallback for every ID
# without its own bank; own-bank frame pointers carry their ID in the top byte.
DIRECTORY_SITES = frames.DIRECTORY_SITES
DIRECTORY_CODE = frames.DIRECTORY_CODE
FRAME_LOOKUP_SITES, FRAME_DRAW_SITES = selection.FRAME_SITES[:3], selection.FRAME_SITES[3:]


def _long(value):
    return int(value).to_bytes(4, 'big')


_TABLE_READ = (bytes.fromhex('d040d040') +            # add.w d0,d0 ; add.w d0,d0
               bytes.fromhex('2f09') +                # move.l a1,-(a7)
               bytes.fromhex('43f9') + _long(FRAME_BANKS) +  # lea FRAME_BANKS,a1
               bytes.fromhex('20310000') +            # move.l (a1,d0.w),d0
               bytes.fromhex('225f') +                # movea.l (a7)+,a1
               bytes.fromhex('4a80') +                # tst.l d0
               bytes.fromhex('6606'))                 # bne.s own
_FALLBACK = (bytes.fromhex('4ef9') + _long(selection.BANK_HELPER) +  # jmp selection helper
             bytes.fromhex('4e75'))                   # own: rts
# Bank of the object at a4 (lookup sites).
LOOKUP_CODE = (bytes.fromhex('302c001e') +            # move.w ($1e,a4),d0
               bytes.fromhex('0c40003f') +            # cmpi.w #$3f,d0
               bytes([0x62, len(_TABLE_READ)]) +      # bhi.s fallback
               _TABLE_READ + _FALLBACK)
# Bank of the frame being drawn, from the top byte of ($7a6,a5) (drawer sites).
DRAW_CODE = (bytes.fromhex('202d07a6') +              # move.l ($7a6,a5),d0
             bytes.fromhex('e198') +                  # rol.l #8,d0
             bytes.fromhex('0240003f') +              # andi.w #$3f,d0
             bytes([0x67, len(_TABLE_READ)]) +        # beq.s fallback
             _TABLE_READ + _FALLBACK)
# Directory of the ID in d2 (4 * ID): own banks start their window with it.
_OWN_DIRECTORY = (bytes.fromhex('7000') +             # moveq #0,d0
                  bytes.fromhex('3002') +             # move.w d2,d0
                  bytes.fromhex('ed48') +             # lsl.w #6,d0  (ID << 8)
                  bytes.fromhex('4840') +             # swap d0      (ID << 24)
                  bytes.fromhex('0680') + _long(0x200000) +  # addi.l #$200000,d0
                  bytes.fromhex('2240') +             # movea.l d0,a1
                  bytes.fromhex('201f4e75'))          # move.l (a7)+,d0 ; rts
_SHARED_DIRECTORY = DIRECTORY_CODE + bytes.fromhex('201f4e75')
DIRECTORY_ROUTINE_CODE = (bytes.fromhex('2f00') +     # move.l d0,-(a7)
                          bytes.fromhex('43f9') + _long(FRAME_BANKS) +
                          bytes.fromhex('20312000') +  # move.l (a1,d2.w),d0
                          bytes([0x66, len(_SHARED_DIRECTORY)]) +  # bne.s own
                          _SHARED_DIRECTORY + _OWN_DIRECTORY)
LOOKUP_ROUTINE = CODE
DRAW_ROUTINE = LOOKUP_ROUTINE + len(LOOKUP_CODE)
DIRECTORY_ROUTINE = DRAW_ROUTINE + len(DRAW_CODE)
ROUTINES = LOOKUP_CODE + DRAW_CODE + DIRECTORY_ROUTINE_CODE
JSR, NOP = bytes.fromhex('4eb9'), bytes.fromhex('4e71')
SITE_PATCHES = (*((site, JSR + _long(LOOKUP_ROUTINE)) for site in FRAME_LOOKUP_SITES),
                *((site, JSR + _long(DRAW_ROUTINE)) for site in FRAME_DRAW_SITES),
                *((site, JSR + _long(DIRECTORY_ROUTINE) + NOP * 2) for site in DIRECTORY_SITES))

assert RELOCATION_END == selection.STORAGE[0][0], 'relocated tables must end where selection storage starts'
assert CODE + len(ROUTINES) <= AREA_END


def slot_rows(slot):
    """(address, size, offset in the rows resource) of every relocated row of one slot."""
    rows, offset = [], 0

    def add(address, size):
        nonlocal offset
        rows.append((address, size, offset))
        offset += size

    for index in range(len(tables.TABLES)):
        add(relocated_table(index) + slot * tables.ROW_SIZE, tables.ROW_SIZE)
    for index in range(len(tables.SMALL_TABLES)):
        add(relocated_small_table(index) + slot * 4, 4)
    add(WIDE_BASE + slot * tables.WIDE_ROW_SIZE, tables.WIDE_ROW_SIZE)
    add(MATRIX_BASE + slot * tables.NEW_MATRIX_STRIDE, 4 * ID_COUNT)   # the slot against everyone
    for fighter in ORIGINAL_IDS:                                       # originals against the slot
        add(MATRIX_BASE + fighter * tables.NEW_MATRIX_STRIDE + slot * 4, 4)
    assert offset == ROWS_SIZE
    return rows


# --- shared setup ---------------------------------------------------------------

def _check_table_references(data, relocated):
    """References point at the original tables before the setup, at the relocated ones after."""
    for index, (table, reference) in enumerate(tables.TABLES):
        expected = relocated_table(index) if relocated else table
        if long(data, reference) != expected:
            raise ValueError(f'unexpected table reference at 0x{reference:X}')
    for index, (table, references) in enumerate(tables.SMALL_TABLES):
        expected = relocated_small_table(index) if relocated else table
        for reference in references:
            if long(data, reference) != expected:
                raise ValueError(f'unexpected table reference at 0x{reference:X}')
    if long(data, tables.WIDE_REFERENCE) != (WIDE_BASE if relocated else tables.WIDE_TABLE):
        raise ValueError(f'unexpected table reference at 0x{tables.WIDE_REFERENCE:X}')
    for reference in tables.MATRIX_REFERENCES:
        if long(data, reference) != (MATRIX_BASE if relocated else tables.MATRIX):
            raise ValueError(f'unexpected matrix reference at 0x{reference:X}')
    stride = tables.NEW_MATRIX_STRIDE if relocated else tables.OLD_MATRIX_STRIDE
    for immediate in tables.MATRIX_STRIDES:
        if word(data, immediate) != stride:
            raise ValueError(f'unexpected matrix stride at 0x{immediate:X}')
    for immediate, old, new in GUARDS:
        if data[immediate - 2:immediate] != bytes.fromhex('0c40') or word(data, immediate) != (new if relocated else old):
            raise ValueError(f'unexpected ID guard at 0x{immediate - 2:X}')


def _check_shared(data):
    if data[CODE:CODE + len(ROUTINES)] != ROUTINES:
        raise ValueError(f'unexpected match routines at 0x{CODE:X}')
    for site, patch in SITE_PATCHES:
        if data[site:site + len(patch)] != patch:
            raise ValueError(f'unexpected match hook at 0x{site:X}')
    _check_table_references(data, relocated=True)
    if any(flag not in (0, 1) for flag in data[REGISTRY:REGISTRY + ID_COUNT]):
        raise ValueError('match registry is corrupt')


def install_shared(program: bytes) -> tuple[bytes, bool]:
    """Install the shared match structures once; return the image and whether it changed."""
    installed = program[MARKER:MARKER + len(SIGNATURE)] == SIGNATURE
    # Before this stage the frame-bank sites still call the selection helper;
    # afterwards they call this stage's readers, which fall back to that helper.
    selection.check_installed(program, frame_sites=not installed)
    if installed:
        _check_shared(program)
        return program, False
    for site in DIRECTORY_SITES:
        if program[site:site + len(DIRECTORY_CODE)] != DIRECTORY_CODE:
            raise ValueError(f'unexpected frame directory code at 0x{site:X}')
    if program[AREA:AREA_END] != b'\xff' * (AREA_END - AREA):
        raise ValueError(f'match storage at 0x{AREA:X} is not empty')
    if program[tables.DESTINATION:RELOCATION_END] != b'\xff' * (RELOCATION_END - tables.DESTINATION):
        raise ValueError(f'relocation space at 0x{tables.DESTINATION:X} is not empty')
    _check_table_references(program, relocated=False)

    result = bytearray(program)
    # Old indexed reads are preserved, including those beyond the original 37 rows.
    for index, (table, reference) in enumerate(tables.TABLES):
        relocated = relocated_table(index)
        result[relocated:relocated + tables.ROW_SIZE * tables.ROWS] = program[table:table + tables.ROW_SIZE * tables.ROWS]
        put_long(result, reference, relocated)
    for index, (table, references) in enumerate(tables.SMALL_TABLES):
        relocated = relocated_small_table(index)
        result[relocated:relocated + 4 * tables.ROWS] = program[table:table + 4 * tables.ROWS]
        for reference in references:
            put_long(result, reference, relocated)
    result[WIDE_BASE:MATRIX_BASE] = program[tables.WIDE_TABLE:tables.WIDE_TABLE + tables.WIDE_ROW_SIZE * tables.ROWS]
    put_long(result, tables.WIDE_REFERENCE, WIDE_BASE)
    for row in range(tables.ROWS):
        old = tables.MATRIX + row * tables.OLD_MATRIX_STRIDE
        new = MATRIX_BASE + row * tables.NEW_MATRIX_STRIDE
        result[new:new + tables.NEW_MATRIX_STRIDE] = program[old:old + tables.NEW_MATRIX_STRIDE]
    for reference in tables.MATRIX_REFERENCES:
        put_long(result, reference, MATRIX_BASE)
    for immediate in tables.MATRIX_STRIDES:
        put_word(result, immediate, tables.NEW_MATRIX_STRIDE)
    for immediate, _, new in GUARDS:
        put_word(result, immediate, new)

    result[REGISTRY:CODE] = bytes(CODE - REGISTRY)
    result[CODE:CODE + len(ROUTINES)] = ROUTINES
    for site, patch in SITE_PATCHES:
        result[site:site + len(patch)] = patch
    result[MARKER:MARKER + len(SIGNATURE)] = SIGNATURE
    return bytes(result), True


# --- slot declaration -----------------------------------------------------------

FIXED_RESOURCES = ('state', 'routines_1', 'routines_2', 'commands', 'sound')
REQUIRED = (*FIXED_RESOURCES, 'frames', 'steps', 'palettes', 'rows', 'tiles')
TEMPLATE_KEYS = ('template', 'template_id', 'template_fighter')
ROUTINE_NAMES = ('routines_1', 'routines_2')


def _number(value, what):
    try:
        return int(value, 0) if isinstance(value, str) else int(value)
    except (TypeError, ValueError):
        raise ValueError(f'{what} must be a number') from None


def _span(start, end):
    return f'0x{start:X}-0x{end:X}'


def _check_template_free(node, path='declaration'):
    if isinstance(node, dict):
        for key, value in node.items():
            if key.lower() in TEMPLATE_KEYS:
                raise ValueError(f'{path} names {key!r}: Template Fighter data is not accepted')
            _check_template_free(value, f'{path}.{key}')
    elif isinstance(node, list):
        for value in node:
            _check_template_free(value, path)


def load_declaration(path: Path):
    """Read a Fighter Declaration and its resource files; refuse anything incomplete."""
    declaration = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(declaration, dict):
        raise ValueError('a declaration is a JSON object')
    _check_template_free(declaration)
    unknown = set(declaration) - {'slot_id', 'fighter', 'resources'}
    if unknown:
        raise ValueError(f'unknown declaration field {sorted(unknown)[0]!r}')
    slot = _number(declaration.get('slot_id'), 'slot_id')
    if slot not in SLOTS:
        raise ValueError(f'unsupported match slot ${slot:02X}; expected $30, $31 or $32')
    resources = declaration.get('resources') or {}
    for name in REQUIRED:
        if name not in resources:
            raise ValueError(f'missing required slot routing: {name}')
    unknown = set(resources) - set(REQUIRED)
    if unknown:
        raise ValueError(f'unknown slot resource {sorted(unknown)[0]!r}')
    blobs = {}
    for name in REQUIRED:
        if name == 'tiles':
            continue
        file = (path.parent / resources[name]['file']).resolve(strict=True)
        if not file.is_relative_to(PRIVATE.resolve()):
            raise ValueError('declared resource files must stay under private/')
        blobs[name] = file.read_bytes()
    return slot, str(declaration.get('fighter', '')), resources, blobs


def _pointer_list(blob, table, problem, count=None):
    """Long pointers to fixed-area routines; `problem` names a bad entry in diagnostics."""
    if len(blob) % 4 or not blob:
        raise ValueError(f'{table} must be a list of long pointers')
    entries = [long(blob, i) for i in range(0, len(blob), 4)]
    if count is not None and len(entries) != count:
        raise ValueError(f'{table} must have {count} entries, not {len(entries)}')
    for index, pointer in enumerate(entries):
        if not pointer or pointer % 2 or pointer >= FIXED_LIMIT:
            raise ValueError(f'{problem}: entry ${index:03X} is not a fixed-area routine')
    return entries


def _directory(blob, name):
    if len(blob) < 4:
        raise ValueError(f'{name} directory is truncated')
    count = word(blob, 0)
    if not 0 < count <= DIRECTORY_ENTRIES:
        raise ValueError(f'{name} directory has an invalid entry count')
    if 2 * count > len(blob):
        raise ValueError(f'{name} directory is truncated')
    for index in range(count):
        offset = 2 * word(blob, 2 * index)
        if offset < 2 * count or offset >= len(blob):
            raise ValueError(f'{name} directory entry {index} points outside the resource')
    return count


def _validate_contents(blobs):
    counts = {'state_entries': len(_pointer_list(blobs['state'], 'state table', 'incomplete state routing',
                                                 STATE_ENTRIES)),
              'routine_entries': [len(_pointer_list(blobs[name], name, f'invalid {name} routing'))
                                  for name in ROUTINE_NAMES]}
    commands = blobs['commands']
    if len(commands) < 4 or (len(commands) - 4) % 12 or commands[-4:] != b'\xff' * 4 or any(
            commands[i:i + 4] == b'\xff' * 4 for i in range(0, len(commands) - 4, 12)):
        raise ValueError('command list must be 12-byte records ending with $FFFFFFFF')
    counts['command_records'] = (len(commands) - 4) // 12
    sound = blobs['sound']
    requests = [word(sound, i) for i in range(0, len(sound) - 2, 2)]
    if len(sound) < 4 or len(sound) % 2 or word(sound, len(sound) - 2) != 0xFFFF or any(
            request in (0, 0xFFFF) for request in requests):
        raise ValueError('sound routing must list at least one request and end with $FFFF')
    counts['sound_requests'] = len(requests)
    counts['frames'] = _directory(blobs['frames'], 'frame')
    counts['steps'] = _directory(blobs['steps'], 'step')
    if len(blobs['palettes']) != PALETTE_BYTES:
        raise ValueError(f'palettes must be {PALETTE_BYTES} bytes (4 variants of 16 palettes)')
    counts['palettes'] = PALETTE_BYTES // 32
    if len(blobs['rows']) != ROWS_SIZE:
        raise ValueError(f'rows must be {ROWS_SIZE} bytes')
    return counts


class Placement(NamedTuple):
    name: str
    kind: str      # fixed, banked or palette
    start: int     # program file offsets, end exclusive
    end: int


def _plan(resources, blobs):
    """Every declared placement, checked against the range its kind allows."""
    plan = []
    for name in FIXED_RESOURCES:
        start = _number(resources[name].get('at'), f'{name} placement')
        end = start + len(blobs[name])
        if start % 2 or not any(low <= start and end <= high for low, high in FIXED_RANGES):
            raise ValueError(f'{name!r} at {_span(start, end)} is outside the fixed slot space '
                             + ', '.join(_span(*r) for r in FIXED_RANGES))
        plan.append(Placement(name, 'fixed', start, end))
    bank = _number(resources['frames'].get('bank'), 'frames bank')
    if bank % 2 or bank < frames.FRAME_BANK_END:
        raise ValueError(f'frame bank 0x{bank:X} must be even and start after the original frame bank '
                         f'(0x{frames.FRAME_BANK_END:X} or later)')
    window = (bank, bank + frames.WINDOW_DATA)
    if len(blobs['frames']) > frames.WINDOW_DATA or bank + len(blobs['frames']) > PROGRAM_SIZE:
        raise ValueError(f'frame directory does not fit the readable window of bank 0x{bank:X}')
    plan.append(Placement('frames', 'banked', bank, bank + len(blobs['frames'])))
    start = _number(resources['steps'].get('at'), 'steps placement')
    end = start + len(blobs['steps'])
    if start % 2 or not (window[0] <= start and end <= min(window[1], PROGRAM_SIZE)):
        raise ValueError(f"'steps' must lie in the readable window {_span(*window)} of the slot's frame bank")
    plan.append(Placement('steps', 'banked', start, end))
    index = _number(resources['palettes'].get('index'), 'palette index')
    start = PALETTE_BANK + index * 32
    end = start + len(blobs['palettes'])
    if index < 0 or end > PALETTE_BANK_END:
        raise ValueError(f"'palettes' at index 0x{index:X} is outside palette storage")
    plan.append(Placement('palettes', 'palette', start, end))
    return plan, bank, index


class GraphicsRange(NamedTuple):
    source_first: int
    first: int
    count: int


def _tile_ranges(tiles: object) -> tuple[list[GraphicsRange], dict | list[dict]]:
    legacy = isinstance(tiles, dict)
    declarations = [tiles] if legacy else tiles
    if not isinstance(declarations, list) or not declarations:
        raise ValueError('tiles must declare at least one graphics range')
    ranges, metadata = [], []
    for index, item in enumerate(declarations):
        if not isinstance(item, dict):
            raise ValueError(f'tiles[{index}] must be a graphics range object')
        for field in ('first', 'count', 'source_first'):
            if field in item and type(item[field]) not in (int, str):
                raise ValueError(f'tiles[{index}].{field} must be an integer')
        first = _number(item.get('first'), 'first tile')
        count = _number(item.get('count'), 'tile count')
        end = first + count
        if count <= 0 or not (ADDED_SPACE[0] <= first and end <= ADDED_SPACE[1]):
            raise ValueError(f'tile range {_span(first, end)} is outside the Added Space')
        if first < SELECTION_TILES[1] and SELECTION_TILES[0] < end:
            raise ValueError(f'tile range {_span(first, end)} overlaps the selection tiles {_span(*SELECTION_TILES)}')
        source = _number(item.get('source_first', first if legacy else None), 'first source tile')
        if source < 0 or source + count > ADDED_SPACE[1]:
            raise ValueError(f'source tile range {_span(source, source + count)} is outside the 20-bit tile space')
        ranges.append(GraphicsRange(source, first, count))
        entry = {'first': hex(first), 'count': count}
        if not legacy or 'source_first' in item:
            entry['source_first'] = hex(source)
        metadata.append(entry)
    return ranges, metadata[0] if legacy else metadata


def _resolve_tile(ranges: list[GraphicsRange], reference: int, tile: int) -> int:
    matches = [item for item in ranges if item.source_first <= tile < item.source_first + item.count]
    if len(matches) != 1:
        problem = 'ambiguous graphics range' if matches else 'no declared graphics range'
        raise ValueError(f'tile {reference} (0x{tile:X}): {problem}')
    item = matches[0]
    return item.first + tile - item.source_first


def _resolve_frames(blob: bytes, count: int, ranges: list[GraphicsRange]) -> bytes:
    offsets = [2 * word(blob, index * 2) for index in range(count)]
    first_entries: dict[int, int] = {}
    for index, offset in enumerate(offsets):
        first_entries.setdefault(offset, index)
    starts = sorted(first_entries)
    resolved = bytearray(blob[:2 * count])
    mapped_offsets: dict[int, int] = {}
    for start, end in zip(starts, [*starts[1:], len(blob)]):
        index = first_entries[start]
        if len(resolved) // 2 > 0xFFFF:
            raise ValueError(f'frame {index}: resolved offset exceeds the directory word limit')
        mapped_offsets[start] = len(resolved) // 2
        try:
            record = frames.remap_frame(blob[start:end], lambda ref, tile: _resolve_tile(ranges, ref, tile))
        except ValueError as error:
            raise ValueError(f'frame {index}: {error}') from None
        resolved.extend(record)
    for index, offset in enumerate(offsets):
        put_word(resolved, 2 * index, mapped_offsets[offset])
    return bytes(resolved)


def _check_tile_placements(ranges: list[GraphicsRange]) -> None:
    ordered = sorted(enumerate(ranges), key=lambda entry: entry[1].first)
    for (index, item), (other_index, other) in zip(ordered, ordered[1:]):
        end = item.first + item.count
        if other.first < end:
            raise ValueError(f'tiles[{index}] destination {_span(item.first, end)} overlaps '
                             f'tiles[{other_index}] destination {_span(other.first, other.first + other.count)}')


OWNERS = (*((start, end, 'selection storage') for start, end in selection.STORAGE),
          (AREA, AREA_END, 'match storage'),
          (tables.DESTINATION, RELOCATION_END, 'relocated match tables'))


def _check_placements(data, plan):
    for item in plan:
        for low, high, owner in OWNERS:
            if item.start < high and low < item.end:
                raise ValueError(f'{item.name!r} ({_span(item.start, item.end)}) overlaps {owner} ({_span(low, high)})')
    ordered = sorted(plan, key=lambda item: item.start)
    for item, other in zip(ordered, ordered[1:]):
        if other.start < item.end:
            raise ValueError(f'{item.name!r} ({_span(item.start, item.end)}) overlaps '
                             f'{other.name!r} ({_span(other.start, other.end)})')
    for item in plan:
        if data[item.start:item.end] != b'\xff' * (item.end - item.start):
            raise ValueError(f'{item.name!r} at {_span(item.start, item.end)} is not empty')


def _check_not_borrowed(data, blobs):
    state = blobs['state']
    for fighter in ORIGINAL_IDS:
        pointer = long(data, STATE_DIRECTORY + 4 * fighter)
        if pointer + len(state) <= len(data) and data[pointer:pointer + len(state)] == state:
            raise ValueError(f'state table copies the state table of original fighter ${fighter:02X}')
    for name, table, default in zip(ROUTINE_NAMES, ROUTINE_TABLES, ROUTINE_DEFAULTS):
        blob = blobs[name]
        for fighter in ORIGINAL_IDS:
            pointer = long(data, table + 4 * fighter)
            if pointer != default and pointer + len(blob) <= len(data) and data[pointer:pointer + len(blob)] == blob:
                raise ValueError(f'{name} copies the routine table of original fighter ${fighter:02X}')


def register_slot(program: bytes, slot, fighter, resources, blobs):
    """Fill one slot of a program with the shared match setup; return (image, metadata)."""
    if program[MARKER:MARKER + len(SIGNATURE)] != SIGNATURE:
        raise ValueError('install the shared match structures first')
    if program[REGISTRY + slot]:
        raise ValueError(f'slot ${slot:02X} is already registered')
    counts = _validate_contents(blobs)
    ranges, tiles = _tile_ranges(resources['tiles'])
    blobs = {**blobs, 'frames': _resolve_frames(blobs['frames'], counts['frames'], ranges)}
    _check_tile_placements(ranges)
    plan, bank, palette_index = _plan(resources, blobs)
    _check_placements(program, plan)
    _check_not_borrowed(program, blobs)
    for table, default in zip(ROUTINE_TABLES, ROUTINE_DEFAULTS):
        if long(program, table + 4 * slot) != default:
            raise ValueError(f'routine table 0x{table:X} already has an entry for ${slot:02X}')
    for table in (FRAME_BANKS, COMMAND_LISTS, SOUND_ROUTES):
        if long(program, table + 4 * slot):
            raise ValueError(f'match table 0x{table:X} already has an entry for ${slot:02X}')

    result = bytearray(program)
    placed = {item.name: item.start for item in plan}
    for item in plan:
        result[item.start:item.end] = blobs[item.name]
    put_long(result, STATE_DIRECTORY + 4 * slot, placed['state'])
    for table, name in zip(ROUTINE_TABLES, ROUTINE_NAMES):
        put_long(result, table + 4 * slot, placed[name])
    for variant, table in enumerate(PALETTE_TABLES):
        put_word(result, table + 2 * slot, palette_index + 16 * variant)
    put_long(result, STEP_DIRECTORY + 4 * slot, placed['steps'] - STEP_DIRECTORY)
    put_long(result, FRAME_BANKS + 4 * slot, bank - frames.BANK_VALUE_BASE)
    put_long(result, COMMAND_LISTS + 4 * slot, placed['commands'])
    put_long(result, SOUND_ROUTES + 4 * slot, placed['sound'])
    rows = blobs['rows']
    for address, size, offset in slot_rows(slot):
        result[address:address + size] = rows[offset:offset + size]
    result[REGISTRY + slot] = 1
    metadata = {
        'stage': 'match', 'slot_id': f'${slot:02X}', 'fighter': fighter,
        'resources': [{'name': item.name, 'kind': item.kind, 'start': hex(item.start), 'end': hex(item.end)}
                      for item in sorted(plan, key=lambda item: item.start)],
        'tiles': tiles, 'counts': counts, 'visual_acceptance': False,
    }
    return bytes(result), metadata


def prepare(program: bytes, declaration: Path):
    slot, fighter, resources, blobs = load_declaration(declaration)
    shared, installed = install_shared(program)
    result, metadata = register_slot(shared, slot, fighter, resources, blobs)
    metadata = {'input_sha256': hashlib.sha256(program).hexdigest(),
                'program_sha256': hashlib.sha256(result).hexdigest(),
                'shared_installed_now': installed, **metadata}
    return result, metadata


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--program', type=Path, required=True,
                        help='program with the Selection Import Stage (and optionally earlier match slots)')
    parser.add_argument('--declaration', type=Path, required=True, help='Fighter Declaration (JSON)')
    parser.add_argument('--output', type=Path, required=True, help='new directory for program.bin and metadata.json')
    args = parser.parse_args(argv)
    try:
        private = PRIVATE.resolve(strict=True)
        paths = (args.program.resolve(strict=True), args.declaration.resolve(strict=True), args.output.resolve())
        if not all(path.is_relative_to(private) for path in paths):
            raise ValueError('all inputs and outputs must stay under private/')
        if args.output.exists():
            raise ValueError(f'output {args.output} already exists; choose a new directory')
        program = args.program.read_bytes()
        if len(program) != PROGRAM_SIZE:
            raise ValueError('expected a 9 MiB CPU-order KOF 2003 program')
        result, metadata = prepare(program, args.declaration)
        # Publish only after every check passed.
        args.output.mkdir(parents=True)
        (args.output / 'program.bin').write_bytes(result)
        (args.output / 'metadata.json').write_text(json.dumps(metadata, indent=2, sort_keys=True) + '\n')
    except (OSError, ValueError) as error:
        print(f'Cannot register match slot: {error}', file=sys.stderr)
        return 1
    print(json.dumps({'program_sha256': metadata['program_sha256'], 'slot_id': metadata['slot_id']}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
