"""A donor animation read from another SVC pose table (specials ticket 03, plan v2 step 5).

Chun-Li's Kikoken bursts in animation $0A2 of table $25, not of her own table. The extractor caps tables of
36 and above at 1000 records, so the donor's records are read directly here. The donor's frames and tiles are
copied after the fighter's own: the tiles are packed (only the ones the frames draw), the frames are remapped
onto the packed numbers and appended to the frame directory, and the animation is compiled from a fighter view
whose records name the new frames.
"""
import dataclasses
from typing import NamedTuple

import relocate_frames
import svc_extract
import svc_solo_slice as svc

TILE_BYTES = 64


class Borrowed(NamedTuple):
    table: int
    animation: svc_extract.Animation
    records: tuple          # (record index, PoseRecord) for every frame step, in step order
    poses: tuple            # distinct pose numbers, in order of first use
    frames: tuple           # the donor's native frame record of each pose (donor tile numbers)
    tiles: tuple            # the donor tile numbers the frames draw, sorted

    @property
    def tile_count(self):
        return len(self.tiles)


def load(program, table, animation_id):
    """Read animation `animation_id` of SVC table `table` with its records, frames and tiles."""
    fighter = svc_extract.extract_fighter(program, table)
    animation = fighter.animations.get(animation_id)
    if animation is None:
        raise ValueError(f'SVC table ${table:02X} has no animation ${animation_id:03X}')
    pose_table, pointers, block = svc.svc_pose_table(program, table)
    starts = sorted(set(pointers)) + [pose_table]
    records, poses = [], []
    for step in animation.steps:
        if not step.is_frame:
            continue
        at = fighter.record_table_file + 6 * step.record_index
        word = svc_extract.read_u16(program, at + 4)
        record = svc_extract.PoseRecord(
            index=step.record_index, cpu_addr=fighter.record_table_cpu + 6 * step.record_index, file_offset=at,
            x=svc_extract.read_s16(program, at), y=svc_extract.read_s16(program, at + 2),
            pose_num=word & svc_extract.POSE_NUM_MASK, chain_layer=bool(word & svc_extract.FLAG_CHAIN_LAYER),
            v_flip=bool(word & svc_extract.FLAG_FLIP_V), h_flip=bool(word & svc_extract.FLAG_FLIP_H),
            raw_hex=program[at:at + 6].hex())
        if record.chain_layer or record.v_flip or record.h_flip:
            raise ValueError(f'table ${table:02X} record {step.record_index}: chained or flipped layers are not borrowed')
        if record.pose_num >= len(pointers):
            raise ValueError(f'table ${table:02X} record {step.record_index}: pose {record.pose_num} is not in its pose table')
        records.append((step.record_index, record))
        if record.pose_num not in poses:
            poses.append(record.pose_num)
    if not records:
        raise ValueError(f'SVC table ${table:02X} animation ${animation_id:03X} draws no frame')
    frames = tuple(program[pointers[number]:starts[starts.index(pointers[number]) + 1]] for number in poses)
    tiles = tuple(sorted({tile for number in poses for tile in svc.frame_tiles(program, pointers[number])}))
    return Borrowed(table, animation, tuple(records), tuple(poses), frames, tiles)


def tile_chips(borrowed, pairs):
    """The odd and even chip bytes of the packed tiles; `pairs` maps a zero-based SVC pair to its two chip paths."""
    chips = {}
    odd, even = bytearray(), bytearray()
    for tile in borrowed.tiles:
        pair, local = divmod(tile, svc.SVC_PAIR_TILES)
        if pair not in pairs:
            raise ValueError(f'tile ${tile:05X} is in graphics pair {pair}, which was not supplied')
        if pair not in chips:
            chips[pair] = tuple(path.read_bytes() for path in pairs[pair])
            if any(len(chip) != svc.SVC_PAIR_TILES * TILE_BYTES for chip in chips[pair]):
                raise ValueError(f'graphics pair {pair}: unexpected chip size')
        odd += chips[pair][0][local * TILE_BYTES:(local + 1) * TILE_BYTES]
        even += chips[pair][1][local * TILE_BYTES:(local + 1) * TILE_BYTES]
    return bytes(odd), bytes(even)


def frame_records(borrowed, first_tile):
    """The donor's frames with their tiles renumbered onto the packed run that starts at `first_tile`."""
    packed = {tile: first_tile + index for index, tile in enumerate(borrowed.tiles)}
    return [relocate_frames.remap_frame(record, lambda _index, tile: packed[tile]) for record in borrowed.frames]


def fighter_view(fighter, borrowed, animation_id, first_frame):
    """`fighter` with only the donor animation (under `animation_id`) and records that name the appended frames.

    Record numbers belong to a table, so the view keeps none of the fighter's own: it exists to compile this
    one animation."""
    filler = dataclasses.replace(borrowed.records[0][1], pose_num=first_frame)   # unreferenced numbers
    records = [filler] * (max(index for index, _ in borrowed.records) + 1)
    for index, donor in borrowed.records:
        records[index] = dataclasses.replace(donor, pose_num=first_frame + borrowed.poses.index(donor.pose_num))
    return dataclasses.replace(fighter, records=records, animations={animation_id: borrowed.animation})
