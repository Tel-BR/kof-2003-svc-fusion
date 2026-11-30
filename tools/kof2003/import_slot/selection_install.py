"""Clean selection-only ROM installer. Game data is supplied and kept privately.

This module deliberately has no dependency on the retired import pipeline.
Combat data is neither synthesized nor borrowed by this stage.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
from pathlib import Path
import sys

PROGRAM_SIZE = 0x900000
FRAME_DIRECTORY = 0x721000
STEP_DIRECTORY = 0x730000
GROUP_STORAGE_END = 0x740000
DIRECTORY_ENTRIES = 1024
BLANK_FRAME_INDEX = 899
BLANK_FRAME = 0x727FF6
BLANK_STEP = 0x733FF4
SLOT_FRAMES = 0x728000
SLOT_STEPS = 0x734000
ORIGINAL_IDS = range(0x25)
IMPORT_IDS = range(0x30, 0x3F)
FIRST_IMPORT_ANIMATION = 512
MAPPING = 0x54000
# Family: (lookup table, native action base, native call site).
LOOKUP_LAYOUT = {
    'name': (0x54800, 0x1B, 0x9068),
    'portrait': (0x54880, 0x49, 0x914A),
    'icon': (0x54900, 0x6E, 0x9270),
    'order': (0x54980, 0x100, 0x9E04),
}
LOOKUPS = {family: table for family, (table, _, _) in LOOKUP_LAYOUT.items()}
GRID_MAPS = {0x12: 0x2FAF00, 0x13: 0x2FB000}
MARKER = 0x54FF0
LEGACY_SIGNATURE = b'SEL-STAGE-V1'
SIGNATURE = b'SEL-STAGE-V2'
# Storage the shared selection install claims; later stages must leave it alone.
STORAGE = ((0x52A20, 0x52B80), (MAPPING, 0x55000), (0x720000, GROUP_STORAGE_END),
           (0x1F0000, 0x1F0300), (0x2FAF00, 0x2FB100))
TABLE_HELPER = 0x52B40
TABLE_HELPER_CODE = (bytes.fromhex('47f9') + (0x52A20).to_bytes(4, 'big') +
                     bytes.fromhex('3973000000244ef9') + (0x9608).to_bytes(4, 'big'))
TABLE_SITE = 0x95FE
TABLE_SITE_CODE = bytes.fromhex('4ef9') + TABLE_HELPER.to_bytes(4, 'big') + bytes.fromhex('4e714e71')
# Group $2C object -> dedicated selection frame bank, every other ID -> the frame bank.
BANK_HELPER = 0x54B00
BANK_HELPER_CODE = bytes.fromhex('0c6c002c001e6608203c006200004e75203c001000004e75')
FRAME_SITES = (0x10AB8, 0x10BF8, 0x10D26, 0xF85D4, 0xF8704, 0xF8834)
FRAME_SITE_CODE = bytes.fromhex('4eb9') + BANK_HELPER.to_bytes(4, 'big')
LOOKUP_SITES = tuple(site for _, _, site in LOOKUP_LAYOUT.values())
LOOKUP_ROUTINES = tuple(0x54A00 + number * 0x30 for number in range(len(LOOKUP_SITES)))
PRIVATE = Path(__file__).resolve().parents[3] / 'private'


def word(data, offset):
    return int.from_bytes(data[offset:offset + 2], 'big')


def long(data, offset):
    return int.from_bytes(data[offset:offset + 4], 'big')


def put_word(data, offset, value):
    data[offset:offset + 2] = int(value).to_bytes(2, 'big')


def put_long(data, offset, value):
    data[offset:offset + 4] = int(value).to_bytes(4, 'big')


def _empty(data, start, end):
    if data[start:end] != b'\xff' * (end - start):
        raise ValueError(f'occupied selection storage at 0x{start:X}')


def _copy_directory(result, source, base, destination, size, native_limit):
    """Keep original records intact, widening only the pointer directory."""
    old = base + long(source, base + 0x2C * 4)
    count = word(source, old)
    if not 1 < count <= native_limit or max(word(source, old + i * 2) for i in range(1, count)) * 2 >= size:
        raise ValueError('unexpected original Group $2C directory')
    copied = destination + 2 * DIRECTORY_ENTRIES
    body_size = size - count * 2
    result[copied:copied + body_size] = source[old + count * 2:old + size]
    result[destination:copied] = bytes(2 * DIRECTORY_ENTRIES)
    # Word zero doubles as the first pointer and the animation/frame count.
    # There is no separate count header before the pointer array.
    for index in range(count):
        put_word(result, destination + index * 2, word(source, old + index * 2) + DIRECTORY_ENTRIES - count)


def _lookup_routine(table):
    # Authored 68000: save a0, mask ID, index a 64-word table, store animation.
    return (bytes.fromhex('2f080240003fd04041f9') + table.to_bytes(4, 'big') +
            bytes.fromhex('30300000205f394000224e75'))


def _lookup_call(routine):
    return bytes.fromhex('4eb9') + routine.to_bytes(4, 'big') + bytes.fromhex('4e71')


def _selection_actions(native_base: int, family: int) -> list[int]:
    actions = [0xFFFF] * 64
    for fighter_id in ORIGINAL_IDS:
        actions[fighter_id] = native_base + fighter_id
    for fighter_id in IMPORT_IDS:
        actions[fighter_id] = FIRST_IMPORT_ANIMATION + 4 * (fighter_id - IMPORT_IDS.start) + family
    return actions


def _install_lookup_entries(result: bytearray) -> None:
    frame_entry = FRAME_DIRECTORY + 2 * BLANK_FRAME_INDEX
    if word(result, frame_entry):
        raise ValueError('occupied selection blank frame entry')
    for address, record in ((BLANK_FRAME, BLANK_FRAME_RECORD), (BLANK_STEP, BLANK_STEP_RECORD)):
        _empty(result, address, address + len(record))
        result[address:address + len(record)] = record
    put_word(result, frame_entry, (BLANK_FRAME - FRAME_DIRECTORY) // 2)
    for family, (table, native_base, _) in enumerate(LOOKUP_LAYOUT.values()):
        for fighter_id, animation in enumerate(_selection_actions(native_base, family)):
            put_word(result, table + 2 * fighter_id, animation)
            if fighter_id in IMPORT_IDS:
                entry = STEP_DIRECTORY + 2 * animation
                # A V1 image may already have a populated step for this fighter.
                if word(result, entry) == 0:
                    put_word(result, entry, (BLANK_STEP - STEP_DIRECTORY) // 2)


def _valid_import_step(program: bytes, animation: int, family: str) -> bool:
    if word(program, MAPPING + 2 * animation) != animation:
        return False
    step = STEP_DIRECTORY + 2 * word(program, STEP_DIRECTORY + 2 * animation)
    if step == BLANK_STEP:
        return True
    layers = 2 if family in ('portrait', 'order') else 1
    control = step + 6 + 4 * layers
    if not (SLOT_STEPS <= step and control + 2 <= GROUP_STORAGE_END):
        return False
    if word(program, control) != (0x9000 if family == 'name' else 0x8000):
        return False
    for layer in range(layers):
        reference = word(program, step + 6 + 4 * layer)
        if bool(reference & 0x800) != (layer + 1 < layers):
            return False
        index = reference & 0x3FF
        frame = FRAME_DIRECTORY + 2 * word(program, FRAME_DIRECTORY + 2 * index)
        if not (SLOT_FRAMES <= frame and frame + 4 <= STEP_DIRECTORY):
            return False
    return True


def install_shared(program: bytes) -> bytes:
    """Install collision-free shared selection machinery, once or repeatedly."""
    if len(program) != PROGRAM_SIZE:
        raise ValueError('expected a 9 MiB CPU-order KOF 2003 program')
    marker = program[MARKER:MARKER + len(SIGNATURE)]
    if marker == SIGNATURE:
        check_installed(program, frame_sites=False)
        return program
    if marker == LEGACY_SIGNATURE:
        # Match may already own the frame sites in a composed V1 image.
        check_installed(program, frame_sites=False)
        result = bytearray(program)
        _install_lookup_entries(result)
        result[MARKER:MARKER + len(SIGNATURE)] = SIGNATURE
        check_installed(result, frame_sites=False)
        return bytes(result)
    for start, end in STORAGE:
        _empty(program, start, end)
    if program[0x9523] != 10 or word(program, 0x9556) != 10:
        raise ValueError('expected original selection navigation')
    result = bytearray(program)
    # Relocated 42-cell table; original rows retain their coordinates and IDs.
    result[0x52A20:0x52A20 + 33 * 6] = program[0x9856:0x9856 + 33 * 6]
    for index in range(33):
        cell = 0x52A20 + index * 6
        put_word(result, cell + 2, (word(result, cell + 2) + 16) & 0xFFFF)
    for column in range(3):
        cell = 0x52A20 + (33 + column) * 6
        for offset, value in ((0, 122 + 24 * column), (2, 54), (4, 0x30 + column)):
            put_word(result, cell + offset, value)
    for index in range(6):
        old, new = 0x9856 + (33 + index) * 6, 0x52A20 + (36 + index) * 6
        result[new:new + 6] = program[old:old + 6]
        put_word(result, new + 2, word(program, old + 2))
    # Owner-approved footer layout: move the grid/cursors up one cell and
    # move both native clock objects down 192 px to the newly freed strip.
    # BACK OBJ is bottom-anchored; its added twelfth row lifts the top by 16
    # at the original raw Y=32. Cursor coordinates above follow that lift.
    put_word(result, 0x130A2, 32)
    put_word(result, 0x130E4, 32)
    put_word(result, 0x8E10, 33)
    put_word(result, 0x8E60, 33)
    result[0x9523] = 11
    put_word(result, 0x9556, 11)
    # Developer-only boss rows also move down one row.
    result[0x952F] = 13
    put_word(result, 0x9568, 13)
    put_word(result, 0x95DA, 41)
    result[0x95E1] = 41
    # Replace PC-relative table load with an authored trampoline.
    result[TABLE_HELPER:TABLE_HELPER + len(TABLE_HELPER_CODE)] = TABLE_HELPER_CODE
    result[TABLE_SITE:TABLE_SITE + len(TABLE_SITE_CODE)] = TABLE_SITE_CODE
    _copy_directory(result, program, 0x200000, FRAME_DIRECTORY, 0x4000, BLANK_FRAME_INDEX)
    _copy_directory(result, program, 0x380000, STEP_DIRECTORY, 0x2100, FIRST_IMPORT_ANIMATION)
    # Step readers already support arbitrary banked Group directories.
    put_long(result, 0x380000 + 0x2C * 4, STEP_DIRECTORY - 0x380000)
    original_mapping = long(program, 0xB8C90 + 0x2C * 4)
    for index in range(DIRECTORY_ENTRIES):
        original = word(program, original_mapping + index * 2) if index < FIRST_IMPORT_ANIMATION else index
        put_word(result, MAPPING + index * 2, original)
    put_long(result, 0xB8C90 + 0x2C * 4, MAPPING)
    # Selection Group $2C gets a dedicated frame bank. Other Groups stay original.
    put_long(result, 0x720000 + 0x2C * 4, FRAME_DIRECTORY - 0x720000)
    result[BANK_HELPER:BANK_HELPER + len(BANK_HELPER_CODE)] = BANK_HELPER_CODE
    for site in FRAME_SITES:
        result[site:site + len(FRAME_SITE_CODE)] = FRAME_SITE_CODE
    _install_lookup_entries(result)
    for table, site, routine in zip(LOOKUPS.values(), LOOKUP_SITES, LOOKUP_ROUTINES):
        code = _lookup_routine(table)
        result[routine:routine + len(code)] = code
        result[site:site + 8] = _lookup_call(routine)
    # BACK OBJ maps are moved, preserving original cells rather than overwriting
    # the adjacent maps. Original map offsets are word units of four bytes.
    for map_id, columns, source in ((0x12, 5, 0x2DD328), (0x13, 2, 0x2DD408)):
        destination = GRID_MAPS[map_id]
        put_word(result, destination, columns)
        put_word(result, destination + 2, 12)
        for column in range(columns):
            target = destination + 4 + column * 12 * 4
            original = source + 4 + column * 11 * 4
            result[target:target + 44] = program[original:original + 44]
            result[target + 44:target + 48] = bytes(4)
        put_word(result, 0x2D99A8 + map_id * 2, (destination - 0x2D99A8) // 4)
    result[MARKER:MARKER + len(SIGNATURE)] = SIGNATURE
    return bytes(result)


def check_installed(program: bytes, frame_sites=True) -> None:
    """Refuse an image whose shared selection setup differs from this installer's.

    Checks the navigation and Group $2C configuration as well as the hook code.

    A later stage that takes over the frame-bank sites and keeps the bank helper
    as its fallback passes ``frame_sites=False`` and checks those sites itself.
    """
    if len(program) != PROGRAM_SIZE:
        raise ValueError('expected a 9 MiB CPU-order KOF 2003 program')
    marker = program[MARKER:MARKER + len(SIGNATURE)]
    if marker not in (SIGNATURE, LEGACY_SIGNATURE):
        raise ValueError('expected the Selection Import Stage: no selection marker')
    expected = [(TABLE_HELPER, TABLE_HELPER_CODE), (TABLE_SITE, TABLE_SITE_CODE),
                (BANK_HELPER, BANK_HELPER_CODE)]
    if marker == SIGNATURE:
        expected += [(BLANK_FRAME, BLANK_FRAME_RECORD), (BLANK_STEP, BLANK_STEP_RECORD)]
    for table, site, routine in zip(LOOKUPS.values(), LOOKUP_SITES, LOOKUP_ROUTINES):
        expected.append((routine, _lookup_routine(table)))
        expected.append((site, _lookup_call(routine)))
    if frame_sites:
        expected += [(site, FRAME_SITE_CODE) for site in FRAME_SITES]
    for address, code in expected:
        if program[address:address + len(code)] != code:
            raise ValueError(f'unexpected selection hook at 0x{address:X}')
    configuration = [(0x9523, 1, 11), (0x9556, 2, 11), (0x952F, 1, 13), (0x9568, 2, 13),
                     (0x95DA, 2, 41), (0x95E1, 1, 41),
                     (0x380000 + 0x2C * 4, 4, STEP_DIRECTORY - 0x380000),
                     (0x720000 + 0x2C * 4, 4, FRAME_DIRECTORY - 0x720000),
                     (0xB8C90 + 0x2C * 4, 4, MAPPING),
                     (STEP_DIRECTORY, 2, DIRECTORY_ENTRIES), (FRAME_DIRECTORY, 2, DIRECTORY_ENTRIES)]
    configuration += [(0x2D99A8 + map_id * 2, 2, (destination - 0x2D99A8) // 4)
                      for map_id, destination in GRID_MAPS.items()]
    if marker == SIGNATURE:
        configuration.append((FRAME_DIRECTORY + 2 * BLANK_FRAME_INDEX, 2,
                              (BLANK_FRAME - FRAME_DIRECTORY) // 2))
    for address, size, value in configuration:
        if int.from_bytes(program[address:address + size], 'big') != value:
            raise ValueError(f'unexpected selection configuration at 0x{address:X}')
    if marker == SIGNATURE:
        for number, (family, (table, native_base, _)) in enumerate(LOOKUP_LAYOUT.items()):
            for fighter_id, animation in enumerate(_selection_actions(native_base, number)):
                if word(program, table + 2 * fighter_id) != animation:
                    raise ValueError(f'unexpected selection lookup at 0x{table + 2 * fighter_id:X}')
                if fighter_id in IMPORT_IDS and not _valid_import_step(program, animation, family):
                    raise ValueError(f'invalid selection step for animation 0x{animation:X}')


def _frame(palette, columns, rows, tile, masks=None):
    # Native Format 1: a sequential tile stream and one occupancy byte/column.
    masks = masks or [((1 << rows) - 1) << (8 - rows)] * columns
    return bytes((palette, 1, columns, rows)) + (tile >> 16).to_bytes(2, 'big') + (tile & 0xFFFF).to_bytes(2, 'big') + bytes(masks)


def _step(frame_indices, foreground=False):
    result = bytearray.fromhex('010000030000')
    for index, frame in enumerate(frame_indices):
        result += (frame | (0x800 if index < len(frame_indices) - 1 else 0)).to_bytes(2, 'big') + bytes(2)
    # Native held-pose terminator: otherwise the engine walks into the next
    # allocation after one tick and the portrait disappears.
    return result + (0x9000 if foreground else 0x8000).to_bytes(2, 'big')


BLANK_FRAME_RECORD = _frame(0, 1, 1, 0, [0])
BLANK_STEP_RECORD = bytes(_step((BLANK_FRAME_INDEX,)))


def install_fighter(program: bytes, added_graphics: bytes, assets: dict, name_image, profile: dict):
    """Populate one slot; preserve every other slot and allow byte-identical reruns."""
    from PIL import Image
    from selection_source import encode_tiles

    marker = program[MARKER:MARKER + len(SIGNATURE)]
    if marker == LEGACY_SIGNATURE:
        program = install_shared(program)
    elif marker != SIGNATURE:
        raise ValueError('install shared selection machinery first')
    check_installed(program, frame_sites=False)
    slot = profile['slot_id']
    if slot not in (0x30, 0x31, 0x32):
        raise ValueError('unsupported selection slot')
    ordinal = slot - 0x30
    result = bytearray(program)
    graphics = bytearray(added_graphics)
    needed = (ordinal + 1) * 256 * 128
    if len(graphics) < needed:
        graphics.extend(bytes(needed - len(graphics)))
    tile_cursor = 0x80000 + ordinal * 256

    def tiles(image):
        nonlocal tile_cursor
        first = tile_cursor
        encoded = encode_tiles(image)
        offset = (first - 0x80000) * 128
        graphics[offset:offset + len(encoded)] = encoded
        tile_cursor += len(encoded) // 128
        return first

    left = Image.new('P', (16, 16))
    left.paste(assets['grid'].crop((0, 0, 16, 16)))
    right = Image.new('P', (16, 16))
    right.paste(assets['grid'].crop((16, 0, 24, 16)))
    grid_tiles = (tiles(left), tiles(right))
    map_id, columns = ((0x12, (0, 1)), (0x13, (0, 1)), (0x12, (3, 4)))[ordinal]
    for column, tile in zip(columns, grid_tiles):
        address = GRID_MAPS[map_id] + 4 + (column * 12 + 11) * 4
        put_word(result, address, tile & 0xFFFF)
        put_word(result, address + 2, (profile['grid_palette'] << 8) | ((tile >> 12) & 0xF0))

    # Palette 19 colour 2 is native opaque black. Together with the foreground
    # queue bit, it keeps the label readable over the donor's full-height art.
    name_image = name_image.point(lambda index: 2 if index == 0 else index)
    records = [
        _frame(19, 7, 1, tiles(name_image)),
        *[_frame(pal, 7, 8, tiles(image)) for pal, image in zip(profile['portrait_palettes'], assets['portrait_layers'])],
        _frame(profile['icon_palette'], 3, 2, tiles(assets['icon']), [0xC0, 0xC0, 0xC0] if assets['icon'].size == (48, 32) else [0, 0xC0, 0xC0]),
        *[_frame(pal, 2, 7, tiles(image)) for pal, image in zip(profile['order_palettes'], assets['order_layers'])],
    ]
    frame_indices = list(range(900 + ordinal * 8, 906 + ordinal * 8))
    cursor = SLOT_FRAMES + ordinal * 0x1000
    for index, record in zip(frame_indices, records):
        put_word(result, FRAME_DIRECTORY + index * 2, (cursor - FRAME_DIRECTORY) // 2)
        result[cursor:cursor + len(record)] = record
        cursor += (len(record) + 1) & ~1
    families = ((frame_indices[0],), tuple(frame_indices[1:3]), (frame_indices[3],), tuple(frame_indices[4:6]))
    cursor = SLOT_STEPS + ordinal * 0x100
    for (family, table), indices in zip(LOOKUPS.items(), families):
        animation = word(program, table + 2 * slot)
        put_word(result, STEP_DIRECTORY + animation * 2, (cursor - STEP_DIRECTORY) // 2)
        record = _step(indices, foreground=family == 'name')
        result[cursor:cursor + len(record)] = record
        cursor += (len(record) + 1) & ~1

    palette_slots = [(0x60DEA, profile['grid_palette'], assets['palettes']['grid']),
                     (0x60DEA, profile['icon_palette'], assets['palettes']['icon'])]
    palette_slots += [(table, slot, palette) for table, key, values in
                      ((0x60DEA, 'portrait_palettes', assets['palettes']['portrait']),
                       (0x60FEA, 'order_palettes', assets['palettes']['order']))
                      for slot, palette in zip(profile[key], values)]
    unique = []
    for table, destination_slot, palette in palette_slots:
        if len(palette) != 32 or not any(palette[2:]):
            raise ValueError('empty or malformed donor palette')
        if palette not in unique:
            unique.append(palette)
        index = 0x7800 + ordinal * 8 + unique.index(palette)
        address = 0x100000 + index * 32
        result[address:address + 32] = palette
        put_word(result, table + destination_slot * 2, index)
    metadata = {**assets['metadata'], 'tiles': tile_cursor - (0x80000 + ordinal * 256),
                'first_tile': 0x80000 + ordinal * 256, 'palette_count': len(unique),
                'vrom_pages': 0, 'm1_rows': 0, 'visual_acceptance': False}
    return bytes(result), bytes(graphics), metadata


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--install-shared', action='store_true')
    mode.add_argument('--id', type=lambda v: int(v, 0), choices=(0x30, 0x31, 0x32))
    parser.add_argument('--program', type=Path, required=True)
    parser.add_argument('--svc-program', type=Path)
    parser.add_argument('--svc-graphics', type=Path)
    parser.add_argument('--kof-graphics', type=Path)
    parser.add_argument('--added-graphics', type=Path)
    parser.add_argument('--team', default=None, help='Apply team styling (e.g. special_ops)')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        paths = [args.program, args.output] + [p for p in (args.svc_program, args.svc_graphics, args.kof_graphics, args.added_graphics) if p]
        if any(not path.resolve().is_relative_to(PRIVATE.resolve()) for path in paths):
            raise ValueError('all inputs and outputs must stay under private/')
        program = install_shared(args.program.read_bytes())
        added = args.added_graphics.read_bytes() if args.added_graphics else b''
        metadata = {'shared': True, 'visual_acceptance': False}
        if args.id is not None:
            if not all((args.svc_program, args.svc_graphics, args.kof_graphics)):
                parser.error('--id requires donor program/graphics and KOF graphics')
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from selection_source import prepare_assets
            from selection_alphabet import render_name
            profile = importlib.import_module('selection_' + {0x30: 'guile', 0x31: 'dhalsim', 0x32: 'chunli'}[args.id]).PROFILE
            from svc_extract import load_svc_rom
            assets = prepare_assets(profile, load_svc_rom(args.svc_program), args.svc_graphics.read_bytes())
            if args.team:
                from selection_theme import apply_team_theme
                assets = apply_team_theme(assets, args.team)
            name = render_name(args.program.read_bytes(), args.kof_graphics.read_bytes(), profile['name'])
            program, added, metadata = install_fighter(program, added, assets, name, profile)
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / 'program.bin').write_bytes(program)
        (args.output / 'added-sprites.bin').write_bytes(added)
        (args.output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
        print(json.dumps({'program_sha256': hashlib.sha256(program).hexdigest(), **metadata}))
        return 0
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
