"""Prepare Dhalsim's pre-fight declaration and two extended graphics chips in private/.

With --voice the intro requests the sample from the candidate's Route F pack.
"""
import argparse
from pathlib import Path

from prepare_route_f import (trio_attack_voices, trio_hit_voices, trio_intro_word,
                             trio_ko_word, trio_safe_fall_voice, trio_sfx_word,
                             trio_special_sounds, trio_win_sounds)
import kof_compiler
import round_fighter
import special_moves
import specials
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


def special_sounds():
    """Every Route F cue Dhalsim's specials and command attacks request, keyed by SVC row.

    Rows 2626 (Blast flame SFX) and 2632 (Air Dive D SFX) share the SVC Z80 command word of 2625 and
    2631; rows 2591 and 2592 reuse Dhalsim's light/heavy attack voices (samples 9 and 10).
    """
    words = dict(trio_special_sounds(SLOT))
    light, heavy = trio_attack_voices(SLOT)
    words[2591] = light
    words[2592] = heavy
    words[2626] = words[2625]
    words[2632] = words[2631]
    return words


# --- Fighter Declaration: specials, teleports and command attacks (specials ticket 02) -------------------
# Every value is from the one MAME 0.289 pass of 2026-12-11, both sides
# (private/work/special-ops-specials/measure/dhalsim/dhalsim-specials-record.md) and VERIFIED STATIC
# reads of Dhalsim's SVC action handlers ($050B6E..$05252E, param blocks +$EF = $1A..$2F).
SVC_LIFE_NOTE = 'damage of 224; SVC varies by 1-2 between hits'
# The three fire moves burn the opponent, as SVC does and as Kyo's fire does in KOF 2003 (owner, 2026-12-11).
FIRE = specials.Projectile(spawn_frame=15, offset_x=56, offset_y=64, svc_object=0x0313CC, burn=True,
                           # Owner, 2026-12-11: Yoga Fire clashes as a mid projectile, like the Sonic Boom (33 to 97).
                           # The fireball is drawn 64 px up and a box is centred in 2 px steps, so 33-97 (centre 65)
                           # cannot be encoded; 32-96 keeps the same reach (under the lowest stock top, 44, and over
                           # the highest stock bottom, 79). Recorded in the ticket for the owner.
                           clash_height=(32, 96), vanish_animation=0x09D)
FLAME = specials.Projectile(spawn_frame=19, offset_x=0, offset_y=0, svc_object=0x050DD0,
                            vanish_animation=0x089, follow_owner=True, knockdown=True, burn=True,
                            contact_hold_frames=4, recover_on_guard=True)
BLAST = specials.Projectile(spawn_frame=19, offset_x=0, offset_y=0, svc_object=0x050DD0,
                            vanish_animation=0x08E, follow_owner=True, knockdown=True, burn=True,
                            contact_hold_frames=4)


def _teleport(name, motion, request, animation, frames, state, *, direction, aerial=False):
    """Yoga Teleport: A+C moves 32 px, B+D 160 px; no hurtbox on frames 0-45 (VERIFIED RUNTIME)."""
    hidden, reappear = (0x09A, 0x09B) if aerial else (0x097, 0x098)
    fall = 0x09C if aerial else None
    height = {'air_height': 0x20} if aerial else {}
    return specials.Special(
        name, motion, svc_action=request, svc_request=request,
        strengths=(
            specials.Strength('ac', state, animation, frames,
                              teleport=specials.Teleport(hidden, reappear, 32 * direction, fall,
                                                         reappear_sound_row=2627)),
            specials.Strength('bd', state + 1, animation, frames,
                              teleport=specials.Teleport(hidden, reappear, 160 * direction, fall,
                                                         reappear_sound_row=2627)),
        ),
        aerial=aerial, status='VERIFIED RUNTIME', start_sound_row=2627, **height)


SPECIALS = specials.validate((
    specials.Special(
        'yoga-fire', 'quarter-circle-forward', svc_action=0x050B6E, svc_request=0x050BDC,
        strengths=(specials.Strength('a', 0x080, 0x080, 40, 0x082, 4 * specials.ONE_PIXEL, svc_attack_index=0x2A),
                   specials.Strength('c', 0x081, 0x081, 39, 0x083, 7 * specials.ONE_PIXEL, svc_attack_index=0x2B)),
        projectile=FIRE, svc_hit_loss=(13, 14), status='VERIFIED RUNTIME', start_sound_row=2593,
        spawn_sound_row=2624),
    specials.Special(
        'yoga-flame', 'half-circle-back', svc_action=0x050C9E, svc_request=0x050D08,
        strengths=(specials.Strength('a', 0x082, 0x085, 38, projectile_animation=0x087, svc_attack_index=0x2C,
                                     hold_animation=0x0A0, recovery_animation=0x0A2),
                   specials.Strength('c', 0x083, 0x086, 39, projectile_animation=0x088, svc_attack_index=0x2D,
                                     hold_animation=0x0A1, recovery_animation=0x0A3)),
        projectile=FLAME, svc_hit_loss=(18, 20), status='VERIFIED RUNTIME', start_sound_row=2594,
        spawn_sound_row=2625),
    specials.Special(
        'yoga-blast', 'half-circle-back', svc_action=0x050E78, svc_request=0x050EE2,
        strengths=(specials.Strength('b', 0x084, 0x08A, 48, projectile_animation=0x08C, svc_attack_index=0x2E,
                                     hold_animation=0x0A4, recovery_animation=0x0A6),
                   specials.Strength('d', 0x085, 0x08B, 64, projectile_animation=0x08D, svc_attack_index=0x2F,
                                     hold_animation=0x0A5, recovery_animation=0x0A7)),
        projectile=BLAST, status='VERIFIED RUNTIME', start_sound_row=2595,
        spawn_sound_row=2611, extra_spawn_sound_row=2626),
    # The teleports: the ground ones last 64 frames, the air ones 77 from a neutral jump.
    _teleport('yoga-teleport-forward', 'forward-down-down-forward', 0x050FC0, 0x096, 64, 0x097, direction=1),
    _teleport('yoga-teleport-back', 'back-down-down-back', 0x0510D2, 0x096, 64, 0x099, direction=-1),
    _teleport('yoga-teleport-forward-air', 'forward-down-down-forward', 0x051100, 0x099, 77, 0x09B,
              direction=1, aerial=True),
    _teleport('yoga-teleport-back-air', 'back-down-down-back', 0x05135C, 0x099, 77, 0x09D,
              direction=-1, aerial=True),
    # Ground command attacks (owner, 2026-12-10; SVC +$EF indices VERIFIED STATIC).
    specials.Special(
        'back-command', 'back', svc_action=0x052068, svc_request=0x052068,
        strengths=(specials.Strength('a', 0x078, 0x0C0, 20, svc_attack_index=0x1A),
                   specials.Strength('b', 0x079, 0x0C1, 34, svc_attack_index=0x1B, svc_hit_loss=(9, 10)),
                   # A headbutt that hits twice (11 at +11, 5 at +27: VERIFIED RUNTIME, both sides).
                   specials.Strength('c', 0x07A, 0x0C2, 46, svc_attack_index=0x1C, svc_hit_loss=(11, 11),
                                     svc_hits=2, final_hit_extra_half_width=1),
                   specials.Strength('d', 0x07B, 0x0C3, 41, svc_attack_index=0x1D, svc_hit_loss=(15, 15))),
        status='VERIFIED RUNTIME', command_attack=True),
    specials.Special(
        'down-forward-high-command', 'down-forward', svc_action=0x05213E, svc_request=0x05213E,
        strengths=(specials.Strength('a', 0x07C, 0x0C9, 35, svc_attack_index=0x1F, svc_hit_loss=(9, 9)),
                   # Hits three times when the opponent is a little closer than at round start (10, 4, 2 at +20,
                   # +28, +33: VERIFIED RUNTIME, `dfwalk`); from round-start distance the first hit pushes him out.
                   specials.Strength('c', 0x07D, 0x0CB, 46, svc_attack_index=0x20, svc_hit_loss=(10, 11),
                                     svc_hits=3)),
        status='VERIFIED RUNTIME', command_attack=True, crouch_end=True),
    specials.Special(
        'down-forward-slide-command', 'down-forward', svc_action=0x0521B6, svc_request=0x0521B6,
        strengths=(specials.Strength('b', 0x07E, 0x0D0, 39, svc_attack_index=0x21,
                                     hold_animation=0x0D1, recovery_animation=0x0D2,
                                     slide=(0xA0000, 0xDAAA), svc_hit_loss=(9, 10)),
                   specials.Strength('d', 0x07F, 0x0D3, 44, svc_attack_index=0x22,
                                     hold_animation=0x0D4, recovery_animation=0x0D5,
                                     slide=(0xA0000, 0xEBBB), knockdown=True, svc_hit_loss=(15, 16))),
        status='VERIFIED RUNTIME', command_attack=True, low=True, crouch_end=True),
    # D at any point of the run (owner, 2026-12-11): KOF 2003 state $023, the imported forward-forward.
    specials.Special(
        'run-kick', 'run', svc_action=0x0524E2, svc_request=0x0524E2,
        # The SVC hit launches the opponent (`dashfar`, VERIFIED RUNTIME): knockdown. SVC's box kind there is 17;
        # that kind as a generic knockdown signal stays a HYPOTHESIS (one fighter only).
        strengths=(specials.Strength('d', 0x090, 0x0C4, 55, svc_attack_index=0x1E, svc_hit_loss=(19, 19),
                                     knockdown=True),),
        status='VERIFIED RUNTIME', command_attack=True),
    # Aerial command attacks: back + A/B/C/D last until landing; down + C/D dive at 6.5 px/f (VERIFIED RUNTIME).
    specials.Special(
        'air-back-command', 'back', svc_action=0x0522BE, svc_request=0x0522BE,
        strengths=(specials.Strength('a', 0x091, 0x0C5, 0, svc_attack_index=0x23, land_animation=0x0CC),
                   specials.Strength('b', 0x092, 0x0C6, 0, svc_attack_index=0x24, land_animation=0x0CD),
                   specials.Strength('c', 0x093, 0x0C7, 0, svc_attack_index=0x25, land_animation=0x0CE),
                   specials.Strength('d', 0x094, 0x0C8, 0, svc_attack_index=0x26, land_animation=0x0CF)),
        status='VERIFIED RUNTIME', command_attack=True, aerial=True, air_height=0x20),
    specials.Special(
        'air-dive', 'down', svc_action=0x0523B0, svc_request=0x0523B0,
        strengths=(specials.Strength('c', 0x095, 0x090, 55, svc_attack_index=0x28,
                                     rise_animation=0x093, land_animation=0x094,
                                     arc=specials.Arc(vx=0x60100, vy=-0x27D00, gravity=0),
                                     start_sound_row=2591, extra_start_sound_row=2631),
                   specials.Strength('d', 0x096, 0x08F, 43, svc_attack_index=0x27,
                                     rise_animation=0x092, land_animation=0x094,
                                     arc=specials.Arc(vx=0x49900, vy=-0x49900, gravity=0),
                                     start_sound_row=2592, extra_start_sound_row=2632)),
        status='VERIFIED RUNTIME', command_attack=True, aerial=True, air_height=0x20),
))
# Every special and command attack of Dhalsim's SVC inventory (supers and the Exceed are not built).
INSTALLED_SPECIALS = tuple(special.name for special in SPECIALS)


def installed_specials():
    return tuple(special for special in SPECIALS if special.name in INSTALLED_SPECIALS)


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
            extra_tiles=0, stock_specials=None):
    """palettes is the saved Color Edit store snapshot; this fighter reads its own entry.

    extra_tiles shifts the Added Space destination past the previous fighter's appended art
    (Guile's MUGEN run, ticket 02); the donor tiles and behavior are unchanged.
    stock_specials (special_moves.stock_specials of the stock program) installs the specials.
    """
    moves = installed_specials() if stock_specials is not None else ()
    round_fighter.prepare_round(
        svc_program, {2: (odd, even)}, existing_roms, output, slot=SLOT, table=SVC_TABLE,
        intro_animation=INTRO_ANIMATION, fixed=0x59000, bank=FRAME_BANK, steps_at=STEP_ADDRESS,
        palette_index=0x7240, tile_shift=svc.ADDED_SPACE_SHIFT - 2 * svc.SVC_PAIR_TILES + extra_tiles,
        voice_step=VOICE_STEP, sound_word=trio_intro_word(SLOT), voice=voice,
        ko_sound_word=trio_ko_word(SLOT), attack_voices=trio_attack_voices(SLOT),
        hit_voices=trio_hit_voices(SLOT), safe_fall_voice=trio_safe_fall_voice(SLOT),
        win_sounds=trio_win_sounds(SLOT),
        move_sounds=move_sounds(), ground=ground, saved_palettes=(palettes or {}).get(FIGHTER),
        specials=moves, stock_specials=stock_specials,
        special_sounds=special_sounds() if moves else None,
        specials_at=0x5F400)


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
        stock = args.kof_program.read_bytes()
        prepare(args.svc_program, args.odd, args.even, args.existing_roms, args.output,
                voice=args.voice,
                ground=kof_compiler.stock_ground_reference(stock),
                stock_specials=special_moves.stock_specials(stock))
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare Dhalsim: {error}\n')
