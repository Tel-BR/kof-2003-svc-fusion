"""Replay Basic Combat guard and guarding KOs through the native match player."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
from subprocess import CalledProcessError
from tempfile import mkdtemp
from typing import NamedTuple

from match import ym_trace
from match.idle_proof import LIVE_FLAG, SIDES
from match.probe_log import Probe, format_spec, read_log
from match.run import ROOT, run_native
from match.trio_fault_replay import FIGHTERS, HELD_INPUT, KO_SIDES, match_setup


PRIVATE = ROOT / "private"
START = 4880
KYO, IORI = 0x1E, 0x1F
GUARD_START = {False: 0x029, True: 0x02C}
GUARD_TYPE = {False: 0x1C, True: 0x1D}
# Stock Kyo under the same Guile inputs, both sides. Relative to the attacker's input script.
NORMAL_TIMING = {False: (6, 11, 38, 39), True: (5, 12, 29, 44)}
NORMAL_PUSHBACK = {False: 45.34, True: 23.61}
STOCK_BLOCK_SAMPLE = (0x218B, 0x2190)
KO_OUTCOMES = ("team", "last")
INELIGIBLE_GUARDS = {"low": False, "overhead": True}


class Frame(NamedTuple):
    live: int
    active: int
    fighter: int
    state_action: int
    x: int
    hit_type: int
    hp: int
    member_flags: int
    handler: int
    successor: int
    successor_id: int
    change_flags: int
    opponent: int
    opponent_state_action: int
    held: int

    @property
    def state(self):
        return self.state_action >> 16


def setup_probe(side):
    opponent = "P2" if side == "P1" else "P1"
    defender, successor = SIDES[side].objects[:2]
    attacker = SIDES[opponent].objects[0]
    member = KO_SIDES[side].member0_addr
    probes = (
        Probe(LIVE_FLAG, 1), Probe(SIDES[side].pointer, 4),
        Probe(defender + 0x1E, 2), Probe(defender + 0x20, 4), Probe(defender + 0x24, 4),
        Probe(defender + 0xD2, 1), Probe(member + 0x1C, 2), Probe(member, 1), Probe(defender, 4),
        Probe(successor + 0x20, 4), Probe(successor + 0x1E, 2), Probe(defender + 0xDE, 1),
        Probe(attacker + 0x1E, 2), Probe(attacker + 0x20, 4),
        Probe(HELD_INPUT[side], 1),
    )
    return probes


def replay(candidate, out, side, fighter, crouch, outcome):
    lethal = outcome in KO_OUTCOMES
    opponent = IORI if lethal else 0x30
    p1, p2 = (fighter, opponent) if side == "P1" else (opponent, fighter)
    setup = match_setup(candidate / "round-intro-30.txt", side="P1")
    prefix, back, attack_prefix, forward = ("", "left", "p2", "left") if side == "P1" else (
        "p2", "right", "", "right")
    guard = f"{prefix}{back}" + (f"+{prefix}down" if crouch else "")
    # A chip-capable stock special exercises the engine KO path. The normal never needs a health poke.
    if lethal:
        # Iori's back quarter-circle + A, which deals chip damage in stock KOF 2003.
        attack_back = "left" if forward == "right" else "right"
        attacks = [(START, START + 1, f"{attack_prefix}down"),
                   (START + 2, START + 3, f"{attack_prefix}down+{attack_prefix}{attack_back}"),
                   (START + 4, START + 5, f"{attack_prefix}{attack_back}+{attack_prefix}a")]
    elif outcome == "overhead":
        attacks = [(START, START + 7, f"{attack_prefix}up"), (START + 33, START + 34, f"{attack_prefix}c")]
    else:
        attack = f"{attack_prefix}down+{attack_prefix}b" if crouch or outcome == "low" else f"{attack_prefix}c"
        attacks = [(START + 3, START + 4, attack)]
    # Release just after contact to measure the full blockstun even for the light normal.
    hold = {"normal": 14, "low": 91, "overhead": 91}.get(outcome, 30)
    lines = [setup, f"{START}-{START + hold - 1} {guard}\n"]
    lines.extend(f"{first}-{last} {keys}\n" for first, last, keys in attacks)
    if outcome == "team":
        lines.append(f"{START + 30}-{START + 100} {prefix}down\n")
    out.mkdir(parents=True, exist_ok=True)
    script = out / "input.txt"
    script.write_text("".join(lines), encoding="ascii")

    # Set up a reproducible spacing and, for KO scenarios only, leave the victim at zero HP.
    # Two teammate KO flags give the last-member case without a change to the guard/KO state.
    pokes = {}
    for name, x in (("P1", 300), ("P2", 328)):
        address = SIDES[name].objects[0] - 0x100000 + 0x24
        pokes[address], pokes[address + 1] = divmod(x, 256)
    member = KO_SIDES[side].member0_addr
    if lethal:
        pokes[member + 0x1D] = 0
    if outcome == "last":
        pokes[member + 0x100] = pokes[member + 0x200] = 0x80
    poke_values = ",".join(f"{address:#x}={value}" for address, value in pokes.items())
    log = out / "probe.tsv"
    audio = {"KOF_YM_TRACE": str(out / "ym.tsv")} if outcome == "normal" else {}
    probes = setup_probe(side)
    run_native(script, START + 160, [], out / "native", player=candidate / "build/KOF 2003.exe",
               rom_path=candidate / "roms", verify=False,
               environment={"KOF_REHEARSAL_FORCE": f"0x30:{p1:#x}",
                            "KOF_REHEARSAL_P2_TEAM": f"{p2:#x},0x0f,0x03",
                            "KOF_REHEARSAL_POKE": f"{START - 2}:{poke_values}",
                            "KOF_NATIVE_PROBE": format_spec(probes), "KOF_NATIVE_PROBE_FIRST": str(START - 1),
                            "KOF_NATIVE_PROBE_LOG": str(log), **audio})
    rows = {tick: Frame(*(int(value, 16) for value in values))
            for tick, values in read_log(log.read_text(encoding="ascii"), len(probes)).items()}
    initial = rows[START - 1]
    if (initial.fighter, initial.opponent, initial.state, initial.opponent_state_action >> 16) != (
            fighter, opponent, 0, 0):
        raise ValueError("match did not start with the designated fighters in Standing Idle")
    if not initial.live or initial.hp != (0 if lethal else 112):
        raise ValueError("unexpected life or round state before the guard input")
    return rows


def assess(rows, side, crouch, outcome):
    start = GUARD_START[crouch]
    hit_type = GUARD_TYPE[crouch]
    contact = next((tick for tick, row in rows.items() if row.hit_type == hit_type
                    and row.state in (start, start + 1)), None)
    if contact is None:
        raise ValueError(f"no blocked contact (${hit_type:02X}); states seen: "
                         + ", ".join(f"${state:03X}" for state in dict.fromkeys(row.state for row in rows.values())))
    if outcome in INELIGIBLE_GUARDS:
        hits = [(tick, row) for tick, row in rows.items() if row.hp < rows[START - 1].hp]
        state, damage = (0x0F2, 9) if outcome == "overhead" else (0x0E6, 2)
        if not hits:
            raise ValueError(f"{outcome} attack did no damage against the wrong stance")
        tick, struck = hits[0]
        held = 6 if crouch else 4
        if (not contact < tick or struck.held != held or struck.state != state
                or rows[START - 1].hp - struck.hp != damage):
            raise ValueError(f"{outcome} attack did not hit the wrong stance like stock")
        return f"{outcome} hit at +{tick - START}f, {damage} damage despite held guard"

    if outcome == "normal":
        entered = next((tick for tick, row in rows.items() if row.state == start + 1), None)
        released = next((tick for tick, row in rows.items() if row.state == start + 2 and tick > contact), None)
        neutral = next((tick for tick, row in rows.items() if row.state == 0 and tick > contact), None)
        expected = tuple(START + tick for tick in NORMAL_TIMING[crouch])
        # KOF updates the two fighters in order. The right-side crouching guard can enter one frame earlier.
        first = expected[0] - (crouch and side == "P2")
        if entered != first or (contact, released, neutral) != expected[1:]:
            raise ValueError(f"entry/contact/release/neutral timings differ from stock: "
                             f"{entered}/{contact}/{released}/{neutral}")
        final = rows[max(rows)]
        if final.state != 0 or final.hp != rows[START - 1].hp:
            raise ValueError("normal block took damage or did not return to neutral")
        pushback = abs(final.x - rows[contact].x) / 65536
        if abs(pushback - NORMAL_PUSHBACK[crouch]) > 0.01:
            raise ValueError(f"pushback {pushback:.2f}px differs from stock")
        return f"guard at +{entered - START}f, contact +{contact - START}f, " \
               f"release +{released - START}f, {pushback:.2f}px pushback"

    ko_tick = next((tick for tick, row in rows.items() if row.member_flags & 0x80), None)
    if ko_tick is None or rows[ko_tick - 1].state != start + 1 or rows[ko_tick - 1].hit_type != hit_type:
        raise ValueError("a depleted life bar did not reach KO from a blocked hit")
    h = ko_tick - 1
    ko = rows[ko_tick]
    if ko.state_action != 0x0DD0234 or not ko.member_flags & 0x80:
        raise ValueError(f"expected guarding KO at H+1, saw ${ko.state_action:08X}")
    if any(row.state == 0 for tick, row in rows.items() if tick >= ko_tick):
        raise ValueError("defeated fighter returned to neutral after guarding KO")
    if outcome == "team":
        entry = rows[h + 2]
        if not ko.change_flags & 8 or entry.successor != 0x03F0384 or entry.active != SIDES[side].objects[1]:
            raise ValueError("the successor did not enter at H+2")
        if entry.successor_id != rows[START - 1].successor_id:
            raise ValueError("the entering fighter differs from the queued teammate")
        if rows[h + 22].successor >> 16 or rows[h + 23].successor >> 16 != 4:
            raise ValueError("the successor did not regain control after the 20-frame entry")
    else:
        if rows[h + 2].live or ko.handler != 0x040040:
            raise ValueError("last fighter KO did not end the round at H+2")
        if any(row.change_flags & 8 or row.successor >> 16 == 0x03F
               for tick, row in rows.items() if tick >= ko_tick):
            raise ValueError("last fighter KO requested a replacement")
        victory = next((tick for tick, row in rows.items() if row.opponent_state_action >> 16 == 0x0C3), None)
        if victory is None or rows[victory - 1].opponent_state_action >> 16:
            raise ValueError("winner did not enter victory on the frame after returning to neutral")
    return f"chip KO at +{h - START}f, $0DD on H+1 ({outcome})"


def assess_block_audio(log, crouch):
    contact = START + NORMAL_TIMING[crouch][1]
    keys = ym_trace.keyons(ym_trace.read_log(log.read_text(encoding="ascii")))
    if not any(contact <= key.frame < contact + 10 and key.engine == "A"
               and (key.start, key.end) == STOCK_BLOCK_SAMPLE for key in keys):
        raise ValueError("the stock guard sample did not play after contact")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--stock", action="store_true", help="measure the same guard cases with stock Kyo")
    options = ("normal", *KO_OUTCOMES, *INELIGIBLE_GUARDS)
    parser.add_argument("--outcome", choices=options, action="append")
    args = parser.parse_args(argv)
    candidate, output = args.candidate.resolve(), args.output.resolve()
    if not all(path.is_relative_to(PRIVATE.resolve()) for path in (candidate, output)):
        parser.error("candidate and output must be under private/")

    output.mkdir(parents=True, exist_ok=True)
    run_dir = Path(mkdtemp(prefix="run-", dir=output))
    print(f"Replay evidence: {run_dir}", flush=True)
    outcomes = tuple(dict.fromkeys(args.outcome or options))
    cases = (case for case in product((KYO,) if args.stock else FIGHTERS, SIDES, (False, True), outcomes)
             if case[3] not in INELIGIBLE_GUARDS or case[2] == INELIGIBLE_GUARDS[case[3]])

    def run(case):
        fighter, side, crouch, outcome = case
        name = f"{fighter:02x}-{side.lower()}-{'crouch' if crouch else 'stand'}-{outcome}"
        try:
            rows = replay(candidate, run_dir / name, side, fighter, crouch, outcome)
            detail = assess(rows, side, crouch, outcome)
            if outcome == "normal":
                assess_block_audio(run_dir / name / "ym.tsv", crouch)
            return name, "PASS", detail
        except (ValueError, OSError, CalledProcessError) as error:
            return name, "FAIL", str(error)

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = tuple(pool.map(run, cases))
    for name, status, detail in results:
        print(f"{name:24} {status} {detail}")
    return int(any(status == "FAIL" for _, status, _ in results))


if __name__ == "__main__":
    raise SystemExit(main())
