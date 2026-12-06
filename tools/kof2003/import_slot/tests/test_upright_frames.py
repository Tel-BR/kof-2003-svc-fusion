"""Upright frames: the importer never hands KOF a frame word with the upside-down bit.

KOF 2003 culls an object from its unflipped box ($0F809A tests only the object's own flip), so a
pose drawn upside down through frame-word bit 13 vanishes once the camera rises. The converter
instead stores those poses already upside down: each column's rows reversed and every tile flipped
through the record's attribute nibble (the tile writers OR it into each tile's attribute word).
All frame data here is invented.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kof_compiler as C  # noqa: E402
import relocate_frames as R  # noqa: E402
import svc_extract as E  # noqa: E402
import svc_solo_slice as S  # noqa: E402
from test_svc_solo_slice import svc_with_poses  # noqa: E402


def test_a_byte_mask_record_comes_back_with_rows_reversed_and_the_tiles_flipped():
    # Format 1: 2 columns x 3 rows, consecutive tiles from $41234; column 0 draws rows 0-1,
    # column 1 draws rows 1-2.
    record = bytes.fromhex('1001 0203 0004 1234 C0 60')
    assert R.upright_frame(record) == bytes.fromhex('1008 0203 0042 60C0 1235 1234 1237 1236')


def test_tall_records_keep_word_masks_and_the_other_attribute_bits():
    # Format 7: 1 column x 10 rows drawing rows 0-1; attribute nibble 4 (not a flip) must stay.
    record = bytes.fromhex('1007 010A 0034 C000 0001 0002')
    assert R.upright_frame(record) == bytes.fromhex('1007 010A 0036 00C0 0002 0001')


def test_a_record_already_upside_down_comes_back_upright_and_full_records_gain_masks():
    assert R.upright_frame(bytes.fromhex('1008 0102 0052 C000 0011 0010')) == \
        bytes.fromhex('1008 0102 0050 C000 0010 0011')
    assert R.upright_frame(bytes.fromhex('1003 0102 0050 0010 0011')) == \
        bytes.fromhex('1008 0102 0052 C000 0011 0010')


def test_records_with_an_attribute_per_tile_flip_each_tile_and_stay_explicit():
    # Format 6: 1 column x 2 rows; tile $41234 (attribute 0) over tile $55678 (attribute 1).
    record = bytes.fromhex('1006 0102 C000 1234 40 51 5678')
    assert R.upright_frame(record) == bytes.fromhex('1006 0102 C000 5678 53 42 1234')
    # Format 2 draws every cell; it gains masks the same way.
    assert R.upright_frame(bytes.fromhex('1002 0102 1234 40 51 5678')) == \
        bytes.fromhex('1006 0102 C000 5678 53 42 1234')


def test_records_the_rule_cannot_express_are_refused():
    with pytest.raises(ValueError, match='page'):  # $4FFFF then $50000
        R.upright_frame(bytes.fromhex('1001 0102 0004 FFFF C0 00'))


def fighter(records, pose_count=5, rows=4):
    return E.FighterData(table_id=99, name='Test', record_table_cpu=0, record_table_file=0,
                         records=records, pose_pointers=list(range(pose_count)),
                         pose_rows=[rows] * pose_count)


def pose(index, number, *, h=False, v=False, y=-100):
    return E.PoseRecord(index=index, cpu_addr=0x200000 + 6 * index, file_offset=6 * index, x=-20, y=y,
                        pose_num=number, chain_layer=False, v_flip=v, h_flip=h, raw_hex='')


def test_upside_down_poses_get_frames_after_the_blank_in_pose_order():
    records = [pose(0, 4, v=True), pose(1, 1), pose(2, 2, v=True), pose(3, 4, v=True, h=True)]
    assert E.upright_frames(fighter(records)) == {2: 6, 4: 7}  # 5 poses, blank frame 5


def test_frame_directory_places_each_upright_record_at_its_frame():
    svc, _ = svc_with_poses()
    directory, poses, _ = S.build_frame_directory(svc, 19, upright={1: 3})
    offsets = [2 * S.word(directory, 2 * k) for k in range(S.FRAME_ENTRIES)]
    # Pose 1 is FRAME (2 x 2 full, tiles $42B70-$42B73); upright, moved to the Added Space.
    assert S.frame_tiles(directory, offsets[3]) == [0xC2B71, 0xC2B70, 0xC2B73, 0xC2B72]
    assert directory[offsets[3] + 5] & 0x02
    assert S.frame_tiles(directory, offsets[1]) == [0xC2B70, 0xC2B71, 0xC2B72, 0xC2B73]
    assert set(offsets[4:]) == {offsets[0]}
    with pytest.raises(ValueError, match='frame'):
        S.build_frame_directory(svc, 19, upright={1: poses})  # the blank frame's number


def test_steps_show_upside_down_poses_through_upright_frames_mirrored_about_their_height():
    """No step carries frame-word bit 13; the mirror bit 12 still passes through.

    KOF draws an upside-down frame (rows x 16 px tall) at rows x 16 - y + 1 below its offset y, so
    the upright frame's SVC offset becomes -(rows x 16 + y + 1) before halving.
    """
    records = [pose(0, 0), pose(1, 1, h=True), pose(2, 2, v=True, y=33), pose(3, 3, h=True, v=True, y=33)]
    anim = E.Animation(anim_id=0x08, script_index=1, cpu_addr=0x220000, file_offset=0, is_hold=True)
    anim.steps = [E.ScriptStep(step_index=i, cpu_addr=0x220000 + 6 * i, file_offset=6 * i, is_frame=True,
                               duration_frames=2, record_index=i) for i in range(4)]
    anim.steps.append(E.ScriptStep(step_index=4, cpu_addr=0x220018, file_offset=24, is_frame=False,
                                   opcode=E.OP_HOLD))
    shown = fighter(records, rows=6)
    shown.animations = {0x08: anim}
    steps = S.decode_script(C.compile_animation_to_step_script(anim, shown, action_id=0x008, loop=False), 0)
    assert [step['layers'][0] for step in steps] == [
        (0, -10, 50), (0x1000 | 1, -10, 50), (6, -10, 65), (0x1000 | 7, -10, 65)]
