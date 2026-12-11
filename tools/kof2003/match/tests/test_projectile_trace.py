"""Projectile traces follow a new object for the lifetime of one allocation."""

import pytest

from match.projectile_trace import read_svc_projectile_frames, trace_projectile


def test_follows_the_new_projectile_until_it_disappears():
    snapshots = {
        99: {1: "old"},
        100: {1: "old"},
        101: {1: "old", 2: "flight"},
        102: {2: "vanishing"},
        103: {},
        104: {2: "reused"},
    }
    assert trace_projectile(snapshots, 100) == (2, (101, 102))


def test_selects_the_declared_spawn_animation_then_keeps_other_phases():
    snapshots = {
        19: {1: "flight"},
        20: {1: "flight", 2: "dust", 3: "initializing"},
        21: {2: "dust", 3: "flight"},
        22: {3: "vanishing"},
        23: {},
    }
    assert trace_projectile(snapshots, 20, matches_spawn=lambda sample: sample == "flight") == (3, (21, 22))


def test_a_projectile_already_present_when_the_recording_starts_is_not_a_spawn():
    assert trace_projectile({20: {1: "flight"}, 21: {1: "flight"}, 22: {}}, 20) is None


def test_reports_simultaneous_spawns_that_cannot_be_distinguished():
    with pytest.raises(ValueError, match="multiple projectile spawns at frame 20"):
        trace_projectile({19: {}, 20: {1: "flight", 2: "flight"}}, 20)


def test_reads_only_the_requested_thrower_and_preserves_empty_frames():
    text = (
        "frame\towner\taddress\tanimation\tx\ty\tboxes\n"
        "19\t\t\t\t\t\t\n"
        "20\tP2\t2000\t12\t50\t20\t\n"
        "21\tP2\t2000\t12\t46\t20\t\n"
        "21\tP1\t1000\t12\t32\t20\t24,0,0,2,3\n"
        "22\tP1\t1000\t13\t36\t20\t\n"
        "23\t\t\t\t\t\t\n"
    )

    first = read_svc_projectile_frames(text, "P1")
    assert first[19] == first[20] == first[23] == {}
    assert trace_projectile(first, 20, matches_spawn=lambda sample: sample.animation == 0x12) == (0x1000, (21, 22))
    assert first[21][0x1000].boxes == "24,0,0,2,3"
    assert trace_projectile(read_svc_projectile_frames(text, "P2"), 20) == (0x2000, (20, 21))
