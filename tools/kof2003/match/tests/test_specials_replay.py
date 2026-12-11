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


def test_a_quarter_circle_enters_each_direction_for_four_frames_then_presses_with_the_last_one():
    lines, press = specials_replay.motion_lines("quarter-circle-forward", "a", "P1", 100)
    assert lines == ["100-103 down\n", "104-107 down+right\n", "108-109 right\n", "110-111 right+a\n"]
    assert press == 110


def test_pattern_motions_are_mirrored_for_the_second_side():
    lines, press = specials_replay.motion_lines("half-circle-back", "b", "P2", 100)
    # forward, down-forward, down, down-back, back: P2 faces left, so forward is its left.
    assert [line.split(" ", 1)[1] for line in lines] == [
        "p2left\n", "p2down+p2left\n", "p2down\n", "p2down+p2right\n", "p2right\n", "p2right+p2b\n"]
    assert lines[-1] == f"{press}-{press + 1} p2right+p2b\n"


def test_two_buttons_are_pressed_together_with_the_last_direction():
    lines, press = specials_replay.motion_lines("forward-down-down-forward", "ac", "P1", 100)
    assert lines[-1] == f"{press}-{press + 1} down+right+a+c\n"


def test_an_aerial_move_jumps_first_and_enters_the_motion_in_the_air():
    ground, ground_press = specials_replay.motion_lines("quarter-circle-forward", "a", "P1", 100)
    air, air_press = specials_replay.motion_lines("quarter-circle-forward", "a", "P1", 100, air=True)
    assert air[0].endswith(" up\n") and air_press == ground_press + specials_replay.AIR_WAIT
    assert air[1:] == specials_replay.motion_lines("quarter-circle-forward", "a", "P1",
                                                   100 + specials_replay.AIR_WAIT)[0]


def test_a_command_attack_with_a_single_direction_is_one_direction_then_the_button():
    lines, press = specials_replay.motion_lines("down", "c", "P1", 100)
    assert lines == ["100-101 down\n", "102-103 down+c\n"] and press == 102


def test_dhalsim_gets_one_scenario_per_strength_and_side_generated_from_his_declaration():
    cases = specials_replay.cases(0x31, False)
    assert len(cases) == 29 * 2
    assert {motion for _, _, motion, _ in cases} >= {"quarter-circle-forward", "half-circle-back", "run",
                                                      "forward-down-down-forward", "back-down-down-back"}
    assert {(special.name, strength.button, side) for special, strength, _, side in cases
            if special.name == "yoga-teleport-forward"} == {
        ("yoga-teleport-forward", button, side) for button in ("ac", "bd") for side in ("P1", "P2")}


def test_a_run_is_a_double_tap_then_held_forward_with_the_button_pressed_during_it():
    lines, press = specials_replay.motion_lines("run", "d", "P1", 100)
    assert lines[0] == "100-101 right\n"
    assert lines[-1] == f"{press}-{press + 1} right+d\n"
    assert press >= 100 + specials_replay.RUN_BUTTON_DELAY
    mirrored, _ = specials_replay.motion_lines("run", "d", "P2", 100)
    assert mirrored[0] == "100-101 p2left\n"


def test_stock_controls_follow_the_declared_motions_with_a_stock_fighter_that_has_them():
    cases = specials_replay.cases(0x31, True)
    assert {motion for _, _, motion, _ in cases} == {"quarter-circle-forward"}
    assert {special.name for special, _, _, _ in cases} == {"stock-quarter-circle"}
    assert specials_replay.stock_fighter("quarter-circle-forward") == specials_replay.QCF_REFERENCE
    assert specials_replay.stock_fighter("charge-back-forward") == specials_replay.ASH
    assert specials_replay.stock_fighter("charge-down-up") == specials_replay.ASH

def test_projectile_track_ignores_an_earlier_allocation_outside_the_declared_spawn_window():
    frame = specials_replay.Frame(1, 0, 0, 0, 0, 0, 112, ())
    rows = {tick: frame for tick in range(99, 113)}
    for tick in range(102, 113):
        pointers = (1, 2) if tick >= 108 else (1,)
        rows[tick] = frame._replace(projectiles=pointers)

    assert specials_replay.projectile_track(rows, 100, expected_spawn=9) == (2, (108, 109, 110, 111, 112))


def test_projectile_track_rejects_an_allocation_after_the_declared_spawn_window():
    frame = specials_replay.Frame(1, 0, 0, 0, 0, 0, 112, ())
    rows = {tick: frame for tick in range(99, 114)}
    rows[112] = rows[113] = frame._replace(projectiles=(1,))

    assert specials_replay.projectile_track(rows, 100, expected_spawn=9) is None


# --- the owner's playtest of 2026-12-11: hits, knockdown, burn and the fall after an aerial teleport ------

def frame(hp, state=0):
    return specials_replay.Frame(1, 0x31, 0, 0, 0, state << 16, hp, ())


def test_every_separate_drop_of_the_opponents_life_is_one_hit():
    rows = {10: frame(112), 11: frame(112), 12: frame(106), 13: frame(106), 14: frame(104), 15: frame(104)}
    assert specials_replay.hp_drops(rows) == [(12, 6), (14, 2)]


def test_the_multi_hit_command_attacks_declare_their_svc_hit_counts():
    rows = specials_replay.declarations()[0x31]
    hits = {(special.name, strength.button): strength.svc_hits for special in rows
            for strength in special.strengths if strength.svc_hits}
    assert hits == {("back-command", "c"): 2, ("down-forward-high-command", "c"): 3}


def test_the_run_kick_and_the_downward_slide_are_the_knockdown_command_attacks():
    rows = specials_replay.declarations()[0x31]
    knockdowns = {(special.name, strength.button) for special in rows if not special.projectile
                  for strength in special.strengths if specials_replay.is_knockdown(special, strength)}
    assert knockdowns == {("run-kick", "d"), ("down-forward-slide-command", "d")}


def test_a_jump_attack_scenario_is_generated_for_each_aerial_teleport_strength_attack_and_side():
    cases = specials_replay.fall_attack_cases(0x31)
    assert len(cases) == 4 * 3 * 2
    assert {special.name for special, _, _, _ in cases} == {"yoga-teleport-forward-air", "yoga-teleport-back-air"}
    assert {attack for _, _, attack, _ in cases} == {"air-c", "air-back-c", "air-down-d"}
    assert specials_replay.fall_attack_cases(0x30) == []


def test_the_jump_attacks_tried_after_the_teleport_are_the_stock_air_c_and_dhalsims_own_air_commands():
    assert specials_replay.air_attack_states(0x31) == {"air-c": 0x052, "air-back-c": 0x093, "air-down-d": 0x096}
    assert specials_replay.air_attack_states(0x30) == {}
