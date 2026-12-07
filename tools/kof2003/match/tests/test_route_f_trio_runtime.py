"""Normal-menu replay proof for the trio's Route F voices and stock audio."""

import os
from pathlib import Path
from shutil import copyfile
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave

import pytest

from match import ym_trace
from match.intro_proof import Frame, INTRO_STATE_ACTION, PROBES, match_frames
from match.probe_log import read_log
from match.run import ROOT, run_native
from match.trio_fault_replay import (
    KO_HITS, NEXT_TEAMMATE, START, build_ko_input_script, build_team_wipe_input_script, ko_probe_spec,
    match_setup, read_ko_frames,
)

FRAMES = 5500
SAMPLES_PER_FRAME = 264 * 768 / 216
P2_OBJECT = 0x101B00  # Active opponent object in these three normal-menu replays.
P2_PROBES = '0x107d3c:4,0x101b1e:2,0x101b20:4'
# Durations before the triggering display step, from the donor entrance scripts.
VOICES = {0x30: (1, 7, 29), 0x31: (2, 5, 71), 0x32: (3, 20, 31)}
# Route F KO voice sample_id and ADPCM-A page count (verified in MAME 0.289).
KO_VOICES = {0x30: (4, 55), 0x31: (5, 63), 0x32: (6, 42)}
# Route F hit voice sample_ids ($3102 light, $3103 heavy, $3104 hard), from trio_route_f.json.
HIT_VOICES = {0x30: (14, 15, 16), 0x31: (17, 18, 19), 0x32: (20, 21, 22)}
ROUTE_B_RANGES = {(0xCDAA, 0xCDC6), (0xC060, 0xC06E), (0x4EDA, 0x4F11), (0xCAAB, 0xCAC9)}


def play_replay(candidate, roms, slot, output):
    def runner(command, stream, env):
        env = {key: value for key, value in env.items()
               if not key.startswith('KOF_REHEARSAL_') and key != 'KOF_ROUTE_F_REPLAY'}
        subprocess.run([*command, '--wav', str(output / 'mix.wav')], check=True,
                       stdout=stream, stderr=subprocess.STDOUT, env=env, timeout=180)

    run_native(candidate / f'round-intro-{slot:02x}.txt', FRAMES, [], output,
               player=candidate / 'build/KOF 2003.exe', rom_path=roms, verify=False, runner=runner,
               environment={
                   'KOF_NATIVE_PROBE': f'{PROBES},{P2_PROBES}', 'KOF_NATIVE_PROBE_FIRST': '0',
                   'KOF_NATIVE_PROBE_LOG': str(output / 'probe.tsv'),
                   'KOF_YM_TRACE': str(output / 'ym.tsv'),
                   'KOF_ROUTE_F_TRACE': str(output / 'route-f.tsv'),
               })
    columns = len(Frame._fields)
    rows = {frame: tuple(int(column, 16) for column in row)
            for frame, row in read_log((output / 'probe.tsv').read_text(), columns + 3).items()}
    writes = ym_trace.read_log((output / 'ym.tsv').read_text())
    events = [tuple(line.split('\t')) for line in (output / 'route-f.tsv').read_text().splitlines()]
    assert list(rows) == list(range(FRAMES))
    return rows, writes, events


def assert_centered_voice(before, after, first_frame, last_frame, *, total_frames=FRAMES, allow_clamp=False):
    assert_centered_voice_windows(before, after, [(first_frame, last_frame)],
                                  total_frames=total_frames, allow_clamp=allow_clamp)


def assert_centered_voice_windows(before, after, windows, *, total_frames=FRAMES, allow_clamp=False):
    """Verify stock WAV matches byte-for-byte outside windows and adds centered Route F PCM inside each."""
    # 264 x 768 master clocks per video frame and 216 per output sample.
    with wave.open(str(before)) as stock, wave.open(str(after)) as mixed:
        expected_length = int(total_frames * SAMPLES_PER_FRAME)
        for rendered in (stock, mixed):
            assert (rendered.getnchannels(), rendered.getsampwidth(), rendered.getframerate()) == (2, 2, 55555)
            # Fractional frame boundaries can vary by up to 2 samples across long replays.
            assert abs(rendered.getnframes() - expected_length) <= 2
        cursor = 0
        for first_frame, last_frame in sorted(windows):
            start = int(first_frame * SAMPLES_PER_FRAME)
            end = int((last_frame + 1) * SAMPLES_PER_FRAME)
            assert start >= cursor
            assert stock.readframes(start - cursor) == mixed.readframes(start - cursor)
            quiet = struct.iter_unpack('<hh', stock.readframes(end - start))
            voiced = struct.iter_unpack('<hh', mixed.readframes(end - start))
            peak = 0
            for (base_l, base_r), (mix_l, mix_r) in zip(quiet, voiced, strict=True):
                delta_l, delta_r = mix_l - base_l, mix_r - base_r
                clamped_l = mix_l in (-32768, 32767)
                clamped_r = mix_r in (-32768, 32767)
                if allow_clamp and (clamped_l or clamped_r):
                    # When one channel saturates against a loud stock KO impact, the unclamped
                    # channel's delta must still push the clamped channel past the rail.
                    if not clamped_r:
                        assert max(-32768, min(32767, base_l + delta_r)) == mix_l
                    elif not clamped_l:
                        assert max(-32768, min(32767, base_r + delta_l)) == mix_r
                    peak = max(peak, abs(delta_l), abs(delta_r))
                else:
                    assert delta_l == delta_r
                    if delta_l:
                        assert -32768 < mix_l < 32767 and -32768 < mix_r < 32767
                        assert abs(delta_l) <= 32768
                        peak = max(peak, abs(delta_l))
            assert peak > 100, f'the Route F contribution in frames {first_frame}..{last_frame} was silent'
            cursor = end
        tail = min(stock.getnframes(), mixed.getnframes()) - cursor
        assert stock.readframes(tail) == mixed.readframes(tail)


def link_roms_without_route_f(source_roms, destination):
    """Mirror a ROM directory without route-f.bin so 68k cycle phase stays identical."""
    destination.mkdir()
    for item in source_roms.iterdir():
        if item.name == 'route-f.bin':
            continue
        target = destination / item.name
        try:
            os.link(item, target)
        except PermissionError:
            copyfile(item, target)
    return destination


@pytest.mark.parametrize(('slot', 'opponent'), [
    (0x30, 0x32), (0x31, 0x31), (0x32, 0x30),
], ids=['guile', 'dhalsim-mirror', 'chun-li'])
def test_normal_menu_intro_plays_one_voice_per_active_side_and_preserves_stock_audio(slot, opponent):
    if not (configured := os.getenv('KOF_ROUTE_F_TRIO_CANDIDATE')):
        pytest.skip('set KOF_ROUTE_F_TRIO_CANDIDATE and KOF_ROUTE_F_TRIO_CONTROL to private builds')
    candidate = Path(configured).resolve(strict=True)
    control = Path(os.environ['KOF_ROUTE_F_TRIO_CONTROL']).resolve(strict=True)
    assert all(path.is_relative_to((ROOT / 'private').resolve()) for path in (candidate, control))

    with TemporaryDirectory(prefix='trio-audio-', dir=candidate) as temporary:
        temp = Path(temporary)
        clean, silent, mixed = (temp / label for label in ('control', 'silent', 'mixed'))
        silent_roms = link_roms_without_route_f(candidate / 'roms', temp / 'silent-roms')
        control_rows, before, control_events = play_replay(candidate, control / 'roms', slot, clean)
        silent_rows, silent_writes, silent_events = play_replay(candidate, silent_roms, slot, silent)
        rows, after, events = play_replay(candidate, candidate / 'roms', slot, mixed)
        assert not control_events and not silent_events
        assert rows == control_rows == silent_rows
        assert len(events) == 4  # One play and one natural end for each leader.

        frames = {frame: Frame(*row[:len(Frame._fields)]) for frame, row in rows.items()}
        match_frames(frames, slot)  # Ordered active leader and neutral on native release.
        intro = [frame for frame, row in frames.items()
                 if row.leads(slot) and row.state_action == INTRO_STATE_ACTION and not row.combat_released]
        starts, ends = [], []
        for owner, fighter in (('p1', slot), ('p2', opponent)):
            sample, ticks, pages = VOICES[fighter]
            own_events = [event for event in events if event[2] == owner]
            assert [event[1:] for event in own_events] == [
                (str(sample), owner, 'voice', 'play'), (str(sample), owner, 'voice', 'end'),
            ]
            start, end = (int(event[0]) for event in own_events)
            # The intro first becomes visible to the probe on the initialization frame,
            # seven video ticks before the display script begins counting down.
            assert start == intro[0] + 7 + ticks
            assert end <= intro[-1]
            assert rows[start][-3:] == (P2_OBJECT, opponent, INTRO_STATE_ACTION)
            duration = int(pages * 256 * 6 / SAMPLES_PER_FRAME)
            assert duration <= end - start <= duration + 1
            starts.append(start)
            ends.append(end)

        stock_keys = ym_trace.keyons(before)
        assert ym_trace.keyons(after) == stock_keys
        stock_cues = {(event.frame, event.start, event.end) for event in stock_keys if event.engine == 'A'}
        ready_frame = 4644 if slot == 0x31 else 4605
        assert {
            (3925, 0xEBD6, 0xEBF6),  # Selection confirmation.
            (4504, 0xA278, 0xA2FE),  # First stage-music key-on.
            (ready_frame, 0x7000, 0x7022),
            (ready_frame + 45, 0x58BD, 0x58EA),
        } <= stock_cues
        assert not ROUTE_B_RANGES.intersection((key.start, key.end) for key in stock_keys if key.engine == 'A')
        # The --unvoiced build omits voice requests from the 68k scripts, which can shift the
        # Z80 command timing within a frame. The same program isolates the Route F mix at exact clocks.
        assert [(w.frame, w.port, w.register, w.value) for w in after] == [
            (w.frame, w.port, w.register, w.value) for w in before
        ]
        assert after == silent_writes
        assert_centered_voice(silent / 'mix.wav', mixed / 'mix.wav', min(starts), max(ends))


@pytest.mark.parametrize('slot', [0x30, 0x31, 0x32], ids=['guile', 'dhalsim', 'chun-li'])
def test_ko_down_does_not_play_ko_scream_and_preserves_stock_audio(slot):
    """On DOWN (teammate alive), match stock KOF 2003: every standing C speaks the heavy hit voice, the
    lethal one included, but no KO scream plays and the stock audio stays intact."""
    if not (configured := os.getenv('KOF_ROUTE_F_TRIO_CANDIDATE')):
        pytest.skip('set KOF_ROUTE_F_TRIO_CANDIDATE and KOF_ROUTE_F_TRIO_CONTROL to private builds')
    candidate = Path(configured).resolve(strict=True)
    control = Path(os.environ['KOF_ROUTE_F_TRIO_CONTROL']).resolve(strict=True)
    assert all(path.is_relative_to((ROOT / 'private').resolve()) for path in (candidate, control))

    setup = match_setup(candidate / f'round-intro-{slot:02x}.txt', side='P1')
    script_text, end_frame = build_ko_input_script(setup, slot, 'P1', include_control_probe=False)

    def run_one(roms, output):
        script = output.with_suffix('.txt')
        script.write_text(script_text, encoding='ascii')

        def runner(command, stream, env):
            env = {key: value for key, value in env.items()
                   if not key.startswith('KOF_REHEARSAL_') and key != 'KOF_ROUTE_F_REPLAY'}
            subprocess.run([*command, '--wav', str(output / 'mix.wav')], check=True,
                           stdout=stream, stderr=subprocess.STDOUT, env=env, timeout=180)

        run_native(script, end_frame, [], output,
                   player=candidate / 'build/KOF 2003.exe', rom_path=roms, verify=False, runner=runner,
                   environment={
                       'KOF_NATIVE_PROBE': ko_probe_spec('P1'),
                       'KOF_NATIVE_PROBE_FIRST': str(START - 1),
                       'KOF_NATIVE_PROBE_LOG': str(output / 'probe.tsv'),
                       'KOF_YM_TRACE': str(output / 'ym.tsv'),
                       'KOF_ROUTE_F_TRACE': str(output / 'route-f.tsv'),
                   })
        trace = read_ko_frames((output / 'probe.tsv').read_text(encoding='ascii'), START - 1, end_frame - 1)
        writes = ym_trace.read_log((output / 'ym.tsv').read_text())
        events = [tuple(line.split('\t')) for line in (output / 'route-f.tsv').read_text().splitlines()]
        return trace, writes, events

    with TemporaryDirectory(prefix='trio-ko-audio-', dir=candidate) as temporary:
        temp = Path(temporary)
        clean, silent, mixed = (temp / label for label in ('control', 'silent', 'mixed'))
        silent_roms = link_roms_without_route_f(candidate / 'roms', temp / 'silent-roms')
        control_trace, before, control_events = run_one(control / 'roms', clean)
        silent_trace, silent_writes, silent_events = run_one(silent_roms, silent)
        trace, after, events = run_one(candidate / 'roms', mixed)
        assert not control_events and not silent_events
        assert trace == control_trace == silent_trace

        ko_row = next(row for row in trace if row.member_flags & 0x80)
        assert ko_row.def_state == 0x0DA
        ko_sample, _ = KO_VOICES[slot]
        assert not [event for event in events if event[1] == str(ko_sample)], (
            'DOWN with a living teammate must not trigger the final K.O. scream'
        )
        intro_sample = VOICES[slot][0]
        intro_events = [event for event in events if event[1] == str(intro_sample)]
        assert [event[1:] for event in intro_events] == [
            (str(intro_sample), 'p1', 'voice', 'play'), (str(intro_sample), 'p1', 'voice', 'end'),
        ]
        # Ash's standing C is a heavy hit: each of the ten hits, the lethal one included, plays $3103 once.
        hit_sample = HIT_VOICES[slot][1]
        hit_events = [event for event in events if event[1] == str(hit_sample)]
        assert [event[2:] for event in hit_events] == [('p1', 'voice', 'play'), ('p1', 'voice', 'end')] * KO_HITS
        assert len(events) == 2 + 2 * KO_HITS
        hit_windows = [(int(play[0]), int(end[0])) for play, end in zip(hit_events[::2], hit_events[1::2])]

        # Against the --unvoiced ROM control: every stock ADPCM key-on and YM2610 register
        # write matches on the exact same frame with identical port/register/value.
        stock_keys = ym_trace.keyons(before)
        assert ym_trace.keyons(after) == stock_keys
        assert [(w.frame, w.port, w.register, w.value) for w in after] == [
            (w.frame, w.port, w.register, w.value) for w in before
        ]
        assert not ROUTE_B_RANGES.intersection((key.start, key.end) for key in stock_keys if key.engine == 'A')

        # Against the same ROMs without route-f.bin: exact Z80 clocks match and the WAV is
        # byte-identical outside the intro and hit voice windows (including across the entire DOWN fall).
        assert after == silent_writes
        intro_window = (int(intro_events[0][0]), int(intro_events[1][0]))
        assert_centered_voice_windows(
            silent / 'mix.wav', mixed / 'mix.wav', [intro_window, *hit_windows],
            total_frames=end_frame, allow_clamp=True,
        )


@pytest.mark.parametrize(('lead_slot', 'last_slot'), [
    (0x31, 0x30), (0x32, 0x31), (0x30, 0x32),
], ids=['guile', 'dhalsim', 'chun-li'])
def test_final_ko_plays_one_route_f_scream_per_fighter_via_3106(lead_slot, last_slot):
    """Across a 3-KO team wipe every standing C speaks the heavy hit voice, both DOWNs stay silent on the KO
    voice and the final K.O. plays $3106 via Route F."""
    if not (configured := os.getenv('KOF_ROUTE_F_TRIO_CANDIDATE')):
        pytest.skip('set KOF_ROUTE_F_TRIO_CANDIDATE and KOF_ROUTE_F_TRIO_CONTROL to private builds')
    candidate = Path(configured).resolve(strict=True)
    assert candidate.is_relative_to((ROOT / 'private').resolve())

    script_text, end_frame = build_team_wipe_input_script(
        match_setup(candidate / f'round-intro-{lead_slot:02x}.txt', side='P1'), lead_slot)

    def run_one(roms, output):
        script = output.with_suffix('.txt')
        script.write_text(script_text, encoding='ascii')

        def runner(command, stream, env):
            env = {key: value for key, value in env.items()
                   if not key.startswith('KOF_REHEARSAL_') and key != 'KOF_ROUTE_F_REPLAY'}
            subprocess.run([*command, '--wav', str(output / 'mix.wav')], check=True,
                           stdout=stream, stderr=subprocess.STDOUT, env=env, timeout=180)

        run_native(script, end_frame, [], output,
                   player=candidate / 'build/KOF 2003.exe', rom_path=roms, verify=False, runner=runner,
                   environment={
                       'KOF_NATIVE_PROBE': '0x107D1A:1,0x1016A0:4',
                       'KOF_NATIVE_PROBE_FIRST': str(START),
                       'KOF_NATIVE_PROBE_LOG': str(output / 'probe.tsv'),
                       'KOF_YM_TRACE': str(output / 'ym.tsv'),
                       'KOF_ROUTE_F_TRACE': str(output / 'route-f.tsv'),
                   })
        rows = {frame: tuple(int(col, 16) for col in cols)
                for frame, cols in read_log((output / 'probe.tsv').read_text(encoding='ascii'), 2).items()}
        writes = ym_trace.read_log((output / 'ym.tsv').read_text())
        events = [tuple(line.split('\t')) for line in (output / 'route-f.tsv').read_text().splitlines()]
        return rows, writes, events

    with TemporaryDirectory(prefix='trio-final-ko-audio-', dir=candidate) as temporary:
        temp = Path(temporary)
        silent, mixed = temp / 'silent', temp / 'mixed'
        silent_roms = link_roms_without_route_f(candidate / 'roms', temp / 'silent-roms')
        silent_rows, silent_writes, silent_events = run_one(silent_roms, silent)
        rows, after, events = run_one(candidate / 'roms', mixed)
        assert not silent_events
        assert rows == silent_rows

        ko3_frame = next(frame for frame, (idx, state_action) in sorted(rows.items())
                         if idx == 2 and (state_action >> 16) == 0x0DA)
        intro_sample = VOICES[lead_slot][0]
        ko_sample, pages = KO_VOICES[last_slot]
        intro_events = [event for event in events if event[1] == str(intro_sample)]
        ko_events = [event for event in events if event[1] == str(ko_sample)]
        # Exactly one intro voice and one final K.O. scream (zero KO screams during KO 1 and KO 2 DOWNs),
        # between the heavy hit voices of the standing Cs. Each DOWN's lethal hit speaks too, but the final
        # K.O. scream takes the place of the last fighter's lethal hit voice, as in stock KOF 2003.
        order = [lead_slot, NEXT_TEAMMATE[lead_slot], NEXT_TEAMMATE[NEXT_TEAMMATE[lead_slot]]]
        assert order[-1] == last_slot
        hit_samples = [HIT_VOICES[slot][1] for slot in order]
        hit_events = [event for event in events if int(event[1]) in hit_samples]
        assert [event[1:] for event in hit_events] == [
            (str(sample), 'p1', 'voice', kind)
            for sample, hits in zip(hit_samples, (KO_HITS, KO_HITS, KO_HITS - 1))
            for _ in range(hits) for kind in ('play', 'end')
        ]
        assert len(events) == 4 + len(hit_events)
        hit_windows = [(int(play[0]), int(end[0])) for play, end in zip(hit_events[::2], hit_events[1::2])]
        assert [event[1:] for event in intro_events] == [
            (str(intro_sample), 'p1', 'voice', 'play'), (str(intro_sample), 'p1', 'voice', 'end'),
        ]
        assert [event[1:] for event in ko_events] == [
            (str(ko_sample), 'global', 'voice', 'play'), (str(ko_sample), 'global', 'voice', 'end'),
        ]
        ko_start, ko_end = (int(event[0]) for event in ko_events)
        assert ko3_frame < ko_start <= ko3_frame + 35
        duration = int(pages * 256 * 6 / SAMPLES_PER_FRAME)
        assert duration <= ko_end - ko_start <= duration + 1
        assert [(w.clock, w.port, w.register, w.value) for w in after] == [
            (w.clock, w.port, w.register, w.value) for w in silent_writes
        ]
        intro_window = (int(intro_events[0][0]), int(intro_events[1][0]))
        assert_centered_voice_windows(
            silent / 'mix.wav', mixed / 'mix.wav', [intro_window, *hit_windows, (ko_start, ko_end)],
            total_frames=end_frame, allow_clamp=True,
        )
