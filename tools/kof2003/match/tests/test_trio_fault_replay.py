import pytest

from types import SimpleNamespace

from match.trio_fault_replay import (
    FIGHTERS, NORMAL_STATES, JUMP_DIRECTIONS, JUMP_KINDS, KO_ENTRY_AIR_FRAMES, NormalTarget, assess_normal,
    normal_inputs, normal_probe_spec, normal_scenario, normal_scenarios, read_normal_frames, scenarios, KO_ENTRY_TOTAL_FRAMES, KO_CONTROL_RETURN_FRAME,
    WALK_HOLD_FRAMES, JumpReference, assess, assess_jump_pair, assess_ko, assess_push, expected_jump,
    held_mask, jump_inputs, jump_scenario, jump_speed, kof_hop_arc, read_frames, read_ko_frames,
    read_pair_frames, read_push_frames, svc_jump_arc, svc_references,
)


def capture(*events):
    """Synthetic probe TSV, with a stable tail after the last input is released."""
    rows = []
    for tick in range(126):
        held = state = action = step = pose = y = 0
        active = 0x101080
        x, stocks, hp = 100 << 16, 3, 100
        for start, changes in events:
            if tick >= start:
                held = changes.get("held", held)
                active = changes.get("active", active)
                state = changes.get("state", state)
                action = changes.get("action", action)
                x = changes.get("x", x)
                y = changes.get("y", y)
                step = changes.get("step", step)
                pose = changes.get("pose", pose)
                stocks = changes.get("stocks", stocks)
                hp = changes.get("hp", hp)
        values = (
            255, active, held, 0x30, (state << 16) | action, x, y,
            step, pose, 2, 0, 0, 0, stocks, hp,
        )
        rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
    return read_frames("\n".join(rows), 0, 125)


def walk_capture(state, *, first=1, frames=WALK_HOLD_FRAMES, step_x=0x29900, first_step_x=None, tail_x=0):
    """Synthetic probe: Standing Idle, `frames` frames of walk `state`, then Standing Idle again."""
    rows, x = [], 100 << 16
    for tick in range(126):
        walking = first <= tick < first + frames
        if walking:
            x += first_step_x if tick == first and first_step_x is not None else step_x
        elif tick >= first + frames:
            # The first idle frame may still carry the last walk step; later ones may not.
            x += tail_x if tick == first + frames + 1 else 0
        state_action = (state << 16) | state if walking else 0
        held = (8 if state == 1 else 4) if walking else 0
        pose = 2 + (tick - first) // 5 % 6 if walking else 0
        values = (255, 0x101080, held, 0x30, state_action, x & 0xFFFFFFFF, 0,
                  0, pose, 2, 0, 0, 0, 3, 100)
        rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
    return read_frames("\n".join(rows), 0, 125)


@pytest.mark.parametrize("name,state,sign", [
    ("forward", 1, 1), ("back", 2, -1), ("forward-p2", 1, -1), ("back-p2", 2, 1),
])
def test_walk_moves_by_the_measured_svc_speed_every_frame(name, state, sign):
    speed = 0x29900
    good = walk_capture(state, step_x=sign * speed)
    result = assess(name, good, walk_speed=speed)
    assert result.status == "PASS", result.detail

    in_place = walk_capture(state, step_x=0)
    assert assess(name, in_place, walk_speed=speed).status == "FAIL"
    too_slow = walk_capture(state, step_x=sign * (speed - 0x100))
    assert assess(name, too_slow, walk_speed=speed).status == "FAIL"
    wrong_way = walk_capture(state, step_x=-sign * speed)
    assert assess(name, wrong_way, walk_speed=speed).status == "FAIL"
    drifts_after_release = walk_capture(state, step_x=sign * speed, tail_x=sign * speed)
    assert assess(name, drifts_after_release, walk_speed=speed).status == "FAIL"
    too_short = walk_capture(state, step_x=sign * speed, frames=5)
    assert assess(name, too_short, walk_speed=speed).status == "FAIL"


def test_walk_refused_by_the_guard_fails():
    refused = capture((1, dict(held=8)), (31, dict(held=0)))
    assert assess("forward", refused, walk_speed=0x29900).status == "FAIL"


@pytest.mark.parametrize("action,pose,status", [(0x35, 11, "PASS"), (0x35, 99, "FAIL"), (0x3F, 11, "FAIL")])
def test_crouch_checks_both_engine_action_and_donor_pose(action, pose, status):
    trace = capture(
        (1, dict(held=2, state=4, action=0x33, pose=10)),
        (2, dict(state=5, action=action, pose=pose)),
        (3, dict(held=0, state=6, action=0x34, pose=12)),
        (4, dict(state=0, action=0, pose=4)),
    )
    assert assess("crouch", trace, {4: {10}, 5: {11}, 6: {12}}).status == status


def test_quick_shift_spends_stock_and_leaves_the_same_fighter_locked():
    locked = capture((1, dict(held=0x68, state=0x61, stocks=2)), (2, dict(held=0)))
    refused = capture((1, dict(held=0x68)), (2, dict(held=0)))
    recovered_but_spent = capture(
        (1, dict(held=0x68, state=0x61, stocks=2)), (2, dict(held=0, state=0)),
    )

    result = assess("quick-shift", locked)
    assert result.status == "FAIL" and "spent" in result.detail and "lock" in result.detail
    assert assess("quick-shift", refused).status == "PASS"
    assert assess("quick-shift", recovered_but_spent).status == "FAIL"
    switched = capture((1, dict(held=0x68, state=0x61, stocks=2, active=0x101380)))
    assert assess("quick-shift", switched).status == "PASS"
    transient = capture(
        (1, dict(held=0x68, state=0x61, stocks=2, active=0x101380)),
        (2, dict(held=0, active=0x101080)),
    )
    assert assess("quick-shift", transient).status == "FAIL"


@pytest.mark.parametrize("name,state,held,hp", [
    ("roll", 0x30, 0x30, 100),
])
def test_lock_is_persistent_nonidle_state_even_with_idle_action(name, state, held, hp):
    changes = [(1, dict(held=held, state=state, hp=hp)), (2, dict(held=0))]
    assert assess(name, capture(*changes)).status == "FAIL"
    assert assess(name, capture(*changes, (40, dict(state=0)))).status == "PASS"


def test_a_missed_hit_cannot_pass():
    with pytest.raises(ValueError, match="no damage"):
        assess("hit", capture())


# Invented donor and stock values: a 3 px walk, a 5 px/frame rise under 0.5 px/frame gravity,
# four prejump frames, three landing frames and a zero fall operand.
JUMP_REFERENCE = JumpReference(walk=0x30000, rise=0x50000, gravity=0x8000)
JUMP_STOCK = SimpleNamespace(prejump_frames=4, landing_frames=3, fall_rise=0)
JUMP_NAMES = [("up" if (kind, direction) == ("jump", "n") else f"{kind}-{direction}") + side
              for side in ("", "-p2") for kind in JUMP_KINDS for direction in JUMP_DIRECTIONS]


def jump_capture(name, *, height=lambda frame, y: y, step=lambda frame, dx: dx, state=None, settle=0, tail=20):
    """Synthetic probe: Standing Idle, the expected jump frame by frame, then `tail` frames at rest."""
    kind, direction = jump_scenario(name)
    expected = expected_jump(kind, direction, JUMP_REFERENCE, JUMP_STOCK)
    sign = JUMP_DIRECTIONS[direction] * (-1 if name.endswith("-p2") else 1)
    speed = sign * jump_speed(kind, JUMP_REFERENCE)
    x = 100 << 16
    rows = [(0, x, 0)]
    for frame, (row_state, action, y, stride) in enumerate(expected):
        x += step(frame, speed * stride)
        row_state = state(frame, row_state) if state else row_state
        rows.append(((row_state << 16) | action, x, height(frame, y)))
    rows += [(settle, x, expected[-1][2])] * tail
    lines = []
    for tick, (state_action, pos_x, pos_y) in enumerate(rows):
        values = (255, 0x101080, 0, 0x30, state_action, pos_x & 0xFFFFFFFF, pos_y & 0xFFFFFFFF,
                  0, 0, 2, 0, 0, 0, 3, 100)
        lines.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
    return read_frames("\n".join(lines), 0, len(rows) - 1)


def assess_jump_capture(name, trace):
    return assess(name, trace, stock=JUMP_STOCK, jump=JUMP_REFERENCE)


def test_up_without_a_jump_fails():
    # Before ticket 04 a missing jump was only observed; now the donor's arc is required.
    idle = capture((1, dict(held=1)), (9, dict(held=0)))
    result = assess_jump_capture("up", idle)
    assert result.status == "FAIL" and "no jump started" in result.detail


def test_a_lock_in_prejump_fails():
    stuck = capture((1, dict(held=1, state=8, action=3)), (9, dict(held=0)))
    assert assess_jump_capture("up", stuck).status == "FAIL"


@pytest.mark.parametrize("name", JUMP_NAMES)
def test_every_jump_follows_its_expected_arc(name):
    result = assess_jump_capture(name, jump_capture(name))
    assert result.status == "PASS", result.detail


def test_jump_heights_allow_the_8_8_rounding_but_hops_are_exact():
    nudge = lambda frame, y: y + 0x800 if y else y  # half the 1/16 px SVC tolerance
    assert assess_jump_capture("jump-f", jump_capture("jump-f", height=nudge)).status == "PASS"
    result = assess_jump_capture("hop-f", jump_capture("hop-f", height=nudge))
    assert result.status == "FAIL" and "height" in result.detail


def test_wrong_jump_height_fails():
    low = lambda frame, y: y * 3 // 4
    result = assess_jump_capture("hyper-n", jump_capture("hyper-n", height=low))
    assert result.status == "FAIL" and "height" in result.detail


@pytest.mark.parametrize("name", ["jump-f", "hyper-b-p2", "up"])
def test_wrong_horizontal_step_fails(name):
    drift = lambda frame, dx: dx + 0x100 if frame == 8 else dx
    result = assess_jump_capture(name, jump_capture(name, step=drift))
    assert result.status == "FAIL" and "moved" in result.detail


def test_hyper_moves_at_one_and_a_half_walk_speeds():
    assert jump_speed("hyper", JUMP_REFERENCE) == 0x48000
    assert jump_speed("jump", JUMP_REFERENCE) == 0x30000
    with pytest.raises(ValueError, match="8.8"):
        jump_speed("jump", JumpReference(walk=0x30080, rise=0x50000, gravity=0x8000))


def test_wrong_jump_state_fails():
    # The air frames play the normal jump state although a hop was input.
    as_jump = lambda frame, row_state: 0x00B if row_state == 0x00E else row_state
    result = assess_jump_capture("hop-n", jump_capture("hop-n", state=as_jump))
    assert result.status == "FAIL" and "expected $00E" in result.detail


def test_jump_that_does_not_return_to_idle_fails():
    result = assess_jump_capture("up", jump_capture("up", settle=0x017 << 16 | 0x006))
    assert result.status == "FAIL" and "Standing Idle" in result.detail


def test_jump_that_does_not_finish_inside_the_probe_fails():
    result = assess_jump_capture("up", jump_capture("up", tail=0))
    assert result.status == "FAIL" and "did not finish" in result.detail


def test_svc_arc_steps_twice_on_the_apex_frame():
    heights, strides = svc_jump_arc(0x30000, 0x10000)
    assert [y >> 16 for y in heights] == [3, 5, 6, 5, 3, 0]
    assert strides == [1, 1, 1, 2, 1, 1]


def test_kof_hop_arc_switches_to_the_fall_operand_below_one_pixel():
    heights, turn = kof_hop_arc(0x200, 0x10000, 0)
    assert heights == [0x18000, 0x10000, 0] and turn == 1


def test_kof_hop_arc_lands_below_one_pixel_and_keeps_the_remainder():
    # Stock KOF 2003 is airborne only while the pixel height is positive ($27A1C) and clears
    # only a negative height ($271E4).
    heights, turn = kof_hop_arc(0x180, 0x10000, 0)
    assert heights == [0x10000, 0x8000] and turn == 1


def test_a_hop_landing_above_the_floor_keeps_its_remainder():
    reference = JumpReference(walk=0x30000, rise=0x18000, gravity=0x10000)  # hop launch 0x180
    expected = expected_jump("hop", "n", reference, JUMP_STOCK)
    assert expected[-4][2] == 0x8000 and [row[2] for row in expected[-3:]] == [0x8000] * 3


def test_expected_jump_frames_run_crouch_prejump_takeoff_air_landing():
    rows = expected_jump("hyper", "f", JUMP_REFERENCE, JUMP_STOCK)
    assert rows[0] == (0x004, 0x033, 0, 0)
    assert rows[1:5] == [(0x009, 0x003, 0, 0)] * 4
    assert rows[5] == (0x00C, 0x003, 0, 0)
    assert rows[6][:2] == (0x015, 0x014) and rows[-4][:2] == (0x015, 0x015)
    assert rows[-3:] == [(0x021, 0x016, 0, 0)] * 3


@pytest.mark.parametrize(("name", "parsed"), [
    ("up", ("jump", "n")), ("up-p2", ("jump", "n")), ("hop-b-p2", ("hop", "b")),
    ("hyperhop-f", ("hyperhop", "f")), ("jump-n", None), ("forward", None), ("jump-over", None),
])
def test_jump_scenario_names(name, parsed):
    assert jump_scenario(name) == parsed


def test_jump_inputs_walk_for_room_then_press_the_stock_chord():
    assert jump_inputs("jump", "n", "P1") == ((8, "up"),)
    assert jump_inputs("hop", "f", "P1") == ((1, "up+right"),)
    assert jump_inputs("hyperhop", "f", "P2") == (
        (15, "p2right"), (6, ""), (1, "p2down"), (1, "p2up+p2left"), (6, "p2left"))
    assert held_mask("p2up+p2left", "P2") == 9


def pair_capture(*, p1_end, p2_end, turn=True, settle=0, frames=30, rest=12, residue=0):
    """Synthetic pair probe: P1 jumps from a 40 px gap and lands at `p1_end` with P2 at `p2_end`."""
    lines, p1, p2 = [], 100.0, 140.0
    for tick in range(frames + rest):
        airborne = 3 <= tick < 3 + frames - 6
        if tick >= 3:
            progress = min(1.0, (tick - 3) / (frames - 6))
            p1 = 100 + (p1_end - 100) * progress
            p2 = 140 + (p2_end - 140) * progress
        turned = turn and tick >= 3 + frames - 6
        values = (255, 9 if tick < 3 else 0, 0, 0x30,
                  (0x00C << 16 | 0x008) if airborne else settle if tick >= frames else 0,
                  int(p1 * 65536) & 0xFFFFFFFF, (20 << 16) if airborne else residue if tick >= 3 else 0,
                  1 if turned else 0,
                  0, int(p2 * 65536) & 0xFFFFFFFF, 0 if turned else 1)
        lines.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
    return read_pair_frames("\n".join(lines), 0, frames + rest - 1)


def test_jump_over_crosses_and_both_turn():
    result = assess_jump_pair("jump-over", pair_capture(p1_end=196, p2_end=140))
    assert result.status == "PASS", result.detail


def test_jump_over_that_lands_in_front_fails():
    result = assess_jump_pair("jump-over", pair_capture(p1_end=108, p2_end=140, turn=False))
    assert result.status == "FAIL" and "did not cross" in result.detail


def test_jump_over_without_turning_fails():
    result = assess_jump_pair("jump-over", pair_capture(p1_end=196, p2_end=140, turn=False))
    assert result.status == "FAIL" and "turn" in result.detail


@pytest.mark.parametrize("residue", [0, 0xFD80])
def test_jump_into_drives_the_opponent_to_contact(residue):
    # A landing inside the first pixel keeps that remainder, as stock KOF 2003 does.
    result = assess_jump_pair("jump-into", pair_capture(p1_end=130, p2_end=161, turn=False, residue=residue))
    assert result.status == "PASS", result.detail


def test_landing_a_pixel_up_is_not_a_landing():
    result = assess_jump_pair("jump-into", pair_capture(p1_end=130, p2_end=161, turn=False, residue=0x10000))
    assert result.status == "FAIL" and "kept moving" in result.detail


@pytest.mark.parametrize(("p1_end", "p2_end", "message"), [
    (130, 141, "moved"),          # landed inside the opponent without pushing it
    (130, 168, "rest gap"),       # pushed beyond the 32 px stock contact
    (196, 140, "crossed"),        # the jump cleared the opponent
])
def test_jump_into_outside_stock_behaviour_fails(p1_end, p2_end, message):
    result = assess_jump_pair("jump-into", pair_capture(p1_end=p1_end, p2_end=p2_end, turn=False))
    assert result.status == "FAIL" and message in result.detail


def test_pair_that_does_not_recover_fails():
    result = assess_jump_pair("jump-over", pair_capture(p1_end=196, p2_end=140, settle=0x017 << 16 | 0x00A))
    assert result.status == "FAIL" and "Standing Idle" in result.detail


def test_truncated_probe_is_an_error():
    with pytest.raises(ValueError, match="incomplete"):
        read_frames("", 0, 125)


def test_empty_donor_is_a_replay_precondition_error(tmp_path):
    program = tmp_path / "empty.bin"
    program.touch()
    with pytest.raises(ValueError, match="invalid SVC program"):
        svc_references(program)


def ko_capture(side_name="P1", *, fighter=0x30, next_fighter=0x31, def_x=200, overrides=None):
    """Synthetic KO probe TSV matching the reconfirmed MAME 0.289 contract."""
    def_obj = 0x101080 if side_name == "P1" else 0x101B00
    inc_obj = 0x101380 if side_name == "P1" else 0x101E00
    start_x = def_x - 320 if side_name == "P1" else def_x + 320
    overrides = overrides or {}
    rows = []
    # KO at tick 10, $0DA for 50 frames (10..59), $0DC at 60, $03F at 61..80, $000 at 81, $004 at 82..90, $000 at 95..110.
    for tick in range(111):
        live = 255
        active = def_obj if tick < 61 else inc_obj
        active_idx = 0 if tick < 61 else 1
        mflags = 0 if tick < 10 else 0x80
        hp = 10 if tick < 10 else 0
        def_st = 0 if tick < 10 else (0x0DA if tick < 60 else 0x0DC)
        def_ac = 0 if tick < 10 else (0x19E if tick < 60 else 0x197)
        dx = (def_x & 0xFFFF) << 16
        dy = (1 << 16) if tick >= 60 else 0
        def_obj_flags = 0x01000000 if tick >= 60 else 0
        def_d8 = 0x40000000 if tick >= 10 else 0
        def_dc = 0x00000800 if tick >= 60 else 0
        inc_st = 0x0C2
        inc_ac = 0x383
        ix = (start_x & 0xFFFF) << 16
        iy = 0
        if 61 <= tick < 61 + KO_ENTRY_AIR_FRAMES:
            inc_st, inc_ac = 0x03F, 0x384
        elif 61 + KO_ENTRY_AIR_FRAMES <= tick < 61 + KO_ENTRY_TOTAL_FRAMES:
            inc_st, inc_ac = 0x03F, 0x385
            ix = dx
        elif tick == 61 + KO_ENTRY_TOTAL_FRAMES:
            inc_st, inc_ac, ix = 0x000, 0x385, dx
        elif 61 + KO_CONTROL_RETURN_FRAME <= tick < 95:
            inc_st, inc_ac, ix = 0x004, 0x033, dx
        elif tick >= 95:
            inc_st, inc_ac, ix = 0x000, 0x000, dx
        state = dict(
            live=live, active=active, active_idx=active_idx, mflags=mflags, hp=hp,
            def_st=def_st, def_ac=def_ac, dx=dx, dy=dy, def_obj_flags=def_obj_flags,
            def_d8=def_d8, def_dc=def_dc, inc_st=inc_st, inc_ac=inc_ac, ix=ix, iy=iy,
        )
        for key, fn in overrides.items():
            state[key] = fn(tick, state[key])
        values = (
            state["live"], state["active"], state["active_idx"], state["mflags"], state["hp"],
            fighter, (state["def_st"] << 16) | state["def_ac"], state["dx"], state["dy"],
            state["def_obj_flags"], state["def_d8"], state["def_dc"],
            next_fighter, (state["inc_st"] << 16) | state["inc_ac"], state["ix"], state["iy"],
        )
        rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
    return read_ko_frames("\n".join(rows), 0, 110)


@pytest.mark.parametrize("side_name", ["P1", "P2"])
def test_assess_ko_accepts_reconfirmed_ko_and_replacement_flow(side_name):
    result = assess_ko(side_name, 0x30, 0x31, ko_capture(side_name))
    assert result.status == "PASS", result.detail


def test_assess_ko_rejects_fallback_to_idle_and_missing_control():
    stalled = ko_capture("P1", overrides={"def_st": lambda t, v: 0, "def_ac": lambda t, v: 0})
    assert assess_ko("P1", 0x30, 0x31, stalled).status == "FAIL"

    dc_returned = ko_capture("P1", overrides={"def_st": lambda t, v: 0 if t == 75 else v})
    assert assess_ko("P1", 0x30, 0x31, dc_returned).status == "FAIL"

    no_ctrl = ko_capture("P1", overrides={"inc_st": lambda t, v: 0 if t >= 81 else v})
    assert assess_ko("P1", 0x30, 0x31, no_ctrl).status == "FAIL"

    too_short = ko_capture("P1", overrides={"def_st": lambda t, v: 0x0DC if t >= 15 else v})
    assert assess_ko("P1", 0x30, 0x31, too_short).status == "FAIL"

    unhidden_later = ko_capture("P1", overrides={"def_obj_flags": lambda t, v: 0 if t == 80 else v})
    assert assess_ko("P1", 0x30, 0x31, unhidden_later).status == "FAIL"

    no_pre_ko_hp = ko_capture("P1", overrides={"hp": lambda t, v: 0})
    assert assess_ko("P1", 0x30, 0x31, no_pre_ko_hp).status == "FAIL"


@pytest.mark.parametrize(("buttons", "side", "mask"), [
    ("right", "P1", 8), ("left", "P1", 4), ("right+b+c", "P1", 8 + 32 + 64),
    ("p2left", "P2", 8), ("p2right", "P2", 4),
    # The opponent's inputs in the hit scenario never reach the probed P1 held word.
    ("p2left", "P1", 0), ("p2c", "P1", 0),
])
def test_held_mask_counts_only_the_probed_side(buttons, side, mask):
    assert held_mask(buttons, side) == mask


def push_capture(walker, *, speed=3.0, contact=32.0, rest=31.8, pushee_moves=True, settle_state=0, hold=20):
    """Synthetic two-sided probe: `walker` closes a 60 px gap, pushes, then both rest at `rest` px."""
    rows, p1, p2 = [], 100.0, 160.0
    for tick in range(hold + 1 + 30):
        walking = 1 <= tick <= hold
        if walking:
            if walker == "P1":
                p1 += speed
                if p2 - p1 < contact and pushee_moves:
                    p2 = p1 + contact - 4
            else:
                p2 -= speed
                if p2 - p1 < contact and pushee_moves:
                    p1 = p2 - contact + 4
        elif tick > hold:
            p2 = p1 + rest
        p1_state = (1 << 16 | 1) if walking and walker == "P1" else settle_state if tick > hold else 0
        p2_state = (1 << 16 | 1) if walking and walker == "P2" else 0
        values = (255, 4 if walking and walker == "P1" else 0, 8 if walking and walker == "P2" else 0,
                  0x30, p1_state, int(p1 * 65536), 0x1E, p2_state, int(p2 * 65536))
        rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
    return read_push_frames("\n".join(rows), 0, hold + 30)


@pytest.mark.parametrize("name,walker", [("push", "P1"), ("pushed", "P2")])
def test_push_drives_the_opponent_and_rests_at_stock_contact(name, walker):
    result = assess_push(name, push_capture(walker), hold_frames=20)
    assert result.status == "PASS", result.detail


@pytest.mark.parametrize("rest", [35.8, 29.5])
def test_push_rest_gap_outside_stock_contact_fails(rest):
    result = assess_push("push", push_capture("P1", rest=rest), hold_frames=20)
    assert result.status == "FAIL" and "rest gap" in result.detail


def test_push_without_moving_the_opponent_fails():
    result = assess_push("push", push_capture("P1", pushee_moves=False, rest=31.8), hold_frames=20)
    assert result.status == "FAIL" and "moved" in result.detail


def test_push_that_never_reaches_contact_fails():
    result = assess_push("push", push_capture("P1", speed=0.5), hold_frames=20)
    assert result.status == "FAIL" and "never came within" in result.detail


def test_push_that_does_not_recover_fails():
    result = assess_push("pushed", push_capture("P2", settle_state=1 << 16 | 1), hold_frames=20)
    assert result.status == "FAIL" and "Standing Idle" in result.detail


# Ground normals (Basic Combat 05). Invented timing, damage and boxes: a far C of steps 2, 3, 4
# frames whose base damage takes 5..6 HP from a defence-10 opponent whose body reaches 24 px
# behind it; the attack boxes start 10 px in front of the attacker. The capture's gap is 40 px.
FAR_C = NormalTarget(action=0x083, durations=(2, 3, 4), damage=7, losses={10: (5, 6)}, near=10)
CLOSE_C = NormalTarget(action=0x082, durations=(2, 3, 4), damage=7, losses={10: (5, 6)}, near=10)
NORMAL_TARGETS = {0x047: FAR_C, 0x046: CLOSE_C}
DEFENCES = {0x05: 10}
REARS = {0x05: 24}


def normal_capture(state, action, steps, *, first=3, hit=None, loss=0, tail=0, gap=40):
    """Synthetic normals probe: idle, `steps` frames per step of `state`/`action`, then `tail`."""
    rows, tick, hp = [], 0, 100
    timeline = [(0, 0, 0)] * first
    for number, frames in enumerate(steps):
        timeline += [(state, action, number + 1)] * frames
    timeline += [(tail, tail, 0)] * (126 - len(timeline))
    for tick, (row_state, row_action, step) in enumerate(timeline):
        if hit is not None and tick == first + hit:
            hp -= loss
        held = 0x40 if tick == 1 else 0
        values = (255, 0x101080, held, 0x30, (row_state << 16) | row_action, 100 << 16, 0,
                  step, 0, 2, 0, 0, (100 + gap) << 16, 112, 0x05, hp)
        rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
    return read_normal_frames("\n".join(rows), 0, 125)


def test_every_fighter_has_every_normal_on_both_sides():
    names = [scenario.name for scenario in normal_scenarios(FIGHTERS[0x30])]
    assert len(names) == len(set(names)) == 2 * 4 * 4
    assert {normal_scenario(name) for name in names} == {(kind, button) for kind in ("far", "close", "crouch", "crouch-close")
                                                       for button in "abcd"}
    assert set(names) <= {scenario.name for scenario in scenarios(FIGHTERS[0x30])}
    assert normal_scenario("normal-a") is None and normal_scenario("hit") is None
    assert normal_probe_spec("P1").count(",") == 15  # the native probe logs at most 16 values
    # Close/far pairs: the close state comes first ($024C92 adds one for far).
    assert [NORMAL_STATES[posture, "a"] for posture in ("close", "far", "crouch")] == [0x040, 0x041, 0x042]
    assert NORMAL_STATES["crouch", "d"] == 0x04B


def test_normal_inputs_tap_the_button_after_the_approach_or_after_down():
    assert normal_inputs("far", "c", "P1", 40) == ((1, "c"),)
    assert normal_inputs("close", "b", "P2", 40) == ((40, "p2left"), (6, ""), (1, "p2b"))
    assert normal_inputs("crouch-close", "d", "P1", 37) == ((37, "right"), (6, ""), (10, "down"), (3, "down+d"))


def test_a_normal_refused_by_the_guard_fails():
    refused = normal_capture(0, 0, ())
    result = assess_normal("normal-far-c", refused, NORMAL_TARGETS, DEFENCES, REARS)
    assert result.status == "FAIL" and "never entered $047" in result.detail


def test_a_missed_far_normal_passes_with_the_svc_step_timing():
    good = normal_capture(0x047, 0x083, (2, 3, 4))
    assert assess_normal("normal-far-c", good, NORMAL_TARGETS, DEFENCES, REARS).status == "PASS"
    # The state's first and last steps may move by one frame; the middle ones may not.
    assert assess_normal("normal-far-c", normal_capture(0x047, 0x083, (3, 3, 3)), NORMAL_TARGETS,
                         DEFENCES, REARS).status == "PASS"
    for steps in ((2, 4, 4), (2, 3), (2, 3, 4, 1), (2, 3, 6)):
        assert assess_normal("normal-far-c", normal_capture(0x047, 0x083, steps), NORMAL_TARGETS,
                             DEFENCES, REARS).status == "FAIL", steps


def test_a_normal_must_play_its_action_and_recover():
    assert assess_normal("normal-far-c", normal_capture(0x047, 0x082, (2, 3, 4)), NORMAL_TARGETS,
                         DEFENCES, REARS).status == "FAIL"
    assert assess_normal("normal-far-c", normal_capture(0x046, 0x082, (2, 3, 4)), NORMAL_TARGETS,
                         DEFENCES, REARS).status == "FAIL"
    stuck = normal_capture(0x047, 0x083, (2, 3, 4), tail=0x047)
    assert assess_normal("normal-far-c", stuck, NORMAL_TARGETS, DEFENCES, REARS).status == "FAIL"


def test_a_close_normal_must_connect_for_the_adapted_damage():
    hit = normal_capture(0x046, 0x082, (2, 3, 12), hit=6, loss=6)
    result = assess_normal("normal-close-c", hit, NORMAL_TARGETS, DEFENCES, REARS)
    assert result.status == "PASS" and "(-6)" in result.detail
    assert assess_normal("normal-close-c", normal_capture(0x046, 0x082, (2, 3, 4)), NORMAL_TARGETS,
                         DEFENCES, REARS).status == "FAIL"
    too_strong = normal_capture(0x046, 0x082, (2, 3, 12), hit=6, loss=9)
    assert assess_normal("normal-close-c", too_strong, NORMAL_TARGETS, DEFENCES, REARS).status == "FAIL"
    endless_stop = normal_capture(0x046, 0x082, (2, 3, 40), hit=6, loss=6)
    assert assess_normal("normal-close-c", endless_stop, NORMAL_TARGETS, DEFENCES, REARS).status == "FAIL"


def test_a_close_normal_whose_boxes_start_past_the_opponent_must_whiff():
    # Dhalsim's stretching B, C and D: SVC uses the far boxes up close too, starting 82+ px out.
    # 40 px gap + 24 px behind the opponent = 64 px, so a box from 70 px cannot reach.
    targets = {0x046: NormalTarget(action=0x082, durations=(2, 3, 4), damage=7, losses={10: (5, 6)}, near=70)}
    whiff = normal_capture(0x046, 0x082, (2, 3, 4))
    result = assess_normal("normal-close-c", whiff, targets, DEFENCES, REARS)
    assert result.status == "PASS" and "out of reach" in result.detail
    hit = normal_capture(0x046, 0x082, (2, 3, 12), hit=6, loss=6)
    assert assess_normal("normal-close-c", hit, targets, DEFENCES, REARS).status == "FAIL"
    # At a 50 px gap the opponent's body reaches 74 px out, so the same boxes must connect.
    assert assess_normal("normal-close-c", normal_capture(0x046, 0x082, (2, 3, 4), gap=50), targets, DEFENCES,
                         REARS).status == "FAIL"


def test_every_fighter_has_every_aerial_normal_from_every_jump_on_both_sides():
    from match.trio_fault_replay import (
        AERIAL_NORMAL_STATES, AIR_TIMING_CASES, aerial_normal_scenario, aerial_normal_scenarios,
    )

    names = [scenario.name for scenario in aerial_normal_scenarios(FIGHTERS[0x30])]
    assert len(names) == len(set(names)) == 2 * (4 * 3 * 4 + 3 * 4 + len(AIR_TIMING_CASES))
    assert set(names) <= {scenario.name for scenario in scenarios(FIGHTERS[0x30])}
    # Air switch chords and repress-with-attack regressions now require aerial normals;
    # hop-b-repress-direction still requires the unchanged jump arc.
    assert aerial_normal_scenario("up-bc") == ("jump", "n", "b", False, "standard")
    assert aerial_normal_scenario("up-cd-p2") == ("jump", "n", "c", False, "standard")
    assert aerial_normal_scenario("hop-b-repress-a") == ("hop", "b", "a", False, "standard")
    assert aerial_normal_scenario("hyper-b-repress-b-p2") == ("hyper", "b", "b", False, "standard")
    assert aerial_normal_scenario("air-early-n-b") == ("jump", "n", "b", False, "early_prejump")
    assert aerial_normal_scenario("air-early-hop-f-a-p2") == ("hop", "f", "a", False, "early_hop")
    assert aerial_normal_scenario("air-late-f-c") == ("jump", "f", "c", False, "late")
    assert aerial_normal_scenario("air-late-hop-b-a-p2") == ("hop", "b", "a", False, "late")
    assert aerial_normal_scenario("hop-b-repress-direction") is None
    assert jump_scenario("hop-b-repress-direction") == ("hop", "b")
    assert jump_scenario("up-bc") is None
    assert jump_scenario("hop-b-repress-a") is None
    assert [AERIAL_NORMAL_STATES[d, "a"] for d in ("n", "f", "b")] == [0x04C, 0x04D, 0x04E]
    assert AERIAL_NORMAL_STATES["b", "d"] == 0x057


def test_assess_aerial_normal_checks_jump_attack_landing_and_contact():
    from match.trio_fault_replay import AerialNormalTarget, assess_aerial_normal

    target = AerialNormalTarget(
        actions={
            "jump": (0x084, 0x085), "hop": (0x174, 0x175),
            "hyperhop": (0x162, 0x162), "hyper": (0x156, 0x156),
        },
        durations=(4, 2, 6, 4, 2),
        damage=10,
        losses={10: (8, 9)},
        active_step=2,
    )
    target_f = AerialNormalTarget(
        actions={"jump": (0x086, 0x087), "hop": (0x176, 0x177), "hyperhop": (0x163, 0x163), "hyper": (0x157, 0x157)},
        durations=(4, 2, 6, 4, 2),
        damage=10,
        losses={10: (8, 9)},
        active_step=2,
    )
    targets = {0x052: target, 0x053: target_f}

    def air_capture(*, kind="jump", prejump=0x008, air_override=None, include_air=True,
                    attack_state=0x052, attack_action=0x084, attack_steps=(4, 2, 6, 4, 2),
                    land_state=0x017, land_action=0x006, land_frames=3, hit=None, loss=0, restart=False):
        air_state = air_override or {"jump": 0x00B, "hop": 0x00E, "hyperhop": 0x011, "hyper": 0x014}[kind]
        air_action = {"jump": 0x004, "hop": 0x028, "hyperhop": 0x01C, "hyper": 0x010}[kind]
        timeline = [(0, 0, 0, 0)] * 2
        if kind in ("hyper", "hyperhop"):
            timeline.append((0x004, 0x033, 1, 0))
        timeline += [(prejump, 0x003, 1, 0)] * 3
        if include_air:
            timeline += [(0x00B, 0x003, 1, 0)] + [(air_state, air_action, 1, 20 << 16)] * 4
        if restart:
            timeline.append((0x008, 0x003, 1, 20 << 16))
        for number, frames in enumerate(attack_steps):
            timeline += [(attack_state, attack_action, number + 1, 16 << 16)] * frames
        timeline += [(land_state, land_action, 1, 0)] * land_frames
        timeline += [(0, 0, 0, 0)] * (126 - len(timeline))
        rows, hp = [], 112
        for tick, (st, ac, step, y) in enumerate(timeline):
            if hit is not None and tick == hit:
                hp -= loss
            values = (255, 0x101080, 0, 0x30, (st << 16) | ac, 100 << 16, y,
                      step, 0, 2, 0, 0, 140 << 16, 112, 0x05, hp)
            rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
        return read_normal_frames("\n".join(rows), 0, 125)

    assert assess_aerial_normal("air-jump-n-c", air_capture(), targets, DEFENCES, JUMP_STOCK).status == "PASS"
    assert assess_aerial_normal("up-cd", air_capture(), targets, DEFENCES, JUMP_STOCK).status == "PASS"
    # Landing interrupts the animation mid-swing (past active_step) still passes.
    assert assess_aerial_normal("air-hop-n-c", air_capture(kind="hop", attack_action=0x174, attack_steps=(4, 2, 3)),
                                targets, DEFENCES, JUMP_STOCK).status == "PASS"
    # Standard whiff cut off before reaching active_step fails.
    assert assess_aerial_normal("air-hop-n-c", air_capture(kind="hop", attack_action=0x174, attack_steps=(4, 1)),
                                targets, DEFENCES, JUMP_STOCK).status == "FAIL"
    # Early prejump instant-air launches straight into rise action from prejump without entering jump-air first.
    assert assess_aerial_normal(
        "air-early-f-c",
        air_capture(prejump=0x009, include_air=False, attack_state=0x053, attack_action=0x086, attack_steps=(4, 2, 6, 4, 12)),
        targets, DEFENCES, JUMP_STOCK,
    ).status == "PASS"
    assert assess_aerial_normal(
        "air-early-f-c",
        air_capture(prejump=0x009, include_air=False, attack_state=0x053, attack_action=0x087, attack_steps=(4, 2, 6, 4, 12)),
        targets, DEFENCES, JUMP_STOCK,
    ).status == "FAIL"
    # Late press must play the fall action and may be cut short by touchdown during startup.
    assert assess_aerial_normal(
        "air-late-f-c",
        air_capture(prejump=0x009, air_override=0x00C, attack_state=0x053, attack_action=0x087, attack_steps=(4, 1)),
        targets, DEFENCES, JUMP_STOCK,
    ).status == "PASS"
    assert assess_aerial_normal(
        "air-late-f-c",
        air_capture(prejump=0x009, air_override=0x00C, attack_state=0x053, attack_action=0x086, attack_steps=(4, 1)),
        targets, DEFENCES, JUMP_STOCK,
    ).status == "FAIL"
    # Refused by guard (never enters $052) fails.
    assert assess_aerial_normal("air-jump-n-c", air_capture(attack_state=0x00B, attack_action=0x004),
                                targets, DEFENCES, JUMP_STOCK).status == "FAIL"
    # Wrong action for hop fails.
    assert assess_aerial_normal("air-hop-n-c", air_capture(kind="hop", attack_action=0x084),
                                targets, DEFENCES, JUMP_STOCK).status == "FAIL"
    # Airborne jump restart fails.
    assert assess_aerial_normal("air-jump-n-c", air_capture(restart=True),
                                targets, DEFENCES, JUMP_STOCK).status == "FAIL"
    # Missing landing recovery fails.
    assert assess_aerial_normal("air-jump-n-c", air_capture(land_frames=0),
                                targets, DEFENCES, JUMP_STOCK).status == "FAIL"
    # air-hit requires a single hit inside the attack window with adapted damage and bounded hitstop.
    assert assess_aerial_normal("air-hit-n-c", air_capture(attack_action=0x085, hit=16, loss=9),
                                targets, DEFENCES, JUMP_STOCK).status == "PASS"
    assert assess_aerial_normal("air-hit-n-c", air_capture(attack_action=0x085, hit=3, loss=9),
                                targets, DEFENCES, JUMP_STOCK).status == "FAIL"
    assert assess_aerial_normal("air-hit-n-c", air_capture(attack_action=0x085),
                                targets, DEFENCES, JUMP_STOCK).status == "FAIL"
    assert assess_aerial_normal("air-hit-n-c", air_capture(attack_action=0x085, hit=16, loss=3),
                                targets, DEFENCES, JUMP_STOCK).status == "FAIL"
    assert assess_aerial_normal("air-hit-n-c", air_capture(attack_action=0x085, attack_steps=(4, 2, 40, 4, 2), hit=17, loss=9),
                                targets, DEFENCES, JUMP_STOCK).status == "FAIL"


def test_hit_reaction_scenario_names_and_assessment():
    from match.trio_fault_replay import assess_hit_reaction, hit_reaction_scenario

    assert hit_reaction_scenario("hit") == "hit"
    assert hit_reaction_scenario("hit-p2") == "hit"
    assert hit_reaction_scenario("hit-crouch-light-p2") == "hit-crouch-light"
    assert hit_reaction_scenario("hit-from-air") == "hit-from-air"
    assert hit_reaction_scenario("hit-air-p2") == "hit-air"
    assert hit_reaction_scenario("hit-hop-air") == "hit-hop-air"
    assert hit_reaction_scenario("air-hit-n-c") is None
    assert hit_reaction_scenario("ko-p1") is None

    def hit_capture(*, side="P1", state=0x0E8, action=0x188, land_action=None, next_state=0x000,
                    push_px=50.0, frames_in=25, y_px=0, exit_d8=0, exit_obj=2, hp_loss=12):
        sign = 1 if side == "P2" else -1
        obj = 0x101B00 if side == "P2" else 0x101080
        rows = []
        for tick in range(80):
            st, ac, x, y, d8, of, hp = 0, 0, 200.0, 0, 0, 2, 112
            if 10 <= tick < 10 + frames_in:
                st, ac = state, action
                frac = (tick - 10 + 1) / frames_in
                x = 200.0 + sign * push_px * frac
                y = y_px if land_action else 0
                d8 = 0x00000001
                hp = 112 - hp_loss
            elif land_action and 10 + frames_in <= tick < 10 + frames_in + 3:
                st, ac = state, land_action
                x = 200.0 + sign * push_px
                y = 0
                d8 = 0x00000001
                hp = 112 - hp_loss
            elif tick >= 10 + frames_in + (3 if land_action else 0):
                st = next_state if tick < 55 else 0
                ac = 0x035 if st == 0x005 else 0
                x = 200.0 + sign * push_px
                d8 = exit_d8 if tick == 10 + frames_in + (3 if land_action else 0) else 0
                of = exit_obj if tick == 10 + frames_in + (3 if land_action else 0) else 2
                hp = 112 - hp_loss
            values = (255, obj, 0, 0x30, (st << 16) | ac, int(x * 65536) & 0xFFFFFFFF, y << 16,
                      1, 0, of, 0, d8, 0, 3, hp)
            rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
        return read_frames("\n".join(rows), 0, 79)

    assert assess_hit_reaction("hit", hit_capture()).status == "PASS"
    assert assess_hit_reaction("hit-p2", hit_capture(side="P2")).status == "PASS"
    assert assess_hit_reaction("hit-crouch", hit_capture(state=0x0EE, action=0x18E, next_state=0x005)).status == "PASS"
    assert assess_hit_reaction("hit-air", hit_capture(state=0x122, action=0x216, land_action=0x217, y_px=30)).status == "PASS"
    assert assess_hit_reaction("hit-hop-air-p2", hit_capture(side="P2", state=0x123, action=0x218, land_action=0x219, y_px=25)).status == "PASS"
    # Guard returning straight to $000 fails.
    assert assess_hit_reaction("hit", hit_capture(state=0x000, action=0x000, push_px=0.0)).status == "FAIL"
    # Zero pushback fails.
    assert assess_hit_reaction("hit", hit_capture(push_px=0.0)).status == "FAIL"
    # Crouching hit exiting to $000 instead of $005 fails.
    assert assess_hit_reaction("hit-crouch", hit_capture(state=0x0EE, action=0x18E, next_state=0x000)).status == "FAIL"
    # Uncleared P6 hitstop/lock flags on exit fail.
    assert assess_hit_reaction("hit", hit_capture(exit_d8=0x08000000)).status == "FAIL"
    assert assess_hit_reaction("hit", hit_capture(exit_d8=0x00000001)).status == "FAIL"
    assert assess_hit_reaction("hit", hit_capture(exit_obj=0x00000202)).status == "FAIL"


def expand_inputs(runs):
    """Per-frame button sets of a (count, buttons) input sequence."""
    return [set(filter(None, buttons.split("+"))) for count, buttons in runs for _ in range(count)]


@pytest.mark.parametrize(("side_name", "own", "opp"), [("P1", "", "p2"), ("P2", "p2", "")])
def test_hit_hop_air_presses_a_on_the_first_airborne_frame_and_meets_it_with_crouching_c(side_name, own, opp):
    from match.trio_fault_replay import hit_reaction_inputs

    frames = expand_inputs(hit_reaction_inputs("hit-hop-air", side_name, FIGHTERS[0x30]))
    tap = next(index for index, held in enumerate(frames) if f"{own}up" in held)
    # One frame of up makes a hop; a button pressed during the prejump would turn it into a full jump.
    assert sum(f"{own}up" in held for held in frames) == 1
    presses = [index - tap for index, held in enumerate(frames) if f"{own}a" in held]
    assert presses == [6]
    # The opponent's crouching C goes down on the tap frame, for four frames.
    assert [index - tap for index, held in enumerate(frames) if f"{opp}c" in held] == [0, 1, 2, 3]
    assert all(f"{opp}down" in held for held in frames[tap:])


@pytest.mark.parametrize("fighter", [0x30, 0x31, 0x32])
@pytest.mark.parametrize("side_name", ["P1", "P2"])
def test_ko_script_swings_ten_times_and_lets_the_stun_gauge_drain(fighter, side_name):
    from match.trio_fault_replay import (
        KO_HITS, KO_HIT_PERIOD, KO_SIDES, KO_STUN_DRAIN_FRAMES, KO_WALK_IN_FRAMES, START, build_ko_input_script,
    )

    text, end_frame = build_ko_input_script("setup\n", fighter, side_name, include_control_probe=False)
    ko_side = KO_SIDES[side_name]
    swings = [int(line.split()[0].split("-")[0]) for line in text.splitlines()[1:]
              if line.split()[1] == ko_side.opponent_attack_btn]
    assert len(swings) == KO_HITS == 10
    walks = [line for line in text.splitlines()[1:] if line.split()[1] == ko_side.opponent_walk_btn]
    assert len(walks) == KO_HITS  # the approach plus one walk-in before each later swing
    assert swings[0] > START
    gaps = [later - earlier for earlier, later in zip(swings, swings[1:])]
    drained = [KO_HIT_PERIOD + KO_STUN_DRAIN_FRAMES.get(number, 0) for number in range(1, KO_HITS)]
    assert gaps == drained
    # Every swing is preceded by a walk-in that closes the heavy pushback.
    assert KO_WALK_IN_FRAMES >= 34
    assert end_frame == swings[-1] + 180


def test_team_wipe_script_ends_three_bars_and_waits_for_each_replacement():
    from match.trio_fault_replay import (
        KO_HITS, KO_REPLACEMENT_FRAMES, KO_SIDES, build_ko_input_script, build_team_wipe_input_script,
    )

    ko_side = KO_SIDES["P1"]
    text, end_frame = build_team_wipe_input_script("setup\n", 0x31)
    swings = [int(line.split()[0].split("-")[0]) for line in text.splitlines()[1:]
              if line.split()[1] == ko_side.opponent_attack_btn]
    assert len(swings) == 3 * KO_HITS
    single, _ = build_ko_input_script("setup\n", 0x31, "P1", include_control_probe=False)
    single_swings = [int(line.split()[0].split("-")[0]) for line in single.splitlines()[1:]
                     if line.split()[1] == ko_side.opponent_attack_btn]
    first_bar = [swing - swings[0] for swing in swings[:KO_HITS]]
    assert first_bar == [swing - single_swings[0] for swing in single_swings]
    # After each lethal swing the next bar starts only once the fall and the teammate's entry are over.
    for number in (1, 2):
        lethal, following = swings[number * KO_HITS - 1], swings[number * KO_HITS]
        assert following - lethal >= KO_REPLACEMENT_FRAMES
    # The final K.O. scream (up to ~103 frames) has room to finish after the last swing.
    assert end_frame - swings[-1] >= 150


def test_knockdown_and_dizzy_scenario_names_and_assessment():
    from match.trio_fault_replay import (
        DIZZY_MIN_LOOP_FRAMES, DIZZY_STUN_BIT_DC, KNOCKDOWN_GROUND_FRAMES,
        assess_dizzy, assess_grab, assess_knockdown, dizzy_scenario, grab_scenario, knockdown_scenario,
    )

    assert knockdown_scenario("kd-sweep") == "kd-sweep"
    assert knockdown_scenario("kd-sweep-p2") == "kd-sweep"
    assert knockdown_scenario("kd-air") == "kd-air"
    assert knockdown_scenario("kd-hard-p2") == "kd-hard"
    assert knockdown_scenario("kd-safe-fall") == "kd-safe-fall"
    assert knockdown_scenario("hit") is None
    assert dizzy_scenario("dizzy") and dizzy_scenario("dizzy-p2")
    assert not dizzy_scenario("kd-sweep")

    def kd_capture(*, side="P1", kd_state=0x120, acts=(0x210, 0x211, 0x212), next_state=0x0D7,
                   next_act=0x059, ground_f=KNOCKDOWN_GROUND_FRAMES, push_px=55.0, exit_d8=0, pre_y=0):
        sign = 1 if side == "P2" else -1
        obj = 0x101B00 if side == "P2" else 0x101080
        rows = []
        # 0..9 idle (or airborne if pre_y > 0); 10..29 air; optional 6f bounce; optional ground_f settle; then 20f next_state; then idle.
        s0, s1 = 10, 30
        s2 = 36 if len(acts) == 3 else s1
        s3 = (s2 + ground_f) if len(acts) >= 2 else s1
        s4 = s3 + 20
        for tick in range(s4 + 20):
            st, ac, x, y, d8, hp = 0, 0, 200.0, (pre_y if tick == s0 - 1 else 0), 0, 112
            if s0 <= tick < s1:
                st, ac, y, hp = kd_state, acts[0], 25, 100
                x = 200.0 + sign * push_px * 0.6 * (tick - s0 + 1) / (s1 - s0)
            elif len(acts) == 3 and s1 <= tick < s2:
                st, ac, y, hp = kd_state, acts[1], 5, 100
                x = 200.0 + sign * push_px * 0.85
            elif len(acts) >= 2 and s2 <= tick < s3:
                st, ac, y, hp = kd_state, acts[-1], 0, 100
                x = 200.0 + sign * push_px
            elif s3 <= tick < s4:
                st, ac, y, hp = next_state, next_act, 0, 100
                x = 200.0 + sign * push_px
            elif tick >= s4:
                st, ac, y, hp = 0, 0, 0, 100
                x = 200.0 + sign * push_px
                d8 = exit_d8 if tick == s4 else 0
            values = (255, obj, 0, 0x30, (st << 16) | ac, int(x * 65536) & 0xFFFFFFFF, y << 16,
                      1, 0, 2, 0, d8, 0, 3, hp)
            rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
        return read_frames("\n".join(rows), 0, s4 + 19)

    assert assess_knockdown("kd-sweep", kd_capture()).status == "PASS"
    assert assess_knockdown("kd-sweep-p2", kd_capture(side="P2")).status == "PASS"
    assert assess_knockdown("kd-air", kd_capture(kd_state=0x0FA, acts=(0x19E, 0x19F, 0x1A0), pre_y=20)).status == "PASS"
    assert assess_knockdown("kd-air", kd_capture(kd_state=0x0FA, acts=(0x19E, 0x19F, 0x1A0), pre_y=0)).status == "FAIL"
    assert assess_knockdown("kd-hard", kd_capture(kd_state=0x0FE, acts=(0x1AA, 0x1AB, 0x1AC))).status == "PASS"
    assert assess_knockdown("kd-red-kick", kd_capture(kd_state=0x0F7, acts=(0x198, 0x199), next_state=0x0D6, next_act=0x05A, ground_f=21, push_px=0.0)).status == "PASS"
    assert assess_knockdown("kd-red-kick", kd_capture(kd_state=0x0F7, acts=(0x198, 0x199), next_state=0x0D5, next_act=0x056, ground_f=21, push_px=0.0)).status == "FAIL"
    assert assess_knockdown("kd-air-slam", kd_capture(kd_state=0x11C, acts=(0x205, 0x206, 0x207), ground_f=17, pre_y=20)).status == "PASS"
    assert assess_knockdown("kd-air-slam", kd_capture(kd_state=0x11C, acts=(0x205, 0x206, 0x207), ground_f=17, pre_y=0)).status == "FAIL"
    assert assess_knockdown("kd-safe-fall", kd_capture(acts=(0x210,), next_state=0x0D5, next_act=0x056)).status == "PASS"
    assert assess_knockdown("kd-sweep", kd_capture(ground_f=3)).status == "FAIL"
    assert assess_knockdown("kd-sweep", kd_capture(next_state=0x000, next_act=0x000)).status == "FAIL"
    assert assess_knockdown("kd-sweep", kd_capture(exit_d8=0x08000000)).status == "FAIL"

    def grab_capture(*, state=0x17C, spans=((0x28C, 72), (0x1C3, 9), (0x1C4, 9)), wake_f=27, ignore=False,
                     escape=None, hurt=True):
        rows = []
        timeline = [(0, 0)] * 10
        if escape is not None:
            timeline += [(escape[0], 0x05D)] * escape[1]
        elif not ignore:
            timeline += [(state, act) for act, n in spans for _ in range(n)] + [(0x0D7, 0x059)] * wake_f
        timeline += [(0, 0)] * 20
        for tick, (st, ac) in enumerate(timeline):
            hp = 100 if tick >= 12 and hurt and not ignore else 112
            values = (255, 0x101080, 0, 0x30, (st << 16) | ac, 200 << 16, 0, 1, 0, 2, 0, 0, 0, 3, hp)
            rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
        return read_frames("\n".join(rows), 0, len(timeline) - 1)

    iori = ((0x28E, 38),)
    assert assess_grab("grab-c", grab_capture()).status == "PASS"
    assert assess_grab("grab-d", grab_capture(state=0x17D)).status == "PASS"
    assert assess_grab("grab-c-p2", grab_capture()).status == "FAIL"  # P2 is thrown by Iori, not Kyo
    assert assess_grab("grab-d-p2", grab_capture(state=0x17F, spans=iori)).status == "FAIL"  # no $0FA fall
    assert grab_scenario("grab-c-p2") == "grab-c" and grab_scenario("escape-d-p2") == "escape-d"
    assert grab_scenario("kd-sweep") is None
    assert assess_grab("grab-c", grab_capture(ignore=True)).status == "FAIL"
    assert assess_grab("grab-c", grab_capture(state=0x17D)).status == "FAIL"
    assert assess_grab("grab-c", grab_capture(spans=((0x28C, 40), (0x1C3, 9), (0x1C4, 9)))).status == "FAIL"
    assert assess_grab("grab-c", grab_capture(wake_f=10)).status == "PASS"  # SVC wake-up timing per fighter
    assert assess_grab("escape-c", grab_capture(escape=(0x0D0, 32), hurt=False)).status == "PASS"
    assert assess_grab("escape-d-p2", grab_capture(escape=(0x0D1, 32), hurt=False)).status == "PASS"
    assert assess_grab("escape-c", grab_capture(escape=(0x0D0, 20), hurt=False)).status == "FAIL"
    assert assess_grab("escape-c", grab_capture(escape=(0x0D0, 32), hurt=True)).status == "FAIL"
    assert assess_grab("escape-c", grab_capture()).status == "FAIL"

    def dizzy_capture(*, loop_f=DIZZY_MIN_LOOP_FRAMES + 20, stun_bit=DIZZY_STUN_BIT_DC, ko=False, exit_st=0):
        rows = []
        t_d8, t_wake, t_loop = 10, 40, 60
        t_end = t_loop + loop_f
        for tick in range(t_end + 15):
            st, ac, pose, dc, hp = 0, 0, 0, 0, 30
            if t_d8 <= tick < t_wake:
                st, ac = 0x0D8, 0x19E
            elif t_wake <= tick < t_loop:
                st, ac, dc = 0x0D9, 0x059, stun_bit
            elif t_loop <= tick < t_end:
                st, ac, pose, dc = 0x0D9, 0x058, (tick // 8) % 3, stun_bit
            elif tick >= t_end:
                st, ac = exit_st, 0
            if ko and tick >= t_d8:
                hp = 0
            values = (255, 0x101080, 0, 0x30, (st << 16) | ac, 200 << 16, 0,
                      1, pose, 2, 0, 0, dc, 3, hp)
            rows.append("\t".join((str(tick), *(f"{v:x}" for v in values))))
        return read_frames("\n".join(rows), 0, t_end + 14)

    assert assess_dizzy("dizzy", dizzy_capture()).status == "PASS"
    assert assess_dizzy("dizzy", dizzy_capture(loop_f=20)).status == "FAIL"
    assert assess_dizzy("dizzy", dizzy_capture(stun_bit=0)).status == "FAIL"
    assert assess_dizzy("dizzy", dizzy_capture(ko=True)).status == "FAIL"
    assert assess_dizzy("dizzy", dizzy_capture(exit_st=0x0D9)).status == "FAIL"
