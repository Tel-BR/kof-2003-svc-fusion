"""The Standing Idle cycle each trio fighter's compiled round tables declare (special-ops-idle-stance 02).

Seam: `round_fighter.round_tables`, the compiled step-script directory the candidate installs.
Expected holds are the SVC donor cycles measured from the owner's dumps: Guile 8 steps of 5 ticks,
Dhalsim 4 then 5 x 3 and 8 x 2, Chun-Li 8 steps of 4. Skipped without the donor program in private/.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import dhalsim_round  # noqa: E402
import guile_round  # noqa: E402
import idle_cycle  # noqa: E402
import round_fighter  # noqa: E402
import svc_extract  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE  # noqa: E402

SVC_PROGRAM = ROOT / 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'
CHUNLI_TABLE, CHUNLI_INTRO = 18, 352  # chunli_round keeps these inline in prepare()
DONOR_SUMMARY = ROOT / 'private/work/special-ops-idle-donor/live-summary.json'

DONOR_HOLDS = {
    'guile': [5] * 8,
    'dhalsim': [4] + [3] * 5 + [2] * 8,
    'chunli': [4] * 8,
}
TABLES = {'guile': guile_round.SVC_TABLE, 'dhalsim': dhalsim_round.SVC_TABLE, 'chunli': CHUNLI_TABLE}
INTROS = {'guile': guile_round.INTRO_ANIMATION, 'dhalsim': dhalsim_round.INTRO_ANIMATION,
          'chunli': CHUNLI_INTRO}


@pytest.fixture(scope='module')
def program():
    if not SVC_PROGRAM.exists():
        pytest.skip('SVC decrypted binary not found in private/')
    return svc_extract.load_svc_rom(SVC_PROGRAM)


@pytest.fixture(scope='module')
def cycles(program):
    result = {}
    for name, table in TABLES.items():
        fighter = svc_extract.extract_fighter(program, table)
        _, steps = round_fighter.round_tables(fighter, INTROS[name], ground=GROUND_REFERENCE)
        result[name] = idle_cycle.compiled_idle_cycle(steps)
    return result


@pytest.mark.parametrize('name', DONOR_HOLDS)
def test_each_fighter_declares_its_donor_holds_in_order(cycles, name):
    assert [step.ticks for step in cycles[name]] == DONOR_HOLDS[name]


@pytest.mark.parametrize(('name', 'period'), [('guile', 40), ('dhalsim', 35), ('chunli', 32)])
def test_each_fighter_declares_its_donor_period(cycles, name, period):
    assert sum(step.ticks for step in cycles[name]) == period


def test_guile_plays_the_donor_poses_twice_not_four_new_ones(cycles):
    # The owner's SVC records 4-7 are byte-identical to records 0-3, so the 40-tick cycle shows
    # four images twice. The loop restarts after step 8, not after step 4.
    assert [step.frame & 0x3FF for step in cycles['guile']] == [0, 1, 2, 3, 0, 1, 2, 3]


@pytest.mark.parametrize('name', DONOR_HOLDS)
def test_only_the_last_step_restarts_the_loop(cycles, name):
    assert [step.restarts for step in cycles[name]] == [False] * (len(DONOR_HOLDS[name]) - 1) + [True]


@pytest.mark.parametrize('name', DONOR_HOLDS)
def test_every_idle_step_is_silent(cycles, name):
    assert [step.sound for step in cycles[name]] == [None] * len(DONOR_HOLDS[name])



@pytest.mark.parametrize('name', DONOR_HOLDS)
def test_declared_holds_match_the_cycle_measured_live_in_svc(cycles, name):
    # The summary holds the holds MAME measured from the running SVC after the timer starts.
    if not DONOR_SUMMARY.exists():
        pytest.skip('SVC live idle measurement not found in private/')
    measured = json.loads(DONOR_SUMMARY.read_text())[name]
    assert [step.ticks for step in cycles[name]] == measured['holds']
