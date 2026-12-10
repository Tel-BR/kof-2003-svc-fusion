"""The specials scenarios come from the Fighter Declaration rows (no native run here)."""
from match import specials_replay


def test_one_scenario_per_declared_special_strength_and_side():
    rows = specials_replay.declarations()[0x30]
    expected = {(special.name, strength.button, side) for special in rows
                for strength in special.strengths for side in ("P1", "P2")}
    generated = {(special.name, strength.button, side) for special, strength, side in specials_replay.cases(0x30, False)}
    assert generated == expected
    assert len(generated) == 8


def test_stock_controls_cover_the_same_motions():
    motions = {special.motion for special, _, _ in specials_replay.cases(0x30, True)}
    assert motions == {special.motion for special in specials_replay.declarations()[0x30]}


def test_charge_lines_hold_ash_charge_then_press_on_release():
    lines, press = specials_replay.motion_lines("charge-back-forward", "a", "P2", 100)
    assert lines[0] == f"100-{100 + specials_replay.CHARGE_FRAMES - 1} p2down+p2right\n"
    assert lines[-1] == f"{press}-{press + 1} p2left+p2a\n"
