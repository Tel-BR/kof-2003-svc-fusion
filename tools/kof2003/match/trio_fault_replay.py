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
STOCK_PROGRAM = PRIVATE / "work/decryption-mame/results/kof2003-port/271-pd.bin"
P1_OBJECTS = SIDES["P1"].objects
P1 = P1_OBJECTS[0]
START = 4720
RECOVERY = 120
KO_STATES = frozenset({0x0DA, 0x0DB, 0x0DC, 0x0DD})
KO_LIE_STATES = frozenset({0x0DB, 0x0DC, 0x0DD})
NEXT_TEAMMATE = {0x30: 0x31, 0x31: 0x32, 0x32: 0x30}
P2_SETUP_SLOT = {0x30: 0x32, 0x31: 0x31, 0x32: 0x30}
# Reconfirmed in MAME 0.289 (ticket 01, stock KOF 2003 P1 and P2 KOs):
# $03F plays $384 for 17 frames starting 320 px behind defeated X, $385 for 3 frames,
# commits $000 on frame 20, and obeys player input on frame 21.
KO_ENTRY_OFFSET_PX = 320
KO_ENTRY_AIR_FRAMES = 17
KO_ENTRY_LAND_FRAMES = 3
KO_ENTRY_TOTAL_FRAMES = KO_ENTRY_AIR_FRAMES + KO_ENTRY_LAND_FRAMES
KO_CONTROL_RETURN_FRAME = KO_ENTRY_TOTAL_FRAMES + 1
KO_FALL_MIN_FRAMES = 30
KO_FALL_MAX_FRAMES = 110
# Walk (ticket 03). Each scenario holds the direction this long; the walk must cover all but
# the entry frame at the measured speed. The engine keeps the fighters at most 256 px apart
# (160 px at round start), so the fastest back walk (Chun-Li, 3.3125 px/frame) meets that
# limit on frame 29: hold for less so every frame measures the walk itself.
WALK_HOLD_FRAMES = 24
WALK_MIN_FRAMES = WALK_HOLD_FRAMES - 2
WALK_STATES = {"forward": 1, "back": 2}
RUN_ACTIONS = (0x044, 0x045, 0x046)
RUN_HOLD_FRAMES = 16  # Ends before either imported side reaches push contact.
BACKSTEP_ACTIONS = (0x047, 0x048, 0x049)
BACKSTEP_FLIGHT_FRAMES = 12
# Push (ticket 03). One side walks into the other from the 160 px round-start gap; the slowest
# walk (Dhalsim, 2 px/frame) reaches contact by frame 65, so the hold leaves 35+ frames of push.
# In stock KOF 2003 (MAME 0.289, P1 $00 into P2 $1E and back) the pusher drives the opponent
# along, and on release the engine separates them to a rest gap of 31.80 px: the 32 px contact
# of the universal $3FF pushboxes. A rest gap past 32 px means the pushboxes are wider than stock.
PUSH_HOLD_FRAMES = 100
PUSH_CONTACT_PX = 32
PUSH_REST_SLACK_PX = 2
# Simultaneous release uses the stock integer separation step. Chun-Li ends at
# 32.55 px after that correction with her adapted walking speed.
PUSH_BOTH_RELEASE_SLACK_PX = 1
PUSH_MIN_DISPLACEMENT_PX = 8
PUSH_BOTH_MIN_GAP_PX = 20  # Stock Ash vs. stock opponent bottoms out at 23.86 px while both walk.
PUSH_REST_FRAMES = 10
PUSH_SCENARIOS = {"push": ("P1",), "pushed": ("P2",), "push-both": ("P1", "P2")}


@dataclass(frozen=True)
class KOSideConfig:
    index_addr: int
    member0_addr: int
    entry_offset_sign: int
    strip_buttons: frozenset[str]
    opponent_walk_btn: str
    opponent_attack_btn: str
    control_btn: str
    approach_extra: int


KO_SIDES = {
    "P1": KOSideConfig(
        index_addr=0x107D1A, member0_addr=0x2FE900, entry_offset_sign=-1,
        strip_buttons=frozenset({"p2up", "p2down", "p2left", "p2right"}),
        opponent_walk_btn="p2left", opponent_attack_btn="p2c", control_btn="down",
        approach_extra=0,
    ),
    "P2": KOSideConfig(
        index_addr=0x107D1B, member0_addr=0x2FED00, entry_offset_sign=1,
        strip_buttons=frozenset({"up", "down", "left", "right"}),
        opponent_walk_btn="right", opponent_attack_btn="c", control_btn="p2down",
        approach_extra=14,
    ),
}
# Engine state -> (KOF action, neutral SVC animation). The SVC ids were measured with
# an isolated down input on all three donors, independently of the installed KOF table.
CROUCH = {4: (0x33, 0x15), 5: (0x35, 0x17), 6: (0x34, 0x16)}
# Object and team addresses from src/kof2003_ram.h. At +$4A the live step is the low byte
# of the word, as in idle_clips.py. Pose ids occupy the low ten bits of the layer word.
# Held input is the facing-normalised byte of each side's input descriptor (src/kof2003_ram.h).
HELD_INPUT = {"P1": 0x107D7B, "P2": 0x107D83}
TEAM_STOCKS = {"P1": 0x2FE804, "P2": 0x2FEC04}


def probe_spec(side_name):
    side, obj = SIDES[side_name], SIDES[side_name].objects[0]
    return format_spec((
        Probe(LIVE_FLAG, 1), Probe(side.pointer, 4), Probe(HELD_INPUT[side_name], 1),
        Probe(obj + 0x1E, 2), Probe(obj + 0x20, 4), Probe(obj + 0x24, 4), Probe(obj + 0x28, 4),
        Probe(obj + 0x4B, 1), Probe(obj + 0x64, 2), Probe(obj + 0x0C, 4),
        Probe(obj + 0xD4, 4), Probe(obj + 0xD8, 4), Probe(obj + 0xDC, 4),
        Probe(TEAM_STOCKS[side_name], 1), Probe(KO_SIDES[side_name].member0_addr + 0x1C, 2),
    ))


PROBE = probe_spec("P1")


def ko_probe_spec(side_name):
    side = SIDES[side_name]
    ko_side = KO_SIDES[side_name]
    defeated, incoming = side.objects[0], side.objects[1]
    return format_spec((
        Probe(LIVE_FLAG, 1), Probe(side.pointer, 4), Probe(ko_side.index_addr, 1),
        Probe(ko_side.member0_addr, 1), Probe(ko_side.member0_addr + 0x1C, 2),
        Probe(defeated + 0x1E, 2), Probe(defeated + 0x20, 4),
        Probe(defeated + 0x24, 4), Probe(defeated + 0x28, 4),
        Probe(defeated + 0x0C, 4), Probe(defeated + 0xD8, 4), Probe(defeated + 0xDC, 4),
        Probe(incoming + 0x1E, 2), Probe(incoming + 0x20, 4),
        Probe(incoming + 0x24, 4), Probe(incoming + 0x28, 4),
    ))


@dataclass(frozen=True)
class Fighter:
    name: str
    svc_table: int
    opponent_approach_frames: int


FIGHTERS = {
    0x30: Fighter("Guile", svc_table=19, opponent_approach_frames=19),
    0x31: Fighter("Dhalsim", svc_table=20, opponent_approach_frames=20),
    # With her SVC body box restored, stock Ash's C first connects at 24 approach frames.
    0x32: Fighter("Chun-Li", svc_table=18, opponent_approach_frames=24),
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


class KOFrame(NamedTuple):
    tick: int
    live: int
    active: int
    active_index: int
    member_flags: int
    hp: int
    def_fighter: int
    def_state_action: int
    def_x: int
    def_y: int
    def_object_flags: int
    def_flags_d8: int
    def_flags_dc: int
    inc_fighter: int
    inc_state_action: int
    inc_x: int
    inc_y: int

    @property
    def def_state(self):
        return self.def_state_action >> 16

    @property
    def def_action(self):
        return self.def_state_action & 0xFFFF

    @property
    def inc_state(self):
        return self.inc_state_action >> 16

    @property
    def inc_action(self):
        return self.inc_state_action & 0xFFFF

    @property
    def def_x_px(self):
        value = self.def_x >> 16
        return value - 0x10000 if value >= 0x8000 else value

    @property
    def inc_x_px(self):
        value = self.inc_x >> 16
        return value - 0x10000 if value >= 0x8000 else value


class PushFrame(NamedTuple):
    tick: int
    live: int
    p1_held: int
    p2_held: int
    p1_fighter: int
    p1_state_action: int
    p1_x: int
    p2_fighter: int
    p2_state_action: int
    p2_x: int

    @property
    def gap(self):
        return (signed32(self.p2_x) - signed32(self.p1_x)) / 65536


@dataclass(frozen=True)
class Result:
    status: str
    detail: str


def read_frames(text, first, last):
    rows = read_log(text, len(Frame._fields) - 1)
    if len(text.splitlines()) != len(rows) or list(rows) != list(range(first, last + 1)):
        raise ValueError("incomplete or out-of-order native probe")
    return tuple(Frame(tick, *(int(field, 16) for field in cols)) for tick, cols in rows.items())


def read_push_frames(text, first, last):
    rows = read_log(text, len(PushFrame._fields) - 1)
    if len(text.splitlines()) != len(rows) or list(rows) != list(range(first, last + 1)):
        raise ValueError("incomplete or out-of-order native push probe")
    return tuple(PushFrame(tick, *(int(field, 16) for field in cols)) for tick, cols in rows.items())


def read_ko_frames(text, first, last):
    rows = read_log(text, len(KOFrame._fields) - 1)
    if len(text.splitlines()) != len(rows) or list(rows) != list(range(first, last + 1)):
        raise ValueError("incomplete or out-of-order native KO probe")
    return tuple(KOFrame(tick, *(int(field, 16) for field in cols)) for tick, cols in rows.items())


def assess_ko(side_name, fighter, next_fighter, trace):
    """Verify KO fall ($0DA), lie-down ($0DC/$0DB/$0DD), team-change request, $03F entry and control."""
    side = SIDES[side_name]
    ko_side = KO_SIDES[side_name]
    defeated_obj, incoming_obj = side.objects[0], side.objects[1]
    if any(not row.live for row in trace):
        return Result("FAIL", "round live flag dropped with a teammate still alive")
    ko_idx = next((i for i, row in enumerate(trace) if row.member_flags & 0x80), None)
    if ko_idx is None:
        raise ValueError("opponent attacks never reduced HP to KO")
    if ko_idx == 0 or trace[ko_idx - 1].hp <= 0:
        return Result("FAIL", "KO did not transition directly from positive HP to $0DA")
    ko_row = trace[ko_idx]
    if ko_row.hp != 0 or not (ko_row.def_flags_d8 & 0x40000000):
        return Result("FAIL", "KO bit set without zero HP and +$D8 bit 6")
    if ko_row.def_state != 0x0DA:
        return Result("FAIL", f"lethal hit entered ${ko_row.def_state:03X} instead of $0DA")

    lie_idx = next((i for i in range(ko_idx + 1, len(trace)) if trace[i].def_state in KO_LIE_STATES), None)
    if lie_idx is None:
        return Result("FAIL", "$0DA never reached lie-down ($0DC/$0DB/$0DD)")
    fall_frames = lie_idx - ko_idx
    if not (KO_FALL_MIN_FRAMES <= fall_frames <= KO_FALL_MAX_FRAMES):
        return Result("FAIL", f"$0DA fall lasted {fall_frames} frames (expected {KO_FALL_MIN_FRAMES}..{KO_FALL_MAX_FRAMES})")
    if any(trace[i].def_state != 0x0DA for i in range(ko_idx, lie_idx)):
        return Result("FAIL", "defeated fighter left $0DA before reaching lie-down")

    lie_row = trace[lie_idx]
    lie_state = lie_row.def_state
    if not (lie_row.def_flags_dc & 0x00000800):
        return Result("FAIL", f"${lie_state:03X} did not raise the team-change request (+$DE bit 3)")
    if any(not (row.def_object_flags & 0x01000000) or (row.def_y >> 16) != 1 for row in trace[lie_idx:]):
        return Result("FAIL", f"${lie_state:03X} did not keep the defeated body hidden as in stock KOF 2003")
    if any(row.def_state != lie_state for row in trace[lie_idx:]):
        return Result("FAIL", f"defeated fighter left ${lie_state:03X} (returned to neutral or another state)")

    entry_idx = lie_idx + 1
    if entry_idx + KO_CONTROL_RETURN_FRAME >= len(trace):
        return Result("FAIL", "trace ended before $03F entry and control return")
    entry_row = trace[entry_idx]
    if entry_row.active != incoming_obj or entry_row.active_index != 1 or entry_row.inc_fighter != next_fighter:
        return Result("FAIL", f"wrong incoming teammate after ${lie_state:03X}")
    if entry_row.inc_state != 0x03F:
        return Result("FAIL", f"incoming teammate entered ${entry_row.inc_state:03X} instead of $03F")

    expected_start_x = lie_row.def_x_px + ko_side.entry_offset_sign * KO_ENTRY_OFFSET_PX
    if entry_row.inc_x_px != expected_start_x:
        return Result("FAIL", f"$03F started at X={entry_row.inc_x_px}, expected {expected_start_x}")

    for offset in range(KO_ENTRY_AIR_FRAMES):
        row = trace[entry_idx + offset]
        if row.inc_state != 0x03F or row.inc_action != 0x384:
            return Result("FAIL", f"$03F air frame {offset} was ${row.inc_state:03X}/${row.inc_action:03X}, expected $03F/$384")
    for offset in range(KO_ENTRY_AIR_FRAMES, KO_ENTRY_TOTAL_FRAMES):
        row = trace[entry_idx + offset]
        if row.inc_state != 0x03F or row.inc_action != 0x385:
            return Result("FAIL", f"$03F land frame {offset} was ${row.inc_state:03X}/${row.inc_action:03X}, expected $03F/$385")

    idle_row = trace[entry_idx + KO_ENTRY_TOTAL_FRAMES]
    if idle_row.inc_state != 0x000:
        return Result("FAIL", f"$03F did not commit $000 on frame {KO_ENTRY_TOTAL_FRAMES} (got ${idle_row.inc_state:03X})")
    if idle_row.inc_x_px != lie_row.def_x_px:
        return Result("FAIL", f"$03F landed at X={idle_row.inc_x_px}, expected defeated X={lie_row.def_x_px}")

    control_row = trace[entry_idx + KO_CONTROL_RETURN_FRAME]
    if control_row.inc_state != 0x004:
        return Result("FAIL", f"incoming teammate did not obey down on frame {KO_CONTROL_RETURN_FRAME} (got ${control_row.inc_state:03X})")
    if trace[-1].inc_state != 0x000 or trace[-1].active != incoming_obj:
        return Result("FAIL", "incoming teammate did not recover to Standing Idle after releasing down")
    return Result("PASS", f"KO $0DA ({fall_frames}f) -> ${lie_state:03X} -> $03F (20f) -> $000 -> control (f21)")


def signed32(value):
    value &= 0xFFFFFFFF
    return value - (1 << 32) if value & 0x80000000 else value


def assess_walk(name, trace, walk_speed):
    """Walk moves by the measured SVC speed on every walk frame and stops on release."""
    direction, _, side = name.partition("-")
    state = WALK_STATES[direction]
    # P1 faces right and P2 faces left at the start; back walks away from the opponent.
    sign = (1 if direction == "forward" else -1) * (-1 if side == "p2" else 1)
    walking = [i for i, row in enumerate(trace) if row.state == state and row.action == state]
    if len(walking) < WALK_MIN_FRAMES:
        return Result("FAIL", f"walk state ${state:03X} held for {len(walking)} frames, expected {WALK_MIN_FRAMES}+")
    if walking != list(range(walking[0], walking[-1] + 1)):
        return Result("FAIL", f"walk state ${state:03X} was interrupted")
    if len({trace[i].pose for i in walking}) < 2:
        return Result("FAIL", "walk poses do not advance")
    expected = sign * walk_speed
    for i in walking[1:]:
        step = signed32(trace[i].pos_x - trace[i - 1].pos_x)
        if step != expected:
            return Result("FAIL", f"walk moved {step / 65536:+.4f} px on frame {i - walking[0]}, "
                                  f"expected {expected / 65536:+.4f}")
    tail = trace[walking[-1] + 1:]
    if any(row.pos_x != tail[0].pos_x for row in tail):
        return Result("FAIL", "fighter kept moving after the walk ended")
    if trace[-1].state_action:
        return Result("FAIL", "walk did not recover to Standing Idle")
    return Result("PASS", f"walk {expected / 65536:+.4f} px/frame for {len(walking)} frames, then Standing Idle")


def assess_run(name, trace, stock):
    sign = -1 if name.endswith("-p2") else 1
    run_speed = stock.run_speed << 8
    running = [(previous, row) for previous, row in zip(trace, trace[1:]) if row.state == 0x023]
    if tuple(dict.fromkeys(row.action for _, row in running)) != RUN_ACTIONS:
        return Result("FAIL", "run did not complete start, held loop and stop")
    loop_frames = 0
    for previous, row in running:
        in_loop = row.action == RUN_ACTIONS[1]
        loop_frames += in_loop
        expected = sign * run_speed if in_loop else 0
        displacement = signed32(row.pos_x - previous.pos_x)
        if displacement != expected or row.pos_y:
            return Result("FAIL", f"run action ${row.action:03X} moved {displacement / 65536:+.4f} px, "
                                  f"expected {expected / 65536:+.4f} px on the ground")
    if loop_frames < 6:
        return Result("FAIL", f"run loop lasted only {loop_frames} frames")
    if trace[-1].state_action or trace[-1].pos_x != running[-1][1].pos_x:
        return Result("FAIL", "run did not stop at Standing Idle")
    return Result("PASS", f"run {sign * run_speed / 65536:+.4f} px/frame for {loop_frames} frames, then Standing Idle")


def assess_backstep(name, trace, stock):
    sign = 1 if name.endswith("-p2") else -1
    steps = [(previous, row) for previous, row in zip(trace, trace[1:]) if row.state == 0x024]
    if tuple(dict.fromkeys(row.action for _, row in steps)) != BACKSTEP_ACTIONS:
        return Result("FAIL", "backstep did not complete start, hop and landing")
    hops = [(previous, row) for previous, row in steps if row.action == BACKSTEP_ACTIONS[1]]
    vy = stock.backstep_rise << 8
    gravity = stock.backstep_gravity << 4
    heights = tuple(max(0, tick * vy + gravity * tick * tick // 2)
                    for tick in range(1, BACKSTEP_FLIGHT_FRAMES + 1))
    if tuple(row.pos_y for _, row in hops) != heights:
        return Result("FAIL", "backstep vertical trajectory differs from stock Ash")
    speed = -stock.backstep_speed << 8
    if trace[0].fighter == 0x32:
        speed = speed * 6 // 5
    for previous, row in steps:
        hopping = row.action == BACKSTEP_ACTIONS[1]
        if hopping:
            speed = (speed * stock.backstep_damping + 0x4000) >> 15
        expected = sign * speed if hopping else 0
        displacement = signed32(row.pos_x - previous.pos_x)
        if displacement != expected:
            return Result("FAIL", f"backstep action ${row.action:03X} moved {displacement / 65536:+.4f} px, "
                                  f"expected {expected / 65536:+.4f} px")
    if trace[-1].state_action or trace[-1].pos_x != steps[-1][1].pos_x:
        return Result("FAIL", "backstep did not stop at Standing Idle")
    travel = signed32(steps[-1][1].pos_x - steps[0][0].pos_x) / 65536
    return Result("PASS", f"backstep {travel:+.4f} px with Ash's {len(hops)}-frame arc, then Standing Idle")


def assess_push(name, trace, hold_frames=PUSH_HOLD_FRAMES):
    """One side walks into the other: the opponent is driven along, and both rest at stock contact."""
    walkers = PUSH_SCENARIOS[name]
    before, holding, after = trace[0], trace[1:1 + hold_frames], trace[1 + hold_frames:]
    contact = next((row for row in holding if row.gap <= PUSH_CONTACT_PX), None)
    if contact is None:
        return Result("FAIL", f"the fighters never came within {PUSH_CONTACT_PX} px")
    # The pushee is the side that did not walk; P1 is pushed left, P2 right.
    if len(walkers) == 2:
        p1_travel = signed32(contact.p1_x - before.p1_x) / 65536
        p2_travel = signed32(before.p2_x - contact.p2_x) / 65536
        if min(p1_travel, p2_travel) < PUSH_MIN_DISPLACEMENT_PX:
            return Result("FAIL", "both fighters must walk into each other")
        closest = min(row.gap for row in holding)
        if closest < PUSH_BOTH_MIN_GAP_PX:
            return Result("FAIL", f"the fighters approached within {closest:.2f} px during contact")
        detail = f"both advanced to contact ({p1_travel:.2f}/{p2_travel:.2f} px), minimum gap {closest:.2f} px"
    else:
        displacement = (holding[-1].p2_x - before.p2_x if walkers == ("P1",)
                        else before.p1_x - holding[-1].p1_x)
        pushed = signed32(displacement) / 65536
        if pushed < PUSH_MIN_DISPLACEMENT_PX:
            return Result("FAIL", f"the opponent moved {pushed:+.2f} px, expected a push of "
                                  f"{PUSH_MIN_DISPLACEMENT_PX}+ px")
        detail = f"pushed {pushed:.2f} px"
    rest = after[-PUSH_REST_FRAMES:]
    if any(row.p1_state_action or row.p2_state_action for row in rest):
        return Result("FAIL", "the fighters did not return to Standing Idle")
    if any((row.p1_x, row.p2_x) != (rest[0].p1_x, rest[0].p2_x) for row in rest):
        return Result("FAIL", "the fighters kept moving after the push")
    gap = rest[-1].gap
    upper = PUSH_CONTACT_PX + (PUSH_BOTH_RELEASE_SLACK_PX if len(walkers) == 2 else 0)
    if not PUSH_CONTACT_PX - PUSH_REST_SLACK_PX < gap <= upper:
        return Result("FAIL", f"rest gap {gap:.2f} px, outside the stock {PUSH_CONTACT_PX} px contact")
    return Result("PASS", f"{detail}, rest gap {gap:.2f} px")


def assess(name, trace, crouch_reference=None, *, walk_speed=None, stock=None):
    """Classify one incident from its idle baseline through the released-input window."""
    if name.partition("-")[0] in WALK_STATES:
        return assess_walk(name, trace, walk_speed)
    if name.partition("-")[0] == "run":
        return assess_run(name, trace, stock)
    if name.partition("-")[0] == "backstep":
        return assess_backstep(name, trace, stock)
    before, *frames = trace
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
        Scenario("forward", ((WALK_HOLD_FRAMES, "right"),)),
        Scenario("back", ((WALK_HOLD_FRAMES, "left"),)),
        Scenario("forward-p2", ((WALK_HOLD_FRAMES, "p2left"),)),
        Scenario("back-p2", ((WALK_HOLD_FRAMES, "p2right"),)),
        Scenario("run", ((1, "right"), (2, ""), (RUN_HOLD_FRAMES, "right"))),
        Scenario("run-p2", ((1, "p2left"), (2, ""), (RUN_HOLD_FRAMES, "p2left"))),
        # Approach first so even Chun-Li can complete the 97 px retreat before the 256 px cap.
        Scenario("backstep", ((10, "right"), (12, ""), (1, "left"), (2, ""), (1, "left"))),
        Scenario("backstep-p2", ((10, "p2left"), (12, ""), (1, "p2right"), (2, ""), (1, "p2right"))),
        Scenario("push", ((PUSH_HOLD_FRAMES, "right"),)),
        Scenario("pushed", ((PUSH_HOLD_FRAMES, "p2left"),)),
        Scenario("push-both", ((PUSH_HOLD_FRAMES, "right+p2left"),)),
        Scenario("crouch", ((11, "down"),)),
        Scenario("up", ((1, "up"),)),
        Scenario("quick-shift", ((1, "down"), (1, "down+right"), (1, "right+b+c"))),
        Scenario("roll", ((1, "a+b"),)),
        *(Scenario(f"normal-{button}", ((1, button),)) for button in "abcd"),
        Scenario("hit", ((fighter.opponent_approach_frames, "p2left"), (1, "p2c"))),
        Scenario("ko-p1", ()),
        Scenario("ko-p2", ()),
    )


def svc_references(program):
    # The donor's pose numbers and walk speeds carry over to the native player.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import_slot"))
    from svc_extract import extract_fighter, load_svc_rom

    poses, walk_speeds = {}, {}
    try:
        rom = load_svc_rom(program)
        for slot, config in FIGHTERS.items():
            fighter = extract_fighter(rom, config.svc_table, max_anim_id=0x18)
            walk_speeds[slot] = fighter.walk_speed
            poses[slot] = {
                state: {
                    fighter.records[step.record_index].pose_num
                    for step in fighter.animations[animation].steps if step.is_frame
                }
                for state, (_, animation) in CROUCH.items()
            }
    except (IndexError, KeyError, StructError, ValueError) as error:
        raise ValueError(f"invalid SVC program: {program}") from error
    return poses, walk_speeds


def match_setup(script, *, side="P1"):
    # Keep the imported leader on `side` and let the other player select the stock roster.
    # A human-controlled stock opponent supplies real hits without AI or a memory write.
    events = parse(script.read_text(encoding="utf-8")).events
    if not events or max(event.end for event in events) >= START - 1:
        raise ValueError(f"{script.name} must contain only match setup inputs")
    strip = KO_SIDES[side].strip_buttons
    lines = []
    for event in events:
        buttons = event.buttons - strip
        if buttons:
            lines.append(f"{event.start}-{event.end} {'+'.join(sorted(buttons))}\n")
    return "".join(lines)


def build_ko_input_script(setup, fighter, side_name, *, include_control_probe=True):
    """Build a 9-hit standing-C KO input script for `fighter` on `side_name` and return (text, end_frame)."""
    config = FIGHTERS[fighter]
    ko_side = KO_SIDES[side_name]
    lines = [setup]
    tick = START
    approach = config.opponent_approach_frames + ko_side.approach_extra
    lines.append(f"{tick}-{tick + approach - 1} {ko_side.opponent_walk_btn}\n")
    tick += approach
    # 9 standing C hits from stock Ash reduce 112 HP to 0 cleanly without hitting the incoming partner.
    for hit_num in range(9):
        lines.append(f"{tick}-{tick} {ko_side.opponent_attack_btn}\n")
        if hit_num < 8:
            tick += 50
            lines.append(f"{tick}-{tick + 5} {ko_side.opponent_walk_btn}\n")
            tick += 6
    if include_control_probe:
        # Hold down across the KO-replacement landing so the incoming teammate obeys on frame 21, then release.
        ctrl_start = tick + 65
        ctrl_end = ctrl_start + 80
        lines.append(f"{ctrl_start}-{ctrl_end} {ko_side.control_btn}\n")
        end_frame = ctrl_end + 45
    else:
        end_frame = tick + 180
    return "".join(lines), end_frame


def replay_ko(fighter, side_name, setup, candidate, output):
    out = output / f"{fighter:02x}-ko-{side_name.lower()}"
    out.mkdir()
    script = out / "input.txt"
    script_text, end_frame = build_ko_input_script(setup, fighter, side_name, include_control_probe=True)
    script.write_text(script_text, encoding="ascii")

    log = out / "probe.tsv"
    run_native(script, end_frame, [], out / "native",
               player=candidate / "build" / "KOF 2003.exe", rom_path=candidate / "roms",
               runner=clean_native_run, verify=False,
               environment={"KOF_NATIVE_PROBE": ko_probe_spec(side_name),
                            "KOF_NATIVE_PROBE_LOG": str(log),
                            "KOF_NATIVE_PROBE_FIRST": str(START - 1),
                            "KOF_ROUTE_F_REPLAY": ""})
    trace = read_ko_frames(log.read_text(encoding="ascii"), START - 1, end_frame - 1)
    before = trace[0]
    side = SIDES[side_name]
    if before.def_state_action or before.active != side.objects[0] or before.def_fighter != fighter:
        raise ValueError(f"match did not start from imported {side_name} ${fighter:02X} Standing Idle")
    if before.inc_fighter != NEXT_TEAMMATE[fighter]:
        raise ValueError(f"unexpected {side_name} teammate ${before.inc_fighter:02X}")
    return assess_ko(side_name, fighter, NEXT_TEAMMATE[fighter], trace)


HELD_MASKS = {
    "P1": dict(up=1, down=2, left=4, right=8, a=16, b=32, c=64, d=128),
    # P2 starts facing left and the game records directions relative to facing, so P2's left
    # (toward P1) reads as forward, like P1's right.
    "P2": dict(p2left=8, p2right=4),
}


def held_mask(buttons, side_name):
    # The probe reads only the probed side's held input; the other side's buttons never show.
    masks = HELD_MASKS[side_name]
    return sum(masks.get(button, 0) for button in buttons.split("+"))


def push_probe_spec():
    p1, p2 = SIDES["P1"].objects[0], SIDES["P2"].objects[0]
    return format_spec((
        Probe(LIVE_FLAG, 1), Probe(HELD_INPUT["P1"], 1), Probe(HELD_INPUT["P2"], 1),
        Probe(p1 + 0x1E, 2), Probe(p1 + 0x20, 4), Probe(p1 + 0x24, 4),
        Probe(p2 + 0x1E, 2), Probe(p2 + 0x20, 4), Probe(p2 + 0x24, 4),
    ))


def replay_push(fighter, scenario, setup, candidate, output):
    # The imported fighter is always P1; in "pushed" the stock P2 walks into it.
    (hold, buttons), = scenario.inputs
    out = output / f"{fighter:02x}-{scenario.name}"
    out.mkdir()
    script = out / "input.txt"
    script.write_text(f"{setup}{START}-{START + hold - 1} {buttons}\n", encoding="ascii")
    end = START + hold + RECOVERY
    log = out / "probe.tsv"
    run_native(script, end, [], out / "native",
               player=candidate / "build" / "KOF 2003.exe", rom_path=candidate / "roms",
               runner=clean_native_run, verify=False,
               environment={"KOF_NATIVE_PROBE": push_probe_spec(), "KOF_NATIVE_PROBE_LOG": str(log),
                            "KOF_NATIVE_PROBE_FIRST": str(START - 1), "KOF_ROUTE_F_REPLAY": ""})
    trace = read_push_frames(log.read_text(encoding="ascii"), START - 1, end - 1)
    before = trace[0]
    if before.p1_state_action or before.p2_state_action or before.p1_held or before.p2_held:
        raise ValueError("match did not start from both sides' Standing Idle")
    if any(not row.live or row.p1_fighter != fighter for row in trace):
        raise ValueError("expected fighter or live round missing")
    expected = (held_mask(buttons, "P1"), held_mask(buttons, "P2"))
    if ([(row.p1_held, row.p2_held) for row in trace[1:1 + hold]] != [expected] * hold
            or trace[-1].p1_held or trace[-1].p2_held):
        raise ValueError("native input did not match the scripted frames")
    return assess_push(scenario.name, trace, hold)


def replay(fighter, scenario, setup, candidate, output, crouch_reference, walk_speed, stock):
    if scenario.name in PUSH_SCENARIOS:
        return replay_push(fighter, scenario, setup["P1"], candidate, output)
    if scenario.name in ("ko-p1", "ko-p2"):
        side_name = "P1" if scenario.name == "ko-p1" else "P2"
        return replay_ko(fighter, side_name, setup[side_name], candidate, output)
    side_name = "P2" if scenario.name.endswith("-p2") else "P1"
    side = SIDES[side_name]
    out = output / f"{fighter:02x}-{scenario.name}"
    out.mkdir()
    script = out / "input.txt"
    tick = START
    lines = [setup[side_name]]
    expected = []
    for count, buttons in scenario.inputs:
        if buttons:
            lines.append(f"{tick}-{tick + count - 1} {buttons}\n")
        expected.extend([held_mask(buttons, side_name)] * count)
        tick += count
    script.write_text("".join(lines), encoding="ascii")
    log = out / "probe.tsv"
    run_native(script, tick + RECOVERY, [], out / "native",
               player=candidate / "build" / "KOF 2003.exe", rom_path=candidate / "roms",
               runner=clean_native_run, verify=False,
               environment={"KOF_NATIVE_PROBE": probe_spec(side_name), "KOF_NATIVE_PROBE_LOG": str(log),
                            "KOF_NATIVE_PROBE_FIRST": str(START - 1), "KOF_ROUTE_F_REPLAY": ""})
    trace = read_frames(log.read_text(encoding="ascii"), START - 1, tick + RECOVERY - 1)
    before = trace[0]
    if before.state_action or before.held or before.pos_y or before.active != side.objects[0]:
        raise ValueError(f"match did not start from the imported {side_name}'s Standing Idle")
    if any(not row.live or row.fighter != fighter for row in trace):
        raise ValueError("expected fighter or live round missing")
    if scenario.name != "quick-shift" and any(row.active != side.objects[0] for row in trace):
        raise ValueError("active fighter changed during the incident")
    if scenario.name == "quick-shift" and not before.stocks:
        raise ValueError("Quick Shift requires at least one initial stock")
    if [row.held for row in trace[1:1 + len(expected)]] != expected:
        raise ValueError("native input did not match the scripted frames")
    if trace[-1].held:
        raise ValueError("native input remained held after release")
    return assess(scenario.name, trace, crouch_reference, walk_speed=walk_speed, stock=stock)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--svc-program", type=Path, default=SVC_PROGRAM)
    parser.add_argument("--stock-program", type=Path, default=STOCK_PROGRAM)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--scenario", choices=[s.name for s in scenarios(FIGHTERS[0x30])],
                        help="replay just this scenario for all three fighters")
    args = parser.parse_args(argv)
    candidate, output, program, stock_program = (p.resolve() for p in (
        args.candidate, args.output, args.svc_program, args.stock_program))
    if not all(p.is_relative_to(PRIVATE.resolve()) for p in (candidate, output, program, stock_program)):
        parser.error("candidate, output and reference programs must be under private/")
    if args.workers < 1:
        parser.error("--workers must be positive")
    try:
        setup = {
            fighter: {
                "P1": match_setup(candidate / f"round-intro-{fighter:02x}.txt", side="P1"),
                "P2": match_setup(candidate / f"round-intro-{P2_SETUP_SLOT[fighter]:02x}.txt", side="P2"),
            }
            for fighter in FIGHTERS
        }
        poses, walk_speeds = svc_references(program)
        stock = None
        if args.scenario is None or args.scenario.partition("-")[0] in ("run", "backstep"):
            from kof_compiler import stock_ground_motion
            stock = stock_ground_motion(stock_program.read_bytes())
        output.mkdir(parents=True, exist_ok=True)
        run_dir = Path(mkdtemp(prefix="replay-", dir=output))
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    print(f"Replay logs: {run_dir}", flush=True)

    def run(job):
        fighter, scenario = job
        try:
            return replay(fighter, scenario, setup[fighter], candidate, run_dir, poses[fighter], walk_speeds[fighter], stock)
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
