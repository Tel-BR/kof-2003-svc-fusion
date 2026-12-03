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
from match.trio_fault_replay import (
    START, build_ko_input_script, ko_probe_spec, match_setup, read_ko_frames,
)

FRAMES = 5500
SAMPLES_PER_FRAME = 264 * 768 / 216
P2_OBJECT = 0x101B00  # Active opponent object in these three normal-menu replays.
P2_PROBES = '0x107d3c:4,0x101b1e:2,0x101b20:4'
# Durations before the triggering display step, from the donor entrance scripts.
VOICES = {0x30: (1, 7, 29), 0x31: (2, 5, 71), 0x32: (3, 20, 31)}
# Route F KO voice sample_id and ADPCM-A page count (verified in MAME 0.289).
KO_VOICES = {0x30: (4, 55), 0x31: (5, 63), 0x32: (6, 42)}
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
            # The last output sample sits across the fractional frame boundary.
            assert rendered.getnframes() in (expected_length, expected_length + 1)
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
        os.link(item, destination / item.name)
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


@pytest.mark.parametrize('slot', [0x30, 0x31, 0x32], ids=['guile', 'dhalsim', 'chun-li'])
def test_ko_plays_one_route_f_voice_per_fighter_and_preserves_stock_audio(slot):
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
        sample, pages = KO_VOICES[slot]
        ko_events = [event for event in events if event[1] == str(sample)]
        assert [event[1:] for event in ko_events] == [
            (str(sample), 'p1', 'voice', 'play'), (str(sample), 'p1', 'voice', 'end'),
        ]
        start, end = (int(event[0]) for event in ko_events)
        assert start == ko_row.tick
        duration = int(pages * 256 * 6 / SAMPLES_PER_FRAME)
        assert duration <= end - start <= duration + 1

        # Against the --unvoiced ROM control: every stock ADPCM key-on and YM2610 register
        # write matches in port/register/value and frame (except a write flushed mid-frame on
        # `start` by kof_route_f_sync() before the video frame counter ticks to `start + 1`),
        # with no Route B ranges. The intro voice step's extra 68k cycles can nudge KOF 2003's
        # VBLANK busy-wait RNG before combat hit sparks, shifting sub-sample Z80 clocks
        # slightly without changing any stock sound or frame.
        stock_keys = ym_trace.keyons(before)
        after_keys = ym_trace.keyons(after)
        assert len(after_keys) == len(stock_keys)
        for got, expected in zip(after_keys, stock_keys, strict=True):
            assert (got.engine, got.channel, got.start, got.end) == (
                expected.engine, expected.channel, expected.start, expected.end,
            )
            assert got.frame == expected.frame or (got.frame == start and expected.frame == start + 1)
        assert len(after) == len(before)
        for got, expected in zip(after, before, strict=True):
            assert (got.port, got.register, got.value) == (expected.port, expected.register, expected.value)
            assert got.frame == expected.frame or (got.frame == start and expected.frame == start + 1)
        assert not ROUTE_B_RANGES.intersection((key.start, key.end) for key in stock_keys if key.engine == 'A')

        # Against the same ROMs without route-f.bin (identical 68k cycle phase): every YM
        # write also matches on exact Z80 clock, and the mixed WAV is byte-identical outside
        # the intro and KO voice windows while adding centered Route F PCM inside each.
        assert [(w.clock, w.port, w.register, w.value) for w in after] == [
            (w.clock, w.port, w.register, w.value) for w in silent_writes
        ]
        intro_sample = VOICES[slot][0]
        intro_events = [event for event in events if event[1] == str(intro_sample)]
        assert [event[1:] for event in intro_events] == [
            (str(intro_sample), 'p1', 'voice', 'play'), (str(intro_sample), 'p1', 'voice', 'end'),
        ]
        assert len(events) == 4
        intro_window = (int(intro_events[0][0]), int(intro_events[1][0]))
        ko_window = (start, end)
        assert_centered_voice_windows(
            silent / 'mix.wav', mixed / 'mix.wav', [intro_window, ko_window],
            total_frames=end_frame, allow_clamp=True,
        )
