"""Native-replay proof that every incoming trio fighter settles into a repeating Standing Idle.

Replays the recorded team-switch run on a private candidate, once with both players switching at
once and once per player alone, probes the fighter objects of each side, and checks every fighter
that enters the round or a switch:

- it is the expected Imported Character (the trio rotates: leader, then each teammate, then back);
- it leaves its entry and facing transition and reaches Standing Idle (state/action $000) within
  MAX_RETURN_TICKS game ticks of becoming active, and stays there until the next input;
- the idle repeats for at least two full cycles with no other action in between;
- it faces the opponent through the whole idle;
- no standing-turn action ($036/$037) lasts longer than MAX_TURN_TICKS or ends the segment, and
  the fighter turns at most once.

Probe logs hold game memory: keep every output under private/.

    py -3 -m match.idle_proof PLAYER_EXE ROM_DIR OUTPUT_DIR
"""
import argparse
import itertools
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from match.intro_proof import clean_native_run
from match.probe_log import read_log
from match.run import ROOT, run_native

SWITCH_SCRIPT = Path(__file__).resolve().parent / "scripts" / "trio-switches.txt"
FRAMES = 6900
FIRST_LIVE_FRAME = 4600
FIRST_SWITCH_FRAME = 5350
LIVE_FLAG = 0x107D60
IDLE = 0x00000000
STAND_TURN, CROUCH_TURN = 0x00000036, 0x00000037
TAG_OUT_STATE = 0x39  # the outgoing fighter leaves while its object is still the active pointer
TURN_ACTIONS = frozenset({STAND_TURN, CROUCH_TURN})
FACING_RIGHT = 0x02
MAX_PERIOD = 64
MAX_RETURN_TICKS = 60
MAX_TURN_TICKS = 30
MIN_CYCLES = 2


@dataclass(frozen=True)
class Side:
    name: str
    pointer: int
    objects: tuple
    team: tuple

    def order(self):
        """Leader at round release, then the three switches the recorded run makes."""
        return (*self.team, self.team[0])


SIDES = {
    "P1": Side("P1", 0x107D1C, (0x101080, 0x101380, 0x101680), (0x30, 0x31, 0x32)),
    "P2": Side("P2", 0x107D3C, (0x101B00, 0x101E00, 0x102100), (0x32, 0x30, 0x31)),
}
# Fighter id, state/action and pose of each of one side's objects.
STATE_FIELDS = ((0x1E, 2), (0x20, 4), (0x64, 2))
# World X and facing byte of each object, to check each fighter faces the opponent.
GEOMETRY_FIELDS = ((0x24, 2), (0x0F, 1))


@dataclass(frozen=True)
class Segment:
    side: str
    fighter: int
    active_frame: int
    idle_frame: int
    period: int
    turn_ticks: int

    @property
    def return_ticks(self):
        return self.idle_frame - self.active_frame


def state_probe(side):
    fields = [(LIVE_FLAG, 1), (side.pointer, 4)]
    fields += [(obj + offset, size) for obj in side.objects for offset, size in STATE_FIELDS]
    return fields


def geometry_probe():
    fields = [(LIVE_FLAG, 1), (SIDES["P1"].pointer, 4), (SIDES["P2"].pointer, 4)]
    fields += [(obj + offset, size) for side in SIDES.values() for obj in side.objects
               for offset, size in GEOMETRY_FIELDS]
    return fields


def probe_spec(fields):
    return ",".join(f"0x{address:x}:{size}" for address, size in fields)


def parse_state(text, side):
    """frame -> (live, active object, ((fighter, state/action, pose) per object))."""
    rows = read_log(text, len(state_probe(side)))
    frames = {}
    for frame, row in rows.items():
        values = [int(value, 16) for value in row]
        objects = tuple(tuple(values[2 + 3 * index:5 + 3 * index]) for index in range(len(side.objects)))
        frames[frame] = (bool(values[0]), values[1], objects)
    return frames


def parse_geometry(text):
    """frame -> {object address: (signed world X, facing byte)} for the live frames."""
    rows = read_log(text, len(geometry_probe()))
    frames = {}
    for frame, row in rows.items():
        values = [int(value, 16) for value in row]
        objects = {}
        for index, obj in enumerate(obj for side in SIDES.values() for obj in side.objects):
            x, facing = values[3 + 2 * index], values[4 + 2 * index]
            objects[obj] = (x - 0x10000 if x & 0x8000 else x, facing)
        frames[frame] = (bool(values[0]), {"P1": values[1], "P2": values[2]}, objects)
    return frames


def idle_period(poses):
    """Smallest period the whole pose sequence repeats with, or None if it never does twice."""
    for period in range(1, min(MAX_PERIOD, len(poses) // MIN_CYCLES) + 1):
        if all(poses[index] == poses[index + period] for index in range(len(poses) - period)):
            return period
    return None


def _segments(side, states, last_frame):
    """Contiguous stretches during which one object of `side` is the active fighter."""
    groups = []
    for frame, data in sorted(states.items()):
        live, active, _ = data
        if not FIRST_LIVE_FRAME <= frame <= last_frame or not live or active not in side.objects:
            continue
        if groups and groups[-1][-1][1] == active and groups[-1][-1][0] == frame - 1:
            groups[-1].append((frame, active))
        else:
            groups.append([(frame, active)])
    return groups


def analyse_side(side, states, geometry, last_frame=FRAMES - 1):
    """Return (segments, failures) for one side's incoming fighters."""
    failures, segments = [], []
    groups = _segments(side, states, last_frame)
    order = side.order()
    if len(groups) != len(order):
        failures.append(f"{side.name}: expected {len(order)} active stretches, saw {len(groups)}")
    for position, group in enumerate(groups):
        first_frame = group[0][0]
        obj_index = side.objects.index(group[0][1])
        fighter = states[first_frame][2][obj_index][0]
        label = f"{side.name} switch {position}" if position else f"{side.name} round start"
        label += f" (fighter ${fighter:02X}, active from tick {first_frame})"
        if position < len(order) and fighter != order[position]:
            failures.append(f"{label}: expected fighter ${order[position]:02X}")
        actions = [(frame, states[frame][2][obj_index][1], states[frame][2][obj_index][2])
                   for frame, _ in group]
        departure = next((index for index, row in enumerate(actions) if row[1] >> 16 == TAG_OUT_STATE), None)
        if departure is not None:
            actions = actions[:departure]
        run = list(itertools.takewhile(lambda row: row[1] == IDLE, reversed(actions)))[::-1]
        turns = _turn_runs(actions)
        longest_turn = max(turns, default=0)
        stalled = not run and actions[-1][1] in TURN_ACTIONS
        if not stalled and (longest_turn > MAX_TURN_TICKS or len(turns) > 1):
            failures.append(f"{label}: turn action ran {turns} ticks (limit {MAX_TURN_TICKS}, one turn)")
        if not run:
            last = actions[-1][1]
            if last in TURN_ACTIONS:
                failures.append(f"{label}: still in turn action ${last & 0xFFF:03X} at the end of the segment "
                                f"(turning for {turns[-1]} ticks)")
            else:
                failures.append(f"{label}: ends in action ${last & 0xFFF:03X}, never settles in Standing Idle")
            continue
        poses = [row[2] for row in run]
        period = idle_period(poses)
        if period is None:
            failures.append(f"{label}: Standing Idle does not repeat for {MIN_CYCLES} cycles "
                            f"({len(run)} ticks of idle)")
            continue
        segment = Segment(side.name, fighter, first_frame, run[0][0], period, longest_turn)
        segments.append(segment)
        if segment.return_ticks > MAX_RETURN_TICKS:
            failures.append(f"{label}: Standing Idle only after {segment.return_ticks} ticks "
                            f"(limit {MAX_RETURN_TICKS})")
        failures += _facing_failures(label, side, obj_index, run, geometry)
    return segments, failures


def _turn_runs(actions):
    runs = []
    for is_turn, group in itertools.groupby(actions, key=lambda row: row[1] in TURN_ACTIONS):
        if is_turn:
            runs.append(len(list(group)))
    return runs


def _facing_failures(label, side, obj_index, run, geometry):
    own = side.objects[obj_index]
    other = SIDES["P2" if side.name == "P1" else "P1"]
    for frame, _, _ in run:
        if frame not in geometry:
            continue
        _, pointers, objects = geometry[frame]
        if pointers[other.name] not in objects or own not in objects:
            continue
        own_x, facing = objects[own]
        opponent_x = objects[pointers[other.name]][0]
        if own_x == opponent_x:
            continue
        faces_right = bool(facing & FACING_RIGHT)
        if faces_right != (own_x < opponent_x):
            return [f"{label}: faces away from the opponent at tick {frame} "
                    f"(x {own_x}, opponent x {opponent_x}, facing byte ${facing:02X})"]
    return []


def unilateral_script(text, side):
    """The recorded run with the switch inputs of only `side` kept."""
    lines = []
    for line in text.splitlines():
        head, _, buttons = line.partition(" ")
        if head.isdigit() and int(head) >= FIRST_SWITCH_FRAME:
            held = [button for button in buttons.split("+") if button.startswith("p2") == (side == "P2")]
            line = f"{head} {'+'.join(held)}"
        lines.append(line)
    return "\n".join(lines) + "\n"


SCENARIOS = {
    "simultaneous": ("P1", "P2"),
    "p1-alone": ("P1",),
    "p2-alone": ("P2",),
}


def _replay(player, roms, script, fields, out):
    log = out / "probe.tsv"
    run_native(script, FRAMES, [], out, player=player, rom_path=roms, verify=False,
               runner=clean_native_run, environment={
                   "KOF_NATIVE_PROBE": probe_spec(fields), "KOF_NATIVE_PROBE_LOG": str(log),
                   "KOF_NATIVE_PROBE_FIRST": "0"})
    if not log.is_file():
        raise ValueError(f"{script.name}: missing probe log. Use a probe-enabled runtime.")
    return log.read_text()


def prove(player, roms, out, workers=3):
    """Replay every scenario into the new directory `out`; return (segments by case, failures)."""
    player, roms, out = Path(player), Path(roms), Path(out)
    private = (ROOT / "private").resolve()
    if not all(path.resolve().is_relative_to(private) for path in (player, roms, out)):
        raise ValueError("the player, ROMs and output must stay under private/")
    out.mkdir(parents=True)
    recorded = SWITCH_SCRIPT.read_text(encoding="utf-8")
    jobs = {}
    for scenario, sides in SCENARIOS.items():
        script = out / f"{scenario}.txt"
        script.write_text(recorded if scenario == "simultaneous" else unilateral_script(recorded, sides[0]),
                          encoding="utf-8")
        jobs[scenario, "geometry"] = (script, geometry_probe())
        for name in sides:
            jobs[scenario, name] = (script, state_probe(SIDES[name]))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {key: pool.submit(_replay, player, roms, script, fields,
                                    out / f"{key[0]}-{key[1].lower()}")
                   for key, (script, fields) in jobs.items()}
        logs = {key: future.result() for key, future in futures.items()}
    segments, failures = defaultdict(list), []
    for scenario, sides in SCENARIOS.items():
        geometry = parse_geometry(logs[scenario, "geometry"])
        for name in sides:
            found, bad = analyse_side(SIDES[name], parse_state(logs[scenario, name], SIDES[name]), geometry)
            segments[scenario, name] = found
            failures += [f"[{scenario}] {message}" for message in bad]
    return dict(segments), failures


def report(segments, failures):
    lines = []
    for (scenario, side), found in sorted(segments.items()):
        for segment in found:
            lines.append(f"{scenario:<13} {side} ${segment.fighter:02X}: active at tick {segment.active_frame}, "
                         f"idle after {segment.return_ticks} ticks, period {segment.period}, "
                         f"turn {segment.turn_ticks} ticks")
    lines += [f"FAIL {message}" for message in failures]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("player", type=Path, help="native player executable (probe enabled)")
    parser.add_argument("roms", type=Path, help="candidate ROM directory")
    parser.add_argument("out", type=Path, help="new output directory under private/")
    options = parser.parse_args(argv)
    segments, failures = prove(options.player, options.roms, options.out)
    print(report(segments, failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
