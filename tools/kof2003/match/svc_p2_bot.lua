-- P2 helper for SVC Chaos recordings: keeps player 2 doing one predictable thing while the owner
-- plays player 1, so a capture does not depend on what the computer opponent chooses.
-- Mode keys (letters no Neo Geo control uses):
--   J  manual    P2 is yours again (arrows and Num / * 8 9, start on 2, as manual-p1p2.cfg maps them)
--   K  stand     the helper holds nothing: P2 stands still (do not touch P2's keys)
--   L  jump      holds Up: P2 keeps jumping straight up (to test air throws)
--   I  crouch    holds Down
--   O  block     holds back, away from P1, worked out every frame from the two x positions
--   H  poke      taps A (light punch) for 4 frames every 32, something to Guard Cancel
-- P1 switches (they write game memory, so MAME's -record does not keep them; see P2_REPLAY):
--   U  super   keeps P1's power gauge (+$E8) full, $6300 (three levels of $2100)
--   Y  exceed  keeps P1's health (+$138, full $E0) at half, $70, and the Exceed unused (data block
--              +$1BA = $258), the two conditions of $01CBA0; P1 cannot be knocked out meanwhile
--   T  p2life  keeps P2's health full ($E0), so a long list of moves does not end the round
--   G  p2weak  caps P2's health at 8 (only lowers it, so a knockout runs its course): one hit wins a round
--   R  clock   keeps the round timer ($10AC14, BCD, HUD copy at $101032) at 60, so time never runs out
-- Steps (P2_STEPS): Num 0 goes to the next step of a capture list and Num . back; the step shows at
-- the bottom of the screen and again every few seconds, and entering it sets P2's mode and P1's
-- switches as the step says, so each action is recorded the same way every time.
-- The mode shows as a popup and every change is written with its frame, so the recording can be
-- cut by mode later. P2's held inputs are recorded by MAME's -record like key presses.
--
-- Environment:
--   P2_LOG     TSV of "frame<TAB>event" (optional; keep it under private/): a P2 mode, or super+,
--              super-, exceed+, exceed-
--   P2_MODE    mode to start in (default manual), for runs without a keyboard
--   P1_SWITCHES P1 switches to start with, comma separated (super, exceed), likewise
--   P2_STEPS   capture list, one "<id><TAB><label><TAB><setup>" per line, setup like
--              p2=jump,on=super+exceed+p2life: on= lists the switches to have on (on=none turns all
--              off; p1= means the same); a missing part is left as it is
--   P2_REPLAY  a recording's P2_LOG: replays its P1 switches at the same frames, so a playback of the
--              recording does what the recording did; keys and P2 inputs are left to the playback
local machine = manager.machine
local joy2 = machine.ioport.ports[':edge:joy:JOY2'].fields
local input = machine.input
local mem = machine.devices[':maincpu'].spaces.program

local P1_X, P2_X = 0x10A118, 0x10A398   -- x position word (+$18) of the two fighter objects
local P1_GAUGE, GAUGE_FULL = 0x10A1E8, 0x6300
local P1_HEALTH, HEALTH_HALF = 0x10A238, 0x70
local P1_BLOCK, EXCEED_OFFSET, EXCEED_UNUSED = 0x10A2A6, 0x1BA, 0x258   -- +$1A6: the data block
local P2_HEALTH, HEALTH_FULL, HEALTH_WEAK = 0x10A4B8, 0xE0, 8
local ROUND_TIMER, TIMER_FULL = 0x10AC14, 0x60
local KEYS = {KEYCODE_J = 'manual', KEYCODE_K = 'stand', KEYCODE_L = 'jump', KEYCODE_I = 'crouch',
              KEYCODE_O = 'block', KEYCODE_H = 'poke'}
local LABELS = {manual = 'manual', stand = 'parado', jump = 'pulando', crouch = 'agachado',
                block = 'defendendo', poke = 'soco fraco de vez em quando'}
local STEP_EVERY = 240     -- frames between reminders of the current step

local function wanted(mode, frame)
    if mode == 'poke' then return frame % 32 < 4 and {['P2 A'] = true} or {} end
    if mode == 'jump' then return {['P2 Up'] = true} end
    if mode == 'crouch' then return {['P2 Down'] = true} end
    if mode == 'block' then
        local back = mem:read_u16(P2_X) > mem:read_u16(P1_X) and 'P2 Right' or 'P2 Left'
        return {[back] = true}
    end
    return {}
end

local SWITCHES = {KEYCODE_U = 'super', KEYCODE_Y = 'exceed', KEYCODE_T = 'p2life', KEYCODE_R = 'clock',
                  KEYCODE_G = 'p2weak'}
local SWITCH_LABELS = {super = 'P1: super infinito', exceed = 'P1: Exceed liberado', p2life = 'P2: vida cheia',
                       clock = 'Tempo infinito', p2weak = 'P2: frágil (um golpe derruba)'}
local SWITCH_NAMES = {'super', 'exceed', 'p2life', 'clock', 'p2weak'}

local codes = {}
for token, mode in pairs(KEYS) do codes[#codes + 1] = {code = input:code_from_token(token), mode = mode} end
for token, name in pairs(SWITCHES) do codes[#codes + 1] = {code = input:code_from_token(token), switch = name} end

local steps = {}
if os.getenv('P2_STEPS') then
    for line in io.lines(os.getenv('P2_STEPS')) do
        local id, label, setup = line:match('^([^#\t][^\t]*)\t([^\t]+)\t?(.*)$')
        if id then steps[#steps + 1] = {id = id, label = label, setup = setup} end
    end
end
local code_next, code_back = input:code_from_token('KEYCODE_0PAD'), input:code_from_token('KEYCODE_DELPAD')

local replay = {}
local replaying = os.getenv('P2_REPLAY')
if replaying then
    for line in io.lines(replaying) do
        local at, event = line:match('^(%d+)\t(%S+)$')
        if at and event:match('^%w+[+-]$') then
            replay[tonumber(at)] = replay[tonumber(at)] or {}
            table.insert(replay[tonumber(at)], event)
        end
    end
end

local log = not replaying and os.getenv('P2_LOG') and assert(io.open(os.getenv('P2_LOG'), 'w'))
if log then log:write('# frame\tmode\n') log:flush() end

local mode, pending = 'manual', os.getenv('P2_MODE')
local starting = os.getenv('P1_SWITCHES') or ''
local frame, held, was_down, on = 0, {}, {}, {}

local function note(event)
    if log then log:write(string.format('%d\t%s\n', frame, event)) log:flush() end
end

local function switch(to)
    mode = to
    machine:popmessage('P2: ' .. LABELS[to])
    note(to)
end

local function toggle(name, value)
    on[name] = value
    if not replaying then
        machine:popmessage(SWITCH_LABELS[name] .. (value and ': ligado' or ': desligado'))
    end
    note(name .. (value and '+' or '-'))
end

local step = 0

local function show_step()
    local s = steps[step]
    if not s then return end
    local after = steps[step + 1]
    machine:popmessage(string.format('[%d/%d] %s\nDepois: %s', step, #steps, s.label,
        after and after.label or 'fim da lista'))
end

local function enter(target)
    if target < 1 or target > #steps then return end
    step = target
    local s = steps[step]
    note('step:' .. s.id)
    for key, value in s.setup:gmatch('(%w+)=([^,]*)') do
        if key == 'p2' and LABELS[value] and value ~= mode then switch(value) end
        if key == 'p1' or key == 'on' then
            local want = {}
            for name in value:gmatch('%w+') do want[name] = true end
            for _, name in ipairs(SWITCH_NAMES) do
                if (want[name] or false) ~= (on[name] or false) then toggle(name, want[name] or false) end
            end
        end
    end
    show_step()
end

local function read_long(address)       -- two words: MAME reads a long at an address that is not a
    return (mem:read_u16(address) << 16) | mem:read_u16(address + 2)   -- multiple of 4 as zero
end

local function refill()
    if on.super then mem:write_u16(P1_GAUGE, GAUGE_FULL) end
    if on.exceed then
        local block = read_long(P1_BLOCK)
        if block >= 0x100000 and block < 0x110000 then      -- only once a fight has set the block up
            mem:write_u16(P1_HEALTH, HEALTH_HALF)
            mem:write_u16(block + EXCEED_OFFSET, EXCEED_UNUSED)
        end
    end
    if on.p2life or on.clock or on.p2weak then
        local block = read_long(P1_BLOCK)
        if block >= 0x100000 and block < 0x110000 then
            if on.p2life then mem:write_u16(P2_HEALTH, HEALTH_FULL) end
            if on.clock then mem:write_u8(ROUND_TIMER, TIMER_FULL) end
            if on.p2weak and mem:read_u16(P2_HEALTH) > HEALTH_WEAK then mem:write_u16(P2_HEALTH, HEALTH_WEAK) end
        end
    end
end

emu.register_frame_done(function()
    if replaying then
        for _, event in ipairs(replay[frame] or {}) do toggle(event:sub(1, -2), event:sub(-1) == '+') end
        refill()
        frame = frame + 1
        return
    end
    if pending then switch(pending) pending = nil end
    local names = starting
    starting = ''
    for name in names:gmatch('%w+') do
        if SWITCH_LABELS[name] then toggle(name, true) end
    end
    for _, key in ipairs(codes) do
        local id = key.mode or key.switch
        local down = input:code_pressed(key.code)
        if down and not was_down[id] then
            if key.switch then toggle(key.switch, not on[key.switch])
            elseif key.mode ~= mode then switch(key.mode) end
        end
        was_down[id] = down
    end
    if #steps > 0 then
        local nxt, back = input:code_pressed(code_next), input:code_pressed(code_back)
        if nxt and not was_down.next then enter(step + 1) end
        if back and not was_down.back then enter(step - 1) end
        was_down.next, was_down.back = nxt, back
        if step > 0 and frame % STEP_EVERY == 0 then show_step() end
    end
    refill()
    local now = wanted(mode, frame)
    for name in pairs(held) do
        if not now[name] then joy2[name]:clear_value() end
    end
    for name in pairs(now) do joy2[name]:set_value(1) end
    held = now
    frame = frame + 1
end, 'svc_p2_bot')
