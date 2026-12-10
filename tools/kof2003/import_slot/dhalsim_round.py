"""Prepare Dhalsim's pre-fight declaration and two extended graphics chips in private/.

With --voice the intro requests the sample from the candidate's Route F pack.
"""
import argparse
from pathlib import Path

from prepare_route_f import (trio_attack_voices, trio_hit_voices, trio_intro_word,
                             trio_ko_word, trio_safe_fall_voice, trio_sfx_word,
                             trio_win_sounds)
import kof_compiler
import round_fighter
import svc_solo_slice as svc

FIGHTER = 'dhalsim'                  # Color Edit's name for this fighter
SLOT = 0x31
SVC_TABLE = 20
INTRO_ANIMATION = 348
VOICE_STEP = 1
FRAME_BANK = 0x300000
STEP_ADDRESS = 0x306000
POSTURE_AND_TAG_STATES = round_fighter.POSTURE_AND_TAG_STATES


# SVC sound row 2636 is the stretched limb's own effect on the standing C and D (animations
# $62, $63, $6B, $6C). It is move-specific, so it survives as a Route F effect.
STRETCH_SOUND_CUE = 2636


def move_sounds():
    return {STRETCH_SOUND_CUE: trio_sfx_word(SLOT, 'stretch')}


def round_tables(fighter, intro_animation=INTRO_ANIMATION, voice=False, *, ground):
    return round_fighter.round_tables(fighter, intro_animation, ground=ground,
                                      voice_step=VOICE_STEP,
                                      sound_word=trio_intro_word(SLOT) if voice else None,
                                      ko_sound_word=trio_ko_word(SLOT) if voice else None,
                                      safe_fall_voice=trio_safe_fall_voice(SLOT) if voice else None,
                                      move_sounds=move_sounds() if voice else None)


def round_palettes(program):
    return round_fighter.round_palettes(program, SVC_TABLE)


def prepare(svc_program, odd, even, existing_roms, output, voice=False, *, ground, palettes=None,
            extra_tiles=0):
    """palettes is the saved Color Edit store snapshot; this fighter reads its own entry.

    extra_tiles shifts the Added Space destination past the previous fighter's appended art
    (Guile's MUGEN run, ticket 02); the donor tiles and behavior are unchanged.
    """
    round_fighter.prepare_round(
        svc_program, {2: (odd, even)}, existing_roms, output, slot=SLOT, table=SVC_TABLE,
        intro_animation=INTRO_ANIMATION, fixed=0x59000, bank=FRAME_BANK, steps_at=STEP_ADDRESS,
        palette_index=0x7240, tile_shift=svc.ADDED_SPACE_SHIFT - 2 * svc.SVC_PAIR_TILES + extra_tiles,
        voice_step=VOICE_STEP, sound_word=trio_intro_word(SLOT), voice=voice,
        ko_sound_word=trio_ko_word(SLOT), attack_voices=trio_attack_voices(SLOT),
        hit_voices=trio_hit_voices(SLOT), safe_fall_voice=trio_safe_fall_voice(SLOT),
        win_sounds=trio_win_sounds(SLOT),
        move_sounds=move_sounds(), ground=ground, saved_palettes=(palettes or {}).get(FIGHTER))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('svc_program', 'odd', 'even', 'existing_roms', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--kof-program', type=Path, required=True,
                        help='stock KOF 2003 program (271-pd.bin) holding the ground movement reference')
    parser.add_argument('--voice', action='store_true',
                        help="play the round-start voice from route-f.bin")
    args = parser.parse_args()
    try:
        prepare(args.svc_program, args.odd, args.even, args.existing_roms, args.output,
                voice=args.voice,
                ground=kof_compiler.stock_ground_reference(args.kof_program.read_bytes()))
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare Dhalsim: {error}\n')
