"""Prepare Dhalsim's pre-fight declaration and two extended graphics chips in private/.

With --voice the intro step script requests Dhalsim's two-part round-start voice
(display step 1 and display step 6), which intro_voice.py installs in the candidate's sound ROMs (ticket 10).
"""
import argparse
from pathlib import Path

import intro_voice
import round_fighter
import svc_solo_slice as svc

SLOT = 0x31
SVC_TABLE = 20
INTRO_ANIMATION = 348
FRAME_BANK = 0x300000
STEP_ADDRESS = 0x306000
POSTURE_AND_TAG_STATES = round_fighter.POSTURE_AND_TAG_STATES


def round_tables(fighter, intro_animation=INTRO_ANIMATION, voice=None):
    return round_fighter.round_tables(fighter, intro_animation, voice)


def round_palettes(program):
    return round_fighter.round_palettes(program, SVC_TABLE)


def prepare(svc_program, odd, even, existing_roms, output, voice=None):
    round_fighter.prepare_round(
        svc_program, {2: (odd, even)}, existing_roms, output, slot=SLOT, table=SVC_TABLE,
        intro_animation=INTRO_ANIMATION, fixed=0x59000, bank=FRAME_BANK, steps_at=STEP_ADDRESS,
        palette_index=0x7240, tile_shift=svc.ADDED_SPACE_SHIFT - 2 * svc.SVC_PAIR_TILES,
        voice=intro_voice.DHALSIM if voice is None else voice, play_voice=voice is not None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('svc_program', 'odd', 'even', 'existing_roms', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--voice', action='store_true',
                        help="request Dhalsim's round-start voice in the intro (install it with intro_voice.py --voice dhalsim)")
    args = parser.parse_args()
    try:
        prepare(args.svc_program, args.odd, args.even, args.existing_roms, args.output,
                voice=intro_voice.DHALSIM if args.voice else None)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare Dhalsim: {error}\n')
