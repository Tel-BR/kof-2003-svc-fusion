import json

import pytest

from match.idle_replay import main


@pytest.fixture
def replay_files(tmp_path):
    anchor = 40
    reference = tmp_path / "reference.json"
    reference.write_text(json.dumps({
        "cycle": [{"pose": "low", "ticks": 2, "feet_from_floor": 0},
                  {"pose": "high", "ticks": 1, "feet_from_floor": 1}],
        "palette": "teal",
        "facing": "right",
    }), encoding="utf-8")
    frames = [
        {"tick": anchor + index, "pose": pose, "displayed_pose": pose,
         "palette": "teal", "facing": "right", "feet_from_floor": feet,
         "fighter_sound_commands": 0}
        for index, (pose, feet) in enumerate([
            ("low", 0), ("low", 0), ("high", 1), ("low", 0),
            ("low", 0), ("high", 1), ("low", 0),
        ])
    ]
    capture = tmp_path / "capture.json"

    def check(observations):
        capture.write_text(json.dumps(observations), encoding="utf-8")
        return main([str(reference), str(capture), "--anchor", str(anchor)])

    return reference, frames, check


def test_replay_rejects_a_cycle_that_repeats_before_its_last_pose(replay_files, capsys):
    _, frames, check = replay_files
    for frame in frames:
        frame.update(pose="low", displayed_pose="low", feet_from_floor=0)
    assert check(frames) == 1
    assert "tick 42: expected pose 'high', saw 'low'" in capsys.readouterr().err


def test_replay_accepts_unequal_holds_and_confirms_the_second_restart(replay_files, capsys):
    _, frames, check = replay_files

    assert check([{"tick": 39}, *frames, {"tick": 47}]) == 0
    assert "two 3-tick idle cycles and restart at tick 46" in capsys.readouterr().out


@pytest.mark.parametrize(("field", "value", "diagnostic"), [
    ("displayed_pose", "high", "displayed pose 'high' disagrees with telemetry"),
    ("palette", "orange", "expected palette"),
    ("facing", "left", "expected facing"),
    ("feet_from_floor", 5, "expected feet_from_floor"),
    ("fighter_sound_commands", 1, "expected fighter_sound_commands"),
])
def test_replay_rejects_frame_and_telemetry_regressions(replay_files, capsys, field, value, diagnostic):
    _, frames, check = replay_files
    frames[0][field] = value

    assert check(frames) == 1
    assert f"tick 40: {diagnostic}" in capsys.readouterr().err


def test_replay_requires_the_tick_that_restarts_after_two_cycles(replay_files, capsys):
    _, frames, check = replay_files

    assert check(frames[:-1]) == 1
    assert "capture ends before required tick 46" in capsys.readouterr().err


def test_a_reference_with_no_visible_restart_cannot_certify_a_loop(replay_files, capsys):
    reference, frames, check = replay_files
    profile = json.loads(reference.read_text(encoding="utf-8"))
    profile["cycle"] = [{"pose": "low", "ticks": 3, "feet_from_floor": 0}]
    reference.write_text(json.dumps(profile), encoding="utf-8")
    for frame in frames:
        frame.update(pose="low", displayed_pose="low", feet_from_floor=0)
    assert check(frames) == 1
    assert "adjacent reference steps must have distinct poses, including at restart" in capsys.readouterr().err
