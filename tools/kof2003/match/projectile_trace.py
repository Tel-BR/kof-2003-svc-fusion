"""Identify one newly allocated projectile in per-frame object snapshots."""

from collections.abc import Callable, Mapping
from csv import DictReader
from io import StringIO
from typing import NamedTuple, TypeVar

Sample = TypeVar("Sample")


def trace_projectile(
    snapshots: Mapping[int, Mapping[int, Sample]],
    start: int,
    *,
    matches_spawn: Callable[[Sample], bool] | None = None,
    latest_spawn: int | None = None,
) -> tuple[int, tuple[int, ...]] | None:
    """Return the slot and contiguous frames of the first matching allocation.

    Snapshots belong to one thrower. Each sampled frame, even an empty one, has
    an entry. A candidate can finish initializing after its slot first appears.
    The last eligible spawn frame does not limit how long the slot is tracked.
    """
    candidates: set[int] = set()
    for frame in sorted(tick for tick in snapshots if tick >= start):
        if latest_spawn is not None and frame > latest_spawn:
            break
        previous = snapshots.get(frame - 1)
        if previous is None:
            candidates.clear()
            continue
        current = snapshots[frame]
        candidates.intersection_update(current)
        candidates.update(current.keys() - previous.keys())
        matches = [
            slot for slot in candidates
            if matches_spawn is None or matches_spawn(current[slot])
        ]
        if len(matches) > 1:
            raise ValueError(f"multiple projectile spawns at frame {frame}")
        if matches:
            slot = matches[0]
            end = frame + 1
            while slot in snapshots.get(end, {}):
                end += 1
            return slot, tuple(range(frame, end))
    return None


class SvcProjectile(NamedTuple):
    animation: int
    x: int
    y: int
    boxes: str


def read_svc_projectile_frames(text: str, side: str) -> dict[int, dict[int, SvcProjectile]]:
    """Read the side's objects, preserving frames on which it had none."""
    frames: dict[int, dict[int, SvcProjectile]] = {}
    rows = DictReader(StringIO(text), delimiter="\t")
    if rows.fieldnames != ["frame", "owner", "address", "animation", "x", "y", "boxes"]:
        raise ValueError("invalid SVC projectile log header; capture projectile telemetry again")
    for row in rows:
        objects = frames.setdefault(int(row["frame"]), {})
        if row["owner"] == side:
            objects[int(row["address"], 16)] = SvcProjectile(
                int(row["animation"], 16), int(row["x"]), int(row["y"]), row["boxes"],
            )
    return frames
