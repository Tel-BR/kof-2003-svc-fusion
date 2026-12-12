-- Record objects with a fighter owner independently of their handler or animation.
-- Load after replay.lua/svc_capture.lua so the frame numbers use the same offset.

local mem = manager.machine.devices[":maincpu"].spaces.program
local log = assert(io.open(assert(os.getenv("PROJECTILE_LOG")), "w"))
local offset = tonumber(os.getenv("REPLAY_OFFSET") or "1")
local first_frame = tonumber(os.getenv("CAPTURE_FIRST") or "0")
local owners = {[0x10A100] = "P1", [0x10A380] = "P2"}
local slots = {}
for base = 0x100200, 0x100F00, 0x100 do
    slots[#slots + 1] = base
end
for index = 0, 15 do
    slots[#slots + 1] = 0x101000 + index * 0x280
end

local function signed_byte(address)
    local value = mem:read_u8(address)
    return value >= 128 and value - 256 or value
end

local function boxes(base)
    local result = {}
    local scale_x = mem:read_u8(base + 0x31) == 1 and -2 or 2
    local mask = mem:read_u8(base + 0x261)
    for index = 0, 3 do
        if mask & (1 << index) ~= 0 then
            local address = base + 0x262 + index * 6
            result[#result + 1] = string.format("%d,%d,%d,%d,%d",
                mem:read_u8(address), signed_byte(address + 1) * scale_x, signed_byte(address + 2) * 2,
                mem:read_u8(address + 3), mem:read_u8(address + 4))
        end
    end
    return table.concat(result, ";")
end

log:write("frame\towner\taddress\tanimation\tx\ty\tboxes\n")
local frames = 0
emu.register_frame_done(function()
    local frame = frames + offset
    frames = frames + 1
    if frame < first_frame then return end
    local recorded = false
    for _, base in ipairs(slots) do
        local handler = mem:read_u32(base) & 0xFFFFFF
        local owner = owners[mem:read_u32(base + 0x84) & 0xFFFFFF]
        -- A completed animation can leave the handler and owner in the slot.
        local finished = mem:read_u8(base + 0x7C) & 0x80 ~= 0
        if owner and not finished and handler >= 0x1000 and handler < 0x200000 then
            log:write(string.format("%d\t%s\t%06X\t%03X\t%d\t%d\t%s\n", frame, owner, base,
                mem:read_u16(base + 0x72), mem:read_i16(base + 0x18), mem:read_i16(base + 0x20), boxes(base)))
            recorded = true
        end
    end
    if not recorded then
        log:write(string.format("%d\t\t\t\t\t\t\n", frame))
    end
    log:flush()
end, "capture_owned_objects")
