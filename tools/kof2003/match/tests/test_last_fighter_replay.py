"""Unit tests for match.last_fighter_replay (Basic Combat ticket 02): scripts and assessments, no game data."""
import pytest

from match.last_fighter_replay import (
    CLEARED, DRAW_TAIL_FRAMES, PARKED_HANDLER, SCENE_TAIL_FRAMES, START, TIME_OVER_FRAMES, Case, assess_loser, assess_time,
    assess_winner, cases, time_script, winner_script,
)
from match.trio_fault_replay import SIDES

P1_OBJ, P2_OBJ = SIDES["P1"].objects, SIDES["P2"].objects
# Synthetic references: SVC $150 lasts 4 frames on poses {1, 2} with Route F sample 25; $152 lasts 3 on
# {3} with no sound; $158 lasts 2 frames on pose {5}; the holds are silent.
REFERENCES = {0x30: {0x150: (4, {1, 2}, (25,)), 0x151: (5, {4}, ()), 0x152: (3, {3}, ()), 0x153: (4, {3}, ()),
                     0x158: (2, {5}, ()), 0x159: (4, {5}, ())}}


def test_cases_cover_every_outcome_for_each_fighter_on_both_sides():
    names = [case.name for case in cases()]
    assert len(names) == len(set(names)) == 3 * 2 * (1 + 3 + 3)
    assert "30-p1-loser" in names and "32-p2-winner-hold-b" in names and "31-p1-draw" in names
    assert Case(0x30, "P1", "loser").lead == 0x31  # the third fighter of a team led by $31 is $30
    assert Case(0x30, "P2", "winner").lead == Case(0x30, "P2", "time-win").lead == 0x30


def test_the_winner_script_pauses_after_each_ko_and_holds_the_pose_button_after_the_last():
    case = Case(0x30, "P2", "winner", "b")
    text, end = winner_script("", case)
    assert "p2c" in text and "p2left" in text and end > START
    kos = (START + 700, START + 1500, START + 2600)
    text, end = winner_script("", case, kos[:1])
    starts = [int(line.split("-", 1)[0]) for line in text.splitlines()]
    assert not any(kos[0] <= tick < kos[0] + 150 for tick in starts) and max(starts) > kos[0] + 150
    text, end = winner_script("", case, kos, final=True)
    lines = text.splitlines()
    assert lines[-1] == f"{kos[-1] + 5}-{end - 1} p2b" and end == kos[-1] + SCENE_TAIL_FRAMES
    assert all(int(line.split("-", 1)[1].split()[0]) < kos[-1] for line in lines[:-1])


@pytest.mark.parametrize(("outcome", "keys"), [
    ("time-loss", ("p2left", "p2c")), ("time-win", ("right", "c")), ("draw", ()),
])
def test_time_scripts_strike_once_at_most(outcome, keys):
    text, end = time_script("", Case(0x30, "P1", outcome))
    assert [line.split()[1] for line in text.splitlines()] == list(keys)
    tail = DRAW_TAIL_FRAMES if outcome == "draw" else SCENE_TAIL_FRAMES
    assert end == START + TIME_OVER_FRAMES + tail


def row(tick, **values):
    return {"tick": tick, "live": 0xFF, "own": P1_OBJ[0], "other": P2_OBJ[0],
            "other0": 0, "other1": 0x0C20383, "other2": 0x0C20383, **values}


def scene_end(rows, tick, **values):
    """Close the fight scene at `tick` and start the next fight 10 frames later."""
    rows += [row(t, live=0, own=CLEARED, other=CLEARED, **values) for t in range(tick, tick + 10)]
    rows += [row(t, own=0x104C80, other=0x107080, **values) for t in range(tick + 10, tick + 12)]
    return rows


def loser_trace(*, request=False, parked=PARKED_HANDLER, entry=False):
    base = dict(fighter=0x30, own0=0, own1=0x0C20383, own2=0x0C20383, handler=0x03C000, change=0, flags=0, hp=12)
    rows = [row(START - 1, **base)]
    base = dict(base, own0=0x0DC0197, own1=0x0DC0197, own2=0)  # the first two fell earlier
    rows += [row(START + t, **base) for t in range(2)]
    k = START + 2
    ko = dict(base, own2=0x0DA019E, flags=0x80, hp=0)
    rows += [row(t, live=0xFF if t == k else 0, other0=0x0460082, **ko) for t in range(k, k + 40)]
    lie = dict(ko, own2=0x0DC0197, handler=parked, change=0x08 if request else 0)
    rows += [row(t, live=0, other0=0, **lie) for t in range(k + 40, k + 60)]
    win = dict(lie, own1=0x03F0384 if entry else lie["own1"])
    rows += [row(t, live=0, other0=0x0C30360, **win) for t in range(k + 60, k + 90)]
    return scene_end(rows, k + 90, **win)


def test_a_parked_last_fighter_hands_the_round_to_the_stock_winner():
    case = Case(0x30, "P1", "loser")
    assert assess_loser(case, loser_trace()).status == "PASS"
    assert "team-change request" in assess_loser(case, loser_trace(request=True)).detail
    assert "parked" in assess_loser(case, loser_trace(parked=0x0BA140)).detail
    assert "$03F" in assess_loser(case, loser_trace(entry=True)).detail


def pose_rows(first, sequence, **values):
    """sequence: (action, frames, pose) triples played in $0C3 by the imported leader."""
    rows, tick = [], first
    for action, frames, pose in sequence:
        rows += [row(tick + i, own0=(0x0C3 << 16) | action, pose=pose, **values) for i in range(frames)]
        tick += frames
    return rows, tick


WIN_SEQUENCE = ((0x000, 3, 0), (0x360, 2, 1), (0x360, 2, 2), (0x361, 5, 4))


def winner_trace(sequence=WIN_SEQUENCE):
    down = dict(fighter=0x30, pose=0, flags0=0x80, flags1=0x80, flags2=0)
    rows = [row(START - 1 + t, own0=0, **down) for t in range(3)]
    k = START + 2
    rows += [row(k, own0=0x0460082, **dict(down, flags2=0x80))]
    rows += [row(t, live=0, own0=0, **dict(down, flags2=0x80)) for t in range(k + 1, k + 5)]
    posed, tick = pose_rows(k + 5, sequence, live=0, fighter=0x30, flags0=0x80, flags1=0x80, flags2=0x80)
    return scene_end(rows + posed, tick, fighter=0x30, own0=0x0C30361, pose=4, flags0=0x80, flags1=0x80,
                     flags2=0x80), k


def test_the_imported_winner_plays_its_svc_win_pair():
    trace, k = winner_trace()
    sound = [[str(k + 8), "25", "p1", "voice", "play"], [str(k + 20), "25", "p1", "voice", "end"]]
    assert assess_winner(Case(0x30, "P1", "winner", "a"), trace, sound, REFERENCES).status == "PASS"
    assert "picked $360" in assess_winner(Case(0x30, "P1", "winner", "b"), trace, sound, REFERENCES).detail
    assert "Route F" in assess_winner(Case(0x30, "P1", "winner"), trace, [], REFERENCES).detail
    short, _ = winner_trace(((0x000, 3, 0), (0x360, 3, 1), (0x361, 5, 4)))
    assert "lasted 3 frames" in assess_winner(Case(0x30, "P1", "winner"), short, sound, REFERENCES).detail
    fallback, _ = winner_trace()
    held = next(i for i, values in enumerate(fallback) if values["own0"] == 0x0C30361)
    fallback[held] = dict(fallback[held], own0=0)  # the guard's recovery to Standing Idle
    assert assess_winner(Case(0x30, "P1", "winner"), fallback, sound, REFERENCES).status == "FAIL"


def time_trace(state, other_state, hp, other_hp, sequence):
    base = dict(fighter=0x30, pose=0, hp=hp, other_hp=other_hp)
    rows = [row(START - 1 + t, own0=0, **base) for t in range(3)]
    t = START + 2
    tick = t
    for action, frames, pose in sequence:
        rows += [row(tick + i, live=0, own0=(state << 16) | action, other0=other_state << 16,
                     **dict(base, pose=pose)) for i in range(frames)]
        tick += frames
    return scene_end(rows, tick, own0=(state << 16) | sequence[-1][0], **base)


@pytest.mark.parametrize(("outcome", "state", "other", "hp"), [
    ("time-loss", 0x0C4, 0x0C3, (90, 112)), ("draw", 0x0C4, 0x0C4, (112, 112)), ("time-win", 0x0C3, 0x0C4, (112, 90)),
])
def test_a_time_over_puts_each_side_in_its_stock_state_and_plays_the_svc_pose(outcome, state, other, hp):
    case = Case(0x30, "P1", outcome)
    if state == 0x0C4:
        sequence, sound = ((0x000, 2, 0), (0x368, 2, 5), (0x369, 4, 5)), []
    else:
        sequence, sound = ((0x000, 2, 0), (0x362, 3, 3), (0x363, 4, 3)), []
    trace = time_trace(state, other, *hp, sequence)
    assert assess_time(case, trace, sound, REFERENCES).status == "PASS"
    wrong = time_trace(state, 0x000, *hp, sequence)
    assert "stock opponent" in assess_time(case, wrong, sound, REFERENCES).detail
    with pytest.raises(ValueError, match="do not make"):
        assess_time(case, time_trace(state, other, 100, 100 + (outcome == "draw"), sequence), sound, REFERENCES)
