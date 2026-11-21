-- Listens to SVC Chaos while a recording plays back, for wayfinder ticket 28:
-- which data does the game look up by a fighter's ID, and who reads it.
-- Passive: memory taps, debugger watchpoints and the frame callback only; it never writes game memory.
--
-- What works (2026-11-20, MAME 0.289). The dumps work and are how the fighter object's ID field
-- was found. The taps do NOT see the game reading work RAM: over a whole recorded match the only
-- hits on the object were the BIOS memory test at boot. Debugger watchpoints DO see it: run MAME
-- with -debug -debugger none and set ID_WATCH; each watchpoint prints a line to the debugger's
-- console, which this script reads back every frame from manager.machine.debugger.consolelog
-- (the first attempt had no way to read that console, hence the old note that they did not work).
--
-- Environment:
--   ID_LOG          output TSV (required). Keep it under private/: it carries game data.
--   ID_OBJECTS      fighter object bases, comma separated (default SVC's P1 and P2).
--   ID_SPAN         bytes of each object to dump (default 0x300, one object stride).
--   ID_DUMP_FRAMES  frames at which to dump the objects (default 1500,2000,3000,4500).
--   ID_TAP_OFFSETS  object offsets to tap reads on, comma separated (default none).
--   ID_TAP_WIDTH    bytes covered by each tap (default 2, a word).
--   ID_TAP_RAW      how many tapped reads to write one by one before only counting (default 300).
--   ID_WATCH        watchpoints on every object, comma separated KIND:OFFSET[:WIDTH], KIND r, w or
--                   rw, WIDTH in bytes (default 2); e.g. r:0xC6:2,w:0xC2:2. Needs -debug -debugger none.
--   ID_WATCH_FROM   frame at which to arm them (default 1); arming late keeps boot out of the log.
--   LAST_FRAME      stop MAME at this frame, as in playback_shots.lua.
--
-- Output: tab separated, one line per event. Lines starting with # are notes.
--   frame  kind  base  offset  value  extra
-- kind  dump    the object's bytes at that frame; value is hex, offset is the dump's start
--       read    one tapped read, up to ID_TAP_RAW of them; extra carries the reader's PC and
--               the stacked return addresses
--       reader  one line per distinct reader at the end: how often it read that offset and
--               the frame it first did
--       watch   one watchpoint hit: value is the data read or written, extra the PC MAME reports
--               (inside the instruction, e.g. $026FF2 for the read at $026FF0) and the kind
--       watcher one line per object, offset, kind and PC at the end: n hits, the first frame
-- A recording made with svc_p2_bot.lua's P1 switches gets them back here (mame_run.py --helper).
if os.getenv('P2_REPLAY') then dofile(assert(os.getenv('P2_HELPER_LUA'))) end
local machine = manager.machine
local main = machine.devices[':maincpu']
local mem = main.spaces.program

local function list(name, default)
    local out = {}
    for item in (os.getenv(name) or default):gmatch('[^,%s]+') do out[#out + 1] = tonumber(item) end
    return out
end

local function num(name, default) return tonumber(os.getenv(name) or default) end

local OBJECTS = list('ID_OBJECTS', '0x10A100,0x10A380')
local SPAN = num('ID_SPAN', '0x300')
local TAP_WIDTH = num('ID_TAP_WIDTH', '2')
local DUMPS = {}
for _, f in ipairs(list('ID_DUMP_FRAMES', '1500,2000,3000,4500')) do DUMPS[f] = true end
local TAPS = list('ID_TAP_OFFSETS', '')
local RAW = num('ID_TAP_RAW', '300')
local last = num('LAST_FRAME', nil)

local out = assert(io.open(assert(os.getenv('ID_LOG'), 'ID_LOG is not set'), 'w'))
local frame = 0
local taps = {}

local function state(dev, key)
    return dev.state[key] and dev.state[key].value or 0
end

local function stack_word(at)
    local sp = state(main, 'A7')
    if sp == 0 then sp = state(main, 'SP') end
    if sp == 0 then return 0 end
    return mem:read_u32(sp + at)
end

local function emit(kind, base, offset, value, extra)
    out:write(string.format('%d\t%s\t%06X\t%X\t%s\t%s\n', frame, kind, base, offset, value,
        extra or '-'))
end

out:write('# frame\tkind\tbase\toffset\tvalue\textra\n')
out:write(string.format('# objects %d span %X taps %d\n', #OBJECTS, SPAN, #TAPS))

-- Every tapped read is counted per reader; only the first ID_TAP_RAW are written one by one,
-- so a field the engine reads every frame cannot flood the log.
local readers, raw_left = {}, RAW

for _, base in ipairs(OBJECTS) do
    for _, off in ipairs(TAPS) do
        local from = base + off
        taps[#taps + 1] = mem:install_read_tap(from, from + TAP_WIDTH - 1, 'id_read',
            function(addr, data, mask)
                local pc = state(main, 'PC')
                local offset = addr - base
                local key = string.format('%06X\t%X\t%06X', base, offset, pc)
                local seen = readers[key]
                if seen then
                    seen.n = seen.n + 1
                else
                    readers[key] = {n = 1, frame = frame, value = data & 0xffff, mask = mask,
                                    stk = string.format('%06X,%06X,%06X', stack_word(0),
                                                        stack_word(4), stack_word(8))}
                end
                if raw_left > 0 then
                    raw_left = raw_left - 1
                    emit('read', base, offset, string.format('%04X', data & 0xffff),
                        string.format('pc=%06X stk=%06X,%06X,%06X mask=%X', pc, stack_word(0),
                            stack_word(4), stack_word(8), mask))
                end
            end)
    end
end

-- Watchpoints. Each prints `ID_WP <seq> <kind> <address> <pc> <data>` and goes on; temp0 numbers
-- the hits, so a hit is read once even when the console keeps only its newest lines, and a gap
-- in the numbers (lines the console dropped before they were read) is noted.
local WATCH, WATCH_FROM = {}, num('ID_WATCH_FROM', '1')
for item in (os.getenv('ID_WATCH') or ''):gmatch('[^,%s]+') do
    local kind, offset, width = item:match('^(%a+):([^:]+):?(.*)$')
    WATCH[#WATCH + 1] = {kind = kind, offset = tonumber(offset), width = tonumber(width) or 2}
end
local debugger = machine.debugger
local watched, last_seq, lost = {}, 0, 0

local function arm()
    if #WATCH == 0 then return end
    if not debugger or not main.debug then
        out:write('# watch skipped: MAME needs -debug -debugger none for ID_WATCH\n')
        out:flush()
        return
    end
    for _, base in ipairs(OBJECTS) do
        for _, w in ipairs(WATCH) do
            main.debug:wpset(mem, w.kind, base + w.offset, w.width, '1',
                'temp0 = temp0 + 1 ; printf "ID_WP %d ' .. w.kind ..
                ' %X %X %X\\n",temp0,wpaddr,pc,wpdata ; go')
        end
    end
    out:write(string.format('# watch armed at frame %d: %d watchpoints\n', frame, #OBJECTS * #WATCH))
    out:flush()
end

local function object_of(address)
    local found = nil
    for _, base in ipairs(OBJECTS) do
        if address >= base and address < base + SPAN and (not found or base > found) then found = base end
    end
    return found
end

local function drain()
    if not debugger or #WATCH == 0 then return end
    local log = debugger.consolelog
    local fresh = {}
    for k = #log, 1, -1 do
        local seq, kind, address, pc, data = tostring(log[k]):match('^ID_WP (%d+) (%a+) (%x+) (%x+) (%x+)')
        seq = tonumber(seq)
        if seq then
            if seq <= last_seq then break end
            fresh[#fresh + 1] = {seq = seq, kind = kind, address = tonumber(address, 16),
                                 pc = tonumber(pc, 16), data = data}
        end
    end
    for k = #fresh, 1, -1 do
        local hit = fresh[k]
        if hit.seq > last_seq + 1 then
            lost = lost + hit.seq - last_seq - 1
            out:write(string.format('# lost %d watch hits the console dropped before frame %d\n',
                hit.seq - last_seq - 1, frame))
        end
        last_seq = hit.seq
        local base = object_of(hit.address) or 0
        local offset = hit.address - base
        emit('watch', base, offset, hit.data, string.format('pc=%06X %s', hit.pc, hit.kind))
        local key = string.format('%06X\t%X\t%s\t%06X', base, offset, hit.kind, hit.pc)
        local seen = watched[key]
        if seen then seen.n = seen.n + 1 else watched[key] = {n = 1, frame = frame} end
    end
    if #fresh > 0 then out:flush() end
end

local function report_watch()
    if lost > 0 then out:write(string.format('# lost %d watch hits in all\n', lost)) end
    local keys = {}
    for key in pairs(watched) do keys[#keys + 1] = key end
    table.sort(keys)
    for _, key in ipairs(keys) do
        local base, offset, kind, pc = key:match('^(%x+)\t(%x+)\t(%a+)\t(%x+)$')
        out:write(string.format('%d\twatcher\t%s\t%s\t%s\tpc=%s n=%d first=%d\n', frame, base, offset, kind,
            pc, watched[key].n, watched[key].frame))
    end
end

local function report()
    for key, seen in pairs(readers) do
        out:write(string.format('%d\treader\t%s\t%04X\tn=%d first=%d stk=%s mask=%X\n',
            frame, key, seen.value, seen.n, seen.frame, seen.stk, seen.mask))
    end
end

local function dump()
    for _, base in ipairs(OBJECTS) do
        local bytes = {}
        for i = 0, SPAN - 1 do bytes[#bytes + 1] = string.format('%02X', mem:read_u8(base + i)) end
        emit('dump', base, 0, table.concat(bytes), string.format('span=%X', SPAN))
    end
end

emu.register_frame_done(function()
    if frame == WATCH_FROM then arm() end
    drain()
    if DUMPS[frame] then dump() end
    if last and frame >= last then report() report_watch() out:flush() out:close() machine:exit() end
    frame = frame + 1
end, 'id_readers')
