"""The MUGEN runs for the Rehearsal (spec mugen-run-cycle, tickets 02 and 03).

Upright MUGEN poses replace the SVC dash loop of $023 (action $045): Guile's eight (3 ticks each)
and Chun-Li's six (4 ticks each), both filling KOF 2003's 24-frame loop. The start and stop actions
keep the SVC dash, the speed stays KOF 2003's, and the step script reuses the dash's boxes. The
source is the owner's review data under private/; nothing derived from it is versioned.

Each pose is stored mirrored, as the SVC art faces left, on an even grid so the layer offsets
halve exactly. Its frame is a native format 1 record over consecutive Added Space tiles, with the
foot a measured pixel drop below the donor's (Guile 1, Chun-Li 2, against the SVC idle).
"""
import base64
import json
from pathlib import Path
from typing import NamedTuple

from PIL import Image

import kof_compiler as compiler
import svc_solo_slice as svc
from selection_source import encode_tiles

POSE_TICKS = 3
MAX_ROWS = 8
# Slot 0 (frame palette offset $10), the Standing Idle slot Color Edit edits, so the run draws
# with the same palette as the idle and walk and the saved C/D variants reach it.
RUN_PALETTE = 0x10
# MUGEN palette index -> SVC index. Ticket 01 Resolution: 48 joins 13 (SVC 6) as in the idle and
# walk, and 221, the flag stripe, takes MUGEN 6 (SVC 10), the shade that carries it in the SVC.
INDEX_FIT = {**dict(enumerate((0, 1, 2, 3, 4, 5, 10, 9, 11, 12, 13, 14, 15, 6, 7, 8))), 48: 6, 221: 10}


class Spec(NamedTuple):
    name: str          # the review data's fighter name
    index_fit: dict    # MUGEN palette index -> SVC index
    pose_ticks: int    # frames each pose holds in the 24-frame KOF loop
    foot_drop: int     # pixels the MUGEN foot sits below the SVC donor's


GUILE = Spec('Guile', INDEX_FIT, 3, 1)
# Matching SVC and MUGEN idle/walk silhouettes gives the SVC index for each MUGEN shade.
CHUNLI = Spec('Chun-Li', dict(enumerate((0, 14, 13, 12, 9, 8, 7, 11, 10, 15, 6, 5, 4, 3, 2, 1))), 4, 2)


class Pose(NamedTuple):
    columns: int
    rows: int
    left: int      # grid origin in pixels from the object origin, even
    top: int
    pixels: bytes  # the whole grid, SVC indices, row by row


def source_poses(review_data, name='Guile'):
    """The fighter's run poses as the review data lists them: (width, height, x, y, ticks, _, base64)."""
    data = json.loads(Path(review_data).read_text(encoding='utf-8'))
    fighter = next(item for item in data if item['name'] == name)
    return [tuple(pose) for pose in fighter['animation']['run']['m']]


def fit_pose(source, spec=GUILE):
    """Fit one MUGEN pose into the SVC palette and onto a whole-tile grid."""
    width, height, x, y, _, _, raw = source
    original = base64.b64decode(raw, validate=True)
    if len(original) != width * height:
        raise ValueError(f'pose {width}x{height} carries {len(original)} pixels')
    unknown = sorted(set(original) - set(spec.index_fit))
    if unknown:
        raise ValueError(f'MUGEN index {unknown[0]} has no SVC index')
    image = Image.frombytes('P', (width, height), bytes(spec.index_fit[index] for index in original))
    left, top = -x - width, y - spec.foot_drop
    pad_x, pad_y = left % 2, top % 2
    columns, rows = (width + pad_x + 15) // 16, (height + pad_y + 15) // 16
    if rows > MAX_ROWS:
        raise ValueError(f'pose is {rows} tiles tall; a record holds {MAX_ROWS}')
    grid = Image.new('P', (columns * 16, rows * 16))
    grid.paste(image.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (pad_x, pad_y))
    return Pose(columns, rows, left - pad_x, top - pad_y, grid.tobytes())


class Run(NamedTuple):
    poses: tuple
    pose_ticks: int = POSE_TICKS

    @property
    def tile_offsets(self):
        offsets, total = [], 0
        for pose in self.poses:
            offsets.append(total)
            total += pose.columns * pose.rows
        return offsets

    @property
    def tile_count(self):
        return sum(pose.columns * pose.rows for pose in self.poses)

    @property
    def tile_data(self):
        return b''.join(encode_tiles(Image.frombytes('P', (pose.columns * 16, pose.rows * 16), pose.pixels))
                        for pose in self.poses)

    def chips(self):
        """The odd and even graphics chips: the interleaved tile bytes alternate between them."""
        data = self.tile_data
        return data[0::2], data[1::2]

    def records(self, first_tile, palette):
        """Native format 1 frame records; first_tile is the number the frames draw for tile 0."""
        records = []
        for pose, offset in zip(self.poses, self.tile_offsets):
            tile = first_tile + offset
            mask = (0xFF << (8 - pose.rows)) & 0xFF
            records.append(bytes((palette, 1, pose.columns, pose.rows, tile >> 20, (tile >> 16) & 0xF))
                           + (tile & 0xFFFF).to_bytes(2, 'big') + bytes((mask,)) * pose.columns)
        return records

    def layers(self, first_frame):
        """One (frame word, x, y) layer per pose, in KOF's 2-pixel units, never flipped."""
        return [(first_frame + index, *compiler.normalize_displacement(pose.left, pose.top))
                for index, pose in enumerate(self.poses)]


def load_run(review_data, spec=GUILE):
    return Run(tuple(fit_pose(source, spec) for source in source_poses(review_data, spec.name)),
               spec.pose_ticks)


def run_script(template, layers, pose_ticks=POSE_TICKS):
    """The $045 script: one step per layer held pose_ticks, with the template's boxes and motion.

    template is the compiled SVC dash loop; its first step carries the run velocity command.
    """
    first = svc.decode_script(template, 0)[0]
    steps = []
    for index, layer in enumerate(layers):
        step = dict(first, layers=[layer], duration=pose_ticks, sound=None,
                    control_a=first['control_a'] & ~(compiler.END_RESTART | compiler.END_HOLD))
        if index:
            step.update(command=compiler.CMD_NONE, operands=b'')
        steps.append(step)
    steps[-1]['control_a'] |= compiler.END_RESTART
    return b''.join(svc.encode_step(step) for step in steps)


def first_free_frame(directory):
    """The first frame number after every used entry, where new records can append."""
    head = svc.word(directory, 0)
    used = [number for number in range(1, svc.FRAME_ENTRIES)
            if svc.word(directory, 2 * number) not in (0, head)]
    return max(used) + 1 if used else 1


def extend_frames(directory, first_frame, records):
    """Append frame records to a frame directory under consecutive new frame numbers."""
    directory = bytearray(directory)
    head = svc.word(directory, 0)
    for number in range(first_frame, first_frame + len(records)):
        if svc.word(directory, 2 * number) not in (0, head):
            raise ValueError(f'frame {number} is already in use')
    for number, record in enumerate(records, start=first_frame):
        if len(directory) % 2:
            directory.append(0)
        directory[2 * number:2 * number + 2] = (len(directory) // 2).to_bytes(2, 'big')
        directory += record
    return bytes(directory)
