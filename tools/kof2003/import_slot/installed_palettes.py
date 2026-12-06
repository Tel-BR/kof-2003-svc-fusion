"""Read the fight palettes an installed trio candidate draws, and check them against Color Edit.

Usage, from the repository root (every path stays under private/):

    python tools/kof2003/import_slot/installed_palettes.py CANDIDATE/roms/271-pd.bin \
        --baseline BASELINE/roms/271-pd.bin [--palettes STORE]

For each trio slot it finds the palette slot of every compiled Standing Idle frame through the
installed step and frame directories, reads the four variants through the installed palette
tables, and checks that C and D hold the saved colours (or the baseline's when a variant is not
saved) while every other program byte matches the baseline. It prints counts and addresses only.
"""
import argparse
from pathlib import Path
import sys

import custom_palettes
import kof_compiler as compiler
import match_install as match
import relocate_frames
import svc_solo_slice as svc

FIGHTERS = {0x30: 'guile', 0x31: 'dhalsim', 0x32: 'chunli'}
VARIANTS = 'ABCD'


def _frame_directory(program, slot):
    return match.long(program, match.FRAME_BANKS + 4 * slot) + relocate_frames.BANK_VALUE_BASE


def standing_idle_palette_slots(program, slot):
    """Palette slots (frame palette offset minus $10) of the installed Standing Idle frames."""
    steps = (match.STEP_DIRECTORY + match.long(program, match.STEP_DIRECTORY + 4 * slot)) & 0xFFFFFFFF
    start = steps + 2 * match.word(program, steps + 2 * compiler.ACT_IDLE)
    frames = _frame_directory(program, slot)
    return {program[frames + 2 * match.word(program, frames + 2 * (step['layers'][0][0] & 0x3FF))]
            - svc.FIRST_SLOT_OFFSET for step in svc.decode_script(program, start)}


def palette_slot_use(program, slot):
    """Number of the slot's distinct frame records drawing with each palette slot."""
    frames = _frame_directory(program, slot)
    records = {match.word(program, frames + 2 * index) for index in range(match.word(program, frames))}
    counts = {}
    for record in records:
        palette = program[frames + 2 * record] - svc.FIRST_SLOT_OFFSET
        counts[palette] = counts.get(palette, 0) + 1
    return dict(sorted(counts.items()))


def palette_address(program, slot, variant, palette_slot):
    index = match.word(program, match.PALETTE_TABLES[VARIANTS.index(variant)] + 2 * slot)
    return match.PALETTE_BANK + (index + palette_slot) * 32


def palette(program, slot, variant, palette_slot):
    at = palette_address(program, slot, variant, palette_slot)
    return [match.word(program, at + 2 * colour) for colour in range(16)]


def check(program, baseline, saved):
    """Report lines and the number of failures for a candidate against its baseline."""
    lines, failures = [], 0
    expected = set()
    for slot, fighter in FIGHTERS.items():
        idle = standing_idle_palette_slots(program, slot)
        use = ', '.join(f'{p}: {n}' for p, n in palette_slot_use(program, slot).items())
        lines.append(f'${slot:02X} {fighter}: Standing Idle palette slots {sorted(idle)}; '
                     f'frame records per palette slot {{{use}}}')
        if idle != {0}:
            failures += 1
            lines.append('  FAIL: Color Edit edits palette slot 0, but Standing Idle draws with another')
        for variant in VARIANTS:
            words = palette(program, slot, variant, 0)
            wanted = saved.get(fighter, {}).get(variant)
            if wanted is not None:
                expected.update(palette_address(program, slot, variant, 0) + 2 * c for c in range(1, 16))
                ok = words[1:] == wanted[1:] and words[0] == palette(baseline, slot, variant, 0)[0]
                source = 'saved'
            else:
                ok = words == palette(baseline, slot, variant, 0)
                source = 'baseline'
            failures += not ok
            lines.append(f'  {variant} at 0x{palette_address(program, slot, variant, 0):X}: '
                         f"{'matches' if ok else 'FAIL: differs from'} the {source} colours")
    if len(program) != len(baseline):
        return lines + ['FAIL: program sizes differ'], failures + 1
    stray = [at for at in range(len(program)) if program[at] != baseline[at] and (at & ~1) not in expected]
    changed = sum(program[at] != baseline[at] for at in range(len(program)))
    lines.append(f'{changed} program bytes differ from the baseline; {len(stray)} outside the saved palettes')
    if stray:
        failures += 1
        lines.append(f'  FAIL: first unexpected difference at 0x{stray[0]:X}')
    return lines, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--palettes', type=Path, default=custom_palettes.PALETTES_JSON)
    args = parser.parse_args()
    try:
        saved, _ = custom_palettes.read_saved_palettes(args.palettes)
        lines, failures = check(args.candidate.read_bytes(), args.baseline.read_bytes(), saved)
    except (OSError, ValueError) as error:
        parser.exit(1, f'Cannot check installed palettes: {error}\n')
    print('\n'.join(lines))
    print('PASS' if not failures else f'FAIL ({failures})')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
