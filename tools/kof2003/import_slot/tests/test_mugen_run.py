"""MUGEN runs installed over the dash loop of $023 (spec mugen-run-cycle, tickets 02 and 03).

The MUGEN source lives under private/ (the owner's review data); tests that need it skip without it.
"""
import base64
import json
import sys
from collections import defaultdict
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import kof_compiler as compiler  # noqa: E402
import mugen_run  # noqa: E402
import svc_solo_slice as svc  # noqa: E402
from selection_source import render_frame  # noqa: E402

REVIEW_DATA = ROOT / 'private/work/mugen-svc-visual-review/review-data.json'
needs_source = pytest.mark.skipif(not REVIEW_DATA.exists(), reason='MUGEN review data not found in private/')


def entry(width, height, x, y, pixels, ticks=3):
    return (width, height, x, y, ticks, '', base64.b64encode(bytes(pixels)).decode())


def test_the_two_surplus_indices_follow_the_owner_choice():
    # Ticket 01 Resolution: 48 joins the shade 13 already maps to, and 221 takes the SVC flag index.
    assert mugen_run.INDEX_FIT[48] == mugen_run.INDEX_FIT[13] == 6
    assert mugen_run.INDEX_FIT[221] == mugen_run.INDEX_FIT[6] == 10
    assert mugen_run.INDEX_FIT[0] == 0


def test_an_index_outside_the_fit_is_refused():
    with pytest.raises(ValueError, match='index 99'):
        mugen_run.fit_pose(entry(2, 1, -1, -1, [0, 99]))


def test_a_pose_is_stored_mirrored_on_an_even_grid_with_the_foot_a_pixel_lower():
    # Width 3 at x=-2 mirrors to start at -1 (odd), y=-4 sits one pixel higher than the foot row.
    pose = mugen_run.fit_pose(entry(3, 2, -2, -4, [1, 2, 3, 4, 5, 6]))
    assert (pose.columns, pose.rows) == (1, 1)
    # Grid origin moves one pixel left and one up to keep the offsets even.
    assert (pose.left, pose.top) == (-2, -6)
    image = Image.new('P', (16, 16))
    image.putdata(list(pose.pixels))
    # Mirrored: the first source row [1,2,3] reads [3,2,1] starting one pixel into the grid.
    assert [image.getpixel((x, 1)) for x in range(1, 4)] == [mugen_run.INDEX_FIT[i] for i in (3, 2, 1)]


@needs_source
def test_the_loop_is_eight_poses_with_fifteen_visible_indices():
    run = mugen_run.load_run(REVIEW_DATA)
    assert len(run.poses) == 8
    used = {pixel for pose in run.poses for pixel in pose.pixels} - {0}
    assert used <= set(range(1, 16))
    assert len(used) == 15


@needs_source
def test_every_pose_round_trips_through_native_tiles():
    run = mugen_run.load_run(REVIEW_DATA)
    records = run.records(first_tile=0, palette=0x10)
    for pose, record in zip(run.poses, records):
        picture = render_frame(record, run.tile_data, 0)
        assert picture.size == (pose.columns * 16, pose.rows * 16)
        assert picture.tobytes() == pose.pixels


@needs_source
def test_the_chips_split_the_interleaved_tiles_by_byte_parity():
    run = mugen_run.load_run(REVIEW_DATA)
    odd, even = run.chips()
    assert len(odd) == len(even) == 64 * run.tile_count
    assert bytes(a for pair in zip(odd, even) for a in pair) == run.tile_data


@needs_source
def test_chunli_run_tiles_use_the_same_colour_indices_as_standing_idle_and_walk():
    review = json.loads(REVIEW_DATA.read_text(encoding='utf-8'))
    animation = next(fighter['animation'] for fighter in review if fighter['name'] == 'Chun-Li')
    index_pairs = defaultdict(set)
    # Derive the reference from matching silhouettes in the two games' idle/walk art.
    for action in ('idle', 'walk'):
        for native in animation[action]['s']:
            native_pixels = base64.b64decode(native[6])
            for source in animation[action]['m']:
                if source[:2] != native[:2]:
                    continue
                source_pixels = base64.b64decode(source[6])
                if all(bool(a) == bool(b) for a, b in zip(source_pixels, native_pixels, strict=True)):
                    for a, b in zip(source_pixels, native_pixels, strict=True):
                        index_pairs[a].add(b)
    assert set(index_pairs) == set(range(16))
    assert all(len(matches) == 1 for matches in index_pairs.values())
    reference = {index: next(iter(matches)) for index, matches in index_pairs.items()}
    assert set(reference.values()) == set(range(16))

    run = mugen_run.load_run(REVIEW_DATA, mugen_run.CHUNLI)
    assert len(run.poses) == 6
    assert run.pose_ticks == 4
    tile_data = run.tile_data
    for source, record in zip(animation['run']['m'], run.records(0, mugen_run.RUN_PALETTE), strict=True):
        image = render_frame(record, tile_data, 0)
        pose = image.crop(image.getbbox()).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        assert pose.size == tuple(source[:2])
        expected = bytes(reference[index] for index in base64.b64decode(source[6]))
        assert pose.tobytes() == expected, "Chun-Li run tiles use incorrect palette indices"


def test_chunli_pose_drops_the_foot_two_pixels():
    # Guile drops 1 (top -16 here); Chun-Li's measured drop is 2, padded to the even grid (-18).
    pose = mugen_run.fit_pose(entry(16, 16, -8, -15, [1] * 256), mugen_run.CHUNLI)
    assert (pose.left, pose.top) == (-8, -18)


def test_the_chunli_script_holds_each_pose_four_ticks():
    template = b''.join(svc.encode_step(step) for step in template_steps())
    layers = [(700 + index, index, -index) for index in range(6)]
    steps = svc.decode_script(mugen_run.run_script(template, layers, 4), 0)
    assert [step['duration'] for step in steps] == [4] * 6
    assert [step['layers'] for step in steps] == [[layer] for layer in layers]
    assert steps[0]['command'] == compiler.CMD_VELOCITY_SET
    assert steps[-1]['control_a'] & compiler.END_RESTART
    assert not any(step['control_a'] & compiler.END_RESTART for step in steps[:-1])


def test_records_name_added_space_tiles_and_the_installed_palette_byte():
    pose = mugen_run.fit_pose(entry(16, 16, -8, -15, [1] * 256))
    run = mugen_run.Run((pose,))
    record = run.records(first_tile=0x80000 + 0x1234, palette=0x10)[0]
    assert record[:4] == bytes((0x10, 1, 1, 1))
    assert ((record[5] & 0xF) << 16) | int.from_bytes(record[6:8], 'big') == 0x81234
    assert record[8] == 0x80


def test_layers_name_consecutive_frames_with_no_flip_bits():
    poses = tuple(mugen_run.fit_pose(entry(16, 16, -8, -15, [1] * 256)) for _ in range(3))
    layers = mugen_run.Run(poses).layers(first_frame=700)
    assert [word for word, _, _ in layers] == [700, 701, 702]
    assert all(word & 0x3000 == 0 for word, _, _ in layers)


def template_steps():
    box = bytes((0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
    return [
        {'duration': 5, 'mask': 0, 'flags': bytes(4), 'layers': [(0x001, -20, 56)], 'control_a': 0,
         'control_b': 0, 'boxes': {0: box}, 'sound': None, 'command': compiler.CMD_VELOCITY_SET,
         'operands': compiler.struct_pack_velocity(0x636, 0)},
        {'duration': 5, 'mask': 0, 'flags': bytes(4), 'layers': [(0x002, -20, 56)],
         'control_a': compiler.END_RESTART, 'control_b': 0, 'boxes': {0: box}, 'sound': None,
         'command': 0, 'operands': b''},
    ]


def test_the_script_holds_each_pose_three_ticks_and_keeps_the_dash_motion_and_boxes():
    template = b''.join(svc.encode_step(step) for step in template_steps())
    layers = [(700 + index, index, -index) for index in range(8)]
    steps = svc.decode_script(mugen_run.run_script(template, layers), 0)
    assert [step['duration'] for step in steps] == [3] * 8
    assert [step['layers'] for step in steps] == [[layer] for layer in layers]
    assert steps[0]['command'] == compiler.CMD_VELOCITY_SET
    assert steps[0]['operands'] == compiler.struct_pack_velocity(0x636, 0)
    assert all(step['command'] == 0 for step in steps[1:])
    assert all(step['boxes'] == template_steps()[0]['boxes'] for step in steps)
    assert steps[-1]['control_a'] & compiler.END_RESTART
    assert not any(step['control_a'] & compiler.END_RESTART for step in steps[:-1])


def test_extending_a_frame_directory_appends_records_without_moving_the_others():
    directory = bytearray(2 * svc.FRAME_ENTRIES)
    directory[0:2] = svc.FRAME_ENTRIES.to_bytes(2, 'big')
    directory += b'\x10\x01\x01\x01\x00\x08\x00\x00\x80\x00'
    before = bytes(directory)
    extended = mugen_run.extend_frames(directory, 5, [b'\xAA' * 8, b'\xBB' * 9])
    assert extended[:10] == before[:10]
    assert extended[2 * svc.FRAME_ENTRIES:len(before)] == before[2 * svc.FRAME_ENTRIES:]
    first, second = (2 * svc.word(extended, 2 * frame) for frame in (5, 6))
    assert extended[first:first + 8] == b'\xAA' * 8
    assert extended[second:second + 9] == b'\xBB' * 9
    assert first % 2 == second % 2 == 0


def test_first_free_frame_follows_the_last_used_entry():
    directory = bytearray(2 * svc.FRAME_ENTRIES)
    directory[0:2] = svc.FRAME_ENTRIES.to_bytes(2, 'big')
    head = svc.FRAME_ENTRIES
    directory[2:4] = (head + 5).to_bytes(2, 'big')   # frame 1 used
    directory[4:6] = (head + 9).to_bytes(2, 'big')   # frame 2 used
    assert mugen_run.first_free_frame(directory) == 3
    empty = bytearray(2 * svc.FRAME_ENTRIES)
    empty[0:2] = svc.FRAME_ENTRIES.to_bytes(2, 'big')
    assert mugen_run.first_free_frame(empty) == 1


def test_a_frame_number_already_in_use_is_refused():
    directory = bytearray(2 * svc.FRAME_ENTRIES)
    directory[0:2] = svc.FRAME_ENTRIES.to_bytes(2, 'big')
    directory[10:12] = (svc.FRAME_ENTRIES + 7).to_bytes(2, 'big')
    with pytest.raises(ValueError, match='frame 5'):
        mugen_run.extend_frames(directory, 5, [b'\xAA' * 8])
