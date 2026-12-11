"""Replay imported specials through the native match player (docs/specs/special-ops-specials).

The scenarios are generated from the Fighter Declaration rows (`<slug>_round.SPECIALS`, see
import_slot/specials.py): one per special, strength and side. Each one enters the move with KOF 2003's
own command reader (Ash's charge rule: 48 frames held, then the release and the button), against a
standing stock Kyo, and checks only what a player can observe:

* the fighter enters the declared special state within a few frames of the button;
* a projectile special puts a KOF 2003 projectile object in the thrower's projectile list on the
  declared spawn frame, in front of the thrower, and it travels at the declared speed;
* a projectile hit takes SVC's fraction of a life bar (SVC life 224, KOF 112) from the opponent;
* the fighter is back in Standing Idle and obeys input when the move ends.

`--stock` replays the same charge motions with stock Ash (Ventose and Nivose share the commands),
which gives the KOF 2003 reference the imported moves follow for latency, projectile list and recovery.

    py -3 -m match.specials_replay CANDIDATE OUTPUT [--fighter 0x30] [--special NAME] [--stock]
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import CalledProcessError
import sys
from tempfile import mkdtemp
from typing import NamedTuple

from match.idle_proof import LIVE_FLAG, SIDES
from match.probe_log import Probe, format_spec, read_log
from match.projectile_trace import trace_projectile
from match.run import ROOT, run_native
from match.trio_fault_replay import HELD_INPUT, KO_SIDES, match_setup

if str(Path(__file__).resolve().parents[1] / "import_slot") not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import_slot"))

import special_records  # noqa: E402
import specials  # noqa: E402

PRIVATE = ROOT / "private"
START = 4880
KYO, ASH = 0x1E, 0x00
# A stock fighter with a quarter-circle + A/C projectile (state $080/$081 spawn it): the reference for the
# quarter-circle projectiles, as Ash is for the charge ones (read from the supplied program, ticket 02).
QCF_REFERENCE = 0x06
CHARGE_FRAMES = 48           # Ash's stock charge patterns need 40 frames of back or down
AIR_WAIT = 14                # frames from the jump press to entering an aerial move (HYPOTHESIS: ticket 02 checks it)
PATTERN_STEP = 4             # frames per input of a pattern motion (VERIFIED RUNTIME in SVC; KOF's windows are wider)
RUN_BUTTON_DELAY = 16        # frames from the first tap to the button: inside the run, past its start
ENTRY_WINDOW = 6             # frames after the button for the state to commit
RECOVERY_SLACK = 40          # frames after the SVC length for the return to Standing Idle
SPAWN_TOLERANCE = 2          # frames
OFFSET_TOLERANCE_PX = 4
FIGHTER_X = {"P1": 300, "P2": 460}
LONG_MELEE_X = {"P1": 310, "P2": 450}
RUN_MELEE_X = {"P1": 280, "P2": 480}
MELEE_X = {"P1": 350, "P2": 410}
CLOSE_MELEE_X = {"P1": 365, "P2": 395}
# Each side's projectile list: four object pointers that the stock bullet allocator ($02A0A2) fills
# (-$2D4(a5) for P1, -$2B4(a5) for P2, a5 = $108000).
PROJECTILE_LISTS = {"P1": 0x107D2C, "P2": 0x107D4C}
FREE_SLOT = 0xFFFFFFFF       # the allocator looks for a negative long


def live_projectiles(frame):
    return tuple(p for p in frame.projectiles if not p & 0x80000000)
KOF_LIFE, SVC_LIFE = 112, 224
# Stock controls: Ash's records for the same charge commands, read from his command list $79872 entry
# (state numbers only; the replay checks them the same way).
STOCK_ROWS = (
    specials.Special('ventose', 'charge-back-forward', svc_action=0, svc_request=0,
                     strengths=(specials.Strength('a', 0x083, 0, 0, 0, 0),
                                specials.Strength('c', 0x084, 0, 0, 0, 0)),
                     projectile=specials.Projectile(0, 0, 0, 0), status='stock control'),
    specials.Special('nivose', 'charge-down-up', svc_action=0, svc_request=0,
                     strengths=(specials.Strength('b', 0x080, 0, 0), specials.Strength('d', 0x081, 0, 0)),
                     status='stock control'),
)


STOCK_QUARTER_CIRCLE = specials.Special(
    'stock-quarter-circle', 'quarter-circle-forward', svc_action=0, svc_request=0,
    strengths=(specials.Strength('a', 0x080, 0, 0, 0, 0), specials.Strength('c', 0x081, 0, 0, 0, 0)),
    projectile=specials.Projectile(0, 0, 0, 0), status='stock control')
STOCK_REFERENCES = (*STOCK_ROWS, STOCK_QUARTER_CIRCLE)


def stock_fighter(motion):
    """The stock fighter whose records are the control for a motion."""
    return ASH if motion in ("charge-back-forward", "charge-down-up") else QCF_REFERENCE


class Frame(NamedTuple):
    live: int
    fighter: int
    state_action: int
    x: int
    held: int
    opponent_state_action: int
    opponent_hp: int
    projectiles: tuple

    @property
    def state(self):
        return self.state_action >> 16


def declarations():
    import guile_round  # noqa: E402  (declaration modules import the build tools)
    import dhalsim_round
    return {0x30: guile_round.SPECIALS, 0x31: dhalsim_round.SPECIALS}


def probes(side):
    opponent = "P2" if side == "P1" else "P1"
    obj, other = SIDES[side].objects[0], SIDES[opponent].objects[0]
    return (Probe(LIVE_FLAG, 1), Probe(obj + 0x1E, 2), Probe(obj + 0x20, 4), Probe(obj + 0x24, 4),
            Probe(HELD_INPUT[side], 1), Probe(other + 0x20, 4), Probe(KO_SIDES[opponent].member0_addr + 0x1C, 2),
            *(Probe(PROJECTILE_LISTS[side] + 4 * slot, 4) for slot in range(4)))


def projectile_probes(address):
    return (Probe(address + 0x1E, 2), Probe(address + 0x20, 4), Probe(address + 0x24, 4), Probe(address + 0x28, 4))


def projectile_track(rows, start, *, expected_spawn=None):
    """Follow one new allocation from the thrower within the expected spawn window."""
    earliest, latest = start, None
    if expected_spawn is not None:
        earliest = max(start, start + expected_spawn - SPAWN_TOLERANCE)
        latest = start + expected_spawn + SPAWN_TOLERANCE
    return trace_projectile(
        {tick: dict.fromkeys(live_projectiles(frame)) for tick, frame in rows.items()},
        earliest,
        latest_spawn=latest,
    )


def motion_lines(motion, button, side, start, air=False):
    """The motion with KOF's reader, then the button(s): returns (lines, button frame).

    Charge motions hold, release and press; pattern motions enter each direction for PATTERN_STEP frames
    and press the buttons together on the last one; a single direction is held with the button. An aerial
    move jumps first and enters the motion AIR_WAIT frames later."""
    p = "" if side == "P1" else "p2"
    back, forward = ("left", "right") if side == "P1" else ("right", "left")
    if air:
        lines, press = motion_lines(motion, button, side, start + AIR_WAIT)
        return [f"{start}-{start + 1} {p}up\n", *lines], press
    pressed = "+".join(f"{p}{letter}" for letter in button)
    names = {special_records.DOWN: f"{p}down", special_records.UP: f"{p}up",
             special_records.FORWARD: f"{p}{forward}", special_records.BACK: f"{p}{back}"}

    def direction(bits):
        return "+".join(name for bit, name in names.items() if bits & bit)

    if motion in ("charge-back-forward", "charge-down-up"):
        hold, release = ((f"{p}down+{p}{back}", f"{p}{forward}") if motion == "charge-back-forward"
                         else (f"{p}down", f"{p}up"))
        press = start + CHARGE_FRAMES + 1
        return [f"{start}-{start + CHARGE_FRAMES - 1} {hold}\n", f"{start + CHARGE_FRAMES}-{press - 1} {release}\n",
                f"{press}-{press + 1} {release}+{pressed}\n"], press
    if motion == "run":    # forward, release, forward held (KOF's run), then the button inside the run
        press = start + RUN_BUTTON_DELAY
        return [f"{start}-{start + 1} {p}{forward}\n", f"{start + 4}-{press - 1} {p}{forward}\n",
                f"{press}-{press + 1} {p}{forward}+{pressed}\n"], press
    if motion in special_records.PATTERN_MOTIONS:
        inputs = [direction(bits) for bits in special_records.PATTERN_MOTIONS[motion]]
        lines = [f"{start + PATTERN_STEP * i}-{start + PATTERN_STEP * (i + 1) - 1} {name}\n"
                 for i, name in enumerate(inputs[:-1])]
        last = start + PATTERN_STEP * (len(inputs) - 1)
        press = last + 2
        return [*lines, f"{last}-{last + 1} {inputs[-1]}\n", f"{press}-{press + 1} {inputs[-1]}+{pressed}\n"], press
    bits = {"forward": special_records.FORWARD, "back": special_records.BACK, "down": special_records.DOWN,
            "down-forward": special_records.DOWN | special_records.FORWARD}.get(motion)
    if bits is None:
        raise ValueError(f"unknown motion {motion}")
    press = start + 2
    return [f"{start}-{press - 1} {direction(bits)}\n", f"{press}-{press + 1} {direction(bits)}+{pressed}\n"], press


def replay(candidate, out, fighter, side, special, strength, extra=(), *, opponent=KYO, more=(),
           positions=FIGHTER_X, extra_frames=0, motion=None):
    """`more` are input lines added after the thrower's (the opponent's, or a second command)."""
    p1, p2 = (fighter, opponent) if side == "P1" else (opponent, fighter)
    setup = match_setup(candidate / "round-intro-30.txt", side="P1")
    lines, press = motion_lines(motion or special.motion, strength.button, side, START, air=special.aerial)
    out.mkdir(parents=True, exist_ok=True)
    script = out / "input.txt"
    script.write_text(setup + "".join(lines) + "".join(more), encoding="ascii")
    pokes = {}
    for name, x in positions.items():
        address = SIDES[name].objects[0] - 0x100000 + 0x24
        pokes[address], pokes[address + 1] = divmod(x, 256)
    poke_values = ",".join(f"{address:#x}={value}" for address, value in pokes.items())
    probe = probes(side) + tuple(extra)
    log = out / "probe.tsv"
    frames = press + max(strength.svc_frames, 40) + RECOVERY_SLACK + 60 + extra_frames
    run_native(script, frames, [], out / "native", player=candidate / "build/KOF 2003.exe",
               rom_path=candidate / "roms", verify=False,
               environment={"KOF_REHEARSAL_FORCE": f"0x30:{p1:#x}",
                            "KOF_REHEARSAL_P2_TEAM": f"{p2:#x},0x0f,0x03",
                            "KOF_REHEARSAL_POKE": f"{START - 2}:{poke_values}",
                            "KOF_NATIVE_PROBE": format_spec(probe), "KOF_NATIVE_PROBE_FIRST": str(START - 1),
                            "KOF_NATIVE_PROBE_LOG": str(log)})
    raw = read_log(log.read_text(encoding="ascii"), len(probe))
    rows = {tick: Frame(*(int(v, 16) for v in values[:7]), tuple(int(v, 16) for v in values[7:11]))
            for tick, values in raw.items()}
    extras = {tick: tuple(int(v, 16) for v in values[11:]) for tick, values in raw.items()}
    initial = rows[START - 1]
    if (initial.fighter, initial.state, initial.opponent_state_action >> 16) != (fighter, 0, 0) or not initial.live:
        raise ValueError("match did not start with the designated fighters in Standing Idle")
    return rows, extras, press


def signed(value, bits=32):
    return value - (1 << bits) if value >> (bits - 1) else value


def assess(candidate, out, fighter, side, special, strength, motion=None):
    pos = (FIGHTER_X if (special.projectile is not None and not special.projectile.follow_owner)
           else RUN_MELEE_X if (motion or special.motion) == "run"
           else LONG_MELEE_X if special.name == "down-forward-high-command"
           else CLOSE_MELEE_X if (motion or special.motion) == "back"
           else MELEE_X)
    rows, _, press = replay(candidate, out, fighter, side, special, strength, positions=pos, motion=motion)
    entry = next((tick for tick in sorted(rows) if press <= tick <= press + ENTRY_WINDOW
                  and rows[tick].state == strength.state), None)
    if entry is None:
        seen = ", ".join(f"${s:03X}" for s in dict.fromkeys(rows[t].state for t in sorted(rows) if t >= press))
        raise ValueError(f"no ${strength.state:03X} within {ENTRY_WINDOW} frames of the button; states: {seen}")
    end = press + max(strength.svc_frames, 40) + RECOVERY_SLACK
    back = next((tick for tick in sorted(rows) if entry < tick <= end and rows[tick].state == 0), None)
    if back is None:
        raise ValueError(f"not back in Standing Idle within {end - entry} frames of the special")
    detail = f"${strength.state:03X} at +{entry - press}f, idle after {back - entry}f"
    if special.projectile is None:
        before, after = rows[START - 1].opponent_hp, rows[max(rows)].opponent_hp
        hit_loss = strength.svc_hit_loss or special.svc_hit_loss
        if hit_loss:
            low = KOF_LIFE * hit_loss[0] // SVC_LIFE - 1
            high = -(-KOF_LIFE * hit_loss[1] // SVC_LIFE) + 1
            if not low <= before - after <= high:
                raise ValueError(f"opponent lost {before - after} HP, SVC fraction gives {low}-{high} of {KOF_LIFE}")
            detail += f", {before - after} HP"
        return detail
    expected_spawn = special.projectile.spawn_frame or None
    allocation = projectile_track(rows, entry, expected_spawn=expected_spawn)
    if allocation is None:
        window = f" within {SPAWN_TOLERANCE} frames of the declared spawn (+{expected_spawn})" if expected_spawn else ""
        raise ValueError(f"no projectile object appeared in the thrower's projectile list{window}")
    address, ticks = allocation
    spawn = ticks[0]
    flight, extras, _ = replay(candidate, out / "flight", fighter, side, special, strength, projectile_probes(address),
                              positions=pos, motion=motion)
    if projectile_track(flight, entry, expected_spawn=expected_spawn) != allocation:
        raise ValueError("the projectile allocation differed between the planning and flight replays")
    track = [(tick, signed(extras[tick][2]) / specials.ONE_PIXEL) for tick in ticks]
    sign = 1 if side == "P1" else -1   # both sides start facing the opponent
    # The stock allocator copies the thrower's x; the object is placed on that frame or a later one.
    placed = next((i for i, (tick, x) in enumerate(track) if x != signed(flight[tick].x) / specials.ONE_PIXEL), 0)
    offset = sign * (track[placed][1] - signed(flight[track[placed][0]].x) / specials.ONE_PIXEL)
    if special.projectile.offset_x and abs(offset - special.projectile.offset_x) > OFFSET_TOLERANCE_PX:
        raise ValueError(f"projectile placed {offset:.1f}px in front, SVC {special.projectile.offset_x}px")
    moving = [round(sign * (b[1] - a[1]) * specials.ONE_PIXEL) for a, b in zip(track[placed:], track[placed + 1:])]
    steps = [step for step in moving if step][:5]
    if strength.projectile_speed and set(steps) != {strength.projectile_speed}:
        raise ValueError(f"projectile steps {sorted(set(s / specials.ONE_PIXEL for s in steps))} px, SVC "
                         f"{strength.projectile_speed / specials.ONE_PIXEL} px per frame")
    detail += f", projectile +{spawn - entry}f, placed +{track[placed][0] - spawn}f at {offset:.0f}px, " \
              f"steps {sorted(set(s / specials.ONE_PIXEL for s in steps))}px"
    before, after = rows[START - 1].opponent_hp, rows[max(rows)].opponent_hp
    if special.svc_hit_loss:
        low = KOF_LIFE * special.svc_hit_loss[0] // SVC_LIFE - 1
        high = -(-KOF_LIFE * special.svc_hit_loss[1] // SVC_LIFE) + 1
        if not low <= before - after <= high:
            raise ValueError(f"opponent lost {before - after} HP, SVC fraction gives {low}-{high} of {KOF_LIFE}")
    return detail + f", {before - after} HP"


def cases(fighter, stock, names=None):
    declared = declarations()[fighter]
    rows = ([row for row in STOCK_REFERENCES if row.motion in {s.motion for s in declared if not s.command_attack}]
            if stock else declared)
    return [(special, strength, motion, side) for special in rows if not names or special.name in names
            for strength in special.strengths for motion in special.motions() for side in SIDES]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fighter", type=lambda v: int(v, 0), default=0x30)
    parser.add_argument("--special", action="append", help="replay only this declared special (repeatable)")
    parser.add_argument("--stock", action="store_true", help="replay the stock Ash controls instead")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args(argv)
    candidate, output = args.candidate.resolve(), args.output.resolve()
    if not all(path.is_relative_to(PRIVATE.resolve()) for path in (candidate, output)):
        parser.error("candidate and output must be under private/")
    output.mkdir(parents=True, exist_ok=True)
    run_dir = Path(mkdtemp(prefix="run-", dir=output))
    print(f"Replay evidence: {run_dir}", flush=True)

    def run(case):
        special, strength, motion, side = case
        fighter = stock_fighter(motion) if args.stock else args.fighter
        suffix = f"-{motion}" if len(special.motions()) > 1 else ""
        name = f"{fighter:02x}-{special.name}{suffix}-{strength.button}-{side.lower()}"
        try:
            return name, "PASS", assess(candidate, run_dir / name, fighter, side, special, strength, motion=motion)
        except (ValueError, OSError, CalledProcessError, KeyError, StopIteration, IndexError) as error:
            return name, "FAIL", str(error)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = tuple(pool.map(run, cases(args.fighter, args.stock, args.special)))
    for name, status, detail in results:
        print(f"{name:32s} {status}  {detail}", flush=True)
    failed = sum(status != "PASS" for _, status, _ in results)
    print(f"{len(results) - failed}/{len(results)} passed", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
