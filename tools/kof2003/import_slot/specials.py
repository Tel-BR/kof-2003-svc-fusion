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
# The two charge motions use the stock charge records (Ash's); the pattern motions name a shape that the
# build finds in the supplied program (special_records); the single directions are command attacks.
MOTIONS = ("charge-back-forward", "charge-down-up", "forward", "back", "down", "down-forward", "run",
           "quarter-circle-forward", "quarter-circle-back", "half-circle-forward", "half-circle-back",
           "forward-down-down-forward", "back-down-down-back", "button")


class Arc(NamedTuple):
    """SVC launch kinematics for rising specials and hopping command attacks (16.16 px/frame)."""
    vx: int                     # horizontal speed, 16.16 px/frame
    vy: int                     # vertical launch speed, 16.16 px/frame
    gravity: int                # gravity subtracted each frame, 16.16 px/frame^2
    stop_vx_at_apex: bool = False  # True when SVC drops vx on the fall phase (Somersault Kick)
    vx_window: Optional[int] = None  # SVC moves x only while |vy| <= this (df+D `$04F228`), 16.16


class Teleport(NamedTuple):
    """SVC vanish/hidden/reappear teleport (ground, or air with an attackable fall)."""
    hidden_animation: int       # SVC animation while vanished (no hurtbox)
    reappear_animation: int     # SVC animation on reappear (after shift_x)
    shift_x: int                # instant horizontal shift in facing direction, px
    fall_animation: Optional[int] = None      # air teleport fall animation ($09C)
    fall_vy: int = -2 * ONE_PIXEL             # 16.16 px/frame (-2 px/f in SVC)
    fall_gravity: int = 0x8000                # 16.16 px/frame^2 (0.5 in SVC)
    reappear_sound_row: Optional[int] = None  # SVC sound row played on reappear


class Bounce(NamedTuple):
    """What a stomp does after it hits: the opponent's head bounces the attacker back up (Yousou Kyaku)."""
    state: int                  # fighter state of the bounce, outside the strengths' states
    animation: int              # SVC animation played while bouncing
    arc: Arc                    # bounce launch kinematics, 16.16 px/frame
    jump_state: int             # forward/back air state whose landing and cancel rules the bounce borrows
    carry_vx: int = 0           # 16.16 px/frame added to the jump's own horizontal speed (0 = vertical bounce)


class Strength(NamedTuple):
    button: str                 # 'a', 'b', 'c' or 'd' (or two together: 'ac', 'bd')
    state: int                  # state in the fighter's own 721-entry table
    svc_animation: int          # SVC animation the move requests (light/heavy variant)
    svc_frames: int             # measured SVC state length, frames
    projectile_animation: Optional[int] = None
    projectile_speed: Optional[int] = None  # 16.16 px per frame, from the SVC action
    svc_attack_index: Optional[int] = None  # SVC +$EF: row of its damage table ($0A712A)
    # Per-strength projectile spawn (state frame, px in front, px above the floor), when the strengths differ
    # (Kikoken A dissipates at the spawn point, C leaves the hand): overrides the special's Projectile row.
    projectile_spawn: Optional[Tuple[int, int, int]] = None
    # Multi-phase rising/hopping moves (startup -> rise -> optional fall -> landing recovery)
    rise_animation: Optional[int] = None
    fall_animation: Optional[int] = None
    land_animation: Optional[int] = None
    effect_animation: Optional[int] = None
    arc: Optional[Arc] = None
    svc_hit_loss: Optional[Tuple[int, int]] = None   # per-strength hit loss override, of 224
    # Multi-phase ground moves (attached flames: startup -> hold -> recovery; slides: startup -> slide -> recovery)
    hold_animation: Optional[int] = None
    recovery_animation: Optional[int] = None
    slide: Optional[Tuple[int, int]] = None          # (vx 16.16 px/frame, SVC 0.16 x_scale decel)
    teleport: Optional[Teleport] = None
    knockdown: Optional[bool] = None                 # per-strength knockdown override (e.g. df+D sweep)
    svc_hit_series: Optional[Tuple[int, ...]] = None  # measured SVC life lost per hit, of 224 (multi-hit moves)
    start_sound_row: Optional[int] = None            # per-strength start voice override (e.g. air dive C vs D)
    extra_start_sound_row: Optional[int] = None      # per-strength second start sound override
    # How many separate times the move hits a standing opponent in SVC (VERIFIED RUNTIME); the native scenarios
    # check it. None means one hit (or a count the build does not constrain).
    svc_hits: Optional[int] = None
    final_hit_extra_half_width: int = 0              # port-specific allowance in pixels
    # (vx 16.16 px/frame, cycles): the move spins on the spot, issuing its spin action `cycles` times
    # (Spinning Bird Kick). Needs hold_animation (the spin) and recovery_animation.
    spin: Optional[Tuple[int, int]] = None
    # State frame from which a chained row (Special.chain_from) is accepted, until landing (Youshi Ken).
    cancel_from_frame: Optional[int] = None


class Projectile(NamedTuple):
    spawn_frame: int            # state frame on which SVC first draws the projectile
    offset_x: int               # px in front of the thrower's origin
    offset_y: int               # px above the floor
    svc_object: int             # SVC routine that initialises the projectile object
    # (bottom, top) px above the floor of the box that meets other projectiles; None keeps SVC's box.
    # What the projectile hits is always SVC's own attack box.
    clash_height: Optional[Tuple[int, int]] = None
    # SVC animation the projectile plays when it ends on a hit, a guard or a clash (the shared impact spark
    # stays KOF 2003's); None deletes the object at once, as the Sonic Boom does.
    vanish_animation: Optional[int] = None
    # SVC animation table the vanish comes from, when it is not the fighter's own (Kikoken's burst is in table
    # $25); None means the fighter's own table.
    vanish_table: Optional[int] = None
    # True for attached flames (Yoga Flame / Yoga Blast): stationary, follows owner, vanishes on owner hurt or end.
    follow_owner: bool = False
    knockdown: bool = False     # True when the projectile knocks down on hit (Yoga Flame / Yoga Blast)
    # True for fire: every attack step of the projectile carries KOF 2003's burn class (the stock red fire),
    # so a hit burns the opponent as Kyo's fire does. SVC burns on these hits (VERIFIED RUNTIME).
    burn: bool = False
    contact_hold_frames: Optional[int] = None       # shorten the owner's hold on hit
    recover_on_guard: bool = False                  # guard also qualifies as contact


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
    air_height: Optional[int] = None                 # minimum height of an aerial row, in the reader's units
    aerial_jump: Optional[str] = None                # jump the aerial row needs ('up-forward' for Youshi Ken)
    status: str = "HYPOTHESIS"
    start_sound_row: Optional[int] = None            # SVC sound row requested when the move starts
    spawn_sound_row: Optional[int] = None            # SVC sound row requested when it spawns its projectile
    # Step 2 additions: ground command attacks and rising specials
    command_attack: bool = False                     # direction + button (no chip, normal-class guard/gauge)
    alt_motion: Optional[str] = None                 # second accepted motion for the same state (e.g. Knee Bazooka)
    low: bool = False                                # must be guarded crouching (Slide Kick)
    overhead: bool = False                           # must be guarded standing (Hazanshu)
    air_normal_hit: bool = False                     # an airborne opponent it hits recovers, as from a jump attack
    normal_chain: bool = False                       # command attack a special-cancelable normal may chain into
    crouch_end: bool = False                         # ends in crouching idle ($005) instead of standing ($000)
    knockdown: bool = False                          # launches/knocks down on hit (Somersault Kick)
    extra_start_sound_row: Optional[int] = None      # second SVC sound row played at start (Somersault sfx)
    extra_spawn_sound_row: Optional[int] = None      # second SVC sound row played on spawn (Yoga Blast flame sfx)
    bounce: Optional[Bounce] = None                  # what a landed stomp does next (Yousou Kyaku)
    # name of the row whose cancel list holds this row (Youshi Ken's second C)
    chain_from: Optional[str] = None

    def motions(self):
        return (self.motion, self.alt_motion) if self.alt_motion else (self.motion,)

    def scenarios(self):
        """(special, strength) pairs, one native scenario per side each."""
        return tuple((self, strength) for strength in self.strengths)


def validate(specials):
    """Reject rows that the generators cannot use; return the rows."""
    states = set()
    names = {special.name: special for special in specials}
    for special in specials:
        for motion in special.motions():
            if motion not in MOTIONS:
                raise ValueError(f"{special.name}: unknown motion {motion!r}")
        if not special.strengths:
            raise ValueError(f"{special.name}: no strengths")
        projectile = special.projectile
        if projectile:
            hold = projectile.contact_hold_frames
            if hold is not None and (not 1 <= hold < 0x80 or not projectile.follow_owner
                                     or projectile.vanish_animation is None):
                raise ValueError(f"{special.name}: contact hold needs an attached projectile with a vanish action")
            if projectile.recover_on_guard and hold is None:
                raise ValueError(f"{special.name}: guard recovery needs a contact hold")
            if projectile.vanish_table is not None and projectile.vanish_animation is None:
                raise ValueError(f"{special.name}: a vanish table needs a vanish animation")
        if special.aerial and not special.air_height:
            raise ValueError(f"{special.name}: an aerial row needs its air_height")
        if special.bounce:
            bounce = special.bounce
            if not (special.aerial and special.command_attack):
                raise ValueError(f"{special.name}: a bounce belongs to an aerial command attack")
            if not 0x070 <= bounce.state <= 0x0CF or bounce.state in states:
                raise ValueError(f"{special.name}: bounce state ${bounce.state:03X} is outside the special range or reused")
            states.add(bounce.state)
        if special.chain_from is not None:
            parent = names.get(special.chain_from)
            if parent is None or parent is special:
                raise ValueError(f"{special.name}: chain_from names no other row")
            if not special.aerial or not parent.aerial:
                raise ValueError(f"{special.name}: a chained row and its parent are both aerial")
            if not any(strength.cancel_from_frame is not None for strength in parent.strengths):
                raise ValueError(f"{special.name}: its parent {parent.name} declares no cancel_from_frame")
        for strength in special.strengths:
            # One button, or two pressed together ("ac", "bd"): the reader takes both bits in one record.
            if (not 1 <= len(strength.button) <= 2 or len(set(strength.button)) != len(strength.button)
                    or any(letter not in "abcd" for letter in strength.button)):
                raise ValueError(f"{special.name}: bad buttons {strength.button!r}")
            if not 0x070 <= strength.state <= 0x0CF or strength.state in states:
                raise ValueError(f"{special.name}: state ${strength.state:03X} is outside the special range or reused")
            states.add(strength.state)
            if strength.final_hit_extra_half_width and (
                    strength.final_hit_extra_half_width < 0 or strength.svc_hits != 2
                    or not special.command_attack or special.aerial or special.projectile
                    or strength.teleport or strength.slide or strength.rise_animation is not None):
                raise ValueError(f"{special.name}: final-hit allowance requires a two-hit ground command attack")
            if strength.spin is not None:
                vx, cycles = strength.spin
                if vx <= 0 or cycles < 1 or strength.hold_animation is None or strength.recovery_animation is None:
                    raise ValueError(f"{special.name}: a spin needs vx > 0, cycles >= 1, a hold and a recovery animation")
            if strength.cancel_from_frame is not None:
                if not special.aerial or not 0 <= strength.cancel_from_frame < strength.svc_frames:
                    raise ValueError(f"{special.name}: cancel_from_frame must lie inside an aerial move")
                if not any(other.chain_from == special.name for other in specials):
                    raise ValueError(f"{special.name}: cancel_from_frame without a row that chains from it")
            if (strength.projectile_animation is None) != (special.projectile is None):
                raise ValueError(f"{special.name}: projectile strength without a projectile row, or the reverse")
    return tuple(specials)
