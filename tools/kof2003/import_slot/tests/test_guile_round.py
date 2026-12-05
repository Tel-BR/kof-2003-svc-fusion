"""Guile's pre-fight step scripts, silent or with the installed round-start voice (ticket 04).

Uses the decrypted SVC program from private/ as the donor; skipped without it.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import guile_round  # noqa: E402
import match_install as match  # noqa: E402
import svc_extract  # noqa: E402
import svc_solo_slice as svc  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE, STOCK_EFFECTS  # noqa: E402

SVC_PROGRAM = ROOT / 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'
INTRO = 0x0370


@pytest.fixture(scope='module')
def guile():
    if not SVC_PROGRAM.exists():
        pytest.skip('SVC decrypted binary not found in private/')
    return svc_extract.extract_fighter(svc_extract.load_svc_rom(SVC_PROGRAM), guile_round.SVC_TABLE)


def sounds_by_action(steps):
    offsets = {svc.word(steps, 2 * action) for action in range(match.DIRECTORY_ENTRIES)}
    action_of = {svc.word(steps, 2 * action): action for action in reversed(range(match.DIRECTORY_ENTRIES))}
    return {action_of[offset]: [step['sound'] for step in svc.decode_script(steps, 2 * offset)]
            for offset in offsets}


def test_without_the_voice_only_stock_jump_effects_sound(guile):
    _, steps = guile_round.round_tables(guile, ground=GROUND_REFERENCE)
    assert all(sound in STOCK_EFFECTS for sounds in sounds_by_action(steps).values() for sound in sounds)


def test_with_the_voice_only_the_second_intro_frame_requests_it(guile):
    _, steps = guile_round.round_tables(guile, voice=True, ground=GROUND_REFERENCE)
    scripts = sounds_by_action(steps)
    # SVC animation 348 places its sound command between display frames 0 and 1.
    assert scripts[INTRO][:3] == [None, 0xE001, None]
    assert all(sound in STOCK_EFFECTS for action, sounds in scripts.items() if action != INTRO for sound in sounds)


def test_the_voice_changes_nothing_but_the_sound_trigger(guile):
    state, silent = guile_round.round_tables(guile, ground=GROUND_REFERENCE)
    voiced_state, voiced = guile_round.round_tables(guile, voice=True, ground=GROUND_REFERENCE)
    assert voiced_state == state
    assert len(voiced) == len(silent) + 2
