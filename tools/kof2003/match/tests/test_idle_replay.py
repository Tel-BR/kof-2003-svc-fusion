import json

import pytest

from match.idle_replay import main


@pytest.fixture
def replay_files(tmp_path):
    reference = tmp_path / "reference.json"
    reference.write_text(json.dumps({
        "cycle": [{"pose": "low", "ticks": 2, "feet_from_floor": 0},
                  {"pose": "high", "ticks": 1, "feet_from_floor": 1}],
        "palette": "teal",
        "facing": "right",
    }), encoding="utf-8")
    frames = [
        {"tick": 40 + index, "pose": pose, "displayed_pose": pose,
         "palette": "teal", "facing": "right", "feet_from_floor": feet,
         "fighter_sound_commands": 0}
        for index, (pose, feet) in enumerate([
            ("low", 0), ("low", 0), ("high", 1), ("low", 0),
            ("low", 0), ("high", 1), ("low", 0),
        ])
    ]
    return reference, tmp_path / "capture.json", frames


def test_replay_rejects_a_cycle_that_repeats_before_its_last_pose(replay_files, capsys):
    reference, capture, frames = replay_files
    for frame in frames:
        frame.update(pose="low", displayed_pose="low", feet_from_floor=0)
    capture.write_text(json.dumps(frames), encoding="utf-8")

    assert main([str(reference), str(capture), "--anchor", "40"]) == 1
    assert "tick 42: expected pose 'high', saw 'low'" in capsys.readouterr().err


def test_replay_accepts_unequal_holds_and_confirms_the_second_restart(replay_files, capsys):
    reference, capture, frames = replay_files
    capture.write_text(json.dumps([{"tick": 39}, *frames, {"tick": 47}]), encoding="utf-8")

    assert main([str(reference), str(capture), "--anchor", "40"]) == 0
    assert "two 3-tick idle cycles and restart at tick 46" in capsys.readouterr().out


@pytest.mark.parametrize(("field", "value", "diagnostic"), [
    ("displayed_pose", "high", "displayed pose 'high' disagrees with telemetry"),
    ("palette", "orange", "expected palette"),
    ("facing", "left", "expected facing"),
    ("feet_from_floor", 5, "expected feet_from_floor"),
    ("fighter_sound_commands", 1, "expected fighter_sound_commands"),
])
def test_replay_rejects_frame_and_telemetry_regressions(replay_files, capsys, field, value, diagnostic):
    reference, capture, frames = replay_files
    frames[0][field] = value
    capture.write_text(json.dumps(frames), encoding="utf-8")

    assert main([str(reference), str(capture), "--anchor", "40"]) == 1
    assert f"tick 40: {diagnostic}" in capsys.readouterr().err


def test_replay_requires_the_tick_that_restarts_after_two_cycles(replay_files, capsys):
    reference, capture, frames = replay_files
    capture.write_text(json.dumps(frames[:-1]), encoding="utf-8")

    assert main([str(reference), str(capture), "--anchor", "40"]) == 1
    assert "capture ends before required tick 46" in capsys.readouterr().err
