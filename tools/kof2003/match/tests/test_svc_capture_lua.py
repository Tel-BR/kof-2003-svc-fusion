"""Runs svc_capture.lua against a fake MAME environment (needs lupa; skipped without it)."""
import json
from pathlib import Path

import pytest

lupa = pytest.importorskip("lupa.lua54")

LUA = Path(__file__).resolve().parents[1] / "svc_capture.lua"

FAKE_MAME = r"""
local function space()
    local s = {mem = {}}
    function s:read_u8(a) return self.mem[a] or 0 end
    function s:read_u16(a) return self.mem[a] or 0 end
    function s:read_u32(a) return self.mem[a] or 0 end
    return s
end

fake = {exited = false, frame_cb = nil}
fake.prog = space()
fake.main = {spaces = {program = fake.prog}}

manager = {
    machine = {
        devices = {[':maincpu'] = fake.main},
        exit = function(self) fake.exited = true end
    }
}

emu = {
    register_frame_done = function(cb, name) fake.frame_cb = cb end
}

function fake.frame()
    if fake.frame_cb then fake.frame_cb() end
end
"""


@pytest.fixture
def run_lua(tmp_path, monkeypatch):
    log_file = tmp_path / "capture.jsonl"
    monkeypatch.setenv("CAPTURE_LOG", str(log_file))
    monkeypatch.setenv("CAPTURE_FIRST", "1")
    monkeypatch.setenv("LAST_FRAME", "3")
    monkeypatch.setenv("REPLAY_OFFSET", "1")

    def runner():
        runtime = lupa.LuaRuntime()
        runtime.execute(FAKE_MAME)
        fake = runtime.globals().fake
        runtime.execute(LUA.read_text(encoding="utf-8"))
        return fake, log_file

    return runner


def test_lua_captures_frame_records_and_exits_at_last_frame(run_lua):
    fake, log_file = run_lua()

    # Populate fake MAME memory for P1 at 0x10A100
    p1 = 0x10A100
    fake.prog.mem[p1 + 0x18] = 120    # X position
    fake.prog.mem[p1 + 0x20] = 15     # Y position
    fake.prog.mem[p1 + 0x31] = 0      # Facing right
    fake.prog.mem[p1 + 0x28] = 0x1234 # Anim
    fake.prog.mem[p1 + 0x139] = 200   # HP
    fake.prog.mem[p1 + 0xE8] = 50     # Meter
    fake.prog.mem[p1 + 0x261] = 1     # Box 0 active
    fake.prog.mem[p1 + 0x262] = 12    # Box 0 ID (attack)
    fake.prog.mem[p1 + 0x263] = 10    # rel_x raw (10 * 2 = 20)
    fake.prog.mem[p1 + 0x264] = 5     # rel_y raw (5 * 2 = 10)
    fake.prog.mem[p1 + 0x265] = 16    # half_w
    fake.prog.mem[p1 + 0x266] = 8     # half_h

    # Pushbox
    fake.prog.mem[p1 + 0x27B] = 0     # push_x
    fake.prog.mem[p1 + 0x27C] = 0     # push_y
    fake.prog.mem[p1 + 0x27D] = 18    # push_w
    fake.prog.mem[p1 + 0x27E] = 40    # push_h

    # Camera
    fake.prog.mem[0x10B4CE] = 5       # camx
    fake.prog.mem[0x10B4D6] = 2       # camy
    fake.prog.mem[0x10B4B7] = 1       # draw gate

    # Step frame 1
    fake.frame()
    assert fake.exited is False

    # Step frame 2
    fake.frame()
    assert fake.exited is False

    # Step frame 3 (LAST_FRAME)
    fake.frame()
    assert fake.exited is True

    lines = log_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3

    f1 = json.loads(lines[0])
    assert f1["frame"] == 1
    assert f1["cam"]["x"] == 13 # 5 + 8
    assert f1["cam"]["y"] == 2
    assert f1["p1"]["x"] == 120
    assert f1["p1"]["y"] == 15
    assert f1["p1"]["anim"] == "00001234"
    assert f1["p1"]["hp"] == 200
    assert len(f1["p1"]["boxes"]) == 1
    b0 = f1["p1"]["boxes"][0]
    assert b0["slot"] == 0
    assert b0["id"] == 12
    assert b0["kind"] == "attack"
    assert b0["x"] == 20
    assert b0["y"] == 10
    assert b0["w"] == 16
    assert b0["h"] == 8
    assert f1["p1"]["push"]["w"] == 18
    assert f1["p1"]["push"]["h"] == 40


def test_projectile_capture_ignores_an_ended_animation_with_a_stale_owner(tmp_path, monkeypatch):
    from match.projectile_trace import read_svc_projectile_frames, trace_projectile

    output = tmp_path / "projectile.tsv"
    monkeypatch.setenv("PROJECTILE_LOG", str(output))
    monkeypatch.setenv("CAPTURE_FIRST", "1")
    monkeypatch.setenv("REPLAY_OFFSET", "1")
    runtime = lupa.LuaRuntime()
    runtime.execute(FAKE_MAME)
    runtime.execute("fake.prog.read_i16 = fake.prog.read_u16")
    runtime.execute(LUA.with_name("svc_projectiles.lua").read_text(encoding="utf-8"))
    fake = runtime.globals().fake
    first, second = 0x101000, 0x100B00

    fake.frame()
    for base, owner in ((first, 0x10A100), (second, 0x10A380)):
        fake.prog.mem[base] = 0x2000
        fake.prog.mem[base + 0x84] = owner
        fake.prog.mem[base + 0x72] = 0x12
    fake.frame()
    fake.prog.mem[first + 0x72] = 0x13
    fake.frame()
    fake.prog.mem[first + 0x7C] = 0x80
    fake.frame()

    log = output.read_text(encoding="ascii")
    assert trace_projectile(read_svc_projectile_frames(log, "P1"), 2) == (first, (2, 3))
    assert trace_projectile(read_svc_projectile_frames(log, "P2"), 2) == (second, (2, 3, 4))
