import shutil
import sys
from tempfile import mkdtemp

import pytest

from match import idle_proof
from match.idle_proof import SIDES, FIRST_LIVE_FRAME
from match.run import ROOT

STANDBY = 0x00C20383
LEAP, LAND = 0x00000063, 0x00000064
TURN = idle_proof.STAND_TURN
TAG_OUT = [(0x00390060, 0x04)] * 6 + [(0x00390062, 0x05)] * 3


def idle_cycle(poses=(0x10, 0x11, 0x12), hold=4, cycles=3):
    return [(0, pose) for _ in range(cycles) for pose in poses for _ in range(hold)]


def entry(turn=0):
    return [(LEAP, 0x01)] * 6 + [(LAND, 0x02)] * 4 + [(TURN, 0x03)] * turn


def build(side, segments, tail=0):
    """Synthetic probe frames for one side from a list of (fighter, [(action, pose), ...])."""
    states, frame = {}, FIRST_LIVE_FRAME
    for fighter, actions in segments:
        active = side.objects[side.team.index(fighter)]
        for action, pose in actions:
            objects = [(side.team[i], STANDBY, 0) for i in range(3)]
            objects[side.team.index(fighter)] = (fighter, action, pose)
            states[frame] = (True, active, tuple(objects))
            frame += 1
    return states, frame - 1


def geometry(side, states, facing, own_x=100, opponent_x=300):
    other = SIDES["P2" if side.name == "P1" else "P1"]
    frames = {}
    for frame, (live, active, _) in states.items():
        objects = {obj: (opponent_x, 0) for obj in other.objects}
        objects.update({obj: (own_x, 0) for obj in side.objects})
        objects[active] = (own_x, facing)
        frames[frame] = (live, {side.name: active, other.name: other.objects[0]}, objects)
    return frames


def good_segments(side, **kwargs):
    """Each fighter enters, idles, then leaves by tag-out while still the active pointer; the last stays."""
    order = side.order()
    return [(fighter, entry(turn=kwargs.get("turn", 0)) + idle_cycle() + (TAG_OUT if index < len(order) - 1 else []))
            for index, fighter in enumerate(order)]


def analyse(side, segments, facing=0x02, **kwargs):
    states, last = build(side, segments)
    return idle_proof.analyse_side(side, states, geometry(side, states, facing, **kwargs), last)


@pytest.mark.parametrize("name", ["P1", "P2"])
def test_every_incoming_fighter_settles_into_a_repeating_idle(name):
    side = SIDES[name]
    segments, failures = analyse(side, good_segments(side, turn=10))
    assert failures == []
    assert [segment.fighter for segment in segments] == list(side.order())
    assert all(segment.return_ticks == 20 and segment.period == 12 for segment in segments)
    assert all(segment.turn_ticks == 10 for segment in segments)


def test_a_turn_that_lasts_until_the_next_input_fails():
    side = SIDES["P1"]
    stalled = good_segments(side)
    stalled[2] = (0x32, entry() + [(TURN, 0x03)] * 500 + TAG_OUT)
    _, failures = analyse(side, stalled)
    assert len(failures) == 1
    assert "switch 2" in failures[0] and "$036" in failures[0] and "500 ticks" in failures[0]


def test_a_fighter_that_keeps_turning_back_and_forth_fails():
    side = SIDES["P2"]
    flapping = good_segments(side)
    flapping[1] = (0x30, entry() + ([(TURN, 0x03)] * 10 + [(0, 0x10)] * 2) * 3 + idle_cycle() + TAG_OUT)
    _, failures = analyse(side, flapping)
    assert any("turn action ran" in message and "[10, 10, 10]" in message for message in failures)


def test_an_idle_that_never_repeats_fails():
    side = SIDES["P1"]
    broken = good_segments(side)
    broken[1] = (0x31, entry() + [(0, 0x20 + tick // 4) for tick in range(40)] + TAG_OUT)
    _, failures = analyse(side, broken)
    assert len(failures) == 1 and "does not repeat" in failures[0]


def test_a_late_return_to_idle_fails_with_the_timing():
    side = SIDES["P1"]
    slow = good_segments(side)
    slow[3] = (0x30, [(LAND, 0x02)] * 70 + idle_cycle())
    segments, failures = analyse(side, slow)
    assert segments[3].return_ticks == 70
    assert len(failures) == 1 and "after 70 ticks" in failures[0]


def test_the_wrong_incoming_fighter_fails():
    side = SIDES["P1"]
    swapped = good_segments(side)
    swapped[1] = (0x32, swapped[1][1])
    _, failures = analyse(side, swapped)
    assert any("expected fighter $31" in message for message in failures)


def test_a_fighter_facing_away_from_the_opponent_fails():
    side = SIDES["P1"]
    _, failures = analyse(side, good_segments(side), facing=0x00)
    assert len(failures) == 4 and all("faces away" in message for message in failures)
    _, failures = analyse(side, good_segments(side), facing=0x00, own_x=500, opponent_x=300)
    assert failures == []


def test_a_missing_switch_is_reported():
    side = SIDES["P2"]
    _, failures = analyse(side, good_segments(side)[:3])
    assert failures == ["P2: expected 4 active stretches, saw 3"]


def test_idle_period_is_the_smallest_repeat_over_the_whole_run():
    assert idle_proof.idle_period([1, 2, 3] * 2) == 3
    assert idle_proof.idle_period([4, 4, 5, 5, 5] * 3) == 5
    assert idle_proof.idle_period([1, 2, 3, 1, 2]) is None
    assert idle_proof.idle_period([1, 2, 3, 4, 5, 6, 7]) is None


def test_unilateral_script_keeps_one_players_switch_inputs_only():
    script = "3800 a+p2a\n5350 b+c+p2b+p2c\n6000 c+d+p2c+p2d\n"
    assert idle_proof.unilateral_script(script, "P1") == "3800 a+p2a\n5350 b+c\n6000 c+d\n"
    assert idle_proof.unilateral_script(script, "P2") == "3800 a+p2a\n5350 p2b+p2c\n6000 p2c+p2d\n"


def test_recorded_run_switches_three_times_for_both_players():
    text = idle_proof.SWITCH_SCRIPT.read_text(encoding="utf-8")
    switches = [line for line in text.splitlines() if line[:1].isdigit() and int(line.split()[0]) >= 5350]
    assert len(switches) == 3
    assert all("p2" in line and "+" in line for line in switches)


PLAYER = ROOT / "private/work/special-ops-trio/cand-intro/build/KOF 2003.exe"
PRIVATE_INPUTS = (PLAYER, ROOT / "private/work/special-ops-trio/cand-selection/roms",
                  ROOT / "private/work/decryption-mame/results/svc-program-mame/maincpu.bin")


@pytest.mark.skipif(not all(path.exists() for path in PRIVATE_INPUTS),
                    reason="needs the private trio candidate inputs and a probe-enabled native player")
def test_native_replays_return_every_incoming_fighter_to_a_repeating_idle():
    sys.path.insert(0, str(ROOT / "tools/kof2003/import_slot"))
    import trio_candidate

    work = ROOT / "private/work/special-ops-idle-stance"
    work.mkdir(parents=True, exist_ok=True)
    scratch = mkdtemp(prefix="proof-", dir=work)
    try:
        from pathlib import Path
        scratch = Path(scratch)
        first = trio_candidate.prepare(scratch / "roms-a")
        second = trio_candidate.prepare(scratch / "roms-b")
        assert first == second, "preparing the candidate twice must give identical ROM hashes"
        segments, failures = idle_proof.prove(PLAYER, scratch / "roms-a", scratch / "replays")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    assert failures == [], idle_proof.report(segments, failures)
    assert {key: len(found) for key, found in segments.items()} == {
        ("simultaneous", "P1"): 4, ("simultaneous", "P2"): 4,
        ("p1-alone", "P1"): 4, ("p2-alone", "P2"): 4}
