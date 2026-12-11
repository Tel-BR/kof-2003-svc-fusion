"""The specials scenarios come from the Fighter Declaration rows (no native run here)."""
from match import specials_replay


def test_one_scenario_per_declared_special_strength_and_side():
    rows = specials_replay.declarations()[0x30]
    expected = {(special.name, strength.button, motion, side) for special in rows
                for strength in special.strengths for motion in special.motions() for side in ("P1", "P2")}
    generated = {(special.name, strength.button, motion, side)
                 for special, strength, motion, side in specials_replay.cases(0x30, False)}
    assert generated == expected
    assert len(generated) == 20


def test_stock_controls_cover_the_same_motions():
    motions = {motion for _, _, motion, _ in specials_replay.cases(0x30, True)}
    assert motions == {special.motion for special in specials_replay.declarations()[0x30]
                       if not special.command_attack}


def test_charge_lines_hold_ash_charge_then_press_on_release():
    lines, press = specials_replay.motion_lines("charge-back-forward", "a", "P2", 100)
    assert lines[0] == f"100-{100 + specials_replay.CHARGE_FRAMES - 1} p2down+p2right\n"
    assert lines[-1] == f"{press}-{press + 1} p2left+p2a\n"
