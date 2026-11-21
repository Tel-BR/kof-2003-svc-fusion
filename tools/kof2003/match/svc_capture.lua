-- Captures per-frame fighter physics, hitboxes, hurtboxes, pushboxes,
-- and child objects from SVC Chaos in MAME.
--
-- Consolidates community RAM mappings (peon2/fbneo-training-mode) into a unified
-- structured format (JSON Lines). Output is written line by line to CAPTURE_LOG.
--
-- Environment:
--   CAPTURE_LOG     Path to output JSONL file (required). Keep under private/.
--   CAPTURE_FIRST   First frame to log (default 0).
--   CAPTURE_EVERY   Log every Nth frame (default 1).
--   LAST_FRAME      Stop MAME after this frame (optional).
--   REPLAY_OFFSET   Frame number offset added to done count (default 1 for SVC).
--   REPLAY_LUA      Path to replay.lua if running scripted input (optional).
--   P2_REPLAY       Path to bot.tsv if replaying bot switches (optional).
--   P2_HELPER_LUA   Path to svc_p2_bot.lua if P2_REPLAY is set (optional).

if os.getenv('P2_REPLAY') and os.getenv('P2_HELPER_LUA') then
    dofile(assert(os.getenv('P2_HELPER_LUA')))
end
if os.getenv('REPLAY_LUA') then
    dofile(assert(os.getenv('REPLAY_LUA')))
end

local machine = manager.machine
local mem = machine.devices[':maincpu'].spaces.program

local log_path = assert(os.getenv('CAPTURE_LOG'), 'CAPTURE_LOG environment variable is required')
local log = assert(io.open(log_path, 'w'))

local first_frame = tonumber(os.getenv('CAPTURE_FIRST') or '0')
local step_every = tonumber(os.getenv('CAPTURE_EVERY') or '1')
local last_frame = tonumber(os.getenv('LAST_FRAME'))
local offset = tonumber(os.getenv('REPLAY_OFFSET') or '1')

local P1_BASE = 0x10A100
local P2_BASE = 0x10A380
local CHILD_BASE = 0x101000
local CHILD_STRIDE = 0x280
local CHILD_COUNT = 16

-- Box ID to classification mapping derived from peon2/fbneo-training-mode
-- Box kinds: "hurt" (vulnerability), "attack" (hitbox), "guard" (block), "proj" (projectile)
local BOX_KINDS = {}
for i = 0, 8 do BOX_KINDS[i] = "hurt" end
BOX_KINDS[9] = "guard"
BOX_KINDS[10] = "guard"
for i = 11, 21 do BOX_KINDS[i] = "attack" end
BOX_KINDS[22] = "hurt"
for i = 23, 54 do BOX_KINDS[i] = "attack" end
BOX_KINDS[55] = "guard"
BOX_KINDS[56] = "guard"
for i = 57, 63 do BOX_KINDS[i] = "proj" end

local function read_i8(m, addr)
    local v = m:read_u8(addr)
    return v >= 128 and v - 256 or v
end

local function read_i16(m, addr)
    local v = m:read_u16(addr)
    return v >= 32768 and v - 65536 or v
end

local band = (function()
    if _VERSION >= "Lua 5.3" then
        return function(a, b) return a & b end
    elseif bit32 and bit32.band then
        return bit32.band
    elseif bit and bit.band then
        return bit.band
    else
        return function(a, b)
            local res = 0
            local p = 1
            while a > 0 and b > 0 do
                if (a % 2 == 1) and (b % 2 == 1) then res = res + p end
                a = math.floor(a / 2)
                b = math.floor(b / 2)
                p = p * 2
            end
            return res
        end
    end
end)()

local function read_boxes(base, flipx, mask)
    local boxes = {_is_array = true}
    local powers = {1, 2, 4, 8}
    for slot = 0, 3 do
        if band(mask, powers[slot + 1]) ~= 0 then
            local adr = base + 0x262 + slot * 6
            local id = mem:read_u8(adr)
            local raw_x = read_i8(mem, adr + 1)
            local raw_y = read_i8(mem, adr + 2)
            local rel_x = (flipx == 1) and (raw_x * -2) or (raw_x * 2)
            local rel_y = raw_y * 2
            local half_w = mem:read_u8(adr + 3)
            local half_h = mem:read_u8(adr + 4)
            local kind = BOX_KINDS[id] or "unknown"
            boxes[#boxes + 1] = {
                slot = slot,
                id = id,
                kind = kind,
                x = rel_x,
                y = rel_y,
                w = half_w,
                h = half_h
            }
        end
    end
    return boxes
end

local function read_pushbox(base)
    local padr = base + 0x27A
    return {
        x = read_i8(mem, padr + 1),
        y = read_i8(mem, padr + 2),
        w = mem:read_u8(padr + 3),
        h = mem:read_u8(padr + 4)
    }
end

local function read_fighter(base, is_p1)
    local flipx = mem:read_u8(base + 0x31)
    local mask = mem:read_u8(base + 0x261)
    local hitstun_byte = is_p1 and mem:read_u8(0x10A2B0) or mem:read_u8(0x10A530)
    return {
        x = read_i16(mem, base + 0x18),
        y = read_i16(mem, base + 0x20),
        flip = flipx,
        anim = string.format("%08X", mem:read_u32(base + 0x28)),
        hp = mem:read_u8(base + 0x139),
        meter = mem:read_u16(base + 0xE8),
        stun = mem:read_u16(base + 0x13E),
        guard = mem:read_u16(base + 0x146),
        hitstun = (hitstun_byte ~= 0) and 1 or 0,
        mask = mask,
        boxes = read_boxes(base, flipx, mask),
        push = read_pushbox(base)
    }
end

local function read_children()
    local list = {_is_array = true}
    for i = 0, CHILD_COUNT - 1 do
        local cbase = CHILD_BASE + i * CHILD_STRIDE
        local anim_val = mem:read_u32(cbase + 0x28)
        local mask_val = mem:read_u8(cbase + 0x261)
        if anim_val ~= 0 or mask_val ~= 0 then
            local flipx = mem:read_u8(cbase + 0x31)
            list[#list + 1] = {
                slot = i,
                x = read_i16(mem, cbase + 0x18),
                y = read_i16(mem, cbase + 0x20),
                flip = flipx,
                anim = string.format("%08X", anim_val),
                mask = mask_val,
                boxes = read_boxes(cbase, flipx, mask_val)
            }
        end
    end
    return list
end

local function json_encode(val)
    local t = type(val)
    if t == "number" then
        return tostring(val)
    elseif t == "string" then
        return string.format("%q", val)
    elseif t == "boolean" then
        return val and "true" or "false"
    elseif t == "table" then
        local is_array = (#val > 0) or (val._is_array == true)
        local parts = {}
        if is_array then
            for i = 1, #val do
                parts[#parts + 1] = json_encode(val[i])
            end
            return "[" .. table.concat(parts, ",") .. "]"
        else
            for k, v in pairs(val) do
                if k ~= "_is_array" then
                    parts[#parts + 1] = string.format("%q:%s", tostring(k), json_encode(v))
                end
            end
            return "{" .. table.concat(parts, ",") .. "}"
        end
    end
    return "null"
end

local done = 0

emu.register_frame_done(function()
    local frame = done + offset
    done = done + 1

    if frame >= first_frame and ((frame - first_frame) % step_every == 0) then
        local camx = read_i16(mem, 0x10B4CE) + 8
        local camy = read_i16(mem, 0x10B4D6)
        local draw_gate = mem:read_u8(0x10B4B7)

        local record = {
            frame = frame,
            cam = { x = camx, y = camy, gate = draw_gate },
            p1 = read_fighter(P1_BASE, true),
            p2 = read_fighter(P2_BASE, false),
            children = read_children()
        }
        log:write(json_encode(record) .. "\n")
        log:flush()
    end

    if last_frame and frame >= last_frame then
        log:flush()
        log:close()
        machine:exit()
    end
end, "svc_capture")
