"""Replay imported specials through the native match player (docs/specs/special-ops-specials).

The scenarios are generated from the Fighter Declaration rows (`<slug>_round.SPECIALS`, see
import_slot/specials.py): one per special, strength and side. Each one enters the move with KOF 2003's
own command reader (Ash's charge rule: 48 frames held, then the release and the button), against a
standing stock Kyo, and checks only what a player can observe:

* the fighter enters the declared special state within a few frames of the button;
* a projectile special puts a KOF 2003 projectile object in the thrower's projectile list on the
  declared spawn frame, in front of the thrower, and it travels at the declared speed;
* a projectile hit takes SVC's fraction of a life bar (SVC life 224, KOF 112) from the opponent;
* the fighter is back in Standing Idle and obeys input when the move ends;
* a move that hits several times in SVC (`Strength.svc_hits`) takes that many separate drops of life;
* a knockdown move sends the opponent into a knockdown state;
* a burning projectile (`Projectile.burn`) leaves the opponent's burn palette at the stock red fire;
* after an aerial teleport the fighter, still falling, can start the jump attacks KOF 2003 allows
  (`fall_attack_cases`).

`--stock` replays the same charge motions with stock Ash (Ventose and Nivose share the commands),
which gives the KOF 2003 reference the imported moves follow for latency, projectile list and recovery.

    py -3 -m match.specials_replay CANDIDATE OUTPUT [--fighter 0x30] [--special NAME] [--stock]
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import groupby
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
STOCK_PROGRAM = PRIVATE / "work/decryption-mame/results/kof2003-port/271-pd.bin"
START = 4880
KYO, ASH = 0x1E, 0x00
# A stock fighter with a quarter-circle + A/C projectile (state $080/$081 spawn it): the reference for the
# quarter-circle projectiles, as Ash is for the charge ones (read from the supplied program, ticket 02).
QCF_REFERENCE = 0x06
CHARGE_FRAMES = 48           # Ash's stock charge patterns need 40 frames of back or down
AIR_WAIT = 14                # frames from the jump press to entering an aerial move (HYPOTHESIS: ticket 02 checks it)
# Aerial rows whose contact needs a different jump or press height than the entry scenario (VERIFIED RUNTIME,
# ticket 03 sweeps): Chun-Li's stomp falls on a forward jump, and Youshi Ken is accepted only while the jump
# rises past the height gate. Ticket 03 Rehearsal: the gates were in SVC's scale (twice KOF's); halved, Youshi Ken
# is accepted from +12, and +16 is where it reaches the opponent (VERIFIED RUNTIME, chunli-v7).
SCENARIO_JUMP = {"yousou-kyaku": "up-forward"}
SCENARIO_AIR_WAIT = {"yousou-kyaku": 12, "youshi-ken": 16}
# Rows that only connect close to the opponent (Tenshokyaku whiffs from 60 px).
CLOSE_ROWS = ("tenshokyaku",)
PATTERN_STEP = 4             # frames per input of a pattern motion (VERIFIED RUNTIME in SVC; KOF's windows are wider)
RUN_BUTTON_DELAY = 16        # frames from the first tap to the button: inside the run, past its start
ENTRY_WINDOW = 6             # frames after the button for the state to commit
RECOVERY_SLACK = 40          # frames after the SVC length for the return to Standing Idle
SPAWN_TOLERANCE = 2          # frames
OFFSET_TOLERANCE_PX = 4
FIGHTER_X = {"P1": 300, "P2": 460}
LONG_MELEE_X = {"P1": 315, "P2": 445}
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
# The opponent's states after a knockdown hit: the launched and falling states, and the sweep's (VERIFIED RUNTIME).
KNOCKDOWN_STATES = frozenset((*range(0x0FA, 0x118), 0x120, 0x121))
# A hit by an attack step of burn class N (+$50 bits 3-5) sets the defender's palette byte (+$91) to this
# table's Nth byte: Kyo's red fire is class 1, the first entry (VERIFIED STATIC and RUNTIME).
BURN_PALETTE_TABLE = 0x0A5BAE
BURN_PALETTE_OFFSET = 0x91
# Jump attacks after an aerial teleport: the button is pressed this many frames after the teleport's own,
# when Dhalsim has reappeared and is falling (the teleport lasts 64 frames on the ground, 77 from a jump).
# It must land while he is still at or above the air command attacks' minimum height (air_height 32 px, as
# SVC): at +66 he has fallen to ~21 px and the command records rightly refuse (VERIFIED RUNTIME, qwen-02
# teleheight.py); at +60 he is ~48 px up and falling, and air back+C / down+D start.
FALL_ATTACK_DELAY = 60
STOCK_AIR_C = 0x052
FALL_ATTACKS = (("air-c", None, "c"), ("air-back-c", "back", "c"), ("air-down-d", "down", "d"))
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
    import chunli_round
    return {0x30: guile_round.SPECIALS, 0x31: dhalsim_round.SPECIALS, 0x32: chunli_round.SPECIALS}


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


def motion_lines(motion, button, side, start, air=False, air_jump="up", air_wait=None):
    """The motion with KOF's reader, then the button(s): returns (lines, button frame).

    Charge motions hold, release and press; pattern motions enter each direction for PATTERN_STEP frames
    and press the buttons together on the last one; a single direction is held with the button; 'button'
    presses the buttons with no direction. An aerial move jumps first (air_jump) and enters the motion
    AIR_WAIT frames later."""
    p = "" if side == "P1" else "p2"
    back, forward = ("left", "right") if side == "P1" else ("right", "left")
    if air:
        lines, press = motion_lines(motion, button, side, start + (AIR_WAIT if air_wait is None else air_wait))
        resolved = {"forward": forward, "back": back}
        jump = "+".join(f"{p}{resolved.get(name, name)}" for name in air_jump.split("-"))
        return [f"{start}-{start + 1} {jump}\n", *lines], press
    if motion == "button":
        press = start + 2
        return [f"{press}-{press + 1} {'+'.join(f'{p}{letter}' for letter in button)}\n"], press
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


CHAIN_LAND_FRAMES = 140      # the jump and the move are over (the fighter is standing again) by then


def replay(candidate, out, fighter, side, special, strength, extra=(), *, opponent=KYO, more=(),
           positions=FIGHTER_X, extra_frames=0, motion=None, script_lines=None):
    """`more` are input lines added after the thrower's (the opponent's, or a second command)."""
    p1, p2 = (fighter, opponent) if side == "P1" else (opponent, fighter)
    setup = match_setup(candidate / "round-intro-30.txt", side="P1")
    lines, press = motion_lines(motion or special.motion, strength.button, side, START, air=special.aerial,
                                air_jump=SCENARIO_JUMP.get(special.name, special.aerial_jump or "up"),
                                air_wait=SCENARIO_AIR_WAIT.get(special.name))
    if script_lines is not None:
        lines = script_lines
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


def hp_drops(rows):
    """(tick, life lost) for every frame on which the opponent lost life: one entry per separate hit."""
    ticks = sorted(rows)
    return [(b, rows[a].opponent_hp - rows[b].opponent_hp) for a, b in zip(ticks, ticks[1:])
            if rows[b].opponent_hp < rows[a].opponent_hp]


def is_knockdown(special, strength):
    return special.knockdown if strength.knockdown is None else strength.knockdown


def assess(candidate, out, fighter, side, special, strength, motion=None):
    pos = (FIGHTER_X if (special.projectile is not None and not special.projectile.follow_owner)
           else RUN_MELEE_X if (motion or special.motion) == "run"
           else LONG_MELEE_X if special.name == "down-forward-high-command"
           else CLOSE_MELEE_X if (motion or special.motion) == "back" or special.name in CLOSE_ROWS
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
        drops = hp_drops(rows)
        if strength.svc_hits:
            # Each hit is a separate drop of life; the first one is SVC's fraction (later ones are scaled).
            if len(drops) != strength.svc_hits:
                raise ValueError(f"{len(drops)} separate hits, SVC {strength.svc_hits}"
                                 f" (life lost per hit: {[loss for _, loss in drops]})")
            detail += f", {len(drops)} hits {[loss for _, loss in drops]} HP"
            lost = drops[0][1]
        else:
            lost = before - after
            detail += f", {lost} HP" if hit_loss else ""
        if hit_loss:
            low = KOF_LIFE * hit_loss[0] // SVC_LIFE - 1
            high = -(-KOF_LIFE * hit_loss[1] // SVC_LIFE) + 1
            if not low <= lost <= high:
                raise ValueError(f"opponent lost {lost} HP, SVC fraction gives {low}-{high} of {KOF_LIFE}")
        if is_knockdown(special, strength):
            seen = list(dict.fromkeys(rows[tick].opponent_state_action >> 16 for tick in sorted(rows) if tick >= press))
            if not KNOCKDOWN_STATES.intersection(seen):
                raise ValueError("the opponent was not knocked down; his states: " + ", ".join(f"${s:03X}" for s in seen))
            detail += ", knockdown"
        return detail
    spawn = strength.projectile_spawn or (special.projectile.spawn_frame, special.projectile.offset_x,
                                         special.projectile.offset_y)
    expected_spawn = spawn[0] or None
    allocation = projectile_track(rows, entry, expected_spawn=expected_spawn)
    if allocation is None:
        window = f" within {SPAWN_TOLERANCE} frames of the declared spawn (+{expected_spawn})" if expected_spawn else ""
        raise ValueError(f"no projectile object appeared in the thrower's projectile list{window}")
    address, ticks = allocation
    spawned = ticks[0]
    flight, extras, _ = replay(candidate, out / "flight", fighter, side, special, strength, projectile_probes(address),
                              positions=pos, motion=motion)
    if projectile_track(flight, entry, expected_spawn=expected_spawn) != allocation:
        raise ValueError("the projectile allocation differed between the planning and flight replays")
    track = [(tick, signed(extras[tick][2]) / specials.ONE_PIXEL) for tick in ticks]
    sign = 1 if side == "P1" else -1   # both sides start facing the opponent
    # The stock allocator copies the thrower's x; the object is placed on that frame or a later one.
    placed = next((i for i, (tick, x) in enumerate(track) if x != signed(flight[tick].x) / specials.ONE_PIXEL), 0)
    offset = sign * (track[placed][1] - signed(flight[track[placed][0]].x) / specials.ONE_PIXEL)
    if spawn[1] and abs(offset - spawn[1]) > OFFSET_TOLERANCE_PX:
        raise ValueError(f"projectile placed {offset:.1f}px in front, SVC {spawn[1]}px")
    moving = [round(sign * (b[1] - a[1]) * specials.ONE_PIXEL) for a, b in zip(track[placed:], track[placed + 1:])]
    steps = [step for step in moving if step][:5]
    if strength.projectile_speed and set(steps) != {strength.projectile_speed}:
        raise ValueError(f"projectile steps {sorted(set(s / specials.ONE_PIXEL for s in steps))} px, SVC "
                         f"{strength.projectile_speed / specials.ONE_PIXEL} px per frame")
    detail += f", projectile +{spawned - entry}f, placed +{track[placed][0] - spawned}f at {offset:.0f}px, " \
              f"steps {sorted(set(s / specials.ONE_PIXEL for s in steps))}px"
    before, after = rows[START - 1].opponent_hp, rows[max(rows)].opponent_hp
    hit_loss = strength.svc_hit_loss or special.svc_hit_loss
    if hit_loss:
        low = KOF_LIFE * hit_loss[0] // SVC_LIFE - 1
        high = -(-KOF_LIFE * hit_loss[1] // SVC_LIFE) + 1
        if not low <= before - after <= high:
            raise ValueError(f"opponent lost {before - after} HP, SVC fraction gives {low}-{high} of {KOF_LIFE}")
    if special.projectile.burn and hit_loss:
        detail += f", {burn_check(candidate, out / 'burn', fighter, side, special, strength, pos, motion)}"
    return detail + f", {before - after} HP"


def burn_check(candidate, out, fighter, side, special, strength, positions, motion):
    """The opponent's burn palette after the hit equals the stock one for the stock fire class."""
    import special_moves  # noqa: E402
    program = STOCK_PROGRAM.read_bytes()
    fire_class = special_moves.stock_hit_rules(program)[1]
    expected = program[BURN_PALETTE_TABLE + fire_class - 1]
    opponent = SIDES["P2" if side == "P1" else "P1"].objects[0]
    rows, extras, press = replay(candidate, out, fighter, side, special, strength,
                                 (Probe(opponent + BURN_PALETTE_OFFSET, 1),), positions=positions, motion=motion)
    if not hp_drops(rows):
        raise ValueError("the hit never landed, so the burn could not be checked")
    seen = sorted({extras[tick][0] for tick in rows if tick >= press})
    if expected not in seen:
        raise ValueError(f"the opponent's burn palette never became ${expected:02X} (class {fire_class}); "
                         f"values seen: {', '.join(f'${v:02X}' for v in seen)}")
    return f"burn ${expected:02X}"


def air_attack_states(fighter):
    """Attack name -> the state KOF 2003 or the fighter's own row enters, for the jump attacks to try."""
    rows = {special.name: special for special in declarations()[fighter]}
    if "air-back-command" not in rows or "air-dive" not in rows:
        return {}
    return {"air-c": STOCK_AIR_C,
            "air-back-c": next(s.state for s in rows["air-back-command"].strengths if s.button == "c"),
            "air-down-d": next(s.state for s in rows["air-dive"].strengths if s.button == "d")}


def fall_attack_cases(fighter):
    """(special, strength, attack, side) for every aerial teleport strength, jump attack and side."""
    states = air_attack_states(fighter)
    return [(special, strength, attack, side) for special in declarations()[fighter]
            if special.aerial for strength in special.strengths
            if strength.teleport is not None and strength.teleport.fall_animation is not None
            for attack, _, _ in FALL_ATTACKS if attack in states for side in SIDES]


def assess_fall_attack(candidate, out, fighter, side, special, strength, attack):
    """Teleport in the air, then press a jump attack while falling: the fighter must enter its state."""
    _, direction, button = next(item for item in FALL_ATTACKS if item[0] == attack)
    expected = air_attack_states(fighter)[attack]
    _, press = motion_lines(special.motion, strength.button, side, START, air=True)
    at = press + FALL_ATTACK_DELAY
    if direction:
        lines, attack_press = motion_lines(direction, button, side, at - 2)
    else:
        prefix = "" if side == "P1" else "p2"
        lines, attack_press = [f"{at}-{at + 1} {prefix}{button}\n"], at
    rows, _, press = replay(candidate, out, fighter, side, special, strength, more=lines, positions=FIGHTER_X)
    if rows[press + 3].state != strength.state:
        raise ValueError(f"the teleport ${strength.state:03X} did not start")
    entry = next((tick for tick in sorted(rows) if attack_press <= tick <= attack_press + ENTRY_WINDOW
                  and rows[tick].state == expected), None)
    if entry is None:
        seen = ", ".join(f"${s:03X}" for s in dict.fromkeys(rows[t].state for t in sorted(rows) if t >= attack_press - 2))
        raise ValueError(f"no ${expected:03X} within {ENTRY_WINDOW} frames of the {attack} press; states: {seen}")
    return f"${expected:03X} at +{entry - attack_press}f after the teleport's fall began"


# Frames the stock fireball's input waits so that it meets the imported ball (VERIFIED RUNTIME, ticket 03: the
# stationary ball and the fast one meet a fireball thrown on the same frame and 8 frames later respectively;
# without the delay the fast ball reaches the stock fighter before the two cross).
CLASH_DELAY = {"c": 8}


YOUSHI_CHAIN_GAP = 8         # frames between the two C presses of a chained Youshi Ken (SVC chains at +10 and +20)
CHAIN_SCENARIOS = ("chain", "neutral-jump", "second-jump", "spent-chain")


def chain_cases(fighter, names=None):
    """(scenario, side) for the Youshi Ken chain controls: a row that declares chain_from has them."""
    return [(scenario, side) for special in declarations()[fighter]
            if special.chain_from is not None and (not names or special.chain_from in names)
            for scenario in CHAIN_SCENARIOS for side in SIDES]


def assess_chain(candidate, out, fighter, side, scenario):
    """The second C of Youshi Ken and its neighbours (specials ticket 03, bounce and chain open points)."""
    by_name = {special.name: special for special in declarations()[fighter]}
    first = by_name[next(s.chain_from for s in by_name.values() if s.chain_from)]
    strength = first.strengths[0]
    stomp = next(s for s in by_name.values() if s.chain_from == first.name).strengths[0]
    prefix = "" if side == "P1" else "p2"
    jump = SCENARIO_JUMP.get(first.name, first.aerial_jump or "up")
    wait = SCENARIO_AIR_WAIT.get(first.name)
    lines, press = motion_lines(first.motion, strength.button, side, START, air=True, air_jump=jump, air_wait=wait)
    second = None
    if scenario == "neutral-jump":
        lines, press = motion_lines(first.motion, strength.button, side, START, air=True, air_jump="up", air_wait=wait)
    elif scenario == "chain":
        second = press + YOUSHI_CHAIN_GAP
        lines += [f"{second}-{second + 1} {prefix}{strength.button}\n"]
    elif scenario in ("second-jump", "spent-chain"):
        again = press + CHAIN_LAND_FRAMES
        more, second = motion_lines(first.motion, strength.button, side, again, air=True, air_jump=jump, air_wait=wait)
        lines += more
        if scenario == "spent-chain":
            lines += [f"{second + YOUSHI_CHAIN_GAP}-{second + YOUSHI_CHAIN_GAP + 1} {prefix}{strength.button}\n"]
    rows, _, press = replay(candidate, out, fighter, side, first, strength, more=[], positions=FIGHTER_X,
                            extra_frames=CHAIN_LAND_FRAMES + 80, script_lines=lines)
    states = lambda lo, hi: [rows[t].state for t in sorted(rows) if lo <= t <= hi]
    if scenario == "chain":
        if rows[press + 3].state != strength.state:
            raise ValueError(f"the first press did not enter ${strength.state:03X}")
        if stomp.state not in states(second, second + ENTRY_WINDOW + 2):
            raise ValueError(f"the second C did not enter the stomp ${stomp.state:03X}")
        return f"${strength.state:03X}, then the stomp ${stomp.state:03X} {YOUSHI_CHAIN_GAP}f later"
    if scenario == "neutral-jump":
        seen = {strength.state, stomp.state} & set(states(press, press + 60))
        if seen:
            raise ValueError(f"a neutral jump entered ${sorted(seen)[0]:03X}")
        return "a neutral-jump C stays a normal"
    entered = states(second, second + ENTRY_WINDOW + 2)
    if strength.state not in entered:
        raise ValueError(f"the new jump's C entered {[hex(v) for v in dict.fromkeys(entered)]}")
    if scenario == "second-jump" and stomp.state in states(second, second + 40):
        raise ValueError("the new jump's C reached the stomp without a second press")
    if scenario == "spent-chain":
        third = second + YOUSHI_CHAIN_GAP
        if stomp.state not in states(third, third + ENTRY_WINDOW + 2):
            raise ValueError("the second C of the new Youshi Ken did not stomp")
    return f"a new diagonal jump's C enters ${strength.state:03X}, not the stomp"


def kyo_clash_cases(fighter, names=None):
    """Clash controls with a stock quarter-circle fireball for projectiles whose motion has no stock reference
    (Kikoken's HCF).

    KOF 2003 has no half-circle projectile, so the control crosses motions: the imported projectile meets the
    reference fighter's quarter-circle fireball and both die by the stock clash rule (ticket 03). Stock Kyo
    (0x1E) throws nothing on this input, hence QCF_REFERENCE."""
    referenced = {row.motion for row in STOCK_REFERENCES}
    return [(special, strength, side) for special in declarations()[fighter]
            if special.projectile is not None and not special.projectile.follow_owner
            and special.motion not in referenced and (not names or special.name in names)
            for strength in special.strengths for side in SIDES]


def assess_kyo_clash(candidate, out, fighter, side, special, strength):
    opponent = "P2" if side == "P1" else "P1"
    more, _ = motion_lines("quarter-circle-forward", "c", opponent, START + CLASH_DELAY.get(strength.button, 0))
    watched = (*(Probe(PROJECTILE_LISTS[opponent] + 4 * slot, 4) for slot in range(4)),
               Probe(KO_SIDES[side].member0_addr + 0x1C, 2))
    rows, extras, press = replay(candidate, out, fighter, side, special, strength, watched, opponent=QCF_REFERENCE,
                                 more=more, positions={"P1": 270, "P2": 490}, extra_frames=80)
    ticks = [tick for tick in sorted(rows) if tick >= press]
    own = [set(live_projectiles(rows[tick])) for tick in ticks]
    theirs = [{v for v in extras[tick][:4] if not v & 0x80000000} for tick in ticks]
    if not any(own) or not any(theirs):
        raise ValueError("one of the two projectiles never appeared")
    if rows[max(rows)].opponent_hp != rows[START - 1].opponent_hp or extras[max(rows)][4] != extras[START - 1][4]:
        raise ValueError("a life bar changed on the clash")
    if own[-1] or theirs[-1]:
        raise ValueError("a projectile survived the clash")
    return f"clash with Kyo: both destroyed, no life lost"


def cases(fighter, stock, names=None):
    declared = declarations()[fighter]
    rows = ([row for row in STOCK_REFERENCES if row.motion in {s.motion for s in declared if not s.command_attack}]
            if stock else declared)
    return [(special, strength, motion, side) for special in rows if not names or special.name in names
            if special.chain_from is None       # a chained row is entered only by its parent's scenario
            for strength in special.strengths for motion in special.motions() for side in SIDES]


def attached_recovery_cases(fighter, names=None):
    cases = []
    for special in declarations()[fighter]:
        if special.name not in ("yoga-flame", "yoga-blast") or (names and special.name not in names):
            continue
        outcomes = ("hit", "guard", "whiff") if special.name == "yoga-flame" else ("hit", "whiff")
        for strength in special.strengths:
            controls = (*outcomes, "clash") if special.name == "yoga-flame" and strength.button == "a" else outcomes
            cases.extend((special, strength, side, outcome) for side in SIDES for outcome in controls)
    return cases


def assess_attached_recovery(candidate, out, fighter, special, strength, side, outcome):
    opponent = "P2" if side == "P1" else "P1"
    prefix, back = ("p2", "right") if opponent == "P2" else ("", "left")
    owner = SIDES[side].objects[0]
    target = SIDES[opponent].objects[0]
    inputs = []
    positions = MELEE_X
    airborne = special.name == "yoga-blast"
    if outcome == "guard":
        inputs = [f"{START}-{START + 110} {prefix}down+{prefix}{back}\n"]
    elif outcome == "hit" and airborne:
        inputs = [f"{START + 28}-{START + 30} {prefix}up\n"]
    elif outcome == "whiff" and not airborne:
        positions = {"P1": 270, "P2": 490}
    probes = (Probe(owner + 0x150, 1), Probe(target + 0x28, 4))
    opponent_id = KYO
    if outcome == "clash":
        positions = {"P1": 280, "P2": 480}
        inputs, _ = motion_lines("quarter-circle-forward", "c", opponent, START)
        opponent_id = fighter
        probes += (Probe(PROJECTILE_LISTS[opponent], 4), Probe(KO_SIDES[side].member0_addr + 0x1C, 2))
    rows, extra, press = replay(candidate, out, fighter, side, special, strength, probes,
                               more=inputs, positions=positions, opponent=opponent_id)
    drops = hp_drops(rows)
    if outcome in ("whiff", "clash") and drops:
        raise ValueError(f"{outcome} lost HP: {drops}")
    if outcome in ("hit", "guard"):
        if len(drops) != 1:
            raise ValueError(f"expected one {outcome} contact, got {drops}")
        contact, damage = drops[0]
        defended = rows[contact + 2].opponent_state_action >> 16 in range(0x029, 0x02F)
        if defended != (outcome == "guard"):
            raise ValueError(f"expected {outcome}, got {'guard' if defended else 'hit'} ({damage} HP)")
        if airborne and signed(extra[contact - 1][1]) <= 0:
            raise ValueError("Yoga Blast did not hit an airborne opponent")
    in_move = [tick for tick, row in rows.items() if tick >= press and row.state == strength.state]
    phases = [next(group) for _, group in groupby(in_move, lambda tick: rows[tick].state_action)]
    if len(phases) != 3:
        raise ValueError(f"expected startup, hold and recovery, observed {len(phases)} phases")
    _, hold, recovery = phases
    hold_ticks = (extra[recovery][0] - extra[hold][0]) & 0xFF
    if outcome == "clash":
        attached = projectile_track(rows, press, expected_spawn=special.projectile.spawn_frame + 1)
        opposing_ticks = [tick for tick in rows if extra[tick][2] < 0x80000000]
        if (attached is None or not opposing_ticks or not set(attached[1]).intersection(opposing_ticks)
                or attached[1][-1] >= recovery or opposing_ticks[-1] >= recovery
                or extra[min(rows)][3] != extra[max(rows)][3]):
            raise ValueError("the attached flame and the travelling fireball did not clash during the hold")
    if outcome in ("whiff", "clash"):
        # Preserve the native no-contact action lengths measured on the approved build.
        expected = {"a": 21, "b": 18, "c": 40, "d": 34}[strength.button]
        if hold_ticks != expected or recovery - hold != expected:
            raise ValueError(f"{outcome} held {hold_ticks} animation ticks / {recovery - hold} frames, expected {expected}")
    else:
        if outcome == "guard" and recovery - hold != 4:
            raise ValueError(f"guard held {recovery - hold} frames, expected 4")
        if recovery < contact:
            raise ValueError(f"recovery began before the {outcome}")
        if hold_ticks != 4:
            raise ValueError(f"{outcome} held {hold_ticks} animation ticks, expected 4")
    return f"{outcome}: hold {hold_ticks} animation ticks"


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

    def run_fall(case):
        special, strength, attack, side = case
        name = f"{args.fighter:02x}-{special.name}-{strength.button}-{attack}-{side.lower()}"
        try:
            return name, "PASS", assess_fall_attack(candidate, run_dir / name, args.fighter, side, special,
                                                   strength, attack)
        except (ValueError, OSError, CalledProcessError, KeyError, StopIteration, IndexError) as error:
            return name, "FAIL", str(error)

    falls = [] if args.stock else [case for case in fall_attack_cases(args.fighter)
                                   if not args.special or case[0].name in args.special]
    def run_attached(case):
        special, strength, side, outcome = case
        name = f"{args.fighter:02x}-{special.name}-{strength.button}-{side.lower()}-{outcome}-recovery"
        try:
            detail = assess_attached_recovery(candidate, run_dir / name, args.fighter, *case)
            return name, "PASS", detail
        except (ValueError, OSError, CalledProcessError, KeyError, StopIteration, IndexError) as error:
            return name, "FAIL", str(error)

    attached = [] if args.stock else attached_recovery_cases(args.fighter, args.special)

    def run_kyo_clash(case):
        special, strength, side = case
        name = f"{args.fighter:02x}-{special.name}-{strength.button}-{side.lower()}-kyo-clash"
        try:
            return name, "PASS", assess_kyo_clash(candidate, run_dir / name, args.fighter, side, special, strength)
        except (ValueError, OSError, CalledProcessError, KeyError, StopIteration, IndexError) as error:
            return name, "FAIL", str(error)

    kyo_clashes = [] if args.stock else kyo_clash_cases(args.fighter, args.special)

    def run_chain(case):
        scenario, side = case
        name = f"{args.fighter:02x}-youshi-ken-{scenario}-{side.lower()}"
        try:
            return name, "PASS", assess_chain(candidate, run_dir / name, args.fighter, side, scenario)
        except (ValueError, OSError, CalledProcessError, KeyError, StopIteration, IndexError) as error:
            return name, "FAIL", str(error)

    chains = [] if args.stock else chain_cases(args.fighter, args.special)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = (*pool.map(run, cases(args.fighter, args.stock, args.special)), *pool.map(run_fall, falls),
                   *pool.map(run_attached, attached), *pool.map(run_kyo_clash, kyo_clashes),
                   *pool.map(run_chain, chains))
    for name, status, detail in results:
        print(f"{name:32s} {status}  {detail}", flush=True)
    failed = sum(status != "PASS" for _, status, _ in results)
    print(f"{len(results) - failed}/{len(results)} passed", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
