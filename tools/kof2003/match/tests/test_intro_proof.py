import re
from pathlib import Path

import pytest
from PIL import Image

from match import intro_proof


@pytest.fixture
def candidate(tmp_path, monkeypatch):
    private = tmp_path / "private"
    candidate = private / "cand-intro"
    (candidate / "build").mkdir(parents=True)
    (candidate / "build" / "KOF 2003.exe").touch()
    (candidate / "roms").mkdir()
    for fighter in ("30", "31", "32"):
        (candidate / f"round-intro-{fighter}.txt").write_text("0 coin\n")
    monkeypatch.setattr(intro_proof, "PRIVATE", private)
    return candidate


def install_replay(monkeypatch, *, incomplete=False, corrupt=False, divergent=False, wrong_scene=False,
                   without_plate=False, without_highlight=False):
    def play(replay, frames, shots, out, *, runner, player, rom_path, verify, environment):
        assert player == replay.parent / "build" / "KOF 2003.exe"
        assert rom_path == replay.parent / "roms"
        out.mkdir()
        fighter = int(replay.stem[-2:], 16)
        teams = {0x30: (0x30, 0x31, 0x32), 0x31: (0x31, 0x32, 0x30), 0x32: (0x32, 0x30, 0x31)}
        team = teams[fighter]
        packed_team = int.from_bytes(bytes((*team, 0)), "big")
        rows = []
        for frame in range(frames):
            selected = packed_team if frame >= 1 else 0
            ordered = packed_team if frame >= 2 else 0
            active = 0x101080 if frame >= 3 else 0xFFFFFFFF
            state_action = 0x00C00370 if 3 <= frame < 6 else 0
            pose = 0x1010 if frame <= 4 else 0x1020
            if incomplete and fighter == 0x32:
                state_action = 0
            if divergent and shots and frame == 3:
                pose += 1
            scene = 0x12 if frame in (1, 2) and not wrong_scene else 0
            values = (selected, ordered, 0, int(frame >= 6), active, fighter,
                      state_action, pose, 8 if frame >= 3 else 0, scene)
            rows.append(f"{frame}\t" + "\t".join(f"{value:x}" for value in values))
        Path(environment["KOF_NATIVE_PROBE_LOG"]).write_text("\n".join(rows))
        for frame in shots:
            shot = out / f"frame-{frame:05d}.png"
            image = Image.new("RGB", (320, 224), (fighter, frame, 0))
            image.putpixel((0, 0), (0, 0, 1))
            if frame >= 6:
                if not without_highlight:
                    for x in (18, 19, 20):
                        image.putpixel((x, 19), (255, 255, 255))
                if not without_plate:
                    for y in range(40, 48):
                        for x in range(26, 40):
                            image.putpixel((x, y), (255, 255, 255))
            image.save(shot)
            if corrupt and fighter == 0x32:
                shot.write_bytes(shot.read_bytes()[:24])

    monkeypatch.setattr(intro_proof, "run_native", play)


def test_capture_cli_publishes_three_pngs_with_original_frames(candidate, monkeypatch):
    install_replay(monkeypatch)
    intro_proof.main([str(candidate), "--frames", "8", "--order-frame", "2"])
    output = candidate / "proof-intro-native"
    assert {item.name for item in output.iterdir()} == {
        "order-select-leader.png", "match-hud-plates.png", "round-intro-poses.png",
    }
    with Image.open(output / "order-select-leader.png") as image:
        assert image.size == (320, 224)
        assert image.getpixel((1, 0)) == (0x30, 2, 0)
    for name, frame in [("match-hud-plates.png", 7), ("round-intro-poses.png", 4)]:
        with Image.open(output / name) as image:
            assert image.size == (960, 224)
            assert [image.getpixel((320 * panel + 1, 0)) for panel in range(3)] == [
                (0x30, frame, 0), (0x31, frame, 0), (0x32, frame, 0),
            ]


@pytest.mark.parametrize(("failure", "message"), [
    ("incomplete", r"\$32.*\$0C0"),
    ("corrupt", "PNG"),
    ("divergent", "diverged"),
    ("wrong_scene", "Order Select"),
    ("without_plate", r"\$30.*no HUD name plate"),
    ("without_highlight", r"\$30.*missing leader life-bar highlight"),
])
def test_capture_cli_leaves_no_published_proof_on_failure(candidate, monkeypatch, capsys, failure, message):
    install_replay(monkeypatch, **{failure: True})
    with pytest.raises(SystemExit) as error:
        intro_proof.main([str(candidate), "--frames", "8", "--order-frame", "2"])
    assert error.value.code == 1
    assert re.search(message, capsys.readouterr().err)
    assert not (candidate / "proof-intro-native").exists()


def test_capture_cli_rejects_hud_panel_without_plates_and_accepts_one_with_them(candidate, monkeypatch, capsys):
    # Red: rejects panel without plates
    install_replay(monkeypatch, without_plate=True)
    with pytest.raises(SystemExit) as error:
        intro_proof.main([str(candidate), "--frames", "8", "--order-frame", "2"])
    assert error.value.code == 1
    assert re.search(r"\$30.*no HUD name plate", capsys.readouterr().err)
    assert not (candidate / "proof-intro-native").exists()

    # Red: rejects panel without leader highlight
    install_replay(monkeypatch, without_highlight=True)
    with pytest.raises(SystemExit) as error:
        intro_proof.main([str(candidate), "--frames", "8", "--order-frame", "2"])
    assert error.value.code == 1
    assert re.search(r"\$30.*missing leader life-bar highlight", capsys.readouterr().err)
    assert not (candidate / "proof-intro-native").exists()

    # Green: accepts panel with both plates and leader highlight
    install_replay(monkeypatch, without_plate=False, without_highlight=False)
    intro_proof.main([str(candidate), "--frames", "8", "--order-frame", "2"])
    output = candidate / "proof-intro-native"
    assert (output / "match-hud-plates.png").is_file()


