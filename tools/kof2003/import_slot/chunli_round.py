"""Prepare Chun-Li's pre-fight declaration and append her graphics after the installed chips."""
import argparse
from pathlib import Path

from prepare_route_f import (trio_attack_voices, trio_hit_voices, trio_intro_word,
                             trio_ko_word, trio_safe_fall_voice, trio_win_sounds)
import kof_compiler
import mugen_run
import prepare_route_f
import round_fighter


FIGHTER = 'chunli'                   # Color Edit's name for this fighter
SLOT = 0x32
SVC_TABLE = 18
# The owner's indexed MUGEN run source (ticket 03); stays under private/.
MUGEN_REVIEW = prepare_route_f.PRIVATE / 'work/mugen-svc-visual-review/review-data.json'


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
