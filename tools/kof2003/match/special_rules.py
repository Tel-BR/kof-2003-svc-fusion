"""KOF 2003's projectile rules, checked against stock Ash under the same inputs (specials ticket 01).

Each rule runs twice, once with the imported fighter and once with stock Ash's Ventose (same charge
command), and both runs must give the same kind of outcome: the engine decides the rules, so the
imported projectile has to behave like a stock one.

* guard: a standing guard takes chip damage only and the thrower recovers;
* one-at-a-time: the command given again while the projectile flies;
* struck-startup: the thrower is hit before the projectile leaves, so no projectile appears;
* struck-flight: the thrower is hit after it left;
* clash-*: the projectile meets a stock fireball at each height (floor, low, mid, high); both are
  destroyed, so neither side loses life.

    py -3 -m match.special_rules CANDIDATE OUTPUT [--fighter 0x30] [--special sonic-boom]
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import CalledProcessError
from tempfile import mkdtemp
from typing import NamedTuple

from match import specials_replay as sr
from match.idle_proof import SIDES
from match.probe_log import Probe
from match.trio_fault_replay import KO_SIDES

# height -> (stock fighter, quarter-circle end, button); heights are px above the floor.
CLASH_FOES = {
    "floor": (0x1F, "forward", "a"),   # Iori's wave along the floor, 0 to 56
    "low": (0x12, "forward", "b"),     # King's kick Venom Strike, 12 to 44
    "mid": (0x18, "back", "a"),        # Athena's ball, 42 to 86
    "high": (0x12, "forward", "a"),    # King's punch Venom Strike, 79 to 111
}
RULES = ("guard", "one-at-a-time", "struck-startup", "struck-flight", *("clash-" + h for h in CLASH_FOES))


class Outcome(NamedTuple):
    lost: int                # life the opponent lost
    own_lost: int            # life the thrower lost
    entries: int             # times the special state was entered
    projectiles: int         # distinct projectile objects the thrower created (births in its list)
    flight: int              # frames the thrower's projectile list held an object
    after_hit: int           # of those, frames after the thrower first lost life
    reaction: int            # the opponent's first state after leaving Standing Idle
    idle_at_end: bool        # the thrower finishes in Standing Idle
    rival: int = 0           # projectile objects the opponent created


def stock_reference(motion):
    """The stock row (and fighter, sr.stock_fighter) that is the control for a motion."""
    return next(row for row in sr.STOCK_REFERENCES if row.motion == motion)


def other(side):
    return "P2" if side == "P1" else "P1"


def opponent_lines(rule, side, press):
    """The opponent's inputs, as the script's other side."""
    p = "" if other(side) == "P1" else "p2"
    back = "left" if other(side) == "P1" else "right"
    if rule == "guard":
        return [f"{sr.START}-{press + 90} {p}{back}\n"]
    if rule == "struck-startup":
        return [f"{press + 1}-{press + 3} {p}a\n"]
    if rule == "struck-flight":   # roll through the projectile, then hit the thrower from close
        forward = "right" if back == "left" else "left"
        return [f"{press}-{press + 2} {p}{forward}+{p}a+{p}b\n", f"{press + 34}-{press + 36} {p}a\n"]
    if rule.startswith("clash-"):
        _, end, button = CLASH_FOES[rule.removeprefix("clash-")]
        toward = back if end == "back" else {"left": "right", "right": "left"}[back]
        return [f"{press - 8}-{press - 5} {p}down\n", f"{press - 4}-{press - 1} {p}down+{p}{toward}\n",
                f"{press}-{press + 2} {p}{toward}+{p}{button}\n"]
    return []


def positions(rule, side):
    gap = {"struck-startup": 60, "struck-flight": 110, "one-at-a-time": 260}.get(rule, 160)
    if rule.startswith("clash-"):
        gap = 220
    left = 380 - gap // 2
    return {"P1": left, "P2": left + gap}


def run_rule(candidate, out, fighter, side, special, strength, rule):
    _, press = sr.motion_lines(special.motion, strength.button, side, sr.START)
    more = list(opponent_lines(rule, side, press))
    if rule == "one-at-a-time":   # the same charge again, ready while the first projectile still flies
        more += sr.motion_lines(special.motion, strength.button, side, press + 3)[0]
    opponent = CLASH_FOES[rule.removeprefix("clash-")][0] if rule.startswith("clash-") else sr.KYO
    watched = (*(Probe(sr.PROJECTILE_LISTS[other(side)] + 4 * slot, 4) for slot in range(4)),
               Probe(KO_SIDES[side].member0_addr + 0x1C, 2))
    own_hp = len(watched) - 1   # the thrower's life, after the opponent's four projectile slots
    rows, extras, press = sr.replay(candidate, out, fighter, side, special, strength, watched, opponent=opponent,
                                    more=more, positions=positions(rule, side), extra_frames=80)
    ticks = [tick for tick in sorted(rows) if tick >= press]
    entries = sum(rows[a].state != strength.state and rows[b].state == strength.state
                  for a, b in zip([press - 1, *ticks], ticks))
    alive = [set(sr.live_projectiles(rows[tick])) for tick in ticks]
    births = sum(len(now - before) for before, now in zip([set(), *alive], alive))
    theirs = [{value for value in extras[tick][:own_hp] if not value & 0x80000000} for tick in ticks]
    rival = sum(len(now - before) for before, now in zip([set(), *theirs], theirs))
    reaction = next((rows[tick].opponent_state_action >> 16 for tick in ticks
                     if rows[tick].opponent_state_action >> 16), 0)
    start = sr.START - 1
    hurt = next((tick for tick in ticks if extras[tick][own_hp] < extras[start][own_hp]), None)
    after = sum(bool(now) for tick, now in zip(ticks, alive) if hurt is not None and tick > hurt)
    return Outcome(rows[start].opponent_hp - rows[max(rows)].opponent_hp,
                   extras[start][own_hp] - extras[max(rows)][own_hp], entries, births,
                   sum(bool(a) for a in alive), after, reaction, rows[max(rows)].state == 0, rival)


def judge(rule, own, stock):
    """Raise ValueError unless the imported outcome is the stock kind of outcome."""
    if not own.idle_at_end:
        raise ValueError("the thrower did not return to Standing Idle")
    same = {"entries": (own.entries, stock.entries), "projectiles": (own.projectiles, stock.projectiles)}
    if rule == "guard":
        if not 0 < own.lost <= 3:
            raise ValueError(f"guarding lost {own.lost} life, not chip damage")
        same["reaction"] = (own.reaction, stock.reaction)
    elif rule in ("struck-startup", "struck-flight"):
        if not own.own_lost or not stock.own_lost:
            raise ValueError("the opponent's attack did not reach the thrower; the rule was not exercised")
        if rule == "struck-flight":
            same["projectile survives"] = (own.after_hit > 6, stock.after_hit > 6)
    elif rule.startswith("clash-"):
        if own.lost or own.own_lost:
            raise ValueError(f"a life bar changed on the clash: opponent {own.lost}, thrower {own.own_lost}")
        if not own.flight:
            raise ValueError("no projectile flew")
        if not own.rival:
            raise ValueError("the opponent's projectile never appeared")
        if stock.lost or stock.own_lost or not stock.rival:
            raise ValueError("the stock reference did not clash; the rule was not exercised")
    for name, (mine, theirs) in same.items():
        if mine != theirs:
            raise ValueError(f"{name}: {mine}, stock {theirs}")


def describe(o):
    return (f"lost {o.lost}/{o.own_lost}, entries {o.entries}, projectiles {o.projectiles}, "
            f"flight {o.flight}f (after hit {o.after_hit}), reaction ${o.reaction:03X}, rival {o.rival}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fighter", type=lambda v: int(v, 0), default=0x30)
    parser.add_argument("--special", default="sonic-boom")
    parser.add_argument("--rule", action="append", choices=RULES)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args(argv)
    candidate, output = args.candidate.resolve(), args.output.resolve()
    if not all(path.is_relative_to(sr.PRIVATE.resolve()) for path in (candidate, output)):
        parser.error("candidate and output must be under private/")
    output.mkdir(parents=True, exist_ok=True)
    run_dir = Path(mkdtemp(prefix="run-", dir=output))
    print(f"Replay evidence: {run_dir}", flush=True)
    special = next(s for s in sr.declarations()[args.fighter] if s.name == args.special)
    reference = stock_reference(special.motion)

    def run(case):
        rule, index, side = case
        name = f"{rule}-{special.strengths[index].button}-{side.lower()}"
        try:
            own = run_rule(candidate, run_dir / name / "own", args.fighter, side, special,
                           special.strengths[index], rule)
            # Ash's C throws two objects, so his A is the one-projectile reference for both strengths.
            stock = run_rule(candidate, run_dir / name / "stock", sr.stock_fighter(special.motion), side, reference,
                             reference.strengths[0], rule)
            try:
                judge(rule, own, stock)
            except ValueError as error:
                return name, "FAIL", f"{error} | own: {describe(own)} | stock: {describe(stock)}"
            return name, "PASS", f"own: {describe(own)} | stock: {describe(stock)}"
        except (ValueError, OSError, CalledProcessError, KeyError, StopIteration, IndexError) as error:
            return name, "FAIL", str(error)

    # The faster projectile is gone before a second charge or a late attack can happen: first strength only.
    one_strength = ("one-at-a-time", "struck-flight")
    cases = [(rule, index, side) for rule in args.rule or RULES
             for index in range(1 if rule in one_strength else len(special.strengths)) for side in SIDES]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = tuple(pool.map(run, cases))
    for name, status, detail in results:
        print(f"{name:26s} {status}  {detail}", flush=True)
    failed = sum(status != "PASS" for _, status, _ in results)
    print(f"{len(results) - failed}/{len(results)} passed", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
