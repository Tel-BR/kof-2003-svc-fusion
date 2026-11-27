"""Match Import Stage: one template-free slot on top of Selection, through the command.

Every program structure here is invented. Only addresses and generic 68000 encodings
match the real image; nothing is read from a dump.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
TOOL = ROOT / 'tools/kof2003/import_slot/match_install.py'
sys.path.insert(0, str(TOOL.parent))

import match_install as match  # noqa: E402
import relocate_action_tables as tables  # noqa: E402
import selection_install as selection  # noqa: E402

SLOT = 0x30
STATE_TABLE_OF_00 = 0xC0000


def word(data, address):
    return int.from_bytes(data[address:address + 2], 'big')


def long(data, address):
    return int.from_bytes(data[address:address + 4], 'big')


def put_word(data, address, value):
    data[address:address + 2] = value.to_bytes(2, 'big')


def put_long(data, address, value):
    data[address:address + 4] = value.to_bytes(4, 'big')


def stock_like_program():
    """An invented 9 MiB image with the shapes both stages check."""
    data = bytearray(0x900000)
    # Invented per-fighter tables, so copied rows and cells can be told apart.
    data[0x60000:0xB3000] = bytes((i * 7 + (i >> 8)) & 0xFF for i in range(0xB3000 - 0x60000))
    for start, end in (*selection.STORAGE, (match.AREA, match.AREA_END), *match.FIXED_RANGES,
                       (tables.DESTINATION, selection.STORAGE[0][0]), (0x1E0000, 0x1F0000),
                       (0x300000, 0x380000), (0x600000, 0x900000)):
        data[start:end] = b'\xff' * (end - start)
    # Selection's own preconditions: original navigation and Group $2C directories.
    data[0x9523] = 10
    put_word(data, 0x9556, 10)
    for base in (0x200000, 0x380000):
        put_long(data, base + 0x2C * 4, 0x10000)
        data[base + 0x10000:base + 0x10008] = bytes.fromhex('0002 0003 1111 2222')
    put_long(data, 0xB8C90 + 0x2C * 4, 0x60000)
    # Table references, ID guards and the pair-matrix stride, as the match stage expects them.
    for table, reference in tables.TABLES:
        put_long(data, reference, table)
    for table, references in tables.SMALL_TABLES:
        for reference in references:
            put_long(data, reference, table)
    put_long(data, tables.WIDE_REFERENCE, tables.WIDE_TABLE)
    for reference in tables.MATRIX_REFERENCES:
        put_long(data, reference, tables.MATRIX)
    for immediate in tables.MATRIX_STRIDES:
        put_word(data, immediate, tables.OLD_MATRIX_STRIDE)
    for immediate, old, _ in match.GUARDS:
        data[immediate - 2:immediate] = bytes.fromhex('0c40')
        put_word(data, immediate, old)
    for site in match.DIRECTORY_SITES:
        data[site:site + len(match.DIRECTORY_CODE)] = match.DIRECTORY_CODE
    # Original fighters own their routine tables and state tables; unused IDs share a default.
    for fighter in range(0x3F):
        own = fighter < 0x25
        put_long(data, match.ROUTINE_TABLES[0] + 4 * fighter, 0x90000 + 0x40 * fighter if own else match.ROUTINE_DEFAULTS[0])
        put_long(data, match.ROUTINE_TABLES[1] + 4 * fighter, 0x98000 + 0x40 * fighter if own else match.ROUTINE_DEFAULTS[1])
    for fighter in range(0x25):
        put_long(data, match.STATE_DIRECTORY + 4 * fighter, STATE_TABLE_OF_00 + fighter * 0x1000)
    for index in range(match.STATE_ENTRIES):
        put_long(data, STATE_TABLE_OF_00 + 4 * index, 0x25000 + 2 * index)
    return data


# Stand-ins for what selection_install.install_fighter writes for the trio: frame and
# step records in the selection bank, palettes and the stage palette assignments.
SELECTION_SLOT_DATA = ((0x728000, 0x72B000), (0x734000, 0x734300), (0x1F0000, 0x1F0300))
SELECTION_PALETTE_ASSIGNMENTS = (0x60DEA, 0x611EA)


def selection_program():
    program = bytearray(selection.install_shared(bytes(stock_like_program())))
    for start, end in SELECTION_SLOT_DATA:
        program[start:end] = bytes((i * 5 + 1) & 0xFF for i in range(end - start))
    return program


def slot_resources(slot):
    """Distinct invented values for every resource of one slot."""
    ordinal = slot - 0x30
    base = match.FIXED_RANGES[0][0] + ordinal * 0x2000
    bank = (0x600000, 0x800000, 0x300000)[ordinal]
    state = b''.join((0x30000 + slot * 0x1000 + 2 * i).to_bytes(4, 'big') for i in range(match.STATE_ENTRIES))
    routines = [b''.join((0x40000 + slot * 0x100 + 8 * i + 2 * table).to_bytes(4, 'big') for i in range(16))
                for table in range(2)]
    commands = bytes([slot, 1] * 6) + bytes([slot, 2] * 6) + b'\xff' * 4
    sound = b''.join(((slot << 8) | i).to_bytes(2, 'big') for i in (1, 2, 3)) + b'\xff\xff'
    first_tile = 0x80400 + ordinal * 0x400
    record = bytes.fromhex('0001 0101') + first_tile.to_bytes(4, 'big') + bytes.fromhex('80 00')
    frames = bytes.fromhex('0002 0007') + record + record
    steps = bytes.fromhex('0002 0003') + bytes([slot]) * 8
    palettes = bytes((slot + i) % 255 + 1 for i in range(match.PALETTE_BYTES))
    rows = bytes((slot * 3 + i) & 0xFF for i in range(match.ROWS_SIZE))
    files = {
        'state': (state, {'at': hex(base)}),
        'routines_1': (routines[0], {'at': hex(base + 0xC00)}),
        'routines_2': (routines[1], {'at': hex(base + 0xC40)}),
        'commands': (commands, {'at': hex(base + 0xC80)}),
        'sound': (sound, {'at': hex(base + 0xCA0)}),
        'frames': (frames, {'bank': hex(bank)}),
        'steps': (steps, {'at': hex(bank + 0x1000)}),
        'palettes': (palettes, {'index': hex(0x7000 + ordinal * 0x40)}),
        'rows': (rows, {}),
    }
    return files, {'first': hex(first_tile), 'count': 0x100}


def write_declaration(directory, slot=SLOT, change=None):
    files, tiles = slot_resources(slot)
    resources = {}
    for name, (blob, placement) in files.items():
        (directory / f'{name}.bin').write_bytes(blob)
        resources[name] = {'file': f'{name}.bin', **placement}
    resources['tiles'] = tiles
    declaration = {'slot_id': hex(slot), 'fighter': f'synthetic-{slot:02x}', 'resources': resources}
    if change:
        change(declaration, directory)
    path = directory / 'declaration.json'
    path.write_text(json.dumps(declaration))
    return path, files


def run(program, directory, declaration=None, output_name='out'):
    source = directory / 'program.bin'
    source.write_bytes(program)
    if declaration is None:
        declaration, _ = write_declaration(directory)
    output = directory / output_name
    result = subprocess.run([sys.executable, str(TOOL), '--program', str(source), '--declaration',
                             str(declaration), '--output', str(output)], capture_output=True, text=True)
    return result, source, output


@pytest.fixture
def work():
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        yield Path(temp)


def owned_ranges(slot, files, bank):
    """Every byte the stage may change for one slot on a fresh selection image."""
    ranges = [(tables.DESTINATION, selection.STORAGE[0][0]), (match.AREA, match.AREA_END)]
    ranges += [(r, r + 4) for _, r in tables.TABLES]
    ranges += [(r, r + 4) for _, refs in tables.SMALL_TABLES for r in refs]
    ranges += [(tables.WIDE_REFERENCE, tables.WIDE_REFERENCE + 4)]
    ranges += [(r, r + 4) for r in tables.MATRIX_REFERENCES] + [(i, i + 2) for i in tables.MATRIX_STRIDES]
    ranges += [(i, i + 2) for i, _, _ in match.GUARDS]
    ranges += [(s, s + 6) for s in selection.FRAME_SITES]
    ranges += [(s, s + len(match.DIRECTORY_CODE)) for s in match.DIRECTORY_SITES]
    ranges += [(match.STATE_DIRECTORY + 4 * slot, match.STATE_DIRECTORY + 4 * slot + 4),
               (match.STEP_DIRECTORY + 4 * slot, match.STEP_DIRECTORY + 4 * slot + 4)]
    ranges += [(t + 4 * slot, t + 4 * slot + 4) for t in match.ROUTINE_TABLES]
    ranges += [(t + 2 * slot, t + 2 * slot + 2) for t in match.PALETTE_TABLES]
    for name, (blob, placement) in files.items():
        if name == 'rows':
            continue
        if name == 'palettes':
            start = 0x100000 + int(placement['index'], 16) * 32
        else:
            start = int(placement.get('at', placement.get('bank')), 16)
        ranges.append((start, start + len(blob)))
    return ranges


def test_command_registers_one_template_free_slot_on_top_of_selection(work):
    program = selection_program()
    declaration, files = write_declaration(work)
    result, source, output = run(program, work, declaration)
    assert result.returncode == 0, result.stderr
    assert source.read_bytes() == program
    out = (output / 'program.bin').read_bytes()

    # The slot's own resources resolve through the shared lookups.
    state_at = int(files['state'][1]['at'], 16)
    assert long(out, match.STATE_DIRECTORY + 4 * SLOT) == state_at
    assert out[state_at:state_at + len(files['state'][0])] == files['state'][0]
    for table, name in zip(match.ROUTINE_TABLES, ('routines_1', 'routines_2')):
        at = long(out, table + 4 * SLOT)
        assert at == int(files[name][1]['at'], 16)
        assert out[at:at + len(files[name][0])] == files[name][0]
    for table, name in ((match.COMMAND_LISTS, 'commands'), (match.SOUND_ROUTES, 'sound')):
        at = long(out, table + 4 * SLOT)
        assert out[at:at + len(files[name][0])] == files[name][0]
    bank = int(files['frames'][1]['bank'], 16)
    assert long(out, match.FRAME_BANKS + 4 * SLOT) == bank - 0x100000
    assert out[bank:bank + len(files['frames'][0])] == files['frames'][0]
    steps_at = match.STEP_DIRECTORY + long(out, match.STEP_DIRECTORY + 4 * SLOT)
    assert out[steps_at:steps_at + len(files['steps'][0])] == files['steps'][0]
    index = int(files['palettes'][1]['index'], 16)
    for variant, table in enumerate(match.PALETTE_TABLES):
        assert word(out, table + 2 * SLOT) == index + 16 * variant
    assert out[0x100000 + index * 32:0x100000 + index * 32 + match.PALETTE_BYTES] == files['palettes'][0]
    rows = files['rows'][0]
    for address, size, offset in match.slot_rows(SLOT):
        assert out[address:address + size] == rows[offset:offset + size]
    assert out[match.REGISTRY + SLOT] == 1

    # Original fighters keep their entries, rows and pair cells.
    for fighter in range(0x25):
        for table in (match.STATE_DIRECTORY, *match.ROUTINE_TABLES):
            assert long(out, table + 4 * fighter) == long(program, table + 4 * fighter)
        for table in match.PALETTE_TABLES:
            assert word(out, table + 2 * fighter) == word(program, table + 2 * fighter)
        for index, (table, _) in enumerate(tables.TABLES):
            relocated = tables.DESTINATION + index * tables.ROW_SIZE * tables.ROWS
            row = fighter * tables.ROW_SIZE
            assert out[relocated + row:relocated + row + tables.ROW_SIZE] == program[table + row:table + row + tables.ROW_SIZE]
        for other in range(0x25):
            cell = match.MATRIX_BASE + fighter * tables.NEW_MATRIX_STRIDE + other * 4
            old = tables.MATRIX + fighter * tables.OLD_MATRIX_STRIDE + other * 4
            assert out[cell:cell + 4] == program[old:old + 4]
    for fighter in range(0x25, 0x3F):
        if fighter != SLOT:
            for table, default in zip(match.ROUTINE_TABLES, match.ROUTINE_DEFAULTS):
                assert long(out, table + 4 * fighter) == default
            assert long(out, match.FRAME_BANKS + 4 * fighter) == 0

    # Selection, Order Select and every other native byte survive; frame sites chain to
    # the selection bank helper instead of replacing it.
    selection.check_installed(out, frame_sites=False)
    for start, end in (*selection.STORAGE, *SELECTION_SLOT_DATA, SELECTION_PALETTE_ASSIGNMENTS):
        assert out[start:end] == program[start:end]
    assert selection.BANK_HELPER.to_bytes(4, 'big') in out[match.AREA:match.AREA_END]
    allowed = owned_ranges(SLOT, files, bank)
    changed = (i for i, (a, b) in enumerate(zip(program, out)) if a != b)
    assert all(any(start <= i < end for start, end in allowed) for i in changed)

    metadata = json.loads((output / 'metadata.json').read_text())
    assert metadata['slot_id'] == '$30'
    assert metadata['input_sha256'] == hashlib.sha256(program).hexdigest()
    assert metadata['program_sha256'] == hashlib.sha256(out).hexdigest()
    assert metadata['counts'] == {'state_entries': 721, 'routine_entries': [16, 16], 'command_records': 2,
                                  'sound_requests': 3, 'frames': 2, 'steps': 2, 'palettes': 64}
    assert {item['name'] for item in metadata['resources']} == set(files) - {'rows'}
    assert metadata['tiles'] == {'first': '0x80400', 'count': 256}


def test_identical_inputs_produce_identical_outputs(work):
    program = selection_program()
    declaration, _ = write_declaration(work)
    first, _, out1 = run(program, work, declaration, 'first')
    second, _, out2 = run(program, work, declaration, 'second')
    assert first.returncode == second.returncode == 0, first.stderr + second.stderr
    for name in ('program.bin', 'metadata.json'):
        assert (out1 / name).read_bytes() == (out2 / name).read_bytes()


TWO_RANGE_FRAME = bytes.fromhex('0002 0002 0702 0102 1239 12 25 7856')
TWO_GRAPHICS_RANGES = (
    {'source_first': '0x11230', 'first': '0x80400', 'count': 10},
    {'source_first': '0x27850', 'first': '0x97800', 'count': 7},
)


def declare_graphics(frame, ranges):
    def change(declaration, directory):
        declaration['resources']['tiles'] = ranges
        (directory / 'frames.bin').write_bytes(frame)
    return change


def test_command_resolves_two_graphics_ranges_in_one_frame(work):
    # One format 2 frame, with two tile numbers in different source ranges
    # and different per-tile attributes. Both directory entries alias it.
    program = selection_program()
    ranges = list(TWO_GRAPHICS_RANGES)
    declaration, _ = write_declaration(work, change=declare_graphics(TWO_RANGE_FRAME, ranges))
    result, source, output = run(program, work, declaration)
    assert result.returncode == 0, result.stderr
    assert source.read_bytes() == program
    assert (work / 'frames.bin').read_bytes() == TWO_RANGE_FRAME
    out = (output / 'program.bin').read_bytes()
    bank = 0x100000 + long(out, match.FRAME_BANKS + 4 * SLOT)
    expected = bytes.fromhex('0002 0002 0702 0102 0409 82 95 7806')
    assert out[bank:bank + len(expected)] == expected
    assert json.loads((output / 'metadata.json').read_text())['tiles'] == ranges


@pytest.mark.parametrize(('extra', 'problem'), (
    ([], 'no declared graphics range'),
    ([{'source_first': '0x27855', 'first': '0xA3400', 'count': 2}], 'ambiguous graphics range'),
), ids=('missing', 'ambiguous'))
def test_command_reports_unresolved_tile_without_publishing(work, extra, problem):
    ranges = list(TWO_GRAPHICS_RANGES[:1 if not extra else 2]) + extra
    program = selection_program()
    declaration, _ = write_declaration(work, change=declare_graphics(TWO_RANGE_FRAME, ranges))
    declaration_bytes = declaration.read_bytes()
    result, source, output = run(program, work, declaration)
    assert result.returncode == 1
    assert f'frame 0: tile 1 (0x27856): {problem}' in result.stderr
    assert source.read_bytes() == program
    assert declaration.read_bytes() == declaration_bytes
    assert (work / 'frames.bin').read_bytes() == TWO_RANGE_FRAME
    assert not output.exists()


def test_command_expands_a_compact_frame_and_keeps_following_directory_entries(work):
    # Format 1 draws a two-tile run through a mask, followed by a blank frame.
    # Entries 0 and 2 alias the run. Its two destinations are not consecutive.
    frame = bytes.fromhex('0003 0008 0003 0701 0103 0001 23FF A0 00 0001 0000')
    ranges = [
        {'source_first': '0x123FF', 'first': '0x80400', 'count': 1},
        {'source_first': '0x12400', 'first': '0x97800', 'count': 1},
    ]
    declaration, _ = write_declaration(work, change=declare_graphics(frame, ranges))
    result, _, output = run(selection_program(), work, declaration)
    assert result.returncode == 0, result.stderr
    out = (output / 'program.bin').read_bytes()
    bank = 0x100000 + long(out, match.FRAME_BANKS + 4 * SLOT)
    expected = bytes.fromhex('0003 0009 0003 0706 0103 A000 0400 80 90 7800 0001 0000')
    assert out[bank:bank + len(expected)] == expected


def test_command_checks_every_tile_in_a_legacy_range(work):
    frame = bytes.fromhex('0001 0001 0102 0008 04FF C0 00')
    ranges = {'first': '0x80400', 'count': 0x100}
    declaration, _ = write_declaration(work, change=declare_graphics(frame, ranges))
    program = selection_program()
    result, source, output = run(program, work, declaration)
    assert result.returncode == 1
    assert 'frame 0: tile 1 (0x80500): no declared graphics range' in result.stderr
    assert source.read_bytes() == program
    assert not output.exists()


@pytest.mark.parametrize(('frame', 'expected'), (
    ('0001 0700 0102 0001 1230 C000', '0001 0700 0102 0008 0400 C000'),
    ('0001 0703 0102 0012 1230 1231', '0001 0703 0102 0082 0400 0401'),
    ('0001 0704 0102 1212 3031', '0001 0704 0102 0482 0001'),
    ('0001 0705 0102 C000 1230 12 14 1231', '0001 0705 0102 C000 0400 82 84 0401'),
    ('0001 0706 0102 C000 1230 12 14 1231', '0001 0706 0102 C000 0400 82 84 0401'),
    ('0001 0707 0103 0012 A000 1230 1231', '0001 0707 0103 0082 A000 0400 0401'),
    ('0001 0708 0103 0012 A000 1230 1231', '0001 0708 0103 0082 A000 0400 0401'),
    ('0001 0709 0103 1212 A000 3031', '0001 0709 0103 0482 A000 0001'),
    ('0001 070A 0103 1212 A0 3031', '0001 070A 0103 0482 A0 0001'),
), ids=('format-0', 'format-3', 'format-4', 'format-5', 'format-6', 'format-7', 'format-8', 'format-9', 'format-A'))
def test_command_remaps_tiles_in_each_native_encoding(work, frame, expected):
    ranges = {'source_first': '0x11230', 'first': '0x80400', 'count': 2}
    declaration, _ = write_declaration(work, change=declare_graphics(bytes.fromhex(frame), ranges))
    result, _, output = run(selection_program(), work, declaration)
    assert result.returncode == 0, result.stderr
    out = (output / 'program.bin').read_bytes()
    bank = 0x100000 + long(out, match.FRAME_BANKS + 4 * SLOT)
    assert out[bank:bank + len(bytes.fromhex(frame))] == bytes.fromhex(expected)


def remove(field):
    def change(declaration, _):
        del declaration['resources'][field]
    return change


def place(field, **placement):
    def change(declaration, _):
        declaration['resources'][field].update(placement)
    return change


def replace_blob(field, blob):
    def change(declaration, directory):
        (directory / f'{field}.bin').write_bytes(blob)
    return change


def add(key, value):
    def change(declaration, _):
        declaration[key] = value
    return change


def borrowed_state(program):
    return bytes(program[STATE_TABLE_OF_00:STATE_TABLE_OF_00 + 4 * match.STATE_ENTRIES])


def tampered(address, value):
    def edit(program):
        program[address] = value
        return program
    return edit


REJECTIONS = (
    ('selection hook', tampered(selection.LOOKUP_SITES[1] + 3, 0x77), None, 'unexpected selection hook at 0x914A'),
    ('frame hook', tampered(selection.FRAME_SITES[2] + 5, 0x77), None, 'unexpected selection hook at 0x10D26'),
    ('selection navigation', tampered(0x9523, 10), None, 'unexpected selection configuration at 0x9523'),
    ('selection directory', tampered(0x380000 + 0x2C * 4 + 3, 2), None,
     'unexpected selection configuration at 0x3800B0'),
    ('no selection', lambda _: stock_like_program(), None, 'Selection Import Stage'),
    ('missing sound', None, remove('sound'), 'missing required slot routing: sound'),
    ('missing state', None, remove('state'), 'missing required slot routing: state'),
    ('template', None, add('template_id', '0x00'), 'Template Fighter'),
    ('short state', None, replace_blob('state', bytes(4 * 720)), 'state table must have 721 entries'),
    ('state hole', None, replace_blob('state', b'\xff' * 4 * 721), 'incomplete state routing'),
    ('borrowed state', None, 'borrowed', 'copies the state table of original fighter $00'),
    ('unterminated commands', None, replace_blob('commands', bytes(12)), 'command list'),
    ('empty sound', None, replace_blob('sound', b'\xff\xff'), 'sound routing'),
    ('selection storage', None, place('state', at='0x54000'), "'state' at 0x54000-0x54B44 is outside the fixed slot space"),
    ('overlap', None, place('sound', at='0x56C90'), "'commands' (0x56C80-0x56C9C) overlaps 'sound' (0x56C90-0x56C98)"),
    ('frame bank', None, place('frames', bank='0x2F0000'), 'frame bank'),
    ('steps outside window', None, place('steps', at='0x6FF000'), "'steps' must lie in the readable window"),
    ('selection palettes', None, place('palettes', index='0x77F0'), "'palettes' (0x1EFE00-0x1F0600) overlaps selection storage"),
    ('occupied', tampered(0x56008, 0), None, "'state' at 0x56000-0x56B44 is not empty"),
    ('selection tiles', None, place('tiles', first='0x80200'), 'overlaps the selection tiles'),
    ('overlapping destinations', None, declare_graphics(TWO_RANGE_FRAME, [
        TWO_GRAPHICS_RANGES[0], {**TWO_GRAPHICS_RANGES[1], 'first': '0x80408'},
    ]), 'tiles[0] destination 0x80400-0x8040A overlaps tiles[1] destination 0x80408-0x8040F'),
    ('truncated frame record', None, replace_blob('frames', TWO_RANGE_FRAME[:-1]), 'frame 0: truncated frame body'),
    ('slot', None, add('slot_id', '0x33'), 'unsupported match slot $33'),
)


@pytest.mark.parametrize('case', REJECTIONS, ids=[case[0] for case in REJECTIONS])
def test_command_rejects_with_a_diagnostic_and_publishes_nothing(work, case):
    _, edit_program, change, message = case
    program = selection_program()
    if edit_program:
        program = edit_program(program)
    if change == 'borrowed':
        change = replace_blob('state', borrowed_state(program))
    declaration, _ = write_declaration(work, change=change)
    result, source, output = run(program, work, declaration)
    assert result.returncode == 1, result.stdout
    assert message in result.stderr
    assert source.read_bytes() == program
    assert not output.exists()


def test_a_registered_slot_cannot_be_registered_again(work):
    declaration, _ = write_declaration(work)
    first, _, output = run(selection_program(), work, declaration)
    assert first.returncode == 0, first.stderr
    registered = (output / 'program.bin').read_bytes()
    again, source, repeat = run(registered, work, declaration, 'repeat')
    assert again.returncode == 1
    assert 'slot $30 is already registered' in again.stderr
    assert source.read_bytes() == registered
    assert not repeat.exists()


def test_an_existing_output_is_never_overwritten(work):
    declaration, _ = write_declaration(work)
    (work / 'out').mkdir()
    result, _, output = run(selection_program(), work, declaration)
    assert result.returncode == 1 and 'already exists' in result.stderr
    assert list(output.iterdir()) == []


def test_command_refuses_paths_outside_private():
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        declaration, _ = write_declaration(directory)
        result, _, output = run(selection_program(), directory, declaration)
        assert result.returncode == 1 and 'private/' in result.stderr
        assert not output.exists()
