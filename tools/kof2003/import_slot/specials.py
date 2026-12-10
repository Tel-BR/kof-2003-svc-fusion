"""Fighter Declaration rows for specials (docs/specs/special-ops-specials).

Each special is one row of its fighter's declaration (`<slug>_round.SPECIALS`). The build and the
native specials scenarios (`match.specials_replay`) are generated from these rows, so adding a move is
one change in one place. Rows hold addresses, indices, counts and measured lengths only: never game
bytes. Values come from the fighter's one MAME 0.289 measurement pass; each row says how far it is
verified (`VERIFIED RUNTIME`, `VERIFIED STATIC` or `HYPOTHESIS`, as in the Stage Playbooks).
"""
from __future__ import annotations

from typing import NamedTuple, Optional, Tuple

ONE_PIXEL = 0x10000
# KOF 2003's command reader governs input: these are the motions the native scenarios enter.
MOTIONS = ("charge-back-forward", "charge-down-up")


class Strength(NamedTuple):
    button: str                 # 'a', 'b', 'c' or 'd'
    state: int                  # state in the fighter's own 721-entry table
    svc_animation: int          # SVC animation the move requests (light/heavy variant)
    svc_frames: int             # measured SVC state length, frames
    projectile_animation: Optional[int] = None
    projectile_speed: Optional[int] = None  # 16.16 px per frame, from the SVC action
    svc_attack_index: Optional[int] = None  # SVC +$EF: row of its damage table ($0A712A)


class Projectile(NamedTuple):
    spawn_frame: int            # state frame on which SVC first draws the projectile
    offset_x: int               # px in front of the thrower's origin
    offset_y: int               # px above the floor
    svc_object: int             # SVC routine that initialises the projectile object
    # (bottom, top) px above the floor of the box that meets other projectiles; None keeps SVC's box.
    # What the projectile hits is always SVC's own attack box.
    clash_height: Optional[Tuple[int, int]] = None


class Special(NamedTuple):
    name: str
    motion: str
    svc_action: int             # SVC action the command evaluator selects
    svc_request: int            # SVC address that requests the first animation (+$72)
    strengths: Tuple[Strength, ...]
    projectile: Optional[Projectile] = None
    svc_hit_loss: Optional[Tuple[int, int]] = None   # measured SVC life lost on hit, of 224
    svc_chip_loss: Optional[int] = None              # measured SVC life lost on block, of 224
    aerial: bool = False
    status: str = "HYPOTHESIS"
    start_sound_row: Optional[int] = None            # SVC sound row requested when the move starts
    spawn_sound_row: Optional[int] = None            # SVC sound row requested when it spawns its projectile

    def scenarios(self):
        """(special, strength) pairs, one native scenario per side each."""
        return tuple((self, strength) for strength in self.strengths)


def validate(specials):
    """Reject rows that the generators cannot use; return the rows."""
    states = set()
    for special in specials:
        if special.motion not in MOTIONS:
            raise ValueError(f"{special.name}: unknown motion {special.motion!r}")
        if not special.strengths:
            raise ValueError(f"{special.name}: no strengths")
        for strength in special.strengths:
            if strength.button not in "abcd" or len(strength.button) != 1:
                raise ValueError(f"{special.name}: bad button {strength.button!r}")
            if not 0x070 <= strength.state <= 0x0CF or strength.state in states:
                raise ValueError(f"{special.name}: state ${strength.state:03X} is outside the special range or reused")
            states.add(strength.state)
            if (strength.projectile_animation is None) != (special.projectile is None):
                raise ValueError(f"{special.name}: projectile strength without a projectile row, or the reverse")
    return tuple(specials)
