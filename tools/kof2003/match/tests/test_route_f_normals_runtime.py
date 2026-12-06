"""One-attack-at-a-time replay proof for the trio's ground normal voices and move effects.

Stock KOF 2003 owns the swing and the impact: a normal's first step still requests $7100 (A, B)
or $7101 (C, D), whose dispatcher ($018E6E) plays swing $3014 and then the fighter's row 0 or 1
of the $3100 voice tables. The trio's rows hold Route F words, so every normal speaks, as every
stock fighter does. The only donor effect is Dhalsim's stretched-limb sound on standing C and D.
"""

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import pytest

from match import ym_trace
from match.run import ROOT, run_native
from match.tests.test_route_f_trio_runtime import assert_centered_voice_windows, link_roms_without_route_f
from match.trio_fault_replay import (
    AERIAL_NORMAL_STATES, FIGHTERS, NORMAL_STATES, RECOVERY, START, SIDES, aerial_normal_inputs,
    held_mask, match_setup, normal_inputs, normal_probe_spec, read_normal_frames,
)

INTRO_VOICES = {0x30: 1, 0x31: 2, 0x32: 3}
# Route F sample_id of each slot's light (A, B) and heavy (C, D) attack voice.
ATTACK_VOICES = {0x30: (7, 8), 0x31: (9, 10), 0x32: (11, 12)}
# Dhalsim's stretch effect (SVC sound row 2636) on his stretched standing C/D and all aerial normals.
STRETCH_EFFECT = 13
STRETCH_STATES = {0x31: frozenset({0x046, 0x047, 0x049, 0x04A, *range(0x04C, 0x058)})}
KINDS = ("far", "close", "crouch")
NORMALS = [(kind, button) for kind in KINDS for button in "abcd"]
AERIALS = [(direction, button) for direction in ("n", "f", "b") for button in "abcd"]


def expected_plays_for_state(slot, button, state):
    light, heavy = ATTACK_VOICES[slot]
    plays = [(light if button in "ab" else heavy, "voice")]
    if state in STRETCH_STATES.get(slot, ()):
        plays.append((STRETCH_EFFECT, "sfx"))
    return plays


def expected_plays(slot, kind, button):
    return expected_plays_for_state(slot, button, NORMAL_STATES[(kind, button)])


def expected_aerial_plays(slot, direction, button):
    return expected_plays_for_state(slot, button, AERIAL_NORMAL_STATES[(direction, button)])


def merged(windows):
    result = []
    for first, last in sorted(windows):
        if result and first <= result[-1][1] + 1:
            result[-1] = (result[-1][0], max(result[-1][1], last))
        else:
            result.append((first, last))
    return result


def play_attack_inputs(candidate, roms, slot, inputs, output):
    """Replay one P1 attack input sequence; return its probe trace, YM writes and Route F events."""
    output.mkdir()
    tick, lines = START, [match_setup(candidate / f'round-intro-{slot:02x}.txt', side='P1')]
    expected = []
    for count, buttons in inputs:
        if buttons:
            lines.append(f'{tick}-{tick + count - 1} {buttons}\n')
        expected.extend([held_mask(buttons, 'P1')] * count)
        tick += count
    end = tick + RECOVERY
    script = output / 'input.txt'
    script.write_text(''.join(lines), encoding='ascii')

    def runner(command, stream, env):
        env = {key: value for key, value in env.items()
               if not key.startswith('KOF_REHEARSAL_') and key != 'KOF_ROUTE_F_REPLAY'}
        subprocess.run([*command, '--wav', str(output / 'mix.wav')], check=True,
                       stdout=stream, stderr=subprocess.STDOUT, env=env, timeout=180)

    run_native(script, end, [], output / 'native', player=candidate / 'build/KOF 2003.exe', rom_path=roms,
               verify=False, runner=runner, environment={
                   'KOF_NATIVE_PROBE': normal_probe_spec('P1'), 'KOF_NATIVE_PROBE_FIRST': str(START - 1),
                   'KOF_NATIVE_PROBE_LOG': str(output / 'probe.tsv'),
                   'KOF_YM_TRACE': str(output / 'ym.tsv'), 'KOF_ROUTE_F_TRACE': str(output / 'route-f.tsv'),
               })
    trace = read_normal_frames((output / 'probe.tsv').read_text(encoding='ascii'), START - 1, end - 1)
    assert [row.held for row in trace[1:1 + len(expected)]] == expected
    assert all(row.live and row.fighter == slot and row.active == SIDES['P1'].objects[0] for row in trace)
    writes = ym_trace.read_log((output / 'ym.tsv').read_text())
    events = [tuple(line.split('\t')) for line in (output / 'route-f.tsv').read_text().splitlines()]
    # The round intro's own entrance voice ends before control starts; keep the attack's events.
    intro = [event for event in events if int(event[0]) < START]
    assert [(event[1], event[4]) for event in intro] in ([], [(str(INTRO_VOICES[slot]), 'play'),
                                                             (str(INTRO_VOICES[slot]), 'end')])
    windows = [(int(intro[0][0]), int(intro[1][0]))] if intro else []
    return trace, writes, [event for event in events if int(event[0]) >= START], windows, end


def play_normal(candidate, roms, slot, kind, button, output):
    inputs = normal_inputs(kind, button, 'P1', FIGHTERS[slot].close_approach_frames)
    return play_attack_inputs(candidate, roms, slot, inputs, output)


def play_aerial_normal(candidate, roms, slot, direction, button, output):
    inputs = aerial_normal_inputs('jump', direction, button, 'P1', FIGHTERS[slot])
    return play_attack_inputs(candidate, roms, slot, inputs, output)


def _assert_each_attack_speaks_route_f(slot, prefix, cases):
    """Run silent vs mixed pairs for each (name, state, button, inputs) case and verify Route F audio."""
    if not (configured := os.getenv('KOF_ROUTE_F_TRIO_CANDIDATE')):
        pytest.skip('set KOF_ROUTE_F_TRIO_CANDIDATE to a private voiced build')
    candidate = Path(configured).resolve(strict=True)
    assert candidate.is_relative_to((ROOT / 'private').resolve())

    with TemporaryDirectory(prefix=prefix, dir=candidate) as temporary:
        temp = Path(temporary)
        silent_roms = link_roms_without_route_f(candidate / 'roms', temp / 'silent-roms')

        def run(job):
            name, inputs, label, roms = job
            return play_attack_inputs(candidate, roms, slot, inputs, temp / f'{name}-{label}')

        jobs = [(name, inputs, label, roms) for name, _, _, inputs in cases
                for label, roms in (('silent', silent_roms), ('mixed', candidate / 'roms'))]
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = dict(zip(((name, label) for name, _, label, _ in jobs), pool.map(run, jobs)))

        for name, state, button, _ in cases:
            silent_trace, silent_writes, silent_events, _, end = results[(name, 'silent')]
            trace, writes, events, windows, _ = results[(name, 'mixed')]
            assert not silent_events, name
            assert trace == silent_trace, name
            # Route F mixes natively: every YM2610 write, the $3014 swing and the stock impact
            # included, lands on the same clock as without the pack.
            assert [(w.clock, w.port, w.register, w.value) for w in writes] == [
                (w.clock, w.port, w.register, w.value) for w in silent_writes], name

            frames = [row.tick for row in trace if row.state == state]
            assert frames, f'{name}: state ${state:03X} never ran'
            plays = [event for event in events if event[4] == 'play']
            assert [(int(event[1]), event[3]) for event in plays] == expected_plays_for_state(slot, button, state), name
            assert all(event[2] == 'p1' for event in events), name
            voice_frame = int(plays[0][0])
            assert frames[0] <= voice_frame <= frames[0] + 2, f'{name}: voice at {voice_frame}, state from {frames[0]}'
            for event in plays[1:]:
                assert frames[0] < int(event[0]) <= frames[-1], f'{name}: effect outside the swing'

            for play in plays:
                finish = next((int(event[0]) for event in events
                               if event[1] == play[1] and event[4] in ('end', 'cut') and int(event[0]) >= int(play[0])),
                              end - 1)
                windows.append((int(play[0]), finish))
            assert_centered_voice_windows(temp / f'{name}-silent/mix.wav', temp / f'{name}-mixed/mix.wav',
                                          merged(windows), total_frames=end, allow_clamp=True)


@pytest.mark.parametrize('slot', [0x30, 0x31, 0x32], ids=['guile', 'dhalsim', 'chun-li'])
def test_each_normal_speaks_its_route_f_voice_over_untouched_stock_audio(slot):
    cases = [
        (f'{kind}-{button}', NORMAL_STATES[(kind, button)], button,
         normal_inputs(kind, button, 'P1', FIGHTERS[slot].close_approach_frames))
        for kind, button in NORMALS
    ]
    _assert_each_attack_speaks_route_f(slot, 'trio-normal-audio-', cases)


@pytest.mark.parametrize('slot', [0x30, 0x31, 0x32], ids=['guile', 'dhalsim', 'chun-li'])
def test_each_aerial_normal_speaks_its_route_f_voice_over_untouched_stock_audio(slot):
    cases = [
        (f'air-{direction}-{button}', AERIAL_NORMAL_STATES[(direction, button)], button,
         aerial_normal_inputs('jump', direction, button, 'P1', FIGHTERS[slot]))
        for direction, button in AERIALS
    ]
    _assert_each_attack_speaks_route_f(slot, 'trio-aerial-audio-', cases)
