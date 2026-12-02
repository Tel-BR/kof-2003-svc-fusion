"""Turn a native-replay probe of one side's leader object into an `idle_replay` capture.

The probe reads, every frame, the live flag, the side's active-object pointer and, for each object
the side's leader can occupy, these fields (all measured on the approved trio candidate):

    +$0F facing byte ($02 = faces right)        +$48 step counter (low byte = step index)
    +$1E fighter id                             +$64 pose the engine draws
    +$20 state/action ($00000000 = Standing Idle)  +$6C palette word
    +$28 height above the floor (signed)

Step index and drawn pose are two independent reports of the same moment: the step index says where
the engine is in the declared script, the drawn pose says what it puts on screen. Poses repeat inside
a cycle (Guile shows four images twice), so only the step index tells a 40-tick loop from a 20-tick one.
The palette word is the engine's own selector; it does not prove the colours match SVC.
Sound commands per tick come from the declared step script, not from the sound queue.

Probe logs hold game memory: keep them under private/.
"""
from dataclasses import dataclass

from match import idle_replay
from match.probe_log import read_log

LIVE_FLAG = 0x107D60
OBJECT_FIELDS = (("facing", 0x0F, 1), ("fighter", 0x1E, 2), ("action", 0x20, 4), ("feet", 0x28, 2),
                 ("step", 0x48, 4), ("pose", 0x64, 2), ("palette", 0x6C, 2))


@dataclass(frozen=True)
class Side:
    name: str
    pointer: int
    objects: tuple       # every object the side's leader can occupy
    facing: str          # which way the leader faces at round start


# P1's leader is always the first team slot. P2's leader sits in the second slot at round start in
# the trio replays; the first-slot object is probed as well so a different team order is not missed.
SIDES = {
    "P1": Side("P1", 0x107D1C, (0x101080,), "right"),
    "P2": Side("P2", 0x107D3C, (0x101980, 0x101B00), "left"),
}


def columns(side):
    """Probe columns in log order as (object address or None, field name, size)."""
    layout = [(None, "live", 1), (None, "active", 4)]
    for obj in side.objects:
        layout += [(obj, name, size) for name, _, size in OBJECT_FIELDS]
    return layout


def probe_spec(side):
    addresses = [(LIVE_FLAG, 1), (side.pointer, 4)]
    for obj in side.objects:
        addresses += [(obj + offset, size) for _, offset, size in OBJECT_FIELDS]
    return ",".join(f"0x{address:x}:{size}" for address, size in addresses)


def parse_frames(text, side):
    """frame -> (live, active object, {object: {field: value}})."""
    layout = columns(side)
    frames = {}
    for frame, row in read_log(text, len(layout)).items():
        values = [int(value, 16) for value in row]
        objects = {obj: {} for obj in side.objects}
        for (obj, name, _), value in zip(layout, values):
            if obj is not None:
                objects[obj][name] = value
        frames[frame] = (bool(values[0]), values[1], objects)
    return frames


def first_idle_frame(frames, side, fighter):
    """First live frame the leader stands in Standing Idle (state and action zero) as `fighter`."""
    for frame, (live, active, objects) in sorted(frames.items()):
        if live and active in objects and objects[active]["fighter"] == fighter \
                and objects[active]["action"] == 0:
            return frame
    raise ValueError(f"{side.name} fighter ${fighter:02X} never reaches Standing Idle")


def _signed(word):
    return word - 0x10000 if word & 0x8000 else word


def reference_for(cycle, palette, facing):
    """An `idle_replay` reference: one pose label per script step, floor distance 0."""
    return {"palette": palette, "facing": facing,
            "cycle": [{"pose": f"step{index}", "ticks": step.ticks, "feet_from_floor": 0}
                      for index, step in enumerate(cycle)]}


def build_capture(frames, side, cycle, anchor, ticks):
    """One capture row per frame from `anchor` for `ticks` frames (fewer if the log ends first)."""
    capture = []
    for frame in range(anchor, anchor + ticks):
        if frame not in frames:
            break
        _, active, objects = frames[frame]
        if active not in objects:
            capture.append({"tick": frame, "pose": "inactive", "displayed_pose": "inactive",
                            "palette": "", "facing": "", "feet_from_floor": 0,
                            "fighter_sound_commands": 0})
            continue
        state = objects[active]
        step = state["step"] & 0xFF
        in_script = step < len(cycle)
        pose = f"action-{state['action']:03x}" if state["action"] else f"step{step}"
        drawn_ok = in_script and state["pose"] == cycle[step].frame & 0x3FF
        capture.append({
            "tick": frame, "pose": pose,
            "displayed_pose": pose if drawn_ok else f"drawn-pose-{state['pose']}",
            "palette": f"{state['palette']:04x}",
            "facing": "right" if state["facing"] & 0x02 else "left",
            "feet_from_floor": _signed(state["feet"]),
            "fighter_sound_commands": int(in_script and cycle[step].sound is not None),
        })
    return capture


def verify_side(text, side, fighter, cycle, palette):
    """Check two idle cycles and the restart; return (anchor tick, period) or raise ValueError."""
    frames = parse_frames(text, side)
    anchor = first_idle_frame(frames, side, fighter)
    _, active, objects = frames[anchor]
    first_step = objects[active]["step"] & 0xFF
    if first_step:
        raise ValueError(f"anchor tick {anchor}: the engine is at step {first_step}, not step 0")
    period = sum(entry.ticks for entry in cycle)
    reference = reference_for(cycle, palette, side.facing)
    capture = build_capture(frames, side, cycle, anchor, 2 * period + 1)
    return anchor, idle_replay.verify_replay(reference, capture, anchor)
