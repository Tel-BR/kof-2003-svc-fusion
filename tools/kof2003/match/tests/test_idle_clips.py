"""Tests for SVC vs. KOF 2003 Standing Idle telemetry alignment and paired clip generation.

Seams tested (pre-agreed with owner):
- Seam 2: SVC post-countdown anchor + KOF 2003 combat-release anchor + step-for-step alignment.
- Seam 3: Paired lossless WebP + self-contained interactive HTML clip generation under private/.
"""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
import pytest

from match import idle_clips
from match.run import ROOT


def _svc_log(rows):
    """Format synthetic 7-column SVC probe rows: (frame, fighter, anim, x, y, p1_hp, p2_hp, timer)."""
    return "\n".join(
        f"{frame}\t{fighter:02x}\t{anim:08x}\t{x:04x}\t{y:04x}\t{p1_hp:04x}\t{p2_hp:04x}\t{timer:02x}"
        for frame, fighter, anim, x, y, p1_hp, p2_hp, timer in rows
    ) + "\n"


def _make_svc_cycle_rows(holds, anchor=2747, frame_count=48, timer=0x59, fighter=0x13,
                         pre_anim=0x00230FFF, x=0x0130, y=0x0000):
    period = sum(holds)
    step_anims = [0x00230C00 + index * 6 for index in range(len(holds))]
    cycle_anims = [anim for anim, hold in zip(step_anims, holds) for _ in range(hold)]
    rows = [
        (anchor - 2, fighter, pre_anim, x, y, 224, 224, 0x60),
        (anchor - 1, fighter, pre_anim, x, y, 224, 224, timer),
    ]
    for offset in range(frame_count):
        rows.append((anchor + offset, fighter, cycle_anims[offset % period], x, y, 224, 224, timer))
    return rows


def test_verify_svc_window_accepts_post_countdown_guile_cycle_and_restart():
    holds = [5] * 8
    text = _svc_log(_make_svc_cycle_rows(holds, anchor=2747, frame_count=48))
    window = idle_clips.verify_svc_window(text, holds, anchor=2747, frame_count=48)
    assert window.anchor == 2747
    assert window.period == 40
    assert window.holds == holds
    assert len(window.frames) == 48
    assert window.frames[0].step_index == 0
    assert window.frames[39].step_index == 7
    assert window.frames[40].step_index == 0


def test_verify_svc_window_rejects_pre_countdown_anchor():
    holds = [5] * 8
    text = _svc_log(_make_svc_cycle_rows(holds, anchor=1256, frame_count=48, timer=0x60))
    with pytest.raises(ValueError, match="countdown"):
        idle_clips.verify_svc_window(text, holds, anchor=1256, frame_count=48)


def test_verify_svc_window_rejects_mid_step_anchor():
    holds = [5] * 8
    rows = _make_svc_cycle_rows(holds, anchor=2747, frame_count=48)
    # Anchor at 2748 is the second tick of step 0, not a step transition.
    with pytest.raises(ValueError, match="step boundary"):
        idle_clips.verify_svc_window(_svc_log(rows), holds, anchor=2748, frame_count=47)


def test_verify_svc_window_rejects_hold_mismatch_and_insufficient_frames():
    holds = [5] * 8
    text = _svc_log(_make_svc_cycle_rows(holds, anchor=2747, frame_count=48))
    with pytest.raises(ValueError, match="holds"):
        idle_clips.verify_svc_window(text, [4] * 8, anchor=2747, frame_count=48)
    with pytest.raises(ValueError, match="restart"):
        idle_clips.verify_svc_window(text, holds, anchor=2747, frame_count=40)


def _kof_log(rows):
    """Format synthetic 11-column KOF clip probe rows."""
    return "\n".join(
        f"{f}\t{live:02x}\t{active:08x}\t{facing:02x}\t{fighter:04x}\t{action:08x}\t"
        f"{pos_x:04x}\t{feet_y:04x}\t{step:08x}\t{pose:04x}\t{palette:04x}\t{cam_x:04x}"
        for f, live, active, facing, fighter, action, pos_x, feet_y, step, pose, palette, cam_x in rows
    ) + "\n"


def _make_kof_cycle_rows(holds, anchor=4666, frame_count=48, fighter=0x30, facing=0x02,
                         feet_y=0, palette=0x0070, pos_x=0x0150, cam_x=0x0100, step_poses=None):
    period = sum(holds)
    if step_poses is None:
        # Guile-like repeated drawn poses across steps 0..3 and 4..7: only step counter distinguishes them.
        step_poses = [0x010 + (index % 4) for index in range(len(holds))]
    cycle = [(index, step_poses[index]) for index, hold in enumerate(holds) for _ in range(hold)]
    rows = [
        (anchor - 2, 0, 0x101080, facing, fighter, 0x00C00370, pos_x, 0, 0x00000007, 0x0020, palette, cam_x),
        (anchor - 1, 0, 0x101080, facing, fighter, 0x00C00370, pos_x, 0, 0x00000008, 0x0021, palette, cam_x),
    ]
    for offset in range(frame_count):
        step, pose = cycle[offset % period]
        rows.append((anchor + offset, 1, 0x101080, facing, fighter, 0, pos_x, feet_y, step, pose, palette, cam_x))
    return rows


def test_verify_kof_window_anchors_at_combat_release_and_verifies_full_loop():
    holds = [5] * 8
    step_poses = [0x010 + (index % 4) for index in range(8)]
    text = _kof_log(_make_kof_cycle_rows(holds, anchor=4666, frame_count=48, step_poses=step_poses))
    window = idle_clips.verify_kof_window(text, 0x30, holds, expected_poses=step_poses, frame_count=48)
    assert window.anchor == 4666
    assert window.period == 40
    assert window.holds == holds
    assert len(window.frames) == 48
    assert window.frames[0].step_index == 0
    assert window.frames[0].foot_screen_x == 0x50
    assert window.frames[40].step_index == 0


def test_verify_kof_window_rejects_half_cycle_feet_facing_and_pose_mismatch():
    holds = [5] * 8
    half_rows = _make_kof_cycle_rows([5] * 4, anchor=4666, frame_count=48)
    with pytest.raises(ValueError, match="holds"):
        idle_clips.verify_kof_window(_kof_log(half_rows), 0x30, holds, frame_count=48)

    floating = _make_kof_cycle_rows(holds, anchor=4666, frame_count=48, feet_y=0xFFFE)
    with pytest.raises(ValueError, match="floor"):
        idle_clips.verify_kof_window(_kof_log(floating), 0x30, holds, frame_count=48)

    wrong_facing = _make_kof_cycle_rows(holds, anchor=4666, frame_count=48, facing=0x00)
    with pytest.raises(ValueError, match="facing"):
        idle_clips.verify_kof_window(_kof_log(wrong_facing), 0x30, holds, frame_count=48)

    bad_pose = _make_kof_cycle_rows(holds, anchor=4666, frame_count=48, step_poses=[0x099] * 8)
    with pytest.raises(ValueError, match="drawn pose"):
        idle_clips.verify_kof_window(_kof_log(bad_pose), 0x30, holds, expected_poses=[0x010] * 8, frame_count=48)


def test_align_windows_confirms_identical_step_timing_and_rejects_divergence():
    holds = [4] + [3] * 5 + [2] * 8
    svc = idle_clips.verify_svc_window(_svc_log(_make_svc_cycle_rows(holds, anchor=2824, frame_count=48)), holds, 2824, 48)
    kof = idle_clips.verify_kof_window(_kof_log(_make_kof_cycle_rows(holds, anchor=4705, frame_count=48, fighter=0x31)),
                                       0x31, holds, frame_count=48)
    plan = idle_clips.align_windows("dhalsim", svc, kof)
    assert plan.fighter_slug == "dhalsim"
    assert plan.period == 35
    assert plan.holds == holds
    assert len(plan.frames) == 48
    assert plan.frames[0].svc.frame == 2824 and plan.frames[0].kof.frame == 4705
    assert plan.frames[35].relative_tick == 35 and plan.frames[35].svc.step_index == 0 and plan.frames[35].kof.step_index == 0

    chunli_holds = [4] * 8
    chunli_kof = idle_clips.verify_kof_window(
        _kof_log(_make_kof_cycle_rows(chunli_holds, anchor=4666, frame_count=48, fighter=0x32)),
        0x32, chunli_holds, frame_count=48,
    )
    with pytest.raises(ValueError, match="holds"):
        idle_clips.align_windows("dhalsim", svc, chunli_kof)


def _write_synthetic_pngs(directory: Path, prefix: str, count: int, width: int, base_rgb: tuple[int, int, int]) -> list[Path]:
    paths = []
    for index in range(count):
        path = directory / f"{prefix}-{index:03d}.png"
        color = ((base_rgb[0] + index * 3) % 256, base_rgb[1], base_rgb[2])
        image = Image.new("RGB", (width, 224), color)
        # Put a distinctive pixel marker so lossless round-trip verifies exact RGB fidelity.
        image.putpixel((width // 2, 100), (255, (index * 17) % 256, 0))
        image.save(path, format="PNG")
        paths.append(path)
    return paths


def test_render_comparison_clip_writes_paired_lossless_webp_and_interactive_html():
    holds = [5] * 8
    svc = idle_clips.verify_svc_window(_svc_log(_make_svc_cycle_rows(holds, anchor=2747, frame_count=48)), holds, 2747, 48)
    kof = idle_clips.verify_kof_window(_kof_log(_make_kof_cycle_rows(holds, anchor=4666, frame_count=48, fighter=0x30)),
                                       0x30, holds, frame_count=48)
    plan = idle_clips.align_windows("guile", svc, kof)

    with TemporaryDirectory(prefix="clip-test-", dir=ROOT / "private") as temp:
        work = Path(temp)
        svc_pngs = _write_synthetic_pngs(work, "svc", 48, 304, (20, 40, 80))
        kof_pngs = _write_synthetic_pngs(work, "kof", 48, 320, (30, 70, 50))
        out_dir = work / "clips"

        webp_path, html_path = idle_clips.render_comparison_clip(plan, svc_pngs, kof_pngs, out_dir)

        assert webp_path == out_dir / "postura-parada-guile.webp"
        assert html_path == out_dir / "postura-parada-guile.html"
        assert webp_path.is_file() and html_path.is_file()

        with Image.open(webp_path) as anim:
            assert anim.format == "WEBP"
            assert anim.n_frames == 48
            assert anim.size == (1292, 563)

        html = html_path.read_text(encoding="utf-8")
        assert "Guile" in html
        assert "ciclo de 40 ticks" in html
        assert "8 poses" in html
        assert "Mesa de Luz" in html
        assert "image-rendering: pixelated" in html
        assert "Reinício do ciclo" in html or "Rein\u00edcio do ciclo" in html


def test_render_comparison_clip_rejects_output_outside_private(tmp_path):
    holds = [4] * 8
    svc = idle_clips.verify_svc_window(_svc_log(_make_svc_cycle_rows(holds, anchor=2737, frame_count=40)), holds, 2737, 40)
    kof = idle_clips.verify_kof_window(_kof_log(_make_kof_cycle_rows(holds, anchor=4666, frame_count=40, fighter=0x32)),
                                       0x32, holds, frame_count=40)
    plan = idle_clips.align_windows("chunli", svc, kof)
    svc_pngs = _write_synthetic_pngs(tmp_path, "svc", 40, 304, (10, 20, 30))
    kof_pngs = _write_synthetic_pngs(tmp_path, "kof", 40, 320, (40, 50, 60))

    with pytest.raises(ValueError, match="private/"):
        idle_clips.render_comparison_clip(plan, svc_pngs, kof_pngs, tmp_path / "outside")


def test_build_trio_clips_validates_all_three_fighters_and_writes_summary():
    with TemporaryDirectory(prefix="trio-clips-", dir=ROOT / "private") as temp:
        work = Path(temp)
        donor = work / "donor"
        candidate = work / "candidate"
        out_dir = work / "out"
        (candidate / "build").mkdir(parents=True)
        (candidate / "build" / "KOF 2003.exe").write_bytes(b"")
        (candidate / "roms").mkdir(parents=True)

        summary = {}
        svc_anchors = {"guile": 2747, "dhalsim": 2824, "chunli": 2737}
        kof_anchors = {0x30: 4666, 0x31: 4705, 0x32: 4666}
        for slug, info in idle_clips.FIGHTERS.items():
            anchor = svc_anchors[slug]
            summary[slug] = {"anchor": anchor, "period": sum(info["holds"]), "holds": info["holds"]}
            cap_dir = donor / f"{slug}-live-capture"
            cap_dir.mkdir(parents=True)
            (cap_dir / "probe.tsv").write_text(
                _svc_log(_make_svc_cycle_rows(info["holds"], anchor=anchor, frame_count=48)),
                encoding="utf-8",
            )
            for offset in range(48):
                img = Image.new("RGB", (304, 224), (20, 30, 50 + offset))
                img.save(cap_dir / f"f{anchor + offset:05d}.png", format="PNG")
            (candidate / f"round-intro-{info['slot']:02x}.txt").write_text("0 \n", encoding="utf-8")
        donor.mkdir(exist_ok=True)
        (donor / "live-summary.json").write_text(json.dumps(summary), encoding="utf-8")

        def fake_run(script, frames, shots, out, **kwargs):
            out = Path(out)
            out.mkdir(parents=True, exist_ok=True)
            slot = int(Path(script).stem.split("-")[-1], 16)
            slug = next(k for k, v in idle_clips.FIGHTERS.items() if v["slot"] == slot)
            holds = idle_clips.FIGHTERS[slug]["holds"]
            probe_path = Path(kwargs["environment"]["KOF_NATIVE_PROBE_LOG"])
            probe_path.write_text(
                _kof_log(_make_kof_cycle_rows(holds, anchor=kof_anchors[slot], frame_count=48, fighter=slot)),
                encoding="utf-8",
            )
            for shot in shots:
                img = Image.new("RGB", (320, 224), (40, 60, 20 + (shot % 50)))
                img.save(out / f"frame-{shot:05d}.png", format="PNG")

        results = idle_clips.build_trio_clips(
            candidate, donor, out_dir, frame_count=48, expected_poses_by_slot={}, run=fake_run
        )
        assert set(results) == {"guile", "dhalsim", "chunli"}
        for slug, entry in results.items():
            assert Path(entry["webp"]).is_file()
            assert Path(entry["html"]).is_file()
            assert entry["period"] == sum(idle_clips.FIGHTERS[slug]["holds"])
            assert entry["svc_anchor"] == svc_anchors[slug]
            assert entry["kof_anchor"] == kof_anchors[idle_clips.FIGHTERS[slug]["slot"]]
        assert (out_dir / "summary.json").is_file()
