"""The native battery runs every trio fighter on both sides and reports each check on its own."""
from pathlib import Path

import pytest

from match import idle_native, idle_native_replay
from match.tests.test_idle_native import CHUNLI, DHALSIM, GUILE, RELEASE, plan, rows

CYCLES = {0x30: GUILE, 0x31: DHALSIM, 0x32: CHUNLI}
EXPECTED_PALETTE = {0x30: 0x70, 0x31: 0x72, 0x32: 0x70}


def fake_player(broken=()):
    calls = []

    def run(script, frames, shots, out, *, player, rom_path, verify, runner, environment):
        replay = int(script.stem[-2:], 16)
        side = idle_native.SIDES[out.name[-2:]]
        fighter = idle_native_replay.REPLAYS[replay][0 if side.name == "P1" else 1]
        cycle = CYCLES[fighter]
        steps = plan(cycle)
        if (replay, side.name) in broken:
            steps = steps[:20] + [0] * (len(steps) - 20)  # the loop stops advancing
        out.mkdir(parents=True)
        Path(environment["KOF_NATIVE_PROBE_LOG"]).write_text(
            rows(side, fighter, cycle, steps, palette=EXPECTED_PALETTE[fighter]), encoding="ascii")
        calls.append((script.name, side.name, environment["KOF_NATIVE_PROBE"], frames))
    return run, calls


def test_the_battery_replays_each_normal_round_start_and_checks_both_sides(tmp_path):
    run, calls = fake_player()
    results = idle_native_replay.run_battery(tmp_path / "candidate", tmp_path / "out", {
        0x30: GUILE, 0x31: DHALSIM, 0x32: CHUNLI}, run=run, workers=1)

    assert sorted((script, side) for script, side, *_ in calls) == [
        ("round-intro-30.txt", "P1"), ("round-intro-30.txt", "P2"),
        ("round-intro-31.txt", "P1"), ("round-intro-31.txt", "P2"),
        ("round-intro-32.txt", "P1"), ("round-intro-32.txt", "P2")]
    assert all(frames == idle_native_replay.FRAMES for *_, frames in calls)
    # P1 Guile / P2 Chun-Li, Dhalsim on both sides, P1 Chun-Li / P2 Guile: every fighter on both sides.
    assert {key: value[:2] for key, value in results.items()} == {
        (0x30, "P1"): ("ok", 0x30), (0x30, "P2"): ("ok", 0x32),
        (0x31, "P1"): ("ok", 0x31), (0x31, "P2"): ("ok", 0x31),
        (0x32, "P1"): ("ok", 0x32), (0x32, "P2"): ("ok", 0x30)}


def test_a_broken_side_is_reported_without_hiding_the_others(tmp_path):
    run, _ = fake_player(broken={(0x30, "P2")})
    results = idle_native_replay.run_battery(tmp_path / "candidate", tmp_path / "out", CYCLES, run=run, workers=1)

    failures = {key: value for key, value in results.items() if value[0] != "ok"}
    assert list(failures) == [(0x30, "P2")]
    assert failures[(0x30, "P2")][2].startswith(f"tick {RELEASE + 20}: expected pose 'step5', saw 'step0'")


def test_probe_output_outside_private_is_refused(tmp_path):
    # Probe logs hold game memory, so the battery never writes them anywhere but under private/.
    with pytest.raises(SystemExit):
        idle_native_replay.main([str(tmp_path / "candidate"), str(tmp_path / "out")])
