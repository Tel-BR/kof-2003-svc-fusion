"""Runs svc_id_readers.lua's watch mode against a fake MAME (needs the lupa package; skipped without it).

The console lines are invented, not captured from the game."""
from pathlib import Path

import pytest

lupa = pytest.importorskip("lupa.lua54")

LUA = Path(__file__).resolve().parents[1] / "svc_id_readers.lua"

FAKE = r"""
fake = {wps = {}, exited = false}
local prog = {}
function prog:read_u8(a) return 0 end
function prog:read_u32(a) return 0 end
function prog:install_read_tap() error('this test arms no taps') end
fake.debugger = {consolelog = {}}
fake.main = {spaces = {program = prog}, state = {PC = {value = 0}},
    debug = {wpset = function(self, space, kind, addr, len, cond, act)
        fake.wps[#fake.wps + 1] = {program = space == prog, kind = kind, addr = addr, len = len, cond = cond, act = act}
        return #fake.wps
    end}}
manager = {machine = {devices = {[':maincpu'] = fake.main}, debugger = fake.debugger,
                      exit = function(self) fake.exited = true end}}
emu = {register_frame_done = function(cb, name) fake.frame_cb = cb end}
function fake.frame() fake.frame_cb() end
function fake.say(line) local log = fake.debugger.consolelog log[#log + 1] = line end
"""


@pytest.fixture
def run(tmp_path, monkeypatch):
    log = tmp_path / "log.tsv"
    monkeypatch.setenv("ID_LOG", str(log))
    monkeypatch.setenv("ID_WATCH", "r:0xC6:2,w:0xC2:2")
    monkeypatch.setenv("ID_WATCH_FROM", "2")
    monkeypatch.setenv("LAST_FRAME", "6")

    def start(debugger=True):
        runtime = lupa.LuaRuntime()
        runtime.execute(FAKE)
        if not debugger:
            runtime.execute("manager.machine.debugger = nil")
        runtime.execute(LUA.read_text(encoding="utf-8"))
        return runtime.globals().fake

    def lines(prefix=""):
        return [line for line in log.read_text().splitlines() if line.split("\t")[1:2] == [prefix] or not prefix]

    start.lines = lines
    return start


def test_watchpoints_are_armed_on_every_object_at_the_chosen_frame(run):
    fake = run()
    fake.frame()
    fake.frame()
    assert len(fake.wps) == 0
    fake.frame()                                   # frame 2
    armed = [(fake.wps[k].kind, fake.wps[k].addr, fake.wps[k].len) for k in range(1, len(fake.wps) + 1)]
    assert armed == [("r", 0x10A1C6, 2), ("w", 0x10A1C2, 2), ("r", 0x10A446, 2), ("w", 0x10A442, 2)]
    first = fake.wps[1]
    assert first.program and first.cond == "1"
    assert "printf" in first.act and first.act.rstrip().endswith("go")


def test_each_hit_the_console_reports_becomes_a_watch_line(run):
    fake = run()
    for _ in range(3):
        fake.frame()
    fake.say("ID_WP 1 r 10A1C6 26FF0 1C")
    fake.say("")
    fake.say("some other debugger text")
    fake.say("ID_WP 2 w 10A442 25C80 27")
    fake.frame()                                   # frame 3
    assert run.lines("watch") == ["3\twatch\t10A100\tC6\t1C\tpc=026FF0 r",
                                  "3\twatch\t10A380\tC2\t27\tpc=025C80 w"]


def test_a_hit_is_read_once_even_when_the_console_log_wraps_and_a_gap_is_noted(run):
    fake = run()
    for _ in range(3):
        fake.frame()
    fake.say("ID_WP 1 r 10A1C6 26FF0 1C")
    fake.frame()
    # the log keeps only its newest lines: hit 1 is still there, 2 was lost, 3 is new
    fake.debugger.consolelog[1] = "ID_WP 1 r 10A1C6 26FF0 1C"
    fake.say("ID_WP 3 r 10A1C6 26FF0 1C")
    fake.frame()                                   # frame 4
    assert [line.split("\t")[0] for line in run.lines("watch")] == ["3", "4"]
    assert any(line.startswith("# lost 1 watch hit") for line in run.lines())


def test_the_summary_counts_hits_per_reader_at_the_last_frame(run):
    fake = run()
    for _ in range(3):
        fake.frame()
    fake.say("ID_WP 1 r 10A1C6 26FF0 1C")
    fake.say("ID_WP 2 r 10A1C6 26FF0 1C")
    fake.frame()
    fake.say("ID_WP 3 r 10A446 2BAB6 2")
    for _ in range(3):
        fake.frame()                               # frames 4 to 6; 6 is the last
    assert fake.exited
    assert run.lines("watcher") == ["6\twatcher\t10A100\tC6\tr\tpc=026FF0 n=2 first=3",
                                    "6\twatcher\t10A380\tC6\tr\tpc=02BAB6 n=1 first=4"]


def test_without_the_debugger_the_watch_is_skipped_with_a_note(run):
    fake = run(debugger=False)
    for _ in range(3):
        fake.frame()
    assert len(fake.wps) == 0
    assert any("-debug -debugger none" in line for line in run.lines() if line.startswith("#"))
