"""Install the Special Operations trio's match HUD from private program and S1 files."""

import argparse
import hashlib
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from hud_alphabet import extract_alphabet, render_plate

PRIVATE = Path(__file__).resolve().parents[3] / 'private'
PROGRAM_SIZE, SROM_SIZE = 0x900000, 0x80000
NAME_CODES, NATIVE_POSITIONS, NATIVE_STRINGS = 0x6E9D0, 0x6EA50, 0x6EA9E
FIRST_NEW_NAME = NATIVE_STRINGS - NATIVE_POSITIONS
POSITION_READ, STRING_READ, ID_READ, ACTIVE_REDRAW = 0x1F8AC, 0x1ED50, 0x1F886, 0x1F5FE
ACTIVE_CAP = 0x1F64A
LEADER_PALETTES = (0x6EFB4, 0x6EFC4)
CODE_SIGNATURES = {
    POSITION_READ: (10, '13273e7001b399e6d8531bc88c5d7173322cdde04d96b1387038f51d5b7e6396'),
    STRING_READ: (10, '2c765bd07143202aa08529dc1cd5d8fe98e383a847539dae511c3f5384f0dd03'),
    ID_READ: (6, 'f1e2852c27a414dd8c4b48445e30921a9d1db75f0a0ac6a423965933a6acf242'),
    ACTIVE_REDRAW: (8, '18db1d0ffced38f8e2f9971b13e93fd7412e97be30ef2f51d2526bf7962f9c2d'),
    ACTIVE_CAP: (6, 'f7a015671520f70bc340fc23f5639f60b44456d1845146c252c681447010c82f'),
}

# Free fixed space between the legacy frame map and the next reserved range.
POSITIONS, STRINGS, STRING_ROUTINE, HUD_END = 0x53500, 0x53554, 0x53570, 0x53600
NAMES = ((0x30, 'GUILE'), (0x31, 'DHALSIM'), (0x32, 'CHUN-LI'))
PAGES = ((0xB00, 'left'), (0xC00, 'right'))
BANK_SIZE, TILE_BYTES, FIRST_TILE = 0x20000, 32, 0xB6
# Banks 0 and 3 are opaque. Banks 1 and 2 use complementary checkerboards
# for reserve names. Each fix byte holds the even and odd pixels of its row.
BANK_MASKS = (b'\xff\xff', b'\x0f\xf0', b'\xf0\x0f', b'\xff\xff')


def _string_lookup(native_read):
    # The caller resets d0 after this lookup. A3 must point to the length byte.
    original = native_read + bytes.fromhex('4e75')
    return (bytes.fromhex('0c40') + FIRST_NEW_NAME.to_bytes(2, 'big')
            + bytes((0x64, len(original))) + original             # bcc.s imported
            + bytes.fromhex('0440') + FIRST_NEW_NAME.to_bytes(2, 'big')  # subi.w #name,d0
            + bytes.fromhex('47f9') + STRINGS.to_bytes(4, 'big')   # lea strings,a3
            + bytes.fromhex('d6f30000')                           # adda.w (a3,d0.w),a3
            + bytes.fromhex('4e75'))                               # rts


def _call(address, length):
    return bytes.fromhex('4eb9') + address.to_bytes(4, 'big') + bytes.fromhex('4e71') * ((length - 6) // 2)


def _active_leader_cap(program):
    # The native redraw has already reset all three caps. A0 is the cap buffer,
    # D0 is the active row's word offset and D7 selects the side.
    p1 = (bytes.fromhex('c42d fd18 43ed fd12')  # leader index in D2, roster in A1
          + bytes((0x76, program[LEADER_PALETTES[0]])))  # leader attribute in D3
    p2 = (bytes.fromhex('c42d fd19 43ed fd15')
          + bytes((0x76, program[LEADER_PALETTES[1]])))
    mark = bytes.fromhex('1183 0000')  # move.b d3,(a0,d0.w): retain cap shape
    # Only the three consecutive imported IDs receive the extra highlight.
    fighter = (bytes.fromhex('1431 2000 0242 003f')  # read roster[D2], mask side flags
               + bytes.fromhex('0442') + NAMES[0][0].to_bytes(2, 'big')
               + bytes.fromhex('0c42') + len(NAMES).to_bytes(2, 'big')
               + bytes((0x64, len(mark))) + mark)
    return (program[ACTIVE_CAP:ACTIVE_CAP + 6]  # perform stock active-cap write first
            + bytes.fromhex('48e7 3040 7403 4a07')  # save D2/D3/A1, mask leader index
            + bytes((0x66, len(p1) + 2)) + p1 + bytes((0x60, len(p2))) + p2
            + bytes.fromhex('d442 b440')  # double leader index and compare with D0
            + bytes((0x66, 2 + len(fighter))) + bytes.fromhex('e24a')  # recover roster index
            + fighter + bytes.fromhex('4cdf 020c 4e75'))


def _native_name_pages(srom, bank):
    return tuple(srom[bank + page * TILE_BYTES:bank + (page + FIRST_TILE) * TILE_BYTES]
                 for page, _ in PAGES)


def _mask_tiles(data: bytes, mask: bytes) -> bytes:
    return bytes(value & mask[index % 2] for index, value in enumerate(data))


def install_hud(program: bytes, srom: bytes) -> tuple[bytes, bytes]:
    """Return a new CPU-order program and S1 with the three two-sided plates installed."""
    if len(program) != PROGRAM_SIZE or len(srom) != SROM_SIZE:
        raise ValueError('expected a 9 MiB CPU-order program and 512 KiB S1')
    for site, (size, signature) in CODE_SIGNATURES.items():
        if hashlib.sha256(program[site:site + size]).hexdigest() != signature:
            raise ValueError(f'unexpected match HUD code at ${site:X}')
    if program[POSITIONS:HUD_END] != b'\xff' * (HUD_END - POSITIONS):
        raise ValueError('match HUD program space is occupied')
    if (int.from_bytes(program[NATIVE_STRINGS:NATIVE_STRINGS + 2], 'big') != FIRST_NEW_NAME
            or any(code % 2 or code >= FIRST_NEW_NAME for code in program[NAME_CODES:NATIVE_POSITIONS])):
        raise ValueError('unexpected native HUD name directory')
    unused_codes = program[NATIVE_POSITIONS - 2:NATIVE_POSITIONS]
    for slot, _ in NAMES:
        entry = NAME_CODES + 2 * slot
        if program[entry:entry + 2] != unused_codes:
            raise ValueError(f'slot ${slot:X} already has a HUD name')

    native_pages = _native_name_pages(srom, 0)
    for index, mask in enumerate(BANK_MASKS):
        bank = index * BANK_SIZE
        if _native_name_pages(srom, bank) != tuple(_mask_tiles(page, mask) for page in native_pages):
            raise ValueError(f'unexpected native HUD name pages in fix bank {index}')
    alphabet = extract_alphabet(program, srom)
    result, fix = bytearray(program), bytearray(srom)
    result[POSITIONS:POSITIONS + FIRST_NEW_NAME] = program[NATIVE_POSITIONS:NATIVE_STRINGS]
    next_tile = FIRST_TILE
    next_string = STRINGS + 2 * len(NAMES)
    for index, (slot, text) in enumerate(NAMES):
        count = len(text)
        if next_tile + count > 0x100 or next_string + count + 1 > STRING_ROUTINE:
            raise ValueError('trio names exceed the reserved HUD space')
        for page, alignment in PAGES:
            tiles = render_plate(alphabet, text, right_aligned=alignment == 'right')
            if len(tiles) != count:
                raise ValueError(f'{text} does not fit in {count} HUD tiles')
            plate = b''.join(tiles)
            for bank, mask in enumerate(BANK_MASKS):
                start = bank * BANK_SIZE + (page + next_tile) * TILE_BYTES
                end = start + count * TILE_BYTES
                if any(srom[start:end]):
                    raise ValueError(f'HUD tiles occupied in fix bank {bank}, page ${page:X}')
                fix[start:end] = _mask_tiles(plate, mask)

        code = FIRST_NEW_NAME + 2 * index
        result[NAME_CODES + 2 * slot:NAME_CODES + 2 * slot + 2] = bytes((code, code))
        position = POSITIONS + code
        # P2 is anchored at column 38. Fix-layer columns are 32 words apart.
        result[position:position + 2] = (0x74C7 - 0x20 * count).to_bytes(2, 'big')
        pointer = STRINGS + 2 * index
        result[pointer:pointer + 2] = (next_string - STRINGS).to_bytes(2, 'big')
        result[next_string:next_string + count + 1] = bytes((count, *range(next_tile, next_tile + count)))
        next_tile += count
        next_string += count + 1

    routine = _string_lookup(program[STRING_READ:STRING_READ + 10])
    cap_routine = STRING_ROUTINE + len(routine)
    cap = _active_leader_cap(program)
    end = cap_routine + len(cap)
    if end > HUD_END:
        raise ValueError('match HUD routines exceed reserved program space')
    result[STRING_ROUTINE:cap_routine] = routine
    result[cap_routine:end] = cap
    result[ACTIVE_CAP:ACTIVE_CAP + 6] = _call(cap_routine, 6)
    result[STRING_READ:STRING_READ + 10] = _call(STRING_ROUTINE, 10)
    result[POSITION_READ + 2:POSITION_READ + 6] = POSITIONS.to_bytes(4, 'big')
    return bytes(result), bytes(fix)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--program', type=Path, required=True)
    parser.add_argument('--srom', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True, help='new directory for 271-pd.bin and 271-s1.s1')
    args = parser.parse_args(argv)
    try:
        private = PRIVATE.resolve(strict=True)
        program, srom, output = (path.resolve() for path in (args.program, args.srom, args.output))
        if not all(path.is_relative_to(private) for path in (program, srom, output)):
            raise ValueError('all inputs and outputs must stay under private/')
        if output.exists():
            raise FileExistsError(f'output already exists: {output}')
        patched_program, patched_srom = install_hud(program.read_bytes(), srom.read_bytes())
        output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix='.hud-', dir=output.parent) as temporary:
            staged = Path(temporary) / 'roms'
            staged.mkdir()
            (staged / '271-pd.bin').write_bytes(patched_program)
            (staged / '271-s1.s1').write_bytes(patched_srom)
            staged.rename(output)
    except (OSError, ValueError) as error:
        print(f'Cannot install match HUD: {error}', file=sys.stderr)
        return 1
    print('Installed match HUD plates for slots $30, $31 and $32.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
