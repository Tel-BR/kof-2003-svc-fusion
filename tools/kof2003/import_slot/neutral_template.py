"""Neutral Template & Sanitized Engine Boundary for KOF 2003 Imported Fighters (Ticket 04 & 05).

[DEPRECATED / ARCHIVED by ADR 0005]:
This module represents the legacy "Template Fighter" approach that borrowed Ash Crimson's
engine structures. It is superseded by template-free native C state machines (ADR 0005)
and should NOT be used for new imports (such as Ryu). Kept strictly for backward
compatibility with historical tests.

Implements ADR 0004:
Builds a character-agnostic Neutral Template in free fixed ROM ($054600..$0553FF):
  - 1,024-entry RTS stub table at $053600..$0545FF (neutralizes Routine Tables 1 and 2).
  - 721-entry state table at $054600 ($0704A2[$30]):
      * $000..$06F: shared engine states, copied from the template fighter's table.
      * $070..$0BF: Synthetic 68k hook addresses $055200..$05529E.
      * $0C0..$2C4: shared lifecycle/reaction states, copied from the template's table.
      * $2C5..$2D0: Tail states (neutral).
  - 16-entry zeroed Bullet table at $055144 ($079672[$30]).
  - 16-entry zeroed Effect table at $055184 ($079772[$30]).
  - Command records at $055400 (shared-state targets only) and an empty list at $0555F0,
    read by the native command check for this fighter (src/kof2003_hooks.c); the
    $079872/$0798F2 word directories are not touched.
  - 256 RTS opcodes ($4E75) at synthetic hook block $055200..$0553FF.
  - Step-script sanitization of the fighter's own scripts (decoded with the real step format):
    clears flame/burn bits (flags[0] &= ~0x38) and turns odd commands into their even
    velocity command without the effect-spawn operands.
"""

import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import svc_solo_slice as S  # noqa: E402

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
SLOT30_HOOK_BASE   = 0x055200

SLOT30_CMD_MAIN_LIST  = 0x055400  # universal command records ($055400..$0555EF)
SLOT30_CMD_EMPTY_LIST = 0x0555F0  # end marker only
CMD_END_MARKER = 0xFFFFFFFF
CMD_RECORD_SIZE = 12
UNIVERSAL_STATE_LIMIT = 0x070     # command targets below this are shared engine states


def template_command_records(data: bytes, template_id: int) -> list:
    """The template fighter's stance-0 command list, as raw 12-byte records.

    $79872 is a table of signed word offsets by fighter ID (relative to the table); the
    block it gives starts with 8 signed word offsets by stance (relative to the block).
    The shared lookup is $0294B6.
    """
    block = CMD_SPECIAL_DIR + struct.unpack_from('>h', data, CMD_SPECIAL_DIR + 2 * template_id)[0]
    p = block + struct.unpack_from('>h', data, block)[0]
    records = []
    while struct.unpack_from('>I', data, p)[0] != CMD_END_MARKER and len(records) < 64:
        records.append(bytes(data[p:p + CMD_RECORD_SIZE]))
        p += CMD_RECORD_SIZE
    return records


def install_neutral_template(data: bytearray, fighter_id: int = 0x30, template_id: int = 0x00,
                             hook_actions=(), fighter_tag: bytes = b'') -> bytearray:
    """Installs the complete Neutral Template into the P-ROM image for fighter_id."""
    # 1. Neutral RTS Stub Table at $053600..$0545FF (1,024 entries pointing to $03C670)
    for i in range(1024):
        struct.pack_into('>I', data, RTS_STUB_TABLE + i * 4, RTS_OPCODE_ADDR)

    # Point RT1 and RT2 to RTS stub table
    struct.pack_into('>I', data, ROUTINE_TABLE_1 + fighter_id * 4, RTS_STUB_TABLE)
    struct.pack_into('>I', data, ROUTINE_TABLE_2 + fighter_id * 4, RTS_STUB_TABLE)

    # 2. 721-entry state table at $054600 ($0704A2[fighter_id]). The shared engine states
    # ($000..$06F and $0C0..$2C4) are the template fighter's entries: ticket 04 verified
    # them identical across the 37 originals except $025/$026 in five fighters, and Ash's
    # are the canonical ones. Character states $070..$0BF are synthetic hook slots.
    template_table = struct.unpack_from('>I', data, STATE_TABLE_DIR + template_id * 4)[0]
    entry = lambda s: struct.unpack_from('>I', data, template_table + s * 4)[0]  # noqa: E731
    state_table_entries = [entry(s) for s in range(0x000, 0x070)]
    state_table_entries += [SLOT30_HOOK_BASE + (s - 0x070) * 2 for s in range(0x070, 0x0C0)]
    state_table_entries += [entry(s) for s in range(0x0C0, 0x2C5)]
    state_table_entries += [entry(0x000)] * (0x2D1 - 0x2C5)  # tail states: neutral
    assert len(state_table_entries) == 721, f"Expected 721 entries, got {len(state_table_entries)}"
    for i, h in enumerate(state_table_entries):
        struct.pack_into('>I', data, SLOT30_STATE_TABLE + i * 4, h)
    struct.pack_into('>I', data, STATE_TABLE_DIR + fighter_id * 4, SLOT30_STATE_TABLE)

    # 3. Dedicated 16-entry Bullet Table at $055144 (all point to $02A1AE despawn)
    for i in range(16):
        struct.pack_into('>I', data, SLOT30_BULLET_TBL + i * 4, 0x02A1AE)
    struct.pack_into('>I', data, BULLET_DIR + fighter_id * 4, SLOT30_BULLET_TBL)

    # 4. Dedicated 16-entry Effect Table at $055184 (all point to $00FFC8 despawn)
    for i in range(16):
        struct.pack_into('>I', data, SLOT30_EFFECT_TBL + i * 4, 0x00FFC8)
    struct.pack_into('>I', data, EFFECT_DIR + fighter_id * 4, SLOT30_EFFECT_TBL)

    # 5. Command lists. $79872 and $798F2 are word tables that only reach within about
    # 64 KB of $79872, and there is no free space there, so the directories are left as
    # they are and the per-frame command check $029436 is replaced natively for this
    # fighter (src/kof2003_hooks.c): it reads the universal records below and evaluates
    # the fighter's own commands in C. Only the template's records whose target is a
    # shared engine state are kept (idle/walk fallbacks, crouch, C+D blow-back).
    records = [r for r in template_command_records(data, template_id)
               if struct.unpack_from('>H', r, 10)[0] < UNIVERSAL_STATE_LIMIT]
    p = SLOT30_CMD_MAIN_LIST
    for r in records:
        data[p:p + CMD_RECORD_SIZE] = r
        p += CMD_RECORD_SIZE
    assert p + 4 <= SLOT30_CMD_EMPTY_LIST
    struct.pack_into('>I', data, p, CMD_END_MARKER)
    struct.pack_into('>I', data, SLOT30_CMD_EMPTY_LIST, CMD_END_MARKER)
    if fighter_tag:
        data[SLOT30_CMD_EMPTY_LIST + 4:SLOT30_CMD_EMPTY_LIST + 4 + len(fighter_tag)] = fighter_tag

    # 6. Fill 256 synthetic hook slots with RTS ($4E75) at $055200..$0553FF
    for i in range(256):
        struct.pack_into('>H', data, SLOT30_HOOK_BASE + i * 2, 0x4E75)

    # 7. Sanitize the fighter's own step scripts (run after svc_solo_slice.py gave it a directory)
    sanitize_step_directory(data, fighter_id, template_id, hook_actions)

    return data


EFFECT_SPAWN_OPERANDS = 4   # dx, dy, effect word read by $010FBC after an odd command's own operands


def even_command(command: int) -> int:
    """The velocity command an odd step command runs before spawning its effect ($010EBC)."""
    return 0x04 if command == 0x05 else command - 1


def sanitize_script(steps: list, strip_commands: bool = False) -> tuple:
    """Clears elemental burn bits and drops effect spawns from one decoded script.

    Returns (steps, burn_bits_cleared, commands_converted, commands_kept). An odd command
    becomes its paired even command without the 4 trailing effect-spawn operand bytes,
    when the operand sizes agree (every odd command but $05). With strip_commands every step
    command is removed (the script of a move whose motion a Native C Dispatch Hook owns).
    """
    burns = converted = kept = 0
    out = []
    for step in steps:
        step = dict(step)
        if step['flags'][0] & 0x38:
            step['flags'] = bytes([step['flags'][0] & ~0x38 & 0xFF]) + step['flags'][1:]
            burns += 1
        command = step['command']
        if strip_commands:
            if command:
                step['command'], step['operands'] = 0x00, b''
                converted += 1
        elif command & 1 or command == 0x05:
            even = even_command(command)
            size = S.COMMAND_OPERANDS.get(command, 0)
            if size - EFFECT_SPAWN_OPERANDS == S.COMMAND_OPERANDS.get(even, 0):
                step['command'], step['operands'] = even, step['operands'][:size - EFFECT_SPAWN_OPERANDS]
                converted += 1
            else:
                kept += 1
        out.append(step)
    return out, burns, converted, kept


def sanitize_step_directory(data: bytearray, fighter_id: int, template_id: int, hook_actions=()) -> dict:
    """Sanitizes every script reachable from the fighter's step directory, in place.

    The directory is a table of word offsets (in words, from the directory start) by action,
    as long as the template fighter's table: its first word is the template's action count
    (the first script follows the table), whereas the fighter's own first word may point at a
    converted script. Scripts are decoded with the real step format (svc_solo_slice) and
    re-encoded where they get shorter; no script starts inside another one, which is checked.
    The scripts of hook_actions lose all their step commands: their motion belongs to the hook.
    """
    own = S.long(data, S.STEP_DIRECTORIES + 4 * fighter_id)
    if own == S.long(data, S.STEP_DIRECTORIES + 4 * template_id):
        return dict(scripts=0, burns=0, converted=0, kept=0)  # still the template's own scripts
    base = S.STEP_DIRECTORIES + own
    count = S.word(data, S.STEP_DIRECTORIES + S.long(data, S.STEP_DIRECTORIES + 4 * template_id))
    starts = sorted({base + 2 * S.word(data, base + 2 * k) for k in range(count)})
    hooked = {base + 2 * S.word(data, base + 2 * action) for action in hook_actions}
    decoded = {start: S.decode_script(data, start) for start in starts}
    ends = {start: steps[-1]['end'] for start, steps in decoded.items()}
    for start in starts:
        if any(other != start and start < other < ends[start] for other in starts):
            raise ValueError(f'a step script starts inside the script at 0x{start:X}')
    totals = dict(scripts=len(starts), burns=0, converted=0, kept=0)
    for start, steps in decoded.items():
        clean, burns, converted, kept = sanitize_script(steps, strip_commands=start in hooked)
        totals['burns'] += burns
        totals['converted'] += converted
        totals['kept'] += kept
        if burns or converted:
            blob = b''.join(S.encode_step(step) for step in clean)
            if len(blob) > ends[start] - start:
                raise ValueError('a sanitized script grew')
            data[start:start + len(blob)] = blob
    return totals


def prepare(source: Path, destination: Path, expected_hash: str, fighter_id: int = 0x30,
            template_id: int = 0x00, hook_actions=(), fighter_tag: bytes = b'') -> str:
    data = bytearray(Path(source).read_bytes())
    if hashlib.sha256(data).hexdigest() != expected_hash.lower():
        raise ValueError('source SHA-256 does not match')
    result = install_neutral_template(data, fighter_id=fighter_id, template_id=template_id,
                                      hook_actions=hook_actions, fighter_tag=fighter_tag)
    with Path(destination).open('xb') as f:
        f.write(result)
    return hashlib.sha256(result).hexdigest()
