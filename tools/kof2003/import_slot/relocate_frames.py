"""Copy one fighter's frame directory into its own bank and make the frame readers select it.

All original frame directories live in one bank, and KOF 2003's NEO-PVC chip maps 8 KiB
of RAM over the top of that window ($2FE000-$2FFFFF), so there is no room left for an
imported fighter. By the owner's decision imported frame data lives in another bank
selected per ID. This step copies the chosen fighter's directory to unused banked space
outside the frame bank, at the start of its own window, and redirects its tiles to the
Added Space. The first installation creates a 64-entry table of bank values and
three short routines. Later installations reuse the readers and add one table
entry for each new imported ID:

* the three layers of the frame lookup ($0109F4; directory sites $010B0A, $010C38, $010D66) select the bank of the object's ID and,
  for an ID with its own bank, take the directory from the start of that window; the
  frame pointers they store (+$60, +$6E, +$7C) then carry that ID in their top byte,
  which the 68000's 24-bit address bus ignores;
* the three sprite layers of the drawer ($0F85D4, $0F8704, $0F8834) select the bank named
  by the top byte of the frame pointer they draw, so a pointer copied into another
  object still reads its own bank.

Original IDs keep the frame bank and untagged pointers. The input is never changed;
rebuild native code after preparing the image (the readers change). The matching
graphics copy and a 128 MiB descriptor are still required.
"""
import argparse
import hashlib
import sys
from pathlib import Path
from typing import Callable, NamedTuple

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = ROOT / 'private'
PROGRAM_SIZE = 0x900000
IMPORTED_ID = 0x30
ENTRIES = 64
# The frame directory table and every original directory are in the bank that starts at
# this file offset; the game selects it with this bank value (file offset - $100000).
BANK = 0x200000
BANK_VALUE_BASE = 0x100000
FRAME_BANK_VALUE = BANK - BANK_VALUE_BASE
# The NEO-PVC chip maps 8 KiB of RAM over $2FE000-$2FFFFF of the window, whatever the bank,
# so only $FE000 bytes of a window read back as program data.
PVC_WINDOW = 0x2FE000
WINDOW_DATA = PVC_WINDOW - 0x200000
# Bank values below $100000 mean "fixed area" to the game's pointer conversions, so an own
# bank must start after the frame bank and its PVC-shadowed top.
FRAME_BANK_END = BANK + 0x100000
# Free fixed space after the opponent proxy routine ($53300-$5333F).
AREA, AREA_END = 0x53340, 0x53500
TABLE = AREA
BANK_ROUTINE = TABLE + 4 * ENTRIES

# Original instructions at the sites (generic 68000 encodings).
MOVEM_SAVE = bytes.fromhex('48e78100')                  # movem.l d0/d7,-(a7)
MOVE_FRAME_BANK = bytes.fromhex('203c00100000')         # move.l #$100000,d0
STORE_BANK = bytes.fromhex('23c0002ff000')              # move.l d0,$2ff000
DIRECTORY_CODE = bytes.fromhex('43f900200000d3f12000')  # lea $200000,a1 ; adda.l (a1,d2.w),a1
LOAD_DRAWN_FRAME = bytes.fromhex('226d07a6')            # movea.l ($7a6,a5),a1
LOOKUP_SITES = (0x10AB8, 0x10BF8, 0x10D26)
DIRECTORY_SITES = (0x10B0A, 0x10C38, 0x10D66)
DRAW_SITES = (0xF85D4, 0xF8704, 0xF8834)
DRAW_LOAD_DISTANCE = 0x40   # from each drawer's bank value to its load of the drawn frame
JSR, NOP = b'\x4e\xb9', b'\x4e\x71'


def _long(value):
    return value.to_bytes(4, 'big')


# New, hand-assembled routines.
# Bank of the object at a4: d0 = TABLE[ID], with the lookup's own clamp of IDs above $3F.
BANK_CODE = (bytes.fromhex('302c001e') +        # move.w ($1e,a4),d0
             bytes.fromhex('0c40003f') +        # cmpi.w #$3f,d0
             bytes.fromhex('6302') +            # bls.s +2
             bytes.fromhex('7000') +            # moveq #0,d0
             bytes.fromhex('d040d040') +        # add.w d0,d0 ; add.w d0,d0
             bytes.fromhex('2f09') +            # move.l a1,-(a7)
             bytes.fromhex('43f9') + _long(TABLE) +  # lea TABLE,a1
             bytes.fromhex('20310000') +        # move.l (a1,d0.w),d0
             bytes.fromhex('225f') +            # movea.l (a7)+,a1
             bytes.fromhex('4e75'))             # rts
DIRECTORY_ROUTINE = BANK_ROUTINE + len(BANK_CODE)
# Directory of the ID in d2 (4 * ID, as the lookup computed it): a1 = start of the directory.
# Frame-bank IDs repeat the displaced instructions; an own-bank ID's directory is at the
# start of its window and a1 carries the ID in its top byte. Every other register is kept.
DIRECTORY_CODE_NEW = (bytes.fromhex('2f00') +           # move.l d0,-(a7)
                      bytes.fromhex('43f9') + _long(TABLE) +  # lea TABLE,a1
                      bytes.fromhex('20312000') +       # move.l (a1,d2.w),d0
                      bytes.fromhex('0c80') + _long(FRAME_BANK_VALUE) +  # cmpi.l #$100000,d0
                      bytes.fromhex('660e') +           # bne.s own
                      DIRECTORY_CODE +                  # (displaced)
                      bytes.fromhex('201f') +           # move.l (a7)+,d0
                      bytes.fromhex('4e75') +           # rts
                      bytes.fromhex('7000') +           # own: moveq #0,d0
                      bytes.fromhex('3002') +           # move.w d2,d0
                      bytes.fromhex('ed48') +           # lsl.w #6,d0      (ID << 8)
                      bytes.fromhex('4840') +           # swap d0          (ID << 24)
                      bytes.fromhex('0680') + _long(0x200000) +  # addi.l #$200000,d0
                      bytes.fromhex('2240') +           # movea.l d0,a1
                      bytes.fromhex('201f') +           # move.l (a7)+,d0
                      bytes.fromhex('4e75'))            # rts
DRAW_ROUTINE = DIRECTORY_ROUTINE + len(DIRECTORY_CODE_NEW)
# Bank of the frame about to be drawn: d0 = TABLE[top byte of ($7a6,a5)]; untagged
# original pointers give entry 0, the frame bank.
DRAW_CODE = (bytes.fromhex('202d07a6') +        # move.l ($7a6,a5),d0
             bytes.fromhex('e198') +            # rol.l #8,d0
             bytes.fromhex('0240003f') +        # andi.w #$3f,d0
             bytes.fromhex('d040d040') +        # add.w d0,d0 ; add.w d0,d0
             bytes.fromhex('2f09') +            # move.l a1,-(a7)
             bytes.fromhex('43f9') + _long(TABLE) +  # lea TABLE,a1
             bytes.fromhex('20310000') +        # move.l (a1,d0.w),d0
             bytes.fromhex('225f') +            # movea.l (a7)+,a1
             bytes.fromhex('4e75'))             # rts
ROUTINES = BANK_CODE + DIRECTORY_CODE_NEW + DRAW_CODE
READER_PATCHES = (
    *((site, MOVE_FRAME_BANK, JSR + _long(BANK_ROUTINE)) for site in LOOKUP_SITES),
    *((site, DIRECTORY_CODE, JSR + _long(DIRECTORY_ROUTINE) + NOP * 2) for site in DIRECTORY_SITES),
    *((site, MOVE_FRAME_BANK, JSR + _long(DRAW_ROUTINE)) for site in DRAW_SITES),
)


def read_word(data, offset):
    return int.from_bytes(data[offset:offset + 2], 'big')


def read_long(data, offset):
    return int.from_bytes(data[offset:offset + 4], 'big')


WORD_MASKS = (0, 5, 7, 9)
BYTE_MASKS = (1, 6, 8, 10)
EXPLICIT_TILES = (2, 5, 6)
WORD_TILES = (3, 7, 8)
TILE_BYTES = (0, 0, 3, 2, 1, 3, 3, 2, 2, 1, 1)


class FrameLayout(NamedTuple):
    masks: int
    tiles: int
    drawn: int


def _frame_layout(data: bytes | bytearray, start: int, limit: int) -> FrameLayout:
    if start + 4 > limit:
        raise ValueError('truncated frame header')
    fmt, columns, rows = data[start + 1:start + 4]
    if fmt > 10 or (fmt in WORD_MASKS and rows > 16) or (fmt in BYTE_MASKS and rows > 8):
        raise ValueError('unsupported frame format or row count')
    body = start + 4
    if not columns or not rows:
        return FrameLayout(body, body, 0)
    masks = body
    if fmt in (0, 1):
        masks += 4
    if fmt in (3, 4, 7, 8, 9, 10):
        masks += 2

    tiles = masks
    if fmt in WORD_MASKS:
        tiles += columns * 2
    elif fmt in BYTE_MASKS:
        tiles += (columns + 1) & ~1 if fmt in (6, 8) else columns
    if tiles > limit:
        raise ValueError('truncated frame body')
    if fmt in WORD_MASKS:
        drawn = sum((read_word(data, offset) >> (16 - rows)).bit_count() for offset in range(masks, tiles, 2))
    elif fmt in BYTE_MASKS:
        drawn = sum((mask >> (8 - rows)).bit_count() for mask in data[masks:masks + columns])
    else:
        drawn = columns * rows

    if tiles + TILE_BYTES[fmt] * drawn > limit:
        raise ValueError('truncated frame body')
    return FrameLayout(masks, tiles, drawn)


def _explicit_tile_offsets(start: int, index: int) -> tuple[int, int]:
    cursor = start + 3 * index
    # Each pair is stored as word, attribute, attribute, word.
    return (cursor + 1, cursor) if index % 2 else (cursor, cursor + 2)


def move_frame(data, start, limit):
    _, tiles, drawn = _frame_layout(data, start, limit)
    fmt, columns, rows = data[start + 1:start + 4]
    if not columns or not rows:
        return

    def raise_attribute(offset, bit=0x80):
        if data[offset] & bit:
            raise ValueError('frame already refers to Added Space')
        data[offset] |= bit

    if fmt in (0, 1):
        raise_attribute(start + 5, 8)
    elif fmt in EXPLICIT_TILES:
        for index in range(drawn):
            _, attribute = _explicit_tile_offsets(tiles, index)
            raise_attribute(attribute)
    else:
        raise_attribute(start + 5)


def remap_frame(record: bytes, resolve: Callable[[int, int], int]) -> bytes:
    """Resolve one native frame's tiles, expanding compact encodings when necessary."""
    masks, tiles, drawn = _frame_layout(record, 0, len(record))
    if not drawn:
        return record
    fmt, columns = record[1:3]
    result = bytearray(record)
    if fmt in EXPLICIT_TILES:
        for index in range(drawn):
            tile_at, attribute_at = _explicit_tile_offsets(tiles, index)
            attr = record[attribute_at]
            source = ((attr >> 4) << 16) | read_word(record, tile_at)
            destination = resolve(index, source)
            result[tile_at:tile_at + 2] = (destination & 0xFFFF).to_bytes(2, 'big')
            result[attribute_at] = ((destination >> 16) << 4) | (attr & 0xF)
        return bytes(result)

    if fmt in (0, 1):
        attribute = 0
        first = ((record[5] & 0xF) << 16) | read_word(record, 6)
        destinations = [resolve(index, first + index) for index in range(drawn)]
        first = destinations[0]
        if all(tile == first + index for index, tile in enumerate(destinations)):
            result[5] = (record[5] & 0xF0) | (first >> 16)
            result[6:8] = (first & 0xFFFF).to_bytes(2, 'big')
            return bytes(result)
    else:
        attribute = record[5] & 0xF
        width = 2 if fmt in WORD_TILES else 1
        page_bits = 8 * width
        high = (record[5] >> 4) << 16
        if width == 1:
            high |= record[4] << 8
        destinations = [resolve(index, high | int.from_bytes(record[at:at + width], 'big'))
                        for index, at in enumerate(range(tiles, tiles + width * drawn, width))]
        first = destinations[0]
        if all(tile >> page_bits == first >> page_bits for tile in destinations):
            result[5] = ((first >> 16) << 4) | attribute
            if width == 1:
                result[4] = (first >> 8) & 0xFF
            low_mask = (1 << page_bits) - 1
            for index, tile in enumerate(destinations):
                at = tiles + width * index
                result[at:at + width] = (tile & low_mask).to_bytes(width, 'big')
            return bytes(result)

    # Formats 2, 5 and 6 store the full tile index for each drawn cell.
    result = bytearray(record[:4])
    if fmt in WORD_MASKS:
        result[1] = 5
        result.extend(record[masks:tiles])
    elif fmt in BYTE_MASKS:
        result[1] = 6
        result.extend(record[masks:masks + columns])
        if columns % 2:
            result.append(0)
    else:
        result[1] = 2
    tiles = len(result)
    # Native explicit records pad an odd tile count to a complete six-byte pair.
    result.extend(bytes(6 * ((drawn + 1) // 2)))
    for index, tile in enumerate(destinations):
        tile_at, attribute_at = _explicit_tile_offsets(tiles, index)
        result[tile_at:tile_at + 2] = (tile & 0xFFFF).to_bytes(2, 'big')
        result[attribute_at] = ((tile >> 16) << 4) | attribute
    return bytes(result)


def upright_frame(record: bytes) -> bytes:
    """The record drawn upside down, as a record KOF draws without its upside-down bit.

    KOF culls objects from their unflipped box, so imported poses never rely on frame-word bit 13
    (ticket 05). Each column's rows are reversed and every tile gains the vertical flip in its
    attribute nibble, which the tile writers OR into the tile's attribute word. Records with one
    attribute for all tiles become format 8 (byte masks, up to 8 rows) or 7 (word masks); records
    with an attribute per tile become format 6 or 5.
    """
    masks, tiles, drawn = _frame_layout(record, 0, len(record))
    fmt, columns, rows = record[1:4]
    palette = 0
    if fmt in EXPLICIT_TILES:
        cells = []
        for index in range(drawn):
            tile_at, attribute_at = _explicit_tile_offsets(tiles, index)
            attribute = record[attribute_at]
            cells.append((((attribute >> 4) << 16) | read_word(record, tile_at), attribute & 0xF))
    elif fmt in (0, 1):
        if record[4] or record[5] & 0xF0:
            raise ValueError('unexpected high word in a consecutive-tile record')
        first = ((record[5] & 0xF) << 16) | read_word(record, 6)
        cells = [(first + index, 0) for index in range(drawn)]
    else:
        width = 2 if fmt in WORD_TILES else 1
        high = (record[5] >> 4) << 16
        if width == 1:
            high |= record[4] << 8
        else:
            palette = record[4]
        cells = [(high | int.from_bytes(record[at:at + width], 'big'), record[5] & 0xF)
                 for at in range(tiles, tiles + width * drawn, width)]
    if fmt in WORD_MASKS:
        column_masks = [read_word(record, at) >> (16 - rows) for at in range(masks, masks + 2 * columns, 2)]
    elif fmt in BYTE_MASKS:
        column_masks = [mask >> (8 - rows) for mask in record[masks:masks + columns]]
    else:
        column_masks = [(1 << rows) - 1] * columns
    explicit = fmt in EXPLICIT_TILES
    if not explicit and cells and any(number >> 16 != cells[0][0] >> 16 for number, _ in cells):
        raise ValueError('the tiles span more than one 64K-tile page')

    flipped_masks, order, cursor = [], [], 0
    for mask in column_masks:
        count = mask.bit_count()
        flipped_masks.append(int(format(mask, f'0{rows}b')[::-1], 2) if rows else 0)
        order.extend(reversed(cells[cursor:cursor + count]))
        cursor += count
    if rows <= 8:
        body = bytes(mask << (8 - rows) for mask in flipped_masks)
        body += bytes(len(body) % 2)
        out_fmt = 6 if explicit else 8
    else:
        body = b''.join((mask << (16 - rows)).to_bytes(2, 'big') for mask in flipped_masks)
        out_fmt = 5 if explicit else 7
    header = bytes([record[0], out_fmt, columns, rows])
    if explicit:
        result = bytearray(header + body + bytes(6 * ((len(order) + 1) // 2)))
        for index, (number, flags) in enumerate(order):
            tile_at, attribute_at = _explicit_tile_offsets(len(header) + len(body), index)
            result[tile_at:tile_at + 2] = (number & 0xFFFF).to_bytes(2, 'big')
            result[attribute_at] = ((number >> 16) << 4) | (flags ^ 0x2)
        return bytes(result)
    msb = order[0][0] >> 16 if order else 0
    flags = cells[0][1] if cells else (record[5] & 0xF if fmt not in (0, 1) else 0)
    return (header + bytes([palette, (msb << 4) | (flags ^ 0x2)]) + body
            + b''.join((number & 0xFFFF).to_bytes(2, 'big') for number, _ in order))


def check_readers(data, installed=False):
    for site in LOOKUP_SITES + DRAW_SITES:
        if data[site - 4:site] != MOVEM_SAVE or data[site + 6:site + 12] != STORE_BANK:
            raise ValueError(f'unexpected frame reader code at 0x{site:X}')
    for site in DRAW_SITES:
        load = site + DRAW_LOAD_DISTANCE
        if data[load:load + 4] != LOAD_DRAWN_FRAME:
            raise ValueError(f'unexpected frame reader code at 0x{load:X}')
    for site, original, patched in READER_PATCHES:
        expected = patched if installed else original
        if data[site:site + len(expected)] != expected:
            raise ValueError(f'unexpected frame reader code at 0x{site:X}')


def check_placement(data, destination, length):
    if destination % 2:
        raise ValueError('the bank must start at an even file offset')
    if destination < FRAME_BANK_END:
        raise ValueError('the copy must start after the frame bank and its NEO-PVC window '
                         f'(file offset 0x{FRAME_BANK_END:X} or later)')
    if length > WINDOW_DATA:
        raise ValueError('frame directory does not fit in one window below the NEO-PVC RAM')
    if destination + length > PROGRAM_SIZE:
        raise ValueError('the copy would run past the end of the program')
    if data[destination:destination + length] != b'\xff' * length:
        raise ValueError('destination space is not empty')


def place_frames(data, fighter_id, destination, imported_id=IMPORTED_ID):
    if len(data) != PROGRAM_SIZE:
        raise ValueError('unexpected program size')
    if not 0 <= fighter_id < 36:
        raise ValueError('fighter ID must have a following original directory')
    if imported_id == 0:
        raise ValueError('slot 0 is reserved for untagged frame pointers')
    if not 0 < imported_id < ENTRIES:
        raise ValueError('imported ID must fit the frame bank table')
    relative = read_long(data, BANK + 4 * fighter_id)
    following = read_long(data, BANK + 4 * (fighter_id + 1))
    if read_long(data, BANK + 4 * imported_id) != relative:
        raise ValueError('the imported directory does not point to the chosen fighter')
    start, end = BANK + relative, BANK + following
    if not BANK + 256 <= start < end <= PVC_WINDOW:
        raise ValueError('unexpected frame directory bounds')
    length = end - start
    check_placement(data, destination, length)
    count = read_word(data, start)
    if not 0 < count <= 1024 or start + 2 * count > end:
        raise ValueError('invalid frame count')
    offsets = [2 * read_word(data, start + 2 * index) for index in range(count)]
    if any(offset < count * 2 or start + offset + 4 > end for offset in offsets):
        raise ValueError('frame offset outside directory')
    if len(ROUTINES) > AREA_END - BANK_ROUTINE:
        raise ValueError('frame bank routines do not fit')
    installed_code = ROUTINES.ljust(AREA_END - BANK_ROUTINE, b'\xff')
    installed = data[BANK_ROUTINE:AREA_END] == installed_code
    check_readers(data, installed)
    entry = TABLE + 4 * imported_id
    if installed:
        if read_long(data, entry) != FRAME_BANK_VALUE:
            raise ValueError(f'ID 0x{imported_id:02X} already has its own frame bank')
        for slot in range(ENTRIES):
            bank = read_long(data, TABLE + 4 * slot)
            if bank == FRAME_BANK_VALUE:
                continue
            start_of_bank = bank + BANK_VALUE_BASE
            if start_of_bank % 2 or not FRAME_BANK_END <= start_of_bank < PROGRAM_SIZE:
                raise ValueError(f'invalid frame bank for ID 0x{slot:02X}')
            if abs(destination - start_of_bank) < WINDOW_DATA:
                raise ValueError(f'destination overlaps the frame bank for ID 0x{slot:02X}')
    elif data[AREA:AREA_END] != b'\xff' * (AREA_END - AREA):
        raise ValueError('frame bank table area is not empty')

    result = bytearray(data)
    result[destination:destination + length] = data[start:end]
    unique = sorted(set(offsets))
    for index, offset in enumerate(unique):
        limit = destination + (unique[index + 1] if index + 1 < len(unique) else length)
        move_frame(result, destination + offset, limit)
    if not installed:
        result[TABLE:BANK_ROUTINE] = _long(FRAME_BANK_VALUE) * ENTRIES
        result[BANK_ROUTINE:AREA_END] = installed_code
        for site, _, patched in READER_PATCHES:
            result[site:site + len(patched)] = patched
    result[entry:entry + 4] = _long(destination - BANK_VALUE_BASE)
    return count, result


def prepare(source, destination, expected_hash, fighter_id, file_offset, imported_id=IMPORTED_ID):
    private = PRIVATE.resolve(strict=True)
    source, destination = source.resolve(strict=True), destination.resolve()
    if not source.is_relative_to(private) or not destination.is_relative_to(private):
        raise ValueError('input and output must be inside private/')
    data = source.read_bytes()
    if len(data) != PROGRAM_SIZE or hashlib.sha256(data).hexdigest() != expected_hash.lower():
        raise ValueError('program size or SHA-256 does not match the supplied identity')
    count, result = place_frames(data, fighter_id, file_offset, imported_id=imported_id)
    with destination.open('xb') as output:
        output.write(result)
    return count, hashlib.sha256(result).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--fighter-id', required=True, type=lambda value: int(value, 0))
    parser.add_argument('--imported-id', type=lambda value: int(value, 0), default=IMPORTED_ID,
                        help='imported slot that receives its own bank (default 0x30)')
    parser.add_argument('--file-offset', required=True, type=lambda value: int(value, 0),
                        help='program file offset of the copy (start of the bank of the imported ID)')
    args = parser.parse_args()
    try:
        count, digest = prepare(args.source, args.destination, args.sha256, args.fighter_id,
                                args.file_offset, imported_id=args.imported_id)
    except (OSError, ValueError) as error:
        print(f'Cannot relocate frames: {error}', file=sys.stderr)
        return 1
    print(f'Copied {count} frame references to the bank at 0x{args.file_offset:X}; '
          f'SHA-256 {digest}. Rebuild native code; graphics copy still required.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
