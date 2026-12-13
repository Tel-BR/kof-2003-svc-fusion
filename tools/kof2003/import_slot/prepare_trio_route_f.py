"""Assemble the trio's Pre-fight & Intro Rehearsal from the approved Selection."""

import argparse
import hashlib
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import chunli_round
import custom_palettes
import dhalsim_round
import guile_round
import kof_compiler
import match_hud
import match_install
import prepare_route_f
import special_moves

DONOR_V1_SHA256 = '894a60db4aa00d02ccbe56b6af761943e96e8113d7d4a2e9fa7020b29b9238fc'
# Dhalsim's stretch effect lives past the first 8 MiB, in the second donor V ROM.
DONOR_V2_SHA256 = '85f3608683292255fb55f8cdb996887b3b2443ecc76f0a07e217e2d28ca4eaad'
DONOR_M1_SHA256 = '0614ec869c369a1c92dc0dc0f8393612bffd17142c4d59f99991401633970578'
STOCK_SOUND = {
    '271-v1c.v1': 'd62cfd0bbe4974c6e2d4a0968ea8f38ae9a2b06220da11dbb6b3ed912bda0f28',
    '271-v2c.v2': 'e10f0698963c5d17012558c44340ae58543f192d9fae51c7539dfbe2cfdd726a',
    '271-m1c.m1': '13e6ed399292eff412d5c7ddb2285111afda8342efb06ba6d2d865775abfadc6',
}
# The next 68000 routine starts at $018860 (sound catalog research 32).
SOUND_TABLE = slice(0x016CC2, 0x018860)
STOCK_TABLE_SHA256 = '5c2278f9386921b640aa4e49363e5ff31b82dca5d957217d4a72bacc642913f9'
PROGRAM = '271-pd.bin'
FIX = '271-s1.s1'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def rom_hashes(rom_dir):
    """Return a deterministic sorted mapping of filename -> SHA-256 for a ROM directory."""
    rom_dir = Path(rom_dir)
    if not rom_dir.is_dir():
        raise ValueError(f'ROM directory does not exist: {rom_dir}')
    entries = sorted(rom_dir.iterdir(), key=lambda entry: entry.name)
    if not all(entry.is_file() for entry in entries):
        raise ValueError('ROM directory must contain only files')
    return {entry.name: digest(entry.read_bytes()) for entry in entries}


def verify_stock_sound(files):
    for name, expected in STOCK_SOUND.items():
        if digest(files[name].read_bytes()) != expected:
            raise ValueError(f'{name} does not match the stock SHA-256')


def prepare(args):
    # One snapshot of the saved Color Edit palettes for the whole candidate (args.snapshot when the
    # caller already read it); an invalid store stops here, before anything is written.
    palettes, _ = getattr(args, 'snapshot', None) or custom_palettes.read_saved_palettes(
        getattr(args, 'palettes', None))
    selection = prepare_route_f.private_path(args.selection)
    stock = prepare_route_f.private_path(args.stock)
    svc_dir = prepare_route_f.private_path(args.svc_dir)
    svc_program = prepare_route_f.private_path(args.svc_program)
    output = args.output.absolute()
    private = prepare_route_f.PRIVATE.resolve(strict=True)
    parent = output.parent.resolve(strict=True)
    if not parent.is_relative_to(private) or output.name in ('', '..', '.'):
        raise ValueError('output must be a new directory inside private/')
    output = parent / output.name
    if output.exists() or output.is_symlink():
        raise ValueError('choose a new output directory')
    stock_program = prepare_route_f.private_path(stock / PROGRAM).read_bytes()
    stock_table = stock_program[SOUND_TABLE]
    ground = kof_compiler.stock_ground_reference(stock_program)
    stock_specials = special_moves.stock_specials(stock_program)
    selection_files = {
        entry.name: prepare_route_f.private_path(entry) for entry in selection.iterdir()
        if entry.name not in (prepare_route_f.PACK_NAME, 'route-f.pack')
    }
    if not all(path.is_file() for path in selection_files.values()):
        raise ValueError('Selection ROM directory must contain only files')
    if digest(stock_table) != STOCK_TABLE_SHA256:
        raise ValueError('reference 68000 sound table at $016CC2 is not stock')
    base_program = selection_files[PROGRAM].read_bytes()
    if base_program[SOUND_TABLE] != stock_table:
        raise ValueError('Selection 68000 sound table at $016CC2 is not stock')
    verify_stock_sound(selection_files)

    voiced = not args.unvoiced
    with TemporaryDirectory(prefix='trio-route-f-', dir=output.parent) as temporary:
        stage = Path(temporary)
        guile, dhalsim, chunli = (stage / fighter for fighter in ('guile', 'dhalsim', 'chunli'))
        c5, c6 = (svc_dir / name for name in ('269-c5r.c5', '269-c6r.c6'))
        guile_tiles = guile_round.prepare(svc_program, c5, c6, selection, guile, voice=voiced,
                                          ground=ground, palettes=palettes, stock_specials=stock_specials)
        dhalsim_round.prepare(svc_program, c5, c6, guile, dhalsim, voice=voiced, ground=ground,
                              palettes=palettes, extra_tiles=guile_tiles, stock_specials=stock_specials)
        chunli_round.prepare(svc_program, svc_dir, dhalsim, chunli, voice=voiced, ground=ground,
                             palettes=palettes, stock_specials=stock_specials)
        program, s1 = match_hud.install_hud(base_program, selection_files[FIX].read_bytes())
        program, _ = match_install.prepare_trio(program, [
            folder / 'declaration.json' for folder in (guile, dhalsim, chunli)
        ])
        if program[SOUND_TABLE] != stock_table:
            raise ValueError('assembled 68000 sound table differs from stock at $016CC2')

        candidate = stage / 'candidate'
        roms = candidate / 'roms'
        roms.mkdir(parents=True)
        for name, path in selection_files.items():
            if name not in (PROGRAM, FIX, 'selection-c9.bin', 'selection-c10.bin'):
                shutil.copyfile(path, roms / name)
        (roms / PROGRAM).write_bytes(program)
        (roms / FIX).write_bytes(s1)
        for chip in ('selection-c9.bin', 'selection-c10.bin'):
            shutil.copyfile(chunli / chip, roms / chip)
        verify_stock_sound({name: roms / name for name in STOCK_SOUND})
        if voiced:
            tracked_manifest = prepare_route_f.TRIO_VOICE_MANIFEST
            manifest = stage / tracked_manifest.name
            shutil.copyfile(tracked_manifest, manifest)
            prepare_route_f.prepare(SimpleNamespace(
                manifest=manifest, rom_dir=roms,
                donor_v1=svc_dir / '269-v1.v1', v1_sha256=DONOR_V1_SHA256,
                donor_v2=svc_dir / '269-v2.v2', v2_sha256=DONOR_V2_SHA256,
                donor_m1=svc_dir / '269-m1.m1', m1_sha256=DONOR_M1_SHA256,
            ))
        match_install.publish_prepared_directory(candidate, output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('selection', 'stock', 'svc-dir', 'svc-program', 'output'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    parser.add_argument('--unvoiced', action='store_true', help='build the stock-audio replay control')
    parser.add_argument('--palettes', type=Path, default=custom_palettes.PALETTES_JSON,
                        help="saved Color Edit C/D palettes (default: the editor's private store)")
    args = parser.parse_args()
    try:
        args.snapshot = saved, store_sha256 = custom_palettes.read_saved_palettes(args.palettes)
        output = prepare(args)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare trio: {error}\n')
    for name, sha256 in STOCK_SOUND.items():
        print(f'{name} stock SHA-256 {sha256}')
    print(f'68000 sound table at $016CC2 matches stock byte for byte ({STOCK_TABLE_SHA256})')
    if store_sha256 is None:
        print(f'Saved C/D palettes: none at {args.palettes}; every variant keeps the generated colours')
    else:
        print(f'Saved C/D palettes: {args.palettes} SHA-256 {store_sha256}')
    for fighter in (guile_round.FIGHTER, dhalsim_round.FIGHTER, chunli_round.FIGHTER):
        variants = saved.get(fighter, {})
        print(f'  {fighter}: ' + ', '.join(
            f"{name} {'saved' if name in variants else 'generated'}" for name in custom_palettes.SAVED_VARIANTS))
    print(f'Prepared {output}')


if __name__ == '__main__':
    main()
