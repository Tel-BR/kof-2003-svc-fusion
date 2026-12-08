"""Replay the Trio's reported control failures on a probe-enabled native candidate."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from itertools import accumulate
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
KO_HITS = 10
KO_HIT_PERIOD = 68  # frames from one standing-C swing to the next
KO_WALK_IN_FRAMES = 34
KO_REPLACEMENT_FRAMES = 150  # after a lethal swing: the fall, the teammate's entry and its first control
KO_STUN_DRAIN_FRAMES = {3: 100, 6: 100, 8: 100}  # extra wait before the swing that follows the Nth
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

# Jumps (ticket 04). Each jump follows the donor's SVC arc (svc_jump_arc) and the hop and hyper
# hop, which SVC lacks, KOF 2003's rules (kof_hop_arc); takeoff and landing take stock timing.
# A jump is the optional hyper crouch, the prejump, one takeoff frame still on the ground in the
# normal air state, the airborne frames up to touchdown (y = 0, still airborne) and the landing.
JUMP_KINDS = ("jump", "hop", "hyper", "hyperhop")
JUMP_DIRECTIONS = {"n": 0, "f": 1, "b": -1}
# Neutral air state, (rise, fall) actions and landing state and actions, in n/f/b order.
JUMP_ROWS = {
    "jump": (0x00B, ((0x004, 0x005), (0x008, 0x009), (0x00C, 0x00D)), 0x017, (0x006, 0x00A, 0x00E)),
    "hop": (0x00E, ((0x028, 0x029), (0x02C, 0x02D), (0x030, 0x031)), 0x01A, (0x02A, 0x02E, 0x032)),
    "hyperhop": (0x011, ((0x01C, 0x01D), (0x020, 0x021), (0x024, 0x025)), 0x01D, (0x01E, 0x022, 0x026)),
    "hyper": (0x014, ((0x010, 0x011), (0x014, 0x015), (0x018, 0x019)), 0x020, (0x012, 0x016, 0x01A)),
}
PREJUMP_STATE = 0x008       # every prejump plays action $003 and takes off in the normal air state
PREJUMP_ACTION = 0x003
TAKEOFF_STATE = 0x00B      # the frame the prejump hands over to the air state
HYPER_CROUCH = (0x004, 0x033)
JUMP_SETTLE_FRAMES = 6
# Walk frames before a jump (negative: away from the opponent) so the jump meets neither the
# opponent nor the 256 px limit: hyper jumps travel up to 179 px, back jumps start from 160 px.
JUMP_ROOM = {("hyper", "f"): -30, ("hyperhop", "f"): -15, ("jump", "b"): 20, ("hop", "b"): 10,
             ("hyper", "b"): 40, ("hyperhop", "b"): 25}
ONE_PIXEL = 0x10000
SVC_ARC_TOLERANCE = 0x1000  # 8.8 commands play SVC's 16.16 arc within 1/16 px (Chun-Li: 1/32)
HOP_RISE_RATIO = (3, 4)
HYPER_SPEED_RATIO = (3, 2)
# Jumping over and into the opponent (ticket 04), against stock KOF 2003 in MAME 0.289. Ash walks
# to a 36.7 px gap and a forward jump crosses the opponent; both turn and he lands 55.9 px beyond.
# From a 98.4 px gap his forward jump, which travels 82.6 px, comes down on the opponent's front:
# it drives the opponent 16 px along and both rest at 31.73 px. Each imported fighter starts the
# second scenario 16 px farther away than its own jump travels.
JUMP_PAIR_SCENARIOS = ("jump-over", "jump-into")
JUMP_PAIR_REST_FRAMES = 10
AIR_SWITCH_CHORDS = {"up-bc": ("b", "c"), "up-cd": ("c", "d")}
# Ground normals (Basic Combat 05). Each button is tapped from the round-start gap, where every
# normal is far, and after walking to stock Ash's 36.7 px jump-over gap, where standing normals
# are close and every normal connects; crouching normals hold down until crouched first. KOF's own
# dispatch picks the state (INPUT_SCAN $024D26/$024D36, far when $024C92 finds |dx| at or past
# the attacker's distance): close A $040, far A $041, crouching A $042, then B, C and D.
NORMAL_BUTTONS = "abcd"
NORMAL_KINDS = ("far", "close", "crouch", "crouch-close")
NORMAL_STATES = {(posture, button): 0x040 + 3 * number + offset
                 for number, button in enumerate(NORMAL_BUTTONS)
                 for offset, posture in enumerate(("close", "far", "crouch"))}
NORMAL_SETTLE_FRAMES = JUMP_SETTLE_FRAMES
NORMAL_CROUCH_FRAMES = 10  # past stand-to-crouch $004, whose scan still picks standing normals
# INPUT_SCAN picks the crouching table when down is held as it processes the buffered press
# (`btst #1,1(a0)` at $024B80/$024BEE), a frame after the press, so down stays held with it.
NORMAL_CROUCH_PRESS_FRAMES = 3
# A step boundary may move by one frame where the state starts or ends. A hit freezes the
# attacker for the hit stop, which lengthens the steps from the hit on by at most this much.
NORMAL_TIMING_TOLERANCE = 1
NORMAL_HIT_STOP_MAX = 20
# Aerial normals (Basic Combat 06): states $04C..$057 (A, B, C, D x neutral, forward, back),
# handled by $025BDC indexing $025CBE (rising) and $025D36 (falling). Touchdown cancels into
# state $017 (H_JUMP_LAND, action $006) for stock.landing_frames frames.
if str(Path(__file__).resolve().parents[1] / "import_slot") not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import_slot"))
from kof_compiler import AERIAL_NORMAL_LAYOUT  # noqa: E402

_DIR_SIGN_TO_KEY = {0: "n", 1: "f", -1: "b"}
AERIAL_NORMAL_STATES = {
    (_DIR_SIGN_TO_KEY[dir_sign], button.lower()): state
    for state, button, _, dir_sign, _, _, _ in AERIAL_NORMAL_LAYOUT
}
# Verified SVC aerial normal animation pairs (rise, fall) per state.
SVC_AERIAL_NORMAL_ANIMS = {
    state: svc_anims for state, _, _, _, _, svc_anims, _ in AERIAL_NORMAL_LAYOUT
}
# KOF 2003 $025CBE (rise) and $025D36 (fall) action tables per state and jump kind.
AERIAL_NORMAL_ACTIONS = {
    state: {
        "jump": (acts[0], acts[1]),
        "hop": (acts[2], acts[3]),
        "hyperhop": (acts[4], acts[4]),
        "hyper": (acts[5], acts[5]),
    }
    for state, _, _, _, _, _, acts in AERIAL_NORMAL_LAYOUT
}
AIR_SWITCH_BUTTONS = {"up-bc": "b", "up-cd": "c"}
# Dedicated early (prejump instant-air + early-rise hop) and late (near-landing descent) cases.
AIR_TIMING_CASES = (
    ("air-early-n-b", "jump", "n", "b", "early_prejump"),
    ("air-early-f-c", "jump", "f", "c", "early_prejump"),
    ("air-early-hop-f-a", "hop", "f", "a", "early_hop"),
    ("air-late-n-b", "jump", "n", "b", "late"),
    ("air-late-f-c", "jump", "f", "c", "late"),
    ("air-late-hop-b-a", "hop", "b", "a", "late"),
)
AIR_TIMING_SPEC = {name: (kind, direction, button, mode) for name, kind, direction, button, mode in AIR_TIMING_CASES}
AIR_LAND_STATE = 0x017
AIR_LAND_ACTION = 0x006

# Standing, crouching and air hit reactions (Basic Combat 07).
# Each entry maps base scenario name -> (allowed_states, expected_actions, next_state, min_pushback_px, air_land_actions).
HIT_REACTION_SPECS = {
    "hit": (frozenset({0x0E2, 0x0E8}), frozenset({0x182, 0x188}), 0x000, 20.0, ()),
    "hit-light": (frozenset({0x0E0, 0x0E6}), frozenset({0x180, 0x186}), 0x000, 10.0, ()),
    "hit-from-air": (frozenset({0x0F0}), frozenset({0x190}), 0x000, 10.0, ()),
    "hit-crouch": (frozenset({0x0EE}), frozenset({0x18E}), 0x005, 20.0, ()),
    "hit-crouch-light": (frozenset({0x0EC}), frozenset({0x18C}), 0x005, 10.0, ()),
    "hit-air": (frozenset({0x122}), frozenset({0x216}), 0x000, 25.0, (0x217,)),
    "hit-hop-air": (frozenset({0x123}), frozenset({0x218}), 0x000, 25.0, (0x219,)),
}
HIT_EXIT_FORBIDDEN_D8 = 0x08000001  # +$D8 bit 3 (hitstop active) | +$DB bit 0 (hitstun lock)
HIT_EXIT_FORBIDDEN_OBJ = 0x00000200  # +$0E bit 1 (step freeze)
AIR_HIT_LAND_FRAMES = 3

# Knockdown, wake-up, safe-fall and dizzy (Basic Combat 08).
# Each entry maps base scenario name -> (allowed_kd_states, required_action_sets, next_state, next_action, min_pushback_px, settle_frames).
KNOCKDOWN_GROUND_FRAMES = 9   # KOF 2003 unanimous face-up ground settle ($212, $1A0, $1F4)
KNOCKDOWN_SPECS = {
    "kd-sweep": (frozenset({0x120}), ((0x210,), (0x211,), (0x212,)), 0x0D7, 0x059, 15.0, KNOCKDOWN_GROUND_FRAMES),
    "kd-air": (frozenset({0x0FA, 0x0FC, 0x100, 0x10C}),
               ((0x19E, 0x1A4, 0x1B0, 0x1D4), (0x19F, 0x1A5, 0x1B1, 0x1D5), (0x1A0, 0x1A6, 0x1B2, 0x1D6)),
               0x0D7, 0x059, 25.0, KNOCKDOWN_GROUND_FRAMES),
    "kd-hard": (frozenset({0x0FA, 0x0FE, 0x10C, 0x116}),
                ((0x19E, 0x1AA, 0x1D4, 0x1F2), (0x19F, 0x1AB, 0x1D5, 0x1F3), (0x1A0, 0x1AC, 0x1D6, 0x1F4)),
                0x0D7, 0x059, 25.0, KNOCKDOWN_GROUND_FRAMES),
    "kd-red-kick": (frozenset({0x0F7}), ((0x198,), (0x199,)), 0x0D6, 0x05A, 0.0, 21),
    "kd-air-slam": (frozenset({0x11C}), ((0x205,), (0x206,), (0x207,)), 0x0D7, 0x059, 15.0, 17),
    "kd-safe-fall": (frozenset({0x120}), ((0x210,),), 0x0D5, 0x056, 20.0, None),
}
KNOCKDOWN_P1_ONLY = frozenset({"kd-red-kick", "kd-air-slam"})
KNOCKDOWN_RECOVERY = 180
DIZZY_STUN_BIT_DC = 0x00200000  # +$DD bit 5 (post-stun / dizzy immunity active)
DIZZY_HITS = 9
DIZZY_HIT_PERIOD = 68
DIZZY_MIN_LOOP_FRAMES = 150
DIZZY_RECOVERY = 360
# Received grabs (ticket 13): stock KOF 2003 throw victims. The stock opponent's close forward+C or
# forward+D throw holds the victim on the attacker's choreography, throws it and it wakes up face-up.
# P1 is thrown by P2 Kyo ($17C/$17D: $28C 72f, then $1C3 and $1C4, wake-up); P2 by P1 Iori ($17E/$17F:
# $28E 38f, then knockdown $0FA and wake-up). (base, side) -> (victim state, held action, held frames,
# follow-up actions in the victim state, knockdown state before the wake-up or None, next state after the
# grab: $0D7 wake-up, or $000 for a grab that releases the victim standing).
# Command grabs (P2 side only, against P1 Iori): 632146+A -> $20A ($31A 45f, $328, no damage, then $000);
# 63214+B -> $209 ($319 36f, then $220/$221/$222 and wake-up). Stock references from the ticket 13 inventory.
GRAB_SPECS = {
    ("grab-c", "P1"): (0x17C, 0x28C, 72, (0x1C3, 0x1C4), None, 0x0D7),
    ("grab-d", "P1"): (0x17D, 0x28C, 72, (0x1C3, 0x1C4), None, 0x0D7),
    ("grab-c", "P2"): (0x17E, 0x28E, 38, (), 0x0FA, 0x0D7),
    ("grab-d", "P2"): (0x17F, 0x28E, 38, (), 0x0FA, 0x0D7),
    ("cmd-grab-a", "P2"): (0x20A, 0x31A, 45, (0x328,), None, 0x000),
    ("cmd-grab-b", "P2"): (0x209, 0x319, 36, (0x220, 0x221, 0x222), None, 0x0D7),
}
GRAB_BASES = ("grab-c", "grab-d")
COMMAND_GRABS = {"cmd-grab-a": ("6 3 2 1 4 6", "a"), "cmd-grab-b": ("6 3 2 1 4", "b")}
# Throw escape: the victim taps back + the throw's button inside the escape window (stock: 5-20f after
# the throw input) and plays $0D0 (C) / $0D1 (D), action $05D for 32 frames, with no damage, then $000.
ESCAPE_SPECS = {"escape-c": (0x0D0, "c"), "escape-d": (0x0D1, "d")}
ESCAPE_ACTION = 0x05D
ESCAPE_FRAMES = 32
ESCAPE_TAP_DELAY = 8
GRAB_NEXT_STATE = 0x0D7
GRAB_NEXT_ACTION = 0x059  # wake-up keeps each fighter's approved SVC $048 timing (ticket 08)
GRAB_RECOVERY = 260
KO_SWEEP_PRE_HITS = 9
KO_SWEEP_SCENARIOS = frozenset({"ko-sweep-p1", "ko-sweep-p2"})
# KO during a throw (ticket 13): chip HP, then the stock opponent's lethal close forward+C. The victim is
# held in its throw state until the lethal frame, then leaves on the KO path (Kyo $17C -> $0DA -> $0DC;
# Iori $17E -> $0FA -> $0DA -> $0DC) to the KO lie-down and the next teammate's entry.
KO_THROW_SCENARIOS = {"ko-throw-p1": 0x17C, "ko-throw-p2": 0x17E}
KO_THROW_WALK_FRAMES = 40
KNOCKDOWN_FALL_STATES = frozenset({*range(0x0F6, 0x122), *range(0x126, 0x12D)})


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


def normal_probe_spec(side_name):
    """probe_spec without +$DC or stocks, plus the opponent's X, fighter and team member 0's HP."""
    side, obj = SIDES[side_name], SIDES[side_name].objects[0]
    other = "P2" if side_name == "P1" else "P1"
    return format_spec((
        Probe(LIVE_FLAG, 1), Probe(side.pointer, 4), Probe(HELD_INPUT[side_name], 1),
        Probe(obj + 0x1E, 2), Probe(obj + 0x20, 4), Probe(obj + 0x24, 4), Probe(obj + 0x28, 4),
        Probe(obj + 0x4B, 1), Probe(obj + 0x64, 2), Probe(obj + 0x0C, 4),
        Probe(obj + 0xD4, 4), Probe(obj + 0xD8, 4),
        Probe(SIDES[other].objects[0] + 0x24, 4), Probe(KO_SIDES[side_name].member0_addr + 0x1C, 2),
        Probe(SIDES[other].objects[0] + 0x1E, 2), Probe(KO_SIDES[other].member0_addr + 0x1C, 2),
    ))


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
    # Walk frames from the 160 px round-start gap to stock Ash's 36.7 px jump-over gap, and to
    # 16 px beyond the fighter's own forward jump travel.
    close_approach_frames: int = 40
    into_approach_frames: int = 12
    # Wait frames after jump/hop input so a late aerial button lands ~6 frames before touchdown.
    late_jump_delay: int = 25
    late_hop_delay: int = 21


FIGHTERS = {
    0x30: Fighter("Guile", svc_table=19, opponent_approach_frames=19,
                   close_approach_frames=40, into_approach_frames=12,
                   late_jump_delay=25, late_hop_delay=21),
    0x31: Fighter("Dhalsim", svc_table=20, opponent_approach_frames=20,
                   close_approach_frames=61, into_approach_frames=15,
                   late_jump_delay=46, late_hop_delay=35),
    # With her SVC body box restored, stock Ash's C first connects at 24 approach frames.
    0x32: Fighter("Chun-Li", svc_table=18, opponent_approach_frames=24,
                   close_approach_frames=37, into_approach_frames=8,
                   late_jump_delay=26, late_hop_delay=23),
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


class NormalFrame(NamedTuple):
    """Frame without +$DC, plus the opponent's fighter and HP (the probe takes 16 values)."""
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
    opp_x: int
    hp: int
    opp_fighter: int
    opp_hp: int

    state = Frame.state
    action = Frame.action
    pose = Frame.pose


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


class PairFrame(NamedTuple):
    tick: int
    live: int
    p1_held: int
    p2_held: int
    p1_fighter: int
    p1_state_action: int
    p1_x: int
    p1_y: int
    p1_facing: int
    p2_state_action: int
    p2_x: int
    p2_facing: int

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


def read_normal_frames(text, first, last):
    rows = read_log(text, len(NormalFrame._fields) - 1)
    if len(text.splitlines()) != len(rows) or list(rows) != list(range(first, last + 1)):
        raise ValueError("incomplete or out-of-order native normals probe")
    return tuple(NormalFrame(tick, *(int(field, 16) for field in cols)) for tick, cols in rows.items())


def read_push_frames(text, first, last):
    rows = read_log(text, len(PushFrame._fields) - 1)
    if len(text.splitlines()) != len(rows) or list(rows) != list(range(first, last + 1)):
        raise ValueError("incomplete or out-of-order native push probe")
    return tuple(PushFrame(tick, *(int(field, 16) for field in cols)) for tick, cols in rows.items())


def read_pair_frames(text, first, last):
    rows = read_log(text, len(PairFrame._fields) - 1)
    if len(text.splitlines()) != len(rows) or list(rows) != list(range(first, last + 1)):
        raise ValueError("incomplete or out-of-order native jump pair probe")
    return tuple(PairFrame(tick, *(int(field, 16) for field in cols)) for tick, cols in rows.items())


def read_ko_frames(text, first, last):
    rows = read_log(text, len(KOFrame._fields) - 1)
    if len(text.splitlines()) != len(rows) or list(rows) != list(range(first, last + 1)):
        raise ValueError("incomplete or out-of-order native KO probe")
    return tuple(KOFrame(tick, *(int(field, 16) for field in cols)) for tick, cols in rows.items())


def assess_ko(side_name, fighter, next_fighter, trace, *, min_ko_tick=None):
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
    if min_ko_tick is not None and ko_row.tick < min_ko_tick:
        return Result("FAIL", f"KO occurred at tick {ko_row.tick} before lethal sweep at tick {min_ko_tick}")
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

    return _assess_ko_lie_and_entry(side_name, next_fighter, trace, lie_idx,
                                    f"KO $0DA ({fall_frames}f) -> ")


def _assess_ko_lie_and_entry(side_name, next_fighter, trace, lie_idx, prefix, *, either_side=False):
    """KO lie-down with the team-change request, hidden body, $03F entry of the next teammate and control."""
    side = SIDES[side_name]
    ko_side = KO_SIDES[side_name]
    incoming_obj = side.objects[1]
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

    signs = (1, -1) if either_side else (ko_side.entry_offset_sign,)
    starts = [lie_row.def_x_px + sign * KO_ENTRY_OFFSET_PX for sign in signs]
    if entry_row.inc_x_px not in starts:
        return Result("FAIL", f"$03F started at X={entry_row.inc_x_px}, expected {' or '.join(map(str, starts))}")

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
    return Result("PASS", f"{prefix}${lie_state:03X} -> $03F (20f) -> $000 -> control (f21)")


def assess_ko_throw(side_name, fighter, next_fighter, trace, victim_state):
    """KO inside a throw: HP reaches 0 in the victim state, the choreography finishes, the KO branch
    (lie-down directly or through a knockdown) leads to the KO lie-down and the next teammate."""
    if any(not row.live for row in trace):
        return Result("FAIL", "round live flag dropped with a teammate still alive")
    ko_idx = next((i for i, row in enumerate(trace) if row.member_flags & 0x80), None)
    if ko_idx is None:
        raise ValueError("opponent attacks never reduced HP to KO")
    # The lethal damage comes during the hold: the victim is in the throw state until the KO frame,
    # where the engine moves it onto the KO path.
    if ko_idx == 0 or trace[ko_idx - 1].def_state != victim_state:
        return Result("FAIL", f"KO did not come while held in the throw state ${victim_state:03X}")
    lie_idx = next((i for i in range(ko_idx + 1, len(trace)) if trace[i].def_state in KO_LIE_STATES), None)
    if lie_idx is None:
        seen = ", ".join(f"${v:03X}" for v in dict.fromkeys(row.def_state for row in trace[ko_idx:]))
        return Result("FAIL", f"KO in ${victim_state:03X} never reached a KO lie-down (states {seen})")
    path = [victim_state, *dict.fromkeys(row.def_state for row in trace[ko_idx:lie_idx])]
    if any(state not in (0x0DA, *KNOCKDOWN_FALL_STATES) for state in path[1:]):
        return Result("FAIL", "KO branch passed through " + ", ".join(f"${v:03X}" for v in path))
    # A thrown body may lie facing away from the thrower, so the teammate may enter from either side,
    # always 320 px from the body.
    return _assess_ko_lie_and_entry(side_name, next_fighter, trace, lie_idx,
                                    "KO in " + " -> ".join(f"${v:03X}" for v in path) + " -> ", either_side=True)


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


# Installed MUGEN run cycles: fighter slot -> (distinct poses, frames each pose holds).
MUGEN_RUN_POSES = {0x30: (8, 3), 0x32: (6, 4)}


def assess_run(name, trace, stock, *, mugen_run=None):
    sign = -1 if name.endswith("-p2") else 1
    run_speed = stock.run_speed << 8
    running = [(previous, row) for previous, row in zip(trace, trace[1:]) if row.state == 0x023]
    if tuple(dict.fromkeys(row.action for _, row in running)) != RUN_ACTIONS:
        return Result("FAIL", "run did not complete start, held loop and stop")
    loop = []
    for previous, row in running:
        in_loop = row.action == RUN_ACTIONS[1]
        if in_loop:
            loop.append(row)
        expected = sign * run_speed if in_loop else 0
        displacement = signed32(row.pos_x - previous.pos_x)
        if displacement != expected or row.pos_y:
            return Result("FAIL", f"run action ${row.action:03X} moved {displacement / 65536:+.4f} px, "
                                  f"expected {expected / 65536:+.4f} px on the ground")
    if len(loop) < 6:
        return Result("FAIL", f"run loop lasted only {len(loop)} frames")
    if mugen_run:
        count, ticks = mugen_run
        if len(loop) < 25:
            return Result("FAIL", f"MUGEN run needs a full 24-frame loop and restart, saw {len(loop)} frames")
        poses = [row.pose for row in loop]
        cycle = poses[:24:ticks]
        if len(set(cycle)) != count or any(pose != cycle[tick // ticks % count] for tick, pose in enumerate(poses)):
            return Result("FAIL", f"MUGEN run needs {count} poses held for {ticks} frames each, "
                                  f"saw {len(set(poses))} poses")
        if any(row.pose_word & 0x2000 or row.object_flags & 0x80 for row in loop):
            return Result("FAIL", "MUGEN run pose was flipped vertically or culled")
    if trace[-1].state_action or trace[-1].pos_x != running[-1][1].pos_x:
        return Result("FAIL", "run did not stop at Standing Idle")
    return Result("PASS", f"run {sign * run_speed / 65536:+.4f} px/frame for {len(loop)} frames, then Standing Idle")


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


@dataclass(frozen=True)
class JumpReference:
    """The donor's walk speed and jump (SVC_JUMP_TABLE), all 16.16."""
    walk: int
    rise: int
    gravity: int
    use_king_hop: bool = False


def jump_scenario(name):
    """(kind, direction) of a jump scenario name, or None. "up" is the neutral jump."""
    base = name[:-3] if name.endswith("-p2") else name
    if base == "up":
        return "jump", "n"
    if "-repress-" in base:
        head, _, tail = base.partition("-repress-")
        if tail != "direction":
            return None
        base = head
    kind, _, direction = base.partition("-")
    if kind in JUMP_KINDS and direction in JUMP_DIRECTIONS and base != "jump-n":
        return kind, direction
    return None


def svc_jump_arc(rise, gravity):
    """SVC's arc: heights and steps per frame to touchdown; the apex frame steps twice."""
    y, speed, heights, strides, turned = 0, rise, [], [], False
    while len(heights) < 1000:
        y, speed, stride = y + speed, speed - gravity, 1
        if not turned and speed < 0:
            turned = True
            y, speed, stride = y + speed, speed - gravity, 2
        strides.append(stride)
        heights.append(max(y, 0))
        if y <= 0:
            return heights, strides
    raise ValueError("the donor jump never lands")


def kof_hop_arc(launch, gravity, fall_rise):
    """A stock KOF 2003 arc: heights to touchdown and the frames before the fall action."""
    y, pending, heights, turn = 0, 0, [], None
    while len(heights) < 1000:
        if not heights:
            speed = (launch << 8) - gravity // 2
        elif turn is None and pending < 0x10000:
            turn = len(heights)
            speed = (fall_rise << 8) - gravity // 2
        else:
            speed = pending
        y, pending = y + speed, speed - gravity
        heights.append(max(y, 0))
        # Airborne only while the pixel height is positive ($27A1C); only a negative height is
        # cleared ($271E4), so a hop can land, and stay, inside the first pixel.
        if y < ONE_PIXEL:
            return heights, turn
    raise ValueError("the hop never lands")


def expected_jump(kind, direction, reference, stock):
    """Per-frame (state, action, height, horizontal steps) from the first jump frame to the landing."""
    index = list(JUMP_DIRECTIONS).index(direction)
    air, actions, land, landings = JUMP_ROWS[kind]
    rise_action, fall_action = actions[index]
    gravity = reference.gravity
    if kind in ("jump", "hyper"):
        heights, strides = svc_jump_arc(reference.rise, gravity)
        rise_frames = next(t for t in range(1, len(heights)) if reference.rise - gravity * t < 0x10000)
    else:
        if reference.use_king_hop:
            hop, gravity = stock.king_hop
        else:
            launch = (reference.rise + gravity // 2 + 0x7F) >> 8
            hop = launch * HOP_RISE_RATIO[0] // HOP_RISE_RATIO[1]
        heights, rise_frames = kof_hop_arc(hop, gravity, stock.fall_rise)
        strides = [1] * len(heights)
    rows = [(*HYPER_CROUCH, 0, 0)] if kind in ("hyper", "hyperhop") else []
    rows += [(PREJUMP_STATE + index, PREJUMP_ACTION, 0, 0)] * stock.prejump_frames
    rows.append((TAKEOFF_STATE + index, PREJUMP_ACTION, 0, 0))
    rows += [(air + index, rise_action if frame < rise_frames else fall_action, y, stride)
             for frame, (y, stride) in enumerate(zip(heights, strides))]
    # The landing keeps whatever height the touchdown left.
    rows += [(land + index, landings[index], heights[-1], 0)] * stock.landing_frames
    return rows


def jump_speed(kind, reference):
    """Horizontal 16.16 speed per step: the donor walk, or KOF's hyper rule on its 8.8 value."""
    if reference.walk & 0xFF:
        raise ValueError("the donor walk speed is not an 8.8 value")
    walk = reference.walk >> 8
    if kind in ("hyper", "hyperhop"):
        walk = walk * HYPER_SPEED_RATIO[0] // HYPER_SPEED_RATIO[1]
    return walk << 8


def assess_jump(name, trace, reference, stock):
    """The jump plays its expected states, heights and horizontal steps, then stands still."""
    kind, direction = jump_scenario(name)
    expected = expected_jump(kind, direction, reference, stock)
    sign = JUMP_DIRECTIONS[direction] * (-1 if name.endswith("-p2") else 1)
    speed = sign * jump_speed(kind, reference)
    tolerance = SVC_ARC_TOLERANCE if kind in ("jump", "hyper") else 0
    start = next((i for i, row in enumerate(trace) if i and (row.state, row.action) == expected[0][:2]), None)
    if start is None:
        return Result("FAIL", f"no {kind} started (expected ${expected[0][0]:03X}/${expected[0][1]:03X})")
    window = trace[start:start + len(expected)]
    after = trace[start + len(expected):]
    if len(window) < len(expected) or not after:
        return Result("FAIL", f"the {kind} did not finish inside the probe")
    for frame, (row, (state, action, height, stride)) in enumerate(zip(window, expected)):
        if (row.state, row.action) != (state, action):
            return Result("FAIL", f"frame {frame}: ${row.state:03X}/${row.action:03X}, "
                                  f"expected ${state:03X}/${action:03X}")
        if abs(signed32(row.pos_y) - height) > tolerance:
            return Result("FAIL", f"frame {frame}: height {signed32(row.pos_y) / 65536:.4f} px, "
                                  f"expected {height / 65536:.4f}")
        step = signed32(row.pos_x - trace[start + frame - 1].pos_x)
        if step != speed * stride:
            return Result("FAIL", f"frame {frame}: moved {step / 65536:+.4f} px, "
                                  f"expected {speed * stride / 65536:+.4f}")
    if after[0].state_action:
        return Result("FAIL", f"landing went to ${after[0].state:03X}/${after[0].action:03X}, not Standing Idle")
    if any((row.pos_x, row.pos_y) != (after[0].pos_x, window[-1].pos_y) for row in after):
        return Result("FAIL", "fighter kept moving after the landing")
    air_state = JUMP_ROWS[kind][0] + list(JUMP_DIRECTIONS).index(direction)
    air = sum(1 for row in expected if row[0] == air_state)
    peak = max(row[2] for row in expected) / 65536
    if reference.use_king_hop and kind in ("hop", "hyperhop"):
        heights = [signed32(row.pos_y) for row in window if row.state == air_state]
        visible_air = sum(height >= ONE_PIXEL for height in heights)
        if visible_air != 25 or not 50 <= max(heights) / ONE_PIXEL < 51:
            return Result("FAIL", "Chun-Li's hop differs from King's 25-frame, 50 px stock reference")
    travel = signed32(window[-1].pos_x - trace[start - 1].pos_x) / 65536
    return Result("PASS", f"{kind}-{direction}: {stock.prejump_frames}+1 takeoff, {air} air frames, "
                          f"peak {peak:.2f} px, {travel:+.2f} px, {stock.landing_frames} landing")


def assess_jump_pair(name, trace):
    """Jumping over the opponent crosses it and both turn; landing on its front drives it to contact."""
    before = trace[0]
    takeoff = next((i for i, row in enumerate(trace) if row.p1_y), None)
    if takeoff is None:
        return Result("FAIL", "P1 never left the ground")
    start_gap, rest = trace[takeoff - 1].gap, trace[-JUMP_PAIR_REST_FRAMES:]
    if any(row.p1_state_action or row.p2_state_action for row in rest):
        return Result("FAIL", "the fighters did not return to Standing Idle")
    # A landing may keep a remainder inside the first pixel (see kof_hop_arc).
    if rest[0].p1_y >= ONE_PIXEL or any((row.p1_x, row.p2_x, row.p1_y) != (rest[0].p1_x, rest[0].p2_x, rest[0].p1_y)
                                        for row in rest):
        return Result("FAIL", "the fighters kept moving after the jump")
    gap = rest[-1].gap
    crossed = (gap < 0) != (start_gap < 0)
    if name == "jump-over":
        if not crossed:
            return Result("FAIL", f"the jump did not cross the opponent (gap {start_gap:.2f} -> {gap:.2f} px)")
        if abs(gap) < PUSH_CONTACT_PX - PUSH_REST_SLACK_PX:
            return Result("FAIL", f"landed {abs(gap):.2f} px beyond the opponent, inside push contact")
        if rest[-1].p1_facing == before.p1_facing or rest[-1].p2_facing == before.p2_facing:
            return Result("FAIL", "the fighters did not turn to face each other")
        return Result("PASS", f"crossed from {start_gap:.2f} px to {gap:.2f} px, both turned")
    if crossed:
        return Result("FAIL", f"the jump crossed the opponent (gap {start_gap:.2f} -> {gap:.2f} px)")
    pushed = abs(signed32(rest[-1].p2_x - trace[takeoff - 1].p2_x)) / 65536
    if pushed < PUSH_MIN_DISPLACEMENT_PX:
        return Result("FAIL", f"the opponent moved {pushed:.2f} px, expected a push of {PUSH_MIN_DISPLACEMENT_PX}+ px")
    if not PUSH_CONTACT_PX - PUSH_REST_SLACK_PX < gap <= PUSH_CONTACT_PX:
        return Result("FAIL", f"rest gap {gap:.2f} px, outside the stock {PUSH_CONTACT_PX} px contact")
    return Result("PASS", f"drove the opponent {pushed:.2f} px, rest gap {gap:.2f} px")


@dataclass(frozen=True)
class NormalTarget:
    action: int
    durations: tuple[int, ...]   # the compiled script's step durations (the SVC frames)
    damage: int                  # adapted KOF base damage
    losses: dict                 # stock defence -> (least, most) HP one hit takes
    near: int                    # px from the attacker's centre to its nearest active attack box edge


@dataclass(frozen=True)
class AerialNormalTarget:
    actions: dict                # jump kind -> (rise_action, fall_action)
    durations: tuple[int, ...]   # the compiled script's step durations (the SVC frames)
    damage: int                  # adapted KOF base damage
    losses: dict                 # stock defence -> (least, most) HP one hit takes
    active_step: int = 0         # first step index carrying an active attack box


@dataclass(frozen=True)
class NormalReference:
    targets: dict                # imported slot -> state -> NormalTarget
    defences: dict               # stock fighter -> +$2D defence
    rears: dict                  # stock fighter -> px its idle hurtboxes reach behind its centre
    aerial_targets: dict = None  # imported slot -> state -> AerialNormalTarget


def aerial_normal_scenario(name):
    """(kind, direction, button, require_hit, timing_mode) of an aerial normal scenario, or None."""
    base = name[:-3] if name.endswith("-p2") else name
    if base in AIR_TIMING_SPEC:
        kind, direction, button, mode = AIR_TIMING_SPEC[base]
        return kind, direction, button, False, mode
    if base in AIR_SWITCH_BUTTONS:
        return "jump", "n", AIR_SWITCH_BUTTONS[base], False, "standard"
    if "-repress-" in base:
        head, _, button = base.partition("-repress-")
        kind, _, direction = head.partition("-")
        if kind in JUMP_KINDS and direction in JUMP_DIRECTIONS and button in NORMAL_BUTTONS and len(button) == 1:
            return kind, direction, button, False, "standard"
        return None
    parts = base.split("-")
    if len(parts) == 4 and parts[0] == "air" and parts[1] in JUMP_KINDS and parts[2] in JUMP_DIRECTIONS and parts[3] in NORMAL_BUTTONS and len(parts[3]) == 1:
        return parts[1], parts[2], parts[3], False, "standard"
    if len(parts) == 4 and parts[0] == "air" and parts[1] == "hit" and parts[2] in JUMP_DIRECTIONS and parts[3] in NORMAL_BUTTONS and len(parts[3]) == 1:
        return "jump", parts[2], parts[3], True, "standard"
    return None


def aerial_normal_inputs(kind, direction, button, side_name, fighter, *, require_hit=False, mode="standard"):
    prefix = "p2" if side_name == "P2" else ""
    opp_prefix = "" if side_name == "P2" else "p2"
    toward = "p2left" if side_name == "P2" else "right"
    away = "p2right" if side_name == "P2" else "left"
    opp_toward = "right" if side_name == "P2" else "p2left"
    btn = prefix + button
    held = {"n": "", "f": toward, "b": away}[direction]
    up = "+".join(part for part in (prefix + "up", held) if part)
    if mode == "early_prejump":
        # Press the button on prejump frame +2 (while +$DF bit 3 is set) to verify instant-air launch.
        room = ((18, away), (JUMP_SETTLE_FRAMES, "")) if direction == "f" else ()
        return (*room, (2, up), (1, f"{up}+{btn}"), (5, up))
    if mode == "early_hop":
        # Tap hop, then press on the very first airborne frame (+6 after hop tap, rising).
        room = ((18, away), (JUMP_SETTLE_FRAMES, "")) if direction == "f" else ()
        return (*room, (1, up), (5, ""), (1, btn))
    if mode == "late":
        # Press ~6 frames before touchdown (falling, vy < 0) to verify the fall action and landing cut.
        delay = fighter.late_hop_delay if kind == "hop" else fighter.late_jump_delay
        return (*jump_inputs(kind, direction, side_name), (delay, ""), (1, btn))
    if require_hit:
        # Approach into the normal's measured horizontal/vertical reach, then normal-jump and press
        # the button. Anti-air normals whose boxes stay above a standing opponent's head (Chun-Li
        # neutral j.C y>=118 px, Dhalsim j.D y>=111 px) jump the opponent so contact happens midair.
        if fighter.svc_table == 20:  # Dhalsim: 56f floaty jump, stretched reach (x=52..157 px)
            if button == "d":
                # Anti-air j.D (y_rel=111..145, x=111..157): Dhalsim descends to y~40 while opponent jumps.
                setup = {
                    "n": ((12, toward), (JUMP_SETTLE_FRAMES, "")),
                    "f": ((28, away), (JUMP_SETTLE_FRAMES, "")),
                    "b": ((55, toward), (JUMP_SETTLE_FRAMES, "")),
                }[direction]
                return (*setup, (8, up), (18, ""), (8, opp_prefix + "up"), (8, ""), (1, btn))
            if direction == "f":
                setup = {"a": (), "b": ((16, away), (JUMP_SETTLE_FRAMES, "")),
                         "c": ((16, away), (JUMP_SETTLE_FRAMES, ""))}[button]
                delay = 32 if button == "b" else 28
                return (*setup, (8, up), (delay, ""), (1, btn))
            approach = {"a": 42, "b": 20, "c": 20}[button] + (18 if direction == "b" else 0)
            jump_chord = f"{up}+{opp_toward}" if direction == "b" else up
            walk_opp = ((28, opp_toward),) if direction == "b" else ((28, ""),)
            return ((approach, toward), (JUMP_SETTLE_FRAMES, ""), (8, jump_chord), *walk_opp, (1, btn))
        if fighter.svc_table == 18:  # Chun-Li: neutral j.C is anti-air (y>=118 px); f/b j.C is high (y>=84 px)
            if direction == "n" and button == "c":
                # Anti-air neutral j.C (y_rel=118..130): Chun-Li descends to y~35 while opponent jumps.
                return ((fighter.close_approach_frames, toward), (JUMP_SETTLE_FRAMES, ""),
                        (8, up), (6, ""), (8, opp_prefix + "up"), (4, ""), (1, btn))
            if direction == "f":
                delay = 22 if button == "c" else 16
                return ((fighter.into_approach_frames, toward), (JUMP_SETTLE_FRAMES, ""), (8, up), (delay, ""), (1, btn))
            if direction == "b":
                delay = 22 if button == "c" else 16
                return ((fighter.close_approach_frames, toward), (JUMP_SETTLE_FRAMES, ""),
                        (8, f"{up}+{opp_toward}"), (delay, opp_toward), (1, f"{btn}+{opp_toward}"), (12, opp_toward))
            return ((fighter.close_approach_frames, toward), (JUMP_SETTLE_FRAMES, ""), (8, up), (16, ""), (1, btn))
        # Guile
        if direction == "f":
            return ((fighter.into_approach_frames, toward), (JUMP_SETTLE_FRAMES, ""), (8, up), (16, ""), (1, btn))
        if direction == "b":
            return ((fighter.close_approach_frames, toward), (JUMP_SETTLE_FRAMES, ""),
                    (8, f"{up}+{opp_toward}"), (16, opp_toward), (1, btn))
        return ((fighter.close_approach_frames, toward), (JUMP_SETTLE_FRAMES, ""), (8, up), (16, ""), (1, btn))
    base_jump = jump_inputs(kind, direction, side_name)
    if kind == "hop":
        delay = 7
    elif kind == "hyperhop":
        delay = 7 if direction == "n" else 2
    else:
        delay = 4
    return (*base_jump, (delay, ""), (1, btn))


def aerial_normal_scenarios(fighter):
    for suffix, side_name in (("", "P1"), ("-p2", "P2")):
        for kind in JUMP_KINDS:
            for direction in JUMP_DIRECTIONS:
                for button in NORMAL_BUTTONS:
                    yield Scenario(
                        f"air-{kind}-{direction}-{button}{suffix}",
                        aerial_normal_inputs(kind, direction, button, side_name, fighter),
                    )
        for direction in JUMP_DIRECTIONS:
            for button in NORMAL_BUTTONS:
                yield Scenario(
                    f"air-hit-{direction}-{button}{suffix}",
                    aerial_normal_inputs("jump", direction, button, side_name, fighter, require_hit=True),
                )
        for case_name, kind, direction, button, mode in AIR_TIMING_CASES:
            yield Scenario(
                f"{case_name}{suffix}",
                aerial_normal_inputs(kind, direction, button, side_name, fighter, mode=mode),
            )


def assess_aerial_normal(name, trace, targets, defences, stock):
    """The airborne button plays the measured aerial normal, hits for adapted damage when in reach, and lands."""
    kind, direction, button, require_hit, mode = aerial_normal_scenario(name)
    index = list(JUMP_DIRECTIONS).index(direction)
    state = AERIAL_NORMAL_STATES[(direction, button)]
    target = targets[state]
    expected_air = JUMP_ROWS[kind][0] + index
    rise_action, fall_action = target.actions[kind]
    if mode in ("early_prejump", "early_hop"):
        allowed_actions = {rise_action}
    elif mode == "late":
        allowed_actions = {fall_action}
    else:
        allowed_actions = {rise_action, fall_action}

    before, *frames = trace
    if any(row.state in (0x008, 0x009, 0x00A) and signed32(row.pos_y) >= ONE_PIXEL for row in frames):
        return Result("FAIL", "airborne jump restarted before landing")

    if mode == "early_prejump":
        prejump_state = 0x008 + index
        entry_idx = next((i for i, row in enumerate(frames) if row.state == prejump_state), None)
        if entry_idx is None:
            return Result("FAIL", f"never entered expected prejump state ${prejump_state:03X}")
    else:
        entry_idx = next((i for i, row in enumerate(frames) if row.state == expected_air), None)
        if entry_idx is None:
            return Result("FAIL", f"never entered expected jump air state ${expected_air:03X}")

    entered = [i for i, row in enumerate(frames) if row.state == state]
    if not entered:
        seen = ", ".join(f"${value:03X}" for value in dict.fromkeys(row.state for row in frames[entry_idx:]))
        return Result("FAIL", f"{button.upper()} never entered ${state:03X} (states {seen})")
    if entered[0] < entry_idx:
        return Result("FAIL", f"entered ${state:03X} before jump start")
    if entered != list(range(entered[0], entered[-1] + 1)):
        return Result("FAIL", f"${state:03X} was interrupted")

    attack = [frames[i] for i in entered]
    if max(signed32(row.pos_y) for row in attack) < ONE_PIXEL:
        return Result("FAIL", f"${state:03X} never lifted off the ground")
    actions_seen = list(dict.fromkeys(row.action for row in attack))
    if len(actions_seen) != 1 or actions_seen[0] not in allowed_actions:
        want = "/".join(f"${a:03X}" for a in sorted(allowed_actions))
        got = ", ".join(f"${a:03X}" for a in actions_seen)
        return Result("FAIL", f"${state:03X} played {got}, expected {want} for {kind} ({mode})")
    action_played = actions_seen[0]

    # Verify landing immediately after the aerial normal finishes at touchdown.
    after_attack = frames[entered[-1] + 1:]
    if len(after_attack) < stock.landing_frames + 1:
        return Result("FAIL", f"${state:03X} did not land inside the probe")
    landing = after_attack[:stock.landing_frames]
    if any((row.state, row.action) != (AIR_LAND_STATE, AIR_LAND_ACTION) for row in landing):
        got = [(f"${row.state:03X}", f"${row.action:03X}") for row in landing]
        return Result("FAIL", f"landing after ${state:03X} was {got}, expected {stock.landing_frames}x $017/$006")
    post_land = after_attack[stock.landing_frames:]
    if post_land[0].state_action:
        return Result("FAIL", f"landing went to ${post_land[0].state:03X}/${post_land[0].action:03X}, not Standing Idle")
    if frames[-1].state_action:
        return Result("FAIL", "fighter still out of Standing Idle at the recovery deadline")

    # Verify opponent HP changes: single hit within the attack window with adapted damage.
    changes = [(i, previous.opp_hp - row.opp_hp) for i, (previous, row) in enumerate(zip(trace, trace[1:]))
               if row.opp_hp != previous.opp_hp]
    hit = None
    if changes:
        if len(changes) != 1 or changes[0][1] <= 0:
            return Result("FAIL", f"opponent HP changed {[loss for _, loss in changes]}, expected one hit")
        hit_frame, loss = changes[0]
        if not (entered[0] <= hit_frame <= entered[-1]):
            return Result("FAIL", f"opponent HP dropped at frame {hit_frame}, outside ${state:03X} ({entered[0]}..{entered[-1]})")
        low, high = target.losses[defences[before.opp_fighter]]
        if not low <= loss <= high:
            return Result("FAIL", f"hit took {loss} HP, expected {low}..{high} (base {target.damage})")
        hit = hit_frame - entered[0]
    elif require_hit:
        return Result("FAIL", f"${state:03X} did not connect in {name}")

    # Verify step durations up to touchdown (or hit). Landing may cut the last observed step short,
    # and holding the last pose past the script end lengthens the final script step until touchdown.
    groups, previous = [], None
    for row in attack:
        if groups and row.step == previous:
            groups[-1] += 1
        else:
            groups.append(1)
        previous = row.step
    expected = list(target.durations)
    if len(groups) > len(expected):
        return Result("FAIL", f"${action_played:03X} played steps {groups}, expected prefix of {expected}")
    if mode != "late" and hit is None and len(groups) <= target.active_step:
        return Result("FAIL", f"${action_played:03X} cut off at step {len(groups)} before active step {target.active_step + 1}")
    hit_step = None if hit is None else next((i for i, end in enumerate(accumulate(groups)) if end > hit), len(groups))
    for number, (got, want) in enumerate(zip(groups, expected)):
        is_last_observed = number == len(groups) - 1
        if hit_step is not None and number >= hit_step:
            # Hitstop freezes the step counter on the contact step (and may hold the last step until landing).
            if number == hit_step and not (is_last_observed and len(groups) == len(expected)):
                if got > want + NORMAL_HIT_STOP_MAX + NORMAL_TIMING_TOLERANCE:
                    return Result("FAIL", f"${action_played:03X} hitstop step {number} lasted {got}f, expected <={want + NORMAL_HIT_STOP_MAX}")
            continue
        if is_last_observed:
            if len(groups) < len(expected):
                # Interrupted by landing before completing this step (allow +1 edge tolerance).
                if got > want + NORMAL_TIMING_TOLERANCE:
                    return Result("FAIL", f"${action_played:03X} step {number} lasted {got}f before landing, expected <={want}f")
            else:
                # Final script step may either be cut short by landing or held until touchdown.
                pass
        else:
            edge = number == 0
            if got != want and not (edge and abs(got - want) <= NORMAL_TIMING_TOLERANCE):
                return Result("FAIL", f"${action_played:03X} played steps {groups}, expected prefix of {expected}")

    contact = (f"HP {before.opp_hp}->{before.opp_hp - loss} (-{loss}) on ${before.opp_fighter:02X}"
               if hit is not None else "whiff")
    return Result("PASS", f"{kind}-{direction} ${state:03X}/${action_played:03X} steps {groups} -> $017 ({stock.landing_frames}f), {contact}")


def normal_scenario(name):
    """(kind, button) of a ground normal scenario name, or None."""
    base = name[:-3] if name.endswith("-p2") else name
    head, _, button = base.rpartition("-")
    prefix, _, kind = head.partition("-")
    if prefix == "normal" and kind in NORMAL_KINDS and button in NORMAL_BUTTONS and len(button) == 1:
        return kind, button
    return None


def normal_inputs(kind, button, side_name, approach_frames):
    prefix = "p2" if side_name == "P2" else ""
    toward = "p2left" if side_name == "P2" else "right"
    inputs = ((approach_frames, toward), (NORMAL_SETTLE_FRAMES, "")) if kind.endswith("close") else ()
    if kind.startswith("crouch"):
        return inputs + ((NORMAL_CROUCH_FRAMES, prefix + "down"), (NORMAL_CROUCH_PRESS_FRAMES, f"{prefix}down+{prefix}{button}"))
    return inputs + ((1, prefix + button),)


def normal_scenarios(fighter):
    for suffix, side_name in (("", "P1"), ("-p2", "P2")):
        for kind in NORMAL_KINDS:
            for button in NORMAL_BUTTONS:
                yield Scenario(f"normal-{kind}-{button}{suffix}",
                               normal_inputs(kind, button, side_name, fighter.close_approach_frames))


def assess_normal(name, trace, targets, defences, rears):
    """The tapped button plays the measured normal with SVC step timing and, in reach, adapted damage.

    A close normal must connect, unless its attack boxes start past the far side of the opponent's
    body (gap + the stock fighter's idle rear reach): then it must whiff, as in SVC.
    """
    kind, button = normal_scenario(name)
    posture = "crouch" if kind.startswith("crouch") else kind
    state = NORMAL_STATES[posture, button]
    target = targets[state]
    before, *frames = trace
    entered = [i for i, row in enumerate(frames) if row.state == state]
    if not entered:
        seen = ", ".join(f"${value:03X}" for value in dict.fromkeys(row.state for row in frames))
        return Result("FAIL", f"{button.upper()} never entered ${state:03X} (states {seen})")
    if entered != list(range(entered[0], entered[-1] + 1)):
        return Result("FAIL", f"${state:03X} was interrupted")
    attack = [frames[i] for i in entered]
    if any(row.action != target.action for row in attack):
        return Result("FAIL", f"${state:03X} played ${attack[0].action:03X}, expected ${target.action:03X}")

    changes = [(i, previous.opp_hp - row.opp_hp) for i, (previous, row) in enumerate(zip(trace, trace[1:]))
               if row.opp_hp != previous.opp_hp]
    hit = None
    gap = abs(attack[0].opp_x - attack[0].pos_x) >> 16
    out_of_reach = target.near > gap + rears[before.opp_fighter]
    if changes and out_of_reach:
        return Result("FAIL", f"${state:03X} hit from {target.near} px out at a {gap} px gap")
    if changes:
        if len(changes) != 1 or changes[0][1] <= 0:
            return Result("FAIL", f"opponent HP changed {[loss for _, loss in changes]}, expected one hit")
        hit_frame, loss = changes[0]
        low, high = target.losses[defences[before.opp_fighter]]
        if not low <= loss <= high:
            return Result("FAIL", f"hit took {loss} HP, expected {low}..{high} (base {target.damage})")
        hit = hit_frame - entered[0]
    elif kind.endswith("close") and not out_of_reach:
        return Result("FAIL", f"${state:03X} did not connect at the close gap")

    groups, previous = [], None
    for row in attack:
        if groups and row.step == previous:
            groups[-1] += 1
        else:
            groups.append(1)
        previous = row.step
    expected = list(target.durations)
    if len(groups) != len(expected):
        return Result("FAIL", f"${target.action:03X} played steps {groups}, expected {expected}")
    hit_step = None if hit is None else next(i for i, end in enumerate(accumulate(groups)) if end > hit)
    for number, (got, want) in enumerate(zip(groups, expected)):
        if hit_step is not None and number >= hit_step:
            break
        edge = number in (0, len(expected) - 1)
        if got != want and not (edge and abs(got - want) <= NORMAL_TIMING_TOLERANCE):
            return Result("FAIL", f"${target.action:03X} played steps {groups}, expected {expected}")
    if hit_step is not None:
        extra = sum(groups[hit_step:]) - sum(expected[hit_step:])
        if not -NORMAL_TIMING_TOLERANCE <= extra <= NORMAL_HIT_STOP_MAX:
            return Result("FAIL", f"${target.action:03X} played steps {groups} after the hit, expected {expected}")
    if frames[-1].state_action:
        return Result("FAIL", "fighter still out of Standing Idle at the recovery deadline")
    if hit is not None:
        contact = f"HP {before.opp_hp}->{before.opp_hp - loss} (-{loss}) on ${before.opp_fighter:02X}"
    elif out_of_reach:
        contact = f"out of reach ({target.near} px, gap {gap} px)"
    else:
        contact = "missed"
    return Result("PASS", f"${state:03X}/${target.action:03X} steps {groups}, {contact}")


def hit_reaction_scenario(name):
    """Return base hit-reaction scenario key if `name` is a Basic Combat 07 hit scenario, else None."""
    base = name[:-3] if name.endswith("-p2") else name
    return base if base in HIT_REACTION_SPECS else None


def hit_reaction_inputs(base, side_name, fighter):
    """Build deterministic opponent-stimulus inputs for one standing, crouching or air hit scenario."""
    ko_side = KO_SIDES[side_name]
    self_prefix = "p2" if side_name == "P2" else ""
    opp_prefix = "" if side_name == "P2" else "p2"
    opp_walk = ko_side.opponent_walk_btn
    approach = fighter.opponent_approach_frames + ko_side.approach_extra
    self_down = f"{self_prefix}down"
    self_up = f"{self_prefix}up"
    self_a = f"{self_prefix}a"
    opp_down = f"{opp_prefix}down"
    opp_up = f"{opp_prefix}up"
    opp_a = f"{opp_prefix}a"
    opp_b = f"{opp_prefix}b"
    opp_c = f"{opp_prefix}c"
    if base == "hit":
        return ((approach, opp_walk), (1, opp_c))
    if base == "hit-light":
        return ((approach + 10, opp_walk), (1, opp_a))
    if base == "hit-from-air":
        # Opponent walks into jump-in spacing, jumps forward, and presses C on descent to trigger $0F0.
        jump_fwd = f"{opp_up}+{opp_walk}"
        return ((max(1, approach - 12), opp_walk), (4, ""), (8, jump_fwd), (14, ""), (1, opp_c))
    if base == "hit-crouch":
        return ((approach + 12, opp_walk), (12, self_down), (1, f"{self_down}+{opp_down}+{opp_c}"), (48, self_down))
    if base == "hit-crouch-light":
        return ((approach + 10, opp_walk), (12, self_down), (1, f"{self_down}+{opp_down}+{opp_b}"), (36, self_down))
    if base == "hit-air":
        # Push-contact spacing: defender neutral jumps, opponent anti-airs with crouching C (heavy $21) on early rise.
        return ((approach + 22, opp_walk), (4, ""), (1, self_up), (6, f"{self_up}+{opp_down}+{opp_c}"), (2, ""))
    if base == "hit-hop-air":
        # Tap hop (1f up) and press A on the first airborne frame (+6), like the stock early hop aerial: a
        # button pressed during the prejump would turn the hop into a full jump ($072, hurt kind $05). The
        # hop aerial's startup/active hurtbox kind is BOX_KIND_HURT_HOP ($07), which stock selects air
        # hit $123 for. The opponent anti-airs with crouching C pressed on the tap frame, so its active
        # frames meet the hop aerial during that startup/active window.
        crouch_c = f"{opp_down}+{opp_c}"
        return ((approach + 22, opp_walk), (4, ""), (1, f"{self_up}+{crouch_c}"), (3, crouch_c),
                (2, opp_down), (1, f"{self_a}+{opp_down}"), (6, opp_down))
    raise ValueError(f"unknown hit reaction scenario: {base}")


def hit_reaction_scenarios(fighter):
    for base in HIT_REACTION_SPECS:
        for suffix, side_name in (("", "P1"), ("-p2", "P2")):
            yield Scenario(f"{base}{suffix}", hit_reaction_inputs(base, side_name, fighter))


def knockdown_scenario(name):
    """Return base knockdown scenario key if `name` is a Basic Combat 08 knockdown scenario, else None."""
    base = name[:-3] if name.endswith("-p2") else name
    return base if base in KNOCKDOWN_SPECS else None


def grab_scenario(name):
    """Return the base received-grab key if `name` is a ticket 13 received-grab or escape scenario, else None."""
    base = name[:-3] if name.endswith("-p2") else name
    return base if base in GRAB_BASES or base in ESCAPE_SPECS or base in COMMAND_GRABS else None


def grab_inputs(base, side_name, fighter):
    """Stock opponent walks up and throws: P2 Kyo against P1, P1 Iori against P2 (forward + C or D).

    For an escape the victim then taps back + the same button inside the escape window."""
    ko_side = KO_SIDES[side_name]
    opp_prefix = "" if side_name == "P2" else "p2"
    self_prefix = "p2" if side_name == "P2" else ""
    if base in COMMAND_GRABS:  # P1 Iori facing right: 6 = right, 4 = left
        motion, button = COMMAND_GRABS[base]
        names = {"6": "right", "3": "down+right", "2": "down", "1": "down+left", "4": "left"}
        runs = [(fighter.opponent_approach_frames + ko_side.approach_extra + 90, ko_side.opponent_walk_btn), (1, "")]
        runs += [(2, names[d]) for d in motion.split()]
        runs[-1] = (2, f"{runs[-1][1]}+{button}")
        return tuple(runs)
    button = ESCAPE_SPECS[base][1] if base in ESCAPE_SPECS else base[-1]
    runs = [(fighter.opponent_approach_frames + ko_side.approach_extra + 90, ko_side.opponent_walk_btn),
            (1, ""), (4, f"{ko_side.opponent_walk_btn}+{opp_prefix}{button}")]
    if base in ESCAPE_SPECS:
        back = f"{self_prefix}{'right' if side_name == 'P2' else 'left'}"
        runs[-1] = (2, runs[-1][1])
        runs += [(ESCAPE_TAP_DELAY - 2, ""), (2, f"{back}+{self_prefix}{button}")]
    return tuple(runs)


def dizzy_scenario(name):
    return name in ("dizzy", "dizzy-p2")


def knockdown_inputs(base, side_name, fighter):
    """Build deterministic opponent-stimulus inputs for sweep, air knockdown, hard knockdown ($3104) or safe-fall."""
    ko_side = KO_SIDES[side_name]
    self_prefix = "p2" if side_name == "P2" else ""
    opp_prefix = "" if side_name == "P2" else "p2"
    opp_walk = ko_side.opponent_walk_btn
    approach = fighter.opponent_approach_frames + ko_side.approach_extra
    opp_down = f"{opp_prefix}down"
    opp_c = f"{opp_prefix}c"
    opp_d = f"{opp_prefix}d"
    self_up = f"{self_prefix}up"
    self_ab = f"{self_prefix}a+{self_prefix}b"
    if base == "kd-sweep":
        return ((approach + 10, opp_walk), (2, opp_down), (2, f"{opp_down}+{opp_d}"))
    if base == "kd-air":
        # Defender neutral-jumps into the stock opponent's anti-air launcher (P2 Kyo 623+C; P1 Ash 236236+C)
        # so the knockdown triggers while airborne (pos_y >= 1 px) and recovers via $0D7 -> $000.
        if side_name == "P1":
            return ((approach + 20, opp_walk), (2, ""), (2, f"{self_up}+{opp_walk}"),
                    (2, f"{self_up}+{opp_down}"), (2, f"{self_up}+{opp_down}+{opp_walk}+{opp_c}"))
        return ((approach + 18, opp_walk), (2, opp_down), (2, f"{opp_down}+{opp_walk}"), (2, f"{self_up}+{opp_walk}"),
                (2, f"{self_up}+{opp_down}"), (2, f"{self_up}+{opp_down}+{opp_walk}"), (2, f"{opp_walk}+{opp_c}"))
    if base == "kd-hard":
        # Stock opponent's hard knockdown firing $3006 -> $3104 (Route F hard-hit voice) via $10C:
        # P2 Kyo ($1E) uses 623+C (Oniyaki); P1 Ash ($00) uses 236236+C (Thermidor).
        if side_name == "P1":
            return ((approach + 16, opp_walk), (2, opp_walk), (2, opp_down), (2, f"{opp_down}+{opp_walk}+{opp_c}"))
        return ((approach + 22, opp_walk), (2, opp_down), (2, f"{opp_down}+{opp_walk}"), (2, opp_walk),
                (2, opp_down), (2, f"{opp_down}+{opp_walk}"), (2, f"{opp_walk}+{opp_c}"))
    if base == "kd-red-kick":
        # Stock P2 Kyo ($1E) R.E.D. Kick (4214+B) -> $0F7 ($198 -> $199 21f) -> $0D6/$05A -> $000.
        # Defender taps A+B during the fall to verify hard knockdown denies Safe Fall ($0D5).
        opp_back = "p2right"
        opp_b = f"{opp_prefix}b"
        return ((approach + 16, opp_walk), (2, opp_back), (2, opp_down),
                (2, f"{opp_down}+{opp_back}"), (3, f"{opp_back}+{opp_b}"),
                (28, ""), (2, self_ab), (6, ""), (2, self_ab))
    if base == "kd-air-slam":
        # Both neutral-jump and stock P2 Kyo ($1E) lands air Down+C -> $11C ($205->$206->$207 17f) -> $0D7/$059 -> $000.
        # Defender taps A+B during descent to verify hard knockdown denies Safe Fall ($0D5).
        opp_up = f"{opp_prefix}up"
        return ((approach + 24, opp_walk), (2, ""), (2, f"{self_up}+{opp_up}"),
                (6, ""), (3, f"{opp_down}+{opp_c}"), (18, ""), (2, self_ab), (6, ""), (2, self_ab))
    if base == "kd-safe-fall":
        # Sweep knockdown ($120), then tap A+B as the fighter descends within 32 px of the ground ($0D5).
        # P2 Kyo's cr.D has 6f longer startup than P1 Ash's cr.D, so the descent window arrives 6f later on P1.
        wait = 36 if side_name == "P1" else 30
        return ((approach + 10, opp_walk), (2, opp_down), (2, f"{opp_down}+{opp_d}"), (wait, ""), (2, self_ab))
    raise ValueError(f"unknown knockdown scenario: {base}")


def dizzy_inputs(side_name, fighter):
    """Build rapid heavy swings (no stun-drain pauses) that fill the stun gauge without KOing."""
    ko_side = KO_SIDES[side_name]
    opp_walk = ko_side.opponent_walk_btn
    approach = fighter.opponent_approach_frames + ko_side.approach_extra + 4
    runs = [(approach, opp_walk)]
    if side_name == "P1":
        # Stock P2 Kyo ($1E): walking standing-C swings every 68f fill stun on hit 8-9 with HP > 0.
        opp_c = ko_side.opponent_attack_btn
        for hit_num in range(DIZZY_HITS):
            runs.append((1, opp_c))
            if hit_num < DIZZY_HITS - 1:
                runs.append((DIZZY_HIT_PERIOD - 1, opp_walk))
        return tuple(runs)
    # Stock P1 Ash ($00): running standing-D swings every 60f (40f wait + 1f tap + 2f gap + 16f run)
    # deal higher stun per HP than standing C and fill stun before KO on all three fighters.
    for hit_num in range(DIZZY_HITS):
        runs.append((1, "d"))
        if hit_num < DIZZY_HITS - 1:
            runs.extend(((40, ""), (1, opp_walk), (2, ""), (16, opp_walk)))
    return tuple(runs)


def grab_scenarios(fighter):
    for base in (*GRAB_BASES, *ESCAPE_SPECS):
        for suffix, side_name in (("", "P1"), ("-p2", "P2")):
            yield Scenario(f"{base}{suffix}", grab_inputs(base, side_name, fighter))
    for base in COMMAND_GRABS:
        yield Scenario(f"{base}-p2", grab_inputs(base, "P2", fighter))


def knockdown_and_dizzy_scenarios(fighter):
    for base in KNOCKDOWN_SPECS:
        sides = (("", "P1"),) if base in KNOCKDOWN_P1_ONLY else (("", "P1"), ("-p2", "P2"))
        for suffix, side_name in sides:
            yield Scenario(f"{base}{suffix}", knockdown_inputs(base, side_name, fighter))
    for suffix, side_name in (("", "P1"), ("-p2", "P2")):
        yield Scenario(f"dizzy{suffix}", dizzy_inputs(side_name, fighter))


def _check_idle_exit(frames, exit_idx, state_label):
    """Verify clean transition to Standing Idle ($000) with hitstop/lock flags cleared."""
    if exit_idx >= len(frames):
        return Result("FAIL", f"{state_label} did not finish inside the probe")
    after = frames[exit_idx]
    if after.state != 0x000:
        return Result("FAIL", f"{state_label} exited to ${after.state:03X}, expected $000")
    if after.flags_d8 & HIT_EXIT_FORBIDDEN_D8 or after.object_flags & HIT_EXIT_FORBIDDEN_OBJ:
        return Result("FAIL", f"{state_label} left hitstop/lock flags set on exit "
                              f"(d8=${after.flags_d8:08X}, obj=${after.object_flags:08X})")
    if frames[-1].state_action:
        return Result("FAIL", "fighter still out of Standing Idle at the recovery deadline")
    return None


def assess_knockdown(name, trace):
    """Verify knockdown fall/bounce/ground, wake-up ($0D7) or safe-fall ($0D5), recovery to $000 and P6 cleanup."""
    base = knockdown_scenario(name)
    allowed_states, req_action_sets, next_state, next_action, min_pushback_px, settle_frames = KNOCKDOWN_SPECS[base]
    is_p2 = name.endswith("-p2")
    push_sign = 1 if is_p2 else -1
    before, *frames = trace

    damage_idx = next((i for i, row in enumerate(frames) if row.hp < before.hp), None)
    if damage_idx is None:
        raise ValueError("the opponent's knockdown attack caused no damage")
    loss = before.hp - frames[damage_idx].hp

    entered = [i for i, row in enumerate(frames) if row.state in allowed_states]
    if not entered:
        seen = ", ".join(f"${value:03X}" for value in dict.fromkeys(row.state for row in frames[max(0, damage_idx - 2):]))
        want = "/".join(f"${s:03X}" for s in sorted(allowed_states))
        return Result("FAIL", f"knockdown (-{loss} HP) never entered {want} (states {seen})")
    if entered != list(range(entered[0], entered[-1] + 1)):
        return Result("FAIL", f"knockdown ${frames[entered[0]].state:03X} was interrupted")

    kd_frames = [frames[i] for i in entered]
    kd_state = kd_frames[0].state
    if base in ("kd-air", "kd-air-slam") and (entered[0] == 0 or signed32(frames[entered[0] - 1].pos_y) < ONE_PIXEL):
        return Result("FAIL", f"air knockdown ${kd_state:03X} started on the ground")
    if any(row.state != kd_state for row in kd_frames):
        return Result("FAIL", "knockdown switched state mid-fall")
    actions_seen = tuple(dict.fromkeys(row.action for row in kd_frames))
    if len(actions_seen) != len(req_action_sets) or any(
            act not in allowed for act, allowed in zip(actions_seen, req_action_sets)):
        got = "->".join(f"${a:03X}" for a in actions_seen)
        return Result("FAIL", f"${kd_state:03X} played {got}, unexpected knockdown sequence")
    if max(signed32(row.pos_y) for row in kd_frames) < ONE_PIXEL:
        return Result("FAIL", f"${kd_state:03X} never lifted off the ground")
    if settle_frames is not None:
        ground_frames = sum(1 for row in kd_frames if row.action == actions_seen[-1])
        if ground_frames != settle_frames:
            return Result("FAIL", f"${kd_state:03X} ground settle lasted {ground_frames}f, "
                                  f"expected {settle_frames}f")

    next_start = entered[-1] + 1
    if next_start >= len(frames) or frames[next_start].state != next_state:
        got_state = f"${frames[next_start].state:03X}" if next_start < len(frames) else "EOF"
        return Result("FAIL", f"${kd_state:03X} exited to {got_state}, expected ${next_state:03X}")

    follow = [i for i in range(next_start, len(frames)) if frames[i].state == next_state]
    if follow != list(range(next_start, follow[-1] + 1)):
        return Result("FAIL", f"recovery state ${next_state:03X} was interrupted")
    follow_rows = [frames[i] for i in follow]
    if any(row.action != next_action for row in follow_rows):
        acts = ", ".join(f"${a:03X}" for a in dict.fromkeys(row.action for row in follow_rows))
        return Result("FAIL", f"${next_state:03X} played {acts}, expected ${next_action:03X}")

    exit_err = _check_idle_exit(frames, follow[-1] + 1, f"${next_state:03X}")
    if exit_err is not None:
        return exit_err

    start_x = frames[max(0, entered[0] - 1)].pos_x
    pushback_px = push_sign * signed32(follow_rows[-1].pos_x - start_x) / 65536
    if pushback_px < min_pushback_px:
        return Result("FAIL", f"{base} displacement {pushback_px:.2f} px < {min_pushback_px:.1f} px")

    act_label = "->".join(f"${a:03X}" for a in actions_seen)
    return Result("PASS", f"${kd_state:03X}/{act_label} ({len(kd_frames)}f) -> "
                          f"${next_state:03X}/${next_action:03X} ({len(follow_rows)}f, push {pushback_px:.1f} px, "
                          f"-{loss} HP) -> $000")


def assess_escape(name, trace):
    """Verify a throw escape: the victim enters $0D0/$0D1 playing $05D for 32 frames, no damage, then $000."""
    state = ESCAPE_SPECS[grab_scenario(name)][0]
    before, *frames = trace
    entered = [i for i, row in enumerate(frames) if row.state == state]
    if not entered:
        seen = ", ".join(f"${value:03X}" for value in dict.fromkeys(row.state for row in frames if row.state))
        return Result("FAIL", f"escape never entered ${state:03X} (states {seen or 'none'})")
    if entered != list(range(entered[0], entered[-1] + 1)):
        return Result("FAIL", f"escape ${state:03X} was interrupted")
    rows = [frames[i] for i in entered]
    if any(row.action != ESCAPE_ACTION for row in rows) or len(rows) != ESCAPE_FRAMES:
        acts = ", ".join(f"${a:03X}" for a in dict.fromkeys(row.action for row in rows))
        return Result("FAIL", f"${state:03X} played {acts} for {len(rows)}f, expected ${ESCAPE_ACTION:03X} "
                              f"for {ESCAPE_FRAMES}f")
    if any(row.hp < before.hp for row in frames):
        return Result("FAIL", "the escaped throw still dealt damage")
    exit_err = _check_idle_exit(frames, entered[-1] + 1, f"${state:03X}")
    if exit_err is not None:
        return exit_err
    return Result("PASS", f"${state:03X}/${ESCAPE_ACTION:03X} ({len(rows)}f), no damage -> $000")


def assess_grab(name, trace):
    """Verify a received grab: held on the attacker's choreography, thrown, wake-up ($0D7) and recovery to $000."""
    base = grab_scenario(name)
    if base in ESCAPE_SPECS:
        return assess_escape(name, trace)
    side = "P2" if name.endswith("-p2") else "P1"
    state, held_action, hold_f, follow, knockdown, after = GRAB_SPECS[base, side]
    before, *frames = trace
    entered = [i for i, row in enumerate(frames) if row.state == state]
    if not entered:
        seen = ", ".join(f"${value:03X}" for value in dict.fromkeys(row.state for row in frames if row.state))
        hurt = "took damage" if any(row.hp < before.hp for row in frames) else "took no damage"
        return Result("FAIL", f"grab never entered ${state:03X}: the fighter {hurt} (states {seen or 'none'})")
    if entered != list(range(entered[0], entered[-1] + 1)):
        return Result("FAIL", f"grab ${state:03X} was interrupted")
    rows = [frames[i] for i in entered]
    runs = [(action, sum(1 for row in rows if row.action == action)) for action in dict.fromkeys(row.action for row in rows)]
    if runs[0] != (held_action, hold_f) or tuple(a for a, _ in runs[1:]) != follow:
        got = " ".join(f"${a:03X}x{n}" for a, n in runs)
        return Result("FAIL", f"grab ${state:03X} played {got}, expected ${held_action:03X}x{hold_f} then "
                              + " ".join(f"${a:03X}" for a in follow))
    if after == GRAB_NEXT_STATE and not any(row.hp < before.hp for row in frames):
        return Result("FAIL", f"grab ${state:03X} dealt no damage")
    wake_start = entered[-1] + 1
    if after == 0x000:
        exit_err = _check_idle_exit(frames, wake_start, f"${state:03X}")
        if exit_err is not None:
            return exit_err
        return Result("PASS", " ".join(f"${a:03X}x{n}" for a, n in runs) + " -> $000")
    if knockdown is not None:
        fall = [i for i in range(wake_start, len(frames)) if frames[i].state == knockdown]
        if not fall or fall[0] != wake_start or fall != list(range(wake_start, fall[-1] + 1)):
            got = f"${frames[wake_start].state:03X}" if wake_start < len(frames) else "EOF"
            return Result("FAIL", f"grab ${state:03X} exited to {got}, expected knockdown ${knockdown:03X}")
        wake_start = fall[-1] + 1
    wake = [i for i in range(wake_start, len(frames)) if frames[i].state == GRAB_NEXT_STATE]
    if not wake or wake[0] != wake_start or wake != list(range(wake_start, wake[-1] + 1)):
        got = f"${frames[wake_start].state:03X}" if wake_start < len(frames) else "EOF"
        return Result("FAIL", f"grab ${state:03X} exited to {got}, expected ${GRAB_NEXT_STATE:03X}")
    wake_rows = [frames[i] for i in wake]
    if any(row.action != GRAB_NEXT_ACTION for row in wake_rows):
        acts = ", ".join(f"${a:03X}" for a in dict.fromkeys(row.action for row in wake_rows))
        return Result("FAIL", f"${GRAB_NEXT_STATE:03X} played {acts}, expected ${GRAB_NEXT_ACTION:03X}")
    exit_err = _check_idle_exit(frames, wake[-1] + 1, f"${GRAB_NEXT_STATE:03X}")
    if exit_err is not None:
        return exit_err
    return Result("PASS", " ".join(f"${a:03X}x{n}" for a, n in runs)
                  + f" -> ${GRAB_NEXT_STATE:03X}/${GRAB_NEXT_ACTION:03X} ({len(wake_rows)}f) -> $000")


def assess_dizzy(name, trace):
    """Verify stun fill -> $0D8 stun launch -> $0D9 (wake-up + dizzy loop $058) -> $000 recovery."""
    before, *frames = trace
    if any(row.hp <= 0 for row in frames):
        return Result("FAIL", "fighter was KO'd before completing dizzy recovery")

    d8 = [i for i, row in enumerate(frames) if row.state == 0x0D8]
    if not d8:
        seen = ", ".join(f"${value:03X}" for value in dict.fromkeys(row.state for row in frames))
        return Result("FAIL", f"stun hits never entered $0D8 stun launch (states {seen})")
    if d8 != list(range(d8[0], d8[-1] + 1)):
        return Result("FAIL", "$0D8 stun launch was interrupted")

    d9_start = d8[-1] + 1
    if d9_start >= len(frames) or frames[d9_start].state != 0x0D9:
        got = f"${frames[d9_start].state:03X}" if d9_start < len(frames) else "EOF"
        return Result("FAIL", f"$0D8 exited to {got}, expected $0D9")
    d9 = [i for i in range(d9_start, len(frames)) if frames[i].state == 0x0D9]
    if d9 != list(range(d9_start, d9[-1] + 1)):
        return Result("FAIL", "$0D9 dizzy state was interrupted")

    d9_rows = [frames[i] for i in d9]
    d9_actions = tuple(dict.fromkeys(row.action for row in d9_rows))
    if len(d9_actions) != 2 or d9_actions[0] not in (0x059, 0x05A) or d9_actions[1] != 0x058:
        got = "->".join(f"${a:03X}" for a in d9_actions)
        return Result("FAIL", f"$0D9 played {got}, expected wake-up ($059/$05A) then dizzy loop $058")
    loop_rows = [row for row in d9_rows if row.action == 0x058]
    if len(loop_rows) < DIZZY_MIN_LOOP_FRAMES:
        return Result("FAIL", f"$0D9 dizzy loop lasted {len(loop_rows)}f, expected {DIZZY_MIN_LOOP_FRAMES}+f")
    if len({row.pose for row in loop_rows}) < 2:
        return Result("FAIL", "$0D9 dizzy loop poses did not advance")
    if not any(row.flags_dc & DIZZY_STUN_BIT_DC for row in d9_rows):
        return Result("FAIL", "$0D9 never raised the post-stun bit (+$DC bit 0x200000)")

    exit_err = _check_idle_exit(frames, d9[-1] + 1, "$0D9")
    if exit_err is not None:
        return exit_err

    act_label = "->".join(f"${a:03X}" for a in d9_actions)
    return Result("PASS", f"$0D8 ({len(d8)}f) -> $0D9/{act_label} ({len(d9_rows)}f, loop {len(loop_rows)}f) -> "
                          f"$000 (HP {frames[-1].hp}/{before.hp})")


def assess_hit_reaction(name, trace):
    """Verify standing, crouching or air hit reaction state, hitstun, pushback, next state and P6 flag cleanup."""
    base = hit_reaction_scenario(name)
    allowed_states, allowed_actions, next_state, min_pushback_px, air_land_actions = HIT_REACTION_SPECS[base]
    is_p2 = name.endswith("-p2")
    push_sign = 1 if is_p2 else -1  # P1 is pushed left (-X); P2 is pushed right (+X).
    before, *frames = trace

    damage_idx = next((i for i, row in enumerate(frames) if row.hp < before.hp), None)
    if damage_idx is None:
        raise ValueError("the opponent's attack caused no damage")
    loss = before.hp - frames[damage_idx].hp

    entered = [i for i, row in enumerate(frames) if row.state in allowed_states]
    if not entered:
        seen = ", ".join(f"${value:03X}" for value in dict.fromkeys(row.state for row in frames[max(0, damage_idx - 2):]))
        want = "/".join(f"${s:03X}" for s in sorted(allowed_states))
        return Result("FAIL", f"hit (-{loss} HP) never entered {want} (states {seen})")
    if entered != list(range(entered[0], entered[-1] + 1)):
        return Result("FAIL", f"hit reaction ${frames[entered[0]].state:03X} was interrupted")

    reaction = [frames[i] for i in entered]
    state = reaction[0].state
    if any(row.state != state for row in reaction):
        return Result("FAIL", "reaction switched state mid-hitstun")

    actions_seen = list(dict.fromkeys(row.action for row in reaction))
    if air_land_actions:
        if len(actions_seen) != 2 or actions_seen[0] not in allowed_actions or actions_seen[1] not in air_land_actions:
            got = " -> ".join(f"${a:03X}" for a in actions_seen)
            return Result("FAIL", f"air hit ${state:03X} played {got}, expected air flip then landing")
        if max(signed32(row.pos_y) for row in reaction) < ONE_PIXEL:
            return Result("FAIL", f"air hit ${state:03X} never remained airborne")
        land_frames = sum(1 for row in reaction if row.action == actions_seen[1])
        if land_frames != AIR_HIT_LAND_FRAMES:
            return Result("FAIL", f"air hit landing lasted {land_frames}f, expected {AIR_HIT_LAND_FRAMES}f")
    else:
        if len(actions_seen) != 1 or actions_seen[0] not in allowed_actions:
            got = ", ".join(f"${a:03X}" for a in actions_seen)
            return Result("FAIL", f"${state:03X} played {got}, expected {[f'${a:03X}' for a in sorted(allowed_actions)]}")

    start_x = frames[max(0, entered[0] - 1)].pos_x
    end_x = reaction[-1].pos_x
    pushback_px = push_sign * signed32(end_x - start_x) / 65536
    if pushback_px < min_pushback_px:
        return Result("FAIL", f"${state:03X} pushback {pushback_px:.2f} px < {min_pushback_px:.1f} px")

    exit_idx = entered[-1] + 1
    if exit_idx >= len(frames):
        return Result("FAIL", f"${state:03X} did not finish inside the probe")
    after = frames[exit_idx]
    if after.state != next_state:
        return Result("FAIL", f"${state:03X} exited to ${after.state:03X}, expected ${next_state:03X}")
    if after.flags_d8 & HIT_EXIT_FORBIDDEN_D8 or after.object_flags & HIT_EXIT_FORBIDDEN_OBJ:
        return Result("FAIL", f"${state:03X} left hitstop/lock flags set on exit "
                              f"(d8=${after.flags_d8:08X}, obj=${after.object_flags:08X})")
    if frames[-1].state_action:
        return Result("FAIL", "fighter still out of Standing Idle at the recovery deadline")
    if frames[-1].flags_d8 & HIT_EXIT_FORBIDDEN_D8 or frames[-1].object_flags & HIT_EXIT_FORBIDDEN_OBJ:
        return Result("FAIL", "hitstop/lock flags remained set at recovery deadline")

    act_label = "->".join(f"${a:03X}" for a in actions_seen)
    return Result("PASS", f"${state:03X}/{act_label} ({len(reaction)}f, push {pushback_px:.1f} px, "
                          f"-{loss} HP) -> ${next_state:03X}")


def assess(name, trace, crouch_reference=None, *, walk_speed=None, stock=None, jump=None, mugen_run=None):
    """Classify one incident from its idle baseline through the released-input window."""
    if hit_reaction_scenario(name):
        return assess_hit_reaction(name, trace)
    if knockdown_scenario(name):
        return assess_knockdown(name, trace)
    if grab_scenario(name):
        return assess_grab(name, trace)
    if dizzy_scenario(name):
        return assess_dizzy(name, trace)
    if name.partition("-")[0] in WALK_STATES:
        return assess_walk(name, trace, walk_speed)
    if name.partition("-")[0] == "run":
        return assess_run(name, trace, stock, mugen_run=mugen_run)
    if name.partition("-")[0] == "backstep":
        return assess_backstep(name, trace, stock)
    if jump_scenario(name):
        return assess_jump(name, trace, jump, stock)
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


def jump_inputs(kind, direction, side_name):
    """Room walk, then the stock input for one jump: held up (jump), tapped up (hop), down first (hyper)."""
    prefix = "p2" if side_name == "P2" else ""
    toward, away = ("p2left", "p2right") if side_name == "P2" else ("right", "left")
    held = {"n": "", "f": toward, "b": away}[direction]
    up = "+".join(button for button in (prefix + "up", held) if button)
    room = JUMP_ROOM.get((kind, direction), 0)
    inputs = ((abs(room), toward if room > 0 else away), (JUMP_SETTLE_FRAMES, "")) if room else ()
    return inputs + {
        "jump": ((8, up),),
        "hop": ((1, up),),
        "hyper": ((1, prefix + "down"), (8, up)),
        # A hyper hop's direction must still be held after the tap.
        "hyperhop": ((1, prefix + "down"), (1, up)) + (((6, held),) if held else ()),
    }[kind]


def jump_scenarios():
    for side_name, suffix in (("P1", ""), ("P2", "-p2")):
        for kind in JUMP_KINDS:
            for direction in JUMP_DIRECTIONS:
                name = "up" if (kind, direction) == ("jump", "n") else f"{kind}-{direction}"
                yield Scenario(name + suffix, jump_inputs(kind, direction, side_name))
        prefix = "p2" if side_name == "P2" else ""
        for name, chord in AIR_SWITCH_CHORDS.items():
            buttons = "+".join(prefix + button for button in chord)
            # Press switch 16 frames into the jump, when all three fighters are airborne.
            yield Scenario(name + suffix, (*jump_inputs("jump", "n", side_name), (8, ""), (1, buttons)))
        away = "p2right" if side_name == "P2" else "left"
        for kind in ("hop", "hyperhop", "hyper"):
            delay = 7 if kind == "hop" else 1
            attacks = ("", "a", "b", "c", "d") if kind == "hop" else ("b",)
            for attack in attacks:
                # The owner's reproduction re-pressed up+back with an attack while rising.
                chord = f"{prefix}up+{away}"
                if attack:
                    chord += f"+{prefix}{attack}"
                yield Scenario(f"{kind}-b-repress-{attack or 'direction'}{suffix}", (
                    *jump_inputs(kind, "b", side_name), (delay, ""), (4, chord),
                ))


def scenarios(fighter, *, mugen_run=None):
    def held_run(forward, back):
        # Back up before the longer MUGEN replay so it crosses the loop boundary before push contact.
        retreat = ((24, back), (8, "")) if mugen_run else ()
        hold = 31 if mugen_run else RUN_HOLD_FRAMES
        return (*retreat, (1, forward), (2, ""), (hold, forward))

    return (
        Scenario("forward", ((WALK_HOLD_FRAMES, "right"),)),
        Scenario("back", ((WALK_HOLD_FRAMES, "left"),)),
        Scenario("forward-p2", ((WALK_HOLD_FRAMES, "p2left"),)),
        Scenario("back-p2", ((WALK_HOLD_FRAMES, "p2right"),)),
        Scenario("run", held_run("right", "left")),
        Scenario("run-p2", held_run("p2left", "p2right")),
        # Approach first so even Chun-Li can complete the 97 px retreat before the 256 px cap.
        Scenario("backstep", ((10, "right"), (12, ""), (1, "left"), (2, ""), (1, "left"))),
        Scenario("backstep-p2", ((10, "p2left"), (12, ""), (1, "p2right"), (2, ""), (1, "p2right"))),
        Scenario("push", ((PUSH_HOLD_FRAMES, "right"),)),
        Scenario("pushed", ((PUSH_HOLD_FRAMES, "p2left"),)),
        Scenario("push-both", ((PUSH_HOLD_FRAMES, "right+p2left"),)),
        Scenario("crouch", ((11, "down"),)),
        *jump_scenarios(),
        Scenario("jump-over", ((fighter.close_approach_frames, "right"), (JUMP_SETTLE_FRAMES, ""), (8, "up+right"))),
        Scenario("jump-into", ((fighter.into_approach_frames, "right"), (JUMP_SETTLE_FRAMES, ""), (8, "up+right"))),
        Scenario("quick-shift", ((1, "down"), (1, "down+right"), (1, "right+b+c"))),
        Scenario("roll", ((1, "a+b"),)),
        *normal_scenarios(fighter),
        *aerial_normal_scenarios(fighter),
        *hit_reaction_scenarios(fighter),
        *knockdown_and_dizzy_scenarios(fighter),
        *grab_scenarios(fighter),
        Scenario("ko-p1", ()),
        Scenario("ko-p2", ()),
        Scenario("ko-sweep-p1", ()),
        Scenario("ko-sweep-p2", ()),
        Scenario("ko-throw-p1", ()),
        Scenario("ko-throw-p2", ()),
    )


def svc_references(program):
    # The donor's pose numbers, walk speeds and jumps carry over to the native player.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import_slot"))
    from svc_extract import extract_fighter, load_svc_rom

    poses, walk_speeds, jumps = {}, {}, {}
    try:
        rom = load_svc_rom(program)
        for slot, config in FIGHTERS.items():
            fighter = extract_fighter(rom, config.svc_table, max_anim_id=0x18)
            walk_speeds[slot] = fighter.walk_speed
            jumps[slot] = JumpReference(fighter.walk_speed, fighter.jump_rise, fighter.jump_gravity,
                                        use_king_hop=slot == 0x32)
            poses[slot] = {
                state: {
                    fighter.records[step.record_index].pose_num
                    for step in fighter.animations[animation].steps if step.is_frame
                }
                for state, (_, animation) in CROUCH.items()
            }
    except (IndexError, KeyError, StructError, ValueError) as error:
        raise ValueError(f"invalid SVC program: {program}") from error
    return poses, walk_speeds, jumps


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


def ko_swing_lines(tick, ko_side):
    """Ten standing-C swings that end one fighter's 112 HP bar; return (lines, tick of the lethal swing).

    With uniform KOF 2003 defence ($11) and real heavy pushback (~63 px), stock Ash's standing C deals
    11-13 HP per hit, so ten hits end the bar for all three fighters on both sides. The walk-in is long
    enough to close the pushback even against the corner, so no swing whiffs. KOF 2003 also fills a stun
    gauge with every hit and, once it is full, the defender stops reacting (the dizzy state, Basic Combat
    08), so the opponent pauses after the 3rd, 6th and 8th swings to let it drain.
    """
    lines = []
    for hit_num in range(KO_HITS):
        lines.append(f"{tick}-{tick} {ko_side.opponent_attack_btn}\n")
        if hit_num < KO_HITS - 1:
            tick += KO_HIT_PERIOD - KO_WALK_IN_FRAMES + KO_STUN_DRAIN_FRAMES.get(hit_num + 1, 0)
            lines.append(f"{tick}-{tick + KO_WALK_IN_FRAMES - 1} {ko_side.opponent_walk_btn}\n")
            tick += KO_WALK_IN_FRAMES
    return lines, tick


def build_ko_input_script(setup, fighter, side_name, *, include_control_probe=True):
    """Build a standing-C KO input script for `fighter` on `side_name` and return (text, end_frame)."""
    config = FIGHTERS[fighter]
    ko_side = KO_SIDES[side_name]
    lines = [setup]
    tick = START
    approach = config.opponent_approach_frames + ko_side.approach_extra
    lines.append(f"{tick}-{tick + approach - 1} {ko_side.opponent_walk_btn}\n")
    tick += approach
    swings, tick = ko_swing_lines(tick, ko_side)
    lines.extend(swings)
    if include_control_probe:
        # Hold down across the KO-replacement landing so the incoming teammate obeys on frame 21, then release.
        ctrl_start = tick + 65
        ctrl_end = ctrl_start + 80
        lines.append(f"{ctrl_start}-{ctrl_end} {ko_side.control_btn}\n")
        end_frame = ctrl_end + 45
    else:
        end_frame = tick + 180
    return "".join(lines), end_frame


def build_team_wipe_input_script(setup, lead, side_name="P1"):
    """Build a script in which standing C ends all three fighters of `side_name`, led by `lead`.

    Each fighter takes the KO script's ten swings; after the lethal one the opponent waits out the fall
    and the teammate's entry, then walks back in. Returns (text, end_frame).
    """
    ko_side = KO_SIDES[side_name]
    lines = [setup]
    tick = START
    approach = FIGHTERS[lead].opponent_approach_frames + ko_side.approach_extra
    lines.append(f"{tick}-{tick + approach - 1} {ko_side.opponent_walk_btn}\n")
    tick += approach
    for number in range(3):
        swings, tick = ko_swing_lines(tick, ko_side)
        lines.extend(swings)
        if number < 2:
            tick += KO_REPLACEMENT_FRAMES
            lines.append(f"{tick}-{tick + KO_WALK_IN_FRAMES - 1} {ko_side.opponent_walk_btn}\n")
            tick += KO_WALK_IN_FRAMES
    # The longest final K.O. scream (Dhalsim's, ~103 frames) starts up to 35 frames after the last swing.
    return "".join(lines), tick + 200


def build_ko_sweep_input_script(setup, fighter, side_name, *, include_control_probe=True):
    """Build a KO script that chips down HP with 9 standing-C swings and finishes with a lethal cr.D sweep."""
    config = FIGHTERS[fighter]
    ko_side = KO_SIDES[side_name]
    opp_prefix = "" if side_name == "P2" else "p2"
    opp_down = f"{opp_prefix}down"
    opp_d = f"{opp_prefix}d"
    lines = [setup]
    tick = START
    approach = config.opponent_approach_frames + ko_side.approach_extra
    lines.append(f"{tick}-{tick + approach - 1} {ko_side.opponent_walk_btn}\n")
    tick += approach
    for hit_num in range(KO_SWEEP_PRE_HITS):
        lines.append(f"{tick}-{tick} {ko_side.opponent_attack_btn}\n")
        tick += KO_HIT_PERIOD - KO_WALK_IN_FRAMES + KO_STUN_DRAIN_FRAMES.get(hit_num + 1, 0)
        lines.append(f"{tick}-{tick + KO_WALK_IN_FRAMES - 1} {ko_side.opponent_walk_btn}\n")
        tick += KO_WALK_IN_FRAMES
    # Final lethal Crouching D sweep (down+d).
    lines.append(f"{tick}-{tick + 1} {opp_down}\n")
    tick += 2
    lines.append(f"{tick}-{tick + 1} {opp_down}+{opp_d}\n")
    if include_control_probe:
        ctrl_start = tick + 65
        ctrl_end = ctrl_start + 80
        lines.append(f"{ctrl_start}-{ctrl_end} {ko_side.control_btn}\n")
        end_frame = ctrl_end + 45
    else:
        end_frame = tick + 180
    return "".join(lines), end_frame


def build_ko_throw_input_script(setup, fighter, side_name, *, include_control_probe=True):
    """Build a KO script that chips HP like the sweep KO, then walks in and throws (forward + C)."""
    text, _ = build_ko_sweep_input_script(setup, fighter, side_name, include_control_probe=False)
    lines = text.splitlines(keepends=True)[:-2]  # drop the sweep (down, down+d)
    ko_side = KO_SIDES[side_name]
    opp_prefix = "" if side_name == "P2" else "p2"
    tick = int(lines[-1].split("-")[1].split()[0]) + 1
    lines.append(f"{tick}-{tick + KO_THROW_WALK_FRAMES - 1} {ko_side.opponent_walk_btn}\n")
    tick += KO_THROW_WALK_FRAMES + 1
    lines.append(f"{tick}-{tick + 3} {ko_side.opponent_walk_btn}+{opp_prefix}c\n")
    tick += 4
    ctrl_start = tick + 100  # the hold (38-72f) and the KO fall come before the entry
    ctrl_end = ctrl_start + 80
    lines.append(f"{ctrl_start}-{ctrl_end} {ko_side.control_btn}\n")
    return "".join(lines), ctrl_end + 45


def replay_ko(fighter, side_name, setup, candidate, output, *, sweep=False, throw=False):
    label = (f"ko-throw-{side_name.lower()}" if throw else
             f"ko-sweep-{side_name.lower()}" if sweep else f"ko-{side_name.lower()}")
    out = output / f"{fighter:02x}-{label}"
    out.mkdir()
    script = out / "input.txt"
    builder = (build_ko_throw_input_script if throw else
               build_ko_sweep_input_script if sweep else build_ko_input_script)
    script_text, end_frame = builder(setup, fighter, side_name, include_control_probe=True)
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
    if throw:
        return assess_ko_throw(side_name, fighter, NEXT_TEAMMATE[fighter], trace,
                               KO_THROW_SCENARIOS[label])
    min_ko_tick = None
    if sweep:
        sweep_line = next(line for line in reversed(script_text.splitlines()) if "down+" in line)
        min_ko_tick = int(sweep_line.split("-", 1)[0])
    return assess_ko(side_name, fighter, NEXT_TEAMMATE[fighter], trace, min_ko_tick=min_ko_tick)


HELD_MASKS = {
    "P1": dict(up=1, down=2, left=4, right=8, a=16, b=32, c=64, d=128),
    # P2 starts facing left and the game records directions relative to facing, so P2's left
    # (toward P1) reads as forward, like P1's right.
    "P2": dict(p2up=1, p2down=2, p2left=8, p2right=4, p2a=16, p2b=32, p2c=64, p2d=128),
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


def pair_probe_spec():
    p1, p2 = SIDES["P1"].objects[0], SIDES["P2"].objects[0]
    return format_spec((
        Probe(LIVE_FLAG, 1), Probe(HELD_INPUT["P1"], 1), Probe(HELD_INPUT["P2"], 1),
        Probe(p1 + 0x1E, 2), Probe(p1 + 0x20, 4), Probe(p1 + 0x24, 4), Probe(p1 + 0x28, 4), Probe(p1 + 0x0F, 1),
        Probe(p2 + 0x20, 4), Probe(p2 + 0x24, 4), Probe(p2 + 0x0F, 1),
    ))


def replay_jump_pair(fighter, scenario, setup, candidate, output):
    out = output / f"{fighter:02x}-{scenario.name}"
    out.mkdir()
    script = out / "input.txt"
    tick, lines, expected = START, [setup], []
    for count, buttons in scenario.inputs:
        if buttons:
            lines.append(f"{tick}-{tick + count - 1} {buttons}\n")
        expected.extend([held_mask(buttons, "P1")] * count)
        tick += count
    script.write_text("".join(lines), encoding="ascii")
    end = tick + RECOVERY
    log = out / "probe.tsv"
    run_native(script, end, [], out / "native",
               player=candidate / "build" / "KOF 2003.exe", rom_path=candidate / "roms",
               runner=clean_native_run, verify=False,
               environment={"KOF_NATIVE_PROBE": pair_probe_spec(), "KOF_NATIVE_PROBE_LOG": str(log),
                            "KOF_NATIVE_PROBE_FIRST": str(START - 1), "KOF_ROUTE_F_REPLAY": ""})
    trace = read_pair_frames(log.read_text(encoding="ascii"), START - 1, end - 1)
    before = trace[0]
    if before.p1_state_action or before.p2_state_action or before.p1_held or before.p2_held:
        raise ValueError("match did not start from both sides' Standing Idle")
    if any(not row.live or row.p1_fighter != fighter for row in trace):
        raise ValueError("expected fighter or live round missing")
    if [row.p1_held for row in trace[1:1 + len(expected)]] != expected or trace[-1].p1_held:
        raise ValueError("native input did not match the scripted frames")
    return assess_jump_pair(scenario.name, trace)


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


def normal_references(program, stock_program):
    """Each imported normal's action, compiled step durations and adapted damage; stock defences."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import_slot"))
    import normal_attacks
    from kof_compiler import SVC_ATTACK_KINDS, stock_action_steps
    from svc_extract import OP_BOX, extract_fighter, load_svc_rom

    def near(animation):
        # KOF doubles a box's X byte and not its half-width ($016546); SVC boxes face -X.
        boxes, edges = {}, []
        for step in animation.steps:
            if step.opcode == OP_BOX and step.box:
                boxes[step.box.slot] = step.box
            elif step.is_frame and step.flags:
                edges += [-2 * box.x - box.w for slot, box in boxes.items()
                          if step.flags[0] >> slot & 1 and box.kind in SVC_ATTACK_KINDS]
        return min(edges)

    def rear(fighter):
        boxes, reach = {}, []
        for step in stock_action_steps(kof, fighter, 0x000):
            boxes.update(step['boxes'])
            reach += [box[4] - 2 * int.from_bytes(box[2:3], "big", signed=True) for slot, box in boxes.items()
                      if step['mask'] >> slot & 1 and box[0] & 0x7F < 0x20]
        return max(reach)

    def first_active_step(animation):
        boxes, frame_idx = {}, 0
        for step in animation.steps:
            if step.opcode == OP_BOX and step.box:
                boxes[step.box.slot] = step.box
            elif step.is_frame and step.flags:
                if any(step.flags[0] >> slot & 1 and box.kind in SVC_ATTACK_KINDS for slot, box in boxes.items()):
                    return frame_idx
                frame_idx += 1
        return 0

    try:
        rom = load_svc_rom(program)
        kof = stock_program.read_bytes()
        stock = normal_attacks.stock_normals(kof)
        defences = {fighter: kof[normal_attacks.KOF_DEFENCE_TABLE + 4 * fighter]
                    for fighter in normal_attacks.ORIGINAL_IDS}
        rears = {fighter: rear(fighter) for fighter in normal_attacks.ORIGINAL_IDS}
        targets = {}
        aerial_targets = {}
        for slot, config in FIGHTERS.items():
            fighter = extract_fighter(rom, config.svc_table, max_anim_id=0x80)
            damage = {row.state: row.kof_damage for row in normal_attacks.damage_table(rom, config.svc_table, stock)}
            targets[slot] = {
                state: NormalTarget(action, tuple(max(1, min(255, step.duration_frames or 1))
                                                  for step in fighter.animations[animation].steps if step.is_frame),
                                    damage[state],
                                    {defence: normal_attacks.kof_loss_range(damage[state], defence)
                                     for defence in set(defences.values())},
                                    near(fighter.animations[animation]))
                for state, (action, animation) in normal_attacks.NORMALS.items()
            }
            aerial_targets[slot] = {}
            for state, (rise_anim, fall_anim) in SVC_AERIAL_NORMAL_ANIMS.items():
                rise_durs = tuple(max(1, min(255, step.duration_frames or 1))
                                  for step in fighter.animations[rise_anim].steps if step.is_frame)
                fall_durs = tuple(max(1, min(255, step.duration_frames or 1))
                                  for step in fighter.animations[fall_anim].steps if step.is_frame)
                if rise_durs != fall_durs:
                    raise ValueError(f"slot ${slot:02X} state ${state:03X}: rise ${rise_anim:02X} {rise_durs} != fall ${fall_anim:02X} {fall_durs}")
                kof_dmg = damage[state]
                aerial_targets[slot][state] = AerialNormalTarget(
                    AERIAL_NORMAL_ACTIONS[state],
                    rise_durs,
                    kof_dmg,
                    {defence: normal_attacks.kof_loss_range(kof_dmg, defence)
                     for defence in set(defences.values())},
                    active_step=first_active_step(fighter.animations[rise_anim]),
                )
    except (IndexError, KeyError, StructError, ValueError) as error:
        raise ValueError(f"invalid SVC or stock program: {error}") from error
    return NormalReference(targets, defences, rears, aerial_targets)


def replay(fighter, scenario, setup, candidate, output, crouch_reference, walk_speed, stock, jump=None,
           normals=None, *, mugen_run=None):
    if scenario.name in PUSH_SCENARIOS:
        return replay_push(fighter, scenario, setup["P1"], candidate, output)
    if scenario.name in JUMP_PAIR_SCENARIOS:
        return replay_jump_pair(fighter, scenario, setup["P1"], candidate, output)
    if scenario.name in ("ko-p1", "ko-p2") or scenario.name in KO_SWEEP_SCENARIOS or scenario.name in KO_THROW_SCENARIOS:
        side_name = "P1" if scenario.name.endswith("-p1") else "P2"
        return replay_ko(fighter, side_name, setup[side_name], candidate, output,
                         sweep=scenario.name in KO_SWEEP_SCENARIOS, throw=scenario.name in KO_THROW_SCENARIOS)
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
    normal = normal_scenario(scenario.name)
    aerial = aerial_normal_scenario(scenario.name)
    use_normal_probe = bool(normal or aerial)
    spec = normal_probe_spec(side_name) if use_normal_probe else probe_spec(side_name)
    recovery = (GRAB_RECOVERY if grab_scenario(scenario.name)
                else DIZZY_RECOVERY if dizzy_scenario(scenario.name)
                else KNOCKDOWN_RECOVERY if knockdown_scenario(scenario.name)
                else RECOVERY)
    run_native(script, tick + recovery, [], out / "native",
               player=candidate / "build" / "KOF 2003.exe", rom_path=candidate / "roms",
               runner=clean_native_run, verify=False,
               environment={"KOF_NATIVE_PROBE": spec, "KOF_NATIVE_PROBE_LOG": str(log),
                            "KOF_NATIVE_PROBE_FIRST": str(START - 1), "KOF_ROUTE_F_REPLAY": ""})
    reader = read_normal_frames if use_normal_probe else read_frames
    trace = reader(log.read_text(encoding="ascii"), START - 1, tick + recovery - 1)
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
    if normal:
        return assess_normal(scenario.name, trace, normals.targets[fighter], normals.defences, normals.rears)
    if aerial:
        return assess_aerial_normal(scenario.name, trace, normals.aerial_targets[fighter], normals.defences, stock)
    return assess(scenario.name, trace, crouch_reference, walk_speed=walk_speed, stock=stock, jump=jump,
                  mugen_run=mugen_run)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--svc-program", type=Path, default=SVC_PROGRAM)
    parser.add_argument("--stock-program", type=Path, default=STOCK_PROGRAM)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--scenario", choices=[s.name for s in scenarios(FIGHTERS[0x30])], action="append",
                        help="replay just this scenario for all three fighters (repeatable)")
    parser.add_argument("--guile-mugen-run", action="store_true",
                        help="check Guile's eight upright run poses across the 24-frame loop")
    parser.add_argument("--chunli-mugen-run", action="store_true",
                        help="check Chun-Li's six upright run poses across the 24-frame loop")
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
        poses, walk_speeds, jumps = svc_references(program)
        normals = None
        chosen = args.scenario or [s.name for s in scenarios(FIGHTERS[0x30])]
        if any(normal_scenario(name) or aerial_normal_scenario(name) for name in chosen):
            normals = normal_references(program, stock_program)
        ground_stock = jump_stock = None
        if any(name.partition("-")[0] in ("run", "backstep") for name in chosen):
            from kof_compiler import stock_ground_motion
            ground_stock = stock_ground_motion(stock_program.read_bytes())
        if any(jump_scenario(name) or aerial_normal_scenario(name) for name in chosen):
            from kof_compiler import stock_jump_motion
            jump_stock = stock_jump_motion(stock_program.read_bytes())
        output.mkdir(parents=True, exist_ok=True)
        run_dir = Path(mkdtemp(prefix="replay-", dir=output))
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    print(f"Replay logs: {run_dir}", flush=True)

    def mugen_spec(fighter):
        if fighter == 0x30 and args.guile_mugen_run:
            return MUGEN_RUN_POSES[0x30]
        if fighter == 0x32 and args.chunli_mugen_run:
            return MUGEN_RUN_POSES[0x32]
        return None

    def run(job):
        fighter, scenario = job
        try:
            jumping = jump_scenario(scenario.name)
            aerial = aerial_normal_scenario(scenario.name)
            return replay(fighter, scenario, setup[fighter], candidate, run_dir, poses[fighter], walk_speeds[fighter],
                          jump_stock if (jumping or aerial) else ground_stock, jumps[fighter] if jumping else None,
                          normals, mugen_run=mugen_spec(fighter))
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            return Result("ERROR", str(error))

    jobs = [(slot, scenario) for slot, fighter in FIGHTERS.items()
            for scenario in scenarios(fighter, mugen_run=mugen_spec(slot))
            if scenario.name in chosen]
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
