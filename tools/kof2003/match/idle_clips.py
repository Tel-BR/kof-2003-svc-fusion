"""Side-by-side SVC Chaos vs. KOF 2003 Standing Idle verification and comparison clips.

Reads telemetry and captures from private/ and writes paired interactive HTML viewers and
lossless animated WebP clips strictly under private/. Contains zero game data.
"""
import argparse
import base64
from dataclasses import dataclass
import html
import io
from itertools import groupby
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import_slot"))

from match.intro_proof import clean_native_run
from match.probe_log import read_log
from match.run import ROOT, run_native, shot_name

PRIVATE = ROOT / "private"
SIDE_WIDTH = 640
CANVAS_TOP = 77
CANVAS_HEIGHT = 448
CANVAS_BOTTOM = CANVAS_TOP + CANVAS_HEIGHT
GAP_WIDTH = 12
FOOTER_HEIGHT = 38
DEFAULT_CLIP_FRAMES = 48

SVC_CLIP_PROBES = (
    "0x10a171:1,0x10a128:4,0x10a118:2,0x10a120:2,0x10a238:2,0x10a4b8:2,0x10ac14:1"
)
SVC_PRE_COUNTDOWN_TIMERS = frozenset({0x00, 0x60, 0x99})

# 11 columns for KOF 2003 P1 ($101080): live, active ptr, facing, fighter, action,
# world X, feet height, step counter (+$48), drawn pose (+$64), palette (+$6C), camera left X.
KOF_CLIP_PROBES = (
    "0x107d60:1,0x107d1c:4,0x10108f:1,0x10109e:2,0x1010a0:4,"
    "0x1010a4:2,0x1010a8:2,0x1010c8:4,0x1010e4:2,0x1010ec:2,0x1087cc:2"
)
P1_OBJECT = 0x101080
FACING_RIGHT = 0x02

FIGHTERS = {
    "guile": {"name": "Guile", "slot": 0x30, "holds": [5] * 8},
    "dhalsim": {"name": "Dhalsim", "slot": 0x31, "holds": [4] + [3] * 5 + [2] * 8},
    "chunli": {"name": "Chun-Li", "slot": 0x32, "holds": [4] * 8},
}


@dataclass(frozen=True)
class SvcFrame:
    frame: int
    fighter: int
    anim: int
    step_index: int
    pos_x: int
    pos_y: int
    timer: int


@dataclass(frozen=True)
class SvcWindow:
    anchor: int
    period: int
    holds: list[int]
    frames: tuple[SvcFrame, ...]


@dataclass(frozen=True)
class KofFrame:
    frame: int
    fighter: int
    step_index: int
    pose: int
    pos_x: int
    feet_y: int
    cam_x: int
    foot_screen_x: int
    facing: str
    palette: str


@dataclass(frozen=True)
class KofWindow:
    anchor: int
    period: int
    holds: list[int]
    frames: tuple[KofFrame, ...]


@dataclass(frozen=True)
class AlignedFrame:
    relative_tick: int
    svc: SvcFrame
    kof: KofFrame


@dataclass(frozen=True)
class AlignedClipPlan:
    fighter_slug: str
    period: int
    holds: list[int]
    frames: tuple[AlignedFrame, ...]


def _s16(word: int) -> int:
    return word - 0x10000 if word & 0x8000 else word


def verify_svc_window(probe_text: str, expected_holds: list[int], anchor: int, frame_count: int = 48) -> SvcWindow:
    """Validate an SVC post-countdown Standing Idle window and its loop restart from probe telemetry."""
    expected_holds = list(expected_holds)
    period = sum(expected_holds)
    if frame_count <= period:
        raise ValueError(f"clip length {frame_count} must exceed period {period} to show loop restart")
    raw = read_log(probe_text, 7)
    required_frames = range(anchor - 1, anchor + frame_count)
    missing = [frame for frame in required_frames if frame not in raw]
    if missing:
        raise ValueError(f"SVC probe log missing frames starting at {missing[0]}")

    rows = {frame: tuple(int(value, 16) for value in raw[frame]) for frame in required_frames}
    _, anchor_anim, _, _, _, _, anchor_timer = rows[anchor]
    if anchor_timer in SVC_PRE_COUNTDOWN_TIMERS or anchor_timer > 0x59:
        raise ValueError(f"SVC anchor frame {anchor} is not post-countdown (timer=${anchor_timer:02x})")
    if rows[anchor - 1][1] == anchor_anim:
        raise ValueError(f"SVC anchor frame {anchor} is not a step boundary (anim repeated from {anchor - 1})")

    window_rows = [rows[anchor + offset] for offset in range(frame_count)]
    kinematics = set()
    anims = []
    for offset, (fighter, anim, pos_x, pos_y, p1_hp, p2_hp, timer) in enumerate(window_rows):
        if timer in SVC_PRE_COUNTDOWN_TIMERS or timer > 0x59:
            raise ValueError(f"SVC frame {anchor + offset} left active countdown (timer=${timer:02x})")
        kinematics.add((pos_x, pos_y, p1_hp, p2_hp))
        anims.append(anim)
    if len(kinematics) != 1:
        raise ValueError("SVC fighter position or health changed during Standing Idle window")
    cycle_groups = [(anim, len(list(group))) for anim, group in groupby(anims[:period])]
    holds = [duration for _, duration in cycle_groups]
    if holds != expected_holds:
        raise ValueError(f"SVC holds {holds} do not match expected holds {expected_holds}")
    if len({anim for anim, _ in cycle_groups}) != len(expected_holds):
        raise ValueError("SVC cycle wrapped early: repeated anim record inside one period")

    for offset in range(frame_count - period):
        if anims[offset] != anims[offset + period]:
            raise ValueError(
                f"SVC cycle did not repeat at period {period}: tick +{offset} (${anims[offset]:08x}) "
                f"!= tick +{offset + period} (${anims[offset + period]:08x})"
            )

    step_for_tick = [index for index, (_, duration) in enumerate(cycle_groups) for _ in range(duration)]
    frames = tuple(
        SvcFrame(
            frame=anchor + offset,
            fighter=row[0],
            anim=row[1],
            step_index=step_for_tick[offset % period],
            pos_x=_s16(row[2]),
            pos_y=_s16(row[3]),
            timer=row[6],
        )
        for offset, row in enumerate(window_rows)
    )
    return SvcWindow(anchor=anchor, period=period, holds=holds, frames=frames)


def verify_kof_window(
    probe_text: str,
    fighter_id: int,
    expected_holds: list[int],
    expected_poses: list[int] | None = None,
    frame_count: int = 48,
    anchor: int | None = None,
) -> KofWindow:
    """Validate a KOF 2003 combat-release Standing Idle window from 11-column native probe telemetry."""
    expected_holds = list(expected_holds)
    period = sum(expected_holds)
    if frame_count <= period:
        raise ValueError(f"clip length {frame_count} must exceed period {period} to show loop restart")
    raw = read_log(probe_text, 11)
    parsed = {frame: tuple(int(value, 16) for value in row) for frame, row in raw.items()}

    if anchor is None:
        anchor = next(
            (
                frame for frame, row in sorted(parsed.items())
                if row[0] and row[1] == P1_OBJECT and row[3] == fighter_id and row[4] == 0
            ),
            None,
        )
        if anchor is None:
            raise ValueError(f"KOF fighter ${fighter_id:02X} never reached Standing Idle after combat release")

    required_frames = range(anchor, anchor + frame_count)
    missing = [frame for frame in required_frames if frame not in parsed]
    if missing:
        raise ValueError(f"KOF probe log missing frames starting at {missing[0]}")

    window_rows = [parsed[frame] for frame in required_frames]
    steps = []
    frames = []
    for offset, row in enumerate(window_rows):
        frame = anchor + offset
        live, active, facing_byte, fighter, action, pos_x_w, feet_w, step_w, pose_w, palette_w, cam_w = row
        if not live or active != P1_OBJECT or fighter != fighter_id or action != 0:
            raise ValueError(
                f"KOF frame {frame} left P1 Standing Idle "
                f"(live={live}, active=${active:06x}, fighter=${fighter:02x}, action=${action:08x})"
            )
        feet_y = _s16(feet_w)
        if feet_y != 0:
            raise ValueError(f"KOF frame {frame} feet not aligned to floor (feet_y={feet_y})")
        facing = "right" if facing_byte & FACING_RIGHT else "left"
        if facing != "right":
            raise ValueError(f"KOF frame {frame} wrong facing for P1 ({facing}, byte=${facing_byte:02x})")
        step_index = step_w & 0xFF
        if offset == 0 and step_index != 0:
            raise ValueError(f"KOF anchor frame {frame} starts at step {step_index}, not step 0")
        if expected_poses is not None:
            if step_index >= len(expected_poses) or pose_w != expected_poses[step_index]:
                expected = expected_poses[step_index] if step_index < len(expected_poses) else None
                raise ValueError(
                    f"KOF frame {frame} drawn pose ${pose_w:04x} disagrees with step {step_index} "
                    f"(expected {f'${expected:04x}' if expected is not None else 'in-range'})"
                )
        pos_x = _s16(pos_x_w)
        cam_x = _s16(cam_w)
        steps.append(step_index)
        frames.append(
            KofFrame(
                frame=frame,
                fighter=fighter,
                step_index=step_index,
                pose=pose_w,
                pos_x=pos_x,
                feet_y=feet_y,
                cam_x=cam_x,
                foot_screen_x=pos_x - cam_x,
                facing=facing,
                palette=f"{palette_w:04x}",
            )
        )

    step_groups = [(step, len(list(group))) for step, group in groupby(steps[:period])]
    step_order = [step for step, _ in step_groups]
    holds = [duration for _, duration in step_groups]
    if step_order != list(range(len(expected_holds))):
        raise ValueError(
            f"KOF step sequence {step_order} does not match expected holds/steps 0..{len(expected_holds) - 1}"
        )
    if holds != expected_holds:
        raise ValueError(f"KOF holds {holds} do not match expected holds {expected_holds}")
    for offset in range(frame_count - period):
        if steps[offset] != steps[offset + period]:
            raise ValueError(
                f"KOF cycle did not repeat at period {period}: tick +{offset} (step {steps[offset]}) "
                f"!= tick +{offset + period} (step {steps[offset + period]})"
            )
    return KofWindow(anchor=anchor, period=period, holds=holds, frames=tuple(frames))


def align_windows(fighter_slug: str, svc: SvcWindow, kof: KofWindow) -> AlignedClipPlan:
    """Confirm step-for-step alignment between verified SVC and KOF 2003 Standing Idle windows."""
    if len(svc.frames) != len(kof.frames):
        raise ValueError(f"window length mismatch: SVC has {len(svc.frames)}, KOF has {len(kof.frames)}")
    if svc.holds != kof.holds:
        raise ValueError(f"holds mismatch between SVC {svc.holds} and KOF {kof.holds}")
    if len(svc.frames) <= svc.period:
        raise ValueError(f"clip length {len(svc.frames)} must exceed period {svc.period} to show loop restart")
    aligned = []
    for tick, (svc_frame, kof_frame) in enumerate(zip(svc.frames, kof.frames)):
        if svc_frame.step_index != kof_frame.step_index:
            raise ValueError(
                f"step divergence at tick +{tick}: SVC step {svc_frame.step_index} != KOF step {kof_frame.step_index}"
            )
        aligned.append(AlignedFrame(relative_tick=tick, svc=svc_frame, kof=kof_frame))
    return AlignedClipPlan(
        fighter_slug=fighter_slug,
        period=svc.period,
        holds=list(svc.holds),
        frames=tuple(aligned),
    )


def _ensure_private_dir(path: Path) -> Path:
    resolved = path.resolve()
    private_root = PRIVATE.resolve()
    if not resolved.is_relative_to(private_root) or resolved == private_root:
        raise ValueError(f"clip output directory must stay inside private/: {path}")
    return resolved


def _load_fonts() -> tuple[ImageFont.ImageFont, ImageFont.ImageFont]:
    try:
        title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
        body = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 18)
        return title, body
    except OSError:
        default = ImageFont.load_default()
        return default, default


def _normalize_frame(path: Path) -> Image.Image:
    with Image.open(path) as source:
        if source.format != "PNG" or source.height != 224 or source.width not in (304, 320):
            raise ValueError(f"expected 304x224 or 320x224 PNG, got {source.format} {source.size} at {path}")
        rgb = source.convert("RGB")
    if rgb.width == 320:
        return rgb
    canvas = Image.new("RGB", (320, 224), (0, 0, 0))
    canvas.paste(rgb, (8, 0))
    return canvas


def _png_data_uri(image: Image.Image) -> str:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def _render_webp_frame(
    aligned: AlignedFrame,
    svc_img: Image.Image,
    kof_img: Image.Image,
    display_name: str,
    period: int,
    pose_count: int,
    total_frames: int,
    title_font: ImageFont.ImageFont,
    body_font: ImageFont.ImageFont,
) -> Image.Image:
    total_w = SIDE_WIDTH * 2 + GAP_WIDTH
    total_h = CANVAS_BOTTOM + FOOTER_HEIGHT
    out = Image.new("RGB", (total_w, total_h), "#151c25")
    draw = ImageDraw.Draw(out)

    tick = aligned.relative_tick
    restart_tag = "  ·  REINÍCIO" if tick == period else ("  ·  2º CICLO" if tick > period else "")
    draw.text((16, 10), f"{display_name} · Postura Parada", fill="#ffffff", font=title_font)
    draw.text(
        (SIDE_WIDTH + GAP_WIDTH + 16, 12),
        f"Tick +{tick:02d}/{total_frames - 1:02d}  ·  ¼× (15 fps){restart_tag}",
        fill="#f9e2af" if tick >= period else "#e4ecf6",
        font=body_font,
    )

    left_scaled = svc_img.resize((SIDE_WIDTH, CANVAS_HEIGHT), Image.Resampling.NEAREST)
    right_scaled = kof_img.resize((SIDE_WIDTH, CANVAS_HEIGHT), Image.Resampling.NEAREST)
    sides = (
        (0, left_scaled, "SVC Chaos", aligned.svc.frame, f"Passo {aligned.svc.step_index + 1}/{pose_count}"),
        (
            SIDE_WIDTH + GAP_WIDTH,
            right_scaled,
            "KOF 2003 · Ensaio",
            aligned.kof.frame,
            f"Passo {aligned.kof.step_index + 1}/{pose_count}  ·  pose ${aligned.kof.pose:04X}",
        ),
    )
    for x, image, label, raw_frame, detail in sides:
        draw.text((x + 16, 46), f"{label}  ·  ciclo de {period} ticks ({pose_count} poses)", fill="#89dceb", font=body_font)
        out.paste(image, (x, CANVAS_TOP))
        draw.text((x + 16, CANVAS_BOTTOM + 7), f"Quadro {raw_frame}  ·  {detail}", fill="#e4ecf6", font=body_font)

    bar_x0, bar_x1, bar_y = SIDE_WIDTH + GAP_WIDTH + 340, total_w - 16, CANVAS_BOTTOM + 14
    draw.rectangle((bar_x0, bar_y, bar_x1, bar_y + 10), fill="#2a3444")
    bar_w = bar_x1 - bar_x0
    progress_x = bar_x0 + int(bar_w * (tick + 1) / total_frames)
    draw.rectangle((bar_x0, bar_y, progress_x, bar_y + 10), fill="#a6e3a1" if tick < period else "#f9e2af")
    restart_x = bar_x0 + int(bar_w * period / total_frames)
    draw.line((restart_x, bar_y - 3, restart_x, bar_y + 13), fill="#f38ba8", width=2)
    return out


def _build_html_viewer(
    plan: AlignedClipPlan,
    display_name: str,
    svc_uris: list[str],
    kof_uris: list[str],
    svc_foot_screen: tuple[int, int],
    kof_foot_y: int,
) -> str:
    payload = {
        "fighter": display_name,
        "slug": plan.fighter_slug,
        "period": plan.period,
        "holds": plan.holds,
        "svcFoot": list(svc_foot_screen),
        "kofFootY": kof_foot_y,
        "frames": [
            {
                "t": frame.relative_tick,
                "svcFrame": frame.svc.frame,
                "svcStep": frame.svc.step_index,
                "svcAnim": f"{frame.svc.anim:08X}",
                "svcTimer": f"{frame.svc.timer:02X}",
                "kofFrame": frame.kof.frame,
                "kofStep": frame.kof.step_index,
                "kofPose": f"{frame.kof.pose:04X}",
                "kofFootX": frame.kof.foot_screen_x,
                "kofFeetY": frame.kof.feet_y,
                "kofFacing": frame.kof.facing,
                "kofPalette": frame.kof.palette,
                "svcImg": svc_uris[index],
                "kofImg": kof_uris[index],
            }
            for index, frame in enumerate(plan.frames)
        ],
    }
    data_json = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")
    safe_name = html.escape(display_name)
    pose_count = len(plan.holds)
    holds_text = ", ".join(str(h) for h in plan.holds)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>{safe_name} · Postura Parada (SVC Chaos vs. KOF 2003)</title>
<style>
  :root {{
    --bg: #11161d; --panel: #18202b; --border: #2a3646; --text: #e6edf5;
    --muted: #93a4b8; --svc: #74c7ec; --kof: #a6e3a1; --accent: #f9e2af; --restart: #f38ba8;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 16px; background: var(--bg); color: var(--text); font-family: "Segoe UI", system-ui, sans-serif; }}
  header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 12px; margin-bottom: 12px; }}
  h1 {{ margin: 0; font-size: 20px; }}
  .subtitle {{ color: var(--muted); font-size: 13px; }}
  .toolbar {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; margin-bottom: 12px; }}
  button {{ background: #243040; color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 6px 10px; cursor: pointer; font-size: 13px; }}
  button:hover {{ background: #2f3e52; }}
  button.active {{ background: #36506d; border-color: var(--svc); color: #fff; }}
  .spacer {{ flex: 1; }}
  .tabs {{ display: flex; gap: 6px; }}
  .meta-bar {{ display: flex; flex-wrap: wrap; gap: 16px; background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 8px 12px; margin-bottom: 12px; font-size: 13px; font-variant-numeric: tabular-nums; }}
  .meta-bar b {{ color: var(--accent); }}
  .side-grid {{ display: grid; grid-template-columns: repeat(2, 640px); gap: 12px; justify-content: center; }}
  .screen-card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }}
  .screen-head {{ padding: 6px 10px; font-size: 13px; display: flex; justify-content: space-between; border-bottom: 1px solid var(--border); }}
  .screen-foot {{ padding: 6px 10px; font-size: 12px; color: var(--muted); border-top: 1px solid var(--border); font-variant-numeric: tabular-nums; }}
  .svc-tag {{ color: var(--svc); font-weight: 600; }}
  .kof-tag {{ color: var(--kof); font-weight: 600; }}
  canvas.pixel {{ display: block; image-rendering: pixelated; image-rendering: crisp-edges; background: #000; }}
  .timeline {{ margin-top: 12px; background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; }}
  .track-row {{ display: grid; grid-template-columns: 110px 1fr; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 12px; }}
  .track-bar {{ position: relative; display: flex; height: 24px; border-radius: 4px; overflow: hidden; border: 1px solid var(--border); }}
  .seg {{ display: flex; align-items: center; justify-content: center; font-size: 11px; border-right: 1px solid rgba(0,0,0,0.35); cursor: pointer; white-space: nowrap; overflow: hidden; }}
  .seg.svc {{ background: #1e3b4d; color: #cceeff; }}
  .seg.kof {{ background: #1f3d2b; color: #d6f5d6; }}
  .seg.current {{ outline: 2px solid var(--accent); outline-offset: -2px; font-weight: 700; }}
  .restart-line {{ position: absolute; top: 0; bottom: 0; width: 2px; background: var(--restart); pointer-events: none; }}
  .scrub {{ display: grid; gap: 2px; margin-top: 8px; }}
  .tick-cell {{ height: 14px; background: #263242; border-radius: 2px; cursor: pointer; }}
  .tick-cell.restart {{ background: #5a2b38; }}
  .tick-cell.active {{ background: var(--accent); }}
  .light-grid {{ display: grid; grid-template-columns: repeat(3, 432px); gap: 12px; justify-content: center; }}
  .hidden {{ display: none; }}
  .legend {{ margin-top: 8px; font-size: 12px; color: var(--muted); display: flex; gap: 16px; flex-wrap: wrap; }}
  .dot-restart {{ display: inline-block; width: 10px; height: 10px; background: var(--restart); border-radius: 2px; margin-right: 4px; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>{safe_name} · Postura Parada (SVC Chaos vs. KOF 2003)</h1>
    <div class="subtitle">ciclo de {plan.period} ticks · {pose_count} poses ({holds_text}) · Reinício do ciclo em t = +{plan.period}</div>
  </div>
  <div class="tabs">
    <button id="tabSide" class="active">Lado a lado 2×</button>
    <button id="tabLight">Mesa de Luz 3× (Pés)</button>
  </div>
</header>

<div class="toolbar">
  <button id="btnPlay">Pausar (Espaço)</button>
  <button id="btnPrev">← Quadro (,)</button>
  <button id="btnNext">Quadro (.) →</button>
  <button id="btnReset">Reinício (R)</button>
  <span class="spacer"></span>
  <span>Velocidade:</span>
  <button class="speed" data-fps="6">6 fps (1/10×)</button>
  <button class="speed active" data-fps="15">15 fps (¼×)</button>
  <button class="speed" data-fps="60">60 fps (1×)</button>
  <span id="lightControls" class="hidden">
    <button id="btnBlend" class="active">Papel Vegetal 50/50</button>
    <button id="btnDiff">Diferença |SVC − KOF|</button>
    <button id="btnAxis" class="active">Eixo dos pés</button>
  </span>
</div>

<div class="meta-bar" id="metaBar"></div>

<section id="viewSide">
  <div class="side-grid">
    <div class="screen-card">
      <div class="screen-head"><span class="svc-tag">SVC Chaos (Doador)</span><span>ciclo de {plan.period} ticks · {pose_count} poses</span></div>
      <canvas id="cvSvc" class="pixel" width="640" height="448"></canvas>
      <div class="screen-foot" id="footSvc"></div>
    </div>
    <div class="screen-card">
      <div class="screen-head"><span class="kof-tag">KOF 2003 · Ensaio (Rota F)</span><span>ciclo de {plan.period} ticks · {pose_count} poses</span></div>
      <canvas id="cvKof" class="pixel" width="640" height="448"></canvas>
      <div class="screen-foot" id="footKof"></div>
    </div>
  </div>
</section>

<section id="viewLight" class="hidden">
  <div class="light-grid">
    <div class="screen-card">
      <div class="screen-head"><span class="svc-tag">SVC Chaos · 3× nos pés</span></div>
      <canvas id="ltSvc" class="pixel" width="432" height="480"></canvas>
    </div>
    <div class="screen-card">
      <div class="screen-head"><span id="ltMidTitle">Papel Vegetal 50/50</span></div>
      <canvas id="ltMid" class="pixel" width="432" height="480"></canvas>
    </div>
    <div class="screen-card">
      <div class="screen-head"><span class="kof-tag">KOF 2003 · 3× nos pés</span></div>
      <canvas id="ltKof" class="pixel" width="432" height="480"></canvas>
    </div>
  </div>
</section>

<div class="timeline">
  <div class="track-row"><span class="svc-tag">SVC Chaos</span><div class="track-bar" id="trackSvc"></div></div>
  <div class="track-row"><span class="kof-tag">KOF 2003</span><div class="track-bar" id="trackKof"></div></div>
  <div class="scrub" id="scrub"></div>
  <div class="legend">
    <span><span class="dot-restart"></span>Reinício do ciclo em t = +{plan.period}</span>
    <span>Atalhos: Espaço = pausar · , / . ou ← / → = passo a passo · R = voltar a t = +00</span>
  </div>
</div>

<script>
const DATA = {data_json};
const N = DATA.frames.length;
const PERIOD = DATA.period;
let idx = 0, playing = true, fps = 15, lastTs = 0, tab = "side", lightMode = "blend", showAxis = true;

const svcImgs = DATA.frames.map(f => {{ const i = new Image(); i.src = f.svcImg; return i; }});
const kofImgs = DATA.frames.map(f => {{ const i = new Image(); i.src = f.kofImg; return i; }});
const offSvc = document.createElement("canvas"); offSvc.width = 144; offSvc.height = 160;
const offKof = document.createElement("canvas"); offKof.width = 144; offKof.height = 160;
const offMid = document.createElement("canvas"); offMid.width = 144; offMid.height = 160;

function buildSegments(trackEl, cls, stepKey, codeKey) {{
  trackEl.innerHTML = "";
  let pos = 0;
  while (pos < N) {{
    const step = DATA.frames[pos][stepKey];
    const code = DATA.frames[pos][codeKey];
    let end = pos + 1;
    while (end < N && DATA.frames[end][stepKey] === step) end++;
    const len = end - pos;
    const div = document.createElement("div");
    div.className = "seg " + cls;
    div.style.flex = String(len);
    div.dataset.start = String(pos);
    div.dataset.end = String(end);
    div.textContent = "P" + (step + 1) + " (" + len + "q)";
    div.title = "Passo " + (step + 1) + " · $" + code + " · ticks +" + pos + ".." + (end - 1) + " (" + len + " ticks)";
    const jumpTo = pos;
    div.addEventListener("click", () => {{ playing = false; idx = jumpTo; updatePlayLabel(); render(); }});
    trackEl.appendChild(div);
    pos = end;
  }}
  const marker = document.createElement("div");
  marker.className = "restart-line";
  marker.style.left = (PERIOD / N * 100) + "%";
  marker.title = "Reinício do ciclo (t = +" + PERIOD + ")";
  trackEl.appendChild(marker);
}}

const scrubEl = document.getElementById("scrub");
scrubEl.style.gridTemplateColumns = "repeat(" + N + ", 1fr)";
for (let i = 0; i < N; i++) {{
  const c = document.createElement("div");
  c.className = "tick-cell" + (i === PERIOD ? " restart" : "");
  c.title = "t = +" + i;
  c.addEventListener("click", () => {{ playing = false; idx = i; updatePlayLabel(); render(); }});
  scrubEl.appendChild(c);
}}
buildSegments(document.getElementById("trackSvc"), "svc", "svcStep", "svcAnim");
buildSegments(document.getElementById("trackKof"), "kof", "kofStep", "kofPose");

function drawCrop(ctxOff, img, footX, footY) {{
  ctxOff.fillStyle = "#000";
  ctxOff.fillRect(0, 0, 144, 160);
  const sx = Math.round(footX - 72);
  const sy = Math.round(footY - 140);
  ctxOff.drawImage(img, sx, sy, 144, 160, 0, 0, 144, 160);
}}

function drawLightCanvas(id, srcCanvas) {{
  const cv = document.getElementById(id);
  const ctx = cv.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, cv.width, cv.height);
  ctx.drawImage(srcCanvas, 0, 0, cv.width, cv.height);
  if (showAxis) {{
    ctx.strokeStyle = "rgba(249, 226, 175, 0.85)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, 140 * 3 + 0.5); ctx.lineTo(432, 140 * 3 + 0.5);
    ctx.moveTo(72 * 3 + 0.5, 0); ctx.lineTo(72 * 3 + 0.5, 480);
    ctx.stroke();
  }}
}}

function render() {{
  const f = DATA.frames[idx];
  const sImg = svcImgs[idx], kImg = kofImgs[idx];
  const cycleTag = f.t === PERIOD ? "REINÍCIO DO CICLO" : (f.t > PERIOD ? "2º ciclo" : "1º ciclo");
  document.getElementById("metaBar").innerHTML =
    "<span>Tick relativo: <b>+" + String(f.t).padStart(2, "0") + "/" + String(N - 1).padStart(2, "0") + "</b> (" + cycleTag + ")</span>" +
    "<span>Passo: <b>" + (f.kofStep + 1) + "/" + DATA.holds.length + "</b></span>" +
    "<span>SVC: <b>q." + f.svcFrame + "</b> (timer $" + f.svcTimer + ")</span>" +
    "<span>KOF 2003: <b>q." + f.kofFrame + "</b> (pose $" + f.kofPose + ", paleta $" + f.kofPalette + ")</span>" +
    "<span>Pés/chão KOF: <b>" + f.kofFeetY + "</b> · Lado: <b>" + f.kofFacing + "</b></span>";

  document.getElementById("footSvc").textContent = "Quadro " + f.svcFrame + " · anim $" + f.svcAnim + " · Passo " + (f.svcStep + 1);
  document.getElementById("footKof").textContent = "Quadro " + f.kofFrame + " · pose $" + f.kofPose + " · Passo " + (f.kofStep + 1);

  if (tab === "side") {{
    const ctxS = document.getElementById("cvSvc").getContext("2d");
    const ctxK = document.getElementById("cvKof").getContext("2d");
    ctxS.imageSmoothingEnabled = false; ctxK.imageSmoothingEnabled = false;
    if (sImg.complete) ctxS.drawImage(sImg, 0, 0, 640, 448);
    if (kImg.complete) ctxK.drawImage(kImg, 0, 0, 640, 448);
  }} else if (sImg.complete && kImg.complete) {{
    const cS = offSvc.getContext("2d", {{ willReadFrequently: true }});
    const cK = offKof.getContext("2d", {{ willReadFrequently: true }});
    const cM = offMid.getContext("2d", {{ willReadFrequently: true }});
    drawCrop(cS, sImg, DATA.svcFoot[0], DATA.svcFoot[1]);
    drawCrop(cK, kImg, f.kofFootX, DATA.kofFootY);
    const dS = cS.getImageData(0, 0, 144, 160).data;
    const dK = cK.getImageData(0, 0, 144, 160).data;
    const out = cM.createImageData(144, 160);
    for (let p = 0; p < out.data.length; p += 4) {{
      if (lightMode === "blend") {{
        out.data[p] = (dS[p] + dK[p]) >> 1;
        out.data[p + 1] = (dS[p + 1] + dK[p + 1]) >> 1;
        out.data[p + 2] = (dS[p + 2] + dK[p + 2]) >> 1;
      }} else {{
        out.data[p] = Math.abs(dS[p] - dK[p]);
        out.data[p + 1] = Math.abs(dS[p + 1] - dK[p + 1]);
        out.data[p + 2] = Math.abs(dS[p + 2] - dK[p + 2]);
      }}
      out.data[p + 3] = 255;
    }}
    cM.putImageData(out, 0, 0);
    drawLightCanvas("ltSvc", offSvc);
    drawLightCanvas("ltMid", offMid);
    drawLightCanvas("ltKof", offKof);
  }}

  document.querySelectorAll(".seg").forEach(el => {{
    const s = Number(el.dataset.start), e = Number(el.dataset.end);
    el.classList.toggle("current", idx >= s && idx < e);
  }});
  [...scrubEl.children].forEach((el, i) => el.classList.toggle("active", i === idx));
}}

function updatePlayLabel() {{
  document.getElementById("btnPlay").textContent = playing ? "Pausar (Espaço)" : "Reproduzir (Espaço)";
}}

function loop(ts) {{
  if (playing && ts - lastTs >= 1000 / fps) {{
    lastTs = ts;
    idx = (idx + 1) % N;
    render();
  }}
  requestAnimationFrame(loop);
}}

document.getElementById("btnPlay").onclick = () => {{ playing = !playing; updatePlayLabel(); }};
document.getElementById("btnPrev").onclick = () => {{ playing = false; idx = (idx - 1 + N) % N; updatePlayLabel(); render(); }};
document.getElementById("btnNext").onclick = () => {{ playing = false; idx = (idx + 1) % N; updatePlayLabel(); render(); }};
document.getElementById("btnReset").onclick = () => {{ idx = 0; render(); }};
document.querySelectorAll(".speed").forEach(btn => {{
  btn.onclick = () => {{
    fps = Number(btn.dataset.fps);
    document.querySelectorAll(".speed").forEach(b => b.classList.toggle("active", b === btn));
  }};
}});
document.getElementById("tabSide").onclick = () => {{
  tab = "side";
  document.getElementById("tabSide").classList.add("active");
  document.getElementById("tabLight").classList.remove("active");
  document.getElementById("viewSide").classList.remove("hidden");
  document.getElementById("viewLight").classList.add("hidden");
  document.getElementById("lightControls").classList.add("hidden");
  render();
}};
document.getElementById("tabLight").onclick = () => {{
  tab = "light";
  document.getElementById("tabLight").classList.add("active");
  document.getElementById("tabSide").classList.remove("active");
  document.getElementById("viewLight").classList.remove("hidden");
  document.getElementById("viewSide").classList.add("hidden");
  document.getElementById("lightControls").classList.remove("hidden");
  render();
}};
document.getElementById("btnBlend").onclick = () => {{
  lightMode = "blend";
  document.getElementById("btnBlend").classList.add("active");
  document.getElementById("btnDiff").classList.remove("active");
  document.getElementById("ltMidTitle").textContent = "Papel Vegetal 50/50";
  render();
}};
document.getElementById("btnDiff").onclick = () => {{
  lightMode = "diff";
  document.getElementById("btnDiff").classList.add("active");
  document.getElementById("btnBlend").classList.remove("active");
  document.getElementById("ltMidTitle").textContent = "Diferença |SVC − KOF|";
  render();
}};
document.getElementById("btnAxis").onclick = (e) => {{
  showAxis = !showAxis;
  e.target.classList.toggle("active", showAxis);
  render();
}};
window.addEventListener("keydown", (e) => {{
  if (e.code === "Space") {{ e.preventDefault(); playing = !playing; updatePlayLabel(); }}
  else if (e.key === "," || e.key === "ArrowLeft") {{ playing = false; idx = (idx - 1 + N) % N; updatePlayLabel(); render(); }}
  else if (e.key === "." || e.key === "ArrowRight") {{ playing = false; idx = (idx + 1) % N; updatePlayLabel(); render(); }}
  else if (e.key === "r" || e.key === "R") {{ idx = 0; render(); }}
}});

svcImgs[0].onload = render;
kofImgs[0].onload = render;
render();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""


def render_comparison_clip(
    plan: AlignedClipPlan,
    svc_pngs: list[Path],
    kof_pngs: list[Path],
    out_dir: Path,
    svc_foot_screen: tuple[int, int] = (80, 204),
    kof_foot_y: int = 204,
) -> tuple[Path, Path]:
    """Write paired lossless animated .webp and self-contained interactive .html viewer under private/."""
    target_dir = _ensure_private_dir(Path(out_dir))
    expected_count = len(plan.frames)
    if len(svc_pngs) != expected_count or len(kof_pngs) != expected_count:
        raise ValueError(
            f"PNG count mismatch: plan has {expected_count}, SVC has {len(svc_pngs)}, KOF has {len(kof_pngs)}"
        )
    if plan.fighter_slug not in FIGHTERS:
        raise ValueError(f"unknown fighter slug: {plan.fighter_slug}")
    display_name = FIGHTERS[plan.fighter_slug]["name"]
    title_font, body_font = _load_fonts()

    svc_imgs = [_normalize_frame(Path(path)) for path in svc_pngs]
    kof_imgs = [_normalize_frame(Path(path)) for path in kof_pngs]
    pose_count = len(plan.holds)

    composed = [
        _render_webp_frame(
            aligned, svc_img, kof_img, display_name, plan.period, pose_count, expected_count, title_font, body_font
        )
        for aligned, svc_img, kof_img in zip(plan.frames, svc_imgs, kof_imgs)
    ]

    target_dir.mkdir(parents=True, exist_ok=True)
    webp_path = target_dir / f"postura-parada-{plan.fighter_slug}.webp"
    composed[0].save(
        webp_path,
        save_all=True,
        append_images=composed[1:],
        duration=67,
        loop=0,
        lossless=True,
        method=2,
    )

    sample_indices = sorted({0, plan.period - 1, plan.period, expected_count - 1})
    with Image.open(webp_path) as replay:
        if replay.n_frames != expected_count or replay.size != composed[0].size:
            raise ValueError(f"WebP round-trip failed for {webp_path}")
        for index in sample_indices:
            replay.seek(index)
            if replay.convert("RGB").tobytes() != composed[index].tobytes():
                raise ValueError(f"WebP lossless pixel check failed at frame {index} for {webp_path}")

    svc_uris = [_png_data_uri(img) for img in svc_imgs]
    kof_uris = [_png_data_uri(img) for img in kof_imgs]
    html_path = target_dir / f"postura-parada-{plan.fighter_slug}.html"
    html_path.write_text(
        _build_html_viewer(plan, display_name, svc_uris, kof_uris, svc_foot_screen, kof_foot_y),
        encoding="utf-8",
    )
    return webp_path, html_path


def _expected_poses_from_svc(svc_program: Path) -> dict[int, list[int]]:
    from match import idle_native_replay

    cycles = idle_native_replay.declared_cycles(svc_program)
    return {slot: [step.frame & 0x3FF for step in cycle] for slot, cycle in cycles.items()}


def build_trio_clips(
    candidate_dir: Path,
    svc_donor_dir: Path,
    out_dir: Path,
    frame_count: int = DEFAULT_CLIP_FRAMES,
    svc_program: Path | None = None,
    expected_poses_by_slot: dict[int, list[int]] | None = None,
    run=run_native,
    discovery_frames: int = 4800,
) -> dict[str, dict]:
    """Capture, align, verify and render paired SVC vs. KOF 2003 Standing Idle clips for all three fighters."""
    candidate_dir = Path(candidate_dir)
    svc_donor_dir = Path(svc_donor_dir)
    target_dir = _ensure_private_dir(Path(out_dir))
    target_dir.mkdir(parents=True, exist_ok=True)

    svc_summary = json.loads((svc_donor_dir / "live-summary.json").read_text(encoding="utf-8"))
    if expected_poses_by_slot is None:
        if svc_program is not None:
            expected_poses_by_slot = _expected_poses_from_svc(Path(svc_program))
        else:
            expected_poses_by_slot = {}

    results: dict[str, dict] = {}
    captures_root = target_dir / "kof-captures"
    for slug, info in FIGHTERS.items():
        slot = info["slot"]
        holds = info["holds"]
        svc_anchor = int(svc_summary[slug]["anchor"])
        svc_cap_dir = svc_donor_dir / f"{slug}-live-capture"
        svc_probe_text = (svc_cap_dir / "probe.tsv").read_text(encoding="utf-8")
        svc_window = verify_svc_window(svc_probe_text, holds, anchor=svc_anchor, frame_count=frame_count)
        svc_pngs = [svc_cap_dir / f"f{frame.frame:05d}.png" for frame in svc_window.frames]

        script = candidate_dir / f"round-intro-{slot:02x}.txt"
        player = candidate_dir / "build" / "KOF 2003.exe"
        roms = candidate_dir / "roms"

        disc_dir = captures_root / f"{slug}-probe"
        disc_probe = disc_dir / "probe.tsv"
        run(
            script,
            discovery_frames,
            [],
            disc_dir,
            player=player,
            rom_path=roms,
            verify=False,
            runner=clean_native_run,
            environment={
                "KOF_NATIVE_PROBE": KOF_CLIP_PROBES,
                "KOF_NATIVE_PROBE_LOG": str(disc_probe),
                "KOF_NATIVE_PROBE_FIRST": "0",
            },
        )
        expected_poses = expected_poses_by_slot.get(slot)
        discovered = verify_kof_window(
            disc_probe.read_text(encoding="utf-8"),
            slot,
            holds,
            expected_poses=expected_poses,
            frame_count=frame_count,
        )

        shots = [frame.frame for frame in discovered.frames]
        cap_dir = captures_root / f"{slug}-capture"
        cap_probe = cap_dir / "probe.tsv"
        run(
            script,
            discovered.anchor + frame_count,
            shots,
            cap_dir,
            player=player,
            rom_path=roms,
            verify=False,
            runner=clean_native_run,
            environment={
                "KOF_NATIVE_PROBE": KOF_CLIP_PROBES,
                "KOF_NATIVE_PROBE_LOG": str(cap_probe),
                "KOF_NATIVE_PROBE_FIRST": "0",
            },
        )
        captured = verify_kof_window(
            cap_probe.read_text(encoding="utf-8"),
            slot,
            holds,
            expected_poses=expected_poses,
            frame_count=frame_count,
            anchor=discovered.anchor,
        )
        if captured != discovered:
            raise ValueError(f"{slug}: KOF 2003 capture pass diverged from discovery probe")

        kof_pngs = [cap_dir / shot_name(frame.frame) for frame in captured.frames]
        plan = align_windows(slug, svc_window, captured)
        webp_path, html_path = render_comparison_clip(plan, svc_pngs, kof_pngs, target_dir)
        results[slug] = {
            "fighter": info["name"],
            "slot": f"0x{slot:02X}",
            "svc_anchor": svc_window.anchor,
            "svc_clock_started": svc_summary[slug].get("clock_started"),
            "kof_anchor": captured.anchor,
            "period": plan.period,
            "holds": plan.holds,
            "frame_count": len(plan.frames),
            "webp": str(webp_path),
            "html": str(html_path),
        }

    (target_dir / "summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


def main(argv=None) -> int:
    from match import idle_native_replay

    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("candidate", type=Path, help="private candidate directory (with build/, roms/, round-intro-*.txt)")
    parser.add_argument("svc_donor", type=Path, help="private SVC donor directory (with live-summary.json and *-live-capture/)")
    parser.add_argument("output", type=Path, help="output directory under private/")
    parser.add_argument("--svc-program", type=Path, default=idle_native_replay.SVC_PROGRAM)
    parser.add_argument("--frames", type=int, default=DEFAULT_CLIP_FRAMES)
    options = parser.parse_args(argv)
    try:
        results = build_trio_clips(
            options.candidate,
            options.svc_donor,
            options.output,
            frame_count=options.frames,
            svc_program=options.svc_program,
        )
    except (OSError, ValueError) as error:
        parser.exit(1, f"Cannot build idle comparison clips: {error}\n")
    for slug, info in results.items():
        print(
            f"{info['fighter']}: SVC q.{info['svc_anchor']} <-> KOF q.{info['kof_anchor']} "
            f"(period {info['period']} ticks, {info['frame_count']} frames) -> {info['webp']} | {info['html']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
