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
from match.trio_fault_replay import (
    DIZZY_RECOVERY, FIGHTERS, HIT_REACTION_SPECS, KNOCKDOWN_RECOVERY, KNOCKDOWN_SPECS,
    dizzy_inputs, hit_reaction_inputs, knockdown_inputs,
)

# Which of the slot's hit voices (light, heavy, hard) each reaction speaks.
LIGHT, HEAVY, HARD = 0, 1, 2
HIT_VOICE_KIND = {
    'hit': HEAVY, 'hit-light': LIGHT, 'hit-from-air': HEAVY, 'hit-crouch': HEAVY,
    'hit-crouch-light': LIGHT, 'hit-air': HEAVY, 'hit-hop-air': HEAVY,
}
# The defender's own light attack voice, which the hit voice cuts short on its aerial A.
OWN_ATTACK_VOICE = {'hit-hop-air': 0}
# Break-fall ($0D5) Route F voices (sample_ids 23/24 for Dhalsim/Chun-Li; Guile is silent in SVC).
SAFE_FALL_VOICES = {0x30: None, 0x31: 23, 0x32: 24}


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

            for idx, event in enumerate(events):
                if event[4] != 'play':
                    continue
                finish = next((int(later[0]) for later in events[idx + 1:]
                               if later[1] == event[1] and later[4] in ('end', 'cut')),
                              end - 1)
                windows.append((int(event[0]), finish))
            assert_centered_voice_windows(temp / f'{base}-silent/mix.wav', temp / f'{base}-mixed/mix.wav',
                                          merged(windows), total_frames=end, allow_clamp=True)


@pytest.mark.parametrize('slot', [0x30, 0x31, 0x32], ids=['guile', 'dhalsim', 'chun-li'])
def test_knockdown_safefall_and_dizzy_voices_play_one_at_a_time(slot):
    if not (configured := os.getenv('KOF_ROUTE_F_TRIO_CANDIDATE')):
        pytest.skip('set KOF_ROUTE_F_TRIO_CANDIDATE to a private voiced build')
    candidate = Path(configured).resolve(strict=True)
    assert candidate.is_relative_to((ROOT / 'private').resolve())

    fighter = FIGHTERS[slot]
    cases = {
        'kd-sweep': (knockdown_inputs('kd-sweep', 'P1', fighter), KNOCKDOWN_SPECS['kd-sweep'][0],
                     [HIT_VOICES[slot][HEAVY]], KNOCKDOWN_RECOVERY),
        # Kyo's 623+C (Oniyaki) is a 2-hit move where both hits request $3006 -> $3104 (hard hit voice):
        # hit 1 in $0E8 and hit 2 launching into $10C.
        'kd-hard': (knockdown_inputs('kd-hard', 'P1', fighter), KNOCKDOWN_SPECS['kd-hard'][0],
                    [HIT_VOICES[slot][HARD], HIT_VOICES[slot][HARD]], KNOCKDOWN_RECOVERY),
        'kd-safe-fall': (knockdown_inputs('kd-safe-fall', 'P1', fighter), KNOCKDOWN_SPECS['kd-safe-fall'][0],
                         [HIT_VOICES[slot][HEAVY]] + ([SAFE_FALL_VOICES[slot]] if SAFE_FALL_VOICES[slot] else []),
                         KNOCKDOWN_RECOVERY),
        'dizzy': (dizzy_inputs('P1', fighter), frozenset({0x0D8}), None, DIZZY_RECOVERY),
    }
    with TemporaryDirectory(prefix='trio-kd-audio-', dir=candidate) as temporary:
        temp = Path(temporary)
        silent_roms = link_roms_without_route_f(candidate / 'roms', temp / 'silent-roms')

        def run(job):
            base, label, roms = job
            runs, _, _, extra_rec = cases[base]
            if extra_rec is not None:
                runs = (*runs, (extra_rec - 120, ''))
            return play_attack_inputs(candidate, roms, slot, runs, temp / f'{base}-{label}')

        jobs = [(base, label, roms) for base in cases
                for label, roms in (('silent', silent_roms), ('mixed', candidate / 'roms'))]
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = dict(zip(((base, label) for base, label, _ in jobs), pool.map(run, jobs)))

        for base, (_, states, want_ids, _) in cases.items():
            silent_trace, silent_writes, silent_events, _, end = results[(base, 'silent')]
            trace, writes, events, windows, _ = results[(base, 'mixed')]
            assert not silent_events, base
            assert trace == silent_trace, base
            assert [(w.clock, w.port, w.register, w.value) for w in writes] == [
                (w.clock, w.port, w.register, w.value) for w in silent_writes], base

            frames = [row.tick for row in trace if row.state in states]
            assert frames, f'{base}: no state in {sorted(states)} ever ran'
            plays = [event for event in events if event[4] == 'play']
            assert all(event[2] == 'p1' and event[3] == 'voice' for event in events), base
            if want_ids is not None:
                assert [int(event[1]) for event in plays] == want_ids, base
                kd_play = plays[-1] if base == 'kd-hard' else plays[0]
                assert frames[0] <= int(kd_play[0]) <= frames[0] + 2, base
                if base in ('kd-sweep', 'kd-hard'):
                    wake_frames = [row.tick for row in trace if row.state == 0x0D7]
                    assert wake_frames, f'{base}: wake-up $0D7 never ran inside the audio window'
                    assert all(int(event[0]) < wake_frames[0] for event in plays), f'{base}: unexpected voice in $0D7'
                if base == 'kd-safe-fall':
                    sf_frames = [row.tick for row in trace if row.state == 0x0D5]
                    assert sf_frames, 'kd-safe-fall: $0D5 never ran inside the audio window'
                    if SAFE_FALL_VOICES[slot] is not None:
                        assert sf_frames[0] <= int(plays[1][0]) <= sf_frames[0] + 2, base
            else:
                # Dizzy: every hit leading into $0D8 speaks heavy hit voice; $0D9 stays on stock $C08B.
                assert plays and all(int(event[1]) == HIT_VOICES[slot][HEAVY] for event in plays), base
                d9_frames = [row.tick for row in trace if row.state == 0x0D9]
                assert d9_frames, 'dizzy never entered $0D9'
                assert all(int(event[0]) < d9_frames[0] for event in plays), 'unexpected Route F play during $0D9'

            for idx, event in enumerate(events):
                if event[4] != 'play':
                    continue
                finish = next((int(later[0]) for later in events[idx + 1:]
                               if later[1] == event[1] and later[4] in ('end', 'cut')),
                              end - 1)
                windows.append((int(event[0]), finish))
            assert_centered_voice_windows(temp / f'{base}-silent/mix.wav', temp / f'{base}-mixed/mix.wav',
                                          merged(windows), total_frames=end, allow_clamp=True)
