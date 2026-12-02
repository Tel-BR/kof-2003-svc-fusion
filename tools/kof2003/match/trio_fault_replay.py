"""Replay the Trio's reported control failures on a probe-enabled native candidate."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
from pathlib import Path
from struct import error as StructError
import subprocess
import sys
from tempfile import mkdtemp
from typing import NamedTuple

from match.idle_proof import LIVE_FLAG, SIDES
from match.input_script import parse
from match.intro_proof import clean_native_run
from match.probe_log import Probe, format_spec, read_log
from match.run import ROOT, run_native

PRIVATE = ROOT / "private"
SVC_PROGRAM = PRIVATE / "work/decryption-mame/results/svc-program-mame/maincpu.bin"
P1_OBJECTS = SIDES["P1"].objects
P1 = P1_OBJECTS[0]
START = 4720
RECOVERY = 120
# Engine state -> (KOF action, neutral SVC animation). The SVC ids were measured with
# an isolated down input on all three donors, independently of the installed KOF table.
CROUCH = {4: (0x33, 0x15), 5: (0x35, 0x17), 6: (0x34, 0x16)}
# Object and team addresses from src/kof2003_ram.h. At +$4A the live step is the low byte
# of the word, as in idle_clips.py. Pose ids occupy the low ten bits of the layer word.
PROBE = format_spec((
    Probe(LIVE_FLAG, 1), Probe(SIDES["P1"].pointer, 4), Probe(0x107D7B, 1),
    Probe(P1 + 0x1E, 2), Probe(P1 + 0x20, 4), Probe(P1 + 0x24, 4), Probe(P1 + 0x28, 4),
    Probe(P1 + 0x4B, 1), Probe(P1 + 0x64, 2), Probe(P1 + 0x0C, 4),
    Probe(P1 + 0xD4, 4), Probe(P1 + 0xD8, 4), Probe(P1 + 0xDC, 4),
    Probe(0x2FE804, 1), Probe(0x2FE91C, 2),
))


@dataclass(frozen=True)
class Fighter:
    name: str
    svc_table: int
    forward_frames: int
    back_frames: int
    opponent_approach_frames: int


FIGHTERS = {
    0x30: Fighter("Guile", svc_table=19, forward_frames=6, back_frames=7, opponent_approach_frames=19),
    0x31: Fighter("Dhalsim", svc_table=20, forward_frames=4, back_frames=4, opponent_approach_frames=20),
    0x32: Fighter("Chun-Li", svc_table=18, forward_frames=4, back_frames=5, opponent_approach_frames=18),
}


class Frame(NamedTuple):
    tick: int
    live: int
    active: int
    held: int
    fighter: int
    state_action: int
    pos_x: int
    pos_y: int
    step: int
    pose_word: int
    object_flags: int
    flags_d4: int
    flags_d8: int
    flags_dc: int
    stocks: int
    hp: int

    @property
    def state(self):
        return self.state_action >> 16

    @property
    def action(self):
        return self.state_action & 0xFFFF

    @property
    def pose(self):
        return self.pose_word & 0x3FF


@dataclass(frozen=True)
class Result:
    status: str
    detail: str


def read_frames(text, first, last):
    rows = read_log(text, len(Frame._fields) - 1)
    if len(text.splitlines()) != len(rows) or list(rows) != list(range(first, last + 1)):
        raise ValueError("incomplete or out-of-order native probe")
    return tuple(Frame(tick, *(int(field, 16) for field in cols)) for tick, cols in rows.items())


def assess(name, trace, crouch_reference=None):
    """Classify one incident from its idle baseline through the released-input window."""
    before, *frames = trace
    if name in ("forward", "back"):
        state = 1 if name == "forward" else 2
        walking = [row for row in frames if row.held and row.state == state and row.action == state]
        if len({row.pose for row in walking}) > 1 and all(row.pos_x == before.pos_x for row in walking):
            return Result("FAIL", "walk poses advance with zero horizontal displacement")
        if frames[-1].state_action:
            return Result("FAIL", "walk did not recover to Standing Idle")
        return Result("PASS", "no walk in place")
    if name == "crouch":
        crouching = [row for row in frames if row.state_action]
        for row in crouching:
            action, _ = CROUCH.get(row.state, (None, None))
            if row.action != action:
                return Result("FAIL", "down enters an action outside neutral crouch")
            if row.pose not in crouch_reference[row.state]:
                return Result("FAIL", "crouch pose differs from the neutral SVC reference")
        if list(dict.fromkeys(row.state for row in crouching)) != list(CROUCH) or frames[-1].state_action:
            return Result("FAIL", "down did not complete neutral crouch and return to Standing Idle")
        return Result("PASS", "neutral crouch poses and recovery")

    locked = bool(frames[-1].state_action)
    if name == "up":
        jumped = any(row.pos_y or row.flags_d8 & 0x04000000 for row in frames)
        if locked:
            detail = "no jump (future stage) and no recovery to Standing Idle" if not jumped else (
                "jump did not recover to Standing Idle")
            return Result("FAIL", detail)
        if not jumped:
            return Result("OBS", "no jump (future stage), control retained")
        return Result("PASS", "jump and recovery observed")
    if name == "quick-shift":
        if any(row.active not in P1_OBJECTS for row in frames):
            raise ValueError("active pointer left the P1 team during Quick Shift")
        if frames[-1].active != before.active:
            return Result("PASS", "team switched")
        if any(row.stocks < before.stocks for row in frames):
            detail = "spent stock without switching and locked" if locked else "spent stock without switching"
            return Result("FAIL", detail)
    if name == "hit" and all(row.hp >= before.hp for row in frames):
        raise ValueError("the opponent's attack caused no damage")
    if locked:
        return Result("FAIL", "fighter still out of Standing Idle at the recovery deadline")
    return Result("PASS", "fighter is back in Standing Idle")


@dataclass(frozen=True)
class Scenario:
    name: str
    # Durations and button chords relative to START. Explicit ranges allow one-frame taps.
    inputs: tuple[tuple[int, str], ...]


def scenarios(fighter):
    return (
        Scenario("forward", ((fighter.forward_frames, "right"),)),
        Scenario("back", ((fighter.back_frames, "left"),)),
        Scenario("crouch", ((11, "down"),)),
        Scenario("up", ((1, "up"),)),
        Scenario("quick-shift", ((1, "down"), (1, "down+right"), (1, "right+b+c"))),
        Scenario("roll", ((1, "a+b"),)),
        *(Scenario(f"normal-{button}", ((1, button),)) for button in "abcd"),
        Scenario("hit", ((fighter.opponent_approach_frames, "p2left"), (1, "p2c"))),
    )


def crouch_references(program):
    # The donor's pose numbers carry over to the native step script unchanged.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import_slot"))
    from svc_extract import extract_fighter, load_svc_rom

    references = {}
    try:
        rom = load_svc_rom(program)
        for slot, config in FIGHTERS.items():
            fighter = extract_fighter(rom, config.svc_table, max_anim_id=0x18)
            references[slot] = {
                state: {
                    fighter.records[step.record_index].pose_num
                    for step in fighter.animations[animation].steps if step.is_frame
                }
                for state, (_, animation) in CROUCH.items()
            }
    except (IndexError, KeyError, StructError, ValueError) as error:
        raise ValueError(f"invalid SVC program: {program}") from error
    return references


def match_setup(script):
    # Keep P1's imported leader and let P2 select the stock roster by leaving its cursor alone.
    # A human-controlled stock opponent supplies one real hit without AI or a memory write.
    events = parse(script.read_text(encoding="utf-8")).events
    if not events or max(event.end for event in events) >= START - 1:
        raise ValueError(f"{script.name} must contain only match setup inputs")
    lines = []
    for event in events:
        buttons = event.buttons - {"p2up", "p2down", "p2left", "p2right"}
        if buttons:
            lines.append(f"{event.start}-{event.end} {'+'.join(sorted(buttons))}\n")
    return "".join(lines)


def replay(fighter, scenario, setup, candidate, output, crouch_reference):
    out = output / f"{fighter:02x}-{scenario.name}"
    out.mkdir()
    script = out / "input.txt"
    tick = START
    lines = [setup]
    # P1 starts facing right. The game records directional inputs relative to facing.
    masks = dict(up=1, down=2, left=4, right=8, a=16, b=32, c=64, d=128)
    expected = []
    for count, buttons in scenario.inputs:
        lines.append(f"{tick}-{tick + count - 1} {buttons}\n")
        expected.extend([sum(masks.get(button, 0) for button in buttons.split("+"))] * count)
        tick += count
    script.write_text("".join(lines), encoding="ascii")
    log = out / "probe.tsv"
    run_native(script, tick + RECOVERY, [], out / "native",
               player=candidate / "build" / "KOF 2003.exe", rom_path=candidate / "roms",
               runner=clean_native_run, verify=False,
               environment={"KOF_NATIVE_PROBE": PROBE, "KOF_NATIVE_PROBE_LOG": str(log),
                            "KOF_NATIVE_PROBE_FIRST": str(START - 1), "KOF_ROUTE_F_REPLAY": ""})
    trace = read_frames(log.read_text(encoding="ascii"), START - 1, tick + RECOVERY - 1)
    before = trace[0]
    if before.state_action or before.held or before.pos_y or before.active != P1:
        raise ValueError("match did not start from the imported P1's Standing Idle")
    if any(not row.live or row.fighter != fighter for row in trace):
        raise ValueError("expected fighter or live round missing")
    if scenario.name != "quick-shift" and any(row.active != P1 for row in trace):
        raise ValueError("active fighter changed during the incident")
    if scenario.name == "quick-shift" and not before.stocks:
        raise ValueError("Quick Shift requires at least one initial stock")
    if [row.held for row in trace[1:1 + len(expected)]] != expected:
        raise ValueError("native input did not match the scripted frames")
    if trace[-1].held:
        raise ValueError("native input remained held after release")
    return assess(scenario.name, trace, crouch_reference)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--svc-program", type=Path, default=SVC_PROGRAM)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--scenario", choices=[s.name for s in scenarios(FIGHTERS[0x30])],
                        help="replay just this scenario for all three fighters")
    args = parser.parse_args(argv)
    candidate, output, program = (p.resolve() for p in (args.candidate, args.output, args.svc_program))
    if not all(p.is_relative_to(PRIVATE.resolve()) for p in (candidate, output, program)):
        parser.error("candidate, output and SVC program must be under private/")
    if args.workers < 1:
        parser.error("--workers must be positive")
    try:
        setup = {fighter: match_setup(candidate / f"round-intro-{fighter:02x}.txt") for fighter in FIGHTERS}
        references = crouch_references(program)
        output.mkdir(parents=True, exist_ok=True)
        run_dir = Path(mkdtemp(prefix="replay-", dir=output))
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    print(f"Replay logs: {run_dir}", flush=True)

    def run(job):
        fighter, scenario = job
        try:
            return replay(fighter, scenario, setup[fighter], candidate, run_dir, references[fighter])
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            return Result("ERROR", str(error))

    jobs = [(slot, scenario) for slot, fighter in FIGHTERS.items() for scenario in scenarios(fighter)
            if args.scenario is None or args.scenario == scenario.name]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        report = {}
        for (fighter, scenario), result in zip(jobs, pool.map(run, jobs)):
            report[f"{fighter:02x}-{scenario.name}"] = vars(result)
            print(f"{FIGHTERS[fighter].name:8} {scenario.name:12} {result.status:5} {result.detail}", flush=True)
    (run_dir / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    statuses = {item["status"] for item in report.values()}
    return 2 if "ERROR" in statuses else int("FAIL" in statuses)


if __name__ == "__main__":
    sys.exit(main())
