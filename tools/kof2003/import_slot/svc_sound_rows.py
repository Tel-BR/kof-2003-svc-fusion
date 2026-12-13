"""Resolve SVC sound rows to Route F manifest entries from the donor's own tables (no hand mapping).

SVC's 68000 program holds one 16-bit little-endian word per sound row at SOUND_ROWS: low byte = index,
high byte = driver command. The driver turns (command, index) into a row of an M1 sample table, whose
6-byte descriptor holds the first and last V page. Rules verified against the donor's hand-identified
rows (see `check_known`): command $17 -> group 5, row = index + 43 (voices); $16 -> group 6, +43 (effects);
$1F -> group 7, -9 (effects). A row whose command is not in RULES raises, so nothing is guessed.

    python svc_sound_rows.py ROW [ROW ...] --fighter Chun-Li --slot 50 --role-prefix special-chunli
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[3]
DONOR = ROOT / 'private/work/decryption-mame/results'
SOUND_ROWS = 0x0A283C
TABLE_BASES = (0x3FE4, 0x4410, 0x49B0, 0x4E6C, 0x540C, 0x59AC, 0x5F4C, 0x64EC, 0x6AAC, 0x751C)
RULES = {0x17: (5, 43, 'voice'), 0x16: (6, 43, 'sfx'), 0x1F: (7, -9, 'sfx')}
PAGE = 256
MANIFEST = Path(__file__).with_name('trio_route_f.json')


def load_donor():
    program = (DONOR / 'svc-program-mame/maincpu.bin').read_bytes()
    m1 = (DONOR / 'svc-port/269-m1.m1').read_bytes()
    v = (DONOR / 'svc-port/269-v1.v1').read_bytes() + (DONOR / 'svc-port/269-v2.v2').read_bytes()
    return program, m1, v


def descriptor(program, m1, row):
    index, command = program[SOUND_ROWS + 2 * row], program[SOUND_ROWS + 2 * row + 1]
    if command not in RULES:
        raise ValueError(f'SVC sound row {row}: driver command ${command:02X} has no verified rule')
    group, offset, category = RULES[command]
    address = TABLE_BASES[group] + (index + offset) * 6
    first, last, _level = struct.unpack_from('<HHB', m1, address + 1)
    if not (0 < first <= last):
        raise ValueError(f'SVC sound row {row}: descriptor ${address:04X} is empty')
    return address, first, last, category


def entry(program, m1, v, row, *, sample_id, slot, fighter, role):
    address, first, last, category = descriptor(program, m1, row)
    offset, length = first * PAGE, (last + 1 - first) * PAGE
    return {'sample_id': sample_id, 'slot': slot, 'fighter': fighter, 'role': role, 'category': category,
            'offset': offset, 'length': length, 'sha256': hashlib.sha256(v[offset:offset + length]).hexdigest(),
            'descriptor_address': address, 'svc_row': row}


def check_known(program, m1):
    """Rows of the manifest whose descriptor this tool reproduces / does not."""
    agree, differ = [], []
    for known in json.loads(MANIFEST.read_text(encoding='utf-8')):
        row = known.get('svc_row')
        if row is None or not known['role'].startswith(('special', 'win')):
            continue
        try:
            same = descriptor(program, m1, row)[0] == known['descriptor_address']
        except ValueError:
            same = False
        (agree if same else differ).append(row)
    return agree, differ


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rows', nargs='*', type=int)
    parser.add_argument('--fighter')
    parser.add_argument('--slot', type=int)
    parser.add_argument('--role-prefix')
    parser.add_argument('--first-id', type=int)
    args = parser.parse_args()
    program, m1, v = load_donor()
    agree, differ = check_known(program, m1)
    print(f'known rows reproduced: {len(agree)}; not reproduced: {differ}')
    out = [entry(program, m1, v, row, sample_id=args.first_id + i, slot=args.slot, fighter=args.fighter,
                 role=f'{args.role_prefix}-{row}') for i, row in enumerate(args.rows)]
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
