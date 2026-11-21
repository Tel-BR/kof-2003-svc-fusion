"""Give the imported fighter its own entries in the per-fighter routine tables.

Run after map_intro_opponent.py. It writes a new private program image; the input
is never changed. Two dispatchers ($2B30E and $2B432) pick a fighter's own table of
routines by its ID and call one of them with `jsr`: they index a table of pointers
(at $2B336 and $2B45A) with `4 * (ID & $3F)`. In the original ROM, entries above $24
shared dummy defaults ($000A1106 and $000A1116) that bled into Maki's moves for
routine indices greater than zero.

Earlier Rehearsal testing used an intermediate trampoline at $53280 that mapped the ID
through the presentation map ($53100) to original Kyo ($1E) so the Kyo clone would clean
up Orochinagi flames. For an imported character like Guile, the fighter must not execute
Kyo's routines. This tool gives the imported ID (default $30) its own entries in both
tables:

* By default (or with --stub), it points both tables to a safe neutral stub routine
  table in free fixed space ($53600), where all 1024 routine pointers lead to a safe
  `rts` ($03C670), ensuring any dispatched routine returns cleanly without side effects.
* With --fighter-id, it copies that original fighter's routine table pointers into the
  imported slot's entries (for clone mode).

In both cases, the dispatcher sites at $2B314 and $2B438 use the native direct index
arithmetic without routing through the presentation map.
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = ROOT / 'private'
PROGRAM_SIZE = 0x900000
IMPORTED_ID = 0x30
FIRST_UNUSED_ID = 0x25
MAX_TABLE_ID = 0x3E
TABLE1 = 0x2B336
TABLE2 = 0x2B45A
DEFAULT_TABLE1 = 0x000A1106
DEFAULT_TABLE2 = 0x000A1116
ENTRY_SIZE = 4
TOTAL_TABLE_ENTRIES = 63  # IDs 0x00 through 0x3E fit in both tables (252 bytes)

# The two dispatcher sites and expected original instructions:
# and.w ($1e,a4),d1 ; add.w d1,d1 ; add.w d1,d1, right after moveq #$3f,d1.
SITES = (0x2B314, 0x2B438)
SITE_BYTES = bytes.fromhex('c26c001ed241d241')
MOVEQ_3F = bytes.fromhex('723f')

# Former trampoline in fixed area ($53280-$532BF) from ticket 19's intermediate step
OLD_TRAMPOLINE = 0x53280
OLD_TRAMPOLINE_END = 0x532C0
OLD_TRAMPOLINE_CALL = b'\x4e\xb9' + OLD_TRAMPOLINE.to_bytes(4, 'big') + b'\x4e\x71'

# Safe neutral stub routine table in free fixed area ($53600-$545FF)
STUB_TABLE = 0x53600
STUB_ROUTINES = 1024
STUB_SIZE = STUB_ROUTINES * ENTRY_SIZE  # 4096 bytes (0x1000)
STUB_END = STUB_TABLE + STUB_SIZE       # 0x54600
RTS_TARGET = 0x03C670  # SNK's standard safe RTS target in base ROM


def pointer(data, table_base, fighter_id):
    offset = table_base + ENTRY_SIZE * fighter_id
    return int.from_bytes(data[offset:offset + ENTRY_SIZE], 'big')


def map_fighter_handlers(data, fighter_id=None, stub=True, target_id=IMPORTED_ID):
    if len(data) != PROGRAM_SIZE:
        raise ValueError('unexpected program size')
    if not (FIRST_UNUSED_ID <= target_id <= MAX_TABLE_ID):
        raise ValueError(f'target ID must be an imported slot (0x{FIRST_UNUSED_ID:02X} through 0x{MAX_TABLE_ID:02X})')
    if fighter_id is not None:
        if not (0 <= fighter_id < FIRST_UNUSED_ID):
            raise ValueError(f'fighter ID must name an original fighter (0x00 through 0x{FIRST_UNUSED_ID - 1:02X})')
        stub = False
    elif not stub:
        raise ValueError('either specify --fighter-id or enable --stub')

    result = bytearray(data)

    for site in SITES:
        if result[site - len(MOVEQ_3F):site] != MOVEQ_3F:
            raise ValueError(f'unexpected instruction before routine index site 0x{site:X}')
        current = bytes(result[site:site + len(SITE_BYTES)])
        if current not in (SITE_BYTES, OLD_TRAMPOLINE_CALL):
            raise ValueError(f'unexpected routine index code at 0x{site:X}')
        result[site:site + len(SITE_BYTES)] = SITE_BYTES

    trampoline_area = bytes(result[OLD_TRAMPOLINE:OLD_TRAMPOLINE_END])
    if trampoline_area != b'\xff' * len(trampoline_area):
        if not (trampoline_area.startswith(bytes.fromhex('c26c001e48e70040')) or
                trampoline_area == b'\xff' * len(trampoline_area)):
            raise ValueError(f'routine index trampoline area 0x{OLD_TRAMPOLINE:X} contains unknown data')
        result[OLD_TRAMPOLINE:OLD_TRAMPOLINE_END] = b'\xff' * len(trampoline_area)

    unused_entries = [i for i in range(FIRST_UNUSED_ID, TOTAL_TABLE_ENTRIES) if i != target_id]
    if any(pointer(result, TABLE1, i) != DEFAULT_TABLE1 for i in unused_entries):
        raise ValueError(f'routine table 1 at 0x{TABLE1:X} has unexpected entries above 0x{FIRST_UNUSED_ID:02X}')
    if any(pointer(result, TABLE2, i) != DEFAULT_TABLE2 for i in unused_entries):
        raise ValueError(f'routine table 2 at 0x{TABLE2:X} has unexpected entries above 0x{FIRST_UNUSED_ID:02X}')

    if result[RTS_TARGET:RTS_TARGET + 2] != b'\x4e\x75':
        raise ValueError(f'expected RTS instruction at 0x{RTS_TARGET:X}')

    if stub:
        current_stub = bytes(result[STUB_TABLE:STUB_END])
        expected_stub = RTS_TARGET.to_bytes(ENTRY_SIZE, 'big') * STUB_ROUTINES
        if current_stub not in (b'\xff' * STUB_SIZE, expected_stub):
            raise ValueError(f'stub table area 0x{STUB_TABLE:X}-0x{STUB_END:X} is not empty')
        result[STUB_TABLE:STUB_END] = expected_stub
        subtable_ptr1 = STUB_TABLE
        subtable_ptr2 = STUB_TABLE
    else:
        subtable_ptr1 = pointer(result, TABLE1, fighter_id)
        subtable_ptr2 = pointer(result, TABLE2, fighter_id)
        if subtable_ptr1 == DEFAULT_TABLE1 or subtable_ptr2 == DEFAULT_TABLE2:
            raise ValueError(f'source fighter 0x{fighter_id:02X} has no valid routine tables')

    start1 = TABLE1 + ENTRY_SIZE * target_id
    start2 = TABLE2 + ENTRY_SIZE * target_id
    result[start1:start1 + ENTRY_SIZE] = subtable_ptr1.to_bytes(ENTRY_SIZE, 'big')
    result[start2:start2 + ENTRY_SIZE] = subtable_ptr2.to_bytes(ENTRY_SIZE, 'big')

    return bytes(result)


def prepare(source, destination, expected_hash, fighter_id=None, stub=True, target_id=IMPORTED_ID):
    private = PRIVATE.resolve(strict=True)
    source, destination = source.resolve(strict=True), destination.resolve()
    if not source.is_relative_to(private) or not destination.is_relative_to(private):
        raise ValueError('input and output must be inside private/')
    data = source.read_bytes()
    if len(data) != PROGRAM_SIZE or hashlib.sha256(data).hexdigest() != expected_hash.lower():
        raise ValueError('program size or SHA-256 does not match the supplied identity')
    result = map_fighter_handlers(data, fighter_id=fighter_id, stub=stub, target_id=target_id)
    with destination.open('xb') as output:
        output.write(result)
    return hashlib.sha256(result).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--sha256', required=True, help='expected SHA-256 of the input')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--fighter-id', type=lambda x: int(x, 0), default=None,
                       help='original fighter ID to copy routines from (for clone mode)')
    group.add_argument('--stub', action='store_true', default=False,
                       help='give the new fighter a safe neutral stub routine table')
    parser.add_argument('--target-id', type=lambda x: int(x, 0), default=IMPORTED_ID,
                        help=f'imported fighter ID (default 0x{IMPORTED_ID:02X})')
    args = parser.parse_args()
    stub = args.stub or (args.fighter_id is None)
    try:
        digest = prepare(args.source, args.destination, args.sha256,
                         fighter_id=args.fighter_id, stub=stub, target_id=args.target_id)
    except (OSError, ValueError) as error:
        print(f'Cannot configure fighter routine tables: {error}', file=sys.stderr)
        return 1
    mode = f"fighter 0x{args.fighter_id:02X}'s routines" if args.fighter_id is not None else 'safe stub table'
    print(f'Configured fighter 0x{args.target_id:02X} routine table entries with {mode}; SHA-256 {digest}.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
