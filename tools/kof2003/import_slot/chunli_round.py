"""Prepare Chun-Li's pre-fight declaration and append her graphics after the installed chips."""
import argparse
from pathlib import Path

from prepare_route_f import (trio_attack_voices, trio_hit_voices, trio_intro_word, trio_special_sounds,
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
# Owner (2026-12-12): Kikoken clashes as mid, 32-96, like the approved Yoga Fire; each projectile brings its own
# SVC vanish. The Kikoken's vanish is animation $0A2 of SVC table $25, not of her own table (a borrowed animation,
# built last: plan v2 step 5).
# Owner's Rehearsal (2026-12-13), settled in SVC (measure/chunli/hr3, VERIFIED RUNTIME both sides): the
# Hazanshu (hop kick) is an overhead (crouch guard takes the hit); close C chains into f+B, f+D, df+B and df+D
# on hit (close B into f+B, close D into f+D); a stomp on a jumping opponent is an air hit he lands from.
# Air heights are in the KOF 2003 reader's units: her jump peaks at 50 there and at 99 px in SVC, so SVC's
# gates ($20 stomp, $30 Youshi Ken) halve; the chained stomp has no gate in SVC (accepted until landing).
# The specials sit at $080 and up: KOF 2003 only lets a normal cancel into a special from state $80 (plan v2).
S = specials.Strength
ONE = specials.ONE_PIXEL
KIKOKEN = specials.Projectile(spawn_frame=19, offset_x=40, offset_y=68, svc_object=0x04E59E,
                              clash_height=(32, 96), vanish_animation=0x0A2, vanish_table=0x25)
HOP_ARC = specials.Arc(0xA0000, 0x18000, 0x8000)
TENSHO_B_ARC = specials.Arc(0x18000, 0x60000, 0x5000, True)
TENSHO_D_ARC = specials.Arc(0x28000, 0x88000, 0x6000, True)
# df+D: SVC moves x only while |vy| <= 4.5 (`$04F228`), so she rises straight, drifts over the top and drops straight.
DF_HOP_ARC = specials.Arc(0x30000, 0x78000, 0x8000, vx_window=0x48000)
# The stomp bounces off the opponent's head and falls like the forward jump (state $00C: landing $018).
# Owner (2026-12-13): a forward jump's bounce keeps going forward. SVC `$04F2C2` keeps the jump's vx and adds one
# pixel forward (VERIFIED RUNTIME `cl-hr3-fjstomp`: 3.3 -> 4.3 px/f); a neutral jump's bounce stays vertical.
YOUSOU_BOUNCE = specials.Bounce(state=0x07E, animation=0x09D, arc=specials.Arc(0, 0xA0000, 0x9000),
                                jump_state=0x00C, carry_vx=0x10000)

SPECIALS = specials.validate((
    specials.Special(
        'kikoken', 'half-circle-forward', svc_action=0x04E3BE, svc_request=0x04E3D4,
        strengths=(S('a', 0x080, 0x08C, 39, 0x09C, 0, svc_attack_index=0x20, svc_hit_loss=(0, 0),
                     projectile_spawn=(11, 0, 0)),
                   S('c', 0x081, 0x08D, 55, 0x0A2, 5 * ONE, svc_attack_index=0x21, svc_hit_loss=(13, 14),
                     projectile_spawn=(19, 40, 68))),
        projectile=KIKOKEN, svc_hit_loss=(13, 14), status='VERIFIED RUNTIME',
        start_sound_row=2435, spawn_sound_row=2464),
    specials.Special(
        'hop-kick', 'half-circle-back', svc_action=0x04E6FE, svc_request=0x04E714,
        strengths=(S('b', 0x082, 0x096, 51, svc_attack_index=0x27, svc_hit_loss=(21, 22),
                     rise_animation=0x098, land_animation=0x09A, arc=HOP_ARC),
                   S('d', 0x083, 0x097, 53, svc_attack_index=0x28, svc_hit_loss=(22, 22),
                     rise_animation=0x099, land_animation=0x09A, arc=HOP_ARC)),
        overhead=True, status='VERIFIED RUNTIME', start_sound_row=2452, spawn_sound_row=2467),
    specials.Special(
        'spinning-bird-kick', 'charge-down-up', svc_action=0x04E94E, svc_request=0x04E964,
        strengths=(S('b', 0x084, 0x08E, 58, svc_attack_index=0x23, svc_hit_loss=(10, 10), svc_hits=2,
                     hold_animation=0x08F, recovery_animation=0x090, spin=(0x28000, 1)),
                   S('d', 0x085, 0x08E, 118, svc_attack_index=0x24, svc_hit_loss=(10, 10), svc_hits=6,
                     hold_animation=0x08F, recovery_animation=0x090, spin=(0x28000, 3),
                     svc_hit_series=(10, 5, 2, 1, 1, 1))),
        status='VERIFIED RUNTIME', start_sound_row=2437, spawn_sound_row=2465),
    specials.Special(
        'tenshokyaku', 'forward-down-down-forward', svc_action=0x04E806, svc_request=0x04E81C,
        strengths=(S('b', 0x086, 0x091, 55, svc_attack_index=0x25, svc_hit_loss=(17, 17),
                     rise_animation=0x093, fall_animation=0x095, land_animation=0x0A3, arc=TENSHO_B_ARC),
                   S('d', 0x087, 0x092, 84, svc_attack_index=0x26, svc_hit_loss=(16, 16), svc_hits=3,
                     rise_animation=0x094, fall_animation=0x095, land_animation=0x0A3, arc=TENSHO_D_ARC)),
        status='VERIFIED RUNTIME', knockdown=True, start_sound_row=2438, spawn_sound_row=2468),
    specials.Special(
        'forward-command', 'forward', svc_action=0x04F036, svc_request=0x04F066,
        strengths=(S('b', 0x078, 0x086, 35, svc_attack_index=0x1A, svc_hit_loss=(11, 11)),
                   S('d', 0x079, 0x087, 40, svc_attack_index=0x1E, svc_hit_loss=(11, 11))),
        normal_chain=True, status='VERIFIED RUNTIME', command_attack=True, start_sound_row=2416),
    specials.Special(
        'down-forward-low-command', 'down-forward', svc_action=0x04F0FE, svc_request=0x04F134,
        strengths=(S('b', 0x07A, 0x085, 35, svc_attack_index=0x1B, svc_hit_loss=(12, 12)),),
        normal_chain=True, status='VERIFIED RUNTIME', command_attack=True, low=True, start_sound_row=2417),
    specials.Special(
        'down-forward-hop-command', 'down-forward', svc_action=0x04F168, svc_request=0x04F1B2,
        strengths=(S('d', 0x07B, 0x083, 47, svc_attack_index=0x1F, svc_hit_loss=(11, 12),
                     rise_animation=0x083, fall_animation=0x084, land_animation=0x09B, arc=DF_HOP_ARC),),
        normal_chain=True, status='VERIFIED RUNTIME', command_attack=True, knockdown=True, start_sound_row=2417),
    specials.Special(
        'yousou-kyaku', 'down', svc_action=0x04F254, svc_request=0x04F27A,
        strengths=(S('b', 0x07C, 0x080, 71, svc_attack_index=0x1C, svc_hit_loss=(11, 12),
                     land_animation=0x006),),
        status='VERIFIED RUNTIME', command_attack=True, aerial=True, air_height=0x10, air_normal_hit=True, start_sound_row=2417,
        bounce=YOUSOU_BOUNCE),
    specials.Special(
        'youshi-ken', 'button', svc_action=0x04F4AA, svc_request=0x04F51A,
        strengths=(S('c', 0x07D, 0x081, 32, svc_attack_index=0x1D, svc_hit_loss=(8, 8), cancel_from_frame=2),),
        status='VERIFIED RUNTIME', command_attack=True, aerial=True, air_height=0x18, air_normal_hit=True,
        aerial_jump='up-forward', start_sound_row=2417),
    # The second C of Youshi Ken: a stomp, accepted from frame 2 until landing; its record lives only in the
    # Youshi Ken's cancel list (it is not on the command directory).
    specials.Special(
        'youshi-ken-stomp', 'button', svc_action=0x04F580, svc_request=0x04F59E,
        strengths=(S('c', 0x088, 0x082, 22, svc_attack_index=0x1D, svc_hit_loss=(8, 8)),),
        status='HYPOTHESIS', command_attack=True, aerial=True, air_height=0x01, air_normal_hit=True,
        chain_from='youshi-ken'),
))
INSTALLED_SPECIALS = tuple(special.name for special in SPECIALS)


def special_sounds():
    """Route F word per SVC sound row of Chun-Li's specials, from the manifest (svc_sound_rows.py wrote it)."""
    words = dict(trio_special_sounds(SLOT))
    rows = {special.start_sound_row for special in installed_specials()}
    rows |= {special.spawn_sound_row for special in installed_specials()}
    rows.discard(None)
    missing = rows - words.keys()
    if missing:
        raise ValueError(f'Chun-Li sound rows without a Route F sample: {sorted(missing)}')
    return words


def installed_specials():
    return tuple(special for special in SPECIALS if special.name in INSTALLED_SPECIALS)


def prepare(program, svc_dir, existing_roms, output, voice=True, *, ground, palettes=None, include_mugen_run=True,
            stock_specials=None):
    """palettes is the saved Color Edit store snapshot; this fighter reads its own entry."""
    moves = installed_specials() if stock_specials is not None else ()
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
        ground=ground, saved_palettes=(palettes or {}).get(FIGHTER), mugen_run=run,
        specials=moves, stock_specials=stock_specials,
        special_sounds=special_sounds() if moves else None, specials_at=None,
        # Kikoken's burst is animation $0A2 of SVC table $25, drawn from graphics pair 3 (chips c7 and c8).
        borrowed_pairs={3: tuple(svc_dir / f'269-c{number}r.c{number}' for number in (7, 8))} if moves else None)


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
