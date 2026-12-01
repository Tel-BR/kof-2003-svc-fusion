"""Normal-menu replay proof for the trio's Route F voices and stock audio."""

import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave

import pytest

from match import ym_trace
from match.intro_proof import Frame, INTRO_STATE_ACTION, PROBES, match_frames
from match.probe_log import read_log
from match.run import ROOT, run_native

FRAMES = 5500
SAMPLES_PER_FRAME = 264 * 768 / 216
P2_OBJECT = 0x101B00  # Active opponent object in these three normal-menu replays.
P2_PROBES = '0x107d3c:4,0x101b1e:2,0x101b20:4'
# Durations before the triggering display step, from the donor entrance scripts.
VOICES = {0x30: (1, 7, 29), 0x31: (2, 5, 71), 0x32: (3, 20, 31)}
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


def assert_centered_voice(before, after, first_frame, last_frame):
    # 264 x 768 master clocks per video frame and 216 per output sample.
    start = int(first_frame * SAMPLES_PER_FRAME)
    end = int((last_frame + 1) * SAMPLES_PER_FRAME)
    with wave.open(str(before)) as stock, wave.open(str(after)) as mixed:
        expected_length = int(FRAMES * SAMPLES_PER_FRAME)
        for rendered in (stock, mixed):
            assert (rendered.getnchannels(), rendered.getsampwidth(), rendered.getframerate()) == (2, 2, 55555)
            # The last output sample sits across the fractional frame boundary.
            assert rendered.getnframes() in (expected_length, expected_length + 1)
        assert stock.readframes(start) == mixed.readframes(start)
        quiet = struct.iter_unpack('<hh', stock.readframes(end - start))
        voiced = struct.iter_unpack('<hh', mixed.readframes(end - start))
        peak = 0
        for (base_l, base_r), (mix_l, mix_r) in zip(quiet, voiced, strict=True):
            delta = mix_l - base_l
            assert delta == mix_r - base_r
            if delta:
                assert -32768 < mix_l < 32767 and -32768 < mix_r < 32767
                assert abs(delta) <= 32768
                peak = max(peak, abs(delta))
        assert peak > 100, 'the Route F contribution was silent or negligible'
        tail = min(stock.getnframes(), mixed.getnframes()) - end
        assert stock.readframes(tail) == mixed.readframes(tail)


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
        clean, mixed = (Path(temporary) / label for label in ('control', 'mixed'))
        control_rows, before, control_events = play_replay(candidate, control / 'roms', slot, clean)
        rows, after, events = play_replay(candidate, candidate / 'roms', slot, mixed)
        assert not control_events
        assert rows == control_rows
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
        assert after == before  # Includes register changes and stock channel interruptions.
        assert_centered_voice(clean / 'mix.wav', mixed / 'mix.wav', min(starts), max(ends))
