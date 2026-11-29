"""Prepare Chun-Li's pre-fight declaration and append her graphics after the installed chips."""
import argparse
from pathlib import Path

import intro_voice
import round_fighter


def prepare(program, svc_dir, existing_roms, output):
    pairs = {index: tuple(svc_dir / f'269-c{number}r.c{number}' for number in numbers)
             for index, numbers in ((1, (3, 4)), (2, (5, 6)))}
    round_fighter.prepare_round(
        program, pairs, existing_roms, output, slot=0x32, table=18, intro_animation=352,
        fixed=0x5C000, bank=0x700000, steps_at=0x709000, palette_index=0x7280,
        tile_shift=0x50000, voice=intro_voice.CHUNLI)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('svc_program', 'svc_dir', 'existing_roms', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        prepare(args.svc_program, args.svc_dir, args.existing_roms, args.output)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare Chun-Li: {error}\n')
