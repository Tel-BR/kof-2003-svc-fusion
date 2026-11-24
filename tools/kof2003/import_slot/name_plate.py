"""Give the imported ID $30 its own in-fight name plate, spelt with the game's own plate letters.

[DEPRECATED / ARCHIVED PROTOTYPE - DO NOT REUSE]:
The letter-splicing method implemented here (cutting letters out of other fighters' plates,
e.g. GUILE = [(0x1E, 0), (0x02, 1), ...]) was officially rejected by the owner and ADR 0005.
It is superseded by the declared KOF 2003 Name Alphabet (special-ops-trio ticket 02), which
extracts the true glyph font and draws missing glyphs (hyphen) in matching style.
See docs/legacy/guile-hugo-prototypes-archival.md. Kept strictly for backward test compatibility.

The plate under each life bar is a run of fix-layer tiles: $1F864 fills, for the six team
slots, a name code read from the byte table $6E9D0 (two bytes per ID); $1F8AC reads the
plate's screen position from the word table $6EA50 by that code; and the text engine at
$1ED44 draws the code's string from the offsets at $6EA9E (a length byte, then tile codes;
tile = $C00 + code, fix palette 2). Every name is drawn art, but the letters share one
font with a shared outline column between letters, so a new name can be spelt by cutting
letters out of existing plates.

This step, run after svc_solo_slice.py, writes a new private program image and S ROM:

* the new plate's tiles go to free codes ($B6 up) of both plate pages: $B00 (Player 1, the
  name 6 pixels from the left edge) and $C00 (Player 2, 6 pixels from the right edge), in
  every fix bank that holds the plate pages;
* $30's two entries of $6E9D0 get a new name code ($4E, one past the last original);
* the read of $6EA9E at $1ED50 and of $6EA50 at $1F8AC go through two short routines at
  $53500 that return the new string and position for the new code and repeat the original
  instructions otherwise;
* the plate routine of wire_slot_lookups.py ($53180) stops mapping the ID through the
  presentation map ($30 -> source fighter), so each ID reads its own entry; original IDs
  map to themselves there, so nothing changes for them.

Nothing here carries game data: the letters are named by (plate code, letter index) and
read from the user's own files under private/. Code changes need a native rebuild.
"""
import argparse
import hashlib
import sys
from pathlib import Path

PRIVATE = Path(__file__).resolve().parents[3] / 'private'
PROGRAM_SIZE, SROM_SIZE = 0x900000, 0x80000
IMPORTED_ID = 0x30
NAME_CODES, POSITIONS, STRINGS = 0x6E9D0, 0x6EA50, 0x6EA9E
ORIGINAL_CODES = 0x4E            # codes 0, 2, ... $4C are the original plates
NEW_CODE = 0x4E
PLATE_PAGE = 0xC00               # Player 2 plates: tile = page + code ($2C00 attribute), name 6 px from the right
LEFT_PAGE = 0xB00                # Player 1 plates: default $2B00 attribute, the same names 6 px from the left
EDGE = 6                         # blank pixels between the name and the plate's aligned edge
FIX_BANK_TILES = 0x1000          # tiles per fix bank (KOF2000 fix banking, 512 KiB S ROM)
FIRST_FREE_CODE = 0xB6
OUTLINE = 10                     # palette index of the plate's outline colour
TILE_WIDTH, ROWS = 8, 8
# Plate position by length in tiles (read off $6EA50: one tile less moves 32 units right).
POSITION_BY_TILES = {2: 0x7487, 3: 0x7467, 4: 0x7447, 5: 0x7427, 6: 0x7407, 7: 0x73E7}

ROUTINES = 0x53500
ROUTINES_END = 0x53580
STRING_SITE, STRING_CODE = 0x1ED50, bytes.fromhex('47f90006ea9e d6f30000')
POSITION_SITE, POSITION_CODE = 0x1F8AC, bytes.fromhex('41f90006ea50 32300000')
MAP_CALL, MAP_CALL_CODE = 0x53184, bytes.fromhex('4eb900053140')   # in wire_slot_lookups' $53180
MAP_ROUTINE = bytes.fromhex('703f c010')                            # moveq #$3f,d0 ; and.b (a0),d0 (as $53180 starts)
NOP, JSR, RTS = bytes.fromhex('4e71'), bytes.fromhex('4eb9'), bytes.fromhex('4e75')

# Guile: G of GATO, U of DUOLON, I of YURI, L and E of LEONA (plate code, letter index).
GUILE = [(0x1E, 0), (0x02, 1), (0x10, 3), (0x18, 0), (0x18, 1)]
# Hugo: H of ASH, U of DUOLON, G of GATO, O of DUOLON.
HUGO = [(0x00, 2), (0x02, 1), (0x1E, 0), (0x02, 2)]


def long(value):
    return value.to_bytes(4, 'big')


def word(data, offset):
    return int.from_bytes(data[offset:offset + 2], 'big')


# ---------------------------------------------------------------- fix tiles

FIX_HALVES = (0x10, 0x18, 0x00, 0x08)   # byte groups for pixel pairs 0-1, 2-3, 4-5, 6-7


def decode_tile(srom, tile):
    data = srom[tile * 32:tile * 32 + 32]
    return [[(data[base + y] >> (4 * (x & 1))) & 15 for half, base in enumerate(FIX_HALVES)
             for x in (2 * half, 2 * half + 1)] for y in range(ROWS)]


def encode_tile(pixels):
    data = bytearray(32)
    for y in range(ROWS):
        for half, base in enumerate(FIX_HALVES):
            data[base + y] = pixels[y][2 * half] | (pixels[y][2 * half + 1] << 4)
    return bytes(data)


def plate_string(program, code):
    at = STRINGS + word(program, STRINGS + code)
    return list(program[at + 1:at + 1 + program[at]])


def plate_pixels(program, srom, code):
    rows = [[] for _ in range(ROWS)]
    for tile_code in plate_string(program, code):
        tile = decode_tile(srom, PLATE_PAGE + tile_code)
        for y in range(ROWS):
            rows[y] += tile[y]
    return rows


def letters(rows):
    """Cut a plate into letters at the columns that hold only outline or nothing."""
    used = [x for x in range(len(rows[0])) if any(row[x] for row in rows)]
    if not used:
        return []
    rows = [row[used[0]:used[-1] + 1] for row in rows]
    cuts = [x for x in range(len(rows[0])) if all(row[x] in (0, OUTLINE) for row in rows)]
    return [[row[a:b + 1] for row in rows] for a, b in zip(cuts, cuts[1:]) if b - a > 1]


def compose(glyphs):
    """Join letters, sharing the outline column between neighbours."""
    rows = [[] for _ in range(ROWS)]
    for glyph in glyphs:
        for y in range(ROWS):
            if rows[y]:
                rows[y][-1] = rows[y][-1] or glyph[y][0]
                rows[y] += glyph[y][1:]
            else:
                rows[y] += glyph[y]
    return rows


def tiles_for(rows, align):
    """The name in whole tiles, EDGE pixels from the left or the right edge; returns encoded tiles."""
    width = len(rows[0])
    count = -(-(width + EDGE) // TILE_WIDTH)
    if count not in POSITION_BY_TILES:
        raise ValueError('the name does not fit a plate')
    left = EDGE if align == 'left' else count * TILE_WIDTH - EDGE - width
    padded = [[0] * left + row + [0] * (count * TILE_WIDTH - width - left) for row in rows]
    return [encode_tile([row[t * TILE_WIDTH:(t + 1) * TILE_WIDTH] for row in padded]) for t in range(count)]


# ---------------------------------------------------------------- program

def routines(string_at, position):
    string_routine = (bytes.fromhex('0c40') + NEW_CODE.to_bytes(2, 'big') +   # cmpi.w #NEW,d0
                      bytes.fromhex('6608') +                                 # bne.s original
                      bytes.fromhex('47f9') + long(string_at) + RTS +         # lea string,a3 ; rts
                      STRING_CODE + RTS)                                      # original: lea/adda ; rts
    position_routine = (bytes.fromhex('0c40') + NEW_CODE.to_bytes(2, 'big') +  # cmpi.w #NEW,d0
                        bytes.fromhex('6606') +                                # bne.s original
                        bytes.fromhex('323c') + position.to_bytes(2, 'big') + RTS +  # move.w #pos,d1 ; rts
                        POSITION_CODE + RTS)
    return string_routine, position_routine


def install_plate(program, srom, letter_sources=GUILE):
    if len(program) != PROGRAM_SIZE or len(srom) != SROM_SIZE:
        raise ValueError('unexpected program or S ROM size')
    for site, code in ((STRING_SITE, STRING_CODE), (POSITION_SITE, POSITION_CODE), (MAP_CALL, MAP_CALL_CODE)):
        if program[site:site + len(code)] != code:
            raise ValueError(f'unexpected code at 0x{site:X}')
    if program[MAP_CALL - len(MAP_ROUTINE):MAP_CALL] != MAP_ROUTINE:
        raise ValueError('the plate lookup is not the one wire_slot_lookups.py writes')
    if word(program, STRINGS) != ORIGINAL_CODES:
        raise ValueError('unexpected plate string table')
    entry = NAME_CODES + 2 * IMPORTED_ID
    shared = program[NAME_CODES + 2 * 0x25]
    if program[entry:entry + 2] != bytes([shared, shared]):
        raise ValueError('ID $30 already has its own plate entries')
    if program[ROUTINES:ROUTINES_END] != b'\xff' * (ROUTINES_END - ROUTINES):
        raise ValueError('routine space is not empty')

    glyphs = []
    for code, index in letter_sources:
        cut = letters(plate_pixels(program, srom, code))
        if index >= len(cut):
            raise ValueError(f'plate 0x{code:02X} has no letter {index}')
        glyphs.append(cut[index])
    name = compose(glyphs)
    pages = {LEFT_PAGE: tiles_for(name, 'left'), PLATE_PAGE: tiles_for(name, 'right')}
    tiles = pages[PLATE_PAGE]
    codes = list(range(FIRST_FREE_CODE, FIRST_FREE_CODE + len(tiles)))
    new_srom = bytearray(srom)
    page_bytes = FIX_BANK_TILES * 32

    def plate_page(bank):
        start = bank * page_bytes
        return [srom[start + (page + c) * 32:start + (page + c) * 32 + 32]
                for page in pages for c in range(FIRST_FREE_CODE)]

    banks = [b for b in range(SROM_SIZE // page_bytes) if plate_page(b) == plate_page(0)]
    for bank in banks:
        for page, page_tiles in pages.items():
            slots = [bank * page_bytes + (page + c) * 32 for c in codes]
            if any(srom[s:s + 32] != bytes(32) for s in slots):
                raise ValueError(f'plate tile slots of fix bank {bank} page 0x{page:X} are not free')
            for s, tile in zip(slots, page_tiles):
                new_srom[s:s + 32] = tile

    string_at = ROUTINES + 0x40
    string_routine, position_routine = routines(string_at, POSITION_BY_TILES[len(tiles)])
    result = bytearray(program)
    result[ROUTINES:ROUTINES + len(string_routine)] = string_routine
    position_at = ROUTINES + len(string_routine)
    result[position_at:position_at + len(position_routine)] = position_routine
    result[string_at:string_at + 1 + len(codes)] = bytes([len(codes)] + codes)
    result[STRING_SITE:STRING_SITE + 10] = JSR + long(ROUTINES) + NOP * 2
    result[POSITION_SITE:POSITION_SITE + 10] = JSR + long(position_at) + NOP * 2
    result[MAP_CALL:MAP_CALL + 6] = NOP * 3
    result[entry:entry + 2] = bytes([NEW_CODE, NEW_CODE])
    return bytes(result), bytes(new_srom), len(tiles), len(banks)


def prepare(program_in, program_out, program_hash, srom_in, srom_out, srom_hash, letter_sources=GUILE):
    private = PRIVATE.resolve(strict=True)
    for path in (program_in, program_out, srom_in, srom_out):
        if not path.resolve().is_relative_to(private):
            raise ValueError('every input and output must be inside private/')
    program, srom = program_in.read_bytes(), srom_in.read_bytes()
    if hashlib.sha256(program).hexdigest() != program_hash.lower():
        raise ValueError('program SHA-256 does not match the supplied identity')
    if hashlib.sha256(srom).hexdigest() != srom_hash.lower():
        raise ValueError('S ROM SHA-256 does not match the supplied identity')
    new_program, new_srom, count, banks = install_plate(program, srom, letter_sources=letter_sources)
    if program_out.exists() or srom_out.exists():
        raise ValueError('an output already exists')
    with program_out.open('xb') as out:
        out.write(new_program)
    with srom_out.open('xb') as out:
        out.write(new_srom)
    return count, banks


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('program_in', type=Path)
    parser.add_argument('program_out', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--srom', required=True, type=Path)
    parser.add_argument('--srom-out', required=True, type=Path)
    parser.add_argument('--srom-sha256', required=True)
    args = parser.parse_args()
    try:
        count, banks = prepare(args.program_in, args.program_out, args.sha256, args.srom, args.srom_out,
                               args.srom_sha256)
    except (OSError, ValueError) as error:
        print(f'Cannot install the name plate: {error}', file=sys.stderr)
        return 1
    print(f'Installed a {count}-tile name plate for ID $30 in {banks} fix bank(s). Rebuild native code.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
