"""Replay the last fighter's KO, the round end and the imported win pose on a native candidate.

Basic Combat ticket 02. For each trio fighter on each side:

* loser: a stock opponent ends the imported team with standing C until this fighter, the last one,
  falls. The body lies down and stays parked ($040040) with no team-change request and no $03F, the
  round-live flag drops on the frame after the KO bit and the stock winner enters $0C3 on the frame
  after it returns to neutral. The fight scene then closes and the game moves on, as in stock.
* winner: this fighter ends all three stock opponents with standing C, enters $0C3 the same way and
  plays its SVC win pair: $360 then the hold $361, or $362 then $363. Holding A at the pick selects
  the first pair and B the second (KOF 2003's rule for a fighter with two poses); with no button the
  stock picker chooses. The pose's own Route F sounds play while it is shown.
* time-loss, time-win and draw (owner decision 2026-12-09): one standing C (the opponent's, the
  fighter's or none) leaves the life bars apart or equal when the clock runs out. The loser, or both
  fighters of a draw, enter $0C4 and play $368 (SVC $158) then hold $369 ($159); a time-over winner
  enters $0C3 as above.

The stock opponent never attacks in the winner case and the imported team never attacks in the
loser case, so every KO is a real one: no life or KO flag is written. Logs go under private/.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
import json
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp

from match.probe_log import Probe, format_spec, read_log
from match.run import run_native
from match.trio_fault_replay import (
    FIGHTERS, KO_FALL_MAX_FRAMES, KO_FALL_MIN_FRAMES, KO_LIE_STATES, KO_SIDES,
    LIVE_FLAG, NEXT_TEAMMATE, P2_SETUP_SLOT, PRIVATE, SIDES,
    START, SVC_PROGRAM, build_team_wipe_input_script, match_setup,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import_slot"))
import kof_compiler as compiler  # noqa: E402

OUTCOMES = ("loser", "winner", "time-loss", "time-win", "draw")
TIME_OUTCOMES = ("time-loss", "time-win", "draw")
HOLDS = (None, "a", "b")
WIN_STATE = 0x0C3
TIME_OVER_LOSS_STATE = 0x0C4
# Stock pose action -> the SVC animation it plays; each hold is the next action and animation.
WIN_PAIRS = {compiler.ACT_WIN_1: compiler.SVC_WIN_POSES[0][0], compiler.ACT_WIN_2: compiler.SVC_WIN_POSES[1][0]}
# Stock $0C4 always plays the first entry of $A5C5C.
TIME_OVER_LOSS = {compiler.ACT_TIME_OVER_LOSS: compiler.SVC_TIME_OVER_LOSS[0]}
KO_FALL_STATE = 0x0DA
KO_LIE_STATE = 0x0DC       # where a regular hit's KO ends (research 16)
TAG_KO_ENTRY_STATE = 0x03F
PARKED_HANDLER = 0x040040  # where stock $0DC leaves the last fighter's body (research 16)
CHANGE_REQUEST = 0x08      # +$DE bit 3, the team-change request a KO with a teammate raises
CLEARED = 0xFFFFFFFF       # a side's active-object pointer once the fight scene has closed
# Stock winners entered $0C3 68 to 129 frames after the last KO bit (ticket 01 and this ticket's
# stock controls): the frame after they are back in Standing Idle.
WIN_ENTRY_MAX_FRAMES = 160
# Stock $0C3 idles before the pick ($000 for 32 frames, $036 when it must turn) and holds after it.
WIN_PREAMBLE_ACTIONS = frozenset({0x000, 0x036})
HOLD_PAIR = {"a": compiler.ACT_WIN_1, "b": compiler.ACT_WIN_2}  # $A5DA6 for two poses: A, C pick 0; B, D pick 1
# The opponent's three bars need about 40 standing Cs. Each swing waits out the slowest recovery
# (Dhalsim's far C, 60 frames) and walks back into range, so none whiffs; a dizzy opponent just
# takes the next hits. 70 swings fit well inside the 60-second clock.
WIN_SWINGS = 70
WIN_RECOVERY_FRAMES = 64
WIN_WALK_FRAMES = 30
WIN_APPROACH_FRAMES = 20
HOLD_LEAD_FRAMES = 5       # the held button starts this long after the final KO bit
SCENE_TAIL_FRAMES = 2200   # the last KO, the win pose, the scene's close and the next scene
# After a draw the stock game shows its own sequence before the next fight: 5,519 frames from the
# time over to the next round intro in a stock-only control.
DRAW_TAIL_FRAMES = 6000
REPLACEMENT_FRAMES = 150   # after each KO the attacker waits out the fall and the $03F entry
RUN_TIMEOUT_SECONDS = 900  # a 20,000-frame headless run, several at a time
# The 60-second round clock runs out 7,177 frames after START in the native player (stock control).
TIME_OVER_FRAMES = 7177
TIME_HIT_WALK_FRAMES = 30  # walk-in before the single standing C of a time-over case


@dataclass(frozen=True)
class Case:
    fighter: int
    side: str
    outcome: str
    hold: str | None = None

    @property
    def opponent_side(self):
        return "P2" if self.side == "P1" else "P1"

    @property
    def lead(self):
        """The imported leader: the fighter itself when it wins, the one two places before it when it loses."""
        return NEXT_TEAMMATE[self.fighter] if self.outcome == "loser" else self.fighter

    @property
    def name(self):
        hold = f"-hold-{self.hold}" if self.hold else ""
        return f"{self.fighter:02x}-{self.side.lower()}-{self.outcome}{hold}"


def cases():
    for fighter in FIGHTERS:
        for side in ("P1", "P2"):
            yield Case(fighter, side, "loser")
            for hold in HOLDS:
                yield Case(fighter, side, "winner", hold)
            for outcome in TIME_OUTCOMES:
                yield Case(fighter, side, outcome)


def probes(case):
    """(name, probe) pairs: at most 16, the native probe's limit."""
    own, other = SIDES[case.side], SIDES[case.opponent_side]
    member = KO_SIDES[case.side].member0_addr
    other_member = KO_SIDES[case.opponent_side].member0_addr
    common = [("live", Probe(LIVE_FLAG, 1)), ("own", Probe(own.pointer, 4)), ("other", Probe(other.pointer, 4))]
    common += [(f"other{i}", Probe(obj + 0x20, 4)) for i, obj in enumerate(other.objects)]
    if case.outcome == "loser":
        last = own.objects[2]
        return common + [(f"own{i}", Probe(obj + 0x20, 4)) for i, obj in enumerate(own.objects)] + [
            ("fighter", Probe(last + 0x1E, 2)), ("handler", Probe(last, 4)), ("change", Probe(last + 0xDE, 1)),
            ("flags", Probe(member + 0x200, 1)), ("hp", Probe(member + 0x21C, 2)),
        ]
    lead = own.objects[0]
    if case.outcome in TIME_OUTCOMES:
        return common + [
            ("fighter", Probe(lead + 0x1E, 2)), ("own0", Probe(lead + 0x20, 4)), ("pose", Probe(lead + 0x64, 2)),
            ("hp", Probe(member + 0x1C, 2)), ("other_hp", Probe(other_member + 0x1C, 2)),
        ]
    return common + [
        ("fighter", Probe(lead + 0x1E, 2)), ("own0", Probe(lead + 0x20, 4)), ("pose", Probe(lead + 0x64, 2)),
        *((f"flags{i}", Probe(other_member + 0x100 * i, 1)) for i in range(3)),
        *((f"other_hp{i}", Probe(other_member + 0x100 * i + 0x1C, 2)) for i in range(3)),
    ]


def read_trace(text, names, first):
    rows = read_log(text, len(names))
    if list(rows) != list(range(first, first + len(rows))):
        raise ValueError("incomplete or out-of-order native probe")
    return [{"tick": tick, **{name: int(value, 16) for name, value in zip(names, values)}}
            for tick, values in rows.items()]


def swing_lines(tick, ko_side, swings):
    """Standing C swings, each followed by its recovery and a walk back into range."""
    lines = []
    for _ in range(swings):
        lines.append(f"{tick}-{tick} {ko_side.opponent_attack_btn}\n")
        tick += 1 + WIN_RECOVERY_FRAMES
        lines.append(f"{tick}-{tick + WIN_WALK_FRAMES - 1} {ko_side.opponent_walk_btn}\n")
        tick += WIN_WALK_FRAMES
    return lines, tick


def winner_script(setup, case, kos=(), *, final=False):
    """The imported leader swings at the opponent until its three bars are gone.

    KO_SIDES[defender] names the attacker's own walk and C buttons. kos are the ticks of the KOs a
    previous run found: the swings stop at each one and resume REPLACEMENT_FRAMES later, so the
    attacker never walks over the falling body into the entering teammate. With final, the swings
    stop at the last KO and case.hold is held from just after it to the end.
    """
    ko_side = KO_SIDES[case.opponent_side]
    tick = START
    lines = [setup, f"{tick}-{tick + WIN_APPROACH_FRAMES - 1} {ko_side.opponent_walk_btn}\n"]
    tick += WIN_APPROACH_FRAMES
    for ko in kos:
        swings, _ = swing_lines(tick, ko_side, WIN_SWINGS)
        lines += _until(swings, ko, ko_side)
        tick = ko + REPLACEMENT_FRAMES
    if final:
        end = kos[-1] + SCENE_TAIL_FRAMES
        if case.hold:
            prefix = "" if case.side == "P1" else "p2"
            lines.append(f"{kos[-1] + HOLD_LEAD_FRAMES}-{end - 1} {prefix}{case.hold}\n")
        return "".join(lines), end
    swings, tick = swing_lines(tick, ko_side, WIN_SWINGS)
    return "".join(lines + swings), tick


def _until(swings, ko, ko_side):
    """The swing lines that start before the KO; a walk that runs past it is cut at it."""
    kept = [line for line in swings if int(line.split("-", 1)[0]) < ko]
    if kept and kept[-1].endswith(f" {ko_side.opponent_walk_btn}\n"):
        first, rest = kept[-1].split("-", 1)
        kept[-1] = f"{first}-{min(int(rest.split()[0]), ko - 1)} {ko_side.opponent_walk_btn}\n"
    return kept


def time_script(setup, case):
    """No KO: one standing C at most (time-loss: the opponent's; time-win: the fighter's), then the clock runs out."""
    lines = [setup]
    struck = {"time-loss": case.side, "time-win": case.opponent_side}.get(case.outcome)
    if struck is not None:
        ko_side = KO_SIDES[struck]  # names the buttons of whoever attacks the struck side
        lines += [f"{START}-{START + TIME_HIT_WALK_FRAMES - 1} {ko_side.opponent_walk_btn}\n",
                  f"{START + TIME_HIT_WALK_FRAMES}-{START + TIME_HIT_WALK_FRAMES} {ko_side.opponent_attack_btn}\n"]
    tail = DRAW_TAIL_FRAMES if case.outcome == "draw" else SCENE_TAIL_FRAMES
    return "".join(lines), START + TIME_OVER_FRAMES + tail


def setup_for(candidate, case):
    slot = case.lead if case.side == "P1" else P2_SETUP_SLOT[case.lead]
    return match_setup(candidate / f"round-intro-{slot:02x}.txt", side=case.side)


def native_runner(command, stream, env):
    """Run the player without the Rehearsal variables, with room for the long time-over runs."""
    environment = {key: value for key, value in env.items() if not key.startswith("KOF_REHEARSAL_")}
    subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=environment,
                   timeout=RUN_TIMEOUT_SECONDS, check=True)


def by_tick(trace):
    return {row["tick"]: row for row in trace}


def run(candidate, case, out, script_text, end_frame):
    out.mkdir(parents=True)
    script = out / "input.txt"
    script.write_text(script_text, encoding="ascii")
    named = probes(case)
    log, events = out / "probe.tsv", out / "route-f.tsv"
    run_native(script, end_frame, [], out / "native", player=candidate / "build" / "KOF 2003.exe",
               rom_path=candidate / "roms", runner=native_runner, verify=False,
               environment={"KOF_NATIVE_PROBE": format_spec(probe for _, probe in named),
                            "KOF_NATIVE_PROBE_LOG": str(log), "KOF_NATIVE_PROBE_FIRST": str(START - 1),
                            "KOF_ROUTE_F_TRACE": str(events), "KOF_ROUTE_F_REPLAY": ""})
    trace = read_trace(log.read_text(encoding="ascii"), [name for name, _ in named], START - 1)
    route_f = [line.split("\t") for line in events.read_text(encoding="ascii").splitlines()] if events.exists() else []
    return trace, route_f


@dataclass(frozen=True)
class Result:
    status: str
    detail: str


def _scene_end(trace, after):
    """Tick at which both sides' fight objects are released, then the tick the next fight goes live.

    In this VS setup a finished match closes the fight scene and the game moves on to the next
    fight, whose round goes live again; there is no second round after a team wipe.
    """
    closed = next((row["tick"] for row in trace if row["tick"] > after
                   and row["own"] == CLEARED and row["other"] == CLEARED), None)
    if closed is None:
        return None, None
    reopened = next((row["tick"] for row in trace if row["tick"] > closed and row["live"]
                     and CLEARED not in (row["own"], row["other"])), None)
    return closed, reopened


def _winner_entry(trace, ko_tick, column):
    """Tick the winner's object enters $0C3; it must have been in $000 on the frame before."""
    rows = by_tick(trace)
    entry = next((row["tick"] for row in trace if row["tick"] > ko_tick and row[column] >> 16 == WIN_STATE), None)
    if entry is None:
        return None, "the winner never entered $0C3"
    if rows[entry - 1][column] >> 16 != 0x000:
        return None, f"the winner entered $0C3 from ${rows[entry - 1][column] >> 16:03X}, not Standing Idle"
    if entry - ko_tick > WIN_ENTRY_MAX_FRAMES:
        return None, f"the winner entered $0C3 {entry - ko_tick} frames after the KO"
    return entry, None


def _active_column(case, row):
    """The probe column of the opponent's active fighter object."""
    objects = SIDES[case.opponent_side].objects
    if row["other"] not in objects:
        raise ValueError(f"the opponent's active object ${row['other']:06X} is not one of its fighters")
    return f"other{objects.index(row['other'])}"


def _round_closed(trace, ko_tick, closed):
    """The round is live up to the final KO and off from the next frame until the scene closes."""
    if not by_tick(trace)[ko_tick - 1]["live"]:
        return "the round was not live before the final KO"
    if any(row["live"] for row in trace if ko_tick < row["tick"] < closed):
        return "the round-live flag did not drop on the frame after the final KO"
    return None


def assess_loser(case, trace):
    first = trace[0]
    if first["fighter"] != case.fighter or first["own0"] or first["live"] != 0xFF:
        raise ValueError(f"the match did not start with {FIGHTERS[case.fighter].name} last on {case.side}")
    ko = next((row for row in trace if row["flags"] & 0x80), None)
    if ko is None:
        raise ValueError("the stock opponent never ended the last imported fighter")
    k = ko["tick"]
    rows = by_tick(trace)
    if rows[k - 1]["hp"] == 0 or ko["hp"] or ko["own2"] >> 16 != KO_FALL_STATE:
        return Result("FAIL", f"the lethal hit entered ${ko['own2'] >> 16:03X} instead of $0DA from positive HP")
    closed, reopened = _scene_end(trace, k)
    if closed is None or reopened is None:
        return Result("FAIL", "the fight scene did not close and hand over to the next fight")
    if (error := _round_closed(trace, k, closed)) is not None:
        return Result("FAIL", error)
    lie = next((row for row in trace if row["tick"] > k and row["own2"] >> 16 in KO_LIE_STATES), None)
    if lie is None or lie["own2"] >> 16 != KO_LIE_STATE:
        return Result("FAIL", "$0DA never reached the face-up lie-down $0DC")
    fall = lie["tick"] - k
    if not KO_FALL_MIN_FRAMES <= fall <= KO_FALL_MAX_FRAMES:
        return Result("FAIL", f"$0DA lasted {fall} frames")
    entry, error = _winner_entry(trace, k, _active_column(case, rows[k]))
    if error:
        return Result("FAIL", error)
    lying = [row for row in trace if lie["tick"] <= row["tick"] < closed]
    if any(row["own2"] >> 16 != lie["own2"] >> 16 or row["handler"] != PARKED_HANDLER for row in lying):
        return Result("FAIL", f"the body left ${lie['own2'] >> 16:03X} or was not parked at ${PARKED_HANDLER:06X}")
    after = [row for row in trace if k <= row["tick"] < closed]
    if any(row["change"] & CHANGE_REQUEST for row in after):
        return Result("FAIL", "the last fighter raised a team-change request")
    if any(row[f"own{i}"] >> 16 == TAG_KO_ENTRY_STATE for row in after for i in range(3)):
        return Result("FAIL", "a teammate entered through $03F after the last KO")
    return Result("PASS", f"KO $0DA ({fall}f) -> ${lie['own2'] >> 16:03X} parked, live off at +1, "
                          f"stock winner $0C3 at +{entry - k}, scene closed at +{closed - k}, next scene at +{reopened - k}")


def assess_winner(case, trace, route_f, references):
    first = trace[0]
    if first["fighter"] != case.fighter or first["own0"]:
        raise ValueError(f"the match did not start with {FIGHTERS[case.fighter].name} leading {case.side}")
    down = [next((row["tick"] for row in trace if row[f"flags{i}"] & 0x80), None) for i in range(3)]
    if None in down:
        raise ValueError(f"the imported leader did not end all three opponents (KO ticks {down})")
    k = max(down)
    closed, reopened = _scene_end(trace, k)
    if closed is None or reopened is None:
        return Result("FAIL", "the fight scene did not close and hand over to the next fight")
    if any(row["fighter"] != case.fighter for row in trace if row["tick"] < closed):
        raise ValueError("the imported leader was replaced during the winner run")
    if (error := _round_closed(trace, k, closed)) is not None:
        return Result("FAIL", error)
    entry, error = _winner_entry(trace, k, "own0")
    if error:
        return Result("FAIL", error)
    window = [row for row in trace if entry <= row["tick"] < closed]
    result = _assess_pose(case, window, WIN_STATE, WIN_PAIRS, route_f, references)
    if result.status != "PASS":
        return result
    return Result("PASS", f"opponents down, live off at +1, $0C3 at +{entry - k}, {result.detail}, "
                          f"scene closed at +{closed - k}, next scene at +{reopened - k}")


def _assess_pose(case, window, state, pairs, route_f, references):
    """The object stays in `state` and plays its preamble, one pose action of `pairs` and that pose's hold.

    The pose lasts as long as its SVC animation, draws the same poses and plays exactly the SVC
    animation's Route F sounds, inside the pose.
    """
    if any(row["own0"] >> 16 != state for row in window):
        left = next(row for row in window if row["own0"] >> 16 != state)
        return Result("FAIL", f"the fighter left ${state:03X} for ${left['own0'] >> 16:03X} "
                              f"at +{left['tick'] - window[0]['tick']}")
    actions = [row["own0"] & 0xFFFF for row in window]
    picked = next((action for action in actions if action not in WIN_PREAMBLE_ACTIONS), None)
    if picked not in pairs:
        return Result("FAIL", f"${state:03X} played ${picked:03X}, not one of its poses" if picked is not None
                              else f"${state:03X} never played its pose")
    start = actions.index(picked)
    pose_rows = [row for row in window[start:] if row["own0"] & 0xFFFF == picked]
    held = window[start + len(pose_rows):]
    if not held or any(row["own0"] & 0xFFFF != picked + 1 for row in held) or any(
            action not in WIN_PREAMBLE_ACTIONS for action in actions[:start]):
        return Result("FAIL", f"${state:03X} did not play its preamble, ${picked:03X} and the hold "
                              f"${picked + 1:03X} in order")
    if case.hold and picked != HOLD_PAIR[case.hold]:
        return Result("FAIL", f"holding {case.hold.upper()} picked ${picked:03X}, expected ${HOLD_PAIR[case.hold]:03X}")
    animation = pairs[picked]
    duration, poses, sounds = references[case.fighter][animation]
    sounds += references[case.fighter][animation + 1][2]  # the hold's own sounds, if it has any
    if len(pose_rows) != duration:
        return Result("FAIL", f"${picked:03X} lasted {len(pose_rows)} frames; SVC ${animation:03X} lasts {duration}")
    shown = {row["pose"] & 0x3FF for row in pose_rows}
    if shown != poses:
        return Result("FAIL", f"${picked:03X} drew poses {sorted(shown)}, not SVC ${animation:03X}'s {sorted(poses)}")
    played = [(int(event[0]), int(event[1])) for event in route_f if event[-1] == "play"]
    own_samples = {sample for entry in references[case.fighter].values() for sample in entry[2]}
    heard = [(frame, sample) for frame, sample in played if sample in own_samples]
    shown_frames = range(pose_rows[0]["tick"], window[-1]["tick"] + 1)
    if [sample for _, sample in heard] != list(sounds) or any(frame not in shown_frames for frame, _ in heard):
        return Result("FAIL", f"Route F sounds {heard} differ from SVC ${animation:03X}/${animation + 1:03X}'s "
                              f"{list(sounds)} while they are shown")
    return Result("PASS", f"${picked:03X} {duration}f (SVC ${animation:03X}) -> ${picked + 1:03X}, "
                          f"{len(heard)} Route F sound(s)")


def assess_time(case, trace, route_f, references):
    first = trace[0]
    if first["fighter"] != case.fighter or first["own0"] or first["live"] != 0xFF:
        raise ValueError(f"the match did not start with {FIGHTERS[case.fighter].name} leading {case.side}")
    over = next((row for row in trace if not row["live"]), None)
    if over is None:
        raise ValueError("the clock never ran out")
    expected = {"time-loss": lambda own, other: 0 < own < other, "time-win": lambda own, other: own > other > 0,
                "draw": lambda own, other: own == other > 0}[case.outcome]
    if not expected(over["hp"], over["other_hp"]):
        raise ValueError(f"life bars {over['hp']} and {over['other_hp']} do not make a {case.outcome}")
    t = over["tick"]
    state = WIN_STATE if case.outcome == "time-win" else TIME_OVER_LOSS_STATE
    other_state = WIN_STATE if case.outcome == "time-loss" else TIME_OVER_LOSS_STATE
    rows = by_tick(trace)
    entry = next((row["tick"] for row in trace if row["tick"] >= t and row["own0"] >> 16 == state), None)
    if entry is None or entry - t > 2 or rows[entry - 1]["own0"] >> 16 != 0x000:
        return Result("FAIL", f"the fighter did not enter ${state:03X} from Standing Idle when the clock ran out")
    other_column = _active_column(case, rows[t])
    closed, reopened = _scene_end(trace, t)
    if closed is None or reopened is None:
        return Result("FAIL", "the fight scene did not close and hand over to the next fight")
    if any(row["live"] for row in trace if t <= row["tick"] < closed):
        return Result("FAIL", "the round-live flag came back before the scene closed")
    stray = next((row for row in trace if entry <= row["tick"] < closed and row[other_column] >> 16 != other_state), None)
    if stray is not None:
        return Result("FAIL", f"the stock opponent was in ${stray[other_column] >> 16:03X} at +{stray['tick'] - entry}, "
                              f"expected ${other_state:03X} until the scene closed")
    window = [row for row in trace if entry <= row["tick"] < closed]
    pairs = WIN_PAIRS if state == WIN_STATE else TIME_OVER_LOSS
    result = _assess_pose(case, window, state, pairs, route_f, references)
    if result.status != "PASS":
        return result
    return Result("PASS", f"time over (life {over['hp']} vs {over['other_hp']}): ${state:03X} at +{entry - t}, "
                          f"opponent ${other_state:03X}, {result.detail}, scene closed at +{closed - t}, "
                          f"next scene at +{reopened - t}")


def win_references(program, manifest_slots):
    """Per fighter: SVC win or loss animation -> (total frames, pose numbers, Route F sample ids in order)."""
    from svc_extract import OP_SOUND, extract_fighter, load_svc_rom

    rom = load_svc_rom(program)
    references = {}
    for slot, config in FIGHTERS.items():
        fighter = extract_fighter(rom, config.svc_table)
        words = manifest_slots[slot]
        references[slot] = {}
        for animation_id in (anim + hold for anim in (*WIN_PAIRS.values(), *TIME_OVER_LOSS.values()) for hold in (0, 1)):
            animation = fighter.animations[animation_id]
            poses = {fighter.records[step.record_index].pose_num for step in animation.steps if step.is_frame}
            sounds = tuple(words[step.sound_id] & 0xFFF for step in animation.steps
                           if step.opcode == OP_SOUND and step.sound_id)
            references[slot][animation_id] = (animation.total_duration_frames, poses, sounds)
    return references


def replay(candidate, case, output, references):
    out = output / case.name
    setup = setup_for(candidate, case)
    if case.outcome == "loser":
        text, end = build_team_wipe_input_script(setup, case.lead, case.side)
        trace, _ = run(candidate, case, out, text, end + SCENE_TAIL_FRAMES)
        return assess_loser(case, trace)
    if case.outcome in TIME_OUTCOMES:
        text, end = time_script(setup, case)
        trace, route_f = run(candidate, case, out, text, end)
        return assess_time(case, trace, route_f, references)
    # Find the KOs one run at a time (each run pauses after the KOs already found), then replay with
    # the swings after the last one dropped and the pose button held.
    kos = []
    while len(kos) < 3:
        text, end = winner_script(setup, case, kos)
        trace, _ = run(candidate, case, out / f"discovery-{len(kos)}", text, end)
        down = sorted(tick for tick in (next((row["tick"] for row in trace if row[f"flags{i}"] & 0x80), None)
                                        for i in range(3)) if tick is not None)
        if len(down) <= len(kos):
            raise ValueError(f"the imported leader did not end opponent {len(kos) + 1} (KO ticks {down})")
        kos.append(down[len(kos)])
    text, end = winner_script(setup, case, kos, final=True)
    trace, route_f = run(candidate, case, out / "final", text, end)
    return assess_winner(case, trace, route_f, references)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--svc-program", type=Path, default=SVC_PROGRAM)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--case", action="append", help="replay only cases whose name contains this text")
    args = parser.parse_args(argv)
    candidate, output, program = (path.resolve() for path in (args.candidate, args.output, args.svc_program))
    if not all(path.is_relative_to(PRIVATE.resolve()) for path in (candidate, output, program)):
        parser.error("candidate, output and SVC program must be under private/")
    import prepare_route_f

    try:
        references = win_references(program, {slot: prepare_route_f.trio_win_sounds(slot) for slot in FIGHTERS})
        output.mkdir(parents=True, exist_ok=True)
        run_dir = Path(mkdtemp(prefix="last-fighter-", dir=output))
    except (KeyError, OSError, ValueError) as error:
        print(f"ERROR: {error!r}", file=sys.stderr)
        return 2
    print(f"Replay logs: {run_dir}", flush=True)
    chosen = [case for case in cases() if not args.case or any(text in case.name for text in args.case)]

    def one(case):
        try:
            return replay(candidate, case, run_dir, references)
        except Exception as error:  # noqa: BLE001 - one broken case must not hide the others
            return Result("ERROR", f"{type(error).__name__}: {error}")

    report = {}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for case, result in zip(chosen, pool.map(one, chosen)):
            report[case.name] = vars(result)
            print(f"{case.name:28} {result.status:5} {result.detail}", flush=True)
    (run_dir / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    statuses = {item["status"] for item in report.values()}
    return 2 if "ERROR" in statuses else int("FAIL" in statuses)


if __name__ == "__main__":
    sys.exit(main())
