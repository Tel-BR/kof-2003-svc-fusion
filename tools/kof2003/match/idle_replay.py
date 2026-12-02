"""Check two captured idle cycles and the next restart against a reference.

Run from tools/kof2003:
    python -m match.idle_replay REFERENCE.json CAPTURE.json --anchor TICK

The reference contains `palette`, `facing` (left or right), and a `cycle`
of ordered `{pose, ticks, feet_from_floor}` entries. Each capture row
contains `tick`, `pose`, `displayed_pose`, `palette`, `facing`,
`feet_from_floor` and `fighter_sound_commands` (a per-tick count).
Use the same pose and palette labels and floor-distance units in both files.
Adjacent reference steps need distinct pose labels, including across restart.
`pose` comes from telemetry; `displayed_pose` identifies the pose independently
observed in the frame. The anchor is the first tick of the expected opening pose.
"""

import argparse
import json
import sys
from itertools import chain, pairwise, repeat
from pathlib import Path


def verify_replay(reference, capture, anchor):
    """Return the verified period in ticks, or raise with the first mismatch."""
    cycle = reference["cycle"]
    if not isinstance(cycle, list) or not cycle:
        raise ValueError("reference cycle must contain at least one pose")
    for step in cycle:
        if not isinstance(step["pose"], str) or not step["pose"]:
            raise ValueError("reference pose labels must be non-empty strings")
        if type(step["ticks"]) is not int or step["ticks"] < 1:
            raise ValueError("reference holds must be positive integer ticks")
        if type(step["feet_from_floor"]) is not int:
            raise ValueError("reference feet_from_floor must be in integer units")
    if any(previous["pose"] == following["pose"] for previous, following in pairwise(cycle + cycle[:1])):
        raise ValueError("adjacent reference steps must have distinct poses, including at restart")
    palette = reference["palette"]
    facing = reference["facing"]
    if not isinstance(palette, str) or not palette:
        raise ValueError("reference palette label must be a non-empty string")
    if facing not in ("left", "right"):
        raise ValueError("reference facing must be left or right")

    period = sum(step["ticks"] for step in cycle)
    last_tick = anchor + 2 * period
    if not isinstance(capture, list):
        raise ValueError("capture must be a list of frame observations")
    frames = []
    for frame in capture:
        tick = frame["tick"]
        if type(tick) is not int:
            raise ValueError("capture ticks must be integers")
        if anchor <= tick <= last_tick:
            frames.append(frame)

    two_cycles = chain.from_iterable(repeat(step, step["ticks"]) for step in cycle * 2)
    expected = chain(two_cycles, cycle[:1])
    for tick, step in enumerate(expected, start=anchor):
        index = tick - anchor
        if index == len(frames):
            raise ValueError(f"capture ends before required tick {tick}")
        frame = frames[index]
        if frame["tick"] != tick:
            raise ValueError(f"expected capture tick {tick}, saw {frame['tick']}")
        pose = step["pose"]
        if frame["pose"] != pose:
            raise ValueError(f"tick {tick}: expected pose {pose!r}, saw {frame['pose']!r}")
        if frame["displayed_pose"] != frame["pose"]:
            raise ValueError(f"tick {tick}: displayed pose {frame['displayed_pose']!r} disagrees with telemetry {pose!r}")
        expected_fields = (
            ("palette", palette),
            ("facing", facing),
            ("feet_from_floor", step["feet_from_floor"]),
            ("fighter_sound_commands", 0),
        )
        for field, value in expected_fields:
            actual = frame[field]
            if type(actual) is not type(value) or actual != value:
                raise ValueError(f"tick {tick}: expected {field} {value!r}, saw {actual!r}")
    if len(frames) > 2 * period + 1:
        raise ValueError(f"unexpected extra capture row at tick {frames[2 * period + 1]['tick']}")
    return period


def main(argv=None):
    parser = argparse.ArgumentParser(description="Verify a captured idle cycle against a reference.")
    parser.add_argument("reference", type=Path)
    parser.add_argument("capture", type=Path)
    parser.add_argument("--anchor", type=int, required=True, help="first tick of the opening pose")
    options = parser.parse_args(argv)
    try:
        reference = json.loads(options.reference.read_text(encoding="utf-8"))
        capture = json.loads(options.capture.read_text(encoding="utf-8"))
        period = verify_replay(reference, capture, options.anchor)
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"FAIL {error}", file=sys.stderr)
        return 1
    print(f"Verified two {period}-tick idle cycles and restart at tick {options.anchor + 2 * period}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
