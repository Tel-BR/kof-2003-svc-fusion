"""One-reaction-at-a-time replay proof for the trio's hit-reaction voices.

Stock KOF 2003 owns the reaction: its hit handlers request $3004 (light) or $3005 (heavy and air hits),
whose dispatchers ($018B2A, $018B72) speak rows 2 and 3 of the fighter's $3100 voice table, and $3006
(hard, $018BBA) speaks row 4. The trio's rows hold Route F words, so every standing, crouching and air
hit speaks its own fighter's voice, one frame after the reaction state starts. Nothing in Basic Combat 07
reaches $3006 (it belongs to knockdowns, Basic Combat 08), so only the light and heavy voices run here.
"""

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from match.run import ROOT
from match.tests.test_route_f_normals_runtime import ATTACK_VOICES, merged, play_attack_inputs
from match.tests.test_route_f_trio_runtime import (
    HIT_VOICES, assert_centered_voice_windows, link_roms_without_route_f,
)
from match.trio_fault_replay import FIGHTERS, HIT_REACTION_SPECS, hit_reaction_inputs

# Which of the slot's hit voices (light, heavy) each reaction speaks.
LIGHT, HEAVY = 0, 1
HIT_VOICE_KIND = {
    'hit': HEAVY, 'hit-light': LIGHT, 'hit-from-air': HEAVY, 'hit-crouch': HEAVY,
    'hit-crouch-light': LIGHT, 'hit-air': HEAVY, 'hit-hop-air': HEAVY,
}
# The defender's own light attack voice, which the hit voice cuts short on its aerial A.
OWN_ATTACK_VOICE = {'hit-hop-air': 0}


def expected_plays(slot, base):
    plays = []
    if base in OWN_ATTACK_VOICE:
        plays.append(ATTACK_VOICES[slot][OWN_ATTACK_VOICE[base]])
    plays.append(HIT_VOICES[slot][HIT_VOICE_KIND[base]])
    return plays


@pytest.mark.parametrize('slot', [0x30, 0x31, 0x32], ids=['guile', 'dhalsim', 'chun-li'])
def test_each_hit_reaction_speaks_its_route_f_voice_over_untouched_stock_audio(slot):
    if not (configured := os.getenv('KOF_ROUTE_F_TRIO_CANDIDATE')):
        pytest.skip('set KOF_ROUTE_F_TRIO_CANDIDATE to a private voiced build')
    candidate = Path(configured).resolve(strict=True)
    assert candidate.is_relative_to((ROOT / 'private').resolve())

    cases = {base: hit_reaction_inputs(base, 'P1', FIGHTERS[slot]) for base in HIT_REACTION_SPECS}
    with TemporaryDirectory(prefix='trio-hit-audio-', dir=candidate) as temporary:
        temp = Path(temporary)
        silent_roms = link_roms_without_route_f(candidate / 'roms', temp / 'silent-roms')

        def run(job):
            base, label, roms = job
            return play_attack_inputs(candidate, roms, slot, cases[base], temp / f'{base}-{label}')

        jobs = [(base, label, roms) for base in cases
                for label, roms in (('silent', silent_roms), ('mixed', candidate / 'roms'))]
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = dict(zip(((base, label) for base, label, _ in jobs), pool.map(run, jobs)))

        for base, (states, *_) in HIT_REACTION_SPECS.items():
            silent_trace, silent_writes, silent_events, _, end = results[(base, 'silent')]
            trace, writes, events, windows, _ = results[(base, 'mixed')]
            assert not silent_events, base
            assert trace == silent_trace, base
            # Route F mixes natively: every YM2610 write lands on the same clock as without the pack.
            assert [(w.clock, w.port, w.register, w.value) for w in writes] == [
                (w.clock, w.port, w.register, w.value) for w in silent_writes], base

            frames = [row.tick for row in trace if row.state in states]
            assert frames, f'{base}: no reaction state in {sorted(states)} ever ran'
            plays = [event for event in events if event[4] == 'play']
            assert [int(event[1]) for event in plays] == expected_plays(slot, base), base
            assert all(event[2] == 'p1' and event[3] == 'voice' for event in events), base
            hit_play = plays[-1]
            voice_frame = int(hit_play[0])
            assert frames[0] <= voice_frame <= frames[0] + 2, f'{base}: voice at {voice_frame}, state from {frames[0]}'
            if len(plays) > 1:
                cut = next(event for event in events if event[1] == plays[0][1] and event[4] == 'cut')
                assert int(cut[0]) <= voice_frame, f'{base}: the attack voice outlived the hit voice start'

            for play in plays:
                finish = next((int(event[0]) for event in events
                               if event[1] == play[1] and event[4] in ('end', 'cut') and int(event[0]) >= int(play[0])),
                              end - 1)
                windows.append((int(play[0]), finish))
            assert_centered_voice_windows(temp / f'{base}-silent/mix.wav', temp / f'{base}-mixed/mix.wav',
                                          merged(windows), total_frames=end, allow_clamp=True)
