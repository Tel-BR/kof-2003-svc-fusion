"""Neutral Template & Sanitized Engine Boundary for KOF 2003 Imported Fighters (Ticket 04 & 05).

Implements ADR 0004:
Builds a character-agnostic Neutral Template in free fixed ROM ($054600..$0553FF):
  - 1,024-entry RTS stub table at $053600..$0545FF (neutralizes Routine Tables 1 and 2).
  - 721-entry state table at $054600 ($0704A2[$30]):
      * $000..$06F: Universal movement, guard, tags, normals (with pre-state C motion hooks).
      * $070..$0BF: Synthetic 68k hook addresses $055200..$05529E.
      * $0C0..$2C4: Universal lifecycle/reaction handlers from base ROM.
      * $2C5..$2D0: Tail states.
  - 16-entry zeroed Bullet table at $055144 ($079672[$30]).
  - 16-entry zeroed Effect table at $055184 ($079772[$30]).
  - Clean command tables at $0551C4 ($079872[$30] & $0798F2[$30]).
  - 256 RTS opcodes ($4E75) at synthetic hook block $055200..$0553FF.
  - Step-script sanitization: clears flame/burn bits (flags[0] &= ~0x38) and strips odd commands.
"""

import hashlib
import struct
from pathlib import Path

# Fixed ROM addresses
ROUTINE_TABLE_1 = 0x02B336  # pointer table by ID
ROUTINE_TABLE_2 = 0x02B45A  # pointer table by ID
RTS_STUB_TABLE  = 0x053600  # 1024 * 4B = 4096B ($053600..$0545FF)
RTS_OPCODE_ADDR = 0x03C670  # RTS instruction in fixed ROM

STATE_TABLE_DIR = 0x0704A2  # 64 pointers by ID * 4
BULLET_DIR      = 0x079672  # 64 pointers by ID * 4
EFFECT_DIR      = 0x079772  # 64 pointers by ID * 4
CMD_SPECIAL_DIR = 0x079872  # 64 pointers by ID * 4
CMD_NORMAL_DIR  = 0x0798F2  # 64 pointers by ID * 4

SLOT30_STATE_TABLE = 0x054600
SLOT30_BULLET_TBL  = 0x055144
SLOT30_EFFECT_TBL  = 0x055184
SLOT30_CMD_TBL     = 0x0551C4
SLOT30_HOOK_BASE   = 0x055200

# Canonical Universal 68k Handlers ($000..$06F)
UNIVERSAL_HANDLERS_BASE = {
    0x000: 0x055320,  # Hook: Idle command eval -> fallback $02580A
    0x001: 0x055322,  # Hook: Walk fwd command eval -> fallback $02589C
    0x002: 0x055324,  # Hook: Walk back command eval -> fallback $0258AA
    0x003: 0x025958,  # Taunt
    0x004: 0x0259F2,  # Stand -> Crouch
    0x005: 0x05532A,  # Hook: Crouch idle command eval -> fallback $025A60
    0x006: 0x025B02,  # Crouch -> Stand
    0x007: 0x02580A,  # Unused
    0x008: 0x025DAE,  # Prejump neutral
    0x009: 0x025DAE,  # Prejump forward
    0x00A: 0x025DAE,  # Prejump back
    0x00B: 0x025E2C,  # Normal jump neutral air
    0x00C: 0x025E2C,  # Normal jump forward air
    0x00D: 0x025E2C,  # Normal jump back air
    0x00E: 0x025F6A,  # Hop neutral air
    0x00F: 0x025F6A,  # Hop forward air
    0x010: 0x025F6A,  # Hop back air
    0x011: 0x0260A8,  # Hyper hop neutral air
    0x012: 0x0260A8,  # Hyper hop forward air
    0x013: 0x0260A8,  # Hyper hop back air
    0x014: 0x0261FC,  # Super jump neutral air
    0x015: 0x0261FC,  # Super jump forward air
    0x016: 0x0261FC,  # Super jump back air
    0x017: 0x025EE4,  # Normal jump land
    0x018: 0x025EE4,
    0x019: 0x025EE4,
    0x01A: 0x026022,  # Hop land
    0x01B: 0x026022,
    0x01C: 0x026022,
    0x01D: 0x026176,  # Hyper hop land
    0x01E: 0x026176,
    0x01F: 0x026176,
    0x020: 0x0262CA,  # Super jump land
    0x021: 0x0262CA,
    0x022: 0x0262CA,
    0x023: 0x0263A0,  # Run
    0x024: 0x02647C,  # Backstep
    0x025: 0x02580A,  # Canonical neutral fallback
    0x026: 0x02580A,  # Canonical neutral fallback
    0x027: 0x02580A,
    0x028: 0x02580A,
    0x029: 0x026644,  # Standing guard start
    0x02A: 0x026732,  # Standing guard active
    0x02B: 0x026956,  # Standing guard end
    0x02C: 0x026644,  # Crouch guard start
    0x02D: 0x026732,  # Crouch guard active
    0x02E: 0x026956,  # Crouch guard end
    0x02F: 0x02580A,
    0x030: 0x026538,  # Roll forward
    0x031: 0x026538,  # Roll back
    0x032: 0x026538,  # GC roll forward
    0x033: 0x026538,  # GC roll back
    0x034: 0x026538,
    0x035: 0x026538,
    0x036: 0x02580A,
    0x037: 0x02580A,
    0x038: 0x0252A6,  # Normal tag in
    0x039: 0x02543E,  # Normal tag out
    0x03A: 0x02580A,
    0x03B: 0x02580A,
    0x03C: 0x02580A,
    0x03D: 0x02580A,
    0x03E: 0x02580A,
    0x03F: 0x0252D6,  # Post-KO tag in
    0x060: 0x0252BE,  # Change attack tag in
    0x061: 0x02544E,  # Quick shift tag out
    0x062: 0x0269F4,  # Guard Cancel CD blowback
}

# Add universal normals $040..$04B ($025B54) and $04C..$05B ($025BDC)
for s in range(0x040, 0x04C):
    UNIVERSAL_HANDLERS_BASE[s] = 0x025B54
for s in range(0x04C, 0x05C):
    UNIVERSAL_HANDLERS_BASE[s] = 0x025BDC
for s in range(0x05C, 0x060):
    UNIVERSAL_HANDLERS_BASE[s] = 0x02580A
for s in range(0x063, 0x070):
    UNIVERSAL_HANDLERS_BASE[s] = 0x02580A


def install_neutral_template(data: bytearray, fighter_id: int = 0x30) -> bytearray:
    """Installs the complete Neutral Template into the P-ROM image for fighter_id."""
    # 1. Neutral RTS Stub Table at $053600..$0545FF (1,024 entries pointing to $03C670)
    for i in range(1024):
        struct.pack_into('>I', data, RTS_STUB_TABLE + i * 4, RTS_OPCODE_ADDR)

    # Point RT1 and RT2 to RTS stub table
    struct.pack_into('>I', data, ROUTINE_TABLE_1 + fighter_id * 4, RTS_STUB_TABLE)
    struct.pack_into('>I', data, ROUTINE_TABLE_2 + fighter_id * 4, RTS_STUB_TABLE)

    # 2. Build 721-entry State-Handler Table at $054600 ($0704A2[fighter_id])
    # Copy baseline universal lifecycle/reaction handlers $0C0..$2C4 from fighter 0 (Ash)
    ash_state_tbl = struct.unpack_from('>I', data, STATE_TABLE_DIR + 0 * 4)[0]
    lifecycle_handlers = [
        struct.unpack_from('>I', data, ash_state_tbl + s * 4)[0]
        for s in range(0x0C0, 0x2C5)
    ]

    state_table_entries = []
    # $000..$06F: Universal movement, guard, tags, normals
    for s in range(0x000, 0x070):
        state_table_entries.append(UNIVERSAL_HANDLERS_BASE.get(s, 0x02580A))

    # $070..$0BF: Synthetic 68k Hook Addresses ($055200..$05529E)
    for s in range(0x070, 0x0C0):
        hook_pc = SLOT30_HOOK_BASE + (s - 0x070) * 2
        state_table_entries.append(hook_pc)

    # $0C0..$2C4: Universal reaction handlers
    state_table_entries.extend(lifecycle_handlers)

    # $2C5..$2D0: 12 tail entries (initialized to safe idle $02580A)
    for s in range(0x2C5, 0x2D1):
        state_table_entries.append(0x02580A)

    assert len(state_table_entries) == 721, f"Expected 721 entries, got {len(state_table_entries)}"

    for i, h in enumerate(state_table_entries):
        struct.pack_into('>I', data, SLOT30_STATE_TABLE + i * 4, h)

    # Point $0704A2[fighter_id] to $054600
    struct.pack_into('>I', data, STATE_TABLE_DIR + fighter_id * 4, SLOT30_STATE_TABLE)

    # 3. Dedicated 16-entry Bullet Table at $055144 (all point to $02A1AE despawn)
    for i in range(16):
        struct.pack_into('>I', data, SLOT30_BULLET_TBL + i * 4, 0x02A1AE)
    struct.pack_into('>I', data, BULLET_DIR + fighter_id * 4, SLOT30_BULLET_TBL)

    # 4. Dedicated 16-entry Effect Table at $055184 (all point to $00FFC8 despawn)
    for i in range(16):
        struct.pack_into('>I', data, SLOT30_EFFECT_TBL + i * 4, 0x00FFC8)
    struct.pack_into('>I', data, EFFECT_DIR + fighter_id * 4, SLOT30_EFFECT_TBL)

    # 5. Clean Command Tables at $0551C4 ($079872[$30] & $0798F2[$30])
    # 8 sub-lists all pointing to immediate $FFFF terminator at +16
    for i in range(8):
        struct.pack_into('>H', data, SLOT30_CMD_TBL + i * 2, 0x0010)
    struct.pack_into('>H', data, SLOT30_CMD_TBL + 16, 0xFFFF)
    struct.pack_into('>I', data, CMD_SPECIAL_DIR + fighter_id * 4, SLOT30_CMD_TBL)

    # Universal button command table (sanitized copy of universal normals)
    ash_normal_cmd = struct.unpack_from('>I', data, CMD_NORMAL_DIR + 0 * 4)[0]
    struct.pack_into('>I', data, CMD_NORMAL_DIR + fighter_id * 4, ash_normal_cmd)

    # 6. Fill 256 synthetic hook slots with RTS ($4E75) at $055200..$0553FF
    for i in range(256):
        struct.pack_into('>H', data, SLOT30_HOOK_BASE + i * 2, 0x4E75)

    # 7. Sanitize step directory if installed
    step_dir_rel = struct.unpack_from('>I', data, 0x380000 + 4 * fighter_id)[0]
    if step_dir_rel:
        step_base = 0x380000 + step_dir_rel
        if step_base < len(data) - 2:
            count = struct.unpack_from('>H', data, step_base)[0]
            for k in range(count):
                if step_base + 2 * k + 2 <= len(data):
                    off = struct.unpack_from('>H', data, step_base + 2 * k)[0]
                    script_addr = step_base + 2 * off
                    if script_addr < len(data):
                        sanitize_step_stream(data, script_addr)

    return data


def sanitize_step_stream(data: bytearray, step_file_offset: int, max_steps: int = 200) -> None:
    """Sanitizes an active step-script stream: clears burn bits flags[0] &= ~0x38 and strips odd commands."""
    p = step_file_offset
    for _ in range(max_steps):
        if p + 6 > len(data):
            break
        # Read step duration & header
        dur = data[p]
        if dur >= 0x80:
            break
        # flags[0] is at p + 2
        data[p + 2] &= ~0x38  # clear elemental burn flags (flame class 3 = green flame)

        # command byte at p + 5 (control_b)
        cmd_byte = data[p + 5]
        cmd = cmd_byte & 0x3F
        if cmd & 1 or cmd == 0x05:
            # Odd command or cmd 5: strip effect spawn
            new_cmd = 0x04 if cmd == 0x05 else (0x00 if cmd == 0x01 else cmd - 1)
            data[p + 5] = (cmd_byte & 0xC0) | new_cmd
        p += 6


def prepare(source: Path, destination: Path, expected_hash: str, fighter_id: int = 0x30) -> str:
    data = bytearray(Path(source).read_bytes())
    if hashlib.sha256(data).hexdigest() != expected_hash.lower():
        raise ValueError('source SHA-256 does not match')
    result = install_neutral_template(data, fighter_id=fighter_id)
    with Path(destination).open('xb') as f:
        f.write(result)
    return hashlib.sha256(result).hexdigest()
