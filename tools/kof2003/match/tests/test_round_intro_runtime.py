"""Run the round-start lifecycle against a private, probe-enabled Rehearsal build."""

import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

import pytest

from match.probe_log import parse_spec, read_log
from match.run import ROOT, run_native

PRIVATE = ROOT / "private"
PROBES = (
    "0x107d60:1,0x10109e:2,0x1010a0:4,0x1010e4:2,0x1010a4:4,0x107d7b:1,0x107d1c:4"
)
ROUND_INTRO = 0x00C0
INTRO_ACTION = 0x0370
STANDBY = 0x00C1
INPUT_A = 0x10
INPUT_HORIZONTAL = 0x0C
P1_RESERVE_BASES = (0x101380, 0x101680)


class FighterFrame(NamedTuple):
    live: int
    fighter_id: int
    state_action: int
    pose: int
    x: int
    held_input: int
    active: int
    reserves: tuple[int, ...]

    @property
    def state(self):
        return self.state_action >> 16

    @property
    def action(self):
        return self.state_action & 0xFFFF

    @property
    def intro_snapshot(self):
        return self.live, self.fighter_id, self.state_action, self.pose, self.x


def bounded_run(command, stream, env=None):
    subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=env,
                   timeout=90, check=True)


def capture(candidate, replay, out, frames, probes):
    probe = out / "probe.tsv"
    environment = {
        "KOF_NATIVE_PROBE": probes,
        "KOF_NATIVE_PROBE_LOG": str(probe),
        "KOF_NATIVE_PROBE_FIRST": "0",
    }
    if force := os.getenv("KOF_ROUND_INTRO_FORCE"):
        environment["KOF_REHEARSAL_FORCE"] = force
    run_native(replay, frames, [], out, player=candidate / "build" / "KOF 2003.exe",
               rom_path=candidate / "roms", runner=bounded_run, verify=False,
               environment=environment)
    assert probe.is_file(), "build the native player with KOF2003_NATIVE_PROBE"
    rows = read_log(probe.read_text(), len(parse_spec(probes)))
    assert list(rows) == list(range(frames)), "the player did not complete the replay"
    result = {}
    for frame, row in rows.items():
        values = [int(value, 16) for value in row]
        result[frame] = FighterFrame(*values[:7], tuple(values[7:]))
    return result


def private_candidate(variable):
    configured = os.getenv(variable)
    if not configured:
        pytest.skip(f"set {variable} to a probe-enabled private build")
    candidate = Path(configured).resolve(strict=True)
    assert candidate.is_relative_to(PRIVATE.resolve()), "the candidate must be under private/"
    return candidate


def assert_round_intro(candidate, replay, fighter_id, reserves):
    frames = int(os.getenv("KOF_ROUND_INTRO_FRAMES", "5500"))
    probes = PROBES + "".join(f",0x{base + 0x1E:x}:2,0x{base + 0x20:x}:4,0x{base + 0x44:x}:4"
                             for base, _ in reserves)
    parse_spec(probes)
    with TemporaryDirectory(prefix="round-intro-", dir=candidate) as directory:
        output = Path(directory)
        baseline = capture(candidate, replay, output / "baseline", frames, probes)
        intro = [frame for frame, row in baseline.items()
                 if row.fighter_id == fighter_id and row.state == ROUND_INTRO and row.action == INTRO_ACTION]
        assert intro, f"fighter ${fighter_id:02X} never played action $0370 in state $0C0"
        animation_start, end = intro[0], intro[-1]
        assert intro == list(range(animation_start, end + 1))
        assert len({baseline[frame].pose for frame in intro}) > 1, "intro animation did not advance"
        start = animation_start
        while start > 0 and (baseline[start - 1].fighter_id, baseline[start - 1].state) == (
                fighter_id, ROUND_INTRO):
            start -= 1
        live = end + 1
        assert all(baseline[frame].live == 0 for frame in range(start, live))
        assert live + 8 < frames, "the replay needs frames after GO"
        assert baseline[live].live and baseline[live].state_action == 0

        # Pulse throughout the play and hold phases so we also attempt the native cutscene skip.
        attempts = range(start + 2, live - 8, 29)
        pressure = "".join(f"{press}-{press + 5} left+a\n" for press in attempts)
        pressed = output / "pressed.txt"
        pressed.write_text(replay.read_text() + "\n" + pressure + f"{live}-{live + 8} down\n")
        first = capture(candidate, pressed, output / "first", frames, probes)
        repeated = capture(candidate, pressed, output / "repeat", frames, probes)
        for frame, row in first.items():
            assert row == repeated[frame], f"the same replay diverged on frame {frame}"
        for press in attempts:
            assert any(first[frame].held_input & INPUT_A and first[frame].held_input & INPUT_HORIZONTAL
                       for frame in range(press, press + 6)), f"input did not reach frame {press}"
        for frame in range(start, live + 1):
            row = first[frame]
            assert row.intro_snapshot == baseline[frame].intro_snapshot, f"intro changed on frame {frame}"
            assert row.active == 0x101080
            for index, (_, partner) in enumerate(reserves):
                column = 3 * index
                assert row.reserves == baseline[frame].reserves
                assert row.reserves[column] == partner
                reserve_state = row.reserves[column + 1] >> 16
                assert reserve_state in (STANDBY, 0x00C2, 0)
        assert baseline[live + 1].state_action == 0
        assert first[live + 1].live and first[live + 1].state == 4, "crouch ignored after GO"


def test_round_intro_replays_to_neutral_at_announcer_release():
    candidate = private_candidate("KOF_ROUND_INTRO_CANDIDATE")
    fighter_id = int(os.getenv("KOF_ROUND_INTRO_FIGHTER", "0x31"), 0)
    reserve_slots = os.getenv("KOF_ROUND_INTRO_RESERVES", "").split()
    reserves = [tuple(int(value, 0) for value in slot.split(":")) for slot in reserve_slots]
    assert_round_intro(candidate, candidate / "round-intro.txt", fighter_id, reserves)


@pytest.mark.parametrize(("fighter_id", "partner_ids"), [
    (0x30, (0x31, 0x32)),
    (0x31, (0x32, 0x30)),
    (0x32, (0x30, 0x31)),
], ids=["guile", "dhalsim", "chun-li"])
def test_trio_round_intro_replays_to_neutral(fighter_id, partner_ids, monkeypatch):
    candidate = private_candidate("KOF_ROUND_INTRO_TRIO_CANDIDATE")
    for variable in ("KOF_ROUND_INTRO_FORCE", "KOF_REHEARSAL_FORCE", "KOF_REHEARSAL_POKE",
                     "KOF_REHEARSAL_P2_TEAM", "KOF_REHEARSAL_LONE_ID"):
        monkeypatch.delenv(variable, raising=False)
    replay = candidate / f"round-intro-{fighter_id:02x}.txt"
    assert_round_intro(candidate, replay, fighter_id, tuple(zip(P1_RESERVE_BASES, partner_ids)))
