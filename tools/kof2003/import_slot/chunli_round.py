"""Prepare Chun-Li's pre-fight declaration and append her graphics after the installed chips."""
import argparse
from pathlib import Path

from prepare_route_f import (trio_attack_voices, trio_hit_voices, trio_intro_word,
                             trio_ko_word, trio_safe_fall_voice, trio_win_sounds)
import kof_compiler
import mugen_run
import prepare_route_f
import round_fighter
import specials


FIGHTER = 'chunli'                   # Color Edit's name for this fighter
SLOT = 0x32
SVC_TABLE = 18
# The owner's indexed MUGEN run source (ticket 03); stays under private/.
MUGEN_REVIEW = prepare_route_f.PRIVATE / 'work/mugen-svc-visual-review/review-data.json'

# --- Fighter Declaration: specials and command attacks (specials ticket 03) -----------------------------
# Every value is from the one MAME 0.289 pass of 2026-12-12, both sides
# (private/work/special-ops-specials/measure/chunli/chunli-specials-record.md). `svc_action` is the command
# evaluator's exit; `svc_request` is the instruction that requests the light strength's first animation
# (VERIFIED STATIC).
# Owner (2026-12-12): Kikoken clashes as mid, 32-96, like the approved Yoga Fire.
# The Kikoken's vanish is animation $0A2 of SVC table $25, not of her own table: no vanish is declared until
# the ticket's high-reasoning phase decides how to import it.
KIKOKEN = specials.Projectile(spawn_frame=19, offset_x=40, offset_y=68, svc_object=0x04E59E,
                              clash_height=(32, 96))

SPECIALS = specials.validate((
    specials.Special(
        'kikoken', 'half-circle-forward', svc_action=0x04E3BE, svc_request=0x04E3D4,
        strengths=(specials.Strength('a', 0x070, 0x08C, 39, 0x09C, 0,
                                     projectile_spawn=(11, 0, 0)),
                   specials.Strength('c', 0x071, 0x08D, 55, 0x0A2, 5 * specials.ONE_PIXEL,
                                     projectile_spawn=(19, 40, 68))),
        projectile=KIKOKEN, svc_hit_loss=(13, 14), status='VERIFIED RUNTIME',
        start_sound_row=2435, spawn_sound_row=2464),
    specials.Special(
        'hop-kick', 'half-circle-back', svc_action=0x04E6FE, svc_request=0x04E714,
        strengths=(specials.Strength('b', 0x072, 0x096, 58, hold_animation=0x098, recovery_animation=0x09A),
                   specials.Strength('d', 0x073, 0x097, 58, hold_animation=0x099, recovery_animation=0x09A)),
        svc_hit_loss=(21, 22), status='VERIFIED RUNTIME', start_sound_row=2452, spawn_sound_row=2467),
    specials.Special(
        'spinning-bird-kick', 'charge-down-up', svc_action=0x04E94E, svc_request=0x04E964,
        strengths=(specials.Strength('b', 0x074, 0x08E, 58, hold_animation=0x08F, recovery_animation=0x090,
                                     svc_hits=2),
                   specials.Strength('d', 0x075, 0x08E, 118, hold_animation=0x08F, recovery_animation=0x090,
                                     svc_hits=6)),
        svc_hit_loss=(10, 10), status='VERIFIED RUNTIME', start_sound_row=2437, spawn_sound_row=2465),
    specials.Special(
        'tenshokyaku', 'forward-down-down-forward', svc_action=0x04E806, svc_request=0x04E81C,
        strengths=(specials.Strength('b', 0x076, 0x091, 55, rise_animation=0x093, fall_animation=0x095,
                                     land_animation=0x0A3, svc_hit_loss=(17, 17)),
                   specials.Strength('d', 0x077, 0x092, 84, rise_animation=0x094, fall_animation=0x095,
                                     land_animation=0x0A3, svc_hits=2)),
        svc_hit_loss=(8, 8), status='VERIFIED RUNTIME', start_sound_row=2438, spawn_sound_row=2468),
    specials.Special(
        'forward-command', 'forward', svc_action=0x04F036, svc_request=0x04F066,
        strengths=(specials.Strength('b', 0x078, 0x086, 35, svc_hit_loss=(11, 11)),
                   specials.Strength('d', 0x079, 0x087, 40, svc_hit_loss=(11, 11))),
        status='VERIFIED RUNTIME', command_attack=True, start_sound_row=2416),
    specials.Special(
        'down-forward-low-command', 'down-forward', svc_action=0x04F0FE, svc_request=0x04F134,
        strengths=(specials.Strength('b', 0x07A, 0x085, 35, svc_hit_loss=(12, 12)),),
        status='VERIFIED RUNTIME', command_attack=True, low=True, start_sound_row=2417),
    specials.Special(
        'down-forward-hop-command', 'down-forward', svc_action=0x04F168, svc_request=0x04F1B2,
        strengths=(specials.Strength('d', 0x07B, 0x083, 47, rise_animation=0x084, land_animation=0x09B,
                                     svc_hit_loss=(11, 12)),),
        status='VERIFIED RUNTIME', command_attack=True, start_sound_row=2417),
    specials.Special(
        'yousou-kyaku', 'down', svc_action=0x04F254, svc_request=0x04F27A,
        strengths=(specials.Strength('b', 0x07C, 0x080, 71, land_animation=0x006, svc_hit_loss=(11, 12)),),
        status='VERIFIED RUNTIME', command_attack=True, aerial=True, air_height=0x20, start_sound_row=2417),
    specials.Special(
        'youshi-ken', 'button', svc_action=0x04F4AA, svc_request=0x04F51A,
        strengths=(specials.Strength('c', 0x07D, 0x081, 32, svc_hit_loss=(16, 16)),),
        status='VERIFIED RUNTIME', command_attack=True, aerial=True, air_height=0x30,
        aerial_jump='up-forward', start_sound_row=2417, extra_start_sound_row=206),
))
# Nothing is installed yet: the red scenarios run on ticket 02's candidate (ticket 03, red first).
INSTALLED_SPECIALS = ()


def installed_specials():
    return tuple(special for special in SPECIALS if special.name in INSTALLED_SPECIALS)


def prepare(program, svc_dir, existing_roms, output, voice=True, *, ground, palettes=None, include_mugen_run=True):
    """palettes is the saved Color Edit store snapshot; this fighter reads its own entry."""
    pairs = {index: tuple(svc_dir / f'269-c{number}r.c{number}' for number in numbers)
             for index, numbers in ((1, (3, 4)), (2, (5, 6)))}
    run = mugen_run.load_run(MUGEN_REVIEW, mugen_run.CHUNLI) if include_mugen_run else None
    round_fighter.prepare_round(
        program, pairs, existing_roms, output, slot=SLOT, table=SVC_TABLE, intro_animation=352,
        fixed=0x5C000, bank=0x700000, steps_at=0x709000, palette_index=0x7280,
        tile_shift=0x50000, voice_step=5, sound_word=trio_intro_word(SLOT), voice=voice,
        ko_sound_word=trio_ko_word(SLOT), attack_voices=trio_attack_voices(SLOT),
        hit_voices=trio_hit_voices(SLOT), safe_fall_voice=trio_safe_fall_voice(SLOT),
        win_sounds=trio_win_sounds(SLOT),
        ground=ground, saved_palettes=(palettes or {}).get(FIGHTER), mugen_run=run)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('svc_program', 'svc_dir', 'existing_roms', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--kof-program', type=Path, required=True,
                        help='stock KOF 2003 program (271-pd.bin) holding the ground movement reference')
    parser.add_argument('--no-voice', action='store_true', help="build an unvoiced control declaration")
    args = parser.parse_args()
    try:
        prepare(args.svc_program, args.svc_dir, args.existing_roms, args.output, voice=not args.no_voice,
                ground=kof_compiler.stock_ground_reference(args.kof_program.read_bytes()))
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare Chun-Li: {error}\n')
