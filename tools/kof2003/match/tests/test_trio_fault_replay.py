import pytest

from match.trio_fault_replay import (
    KO_ENTRY_AIR_FRAMES, KO_ENTRY_TOTAL_FRAMES, KO_CONTROL_RETURN_FRAME, WALK_HOLD_FRAMES,
    assess, assess_ko, assess_push, svc_references, held_mask, read_frames, read_ko_frames,
    read_push_frames,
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
    ("roll", 0x30, 0x30, 100), ("normal-a", 0x41, 0x10, 100), ("hit", 0xE8, 0, 87),
])
def test_lock_is_persistent_nonidle_state_even_with_idle_action(name, state, held, hp):
    changes = [(1, dict(held=held, state=state, hp=hp)), (2, dict(held=0))]
    assert assess(name, capture(*changes)).status == "FAIL"
    assert assess(name, capture(*changes, (40, dict(state=0)))).status == "PASS"


def test_a_missed_hit_cannot_pass():
    with pytest.raises(ValueError, match="no damage"):
        assess("hit", capture())


def test_jump_absence_and_lock_are_distinct():
    assert assess("up", capture((1, dict(held=1)), (2, dict(held=0)))).status == "OBS"
    stuck = capture((1, dict(held=1, state=8)), (2, dict(held=0)))
    assert assess("up", stuck).status == "FAIL"
    jumped = capture(
        (1, dict(held=1, state=8)), (2, dict(held=0, y=1 << 16)),
        (40, dict(state=0, y=0)),
    )
    assert assess("up", jumped).status == "PASS"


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
