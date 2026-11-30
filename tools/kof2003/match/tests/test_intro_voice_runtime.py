"""Guile's round-start voice against the approved sound, on a private traced build (ticket 04).

Plays Guile's normal-menu replay twice with the candidate's player, once with the approved
candidate's ROMs and once with the voiced candidate's, and compares every YM2610 sample
key-on. For Chun-Li, set KOF_CHUNLI_INTRO_VOICE_CANDIDATE and KOF_CHUNLI_INTRO_VOICE_BASELINE
(the same trio compiled with her animation sound map empty). Needs a player built with KOF2003_NATIVE_PROBE and KOF2003_YM_TRACE:

    KOF_INTRO_VOICE_CANDIDATE   voiced candidate (build/, roms/, round-intro-30.txt)
    KOF_INTRO_VOICE_BASELINE    approved candidate whose roms/ the voice was added to
"""
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from match import ym_trace
from match.probe_log import parse_spec, read_log
from match.run import ROOT, run_native

sys.path.insert(0, str(ROOT / "tools/kof2003/import_slot"))
import intro_voice  # noqa: E402

PROBES = "0x10109e:2,0x1010a0:4"  # active P1 fighter ID, state and action
INTRO_STATE_ACTION = 0x00C00370
FRAMES = 5500


def private_dir(variable):
    configured = os.getenv(variable)
    if not configured:
        pytest.skip(f"set {variable} to a private traced candidate")
    path = Path(configured).resolve(strict=True)
    assert path.is_relative_to((ROOT / "private").resolve()), "candidates stay under private/"
    return path


def play(player, roms, replay, out, slot):
    def runner(command, stream, env=None):
        subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=env, timeout=180, check=True)

    run_native(replay, FRAMES, [], out, player=player, rom_path=roms, runner=runner, verify=False,
               environment={"KOF_YM_TRACE": str(out / "ym.tsv"), "KOF_NATIVE_PROBE": PROBES,
                            "KOF_NATIVE_PROBE_LOG": str(out / "probe.tsv")})
    assert (out / "ym.tsv").is_file(), "build the player with KOF2003_YM_TRACE"
    rows = read_log((out / "probe.tsv").read_text(), len(parse_spec(PROBES)))
    intro = [frame for frame, row in rows.items() if tuple(int(v, 16) for v in row) == (slot, INTRO_STATE_ACTION)]
    return intro, ym_trace.read_log((out / "ym.tsv").read_text())


@pytest.mark.parametrize(("voice", "prefix"), [
    (intro_voice.GUILE, "KOF_INTRO_VOICE"),
    (intro_voice.DHALSIM, "KOF_DHALSIM_INTRO_VOICE"),
    (intro_voice.CHUNLI, "KOF_CHUNLI_INTRO_VOICE"),
], ids=["guile", "dhalsim", "chunli"])
def test_voice_plays_once_in_the_intro_and_every_native_sound_is_unchanged(voice, prefix):
    candidate = private_dir(prefix + "_CANDIDATE")
    baseline = private_dir(prefix + "_BASELINE")
    player, replay = candidate / "build" / "KOF 2003.exe", candidate / f"round-intro-{voice.slot:02x}.txt"
    with TemporaryDirectory(prefix="intro-voice-", dir=candidate) as temp:
        _, before = play(player, baseline / "roms", replay, Path(temp) / "baseline", voice.slot)
        intro, after = play(player, candidate / "roms", replay, Path(temp) / "voiced", voice.slot)

    def starts(writes):
        return [(k.frame, k.engine, k.start, k.end) for k in ym_trace.keyons(writes)]

    expected = [(part.first_page, part.last_page) for part in voice.parts]
    added = [k for k in starts(after) if (k[2], k[3]) in expected]
    assert intro, f"{voice.fighter} never played their intro"
    assert [(k[2], k[3]) for k in added] == expected and all(intro[0] < k[0] <= intro[-1] for k in added), (
        f"voice key-ons {added}")
    assert [k for k in starts(after) if k not in added] == starts(before), "a native sound changed"

    def cuts(writes):
        return {(c.frame, c.victim.start, c.victim.end) for c in ym_trace.interruptions(writes)}

    assert cuts(after) == cuts(before), "the voice cut a native sound short"
