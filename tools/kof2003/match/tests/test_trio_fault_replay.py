import pytest

from match.trio_fault_replay import assess, crouch_references, read_frames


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


@pytest.mark.parametrize("name,state,held", [("forward", 1, 8), ("back", 2, 4)])
def test_walk_animates_with_zero_displacement(name, state, held):
    walk = (1, dict(held=held, state=state, action=state, pose=2))
    stop = (3, dict(held=0, state=0, action=0))
    still = capture(walk, (2, dict(step=1, pose=3)), stop)
    moved = capture(walk, (2, dict(step=1, pose=3, x=(100 << 16) + 1)), stop)

    assert assess(name, still).status == "FAIL"
    assert assess(name, moved).status == "PASS"
    assert assess(name, capture((1, dict(held=held)), stop)).status == "PASS"

    moved_after_release = capture(walk, (2, dict(step=1, pose=3)), stop,
                                  (4, dict(x=(100 << 16) + 1)))
    assert assess(name, moved_after_release).status == "FAIL"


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
        crouch_references(program)
