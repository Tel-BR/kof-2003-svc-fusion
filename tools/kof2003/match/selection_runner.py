"""Automated headless selection capture runner for KOF 2003 × SVC Special Operations Trio.

Executes headless native player runs (and generates Lua MAME replays) to capture
and verify the 3 canonical owner proof screenshots:
1. grid-overview.png: 12-row center grid with Row 11 thumbnails visible above boss rows.
2. character-select-trio.png: P1 and P2 hovering and selecting Guile, Dhalsim, Chun-Li.
3. order-select-trio.png: Order select screen displaying all three vertical order strips.
"""
from __future__ import annotations

import argparse
import os
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

DEFAULT_TRIO_SCRIPT = """# Special Operations trio selection script
1200 coin+coin2
1500 coin+coin2
1800 coin+coin2
2400 start+start2
3400 down+p2down
3450 down+p2down
3500 down+p2down
3550 down+p2down
3600 down+p2down
3650 down+p2down
3800 a+p2a
3900 right+p2left
4050 a+p2a
4150 right+p2left
4300 a+p2a
4700 start+start2
"""

PROOF_SHOTS = {
    3200: "grid-overview.png",
    4350: "character-select-trio.png",
    4800: "order-select-trio.png",
}

DEFAULT_CANDIDATE = ROOT / "private" / "work" / "special-ops-trio" / "cand-selection"


def verify_proof_png(path: Path) -> dict:
    """Validate that a proof screenshot exists, is a valid PNG and non-trivial."""
    if not path.is_file():
        raise FileNotFoundError(f"Missing proof PNG: {path}")

    size = path.stat().st_size
    if size < 50_000:
        raise ValueError(f"Proof PNG too small ({size} bytes, expected > 50 KB): {path}")

    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"Invalid PNG signature in {path}")

    # Read IHDR chunk
    # PNG signature (8 bytes) + chunk length (4) + 'IHDR' (4) + width (4) + height (4)
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError(f"Invalid PNG IHDR header in {path}")

    width, height = struct.unpack(">II", data[16:24])
    if width not in (304, 320) or height != 224:
        raise ValueError(f"Unexpected image dimensions {width}x{height} in {path} (expected 304x224 or 320x224)")

    return {
        "path": str(path),
        "size": size,
        "width": width,
        "height": height,
        "verified": True,
    }


def verify_all_proofs(out_dir: Path) -> dict[str, dict]:
    """Verify all 3 canonical proof PNGs in out_dir."""
    results = {}
    for frame, filename in PROOF_SHOTS.items():
        png_path = out_dir / filename
        results[filename] = verify_proof_png(png_path)
    return results


def run_native_capture(
    player_exe: Path,
    roms_dir: Path,
    out_dir: Path,
    script_text: str = DEFAULT_TRIO_SCRIPT,
    total_frames: int = 5000,
    timeout: int = 120,
) -> dict:
    """Run headless native player with scripted inputs and capture proof shots."""
    if not player_exe.is_file():
        raise FileNotFoundError(f"Player binary not found: {player_exe}")
    if not roms_dir.is_dir():
        raise FileNotFoundError(f"ROMs directory not found: {roms_dir}")

    out_dir.mkdir(parents=True, exist_ok=True)
    input_file = out_dir / "trio.txt"
    input_file.write_text(script_text, encoding="utf-8")

    cmd = [
        str(player_exe),
        "--rom-path", str(roms_dir),
        "--bios", "sp-s2.sp1",
        "--headless",
        "--mute",
        "--frames", str(total_frames),
        "--input", str(input_file),
    ]

    for frame, filename in sorted(PROOF_SHOTS.items()):
        shot_path = out_dir / filename
        cmd.extend(["--screenshot", f"{frame}:{shot_path}"])

    log_path = out_dir / "capture.log"
    with open(log_path, "w", encoding="utf-8") as log_file:
        proc = subprocess.run(cmd, stdout=log_file, stderr=subprocess.STDOUT, timeout=timeout)
        if proc.returncode != 0:
            raise RuntimeError(f"Native player exited with code {proc.returncode}. Log: {log_path}")

    # Verify captured screenshots
    verified = verify_all_proofs(out_dir)
    return {
        "status": "PASS",
        "log": str(log_path),
        "screenshots": verified,
    }


def generate_mame_lua_script(
    out_dir: Path,
    script_text: str = DEFAULT_TRIO_SCRIPT,
    shots: dict[int, str] | None = None,
    offset: int = 2,
) -> Path:
    """Generate a self-contained Lua capture script for MAME reproduction."""
    if shots is None:
        shots = PROOF_SHOTS

    from match.input_script import parse
    script = parse(script_text)
    transitions = script.transitions()

    out_dir.mkdir(parents=True, exist_ok=True)
    transitions_file = out_dir / "transitions.tsv"
    with open(transitions_file, "w", encoding="utf-8") as f:
        for frame, buttons in transitions:
            b_str = "+".join(sorted(buttons)) if buttons else "-"
            f.write(f"{frame}\t{b_str}\n")

    shots_file = out_dir / "shots.tsv"
    with open(shots_file, "w", encoding="utf-8") as f:
        for frame, filename in sorted(shots.items()):
            f.write(f"{frame}\t{filename}\n")

    lua_path = out_dir / "selection_capture.lua"
    lua_code = f"""-- Auto-generated selection proof capture script for MAME
local ports = manager.machine.ioport.ports
local fields = {{
    up = {{':edge:joy:JOY1', 'P1 Up'}}, down = {{':edge:joy:JOY1', 'P1 Down'}},
    left = {{':edge:joy:JOY1', 'P1 Left'}}, right = {{':edge:joy:JOY1', 'P1 Right'}},
    a = {{':edge:joy:JOY1', 'P1 A'}}, b = {{':edge:joy:JOY1', 'P1 B'}},
    c = {{':edge:joy:JOY1', 'P1 C'}}, d = {{':edge:joy:JOY1', 'P1 D'}},
    p2up = {{':edge:joy:JOY2', 'P2 Up'}}, p2down = {{':edge:joy:JOY2', 'P2 Down'}},
    p2left = {{':edge:joy:JOY2', 'P2 Left'}}, p2right = {{':edge:joy:JOY2', 'P2 Right'}},
    p2a = {{':edge:joy:JOY2', 'P2 A'}}, p2b = {{':edge:joy:JOY2', 'P2 B'}},
    p2c = {{':edge:joy:JOY2', 'P2 C'}}, p2d = {{':edge:joy:JOY2', 'P2 D'}},
    start = {{':edge:joy:START', '1 Player Start'}}, start2 = {{':edge:joy:START', '2 Players Start'}},
    coin = {{':AUDIO_COIN', 'Coin 1'}}, coin2 = {{':AUDIO_COIN', 'Coin 2'}},
}}

local function field(name)
    local where = fields[name]
    if not where then return nil end
    local p = ports[where[1]]
    return p and p.fields[where[2]]
end

local function read_pairs(path)
    local rows = {{}}
    local f = io.open(path, 'r')
    if not f then return rows end
    for line in f:lines() do
        local frame, value = line:match('^(%d+)\t(.+)$')
        if frame then rows[tonumber(frame)] = value end
    end
    f:close()
    return rows
end

local transitions_path = [==[{transitions_file.resolve()}]==]
local shots_path = [==[{shots_file.resolve()}]==]
local changes = read_pairs(transitions_path)
local shots = read_pairs(shots_path)
local last = 5000
local offset = {offset}
local screen = manager.machine.screens[':screen']
local held = {{}}

local function apply(frame)
    local change = changes[frame]
    if not change then return end
    local now = {{}}
    if change ~= '-' then
        for name in change:gmatch('[^+]+') do now[name] = true end
    end
    for name in pairs(held) do
        if not now[name] then
            local f = field(name)
            if f then f:clear_value() end
        end
    end
    for name in pairs(now) do
        local f = field(name)
        if f then f:set_value(1) end
    end
    held = now
end

local done = 0
for frame = 0, offset - 1 do apply(frame) end

emu.register_frame_done(function()
    local native_frame = done + offset
    done = done + 1
    if shots[native_frame] then
        screen:snapshot(shots[native_frame])
    end
    if native_frame >= last then
        manager.machine:exit()
        return
    end
    apply(native_frame)
end, 'selection_capture')
"""
    lua_path.write_text(lua_code, encoding="utf-8")
    return lua_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Capture and verify selection proof screenshots.")
    parser.add_argument("--candidate", type=Path, default=DEFAULT_CANDIDATE,
                        help="Candidate directory path")
    parser.add_argument("--player", type=Path, default=None,
                        help="Explicit path to KOF 2003.exe player binary")
    parser.add_argument("--roms", type=Path, default=None,
                        help="Explicit path to candidate ROMs directory")
    parser.add_argument("--out", type=Path, default=None,
                        help="Output directory for screenshots")
    parser.add_argument("--verify-only", action="store_true",
                        help="Only verify existing screenshots without running player")
    parser.add_argument("--generate-lua", action="store_true",
                        help="Generate MAME Lua script along with execution")
    args = parser.parse_args(argv)

    candidate = args.candidate.resolve()
    player = (args.player or candidate / "build" / "KOF 2003.exe").resolve()
    roms = (args.roms or candidate / "roms").resolve()
    out = (args.out or candidate / "proof").resolve()

    if args.verify_only:
        print(f"Verifying existing proof screenshots in {out}...")
        results = verify_all_proofs(out)
        for name, info in results.items():
            print(f"  [PASS] {name}: {info['size']} bytes, {info['width']}x{info['height']}")
        print("All proof screenshots verified successfully.")
        return 0

    if args.generate_lua:
        lua_path = generate_mame_lua_script(out)
        print(f"Generated MAME Lua script: {lua_path}")

    print(f"Running headless selection capture with player {player}...")
    res = run_native_capture(player, roms, out)
    print(f"Capture finished. Status: {res['status']}. Log: {res['log']}")
    for name, info in res["screenshots"].items():
        print(f"  [PASS] {name}: {info['size']} bytes, {info['width']}x{info['height']}")
    print("All 3 canonical selection proof screenshots captured and verified successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
