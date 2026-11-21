"""Tests for svc_capture.py parsing, animation summary, projectile detection, and export."""
import json
from pathlib import Path

from match import svc_capture as sc


SAMPLE_FRAME_1 = {
    "frame": 100,
    "cam": {"x": 10, "y": 0, "gate": 1},
    "p1": {
        "x": 80,
        "y": 0,
        "flip": 0,
        "anim": "0004FA12",
        "hp": 224,
        "meter": 1000,
        "stun": 0,
        "guard": 500,
        "hitstun": 0,
        "mask": 3,
        "boxes": [
            {"slot": 0, "id": 1, "kind": "hurt", "x": 0, "y": 20, "w": 16, "h": 24},
            {"slot": 1, "id": 12, "kind": "attack", "x": 30, "y": 20, "w": 12, "h": 8},
        ],
        "push": {"x": 0, "y": 0, "w": 18, "h": 40},
    },
    "p2": {
        "x": 160,
        "y": 0,
        "flip": 1,
        "anim": "00050010",
        "hp": 200,
        "meter": 0,
        "stun": 0,
        "guard": 400,
        "hitstun": 1,
        "mask": 1,
        "boxes": [
            {"slot": 0, "id": 2, "kind": "hurt", "x": 0, "y": 15, "w": 14, "h": 20},
        ],
        "push": {"x": 0, "y": 0, "w": 18, "h": 40},
    },
    "children": [
        {
            "slot": 0,
            "x": 110,
            "y": 20,
            "flip": 0,
            "anim": "0005A100",
            "mask": 1,
            "boxes": [
                {"slot": 0, "id": 58, "kind": "proj", "x": 0, "y": 0, "w": 8, "h": 8},
            ],
        }
    ],
}

SAMPLE_FRAME_2 = {
    "frame": 101,
    "cam": {"x": 10, "y": 0, "gate": 1},
    "p1": {
        "x": 82,
        "y": 0,
        "flip": 0,
        "anim": "0004FA12",
        "hp": 224,
        "meter": 1000,
        "stun": 0,
        "guard": 500,
        "hitstun": 0,
        "mask": 1,
        "boxes": [
            {"slot": 0, "id": 1, "kind": "hurt", "x": 0, "y": 20, "w": 16, "h": 24},
        ],
        "push": {"x": 0, "y": 0, "w": 18, "h": 40},
    },
    "p2": {
        "x": 162,
        "y": 0,
        "flip": 1,
        "anim": "00050010",
        "hp": 190,
        "meter": 0,
        "stun": 0,
        "guard": 400,
        "hitstun": 1,
        "mask": 1,
        "boxes": [
            {"slot": 0, "id": 2, "kind": "hurt", "x": 0, "y": 15, "w": 14, "h": 20},
        ],
        "push": {"x": 0, "y": 0, "w": 18, "h": 40},
    },
    "children": [
        {
            "slot": 0,
            "x": 116,
            "y": 20,
            "flip": 0,
            "anim": "0005A100",
            "mask": 1,
            "boxes": [
                {"slot": 0, "id": 58, "kind": "proj", "x": 0, "y": 0, "w": 8, "h": 8},
            ],
        }
    ],
}

SAMPLE_FRAME_3 = {
    "frame": 102,
    "cam": {"x": 10, "y": 0, "gate": 1},
    "p1": {
        "x": 84,
        "y": 0,
        "flip": 0,
        "anim": "0004FA50",  # New anim pointer
        "hp": 224,
        "meter": 1000,
        "stun": 0,
        "guard": 500,
        "hitstun": 0,
        "mask": 1,
        "boxes": [
            {"slot": 0, "id": 1, "kind": "hurt", "x": 0, "y": 20, "w": 16, "h": 24},
        ],
        "push": {"x": 0, "y": 0, "w": 18, "h": 40},
    },
    "p2": {
        "x": 162,
        "y": 0,
        "flip": 1,
        "anim": "00050020",
        "hp": 190,
        "meter": 0,
        "stun": 0,
        "guard": 400,
        "hitstun": 0,
        "mask": 1,
        "boxes": [
            {"slot": 0, "id": 2, "kind": "hurt", "x": 0, "y": 15, "w": 14, "h": 20},
        ],
        "push": {"x": 0, "y": 0, "w": 18, "h": 40},
    },
    "children": [],  # Child despawned
}


def test_parse_frame_dict():
    cap = sc.parse_frame_dict(SAMPLE_FRAME_1)
    assert cap.frame == 100
    assert cap.cam_x == 10
    assert cap.p1.x == 80
    assert cap.p1.anim == "0004FA12"
    assert len(cap.p1.boxes) == 2
    assert cap.p1.boxes[0].kind == "hurt"
    assert cap.p1.boxes[1].kind == "attack"
    assert cap.p1.push is not None
    assert cap.p1.push.half_w == 18
    assert cap.p2.hitstun is True
    assert len(cap.children) == 1
    assert cap.children[0].slot == 0
    assert cap.children[0].boxes[0].kind == "proj"


def test_summarize_animations():
    captures = [sc.parse_frame_dict(f) for f in (SAMPLE_FRAME_1, SAMPLE_FRAME_2, SAMPLE_FRAME_3)]
    anims = sc.summarize_animations(captures, "p1")

    assert len(anims) == 2
    # Segment 1: frames 100 to 101 (duration 2)
    s1 = anims[0]
    assert s1.anim == "0004FA12"
    assert s1.start_frame == 100
    assert s1.end_frame == 101
    assert s1.duration == 2
    assert s1.total_dx == 2  # from 80 to 82
    assert "hurt" in s1.box_kinds
    assert "attack" in s1.box_kinds

    # Segment 2: frame 102 (duration 1)
    s2 = anims[1]
    assert s2.anim == "0004FA50"
    assert s2.start_frame == 102
    assert s2.end_frame == 102
    assert s2.duration == 1
    assert s2.total_dx == 0
    assert "attack" not in s2.box_kinds


def test_detect_projectiles():
    captures = [sc.parse_frame_dict(f) for f in (SAMPLE_FRAME_1, SAMPLE_FRAME_2, SAMPLE_FRAME_3)]
    projs = sc.detect_projectiles(captures)

    assert len(projs) == 1
    p = projs[0]
    assert p["slot"] == 0
    assert p["spawn_frame"] == 100
    assert p["end_frame"] == 101
    assert p["duration"] == 2
    assert p["spawn_x"] == 110
    assert p["p1_rel_x"] == 30  # 110 - 80
    assert p["has_attack"] is True
    assert "proj" in p["box_kinds"]


def test_export_tsv(tmp_path):
    captures = [sc.parse_frame_dict(f) for f in (SAMPLE_FRAME_1, SAMPLE_FRAME_2, SAMPLE_FRAME_3)]
    out_tsv = tmp_path / "out.tsv"
    sc.export_tsv(captures, out_tsv, "p1")

    lines = out_tsv.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 4  # Header + 3 frames
    assert lines[0].startswith("frame\tanim\tx\ty")

    f1 = lines[1].split("\t")
    assert f1[0] == "100"
    assert f1[1] == "0004FA12"
    assert f1[2] == "80"
    assert f1[12] == "2"  # box_count
    assert f1[13] == "1"  # has_attack
    assert f1[14] == "1"  # child_count


def test_parse_capture_stream():
    jsonl_text = "\n".join(json.dumps(f) for f in (SAMPLE_FRAME_1, SAMPLE_FRAME_2))
    caps = list(sc.parse_capture_stream(jsonl_text.splitlines()))
    assert len(caps) == 2
    assert caps[0].frame == 100
    assert caps[1].frame == 101
