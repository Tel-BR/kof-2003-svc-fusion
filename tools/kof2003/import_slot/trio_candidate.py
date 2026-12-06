"""Prepare the integrated trio candidate ROM set: approved Selection, HUD and voiced round intros.

This is the recipe of the private `special-ops-trio/cand-intro/prepare.py`, kept callable so a
proof can rebuild the candidate from the working tree and check that two builds are identical.
Every input and output stays under `private/`.
"""
import hashlib
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import chunli_round
import dhalsim_round
import guile_round
import intro_voice
import kof_compiler
import match_hud
import match_install

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = ROOT / 'private'
SELECTION = PRIVATE / 'work/special-ops-trio/cand-selection/roms'
DONOR = PRIVATE / 'work/decryption-mame/results'
SVC_PROGRAM = DONOR / 'svc-program-mame/maincpu.bin'
SVC_PORT = DONOR / 'svc-port'


def prepare(output, selection=SELECTION, donor_program=SVC_PROGRAM, svc_port=SVC_PORT):
    """Write the candidate ROM directory to `output` (it must not exist); return file name -> SHA-256."""
    output = Path(output)
    if output.exists():
        raise ValueError('choose a new output directory')
    c5, c6 = svc_port / '269-c5r.c5', svc_port / '269-c6r.c6'
    base_program = (selection / '271-pd.bin').read_bytes()
    ground = kof_compiler.stock_ground_reference(base_program)
    with TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp)
        guile, dhalsim, chunli = stage / 'guile', stage / 'dhalsim', stage / 'chunli'
        # This intro replay uses the original trio layout; the Route F builder installs MUGEN runs.
        guile_round.prepare(donor_program, c5, c6, selection, guile, voice=intro_voice.GUILE, ground=ground,
                            include_mugen_run=False)
        dhalsim_round.prepare(donor_program, c5, c6, guile, dhalsim, voice=intro_voice.DHALSIM, ground=ground)
        chunli_round.prepare(donor_program, svc_port, dhalsim, chunli, ground=ground, include_mugen_run=False)
        program, srom = match_hud.install_hud(base_program, (selection / '271-s1.s1').read_bytes())
        program, _ = match_install.prepare_trio(program, [
            guile / 'declaration.json', dhalsim / 'declaration.json', chunli / 'declaration.json'])
        roms = stage / 'roms'
        shutil.copytree(selection, roms)
        (roms / '271-pd.bin').write_bytes(program)
        (roms / '271-s1.s1').write_bytes(srom)
        for chip in chunli.glob('selection-*.bin'):
            shutil.copyfile(chip, roms / chip.name)
        for voice in (intro_voice.GUILE, intro_voice.DHALSIM, intro_voice.CHUNLI):
            intro_voice.install_candidate(roms, svc_port, voice)
        hashes = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(roms.iterdir())}
        match_install.publish_prepared_directory(roms, output)
    return hashes
