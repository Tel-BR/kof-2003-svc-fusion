"""Prepare Dhalsim's pre-fight declaration and two extended graphics chips in private/.

With --voice the intro requests the sample from the candidate's Route F pack.
"""
import argparse
from pathlib import Path

from prepare_route_f import trio_intro_word, trio_ko_word
import round_fighter
import svc_solo_slice as svc

SLOT = 0x31
SVC_TABLE = 20
INTRO_ANIMATION = 348
VOICE_STEP = 1
FRAME_BANK = 0x300000
STEP_ADDRESS = 0x306000
POSTURE_AND_TAG_STATES = round_fighter.POSTURE_AND_TAG_STATES


def round_tables(fighter, intro_animation=INTRO_ANIMATION, voice=False):
    return round_fighter.round_tables(fighter, intro_animation, voice_step=VOICE_STEP,
                                      sound_word=trio_intro_word(SLOT) if voice else None,
                                      ko_sound_word=trio_ko_word(SLOT) if voice else None)


def round_palettes(program):
    return round_fighter.round_palettes(program, SVC_TABLE)


def prepare(svc_program, odd, even, existing_roms, output, voice=False):
    round_fighter.prepare_round(
        svc_program, {2: (odd, even)}, existing_roms, output, slot=SLOT, table=SVC_TABLE,
        intro_animation=INTRO_ANIMATION, fixed=0x59000, bank=FRAME_BANK, steps_at=STEP_ADDRESS,
        palette_index=0x7240, tile_shift=svc.ADDED_SPACE_SHIFT - 2 * svc.SVC_PAIR_TILES,
        voice_step=VOICE_STEP, sound_word=trio_intro_word(SLOT), voice=voice,
        ko_sound_word=trio_ko_word(SLOT))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('svc_program', 'odd', 'even', 'existing_roms', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--voice', action='store_true',
                        help="play the round-start voice from route-f.bin")
    args = parser.parse_args()
    try:
        prepare(args.svc_program, args.odd, args.even, args.existing_roms, args.output,
                voice=args.voice)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare Dhalsim: {error}\n')
