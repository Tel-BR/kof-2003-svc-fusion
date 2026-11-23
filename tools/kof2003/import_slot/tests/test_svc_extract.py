"""Unit and integration tests for tools/kof2003/import_slot/svc_extract.py."""

import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import svc_extract as E
ROM_PATH = ROOT / 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'


# -----------------------------------------------------------------------------
# Unit Tests (Synthetic Data / No Private Assets Required)
# -----------------------------------------------------------------------------
def test_unswap_bytes():
    raw = bytes([0x12, 0x34, 0x56, 0x78])
    unswapped = E.unswap(raw)
    assert unswapped == bytes([0x34, 0x12, 0x78, 0x56])


def test_parse_record_structure():
    # Record: X = -40 (0xFFD8), Y = -111 (0xFF91), pose_word = 0x2005 (pose 5, chain layer bit 13 set)
    record_bytes = bytes.fromhex('ffd8 ff91 2005')
    rom = bytearray(0x600000)

    # Place pointer to record table at SVC_RECORDS_TABLE_LIST + 0 * 4
    rom[E.SVC_RECORDS_TABLE_LIST:E.SVC_RECORDS_TABLE_LIST + 4] = (0x230000).to_bytes(4, 'big')
    # Next table at 0x230006 (1 record)
    rom[E.SVC_RECORDS_TABLE_LIST + 4:E.SVC_RECORDS_TABLE_LIST + 8] = (0x230006).to_bytes(4, 'big')

    file_offset = 0x230000 + E.BANK_3_OFFSET
    rom[file_offset:file_offset + 6] = record_bytes

    cpu, f_offset, records = E.parse_records_table(bytes(rom), 0)
    assert cpu == 0x230000
    assert len(records) == 1
    rec = records[0]
    assert rec.x == -40
    assert rec.y == -111
    assert rec.pose_num == 5
    assert rec.chain_layer is True
    assert rec.v_flip is False
    assert rec.h_flip is False


def test_parse_record_flip_flags():
    # Pose word with V flip (0x4000) and H flip (0x8000) -> 0xC00A (pose 10)
    record_bytes = bytes.fromhex('0010 0020 c00a')
    rom = bytearray(0x600000)
    rom[E.SVC_RECORDS_TABLE_LIST:E.SVC_RECORDS_TABLE_LIST + 4] = (0x230000).to_bytes(4, 'big')
    rom[E.SVC_RECORDS_TABLE_LIST + 4:E.SVC_RECORDS_TABLE_LIST + 8] = (0x230006).to_bytes(4, 'big')
    file_offset = 0x230000 + E.BANK_3_OFFSET
    rom[file_offset:file_offset + 6] = record_bytes

    _, _, records = E.parse_records_table(bytes(rom), 0)
    rec = records[0]
    assert rec.x == 16
    assert rec.y == 32
    assert rec.pose_num == 10
    assert rec.chain_layer is False
    assert rec.v_flip is True
    assert rec.h_flip is True


def test_parse_collision_box():
    # Raw box bytes: 0xFD, 0x05 (slot 1, kind 1), x=-4 (0xFC), y=-46 (0xD2), w=12 (0x0C), h=12 (0x0C)
    raw = bytes.fromhex('fd 05 fc d2 0c 0c')
    box = E.CollisionBox.from_bytes(slot=1, b=raw)
    assert box.slot == 1
    assert box.kind == 1  # (0x05 & 0xFC) >> 2 = 1
    assert box.x == -4
    assert box.y == -46
    assert box.w == 12
    assert box.h == 12


def test_parse_animation_script_opcodes():
    # Construct a synthetic script with:
    # Step 0: Collision Box (0xFD)
    # Step 1: Sound Trigger (0xFC, sound 0x404D)
    # Step 2: Velocity displacement (0xFB, dx = 5)
    # Step 3: Spawn child object (0xFA, subtype=1, rel_x=10, rel_y=20)
    # Step 4: Display frame (duration_raw = 4 -> 5 frames, rec_idx = 7)
    # Step 5: End Hold (0xFE)
    script_bytes = (
        bytes.fromhex('fd 05 fc d2 0c 0c') +
        bytes.fromhex('fc 00 40 4d 00 00') +
        bytes.fromhex('fb 00 00 05 00 00') +
        bytes.fromhex('fa 01 00 0a 00 14') +
        bytes.fromhex('04 00 00 07 06 00') +
        bytes.fromhex('fe 00 00 00 00 00')
    )

    rom = bytearray(0x500000)
    file_offset = 0x410000
    rom[file_offset:file_offset + len(script_bytes)] = script_bytes

    anim = E.parse_animation_script(
        rom=bytes(rom),
        script_cpu_addr=0x210000,
        script_file_offset=file_offset,
        anim_id=0x10,
        script_index=3,
    )

    assert anim.anim_id == 0x10
    assert anim.script_index == 3
    assert len(anim.steps) == 6
    assert anim.frames_count == 1
    assert anim.total_duration_frames == 5
    assert anim.is_hold is True
    assert anim.is_loop is False
    assert anim.end_opcode == E.OP_HOLD

    # Verify individual step details
    assert anim.steps[0].opcode == E.OP_BOX
    assert anim.steps[0].box.slot == 1
    assert anim.steps[1].opcode == E.OP_SOUND
    assert anim.steps[1].sound_id == 0x404D
    assert anim.steps[2].opcode == E.OP_VELOCITY
    assert anim.steps[2].velocity_dx == 5
    assert anim.steps[3].opcode == E.OP_SPAWN
    assert anim.steps[3].child_spawn == {'subtype': 1, 'rel_x': 10, 'rel_y': 20}
    assert anim.steps[4].is_frame is True
    assert anim.steps[4].duration_raw == 4
    assert anim.steps[4].duration_frames == 5
    assert anim.steps[4].record_index == 7


def test_parse_animation_script_loop():
    # Script with 2 frames ending in 0xFF (Loop)
    script_bytes = (
        bytes.fromhex('02 00 00 01 00 00') +  # duration 3 (raw 2)
        bytes.fromhex('03 00 00 02 00 00') +  # duration 4 (raw 3)
        bytes.fromhex('ff 00 00 00 00 00')
    )

    rom = bytearray(0x500000)
    file_offset = 0x420000
    rom[file_offset:file_offset + len(script_bytes)] = script_bytes

    anim = E.parse_animation_script(
        rom=bytes(rom),
        script_cpu_addr=0x220000,
        script_file_offset=file_offset,
        anim_id=0,
        script_index=0,
    )

    assert anim.frames_count == 2
    assert anim.total_duration_frames == 7
    assert anim.is_loop is True
    assert anim.is_hold is False
    assert anim.end_opcode == E.OP_LOOP


# -----------------------------------------------------------------------------
# Integration Tests against Decrypted ROM (Private Assets)
# -----------------------------------------------------------------------------
@pytest.mark.skipif(not ROM_PATH.exists(), reason="Decrypted SVC Chaos ROM (maincpu.bin) not found")
def test_guile_extraction_and_validation():
    rom = E.load_svc_rom(ROM_PATH)
    guile = E.extract_fighter(rom, 19)
    result = E.validate_guile(guile)
    assert result['status'] == 'PASS'
    assert result['table_id'] == 19
    assert result['fighter'] == 'Guile'
    assert result['idle_frames'] == 8
    assert result['walk_fwd_frames'] == 6
    assert result['walk_back_frames'] == 6
    assert result['records_count'] == 1688
    assert result['unique_animations'] == 343


@pytest.mark.skipif(not ROM_PATH.exists(), reason="Decrypted SVC Chaos ROM (maincpu.bin) not found")
def test_hugo_extraction_and_validation():
    rom = E.load_svc_rom(ROM_PATH)
    hugo = E.extract_fighter(rom, 26)
    result = E.validate_hugo(hugo)
    assert result['status'] == 'PASS'
    assert result['table_id'] == 26
    assert result['fighter'] == 'Hugo'
    assert result['idle_frames'] == 20
    assert result['walk_fwd_frames'] == 14
    assert result['walk_back_frames'] == 14
    assert result['records_count'] == 2072
    assert result['unique_animations'] == 350


@pytest.mark.skipif(not ROM_PATH.exists(), reason="Decrypted SVC Chaos ROM (maincpu.bin) not found")
def test_all_37_tables_extract_without_errors():
    rom = E.load_svc_rom(ROM_PATH)
    fighters = E.extract_all_fighters(rom)
    assert len(fighters) == 37

    for t in range(37):
        f = fighters[t]
        assert f.table_id == t
        assert len(f.records) > 0
        assert len(f.pose_pointers) > 0
        assert len(f.animations) > 50
