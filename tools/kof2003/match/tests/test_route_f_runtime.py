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


# Channel scenarios share one control run. Each synthetic sample is a symmetric
# ramp, +6 per nibble for half a page and -6 for the other half, so every page
# starts and ends in silence and a restart shows up as a drop back to the first
# decoded values.
RAMP_PAGE = bytes([0x11]) * 128 + bytes([0x99]) * 128
# The effect uses a lower M1 level than the voice, so a crowd of them stays far from clipping.
LAB_SAMPLES = [(10, "voice", RAMP_PAGE * 4, 0xD7), (11, "sfx", RAMP_PAGE * 14, 0xC7),
               (12, "sfx", RAMP_PAGE * 14, 0xDF)]
RAMP_START = {10: [(22, 22)] * 3 + [(45, 45)] * 3 + [(67, 67)] * 3,
              11: [(5, 5)] * 3 + [(11, 11)] * 3 + [(16, 16)] * 3,
              12: [(45, 45)] * 3 + [(90, 90)] * 3 + [(135, 135)] * 3}
VOICE_SAMPLES = 4 * 512 * 3
SFX_SAMPLES = 14 * 512 * 3
# Three frames are exactly 2816 output samples, so triggers three frames apart
# land on whole-sample offsets of each other.
THREE_FRAMES = 2816


def pack_lab(roms, work):
    v1, m1, entries = bytearray(), bytearray(), []
    for sample_id, category, payload, level in LAB_SAMPLES:
        offset = len(v1)
        entries.append(dict(sample_id=sample_id, slot=0x30, fighter="Synthetic", role=f"test {category}",
                            category=category, offset=offset, length=len(payload),
                            sha256=hashlib.sha256(payload).hexdigest(), descriptor_address=len(m1)))
        m1 += struct.pack("<BHHB", 0, offset // 256, (offset + len(payload)) // 256 - 1, level)
        v1 += payload
    (work / "lab-v1").write_bytes(v1)
    (work / "lab-m1").write_bytes(m1)
    (work / "lab-manifest.json").write_text(json.dumps(entries), encoding="utf-8")
    subprocess.run([
        sys.executable, str(ROOT / "tools/kof2003/import_slot/prepare_route_f.py"),
        "--manifest", str(work / "lab-manifest.json"), "--rom-dir", str(roms),
        "--donor-v1", str(work / "lab-v1"), "--v1-sha256", hashlib.sha256(v1).hexdigest(),
        "--donor-m1", str(work / "lab-m1"), "--m1-sha256", hashlib.sha256(m1).hexdigest(),
    ], check=True, timeout=15)


class Lab:
    def __init__(self, player, stock, roms, work):
        self.player, self.stock, self.roms, self.work = player, stock, roms, work
        self.solos = {}
        (work / "control.txt").touch()
        rows, self.writes, self.port, wav = replay(player, stock, work / "control.txt", work / "control")
        assert rows == []
        self.before = pcm_window(wav)

    def render(self, name, script, control=None):
        """Replay a request script with the pack; return Route F events and the Route F mix.

        `control` is a script of only the requests that also change stock sound, such as
        an audio reset, replayed without the pack as the baseline."""
        events = self.work / f"{name}.txt"
        events.write_text(script, encoding="ascii")
        writes, port, before = self.writes, self.port, self.before
        if control is not None:
            (self.work / f"{name}-control.txt").write_text(control, encoding="ascii")
            _, writes, port, wav = replay(self.player, self.stock, self.work / f"{name}-control.txt",
                                          self.work / f"{name}-control")
            before = pcm_window(wav)
        rows, mixed_writes, mixed_port, wav = replay(self.player, self.roms, events, self.work / name)
        assert (mixed_writes, mixed_port) == (writes, port), "stock sound must not change"
        mix = [(after[0] - stock[0], after[1] - stock[1])
               for stock, after in zip(before, pcm_window(wav), strict=True)]
        return [row for row in rows if row.endswith(("\tplay", "\tcut", "\tend"))], mix


@pytest.fixture(scope="module")
def lab():
    if not (configured := os.getenv("KOF_ROUTE_F_CANDIDATE")):
        pytest.skip("set KOF_ROUTE_F_CANDIDATE to the private native Route F proof build")
    candidate = Path(configured).resolve(strict=True)
    assert candidate.is_relative_to((ROOT / "private").resolve())
    stock = candidate / "stock" / "roms"
    with TemporaryDirectory(prefix="route-f-lab-", dir=candidate) as temp:
        work = Path(temp)
        roms = work / "roms"
        roms.mkdir()
        for source in stock.iterdir():
            shutil.copyfile(source, roms / source.name)
        pack_lab(roms, work)
        yield Lab(candidate / "build/KOF 2003.exe", stock, roms, work)


def solo(lab, sample_id):
    """A sample rendered alone: its first nonzero sample index and its whole ramp."""
    if sample_id not in lab.solos:
        mix = lab.render(f"solo-{sample_id}", f"5301 c {sample_id} p1\n")[1]
        start = next(index for index, pair in enumerate(mix) if pair != (0, 0))
        assert mix[start:start + 9] == RAMP_START[sample_id]
        length = VOICE_SAMPLES if sample_id == 10 else SFX_SAMPLES
        ramp = mix[start:start + length]
        # The oracle must be unclipped, or it would not be the sample's own contribution.
        assert all(-32768 < lab.before[start + index][channel] + pair[channel] < 32767
                   for index, pair in enumerate(ramp) for channel in range(2))
        lab.solos[sample_id] = start, ramp
    return lab.solos[sample_id]


def solo_voice(lab):
    return solo(lab, 10)


def test_each_owner_keeps_its_own_voice_while_the_others_play(lab):
    start, ramp = solo_voice(lab)
    sounds, mix = lab.render("three-voices", "5301 c 10 p1\n5304 c 10 p2\n5307 c 10 global\n")
    assert sounds == [
        "5301\t10\tp1\tvoice\tplay", "5304\t10\tp2\tvoice\tplay", "5307\t10\tglobal\tvoice\tplay",
        "5307\t10\tp1\tvoice\tend", "5310\t10\tp2\tvoice\tend", "5313\t10\tglobal\tvoice\tend",
    ]
    expected = [(0, 0)] * len(mix)
    for shift in (0, THREE_FRAMES, 2 * THREE_FRAMES):
        for index, pair in enumerate(ramp, start + shift):
            expected[index] = (expected[index][0] + pair[0], expected[index][1] + pair[1])
    assert mix == expected


def placed(length, start, ramp, *placements):
    """Sum copies of a solo ramp placed `shift` samples after `start`, each cut to `count` samples."""
    total = [(0, 0)] * length
    for shift, count in placements:
        for index, pair in enumerate(ramp[:count], start + shift):
            total[index] = (total[index][0] + pair[0], total[index][1] + pair[1])
    return total


def test_a_new_voice_replaces_only_that_owners_voice_and_restarts(lab):
    start, ramp = solo_voice(lab)
    sounds, mix = lab.render("replace-voice", "5301 c 10 p1\n5301 c 10 p2\n5304 c 10 p1\n")
    assert sounds == [
        "5301\t10\tp1\tvoice\tplay", "5301\t10\tp2\tvoice\tplay",
        "5304\t10\tp1\tvoice\tcut", "5304\t10\tp1\tvoice\tplay",
        "5307\t10\tp2\tvoice\tend", "5310\t10\tp1\tvoice\tend",
    ]
    # P1's first voice stops where its replacement begins at sample 0 of the ramp.
    assert mix == placed(len(mix), start, ramp, (0, VOICE_SAMPLES), (0, THREE_FRAMES),
                         (THREE_FRAMES, VOICE_SAMPLES))


def test_cutting_a_voice_silences_only_that_owner(lab):
    start, ramp = solo_voice(lab)
    # Cutting an owner with no voice playing changes nothing.
    sounds, mix = lab.render("cut-voice", "5301 c 10 p1\n5301 c 10 p2\n5304 cut voice p1\n5305 cut voice global\n")
    assert sounds == [
        "5301\t10\tp1\tvoice\tplay", "5301\t10\tp2\tvoice\tplay",
        "5304\t10\tp1\tvoice\tcut", "5307\t10\tp2\tvoice\tend",
    ]
    assert mix == placed(len(mix), start, ramp, (0, VOICE_SAMPLES), (0, THREE_FRAMES))


def plus(*mixes):
    return [(sum(pair[0] for pair in column), sum(pair[1] for pair in column)) for column in zip(*mixes, strict=True)]


def test_an_effect_plays_with_its_owners_voice_without_cutting_either(lab):
    voice_start, voice = solo_voice(lab)
    sfx_start, sfx = solo(lab, 11)
    sounds, mix = lab.render("voice-and-effect", "5301 c 10 p1\n5304 c 11 p1\n")
    assert sounds == [
        "5301\t10\tp1\tvoice\tplay", "5304\t11\tp1\tsfx\tplay",
        "5307\t10\tp1\tvoice\tend", "5326\t11\tp1\tsfx\tend",
    ]
    assert mix == plus(placed(len(mix), voice_start, voice, (0, VOICE_SAMPLES)),
                       placed(len(mix), sfx_start, sfx, (THREE_FRAMES, SFX_SAMPLES)))


def test_each_side_and_global_play_four_effects_at_once(lab):
    sfx_start, sfx = solo(lab, 11)
    ticks = (5301, 5304, 5307, 5310)
    script = "".join(f"{tick} c 11 {owner}\n" for tick in ticks for owner in ("p1", "p2", "global"))
    sounds, mix = lab.render("twelve-effects", script)
    owners = ("p1", "p2", "global")
    assert sounds == [
        *[f"{tick}\t11\t{owner}\tsfx\tplay" for tick in ticks for owner in owners],
        *[f"{tick + 22}\t11\t{owner}\tsfx\tend" for tick in ticks for owner in ("global", "p1", "p2")],
    ]
    # The same sample ID plays independently on all three owners.
    assert mix == placed(len(mix), sfx_start, sfx,
                         *[(index * THREE_FRAMES, SFX_SAMPLES) for index in range(4) for _ in owners])


def test_a_full_effect_pool_replaces_the_oldest_effect_of_that_side_only(lab):
    voice_start, voice = solo_voice(lab)
    sfx_start, sfx = solo(lab, 11)
    script = ("5301 c 11 p1\n5301 c 11 p2\n5304 c 11 p1\n5307 c 11 p1\n5310 c 11 p1\n"
              "5310 c 10 p1\n5310 c 10 p2\n5313 c 11 p1\n")
    sounds, mix = lab.render("full-pool", script)
    assert sounds == [
        "5301\t11\tp1\tsfx\tplay", "5301\t11\tp2\tsfx\tplay", "5304\t11\tp1\tsfx\tplay",
        "5307\t11\tp1\tsfx\tplay", "5310\t11\tp1\tsfx\tplay",
        "5310\t10\tp1\tvoice\tplay", "5310\t10\tp2\tvoice\tplay",
        "5313\t11\tp1\tsfx\tcut", "5313\t11\tp1\tsfx\tplay",
        "5316\t10\tp1\tvoice\tend", "5316\t10\tp2\tvoice\tend", "5323\t11\tp2\tsfx\tend",
        "5326\t11\tp1\tsfx\tend", "5329\t11\tp1\tsfx\tend", "5332\t11\tp1\tsfx\tend",
        "5335\t11\tp1\tsfx\tend",
    ]
    # P1's first effect stops where the fifth begins. P2's effect and both voices play on.
    assert mix == plus(
        placed(len(mix), sfx_start, sfx, (0, 4 * THREE_FRAMES), (0, SFX_SAMPLES),
               *[(index * THREE_FRAMES, SFX_SAMPLES) for index in range(1, 5)]),
        placed(len(mix), voice_start, voice, *[(3 * THREE_FRAMES, VOICE_SAMPLES)] * 2))


def test_cutting_a_voice_leaves_the_same_owners_effects_playing(lab):
    voice_start, voice = solo_voice(lab)
    sfx_start, sfx = solo(lab, 11)
    sounds, mix = lab.render("cut-keeps-effects", "5301 c 10 p1\n5301 c 11 p1\n5304 cut voice p1\n")
    assert sounds == [
        "5301\t10\tp1\tvoice\tplay", "5301\t11\tp1\tsfx\tplay",
        "5304\t10\tp1\tvoice\tcut", "5323\t11\tp1\tsfx\tend",
    ]
    assert mix == plus(placed(len(mix), voice_start, voice, (0, THREE_FRAMES)),
                       placed(len(mix), sfx_start, sfx, (0, SFX_SAMPLES)))


def test_an_audio_reset_cuts_every_voice_and_effect_at_once(lab):
    voice_start, voice = solo_voice(lab)
    sfx_start, sfx = solo(lab, 11)
    sounds, mix = lab.render("audio-reset", "5301 c 10 p1\n5301 c 11 p1\n5301 c 11 p2\n5304 reset audio all\n",
                             control="5304 reset audio all\n")
    assert sounds == [
        "5301\t10\tp1\tvoice\tplay", "5301\t11\tp1\tsfx\tplay", "5301\t11\tp2\tsfx\tplay",
        "5304\t10\tp1\tvoice\tcut", "5304\t11\tp1\tsfx\tcut", "5304\t11\tp2\tsfx\tcut",
    ]
    assert mix == plus(placed(len(mix), voice_start, voice, (0, THREE_FRAMES)),
                       placed(len(mix), sfx_start, sfx, (0, THREE_FRAMES), (0, THREE_FRAMES)))


def test_pause_step_and_fast_forward_keep_route_f_in_lockstep_with_the_chip(lab):
    voice_start, voice = solo_voice(lab)
    sfx_start, sfx = solo(lab, 11)
    paces = "5304 pace pause -\n5308 pace step -\n5309 pace step -\n5310 pace resume -\n5312 pace ff 4\n"
    # The voice is requested while paused, so it starts at the frozen frame 5304.
    script = "5301 c 11 p1\n5304 pace pause -\n5306 c 10 p2\n" + paces.split("\n", 1)[1]
    sounds, mix = lab.render("pace", script, control=paces)
    assert sounds == [
        "5301\t11\tp1\tsfx\tplay", "5304\t10\tp2\tvoice\tplay",
        "5310\t10\tp2\tvoice\tend", "5323\t11\tp1\tsfx\tend",
    ]
    # Pausing, stepping and fast-forwarding move only the player's frame loop: the mix is the
    # one an uninterrupted run gives, sample for sample.
    assert mix == plus(placed(len(mix), sfx_start, sfx, (0, SFX_SAMPLES)),
                       placed(len(mix), voice_start, voice, (THREE_FRAMES, VOICE_SAMPLES)))


def test_a_crowd_of_loud_effects_saturates_without_wrapping(lab):
    start, loud = solo(lab, 12)
    tick = 5367
    script = "".join(f"{tick} c 12 {owner}\n" for owner in ("p1", "p2", "global") for _ in range(4))
    sounds, mix = lab.render("loud-crowd", script)
    assert [row.split("\t")[-1] for row in sounds] == ["play"] * 12 + ["end"] * 12
    # Twelve ramps at one offset exceed 16 bits many times over. Each output channel must be the
    # stock sample plus the whole crowd, held at the 16-bit limits, never wrapped around.
    first = start + (tick - 5301) * THREE_FRAMES // 3
    crowd = placed(len(mix), start, loud, *[((tick - 5301) * THREE_FRAMES // 3, SFX_SAMPLES)] * 12)
    clipped = {32767: 0, -32768: 0}
    one_sided = 0
    for index in range(first, first + SFX_SAMPLES):
        edges = []
        for channel in range(2):
            unclamped = lab.before[index][channel] + crowd[index][channel]
            expected = max(-32768, min(32767, unclamped))
            assert lab.before[index][channel] + mix[index][channel] == expected
            if expected != unclamped:
                clipped[expected] += 1
            edges.append(expected in clipped)
        one_sided += edges[0] != edges[1]
    # These ramps are positive, so only the upper limit is reached; the first test covers both.
    assert clipped[32767] and one_sided


def test_a_new_voice_leaves_the_same_owners_effects_playing(lab):
    voice_start, voice = solo_voice(lab)
    sfx_start, sfx = solo(lab, 11)
    sounds, mix = lab.render("replace-keeps-effects", "5301 c 10 p1\n5301 c 11 p1\n5304 c 10 p1\n")
    assert sounds == [
        "5301\t10\tp1\tvoice\tplay", "5301\t11\tp1\tsfx\tplay",
        "5304\t10\tp1\tvoice\tcut", "5304\t10\tp1\tvoice\tplay",
        "5310\t10\tp1\tvoice\tend", "5323\t11\tp1\tsfx\tend",
    ]
    assert mix == plus(placed(len(mix), voice_start, voice, (0, THREE_FRAMES), (THREE_FRAMES, VOICE_SAMPLES)),
                       placed(len(mix), sfx_start, sfx, (0, SFX_SAMPLES)))


def test_cutting_the_global_voice_leaves_both_sides_voices_playing(lab):
    start, ramp = solo_voice(lab)
    sounds, mix = lab.render("cut-global", "5301 c 10 global\n5301 c 10 p1\n5301 c 10 p2\n5304 cut voice global\n")
    assert sounds == [
        "5301\t10\tglobal\tvoice\tplay", "5301\t10\tp1\tvoice\tplay", "5301\t10\tp2\tvoice\tplay",
        "5304\t10\tglobal\tvoice\tcut", "5307\t10\tp1\tvoice\tend", "5307\t10\tp2\tvoice\tend",
    ]
    assert mix == placed(len(mix), start, ramp, (0, THREE_FRAMES), (0, VOICE_SAMPLES), (0, VOICE_SAMPLES))
