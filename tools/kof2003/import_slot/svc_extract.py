"""Automated binary table-tree extractor for SNK vs. Capcom: SVC Chaos (68000 ROM).

Walks decrypted 68000 SVC Chaos binaries (maincpu.bin) across all fighter character
tables (Table 0..36), extracting:
- Animation script trees (opcodes, frame durations, loop/hold end conditions)
- 6-byte pose record arrays (X/Y offsets, pose numbers, multi-layer chain bit 13, flip flags)
- Hardware sprite pose descriptors from pose tables (Bank n=1)
- Collision box definitions (slot 0 holds attack kinds, slots 1-3 hurt kinds; front at -x)
- Sound trigger codes (Opcode 0xFC)
- Velocity and position displacement steps (Opcode 0xFB)
- Child object / projectile / spark spawn parameters (Opcode 0xFA)

Conforms to Ticket 01 of the Definitive Automated Pipeline Wayfinder map.
Zero copyrighted game data: holds only addresses, offsets, algorithms, and data structures.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# -----------------------------------------------------------------------------
# Memory Map & Bank Window Constants
# -----------------------------------------------------------------------------
# Cartridge bank windows map CPU addresses $200000..$2FFFFF to 1 MiB slices
# of the ROM: file_offset = (n + 2) * 0x100000 + (cpu_addr - 0x200000)
# Bank n = 1: file = cpu_addr + 0x100000 (Pose tables and frame records)
# Bank n = 2: file = cpu_addr + 0x200000 (Animation script tables and byte scripts)
# Bank n = 3: file = cpu_addr + 0x300000 (6-byte record arrays and character tables)

BANK_1_OFFSET = 0x100000
BANK_2_OFFSET = 0x200000
BANK_3_OFFSET = 0x300000

# Base table pointers in fixed 68000 ROM ($000000..$07FFFF / $0Axxxx)
SVC_TABLE_LIST = 0x0A172C             # 37 pointers to pose tables (Bank n=1)
SVC_ANIM_INDEX_TABLES = 0x0A17E4      # 37 pointers to animation index tables (words)
SVC_ANIM_SCRIPT_TABLES = 0x0A24D2     # 37 pointers to script pointer tables (Bank n=2)
SVC_RECORDS_TABLE_LIST = 0x500002     # 37 pointers to 6-byte record arrays (Bank n=3 file)
# Walk speed by fighter table id: one 16.16 px/frame longword each. $017CC0 copies the entry for
# the object's id (+$70) into the fighter's movement parameters; walk forward ($02933E) and back
# ($0293D8) both add it to the position every frame, negated for screen direction. Measured live
# in MAME 0.289 for the trio (Basic Combat ticket 03).
SVC_WALK_SPEED_TABLE = 0x0A695E
# Jump by fighter table id: two 16.16 longwords each, the takeoff vertical speed and the gravity
# taken off it every frame. $017CC0 copies the entry beside the walk speed; every jump
# ($028E70, $0290B0, $0291DE) rises by it and moves horizontally at the walk speed (Basic Combat
# ticket 04, measured live in MAME 0.289 for the trio).
SVC_JUMP_TABLE = 0x0A69EE

# Script Opcodes
OP_LOOP = 0xFF       # Reset step offset to 0, increment loop counter
OP_HOLD = 0xFE       # End animation, hold last displayed frame (bit 7 in +$7C status)
OP_BOX = 0xFD        # Collision box definition (slots 0..3)
OP_SOUND = 0xFC      # Audio trigger / sound ID queue
OP_VELOCITY = 0xFB   # Position displacement / X movement delta
OP_SPAWN = 0xFA      # Spawn child entity / projectile / spark
OP_LOOP_ALT = 0xF9   # Loop alias (shares handler with 0xFF)

# Record Flags (bits in 16-bit pose_word at record + 4)
FLAG_CHAIN_LAYER = 0x2000   # Bit 13: Next record is an additional sprite layer for this frame
FLAG_FLIP_V = 0x4000        # Bit 14: Vertical sprite flip
FLAG_FLIP_H = 0x8000        # Bit 15: Horizontal sprite flip
POSE_NUM_MASK = 0x03FF      # Bits 0..9: Hardware pose index (0..1023)

# SVC Chaos Roster: 37 Tables (0..36)
ROSTER_NAMES = {
    0: 'Kyo Kusanagi',
    1: 'Iori Yagami',
    2: 'Ryo Sakazaki',
    3: 'Terry Bogard',
    4: 'Mai Shiranui',
    5: 'Kasumi Todoh',
    6: 'Kim Kaphwan',
    7: 'Mr. Karate',
    8: 'Choi Bounge',
    9: 'Earthquake',
    10: 'Genjuro Kibagami',
    11: 'Shiki',
    12: 'Geese Howard',
    13: 'Mars People',
    14: 'Goenitz',
    15: 'Princess Athena',
    16: 'Ryu',
    17: 'Ken Masters',
    18: 'Chun-Li',
    19: 'Guile',
    20: 'Dhalsim',
    21: 'M. Bison (Boxer/Balrog JP)',
    22: 'Balrog (Claw/Vega JP)',
    23: 'Sagat',
    24: 'Vega (Dictator/M. Bison JP)',
    25: 'Gouki (Akuma)',
    26: 'Hugo',
    27: 'Tessa (Tabasa)',
    28: 'Zero',
    29: 'Demitri Maximoff',
    30: 'Dan Hibiki',
    31: 'Red Arremer',
    32: 'Orochi Iori',
    33: 'Serious Mr. Karate',
    34: 'Violent Ken',
    35: 'Shin Akuma (Shin Gouki)',
    36: 'System / Boss Template',
}


# -----------------------------------------------------------------------------
# Binary Helpers
# -----------------------------------------------------------------------------
def unswap(raw: bytes) -> bytes:
    """Byte-swaps 16-bit words from raw MAME ROM dumps."""
    data = bytearray(len(raw))
    data[0::2], data[1::2] = raw[1::2], raw[0::2]
    return bytes(data)


def read_u16(data: bytes, offset: int) -> int:
    return int.from_bytes(data[offset:offset + 2], 'big')


def read_s16(data: bytes, offset: int) -> int:
    v = read_u16(data, offset)
    return v - 0x10000 if v & 0x8000 else v


def read_u32(data: bytes, offset: int) -> int:
    return int.from_bytes(data[offset:offset + 4], 'big')


def read_s8(data: bytes, offset: int) -> int:
    v = data[offset]
    return v - 0x100 if v & 0x80 else v


# -----------------------------------------------------------------------------
# Data Models
# -----------------------------------------------------------------------------
@dataclass
class CollisionBox:
    slot: int               # 0: attack kinds only; 1-3: hurt kinds (1 head, 2 body, ...)
    kind: int               # Raw category/kind byte
    x: int                  # Signed center offset in two-pixel units (front is -x)
    y: int                  # Signed center offset in two-pixel units (up is -y)
    w: int                  # Half-width in pixels
    h: int                  # Half-height in pixels
    raw_hex: str            # 6-byte raw hex string

    @classmethod
    def from_bytes(cls, slot: int, b: bytes) -> CollisionBox:
        kind = (b[1] & 0xFC) >> 2
        x = int.from_bytes(b[2:3], 'big', signed=True)
        y = int.from_bytes(b[3:4], 'big', signed=True)
        w = b[4]
        h = b[5]
        return cls(slot=slot, kind=kind, x=x, y=y, w=w, h=h, raw_hex=b.hex())


@dataclass
class PoseRecord:
    index: int              # Record index in character's record table
    cpu_addr: int           # 68000 CPU address (Bank n=3)
    file_offset: int        # File offset in decrypted ROM
    x: int                  # Signed X anchor
    y: int                  # Signed Y anchor
    pose_num: int           # Target pose index in pose table (0..1023)
    chain_layer: bool       # Bit 13: Multi-layer sprite chain
    v_flip: bool            # Bit 14: Vertical flip
    h_flip: bool            # Bit 15: Horizontal flip
    raw_hex: str


@dataclass
class ScriptStep:
    step_index: int
    cpu_addr: int
    file_offset: int
    is_frame: bool
    opcode: Optional[int] = None
    duration_raw: Optional[int] = None
    duration_frames: Optional[int] = None    # duration_raw + 1 (measured ticks)
    mask: Optional[int] = None
    record_index: Optional[int] = None
    flags: Optional[Tuple[int, int]] = None
    box: Optional[CollisionBox] = None
    sound_id: Optional[int] = None
    velocity_dx: Optional[int] = None
    child_spawn: Optional[Dict[str, Any]] = None
    raw_hex: str = ''


@dataclass(eq=False)
class Animation:
    anim_id: int
    script_index: int
    cpu_addr: int
    file_offset: int
    steps: List[ScriptStep] = field(default_factory=list)
    frames_count: int = 0
    total_duration_frames: int = 0
    end_opcode: Optional[int] = None
    is_loop: bool = False
    is_hold: bool = False

    def __hash__(self) -> int:
        return hash((self.script_index, self.cpu_addr))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Animation):
            return False
        return (self.script_index, self.cpu_addr) == (other.script_index, other.cpu_addr)


@dataclass
class FighterData:
    table_id: int
    name: str
    record_table_cpu: int
    record_table_file: int
    records: List[PoseRecord] = field(default_factory=list)
    pose_table_cpu: int = 0
    pose_table_file: int = 0
    pose_pointers: List[int] = field(default_factory=list)
    pose_rows: List[int] = field(default_factory=list)   # tile rows of each pose's frame record (0 unknown)
    pose_cols: List[int] = field(default_factory=list)   # tile columns of each pose's frame record (0 unknown)
    anim_index_map: Dict[int, int] = field(default_factory=dict)
    animations: Dict[int, Animation] = field(default_factory=dict)
    walk_speed: int = 0     # 16.16 px/frame from SVC_WALK_SPEED_TABLE, same forward and back
    jump_rise: int = 0      # 16.16 px/frame takeoff speed from SVC_JUMP_TABLE
    jump_gravity: int = 0   # 16.16 px/frame per frame from SVC_JUMP_TABLE


# -----------------------------------------------------------------------------
# Core Extractor Logic
# -----------------------------------------------------------------------------
def load_svc_rom(path: Path) -> bytes:
    """Loads an SVC Chaos maincpu binary, auto-detecting byte-swapped MAME dumps."""
    data = path.read_bytes()
    # Check if byte-swapped: 68000 reset vector at 0x000000 starts with SSP and PC.
    # Typically SSP is $10xxxx or similar, and PC is $000800..$002000.
    # In swapped format, byte 0 is odd byte, byte 1 is even byte.
    ssp_unswapped = int.from_bytes(data[0:4], 'big')
    if ssp_unswapped > 0x00FFFFFF or (data[0] != 0 and data[1] == 0):
        data = unswap(data)
    return data


def parse_records_table(rom: bytes, table_id: int) -> Tuple[int, int, List[PoseRecord]]:
    """Extracts all 6-byte pose records for the given character Table ID."""
    ptr_cpu = read_u32(rom, SVC_RECORDS_TABLE_LIST + table_id * 4)
    file_offset = ptr_cpu + BANK_3_OFFSET if ptr_cpu >= 0x200000 else ptr_cpu

    # Find upper bound (next table or boundary)
    if table_id < 36:
        next_ptr_cpu = read_u32(rom, SVC_RECORDS_TABLE_LIST + (table_id + 1) * 4)
        next_file_offset = next_ptr_cpu + BANK_3_OFFSET if next_ptr_cpu >= 0x200000 else next_ptr_cpu
        count = (next_file_offset - file_offset) // 6
    else:
        count = 1000

    records: List[PoseRecord] = []
    for idx in range(count):
        p = file_offset + idx * 6
        if p + 6 > len(rom):
            break
        raw = rom[p:p + 6]
        x = read_s16(rom, p)
        y = read_s16(rom, p + 2)
        pose_word = read_u16(rom, p + 4)
        pose_num = pose_word & POSE_NUM_MASK
        chain = bool(pose_word & FLAG_CHAIN_LAYER)
        v_flip = bool(pose_word & FLAG_FLIP_V)
        h_flip = bool(pose_word & FLAG_FLIP_H)

        records.append(PoseRecord(
            index=idx,
            cpu_addr=ptr_cpu + idx * 6,
            file_offset=p,
            x=x,
            y=y,
            pose_num=pose_num,
            chain_layer=chain,
            v_flip=v_flip,
            h_flip=h_flip,
            raw_hex=raw.hex(),
        ))

    return ptr_cpu, file_offset, records


def parse_pose_table(rom: bytes, table_id: int) -> Tuple[int, int, List[int]]:
    """Extracts pose table pointers from Bank n=1."""
    tbl_ptr = read_u32(rom, SVC_TABLE_LIST + table_id * 4)
    file_tbl = tbl_ptr + BANK_1_OFFSET

    next_tbl_ptr = read_u32(rom, SVC_TABLE_LIST + (table_id + 1) * 4) if table_id < 36 else tbl_ptr + 0x1000
    next_file_tbl = next_tbl_ptr + BANK_1_OFFSET

    poses: List[int] = []
    p = file_tbl
    while p < len(rom):
        ptr = read_u32(rom, p) + BANK_1_OFFSET
        if ptr == next_file_tbl or p >= next_file_tbl:
            break
        poses.append(ptr)
        p += 4

    return tbl_ptr, file_tbl, poses


def parse_animation_script(
    rom: bytes,
    script_cpu_addr: int,
    script_file_offset: int,
    anim_id: int,
    script_index: int,
) -> Animation:
    """Traverses a single 68000 animation script tree, parsing all steps and opcodes."""
    anim = Animation(
        anim_id=anim_id,
        script_index=script_index,
        cpu_addr=script_cpu_addr,
        file_offset=script_file_offset,
    )

    p = script_file_offset
    visited = set()
    step_idx = 0

    while step_idx < 300:
        if p in visited or p + 6 > len(rom):
            break
        visited.add(p)

        raw = rom[p:p + 6]
        b0 = raw[0]
        step_cpu = script_cpu_addr + (p - script_file_offset)

        if b0 < 0x80:
            # Display frame
            duration_raw = b0
            duration_frames = b0 + 1
            mask = raw[1]
            rec_idx = read_u16(raw, 2)
            flags = (raw[4], raw[5])

            step = ScriptStep(
                step_index=step_idx,
                cpu_addr=step_cpu,
                file_offset=p,
                is_frame=True,
                duration_raw=duration_raw,
                duration_frames=duration_frames,
                mask=mask,
                record_index=rec_idx,
                flags=flags,
                raw_hex=raw.hex(),
            )
            anim.steps.append(step)
            anim.frames_count += 1
            anim.total_duration_frames += duration_frames
            p += 6

        elif b0 == OP_BOX:
            # 0xFD: Collision Box
            slot = raw[1] & 3
            box = CollisionBox.from_bytes(slot, raw)
            step = ScriptStep(
                step_index=step_idx,
                cpu_addr=step_cpu,
                file_offset=p,
                is_frame=False,
                opcode=OP_BOX,
                box=box,
                raw_hex=raw.hex(),
            )
            anim.steps.append(step)
            p += 6

        elif b0 == OP_SOUND:
            # 0xFC: Audio trigger
            sound_id = read_u16(raw, 2)
            step = ScriptStep(
                step_index=step_idx,
                cpu_addr=step_cpu,
                file_offset=p,
                is_frame=False,
                opcode=OP_SOUND,
                sound_id=sound_id,
                raw_hex=raw.hex(),
            )
            anim.steps.append(step)
            p += 6

        elif b0 == OP_VELOCITY:
            # 0xFB: Position displacement / X movement delta
            dx = read_s16(raw, 2)
            step = ScriptStep(
                step_index=step_idx,
                cpu_addr=step_cpu,
                file_offset=p,
                is_frame=False,
                opcode=OP_VELOCITY,
                velocity_dx=dx,
                raw_hex=raw.hex(),
            )
            anim.steps.append(step)
            p += 6

        elif b0 == OP_SPAWN:
            # 0xFA: Spawn child entity / projectile / spark
            subtype = raw[1]
            rel_x = read_s16(raw, 2)
            rel_y = read_s16(raw, 4)
            child = {'subtype': subtype, 'rel_x': rel_x, 'rel_y': rel_y}
            step = ScriptStep(
                step_index=step_idx,
                cpu_addr=step_cpu,
                file_offset=p,
                is_frame=False,
                opcode=OP_SPAWN,
                child_spawn=child,
                raw_hex=raw.hex(),
            )
            anim.steps.append(step)
            p += 6

        elif b0 in (OP_LOOP, OP_LOOP_ALT):
            # 0xFF / 0xF9: Loop / restart
            step = ScriptStep(
                step_index=step_idx,
                cpu_addr=step_cpu,
                file_offset=p,
                is_frame=False,
                opcode=b0,
                raw_hex=raw.hex(),
            )
            anim.steps.append(step)
            anim.end_opcode = b0
            anim.is_loop = True
            break

        elif b0 == OP_HOLD:
            # 0xFE: End / hold
            step = ScriptStep(
                step_index=step_idx,
                cpu_addr=step_cpu,
                file_offset=p,
                is_frame=False,
                opcode=OP_HOLD,
                raw_hex=raw.hex(),
            )
            anim.steps.append(step)
            anim.end_opcode = OP_HOLD
            anim.is_hold = True
            break

        else:
            # Unknown opcode safeguard
            step = ScriptStep(
                step_index=step_idx,
                cpu_addr=step_cpu,
                file_offset=p,
                is_frame=False,
                opcode=b0,
                raw_hex=raw.hex(),
            )
            anim.steps.append(step)
            anim.end_opcode = b0
            break

        step_idx += 1

    return anim


def upright_frames(fighter: FighterData, extra=()) -> Dict[int, int]:
    """KOF frame number of the upright copy of each pose some record draws upside down.

    The copies follow the pose frames and the blank frame after them, in pose order (ticket 05:
    KOF never receives a frame word with the upside-down bit). extra adds poses drawn upside down
    elsewhere (throw victims, ticket 13); use throw_victims.upright_frames for the full set.
    """
    flipped = sorted({record.pose_num for record in fighter.records if record.v_flip} | set(extra))
    first = len(fighter.pose_pointers) + 1
    return {pose: first + rank for rank, pose in enumerate(flipped)}


def extract_fighter(rom: bytes, table_id: int, max_anim_id: int = 512) -> FighterData:
    """Extracts complete tables, pose records, and animation scripts for a fighter."""
    name = ROSTER_NAMES.get(table_id, f'Fighter {table_id}')
    rec_cpu, rec_file, records = parse_records_table(rom, table_id)
    pose_cpu, pose_file, poses = parse_pose_table(rom, table_id)

    fighter = FighterData(
        table_id=table_id,
        name=name,
        record_table_cpu=rec_cpu,
        record_table_file=rec_file,
        records=records,
        pose_table_cpu=pose_cpu,
        pose_table_file=pose_file,
        pose_pointers=poses,
        pose_rows=[rom[p + 3] if p + 3 < len(rom) else 0 for p in poses],  # 0: outside the ROM
        pose_cols=[rom[p + 2] if p + 2 < len(rom) else 0 for p in poses],
        walk_speed=read_u32(rom, SVC_WALK_SPEED_TABLE + table_id * 4),
        jump_rise=read_u32(rom, SVC_JUMP_TABLE + table_id * 8),
        jump_gravity=read_u32(rom, SVC_JUMP_TABLE + table_id * 8 + 4),
    )

    anim_idx_tbl = read_u32(rom, SVC_ANIM_INDEX_TABLES + table_id * 4)
    script_tbl_ptr = read_u32(rom, SVC_ANIM_SCRIPT_TABLES + table_id * 4)
    file_tbl = script_tbl_ptr + BANK_2_OFFSET

    # Parse animation index table (0..511)
    for anim_id in range(max_anim_id):
        s_idx = read_u16(rom, anim_idx_tbl + anim_id * 2)
        fighter.anim_index_map[anim_id] = s_idx

    # Parse unique animation scripts
    parsed_scripts: Dict[int, Animation] = {}
    for anim_id, s_idx in fighter.anim_index_map.items():
        script_cpu = read_u32(rom, file_tbl + s_idx * 4)
        if not (0x200000 <= script_cpu < script_tbl_ptr):
            continue

        if script_cpu not in parsed_scripts:
            script_file = script_cpu + BANK_2_OFFSET
            parsed_scripts[script_cpu] = parse_animation_script(
                rom=rom,
                script_cpu_addr=script_cpu,
                script_file_offset=script_file,
                anim_id=anim_id,
                script_index=s_idx,
            )

        fighter.animations[anim_id] = parsed_scripts[script_cpu]

    return fighter


def extract_all_fighters(rom: bytes) -> Dict[int, FighterData]:
    """Extracts all 37 fighter tables from the SVC Chaos ROM."""
    fighters = {}
    for table_id in range(37):
        fighters[table_id] = extract_fighter(rom, table_id)
    return fighters


# -----------------------------------------------------------------------------
# Validation Helpers (Guile Table 19 & Hugo Table 26)
# -----------------------------------------------------------------------------
def validate_guile(fighter: FighterData) -> Dict[str, Any]:
    """Validates extracted Guile (Table 19) against known moveset records."""
    assert fighter.table_id == 19
    assert fighter.record_table_cpu == 0x230CB4

    # Idle (Anim 0x00)
    idle = fighter.animations.get(0x00)
    assert idle is not None
    assert idle.is_loop
    assert idle.frames_count == 8
    assert idle.total_duration_frames == 40  # 8 frames * 5 ticks

    # Walk forward (Anim 0x01)
    walk_fwd = fighter.animations.get(0x01)
    assert walk_fwd is not None
    assert walk_fwd.is_loop
    assert walk_fwd.frames_count == 6
    assert walk_fwd.total_duration_frames == 30  # 6 frames * 5 ticks

    # Walk back (Anim 0x02)
    walk_back = fighter.animations.get(0x02)
    assert walk_back is not None
    assert walk_back.is_loop
    assert walk_back.frames_count == 6
    assert walk_back.total_duration_frames == 36  # 6 frames * 6 ticks

    # Multi-layer checks: Record 565 has chain bit 13 set
    rec_565 = fighter.records[565]
    assert rec_565.chain_layer is True
    assert rec_565.cpu_addr == 0x2319F2

    return {
        'status': 'PASS',
        'table_id': 19,
        'fighter': 'Guile',
        'idle_frames': idle.frames_count,
        'walk_fwd_frames': walk_fwd.frames_count,
        'walk_back_frames': walk_back.frames_count,
        'records_count': len(fighter.records),
        'unique_animations': len(set(fighter.animations.values())),
    }


def validate_hugo(fighter: FighterData) -> Dict[str, Any]:
    """Validates extracted Hugo (Table 26) against known moveset records."""
    assert fighter.table_id == 26
    assert fighter.record_table_cpu == 0x23FF8A

    # Idle (Anim 0x00)
    idle = fighter.animations.get(0x00)
    assert idle is not None
    assert idle.is_loop
    assert idle.frames_count == 20
    # Durations: [2, 1, 2, 1, 2, 1] + [6] * 14 = 9 + 84 = 93
    assert idle.total_duration_frames == 93

    # Walk forward (Anim 0x01)
    walk_fwd = fighter.animations.get(0x01)
    assert walk_fwd is not None
    assert walk_fwd.is_loop
    assert walk_fwd.frames_count == 14
    # Durations: 4 + 3 * 13 = 43
    assert walk_fwd.total_duration_frames == 43

    # Walk back (Anim 0x02)
    walk_back = fighter.animations.get(0x02)
    assert walk_back is not None
    assert walk_back.is_loop
    assert walk_back.frames_count == 14
    # Durations: 5 + 4 * 13 = 57
    assert walk_back.total_duration_frames == 57

    return {
        'status': 'PASS',
        'table_id': 26,
        'fighter': 'Hugo',
        'idle_frames': idle.frames_count,
        'walk_fwd_frames': walk_fwd.frames_count,
        'walk_back_frames': walk_back.frames_count,
        'records_count': len(fighter.records),
        'unique_animations': len(set(fighter.animations.values())),
    }


# -----------------------------------------------------------------------------
# CLI Entry Point
# -----------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description='Automated SVC Chaos ROM Table-Tree Extractor')
    parser.add_argument('--rom', type=Path, default=Path('private/work/decryption-mame/results/svc-program-mame/maincpu.bin'),
                        help='Path to decrypted SVC Chaos maincpu.bin')
    parser.add_argument('--table', type=int, choices=range(37), help='Extract single Table ID (0..36)')
    parser.add_argument('--fighter', type=str, help='Extract single fighter by name (e.g. guile, hugo)')
    parser.add_argument('--all', action='store_true', help='Extract all Tables 0..36')
    parser.add_argument('--validate', action='store_true', help='Run verification suite on Guile and Hugo')
    parser.add_argument('--summary', action='store_true', help='Print extraction summary table')
    parser.add_argument('--json', type=Path, help='Output path to export structured JSON')
    args = parser.parse_args()

    if not args.rom.exists():
        print(f"Error: ROM binary not found at {args.rom}", file=sys.stderr)
        sys.exit(1)

    print(f"Loading ROM from {args.rom}...")
    rom = load_svc_rom(args.rom)
    print(f"Loaded {len(rom):,} bytes.")

    table_id = args.table
    if args.fighter:
        fighter_norm = args.fighter.strip().lower()
        fighter_map = {
            'guile': 19,
            'hugo': 26,
            'ash': 36,
            'kyo': 0,
            'iori': 1,
            'ryo': 2,
            'terry': 3,
            'mai': 4,
            'kasumi': 5,
            'kim': 6,
            'karate': 7,
            'choi': 8,
            'earthquake': 9,
            'genjuro': 10,
            'shiki': 11,
            'geese': 12,
            'mars': 13,
            'goenitz': 14,
            'athena': 15,
            'ryu': 16,
            'ken': 17,
            'chunli': 18,
            'chun-li': 18,
            'dhalsim': 20,
            'boxer': 21,
            'balrog': 21,
            'claw': 22,
            'vega': 22,
            'sagat': 23,
            'dictator': 24,
            'bison': 24,
            'gouki': 25,
            'akuma': 25,
            'tessa': 27,
            'tabasa': 27,
            'zero': 28,
            'demitri': 29,
            'dan': 30,
            'redarremer': 31,
        }
        if fighter_norm in fighter_map:
            table_id = fighter_map[fighter_norm]
        else:
            for tid, name in ROSTER_NAMES.items():
                if fighter_norm in name.lower():
                    table_id = tid
                    break
            else:
                print(f"Error: Unknown fighter '{args.fighter}'", file=sys.stderr)
                sys.exit(1)

    if table_id is not None:
        print(f"\nExtracting Table {table_id} ({ROSTER_NAMES.get(table_id, 'Unknown')})...")
        fighter = extract_fighter(rom, table_id)
        uniq_anims = len(set(fighter.animations.values()))
        print(f"Extracted {len(fighter.records)} records, {len(fighter.pose_pointers)} poses, {uniq_anims} unique animations.")
        if table_id == 19:
            guile_res = validate_guile(fighter)
            print(f"  Guile Validation: {guile_res['status']} ({guile_res['unique_animations']} unique animations)")
            print(f"  Idle frames: {guile_res['idle_frames']}, Walk Fwd: {guile_res['walk_fwd_frames']}, Walk Back: {guile_res['walk_back_frames']}")
        elif table_id == 26:
            hugo_res = validate_hugo(fighter)
            print(f"  Hugo Validation:  {hugo_res['status']} ({hugo_res['unique_animations']} unique animations)")
            print(f"  Idle frames: {hugo_res['idle_frames']}, Walk Fwd: {hugo_res['walk_fwd_frames']}, Walk Back: {hugo_res['walk_back_frames']}")
        return

    if args.validate or (not args.table and not args.all):
        print("\nValidating Guile (Table 19)...")
        guile = extract_fighter(rom, 19)
        guile_res = validate_guile(guile)
        print(f"  Guile Validation: {guile_res['status']} ({guile_res['unique_animations']} unique animations)")

        print("\nValidating Hugo (Table 26)...")
        hugo = extract_fighter(rom, 26)
        hugo_res = validate_hugo(hugo)
        print(f"  Hugo Validation:  {hugo_res['status']} ({hugo_res['unique_animations']} unique animations)")

    if args.all or args.summary:
        print("\nExtracting all 37 fighter tables...")
        fighters = extract_all_fighters(rom)
        print(f"{'Table':<6} {'Name':<26} {'Records':<9} {'Poses':<8} {'Animations':<10}")
        print("-" * 65)
        for t, f_data in fighters.items():
            uniq_anims = len(set(f_data.animations.values()))
            print(f"{t:<6} {f_data.name:<26} {len(f_data.records):<9} {len(f_data.pose_pointers):<8} {uniq_anims:<10}")

        if args.json:
            export_data = {}
            for t, f_data in fighters.items():
                export_data[t] = {
                    'table_id': f_data.table_id,
                    'name': f_data.name,
                    'records_count': len(f_data.records),
                    'poses_count': len(f_data.pose_pointers),
                    'animations_count': len(f_data.animations),
                }
            args.json.write_text(json.dumps(export_data, indent=2))
            print(f"\nExported summary JSON to {args.json}")

    elif args.table is not None:
        print(f"\nExtracting Table {args.table} ({ROSTER_NAMES.get(args.table, 'Unknown')})...")
        fighter = extract_fighter(rom, args.table)
        uniq_anims = len(set(fighter.animations.values()))
        print(f"Extracted {len(fighter.records)} records, {len(fighter.pose_pointers)} poses, {uniq_anims} animations.")


if __name__ == '__main__':
    main()
