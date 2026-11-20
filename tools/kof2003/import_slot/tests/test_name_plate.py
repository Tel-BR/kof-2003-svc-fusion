"""The name-plate step, exercised on invented program and S ROM data only."""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOOL = ROOT / 'tools/kof2003/import_slot/name_plate.py'
sys.path.insert(0, str(TOOL.parent))
import name_plate as N  # noqa: E402

O = N.OUTLINE


def glyph(fill):
    """An invented 4-pixel-wide letter: outline box around one interior colour."""
    return [[O, O, O, O]] + [[O, fill, fill, O] for _ in range(5)] + [[O, O, O, O], [0, 0, 0, 0]]


def invented():
    program = bytearray(N.PROGRAM_SIZE)
    program[N.ROUTINES:N.ROUTINES_END] = b'\xff' * (N.ROUTINES_END - N.ROUTINES)
    program[N.STRING_SITE:N.STRING_SITE + 10] = N.STRING_CODE
    program[N.POSITION_SITE:N.POSITION_SITE + 10] = N.POSITION_CODE
    program[N.MAP_CALL - 4:N.MAP_CALL] = N.MAP_ROUTINE
    program[N.MAP_CALL:N.MAP_CALL + 6] = N.MAP_CALL_CODE
    for i in range(64):
        program[N.NAME_CODES + i] = 0x4C if i >= 0x4A else i & ~1
    # Plates: offsets table of 39 words, then strings; plate 0 = two tiles holding letters 1 and 2.
    program[N.STRINGS:N.STRINGS + 2] = N.ORIGINAL_CODES.to_bytes(2, 'big')
    at = N.STRINGS + N.ORIGINAL_CODES
    program[at:at + 3] = bytes([2, 0x10, 0x11])
    srom = bytearray(N.SROM_SIZE)
    rows = N.compose([glyph(1), glyph(2), glyph(3)])          # 10 px
    for page, left in ((N.PLATE_PAGE, 0), (N.LEFT_PAGE, 6)):
        padded = [[0] * left + row + [0] * (16 - left - len(row)) for row in rows]
        for t, code in enumerate((0x10, 0x11)):
            for bank in (0, 3):                                 # banks 1 and 2 hold other tiles
                tile = bank * 0x1000 + page + code
                srom[tile * 32:tile * 32 + 32] = N.encode_tile([row[8 * t:8 * t + 8] for row in padded])
    srom[0x1000 * 32:0x1000 * 32 + 32] = b'\x11' * 32
    srom[0x2000 * 32:0x2000 * 32 + 32] = b'\x22' * 32
    return program, srom


def test_tiles_round_trip():
    pixels = [[(x + y) % 16 for x in range(8)] for y in range(8)]
    assert N.decode_tile(N.encode_tile(pixels), 0) == pixels


def test_letters_are_cut_at_shared_outline_columns():
    program, srom = invented()
    cut = N.letters(N.plate_pixels(program, srom, 0))
    assert [g[1][1] for g in cut] == [1, 2, 3]


def test_plate_is_spelt_into_free_tiles_and_wired_for_id_30_only():
    program, srom = invented()
    new_program, new_srom, count, banks = N.install_plate(bytes(program), bytes(srom), [(0, 2), (0, 0), (0, 1)])
    assert count == 2 and banks == 2
    right = N.decode_tile(new_srom, N.PLATE_PAGE + N.FIRST_FREE_CODE)
    assert right[1] == [O, 3, 3, O, 1, 1, O, 2]                 # 10 px, 6 px from the right edge
    left = N.decode_tile(new_srom, N.LEFT_PAGE + N.FIRST_FREE_CODE)
    assert left[1] == [0, 0, 0, 0, 0, 0, O, 3]                  # 6 px from the left edge
    assert N.decode_tile(new_srom, 0x3000 + N.LEFT_PAGE + N.FIRST_FREE_CODE) == left
    assert new_srom[(0x1000 + N.PLATE_PAGE + N.FIRST_FREE_CODE) * 32:][:32] == bytes(32)
    assert new_program[N.NAME_CODES + 0x60:N.NAME_CODES + 0x62] == bytes([N.NEW_CODE] * 2)
    assert new_program[N.NAME_CODES:N.NAME_CODES + 0x60] == program[N.NAME_CODES:N.NAME_CODES + 0x60]
    assert new_program[N.STRING_SITE:N.STRING_SITE + 6] == N.JSR + N.long(N.ROUTINES)
    assert new_program[N.MAP_CALL:N.MAP_CALL + 6] == N.NOP * 3
    string_at = N.ROUTINES + 0x40
    assert new_program[string_at:string_at + 3] == bytes([2, N.FIRST_FREE_CODE, N.FIRST_FREE_CODE + 1])
    # The string routine repeats the original instructions for every other code.
    assert N.STRING_CODE in new_program[N.ROUTINES:N.ROUTINES + 0x20]
    assert N.POSITION_CODE in new_program[N.ROUTINES:N.ROUTINES + 0x40]


def test_refuses_a_program_whose_plate_lookup_is_unexpected():
    program, srom = invented()
    program[N.MAP_CALL:N.MAP_CALL + 6] = b'\0' * 6
    try:
        N.install_plate(bytes(program), bytes(srom), [(0, 0)])
    except ValueError as error:
        assert '0x53184' in str(error)
    else:
        raise AssertionError('an unexpected program was accepted')


def test_command_refuses_a_wrong_hash_and_writes_nothing():
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        p, s = Path(temp) / 'p.bin', Path(temp) / 's.s1'
        p.write_bytes(b'\0' * 4)
        s.write_bytes(b'\0' * 4)
        run = subprocess.run([sys.executable, str(TOOL), str(p), str(Path(temp) / 'o.bin'), '--sha256', '0' * 64,
                              '--srom', str(s), '--srom-out', str(Path(temp) / 'o.s1'),
                              '--srom-sha256', hashlib.sha256(b'\0' * 4).hexdigest()], capture_output=True, text=True)
        assert run.returncode == 1 and not (Path(temp) / 'o.bin').exists()
