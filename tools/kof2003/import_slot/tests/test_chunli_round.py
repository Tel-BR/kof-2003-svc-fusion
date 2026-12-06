"""Exercise the real Chun-Li pre-fight declaration when the private donors are available."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import chunli_round
import intro_voice
import match_install as match
import mugen_run
import svc_solo_slice as svc
from pushbox_fixture import GROUND_REFERENCE  # noqa: E402

PRIVATE = ROOT / 'private'
DONOR = PRIVATE / 'work/decryption-mame/results'
BASE = PRIVATE / 'work/special-ops-trio/cand-guile-voice/roms'


def test_chunli_round_declaration_preserves_both_chips_and_plays_salute_then_stance():
    program = DONOR / 'svc-program-mame/maincpu.bin'
    if not all(path.exists() for path in (program, BASE, chunli_round.MUGEN_REVIEW)):
        pytest.skip('requires private SVC donor, approved Guile candidate and MUGEN review data')
    with TemporaryDirectory(dir=PRIVATE) as tmp:
        output = Path(tmp) / 'chunli'
        chunli_round.prepare(program, DONOR / 'svc-port', BASE, output, ground=GROUND_REFERENCE)
        fighter = match.load_declaration(output / 'declaration.json')
        assert fighter.slot == 0x32
        steps = fighter.blobs['steps']
        intro = svc.decode_script(steps, 2 * svc.word(steps, 2 * 0x370))
        assert len(intro) == 22 and sum(s['duration'] for s in intro) == 91
        assert [(i, s['sound']) for i, s in enumerate(intro) if s['sound']] == [(5, 0xE003)]
        assert intro[-1]['control_a'] & svc.END_HOLD
        stance = svc.decode_script(steps, 2 * svc.word(steps, 0))
        assert len(stance) == 8 and sum(s['duration'] for s in stance) == 32
        assert len({s['layers'][0][0] for s in stance}) == 8
        assert stance[-1]['control_a'] & svc.END_RESTART
        assert all(s['sound'] is None for s in stance)
        native_tiles, run_tiles = fighter.resources['tiles']
        run_chips = mugen_run.load_run(chunli_round.MUGEN_REVIEW, mugen_run.CHUNLI).chips()
        for half, name in enumerate(('selection-c9.bin', 'selection-c10.bin')):
            chip = (output / name).read_bytes()
            assert chip.startswith((BASE / name).read_bytes())
            start = (native_tiles['first'] - svc.ADDED_SPACE_SHIFT) * 64
            expected = b''
            for number, lo, hi in ((3 + half, 0x1F597, 0x20000), (5 + half, 0, 0x2B6F)):
                source = (DONOR / f'svc-port/269-c{number}r.c{number}').read_bytes()
                expected += source[lo * 64:hi * 64]
            run_start = (run_tiles['first'] - svc.ADDED_SPACE_SHIFT) * 64
            assert chip[start:run_start] == expected
            assert chip[run_start:] == run_chips[half]


def test_chunli_voice_coexists_with_guiles_on_the_approved_candidate():
    if not (BASE / '271-pd.bin').exists() or not (DONOR / 'svc-port/269-v1.v1').exists():
        pytest.skip('requires private sound donors')
    roms = {name: (BASE / name).read_bytes() for name in ('271-m1c.m1', '271-v2c.v2', '271-pd.bin')}
    v1, m1 = [(DONOR / 'svc-port' / name).read_bytes() for name in ('269-v1.v1', '269-m1.m1')]
    result = intro_voice.install(roms, v1, m1, intro_voice.VOICES['chunli'])
    assert result['271-v2c.v2'][0x4AAB00:0x4ACA00] == v1[0x51BB00:0x51DA00]
    assert int.from_bytes(result['271-pd.bin'][0x16D62:0x16D64], 'big') == 0x1A2E
    assert intro_voice.install(result, v1, m1, intro_voice.GUILE) == result
    assert intro_voice.install(result, v1, m1, intro_voice.VOICES['chunli']) == result
