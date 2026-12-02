"""Native Standing Idle parity: probe rows of a leader object -> idle_replay capture (idle-stance 02).

The synthetic engine below plays a declared cycle the way the native player reports it: the step
counter (obj+$48), the drawn pose (obj+$64), facing, floor distance and palette word. Each
regression the ticket names must fail with a diagnostic naming the first bad tick.
"""
from collections import namedtuple

import pytest

from match import idle_native

Step = namedtuple("Step", "frame ticks sound")
RELEASE = 4666

GUILE = [Step(pose, 5, None) for pose in (0, 1, 2, 3, 0, 1, 2, 3)]
DHALSIM = [Step(pose, ticks, None) for pose, ticks in enumerate([4] + [3] * 5 + [2] * 8)]
CHUNLI = [Step(pose, 4, None) for pose in (0, 1, 2, 3, 5, 6, 7, 9)]
FIGHTERS = {"guile": (0x30, GUILE, "0070"), "dhalsim": (0x31, DHALSIM, "0072"), "chunli": (0x32, CHUNLI, "0070")}


def plan(cycle, cycles=3):
    """Per-tick (step index) of an engine that plays `cycle` for `cycles` full loops."""
    return [index for _ in range(cycles) for index, step in enumerate(cycle) for _ in range(step.ticks)]


def rows(side, fighter, cycle, steps, *, pose_of=None, facing=None, feet=0, palette=0x70,
         lead_in=5, action=0):
    """Probe text for one side; `steps` is the engine's step index per tick after release."""
    columns = idle_native.columns(side)
    facing = (0x02 if side.name == "P1" else 0x00) if facing is None else facing
    lines = []
    for frame in range(RELEASE - lead_in, RELEASE + len(steps)):
        released = frame >= RELEASE
        step = steps[frame - RELEASE] if released else 0
        pose = (pose_of(frame - RELEASE, step) if pose_of else cycle[step].frame) if released else 0x55
        values = {"live": 1, "active": side.objects[-1], "fighter": fighter,
                  "action": action if released else 0x00000999, "facing": facing, "feet": feet & 0xFFFF,
                  "step": step, "pose": pose, "palette": palette}
        # The side's own pointer and the live flag are shared; object fields belong to the active object.
        lines.append(f"{frame}\t" + "\t".join(
            f"{values[name]:0{size * 2}x}" if name in values and obj in (None, side.objects[-1])
            else "0" * (size * 2)
            for obj, name, size in columns))
    return "\n".join(lines)


def verify(side, fighter, cycle, text, palette="0070"):
    return idle_native.verify_side(text, side, fighter, cycle, palette)


@pytest.fixture(params=["P1", "P2"])
def side(request):
    return idle_native.SIDES[request.param]


@pytest.mark.parametrize("name", FIGHTERS)
def test_a_faithful_engine_passes_two_cycles_on_both_sides(side, name):
    fighter, cycle, palette = FIGHTERS[name]
    text = rows(side, fighter, cycle, plan(cycle), palette=int(palette, 16))
    assert verify(side, fighter, cycle, text, palette) == (RELEASE, sum(s.ticks for s in cycle))


def test_guile_restarting_after_four_steps_fails_even_though_the_poses_repeat(side):
    # Both loops draw poses 0,1,2,3 over and over, so pose telemetry alone cannot tell them apart.
    fighter, cycle, palette = FIGHTERS["guile"]
    text = rows(side, fighter, cycle, [(tick // 5) % 4 for tick in range(120)], palette=0x70)
    with pytest.raises(ValueError, match=r"tick 4686: expected pose 'step4', saw 'step0'"):
        verify(side, fighter, cycle, text, palette)


def test_a_skipped_step_fails_at_the_tick_it_is_missing(side):
    fighter, cycle, palette = FIGHTERS["dhalsim"]
    steps = [s for s in plan(cycle) if s != 3]
    with pytest.raises(ValueError, match=r"tick 4676: expected pose 'step3', saw 'step4'"):
        verify(side, fighter, cycle, rows(side, fighter, cycle, steps, palette=0x72), palette)


def test_a_repeated_step_fails(side):
    fighter, cycle, palette = FIGHTERS["chunli"]
    steps = plan(cycle)
    steps[8:8] = [1] * 4
    with pytest.raises(ValueError, match=r"tick 4674: expected pose 'step2', saw 'step1'"):
        verify(side, fighter, cycle, rows(side, fighter, cycle, steps, palette=0x70), palette)


def test_timing_drift_fails_on_the_first_late_tick(side):
    fighter, cycle, palette = FIGHTERS["guile"]
    steps = plan(cycle)
    steps.insert(12, steps[12])  # step 2 is held one tick too long
    with pytest.raises(ValueError, match=r"tick 4681: expected pose 'step3', saw 'step2'"):
        verify(side, fighter, cycle, rows(side, fighter, cycle, steps, palette=0x70), palette)


def test_a_frozen_loop_fails(side):
    fighter, cycle, palette = FIGHTERS["dhalsim"]
    steps = plan(cycle)[:20] + [5] * 120
    with pytest.raises(ValueError, match=r"tick 4686: expected pose 'step6', saw 'step5'"):
        verify(side, fighter, cycle, rows(side, fighter, cycle, steps, palette=0x72), palette)


def test_a_drawn_pose_that_disagrees_with_the_step_fails_at_the_anchor(side):
    fighter, cycle, palette = FIGHTERS["guile"]
    text = rows(side, fighter, cycle, plan(cycle), pose_of=lambda tick, step: 3 if tick == 0 else cycle[step].frame,
                palette=0x70)
    with pytest.raises(ValueError, match=r"tick 4666: displayed pose 'drawn-pose-3' disagrees with telemetry"):
        verify(side, fighter, cycle, text, palette)


@pytest.mark.parametrize(("change", "diagnostic"), [
    ({"palette": 0x72}, "expected palette '0070', saw '0072'"),
    ({"facing": 0x00}, "expected facing 'right', saw 'left'"),
    ({"feet": 6}, "expected feet_from_floor 0, saw 6"),
])
def test_palette_facing_and_floor_regressions_fail_on_the_first_tick(change, diagnostic):
    side = idle_native.SIDES["P1"]
    fighter, cycle, palette = FIGHTERS["guile"]
    options = {"palette": 0x70, **change}
    with pytest.raises(ValueError, match=f"tick 4666: {diagnostic}"):
        verify(side, fighter, cycle, rows(side, fighter, cycle, plan(cycle), **options), palette)


def test_a_sound_command_in_the_idle_script_fails():
    side = idle_native.SIDES["P2"]
    fighter, cycle, palette = FIGHTERS["chunli"]
    voiced = [*cycle[:3], Step(cycle[3].frame, 4, 0x4000), *cycle[4:]]
    with pytest.raises(ValueError, match="tick 4678: expected fighter_sound_commands 0, saw 1"):
        verify(side, fighter, voiced, rows(side, fighter, voiced, plan(voiced), palette=0x70), palette)


def test_the_anchor_is_the_first_released_idle_frame_at_step_zero(side):
    fighter, cycle, palette = FIGHTERS["guile"]
    late = rows(side, fighter, cycle, plan(cycle)[15:], palette=0x70)
    with pytest.raises(ValueError, match="anchor.*step 3"):
        verify(side, fighter, cycle, late, palette)


def test_a_round_that_never_reaches_idle_for_this_fighter_fails(side):
    fighter, cycle, palette = FIGHTERS["guile"]
    stuck = rows(side, fighter, cycle, plan(cycle), palette=0x70, action=0x36)
    with pytest.raises(ValueError, match="never reaches Standing Idle"):
        verify(side, fighter, cycle, stuck, palette)
