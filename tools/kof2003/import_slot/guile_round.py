"""Prepare Guile's pre-fight declaration and two extended Selection graphics chips in private/.

With --voice the intro requests the sample from the candidate's Route F pack.
"""
import argparse
from pathlib import Path

from prepare_route_f import (trio_attack_voices, trio_hit_voices, trio_intro_word,
                             trio_ko_word, trio_safe_fall_voice, trio_special_sounds, trio_win_sounds)
import kof_compiler
import mugen_run
import prepare_route_f
import round_fighter
import special_moves
import specials
import svc_solo_slice as svc

FIGHTER = 'guile'                    # Color Edit's name for this fighter
SLOT = 0x30
SVC_TABLE = 19
# The owner's indexed MUGEN run source (ticket 02); stays under private/.
MUGEN_REVIEW = prepare_route_f.PRIVATE / 'work/mugen-svc-visual-review/review-data.json'
INTRO_ANIMATION = 348
VOICE_STEP = 1
FRAME_BANK = 0x800000
STEP_ADDRESS = 0x806000
POSTURE_AND_TAG_STATES = round_fighter.POSTURE_AND_TAG_STATES

# Specials (docs/specs/special-ops-specials, ticket 01). Measured in the one MAME 0.289 pass of
# 2026-12-10 (private record work/special-ops-specials/measure/guile-specials-record.md). SVC's air
# command evaluator ($021A26) has no entry, so Guile has no aerial special. States are this
# declaration's own numbers in Guile's state table; KOF 2003's reader and Ash's charge rule decide input.
SPECIALS = specials.validate((
    specials.Special(
        'sonic-boom', 'charge-back-forward', svc_action=0x04FA20, svc_request=0x04FA8E,
        strengths=(specials.Strength('a', 0x080, 0x090, 31, 0x092, 3 * specials.ONE_PIXEL, svc_attack_index=0x20),
                   specials.Strength('c', 0x081, 0x091, 36, 0x093, 7 * specials.ONE_PIXEL, svc_attack_index=0x21)),
        # Owner, 2026-12-10: the boom is a mid projectile and meets high and low ones (SVC clashes it
        # with Iori's floor wave). 33 to 97 reaches under the lowest stock top measured (44) and over
        # the highest stock bottom (79).
        projectile=specials.Projectile(spawn_frame=11, offset_x=50, offset_y=65, svc_object=0x0313CC,
                                       clash_height=(33, 97)),
        svc_hit_loss=(13, 14), svc_chip_loss=1, status='VERIFIED RUNTIME',
        start_sound_row=2511, spawn_sound_row=2544),
    specials.Special(
        'somersault-kick', 'charge-down-up', svc_action=0x04FD96, svc_request=0x04FE4C,
        strengths=(
            specials.Strength(
                'b', 0x082, 0x0B0, 49, svc_attack_index=0x22,
                rise_animation=0x0B2, fall_animation=0x0B4, land_animation=0x0B6, effect_animation=0x0B8,
                arc=specials.Arc(vx=0x18000, vy=0x70000, gravity=0x7000, stop_vx_at_apex=True),
                svc_hit_loss=(17, 18)),
            specials.Strength(
                'd', 0x083, 0x0B1, 54, svc_attack_index=0x23,
                rise_animation=0x0B3, fall_animation=0x0B5, land_animation=0x0B7, effect_animation=0x0B9,
                arc=specials.Arc(vx=0x28000, vy=0x90000, gravity=0x8000, stop_vx_at_apex=True),
                svc_hit_loss=(18, 21)),
        ),
        svc_hit_loss=(17, 21), svc_chip_loss=1, status='VERIFIED RUNTIME',
        start_sound_row=2512, extra_start_sound_row=2545, knockdown=True),
    # Ground command attacks (owner 2026-12-10; measured in capture_step2, both sides).
    specials.Special(
        'spin-back-knuckle', 'forward', svc_action=0x050502, svc_request=0x050528,
        strengths=(specials.Strength('c', 0x078, 0x080, 36, svc_attack_index=0x1A),),
        svc_hit_loss=(18, 18), status='VERIFIED RUNTIME',
        start_sound_row=2550, command_attack=True),
    specials.Special(
        'rolling-sobat-forward', 'forward', svc_action=0x05055C, svc_request=0x050582,
        strengths=(specials.Strength('d', 0x079, 0x082, 31, svc_attack_index=0x1C),),
        svc_hit_loss=(15, 15), status='VERIFIED RUNTIME',
        start_sound_row=2550, command_attack=True),
    specials.Special(
        'rolling-sobat-back', 'back', svc_action=0x0505B6, svc_request=0x0505DC,
        strengths=(specials.Strength('d', 0x07A, 0x083, 31, svc_attack_index=0x1C),),
        svc_hit_loss=(15, 15), status='VERIFIED RUNTIME', command_attack=True),
    specials.Special(
        'slide-kick', 'down-forward', svc_action=0x050610, svc_request=0x05063C,
        strengths=(specials.Strength('b', 0x07B, 0x086, 24, svc_attack_index=0x1D),),
        svc_hit_loss=(12, 13), status='VERIFIED RUNTIME',
        command_attack=True, low=True, crouch_end=True),
    specials.Special(
        'knee-bazooka', 'forward', svc_action=0x050670, svc_request=0x0506C4,
        strengths=(
            specials.Strength(
                'b', 0x07C, 0x08A, 38, svc_attack_index=0x1B,
                rise_animation=0x08B, land_animation=0x08C,
                arc=specials.Arc(vx=0x30000, vy=0x40000, gravity=0x8800)),
        ),
        svc_hit_loss=(8, 9), status='VERIFIED RUNTIME',
        command_attack=True, alt_motion='back'),
))
# All of Guile's SVC specials (no aerial specials in SVC) and ground command attacks.
INSTALLED_SPECIALS = (
    'sonic-boom', 'somersault-kick',
    'spin-back-knuckle', 'rolling-sobat-forward', 'rolling-sobat-back', 'slide-kick', 'knee-bazooka',
)


def installed_specials():
    return tuple(special for special in SPECIALS if special.name in INSTALLED_SPECIALS)


def round_tables(fighter, intro_animation=INTRO_ANIMATION, voice=False, *, ground):
    return round_fighter.round_tables(fighter, intro_animation, ground=ground,
                                      voice_step=VOICE_STEP,
                                      sound_word=trio_intro_word(SLOT) if voice else None,
                                      ko_sound_word=trio_ko_word(SLOT) if voice else None)


def round_palettes(program):
    return round_fighter.round_palettes(program, SVC_TABLE)


def prepare(svc_program, odd, even, selection_roms, output, voice=False, *, ground, palettes=None,
            include_mugen_run=True, stock_specials=None):
    """palettes is the saved Color Edit store snapshot; this fighter reads its own entry.

    Returns the MUGEN run tile count so the next fighter shifts its Added Space destination.
    stock_specials (special_moves.stock_specials of the stock program) installs the specials.
    """
    moves = installed_specials() if stock_specials is not None else ()
    run = mugen_run.load_run(MUGEN_REVIEW) if include_mugen_run else None
    round_fighter.prepare_round(
        svc_program, {2: (odd, even)}, selection_roms, output, slot=SLOT, table=SVC_TABLE,
        intro_animation=INTRO_ANIMATION, fixed=0x56000, bank=FRAME_BANK, steps_at=STEP_ADDRESS,
        palette_index=0x7200, tile_shift=svc.ADDED_SPACE_SHIFT - 2 * svc.SVC_PAIR_TILES,
        voice_step=VOICE_STEP, sound_word=trio_intro_word(SLOT), voice=voice,
        ko_sound_word=trio_ko_word(SLOT), attack_voices=trio_attack_voices(SLOT),
        hit_voices=trio_hit_voices(SLOT), safe_fall_voice=trio_safe_fall_voice(SLOT),
        win_sounds=trio_win_sounds(SLOT),
        ground=ground, saved_palettes=(palettes or {}).get(FIGHTER), mugen_run=run,
        specials=moves, stock_specials=stock_specials,
        special_sounds=trio_special_sounds(SLOT) if moves else None,
        specials_at=0x5F200)
    return run.tile_count if run is not None else 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('svc_program', 'odd', 'even', 'selection_roms', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--kof-program', type=Path, required=True,
                        help='stock KOF 2003 program (271-pd.bin) holding the ground movement reference')
    parser.add_argument('--voice', action='store_true',
                        help="play the round-start voice from route-f.bin")
    args = parser.parse_args()
    try:
        stock = args.kof_program.read_bytes()
        prepare(args.svc_program, args.odd, args.even, args.selection_roms, args.output,
                voice=args.voice, ground=kof_compiler.stock_ground_reference(stock),
                stock_specials=special_moves.stock_specials(stock))
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare Guile: {error}\n')
