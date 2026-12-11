"""Replay proof for the imported specials' own voice and effect (specials ticket 01).

One move at a time, against two controls: the same build without the Route F pack (silent twin:
identical gameplay and identical YM2610 writes, so only the native mix differs) and the `--unvoiced`
build, whose scripts request nothing.
"""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from match.run import ROOT
from match.tests.test_route_f_normals_runtime import merged, play_attack_inputs
from match.tests.test_route_f_trio_runtime import assert_centered_voice_windows, link_roms_without_route_f

# (Route F sample_id, category) of each cue, in the order the move requests them, and the state frame.
SONIC_BOOM_CUES = (((31, 'voice'), 0), ((32, 'sfx'), 10))
SOMERSAULT_CUES = (((33, 'voice'), 0), ((34, 'sfx'), 1))
SPIN_SOBAT_CUES = (((35, 'sfx'), 0),)
STATES = {'a': 0x080, 'c': 0x081}
SOMERSAULT_STATES = {'b': 0x082, 'd': 0x083}
CHARGE = ((48, 'down+left'), (1, 'right'))
DOWN_CHARGE = ((48, 'down'), (1, 'up'))
TOLERANCE = 2


def _assert_move_cues(inputs, expected_state, expected_cues):
    configured, control = os.getenv('KOF_ROUTE_F_TRIO_CANDIDATE'), os.getenv('KOF_ROUTE_F_TRIO_CONTROL')
    if not configured or not control:
        pytest.skip('set KOF_ROUTE_F_TRIO_CANDIDATE and KOF_ROUTE_F_TRIO_CONTROL to private builds')
    candidate, unvoiced = (Path(path).resolve(strict=True) for path in (configured, control))
    assert all(path.is_relative_to((ROOT / 'private').resolve()) for path in (candidate, unvoiced))

    with TemporaryDirectory(prefix='special-audio-', dir=candidate) as temporary:
        temp = Path(temporary)
        silent_roms = link_roms_without_route_f(candidate / 'roms', temp / 'silent-roms')
        silent_trace, silent_writes, silent_events, _, _ = play_attack_inputs(
            candidate, silent_roms, 0x30, inputs, temp / 'silent')
        trace, writes, events, windows, end = play_attack_inputs(
            candidate, candidate / 'roms', 0x30, inputs, temp / 'mixed')
        _, _, control_events, _, _ = play_attack_inputs(
            candidate, unvoiced / 'roms', 0x30, inputs, temp / 'control')

        assert not silent_events and not control_events
        assert trace == silent_trace
        assert [(w.clock, w.port, w.register, w.value) for w in writes] == [
            (w.clock, w.port, w.register, w.value) for w in silent_writes]
        frames = [row.tick for row in trace if row.state == expected_state]
        assert frames, f'state ${expected_state:03X} never ran'
        plays = [event for event in events if event[4] == 'play']
        assert [(int(event[1]), event[3]) for event in plays] == [cue for cue, _ in expected_cues]
        assert all(event[2] == 'p1' for event in events)
        for event, (_, offset) in zip(plays, expected_cues):
            assert abs(int(event[0]) - (frames[0] + offset)) <= TOLERANCE, (event, frames[0])
            finish = next((int(e[0]) for e in events
                           if e[1] == event[1] and e[4] in ('end', 'cut') and int(e[0]) >= int(event[0])), end - 1)
            windows.append((int(event[0]), finish))
        assert_centered_voice_windows(temp / 'silent/mix.wav', temp / 'mixed/mix.wav', merged(windows),
                                      total_frames=end, allow_clamp=True)


@pytest.mark.parametrize('button', ['a', 'c'])
def test_the_sonic_boom_voice_and_effect_play_over_untouched_stock_audio(button):
    _assert_move_cues((*CHARGE, (2, f'right+{button}')), STATES[button], SONIC_BOOM_CUES)


@pytest.mark.parametrize('button', ['b', 'd'])
def test_the_somersault_kick_voice_and_effect_play_over_untouched_stock_audio(button):
    _assert_move_cues((*DOWN_CHARGE, (2, f'up+{button}')), SOMERSAULT_STATES[button], SOMERSAULT_CUES)


@pytest.mark.parametrize('button,state', [('c', 0x078), ('d', 0x079)])
def test_spin_back_knuckle_and_rolling_sobat_forward_effect_plays_over_untouched_stock_audio(button, state):
    _assert_move_cues(((2, 'right'), (2, f'right+{button}')), state, SPIN_SOBAT_CUES)
