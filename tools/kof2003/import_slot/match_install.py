"""Match Import Stage: register one slot or compose the trio on top of Selection.

Takes a program that already carries the Selection Import Stage
(`selection_install.py`), installs the shared match structures once and registers
the requested Imported Character slots from their Fighter Declarations. Passing
all three slots (`$30`, `$31` and `$32`) also registers their round intros.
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
from tempfile import TemporaryDirectory
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

import map_fighter_handlers as handlers  # noqa: E402
import rehearsal_palettes  # noqa: E402
import relocate_action_tables as tables  # noqa: E402
import relocate_frames as frames  # noqa: E402
import round_intro  # noqa: E402
import selection_install as selection  # noqa: E402
import special_moves
import special_scripts  # noqa: E402
import stage_guard  # noqa: E402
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
UNUSED_REFERENCE_ID = 0x3F                   # native default for state, step and palette entries
GUARDS = wire_slot_lookups.GUARDS
ADDED_SPACE = (0x80000, 0x100000)
SELECTION_TILES = (0x80000, 0x80000 + len(SLOTS) * 256)
# Universal per-fighter voice dispatcher ($018E6E, sound words $3100..$310F).
# Stock ROM caps fighter IDs at $24; relocating the 16 word tables to 64 entries lets
# imported fighters supply Route F words (e.g. $3106/$310F final K.O. scream, $3103/$3104 hit voices)
# without touching 271-v1c.v1, 271-v2c.v2, 271-m1c.m1, or the stock $016CC2 sound table.
VOICE_DISPATCH_CAP = 0x018E96                # immediate of cmpi.w #$0024, d0
VOICE_POINTER_TABLE = 0x018EAA               # 16 long pointers ($3100..$310F)
VOICE_SLOTS = 16
VOICE_TABLE_DEST = 0x0BA300                  # 16 x 64 words (0x800 bytes), after stage_guard.AREA_END
# $7100/$7101 (light/heavy normals) play swing $3014, then row 0/1 ($3100/$3101) for the fighter ($018E6E).
VOICE_SLOT_ATTACK_LIGHT = 0                  # $3100: light attack voice, after the $7100 swing
VOICE_SLOT_ATTACK_HEAVY = 1                  # $3101: heavy attack voice, after the $7101 swing
VOICE_SLOT_HIT_LIGHT = 2                     # $3102: light hit-reaction voice ($3004 -> $018B2A)
VOICE_SLOT_HIT_HEAVY = 3                     # $3103: heavy hit-reaction / DOWN voice ($3005 -> $018B72)
VOICE_SLOT_HIT_HARD = 4                      # $3104: hard / launch hit-reaction voice ($3006 -> $018BBA)
VOICE_SLOT_KO = 6                            # $3106: round-ending final K.O. scream ($0194E8/$019528)
VOICE_SLOT_KO_ALT = 15                       # $310F: round-ending final K.O. scream on state $0DD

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

# All three Selection slots can be reserves even while only one active intro is ready.
STANDBY_IDS = AREA_END - ID_COUNT

assert RELOCATION_END == selection.STORAGE[0][0], 'relocated tables must end where selection storage starts'
assert CODE + len(ROUTINES) <= STANDBY_IDS


class ActionEntry(NamedTuple):
    name: str
    address: int
    source: int
    size: int
    offset: int


def _action_entries(slot):
    entries, offset = [], 0

    def add(name, address, source, size):
        nonlocal offset
        entries.append(ActionEntry(name, address, source, size, offset))
        offset += size

    for index, (original, _) in enumerate(tables.TABLES):
        row = slot * tables.ROW_SIZE
        add(f'fight action table {index}', relocated_table(index) + row, original + row, tables.ROW_SIZE)
    for index, (original, _) in enumerate(tables.SMALL_TABLES):
        add(f'small action table {index}', relocated_small_table(index) + slot * 4, original + slot * 4, 4)
    row = slot * tables.WIDE_ROW_SIZE
    add('wide action table', WIDE_BASE + row, tables.WIDE_TABLE + row, tables.WIDE_ROW_SIZE)
    add('pair matrix row', MATRIX_BASE + slot * tables.NEW_MATRIX_STRIDE,
        tables.MATRIX + slot * tables.OLD_MATRIX_STRIDE, 4 * ID_COUNT)
    for fighter in ORIGINAL_IDS:
        add(f'pair matrix entry for original fighter ${fighter:02X}',
            MATRIX_BASE + fighter * tables.NEW_MATRIX_STRIDE + slot * 4,
            tables.MATRIX + fighter * tables.OLD_MATRIX_STRIDE + slot * 4, 4)
    assert offset == ROWS_SIZE
    return entries


def slot_rows(slot):
    """(address, size, offset in the rows resource) of every relocated row of one slot."""
    return [(item.address, item.size, item.offset) for item in _action_entries(slot)]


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
    special_moves.install_shared(bytearray(data), COMMAND_LISTS)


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
    special_moves.install_shared(result, COMMAND_LISTS)
    result[MARKER:MARKER + len(SIGNATURE)] = SIGNATURE
    return bytes(result), True


# --- slot declaration -----------------------------------------------------------

FIXED_RESOURCES = ('state', 'routines_1', 'routines_2', 'commands', 'sound')
REQUIRED = (*FIXED_RESOURCES, 'frames', 'steps', 'palettes', 'rows', 'tiles')
# Specials (specials ticket 01): stubs, projectile states and the special-move root, in fixed space.
OPTIONAL_FIXED = ('specials',)
PROJECTILE_STATE_TABLE = special_moves.ss.PROJECTILE_STATES   # 64 longs, entries $25-$3F share a default
EFFECT_STATE_TABLE = special_moves.ss.EFFECT_STATES           # 64 longs, entries $25-$3F share a default
TEMPLATE_KEYS = ('template', 'template_id', 'template_fighter')
ROUTINE_NAMES = ('routines_1', 'routines_2')


def _number(value, what):
    if type(value) is int:
        return value
    if isinstance(value, str):
        try:
            return int(value, 0)
        except ValueError:
            pass
    raise ValueError(f'{what} must be an integer')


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


class FighterDeclaration(NamedTuple):
    slot: int
    fighter: str
    resources: dict
    blobs: dict[str, bytes]
    sha256: str


def load_declaration(path: Path) -> FighterDeclaration:
    """Read a Fighter Declaration and its resource files; refuse anything incomplete."""
    content = path.read_bytes()
    declaration = json.loads(content.decode('utf-8'))
    if not isinstance(declaration, dict):
        raise ValueError('a declaration is a JSON object')
    slot = _number(declaration.get('slot_id'), 'slot_id')
    if slot not in SLOTS:
        raise ValueError(f'unsupported match slot ${slot:02X}; expected $30, $31 or $32')
    try:
        _check_template_free(declaration)
        unknown = set(declaration) - {'slot_id', 'fighter', 'resources'}
        if unknown:
            raise ValueError(f'unknown declaration field {sorted(unknown)[0]!r}')
        resources = declaration.get('resources', {})
        blobs = _read_resources(path, resources)
    except (OSError, ValueError) as error:
        raise ValueError(f'slot ${slot:02X}: {error}') from None
    return FighterDeclaration(slot, str(declaration.get('fighter', '')), resources, blobs,
                              hashlib.sha256(content).hexdigest())


def _read_resources(path, resources):
    if not isinstance(resources, dict):
        raise ValueError('resources must be a JSON object')
    for name in REQUIRED:
        if name not in resources:
            raise ValueError(f'missing required slot routing: {name}')
    unknown = set(resources) - set(REQUIRED) - set(OPTIONAL_FIXED)
    if unknown:
        raise ValueError(f'unknown slot resource {sorted(unknown)[0]!r}')
    blobs = {}
    for name in (*REQUIRED, *(name for name in OPTIONAL_FIXED if name in resources)):
        if name == 'tiles':
            continue
        item = resources[name]
        if not isinstance(item, dict) or not isinstance(item.get('file'), str) or not item['file']:
            raise ValueError(f'{name} must specify a resource file')
        try:
            file = (path.parent / item['file']).resolve(strict=True)
            if not file.is_relative_to(PRIVATE.resolve()):
                raise ValueError(f'{name}: declared resource files must stay under private/')
            blobs[name] = file.read_bytes()
        except OSError as error:
            raise ValueError(f'{name}: {error}') from None
    return blobs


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


def _validate_contents(blobs, *, silent_sound=False):
    counts = {'state_entries': len(_pointer_list(blobs['state'], 'state table', 'incomplete state routing',
                                                 STATE_ENTRIES)),
              'routine_entries': [len(_pointer_list(blobs[name], name, f'invalid {name} routing'))
                                  for name in ROUTINE_NAMES]}
    counts['command_records'] = _command_records(blobs['commands'])
    sound = blobs['sound']
    requests = [word(sound, i) for i in range(0, len(sound) - 2, 2)]
    if not isinstance(silent_sound, bool):
        raise ValueError('sound.silent must be a boolean')
    if silent_sound:
        if sound != b'\xff\xff':
            raise ValueError('silent sound routing must contain only the $FFFF terminator')
    elif len(sound) < 4 or len(sound) % 2 or not sound.endswith(b'\xff\xff') or any(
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


def _record_list(blob, at, what):
    count = 0
    while True:
        if at + 4 > len(blob):
            raise ValueError(f'{what} does not end with $FFFFFFFF')
        if blob[at:at + 4] == b'\xff' * 4:
            return count
        at += 12
        count += 1


def _command_records(commands):
    """No commands ($FFFFFFFF), or an own directory (special_moves.command_directory)."""
    if commands == b'\xff' * 4:
        return 0
    if len(commands) < 6:
        raise ValueError('command directory is truncated')
    main, cancel, cancels = word(commands, 0), word(commands, 2), word(commands, 4)
    if main < 6 or main + 2 * special_moves.POSTURES > len(commands) or (cancels and not cancel):
        raise ValueError('command directory has an invalid header')
    lists = {main + word(commands, main + 2 * posture) for posture in range(special_moves.POSTURES)}
    lists |= {cancel + word(commands, cancel + 2 * index) for index in range(cancels)}
    return sum(_record_list(commands, at, 'a command list') for at in sorted(lists))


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
    for name in OPTIONAL_FIXED:
        if name not in resources:
            continue
        start = _number(resources[name].get('at'), f'{name} placement')
        end = start + len(blobs[name])
        if start % 2 or not any(low <= start and end <= high for low, high in FIXED_RANGES):
            raise ValueError(f'{name!r} at {_span(start, end)} is outside the fixed slot space')
        for key in ('root', 'projectile_states', 'effect_states'):
            if key == 'effect_states' and key not in resources[name]:
                continue
            address = _number(resources[name].get(key), f'{name}.{key}')
            if not start <= address < end or address % 2:
                raise ValueError(f'{name}.{key} 0x{address:X} is outside the specials resource')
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
          (STEP_DIRECTORY, STEP_DIRECTORY + 4 * ID_COUNT, 'shared step directory'),
          (AREA, AREA_END, 'match storage'),
          (tables.DESTINATION, RELOCATION_END, 'relocated match tables'))


def _check_overlaps(reservations):
    ordered = sorted(reservations)
    for (start, end, owner), (other_start, other_end, other_owner) in zip(ordered, ordered[1:]):
        if other_start < end:
            raise ValueError(f'{owner} ({_span(start, end)}) overlaps '
                             f'{other_owner} ({_span(other_start, other_end)})')


def _check_placements(plan):
    for item in plan:
        for low, high, owner in OWNERS:
            if item.start < high and low < item.end:
                raise ValueError(f'{item.name!r} ({_span(item.start, item.end)}) overlaps {owner} ({_span(low, high)})')
    _check_overlaps((item.start, item.end, repr(item.name)) for item in plan)


def _check_original_palettes(program, index):
    variant_size = PALETTE_BYTES // (32 * len(PALETTE_TABLES))
    end = index + variant_size * len(PALETTE_TABLES)
    for fighter in ORIGINAL_IDS:
        for variant, table in enumerate(PALETTE_TABLES):
            original = word(program, table + 2 * fighter)
            if index < original + variant_size and original < end:
                raise ValueError(f"'palettes' at indices {_span(index, end)} overlaps original fighter "
                                 f'${fighter:02X} palette variant {variant} '
                                 f'({_span(original, original + variant_size)})')


def _check_not_borrowed(data, blobs, round_lifecycle):
    state = blobs['state']
    # The round lifecycle requires common handlers at these three indices.
    # Substituting them alone must not disguise a copy of an original table.
    spans = ((4, 4 * round_intro.INTRO_STATE), (4 * (round_intro.STANDBY_STATE + 1), len(state)))
    state_spans = spans if round_lifecycle else ((0, len(state)),)
    for fighter in ORIGINAL_IDS:
        pointer = long(data, STATE_DIRECTORY + 4 * fighter)
        if pointer + len(state) <= len(data) and all(
                data[pointer + start:pointer + end] == state[start:end] for start, end in state_spans):
            raise ValueError(f'state table copies the state table of original fighter ${fighter:02X}')
    for name, table, default in zip(ROUTINE_NAMES, ROUTINE_TABLES, ROUTINE_DEFAULTS):
        blob = blobs[name]
        for fighter in ORIGINAL_IDS:
            pointer = long(data, table + 4 * fighter)
            if pointer != default and pointer + len(blob) <= len(data) and data[pointer:pointer + len(blob)] == blob:
                raise ValueError(f'{name} copies the routine table of original fighter ${fighter:02X}')


class SlotPlan(NamedTuple):
    slot: int
    writes: list[tuple[Placement, bytes]]
    tile_ranges: list[GraphicsRange]
    frame_window: tuple[int, int]
    step_end: int
    metadata: dict
    attached_contact_wait: bool = False


def _check_empty_storage(program: bytes, plan: SlotPlan) -> None:
    for item, _ in plan.writes:
        if item.kind != 'table' and program[item.start:item.end] != b'\xff' * (item.end - item.start):
            raise ValueError(f'slot ${plan.slot:02X}: {item.name!r} at {_span(item.start, item.end)} is not empty')


def _slot_table_writes(program, slot, placed, bank, palette_index, rows, specials=None):
    entries = []

    def entry(name, address, value, expected, size=4):
        if int.from_bytes(program[address:address + size], 'big') != expected:
            raise ValueError(f'{name} at 0x{address:X} already has an unexpected entry for ${slot:02X}')
        entries.append((Placement(name, 'table', address, address + size), value.to_bytes(size, 'big')))

    entry('state directory', STATE_DIRECTORY + 4 * slot, placed['state'],
          long(program, STATE_DIRECTORY + 4 * UNUSED_REFERENCE_ID))
    for table, name, default in zip(ROUTINE_TABLES, ROUTINE_NAMES, ROUTINE_DEFAULTS):
        entry(name + ' table', table + 4 * slot, placed[name], default)
    for variant, table in enumerate(PALETTE_TABLES):
        entry(f'palette table {variant}', table + 2 * slot, palette_index + 16 * variant,
              word(program, table + 2 * UNUSED_REFERENCE_ID), size=2)
    relative_steps = (placed['steps'] - STEP_DIRECTORY) & 0xFFFFFFFF
    entry('step directory', STEP_DIRECTORY + 4 * slot, relative_steps,
          long(program, STEP_DIRECTORY + 4 * UNUSED_REFERENCE_ID))
    entry('frame bank table', FRAME_BANKS + 4 * slot, bank - frames.BANK_VALUE_BASE, 0)
    entry('command table', COMMAND_LISTS + 4 * slot, placed['commands'], 0)
    entry('sound table', SOUND_ROUTES + 4 * slot, placed['sound'], 0)
    if specials is not None:
        entry('special-move root', special_moves.SCRIPT_ROOTS + 4 * slot, _number(specials['root'], 'root'), 0)
        entry('projectile state table', PROJECTILE_STATE_TABLE + 4 * slot,
              _number(specials['projectile_states'], 'projectile_states'),
              long(program, PROJECTILE_STATE_TABLE + 4 * UNUSED_REFERENCE_ID))
        if 'effect_states' in specials:
            entry('effect state table', EFFECT_STATE_TABLE + 4 * slot,
                  _number(specials['effect_states'], 'effect_states'),
                  long(program, EFFECT_STATE_TABLE + 4 * UNUSED_REFERENCE_ID))
        if 'run_state' in specials:
            entry('run command state', special_moves.RUN_STATES + 2 * slot,
                  _number(specials['run_state'], 'run_state'), 0, size=2)
    for item in _action_entries(slot):
        end = item.address + item.size
        if program[item.address:end] != program[item.source:item.source + item.size]:
            raise ValueError(f'{item.name} at 0x{item.address:X} already has an unexpected entry for ${slot:02X}')
        entries.append((Placement(item.name, 'table', item.address, end), rows[item.offset:item.offset + item.size]))
    entry('match registry', REGISTRY + slot, 1, 0, size=1)
    return entries


def _plan_slot(program: bytes, slot, fighter, resources, blobs, *, round_lifecycle=False) -> SlotPlan:
    if program[MARKER:MARKER + len(SIGNATURE)] != SIGNATURE:
        raise ValueError('install the shared match structures first')
    if program[REGISTRY + slot]:
        raise ValueError(f'slot ${slot:02X} is already registered')
    counts = _validate_contents(blobs, silent_sound=resources['sound'].get('silent', False))
    ranges, tiles = _tile_ranges(resources['tiles'])
    blobs = {**blobs, 'frames': _resolve_frames(blobs['frames'], counts['frames'], ranges)}
    _check_tile_placements(ranges)
    plan, bank, palette_index = _plan(resources, blobs)
    _check_original_palettes(program, palette_index)
    _check_placements(plan)
    _check_not_borrowed(program, blobs, round_lifecycle)

    placed = {item.name: item.start for item in plan}
    writes = [(item, blobs[item.name]) for item in plan]
    writes.extend(_slot_table_writes(program, slot, placed, bank, palette_index, blobs['rows'],
                                     resources.get('specials')))
    metadata = {
        'stage': 'match', 'slot_id': f'${slot:02X}', 'fighter': fighter,
        'resources': [{'name': item.name, 'kind': item.kind, 'start': hex(item.start), 'end': hex(item.end)}
                      for item in sorted(plan, key=lambda item: item.start)],
        'tiles': tiles, 'counts': counts, 'visual_acceptance': False,
    }
    window = bank, min(bank + frames.WINDOW_DATA, len(program))
    attached_contact_wait = resources.get('specials', {}).get('attached_contact_wait', False)
    if type(attached_contact_wait) is not bool:
        raise ValueError('specials.attached_contact_wait must be a boolean')
    return SlotPlan(slot, writes, ranges, window, placed['steps'] + len(blobs['steps']),
                    metadata, attached_contact_wait)


def _write_slot(program: bytearray, plan: SlotPlan) -> None:
    if plan.attached_contact_wait:
        special_scripts.install_attached_contact_wait(program)
    for item, data in plan.writes:
        program[item.start:item.end] = data


def register_slot(program: bytes, slot, fighter, resources, blobs):
    """Fill one slot of a program with the shared match setup; return (image, metadata)."""
    plan = _plan_slot(program, slot, fighter, resources, blobs)
    _check_empty_storage(program, plan)
    result = bytearray(program)
    _write_slot(result, plan)
    if stage_guard.state_table_uses_guard(blobs['state']):
        stage_guard.install(result)
    return bytes(result), plan.metadata


def prepare(program: bytes, declaration: Path):
    fighter = load_declaration(declaration)
    shared, installed = install_shared(program)
    result, metadata = register_slot(shared, fighter.slot, fighter.fighter, fighter.resources, fighter.blobs)
    metadata = {'input_sha256': hashlib.sha256(program).hexdigest(),
                'program_sha256': hashlib.sha256(result).hexdigest(),
                'shared_installed_now': installed, **metadata}
    return result, metadata


def prepare_trio(program: bytes, declarations: list[Path]):
    """Plan all three slots, then register them and their prepared round intros."""
    if len(declarations) != len(SLOTS):
        raise ValueError('trio composition requires exactly three declarations')
    return prepare_round_intros(program, declarations)


# The first of wire_slot_lookups' two 4-byte-row tables is read by the round win state $0C3
# ($0407EA, $040866): each byte names a stock win pose index by opponent ID, as a random pool
# member ($D0 + index) or a condition ($F0+). A row of terminators leaves the picker with an empty
# random pool, so a slot that installs $0C3 declares its win pose count (Basic Combat 02).
WIN_POSE_TABLE = wire_slot_lookups.INTRO_TABLES[0][0]
WIN_POSE_INDICES = 4  # $A5BF6 holds the four stock pose actions $360, $362, $364 and $366


def _win_pose_row(slot, fighter):
    count = fighter.resources['state'].get('win_poses')
    if count is None:
        return b'\xff' * wire_slot_lookups.INTRO_ROW
    if type(count) is not int or not 1 <= count <= WIN_POSE_INDICES:
        raise ValueError(f'slot ${slot:02X}: state.win_poses must be 1 to {WIN_POSE_INDICES}')
    return bytes(0xD0 + index for index in range(count)) + b'\xff' * (wire_slot_lookups.INTRO_ROW - count)


def _install_rival_tables(program, slots):
    """Keep the 37 native rows of the win and rival intro tables for 64 IDs.

    A declared slot's intro row is all terminators (the generic intro); its win row holds its
    declared random pool, or terminators when it declares none.
    """
    row = wire_slot_lookups.INTRO_ROW
    size = ID_COUNT * row
    for original, table, readers in wire_slot_lookups.INTRO_TABLES:
        if any(long(program, reader) != original for reader in readers):
            raise ValueError(f'unexpected rival table reader for 0x{original:X}')
        if program[table:table + size] != b'\xff' * size:
            raise ValueError(f'rival table destination at 0x{table:X} is occupied')
        # Retain previous indexed reads for IDs without a pre-fight declaration.
        program[table:table + size] = program[original:original + size]
        for slot, (_, fighter) in slots.items():
            start = table + slot * row
            win = original == WIN_POSE_TABLE
            program[start:start + row] = _win_pose_row(slot, fighter) if win else b'\xff' * row
        for reader in readers:
            put_long(program, reader, table)


def _install_universal_voice_tables(program, fighters):
    """Relocate the 16 per-fighter $3100..$310F voice tables to 64 slots when any fighter declares entries."""
    declared = {}
    for slot, (_, fighter) in fighters.items():
        voices = fighter.resources['sound'].get('universal_voices')
        if not voices:
            continue
        if not isinstance(voices, dict):
            raise ValueError(f'slot ${slot:02X}: sound.universal_voices must be an object')
        sound_blob = fighter.blobs['sound']
        allowed = {word(sound_blob, i) for i in range(0, len(sound_blob) - 2, 2)}
        slot_map = {}
        for key, value in voices.items():
            row = _number(key, f'slot ${slot:02X} universal voice row')
            sound_word = _number(value, f'slot ${slot:02X} universal voice word')
            if not 0 <= row < VOICE_SLOTS:
                raise ValueError(f'slot ${slot:02X}: universal voice row {row} out of 0..{VOICE_SLOTS - 1}')
            if sound_word not in allowed or not 0xE000 <= sound_word <= 0xEFFE:
                raise ValueError(f'slot ${slot:02X}: universal voice ${sound_word:04X} must be a declared Route F word')
            slot_map[row] = sound_word
        declared[slot] = slot_map
    row_bytes = 2 * ID_COUNT
    stock_bytes = 2 * len(ORIGINAL_IDS)
    total_bytes = VOICE_SLOTS * row_bytes
    has_stock_cap = (
        program[VOICE_DISPATCH_CAP - 2:VOICE_DISPATCH_CAP] == bytes.fromhex('0c40')
        and word(program, VOICE_DISPATCH_CAP) == len(ORIGINAL_IDS) - 1
    )
    if not has_stock_cap:
        if not declared:
            return
        raise ValueError(f'unexpected universal voice cap at 0x{VOICE_DISPATCH_CAP - 2:X}')
    if program[VOICE_TABLE_DEST:VOICE_TABLE_DEST + total_bytes] != b'\xff' * total_bytes:
        if not declared:
            return
        raise ValueError(f'universal voice destination at 0x{VOICE_TABLE_DEST:X} is occupied')

    for row in range(VOICE_SLOTS):
        source = long(program, VOICE_POINTER_TABLE + 4 * row)
        if not 0 < source < FIXED_LIMIT - stock_bytes:
            raise ValueError(f'unexpected universal voice table pointer for $31{row:02X}: 0x{source:X}')
        destination = VOICE_TABLE_DEST + row * row_bytes
        # Preserve all 37 stock fighter entries verbatim; zero-fill slots $25..$3F ($016A70 treats 0 as no-op).
        program[destination:destination + stock_bytes] = program[source:source + stock_bytes]
        program[destination + stock_bytes:destination + row_bytes] = b'\x00' * (row_bytes - stock_bytes)
        put_long(program, VOICE_POINTER_TABLE + 4 * row, destination)
    put_word(program, VOICE_DISPATCH_CAP, ID_COUNT - 1)

    for slot, slot_map in declared.items():
        for row, sound_word in slot_map.items():
            put_word(program, VOICE_TABLE_DEST + row * row_bytes + 2 * slot, sound_word)


def prepare_round_intros(program: bytes, declarations: list[Path]):
    """Compose the declared slots and enable their intros from one Selection image."""
    fighters: dict[int, tuple[int, FighterDeclaration]] = {}
    for ordinal, path in enumerate(declarations, start=1):
        try:
            fighter = load_declaration(path)
        except (OSError, ValueError) as error:
            raise ValueError(f'declaration {ordinal} ({path.name}): {error}') from None
        if fighter.slot in fighters:
            previous, _ = fighters[fighter.slot]
            raise ValueError(f'duplicate slot ${fighter.slot:02X}: declaration {previous} and declaration {ordinal}')
        fighters[fighter.slot] = (ordinal, fighter)

    shared, installed = install_shared(program)
    plans = []
    for slot in sorted(fighters):
        ordinal, fighter = fighters[slot]
        try:
            plan = _plan_slot(shared, slot, fighter.fighter, fighter.resources, fighter.blobs, round_lifecycle=True)
        except ValueError as error:
            raise ValueError(f'slot ${slot:02X} (declaration {ordinal}): {error}') from None
        plans.append(plan)
    _check_overlaps((item.start, item.end, f'slot ${plan.slot:02X} {item.name!r}')
                    for plan in plans for item, _ in plan.writes)
    _check_overlaps((*plan.frame_window, f'slot ${plan.slot:02X} readable bank window') for plan in plans)
    _check_overlaps((item.first, item.first + item.count, f'slot ${plan.slot:02X} tiles[{index}] destination')
                    for plan in plans for index, item in enumerate(plan.tile_ranges))
    for plan in plans:
        _check_empty_storage(shared, plan)

    result = bytearray(shared)
    for plan in plans:
        _write_slot(result, plan)
    _install_rival_tables(result, fighters)
    _install_universal_voice_tables(result, fighters)
    standby_registry = round_intro.ENABLED_IDS
    if len(plans) < len(SLOTS):
        standby_registry = STANDBY_IDS
        standby_flags = bytes(slot in SLOTS for slot in range(ID_COUNT))
        if result[STANDBY_IDS:AREA_END] not in (b'\xff' * ID_COUNT, standby_flags):
            raise ValueError('match standby registry is occupied')
        result[STANDBY_IDS:AREA_END] = standby_flags
    round_intro.install_many(result, sorted(fighters), frame_bank_table=FRAME_BANKS,
                             standby_registry=standby_registry,
                             step_ends={plan.slot: plan.step_end for plan in plans})
    stage_guard.install(result)
    slot_ids = [f'${plan.slot:02X}' for plan in plans]
    slots = []
    for plan in plans:
        _, fighter = fighters[plan.slot]
        start, end = plan.frame_window
        slots.append({
            **plan.metadata, 'declaration_sha256': fighter.sha256,
            'resource_sha256': {name: hashlib.sha256(blob).hexdigest() for name, blob in fighter.blobs.items()},
            'readable_window': {'start': hex(start), 'end': hex(end)},
            'table_entries': [{'name': item.name, 'start': hex(item.start), 'end': hex(item.end)}
                              for item, _ in plan.writes if item.kind == 'table'],
        })
    return bytes(result), {
        'stage': 'match', 'slot_ids': slot_ids, 'round_intro_ids': slot_ids,
        'input_sha256': hashlib.sha256(program).hexdigest(),
        'program_sha256': hashlib.sha256(result).hexdigest(),
        'shared_installed_now': installed, 'visual_acceptance': False,
        'slots': slots,
    }


def publish_prepared_directory(staged: Path, output: Path) -> None:
    # Windows scanners can briefly hold a newly written ROM open.
    from time import sleep

    for delay in (0.1, 0.3, 0.7):
        try:
            staged.rename(output)
            return
        except PermissionError as error:
            if getattr(error, 'winerror', None) not in (5, 32) or output.exists():
                raise
            sleep(delay)
    staged.rename(output)


def _publish(output: Path, program: bytes, metadata: dict) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.match-', dir=output.parent) as temporary:
        staged = Path(temporary) / 'candidate'
        staged.mkdir()
        (staged / 'program.bin').write_bytes(program)
        (staged / 'metadata.json').write_text(json.dumps(metadata, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        if output.exists():
            raise FileExistsError(f'output {output} already exists; choose a new directory')
        publish_prepared_directory(staged, output)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--program', type=Path, required=True,
                        help='program with the Selection Import Stage (and optionally earlier match slots)')
    parser.add_argument('--declaration', type=Path, required=True, action='append',
                        help='Fighter Declaration (JSON), once for one slot or once per trio slot')
    parser.add_argument('--output', type=Path, required=True, help='new directory for program.bin and metadata.json')
    parser.add_argument('--round-intro', action='store_true',
                        help='compose one or more prepared intros, including their shared round lifecycle')
    args = parser.parse_args(argv)
    try:
        private = PRIVATE.resolve(strict=True)
        source = args.program.resolve(strict=True)
        declarations = [path.resolve() for path in args.declaration]
        output = args.output.resolve()
        if not all(path.is_relative_to(private) for path in (source, *declarations, output)):
            raise ValueError('all inputs and outputs must stay under private/')
        if output.exists():
            raise ValueError(f'output {output} already exists; choose a new directory')
        if not args.round_intro and len(declarations) not in (1, len(SLOTS)):
            raise ValueError('pass one declaration or exactly three for trio composition')
        program = source.read_bytes()
        if len(program) != PROGRAM_SIZE:
            raise ValueError('expected a 9 MiB CPU-order KOF 2003 program')
        if args.round_intro or len(declarations) == len(SLOTS):
            result, metadata = prepare_round_intros(program, declarations)
        else:
            result, metadata = prepare(program, declarations[0])
        _publish(output, result, metadata)
    except (OSError, ValueError) as error:
        print(f'Cannot register match slot: {error}', file=sys.stderr)
        return 1
    key = 'slot_ids' if 'slot_ids' in metadata else 'slot_id'
    print(json.dumps({'program_sha256': metadata['program_sha256'], key: metadata[key]}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
