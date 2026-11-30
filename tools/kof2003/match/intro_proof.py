"""Capture the three Pre-fight & Intro proofs from private candidate replays."""

import argparse
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from match.input_script import parse
from match.probe_log import read_log
from match.run import REPLAY_LUA, ROOT, run_mame, run_native, shot_name

PRIVATE = ROOT / "private"
TEAMS = {0x30: (0x30, 0x31, 0x32), 0x31: (0x31, 0x32, 0x30), 0x32: (0x32, 0x30, 0x31)}
P1_OBJECT = 0x101080
INTRO_STATE_ACTION = 0x00C00370
LEADER_BIT = 1 << 3
ORDER_SELECT_SCENE = 0x12
TIMEOUT = 120
MAME_OFFSET = 2
# Teams, leader slot, combat release, P1 object and Order Select presentation state.
PROBES = ("0x107d0c:4,0x107d12:4,0x107d18:1,0x107d60:1,0x107d1c:4,"
          "0x10109e:2,0x1010a0:4,0x1010e4:2,0x1011dd:1,0x1087bb:1")


def team_ids(packed):
    return tuple(packed >> shift & 0x3F for shift in (24, 16, 8))


# Note on +$15D (0x1011DD): The leader combat flag (bit 3) is set by subroutine
# 0x0232FA when a move script step executes opcode 0xF0 (e.g. Leader Desperation
# Moves). During standing neutral and round intro, opcode 0xF0 is not executed,
# so +$15D remains 0x00. Runtime leader status is established via leader_slot ($107D18),
# the ordered team ($107D12), and the verified HUD leader highlight on the life bar.
class Frame(NamedTuple):
    selected: int
    ordered: int
    leader_slot: int
    combat_released: int
    active_object: int
    fighter: int
    state_action: int
    pose: int
    flags: int
    order_scene: int

    def leads(self, fighter):
        return (self.active_object == P1_OBJECT and self.fighter == fighter and self.leader_slot == 0
                and team_ids(self.ordered) == TEAMS[fighter])


def clean_native_run(command, stream, env):
    environment = {key: value for key, value in env.items() if not key.startswith("KOF_REHEARSAL_")}
    subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=environment,
                   timeout=TIMEOUT, check=True)


def replay(candidate, script, frames, shots, out, backend):
    log = out / "probe.tsv"
    first = 0
    if backend == "native":
        run_native(script, frames, shots, out, player=candidate / "build" / "KOF 2003.exe",
                   rom_path=candidate / "roms", runner=clean_native_run, verify=False,
                   environment={"KOF_NATIVE_PROBE": PROBES, "KOF_NATIVE_PROBE_LOG": str(log),
                                "KOF_NATIVE_PROBE_FIRST": "0"})
    else:
        first = MAME_OFFSET
        roms = f"{candidate / 'mame-roms'};{PRIVATE / 'bios'}"
        run_mame(parse(script.read_text(encoding="utf-8")), frames - 1, shots, out,
                 lua=REPLAY_LUA.with_name("probe.lua"), rom_path=roms, timeout=TIMEOUT,
                 environment={"REPLAY_LUA": str(REPLAY_LUA), "REPLAY_OFFSET": str(first),
                              "PROBE_ADDRESSES": PROBES, "PROBE_LOG": str(log), "PROBE_FIRST": "0",
                              "DUMP_FRAMES": "", "DUMP_OUT": ""})
    if not log.is_file():
        raise ValueError(f"{script.name}: missing probe log. Use a probe-enabled runtime.")
    values = read_log(log.read_text(), len(Frame._fields))
    if list(values) != list(range(first, frames)):
        raise ValueError(f"{script.name}: incomplete probe log")
    return {frame: Frame(*(int(value, 16) for value in row)) for frame, row in values.items()}


def match_frames(rows, fighter):
    intro = [frame for frame, row in rows.items()
             if row.leads(fighter) and not row.combat_released
             and row.state_action == INTRO_STATE_ACTION]
    if not intro or len({rows[frame].pose for frame in intro}) < 2:
        raise ValueError(f"fighter ${fighter:02X}: no advancing leader intro in state $0C0")
    first, last = intro[0], intro[-1]
    if len(intro) != last - first + 1:
        raise ValueError(f"fighter ${fighter:02X}: no contiguous intro in state $0C0")
    neutral_frames = [frame for frame in range(last + 1, max(rows) + 1)
                      if rows.get(frame) and rows[frame].leads(fighter)
                      and rows[frame].combat_released and rows[frame].state_action == 0]
    if not neutral_frames or neutral_frames[0] != last + 1:
        raise ValueError(f"fighter ${fighter:02X}: no contiguous intro followed by neutral at release")
    # Avoid the ~30-frame initial fade-in from black during real matches.
    intro_shot = min(first + 38, last - 1) if last - first > 40 else first + 1
    # Sample a frame after release where the fix-layer HUD has appeared.
    hud_shot = neutral_frames[min(4, len(neutral_frames) - 1)]
    return intro_shot, hud_shot


def verify_hud_plate(image, fighter):
    """Verify that the in-match HUD name plate and leader highlight are rendered."""
    offset = 8 if image.width == 304 else 0
    tip = [image.getpixel((x - offset, 19)) for x in (18, 19, 20)]
    if not all(pixel == (255, 255, 255) for pixel in tip):
        raise ValueError(f"fighter ${fighter:02X}: missing leader life-bar highlight in HUD proof")
    plate_white = sum(1 for y in range(40, 48) for x in range(26 - offset, 82 - offset)
                      if image.getpixel((x, y)) == (255, 255, 255))
    if plate_white < 20:
        raise ValueError(f"fighter ${fighter:02X}: no HUD name plate present in proof capture")


def read_png(out, frame):
    name = shot_name(frame)
    path = out / name
    if not path.is_file():
        path = out / "kof2003" / name
    try:
        with Image.open(path, formats=["PNG"]) as image:
            if image.size not in ((304, 224), (320, 224)):
                raise ValueError(f"unexpected size {image.size}")
            image.verify()
        with Image.open(path, formats=["PNG"]) as image:
            rgb = image.convert("RGB")
        if all(low == high for low, high in rgb.getextrema()):
            raise ValueError("single-colour frame")
        return rgb
    except (OSError, SyntaxError, ValueError) as error:
        raise ValueError(f"invalid proof PNG {path.name}: {error}") from error


def save_panels(panels, path):
    image = Image.new("RGB", (sum(panel.width for panel in panels), panels[0].height))
    left = 0
    for panel in panels:
        image.paste(panel, (left, 0))
        left += panel.width
    image.save(path)


def capture(candidate, scripts, frames, order_frame, output, backend):
    with TemporaryDirectory(prefix=".intro-proof-", dir=candidate) as directory:
        work = Path(directory)
        publish = work / "proof"
        publish.mkdir()
        hud_panels, intro_panels = [], []
        for fighter, script in scripts.items():
            rows = replay(candidate, script, frames, [], work / f"{fighter:02x}-probe", backend)
            intro, hud = match_frames(rows, fighter)
            shots = [intro, hud]
            if fighter == 0x30:
                order = rows.get(order_frame)
                if (order is None or order.order_scene != ORDER_SELECT_SCENE
                        or order_frame >= intro or order.combat_released
                        or team_ids(order.selected) != TEAMS[fighter]
                        or team_ids(order.ordered)[0] != fighter or order.leader_slot != 0):
                    raise ValueError(f"frame {order_frame}: expected Order Select with the selected trio"
                                     " and Guile confirmed as the first leader")
                shots.insert(0, order_frame)
            out = work / f"{fighter:02x}-capture"
            if replay(candidate, script, frames, shots, out, backend) != rows:
                raise ValueError(f"{script.name}: probe replay diverged during capture")
            if fighter == 0x30:
                read_png(out, order_frame).save(publish / "order-select-leader.png")
            intro_panels.append(read_png(out, intro))
            hud_image = read_png(out, hud)
            verify_hud_plate(hud_image, fighter)
            hud_panels.append(hud_image)
            print(f"${fighter:02X}: intro frame {intro}, HUD frame {hud}")
        save_panels(hud_panels, publish / "match-hud-plates.png")
        save_panels(intro_panels, publish / "round-intro-poses.png")
        publish.rename(output)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--backend", choices=("native", "mame"), default="native",
                        help="use MAME only with a compatible machine and archive")
    parser.add_argument("--frames", type=int, default=6500)
    parser.add_argument("--order-frame", type=int, required=True,
                        help="frame in round-intro-30.txt after the first Order Select confirmation")
    args = parser.parse_args(argv)
    candidate = args.candidate.resolve()
    output = candidate / f"proof-intro-{args.backend}"
    scripts = {fighter: candidate / f"round-intro-{fighter:02x}.txt" for fighter in TEAMS}
    if not candidate.is_relative_to(PRIVATE.resolve()) or candidate == PRIVATE.resolve():
        parser.error("candidate must be under private/")
    if not 0 <= args.order_frame < args.frames:
        parser.error("the Order Select frame must be inside the replay")
    if output.exists():
        parser.error(f"proof directory already exists: {output}")
    required = list(scripts.values())
    if args.backend == "native":
        required.append(candidate / "build" / "KOF 2003.exe")
        if not (candidate / "roms").is_dir():
            parser.error(f"missing native ROM directory in {candidate}")
    else:
        required.append(candidate / "mame-roms" / "kof2003.zip")
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        parser.error("missing candidate files: " + ", ".join(missing))
    try:
        capture(candidate, scripts, args.frames, args.order_frame, output, args.backend)
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Order Select frame {args.order_frame}. Visual inspection remains pending: {output}")


if __name__ == "__main__":
    main()
