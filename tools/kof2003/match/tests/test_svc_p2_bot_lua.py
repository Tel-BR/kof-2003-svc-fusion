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
function prog:read_u32(a) if a % 4 ~= 0 then return 0 end return fake.mem[a] or 0 end  -- like MAME on a 16-bit bus
function prog:write_u16(a, v) fake.mem[a] = v fake.writes[#fake.writes + 1] = string.format('%X=%X', a, v) end
function prog:write_u8(a, v) fake.mem[a] = v fake.writes[#fake.writes + 1] = string.format('%X=%X', a, v) end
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

    def start(mode=None, replay=None, steps=None):
        if steps is not None:
            path = tmp_path / "steps.tsv"
            path.write_text(steps, encoding="utf-8")
            monkeypatch.setenv("P2_STEPS", str(path))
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
    assert list(fake.popups.values())[-1] == "P1: super infinito: ligado"
    press(fake, "KEYCODE_U")
    fake.frame()
    assert len(writes(fake)) == 2
    assert bot.log()[1:] == ["0\tsuper+", "2\tsuper-"]


def test_exceed_holds_p1_at_half_health_with_the_exceed_unused(bot):
    fake = bot()
    fake.mem[0x10A2A6], fake.mem[0x10A2A8] = 0x0010, 0xCE60                       # P1's data block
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


STEPS = "# id\tlabel\tsetup\nintro\tLet the intro play\tp2=manual\nair\tAir throw\tp2=jump,p1=super\nend\tWin\tp1=none\n"


def test_num_0_walks_the_steps_and_each_step_sets_p2_and_p1_up(bot):
    fake = bot(steps=STEPS)
    press(fake, "KEYCODE_0PAD")
    assert list(fake.popups.values())[-1] == "[1/3] Let the intro play\nDepois: Air throw"
    fake.frame()                                         # key released
    press(fake, "KEYCODE_0PAD")
    assert list(fake.popups.values())[-1] == "[2/3] Air throw\nDepois: Win"
    assert fake.joy2["P2 Up"].value == 1 and writes(fake) == ["10A1E8=6300"]
    press(fake, "KEYCODE_DELPAD")                        # back to step 1: its setup again
    assert fake.joy2["P2 Up"].value is None
    press(fake, "KEYCODE_0PAD")
    fake.frame()
    press(fake, "KEYCODE_0PAD")                          # step 3 turns the switches off
    n = len(writes(fake))
    fake.frame()
    assert len(writes(fake)) == n
    assert list(fake.popups.values())[-1] == "[3/3] Win\nDepois: fim da lista"
    assert "step:air" in [line.split("\t")[1] for line in bot.log()]


def test_the_current_step_is_shown_again_every_few_seconds(bot):
    fake = bot(steps=STEPS)
    press(fake, "KEYCODE_0PAD")
    shown = len(fake.popups)
    for _ in range(300):
        fake.frame()
    assert len(fake.popups) > shown and list(fake.popups.values())[-1] == "[1/3] Let the intro play\nDepois: Air throw"


def test_poke_taps_a_light_punch_now_and_then(bot):
    fake = bot()
    press(fake, "KEYCODE_H")
    pressed = []
    for _ in range(64):
        fake.frame()
        pressed.append(fake.joy2["P2 A"].value == 1)
    assert 2 <= sum(pressed) <= 16 and not all(pressed)


def test_p2life_keeps_p2_health_full_once_a_fight_is_on(bot):
    fake = bot(steps="lots\tMany moves\tp2=stand,on=super+p2life\n")
    press(fake, "KEYCODE_0PAD")
    assert "10A4B8=E0" not in writes(fake)               # no fight yet: P1's data block is not set
    fake.mem[0x10A2A6], fake.mem[0x10A2A8] = 0x0010, 0xCE60
    fake.frame()
    assert "10A4B8=E0" in writes(fake) and "10A1E8=6300" in writes(fake)
    assert [line.split("\t")[1] for line in bot.log()][1:] == ["step:lots", "stand", "super+", "p2life+"]


def test_starting_switches_are_turned_on_once_and_unknown_names_are_ignored(bot, monkeypatch):
    monkeypatch.setenv("P1_SWITCHES", "super,p2life,nonsense")
    fake = bot()
    for _ in range(3):
        fake.frame()
    assert [line.split("\t")[1] for line in bot.log()][1:] == ["super+", "p2life+"]


def test_the_clock_switch_holds_the_round_timer_at_60_during_a_fight(bot):
    fake = bot()
    press(fake, "KEYCODE_R")
    assert writes(fake) == []                            # no fight yet
    fake.mem[0x10A2A6], fake.mem[0x10A2A8] = 0x0010, 0xCE60
    fake.frame()
    assert writes(fake) == ["10AC14=60"]                 # BCD 60
    assert list(fake.popups.values())[-1] == "Tempo infinito: ligado"


def test_p2weak_only_lowers_p2_health_so_a_knockout_runs_its_course(bot):
    fake = bot()
    fake.mem[0x10A2A6], fake.mem[0x10A2A8] = 0x0010, 0xCE60
    fake.mem[0x10A4B8] = 0xE0
    press(fake, "KEYCODE_G")
    assert fake.mem[0x10A4B8] == 8
    fake.mem[0x10A4B8] = 0                               # knocked out: left alone
    fake.frame()
    assert fake.mem[0x10A4B8] == 0
    assert list(fake.popups.values())[-1] == "P2: frágil (um golpe derruba): ligado"
