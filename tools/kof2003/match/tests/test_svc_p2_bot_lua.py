"""Runs svc_p2_bot.lua against a fake MAME (needs the lupa package; skipped without it)."""
from pathlib import Path

import pytest

lupa = pytest.importorskip("lupa.lua54")

LUA = Path(__file__).resolve().parents[1] / "svc_p2_bot.lua"

FAKE = r"""
fake = {held = {}, popups = {}, mem = {}, sets = {}}
local function field(name)
    local f = {name = name, value = nil}
    function f:set_value(v) self.value = v fake.sets[#fake.sets + 1] = name .. '=' .. v end
    function f:clear_value() self.value = nil fake.sets[#fake.sets + 1] = name .. '=clear' end
    return f
end
local joy2 = {fields = {}}
for _, n in ipairs({'P2 Up', 'P2 Down', 'P2 Left', 'P2 Right', 'P2 A', 'P2 B', 'P2 C', 'P2 D'}) do
    joy2.fields[n] = field(n)
end
fake.joy2 = joy2.fields
local prog = {}
fake.writes = {}
function prog:read_u16(a) return fake.mem[a] or 0 end
function prog:read_u32(a) return fake.mem[a] or 0 end
function prog:write_u16(a, v) fake.mem[a] = v fake.writes[#fake.writes + 1] = string.format('%X=%X', a, v) end
manager = {machine = {
    devices = {[':maincpu'] = {spaces = {program = prog}}},
    ioport = {ports = {[':edge:joy:JOY2'] = joy2}},
    input = {code_from_token = function(self, token) return token end,
             code_pressed = function(self, code) return fake.held[code] == true end},
    popmessage = function(self, text) fake.popups[#fake.popups + 1] = text end}}
emu = {register_frame_done = function(cb, name) fake.frame_cb = cb end}
function fake.frame() fake.frame_cb() end
"""


@pytest.fixture
def bot(tmp_path, monkeypatch):
    log = tmp_path / "bot.tsv"
    monkeypatch.setenv("P2_LOG", str(log))

    def start(mode=None, replay=None):
        if mode:
            monkeypatch.setenv("P2_MODE", mode)
        if replay is not None:
            path = tmp_path / "recorded.tsv"
            path.write_text(replay)
            monkeypatch.setenv("P2_REPLAY", str(path))
        runtime = lupa.LuaRuntime()
        runtime.execute(FAKE)
        runtime.execute(LUA.read_text(encoding="utf-8"))
        return runtime.globals().fake

    start.log = lambda: log.read_text().splitlines()
    return start


def press(fake, key):
    fake.held[key] = True
    fake.frame()
    fake.held[key] = False


def test_the_jump_key_keeps_p2_holding_up_until_p2_is_handed_back(bot):
    fake = bot()
    fake.frame()
    assert fake.joy2["P2 Up"].value is None
    press(fake, "KEYCODE_L")
    fake.frame()
    assert fake.joy2["P2 Up"].value == 1
    assert list(fake.popups.values())[-1] == "P2: pulando"
    press(fake, "KEYCODE_J")
    assert fake.joy2["P2 Up"].value is None
    assert list(fake.popups.values())[-1] == "P2: manual"


def test_holding_a_mode_key_switches_once(bot):
    fake = bot()
    fake.held["KEYCODE_I"] = True
    for _ in range(5):
        fake.frame()
    assert len(fake.popups) == 1 and fake.joy2["P2 Down"].value == 1


def test_block_holds_the_direction_away_from_p1(bot):
    fake = bot()
    fake.mem[0x10A118], fake.mem[0x10A398] = 100, 200      # P1 at x 100, P2 at x 200: back is right
    press(fake, "KEYCODE_O")
    assert fake.joy2["P2 Right"].value == 1 and fake.joy2["P2 Left"].value is None
    fake.mem[0x10A118], fake.mem[0x10A398] = 300, 200      # sides swapped: back is left
    fake.frame()
    assert fake.joy2["P2 Left"].value == 1 and fake.joy2["P2 Right"].value is None


def test_stand_releases_everything_the_helper_held(bot):
    fake = bot()
    press(fake, "KEYCODE_L")
    press(fake, "KEYCODE_K")
    assert fake.joy2["P2 Up"].value is None
    assert list(fake.popups.values())[-1] == "P2: parado"


def test_each_change_of_mode_is_logged_with_its_frame(bot):
    fake = bot()
    fake.frame()                                    # frame 0
    press(fake, "KEYCODE_L")                        # frame 1
    fake.frame()
    press(fake, "KEYCODE_J")                        # frame 3
    assert bot.log() == ["# frame\tmode", "1\tjump", "3\tmanual"]


def test_a_starting_mode_can_be_set_for_runs_without_a_keyboard(bot):
    fake = bot(mode="jump")
    fake.frame()
    assert fake.joy2["P2 Up"].value == 1
    assert bot.log()[1] == "0\tjump"


def writes(fake):
    return list(fake.writes.values())


def test_super_keeps_p1_gauge_full_every_frame_until_switched_off(bot):
    fake = bot()
    press(fake, "KEYCODE_U")
    fake.frame()
    assert writes(fake) == ["10A1E8=6300", "10A1E8=6300"]
    assert list(fake.popups.values())[-1] == "P1: super infinito ligado"
    press(fake, "KEYCODE_U")
    fake.frame()
    assert len(writes(fake)) == 2
    assert bot.log()[1:] == ["0\tsuper+", "2\tsuper-"]


def test_exceed_holds_p1_at_half_health_with_the_exceed_unused(bot):
    fake = bot()
    fake.mem[0x10A1A6] = 0x10CE60                       # P1's data block
    press(fake, "KEYCODE_Y")
    assert writes(fake) == ["10A238=70", "10D01A=258"]
    assert bot.log()[1:] == ["0\texceed+"]


def test_a_replay_redoes_the_p1_writes_at_the_recorded_frames_and_leaves_inputs_alone(bot):
    fake = bot(replay="# frame\tmode\n1\tjump\n2\tsuper+\n4\tsuper-\n")
    fake.held["KEYCODE_U"] = True                       # keys do nothing in a replay
    fake.held["KEYCODE_L"] = True
    for _ in range(6):
        fake.frame()
    assert writes(fake) == ["10A1E8=6300", "10A1E8=6300"]   # frames 2 and 3
    assert fake.joy2["P2 Up"].value is None and len(fake.popups) == 0
