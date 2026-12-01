"""Full native Route F proof. Build with KOF2003_ROUTE_F_REPLAY and KOF2003_YM_TRACE."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

import pytest

from match import ym_trace
from match.run import ROOT, run_native

REPLAY = Path(__file__).parents[1] / "scripts/team-match.txt"
FRAMES = 5540
START = 5300
# The stock mix has unequal channels during the cue at this frame.
LOUD_FRAME = 5367
ATTENUATED = (22, 135, 120, -86)
TRIMMED = (45, 270, 240, -172)
# This sequence starts with an independently worked decoder example and then
# drives the 12-bit accumulator through both polarities and across its wrap.
VOICE = bytes([0x17, 0x8E]) + bytes([0x77]) * 127 + bytes([0xFF]) * 127


def pack(roms, work):
    payload_hash = hashlib.sha256(VOICE).hexdigest()
    (work / "v1").write_bytes(VOICE)
    m1 = struct.pack("<BHHB", 0, 0, 0, 0xD7)
    (work / "m1").write_bytes(m1)
    entries = [dict(sample_id=sample_id, slot=0x30, fighter="Synthetic", role="test voice",
                    category="voice", offset=0, length=len(VOICE), sha256=payload_hash,
                    descriptor_address=0, **trim)
               for sample_id, trim in [(1, {}), (4094, {"gain_trim_db": 6.020599913279624}),
                                       (2, {"gain_trim_db": 24.082399653118497})]]
    manifest = work / "manifest.json"
    manifest.write_text(json.dumps(entries), encoding="utf-8")
    subprocess.run([
        sys.executable, str(ROOT / "tools/kof2003/import_slot/prepare_route_f.py"),
        "--manifest", str(manifest), "--rom-dir", str(roms),
        "--donor-v1", str(work / "v1"), "--v1-sha256", payload_hash,
        "--donor-m1", str(work / "m1"), "--m1-sha256", hashlib.sha256(m1).hexdigest(),
    ], check=True, timeout=15)


def replay(player, roms, events, output):
    wav = output / "mix.wav"

    def run(command, stream, env=None):
        subprocess.run([*command, "--wav", str(wav)], stdout=stream,
                       stderr=subprocess.STDOUT, env=env, timeout=180, check=True)

    run_native(REPLAY, FRAMES, [], output, player=player, rom_path=roms, runner=run, verify=False,
               environment={"KOF_YM_TRACE": str(output / "ym.tsv"), "NG_AUDIO_TRACE": "1",
                            "KOF_ROUTE_F_TRACE": str(output / "route-f.tsv"),
                            "KOF_ROUTE_F_REPLAY": str(events)})
    assert (output / "route-f.tsv").is_file(), "build the native player with Route F"
    assert (output / "ym.tsv").is_file(), "build the native player with KOF2003_YM_TRACE"
    rows = (output / "route-f.tsv").read_text().splitlines()
    writes = ym_trace.read_log((output / "ym.tsv").read_text())
    port = [line for line in (output / "player.log").read_text().splitlines()
            if line.startswith("[audio] cmd ")]
    assert len(port) > 400, "the replay must record stock port writes beyond the usual trace limit"
    assert list(ym_trace.keyons(writes)), "the replay must exercise stock sound"
    return rows, writes, port, wav


def pcm_window(path):
    with wave.open(str(path)) as wav:
        assert (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) == (55555, 2, 2)
        wav.setpos((START - 1) * 264 * 768 // 216)
        return list(struct.iter_unpack("<hh", wav.readframes(wav.getnframes())))


def changed_spans(before, after):
    spans = []
    for index, (stock, mixed) in enumerate(zip(before, after, strict=True)):
        if stock == mixed:
            continue
        if not spans or index - spans[-1][-1] > 1500:
            spans.append([])
        spans[-1].append(index)
    return spans


def test_one_voice_from_guest_and_c_preserves_stock_sound_and_mixes_at_chip_rate():
    if not (configured := os.getenv("KOF_ROUTE_F_CANDIDATE")):
        pytest.skip("set KOF_ROUTE_F_CANDIDATE to the private native Route F proof build")
    candidate = Path(configured).resolve(strict=True)
    assert candidate.is_relative_to((ROOT / "private").resolve())
    stock = candidate / "stock" / "roms"
    player = candidate / "build/KOF 2003.exe"
    with TemporaryDirectory(prefix="route-f-replay-", dir=candidate) as temp:
        work = Path(temp)
        roms = work / "roms"
        roms.mkdir()
        for source in stock.iterdir():
            shutil.copyfile(source, roms / source.name)
        events = work / "events.txt"
        events.write_text(
            "5300 68k E000 101080\n5301 68k EFFF 101080\n5302 68k 4040 101080\n"
            "5303 68k E777 101080\n5305 68k E001 101080\n5310 68k E001 10197F\n"
            "5315 68k E001 101980\n5320 68k E001 10227F\n5325 68k E001 102280\n"
            f"5330 c 1 global\n5335 68k EFFE 10107F\n{LOUD_FRAME} c 2 p2\n", encoding="ascii")
        empty = work / "empty-events.txt"
        empty.touch()
        clean_rows, clean_writes, clean_port, clean_wav = replay(player, stock, empty, work / "clean")
        plain_rows, plain_writes, plain_port, plain_wav = replay(player, stock, events, work / "plain")
        assert clean_rows == []
        assert clean_writes == plain_writes
        assert clean_port == plain_port
        assert clean_wav.read_bytes() == plain_wav.read_bytes()
        pack(roms, work)
        mixed_rows, mixed_writes, mixed_port, mixed_wav = replay(player, roms, events, work / "mixed")

        assert mixed_writes == plain_writes
        assert mixed_port == plain_port
        assert not [row for row in plain_rows if row.endswith(("\tplay", "\tend"))]
        probes = [row for row in mixed_rows if row.startswith("68k\t")]
        assert probes == [
            "68k\t5300\tE000\treturn", "68k\t5301\tEFFF\tfallthrough",
            "68k\t5302\t4040\tfallthrough", "68k\t5303\tE777\treturn",
            *[f"68k\t{frame}\tE001\treturn" for frame in (5305, 5310, 5315, 5320, 5325)],
            "68k\t5335\tEFFE\treturn",
        ]
        plays = [(5305, 1, "p1"), (5310, 1, "p1"), (5315, 1, "p2"),
                 (5320, 1, "p2"), (5325, 1, "global"), (5330, 1, "global"),
                 (5335, 4094, "global"), (LOUD_FRAME, 2, "p2")]
        assert [row for row in mixed_rows if row.endswith(("\tplay", "\tend"))] == [
            f"{frame + delay}\t{sample_id}\t{owner}\tvoice\t{event}"
            for frame, sample_id, owner in plays for delay, event in [(0, "play"), (1, "end")]
        ]

        before, after = pcm_window(plain_wav), pcm_window(mixed_wav)
        spans = changed_spans(before, after)
        assert len(spans) == len(plays)
        for span, expected in zip(spans[:-1], [ATTENUATED] * 6 + [TRIMMED], strict=True):
            start = span[0]
            assert [(after[i][0] - before[i][0], after[i][1] - before[i][1])
                    for i in range(start, start + 12)] == [(value, value) for value in expected for _ in range(3)]
        # Predict high-gain output from the independently observed low-gain
        # copy here. Its integer quantization introduces <16 units of error.
        clipped = {-32768: 0, 32767: 0}
        independent = 0
        for offset in range(len(VOICE) * 6):
            quiet = spans[0][0] + offset
            loud = spans[-1][0] + offset
            contribution = (after[quiet][0] - before[quiet][0]) * 16
            for channel in range(2):
                unclamped = before[loud][channel] + contribution
                expected = max(-32768, min(32767, unclamped))
                assert abs(after[loud][channel] - expected) < 16
                if unclamped < -32784 or unclamped > 32783:
                    assert after[loud][channel] == expected
                    clipped[expected] += 1
            independent += (after[loud][0] in clipped) != (after[loud][1] in clipped)
        assert all(clipped.values()) and independent
