"""Dhalsim's pre-fight declaration, Route F intro voice and coexistence with the trio (ticket 10).

Uses the decrypted SVC donors and private candidate ROMs when available; skips otherwise.
"""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import dhalsim_round  # noqa: E402
import guile_round  # noqa: E402
import intro_voice  # noqa: E402
import kof_compiler as compiler  # noqa: E402
import match_install as match  # noqa: E402
import normal_attacks  # noqa: E402
import svc_extract  # noqa: E402
import svc_solo_slice as svc  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE, STOCK_EFFECTS  # noqa: E402

PRIVATE = ROOT / 'private'
DONOR = PRIVATE / 'work/decryption-mame/results'
SVC_PROGRAM = DONOR / 'svc-program-mame/maincpu.bin'
SELECTION_ROMS = PRIVATE / 'work/special-ops-trio/cand-selection/roms'
INTRO = 0x0370
SAFE_FALL = 0x0056


@pytest.fixture(scope='module')
def dhalsim():
    if not SVC_PROGRAM.exists():
        pytest.skip('SVC decrypted binary not found in private/')
    return svc_extract.extract_fighter(svc_extract.load_svc_rom(SVC_PROGRAM), dhalsim_round.SVC_TABLE)


def sounds_by_action(steps):
    offsets = {svc.word(steps, 2 * action) for action in range(match.DIRECTORY_ENTRIES)}
    action_of = {svc.word(steps, 2 * action): action for action in reversed(range(match.DIRECTORY_ENTRIES))}
    return {action_of[offset]: [step['sound'] for step in svc.decode_script(steps, 2 * offset)]
            for offset in offsets}


STRETCHES = (compiler.ACT_STAND_C_CLOSE, compiler.ACT_STAND_C_FAR,
             compiler.ACT_STAND_D_CLOSE, compiler.ACT_STAND_D_FAR,
             *normal_attacks.AERIAL_NORMAL_ACTIONS)


def test_without_the_voice_only_stock_jump_effects_sound(dhalsim):
    _, steps = dhalsim_round.round_tables(dhalsim, ground=GROUND_REFERENCE)
    assert all(sound in STOCK_EFFECTS for sounds in sounds_by_action(steps).values() for sound in sounds)


def test_with_the_voice_intro_requests_one_route_f_sample_at_step_1(dhalsim):
    state, silent = dhalsim_round.round_tables(dhalsim, ground=GROUND_REFERENCE)
    voiced_state, voiced = dhalsim_round.round_tables(dhalsim, voice=True, ground=GROUND_REFERENCE)
    assert voiced_state == state
    # One intro voice word, one safe-fall voice word ($0056), plus one stretch effect per unique stretched normal.
    stretch_offsets = {svc.word(voiced, 2 * action) for action in STRETCHES}
    assert len(voiced) == len(silent) + 2 + 2 + 2 * len(stretch_offsets)
    scripts = sounds_by_action(voiced)
    assert [(i, s) for i, s in enumerate(scripts[INTRO]) if s is not None] == [(1, 0xE002)]
    safe_fall = [step['sound'] for step in svc.decode_script(voiced, 2 * svc.word(voiced, 2 * SAFE_FALL))]
    assert [(i, s) for i, s in enumerate(safe_fall) if s is not None] == [(0, 0xE017)]
    for action in STRETCHES:
        sounds = [step['sound'] for step in svc.decode_script(voiced, 2 * svc.word(voiced, 2 * action))]
        assert [s for s in sounds if s not in STOCK_EFFECTS] == [0xE00D]
    assert all(sound in STOCK_EFFECTS for action, sounds in scripts.items()
               if action not in (INTRO, SAFE_FALL)
               and svc.word(voiced, 2 * action) not in stretch_offsets for sound in sounds)


def test_dhalsim_round_declaration_and_voice_coexist_with_trio_on_approved_candidate():
    if not SVC_PROGRAM.exists() or not SELECTION_ROMS.exists():
        pytest.skip('requires private SVC donor and approved Selection candidate')
    c5 = DONOR / 'svc-port/269-c5r.c5'
    c6 = DONOR / 'svc-port/269-c6r.c6'
    with TemporaryDirectory(dir=PRIVATE) as tmp:
        stage = Path(tmp)
        guile_out = stage / 'guile'
        dhalsim_out = stage / 'dhalsim'
        guile_tiles = guile_round.prepare(SVC_PROGRAM, c5, c6, SELECTION_ROMS, guile_out, voice=True,
                                          ground=GROUND_REFERENCE)
        dhalsim_round.prepare(SVC_PROGRAM, c5, c6, guile_out, dhalsim_out, voice=True,
                              ground=GROUND_REFERENCE, extra_tiles=guile_tiles)
        fighter = match.load_declaration(dhalsim_out / 'declaration.json')
        assert fighter.slot == 0x31
        assert fighter.blobs['sound'] == bytes.fromhex('E002 E005 E009 E00A E011 E012 E013 E017 E00D E01B FFFF')  # + win voice (Basic Combat 02)
        steps = fighter.blobs['steps']
        intro = svc.decode_script(steps, 2 * svc.word(steps, 2 * INTRO))
        assert len(intro) == 28 and sum(s['duration'] for s in intro) == 130
        assert sum(s['duration'] for s in intro[1:6]) == 25
        assert [(i, s['sound']) for i, s in enumerate(intro) if s['sound']] == [(1, 0xE002)]
        assert intro[-1]['control_a'] & svc.END_HOLD
        stance = svc.decode_script(steps, 2 * svc.word(steps, 0))
        assert stance[-1]['control_a'] & svc.END_RESTART
        assert all(s['sound'] is None for s in stance)
        for number, name in ((5, 'selection-c9.bin'), (6, 'selection-c10.bin')):
            chip = (dhalsim_out / name).read_bytes()
            assert chip.startswith((guile_out / name).read_bytes())
            start = (fighter.resources['tiles'][0]['first'] - svc.ADDED_SPACE_SHIFT) * 64
            donor_chip = (DONOR / f'svc-port/269-c{number}r.c{number}').read_bytes()
            assert chip[start:] == donor_chip[0x5149 * 64:0x73B7 * 64]

    roms = {name: (SELECTION_ROMS / name).read_bytes()
            for name in ('271-m1c.m1', '271-v1c.v1', '271-v2c.v2', '271-pd.bin')}
    v1, m1 = [(DONOR / 'svc-port' / name).read_bytes() for name in ('269-v1.v1', '269-m1.m1')]
    for voice in (intro_voice.GUILE, intro_voice.CHUNLI, intro_voice.DHALSIM):
        roms = intro_voice.install(roms, v1, m1, voice)
    assert roms['271-v2c.v2'][0x406000:0x406F00] == v1[0x110700:0x111600]
    assert roms['271-v1c.v1'][0x4EDA00:0x4F1200] == v1[0x111600:0x114E00]
    assert int.from_bytes(roms['271-pd.bin'][0x16D64:0x16D66], 'big') == 0x1A2F
    assert int.from_bytes(roms['271-pd.bin'][0x16D66:0x16D68], 'big') == 0x1A30
    for voice in (intro_voice.GUILE, intro_voice.CHUNLI, intro_voice.DHALSIM):
        assert intro_voice.install(roms, v1, m1, voice) == roms
