"""Guile's moveset definitions for KOF 2003 Slot $30 (Ticket 05).

[DEPRECATED / ARCHIVED by ADR 0005]:
Manual Python dictionary moveset definition. Superseded by automated deterministic binary
extraction via svc_extract.py and template-free native C state machines (ADR 0005).
Do NOT use as a pattern for new fighters.

Defines Guile (SVC Table 19 / $13) animation records, timings, and action mappings.
All record addresses are 68000 addresses in SVC Chaos ROM; durations are frames.
Guile is a charge projectile and charge flash-kick fighter.

Zero ROM data, zero copyright material.
"""

END_RESTART, END_HOLD = 0x40, 0x80
TEMPLATE = 'template'

TABLE = 19  # SVC Table ID ($13 = 19)
NAME = 'Guile'

# Name plate letters: G of GATO, U of DUOLON, I of YURI, L and E of LEONA
LETTER_SOURCES = [(0x1E, 0), (0x02, 1), (0x10, 3), (0x18, 0), (0x18, 1)]

# Blank sequence for unused children/sparks
BLANK = [(None, 1)]

# Action Numbers
IDLE = 0x00
WALK_FWD = 0x01
WALK_BACK = 0x02
PREJUMP = 0x03
JUMP_RISE = 0x04
JUMP_FALL = 0x05
JUMP_LAND = 0x06

# Crouching Actions
CROUCH_DOWN = 0x38
CROUCH_IDLE = 0x39
CROUCH_UP = 0x3A
CROUCH_DOWN_CROSS = 0x3B
CROUCH_GUARD = 0x3E
CROUCH_GUARD_HOLD = 0x3F

# Standing Guard
STANDING_GUARD = 0x3C
STANDING_GUARD_RELEASE = 0x3D

# Run & Backstep Actions
RUN_START = 0x44
RUN_LOOP = 0x45
RUN_STOP = 0x46
BACKSTEP_START = 0x47
BACKSTEP_HOP = 0x48
BACKSTEP_LAND = 0x49

# Evasive Rolls
FORWARD_ROLL_START = 0x4A
FORWARD_ROLL_ACTIVE = 0x4B
FORWARD_ROLL_END = 0x4C
BACK_ROLL_START = 0x4D
BACK_ROLL_ACTIVE = 0x4E
BACK_ROLL_END = 0x4F

# Standing Normals (Universal states $40-$49)
STAND_A_FAR = 0x70
STAND_A_CLOSE = 0x71
STAND_B_FAR = 0x78
STAND_B_CLOSE = 0x79
STAND_C_FAR = 0x81
STAND_C_CLOSE = 0x82
STAND_D_FAR = 0x8A
STAND_D_CLOSE = 0x8B
STAND_CD = 0x83
BLOWBACK = 0x5E

# Crouching Normals (Dispatched via Native C Hook states 0x74-0x77)
CROUCH_A = 0x74
CROUCH_B = 0x75
CROUCH_C = 0x76
CROUCH_D = 0x77

# Jumping / Hop Normals (Universal states $4C, $4F, $52, $55, $57 air)
JUMP_A_HOP = 0x72
JUMP_A_NEUTRAL = 0x168
JUMP_A_NEUTRAL_FALL = 0x169
JUMP_A_FWD = 0x15C
JUMP_A_BACK = 0x150

JUMP_B_HOP = 0x7B
JUMP_B_NEUTRAL = 0x16E
JUMP_B_NEUTRAL_FALL = 0x16F
JUMP_B_FWD = 0x15F
JUMP_B_BACK = 0x153

JUMP_C_HOP = 0x84
JUMP_C_NEUTRAL = 0x174
JUMP_C_NEUTRAL_FALL = 0x175
JUMP_C_FWD = 0x162
JUMP_C_BACK = 0x156

JUMP_D_HOP = 0x8D
JUMP_D_NEUTRAL = 0x17A
JUMP_D_NEUTRAL_FALL = 0x17B
JUMP_D_FWD = 0x165
JUMP_D_BACK = 0x159

JUMP_CD_NEUTRAL = 0x17E
JUMP_CD_FWD = 0x167
JUMP_CD_BACK = 0x15B

# Special Moves & Supers
SONIC_BOOM_A = 0xA0
SONIC_BOOM_C = 0xA1
SOMERSAULT_B = 0xA7
SOMERSAULT_B_LAND = 0xA8
SOMERSAULT_D = 0xA9
SOMERSAULT_D_LAND = 0xAA
STRIKE = 0xAB
STRIKE_LAND = 0xAC
SLASH = 0xB1
HURRICANE = 0xB0

# Projectiles, trails, and sparks
BULLET_FLIGHTS = (0x390, 0x391, 0x397, 0x399)
BULLET_HITS = (0x398, 0x39A)
TRAILS = (0x392, 0x393, 0x394, 0x395, 0x396)
SPARKS = (0x39B, 0x39C, 0x39D, 0x39E, 0x39F, 0x3A0)

# Actions whose motion the Native C Dispatch Hooks own (src/kof2003_hooks.c):
# the Neutral Template strips their step commands so no velocity is inherited from the template.
HOOK_ACTIONS = (
    SONIC_BOOM_A, SONIC_BOOM_C, SOMERSAULT_B, SOMERSAULT_B_LAND,
    SOMERSAULT_D, SOMERSAULT_D_LAND, STRIKE, STRIKE_LAND, SLASH,
    HURRICANE, CROUCH_A, CROUCH_B, CROUCH_C, CROUCH_D,
)


def run(first, durations):
    """Consecutive 6-byte SVC records starting at `first` with their measured frames."""
    return [(first + 6 * k, d) for k, d in enumerate(durations)]


# Guile SVC Animations (verified from SVC Table 19 index $0A1830 and script table $25AA9E)
IDLE_RECORDS = run(0x230CB4, [5] * 8)
WALK_FWD_RECORDS = run(0x230CE4, [5] * 6)
WALK_BACK_RECORDS = run(0x230D08, [6] * 6)

PREJUMP_RECORDS = [(0x230D2C, 4)]
JUMP_RISE_RECORDS = run(0x230D44, [7, 4, 4, 2])
JUMP_FALL_RECORDS = run(0x230D68, [4, 4, 4, 2])
JUMP_LAND_RECORDS = [(0x230D38, 3)]

# Crouching actions (SVC Anim 0x20, 0x21, 0x22, 0x23, 0x24)
CROUCH_DOWN_RECORDS = [(0x230EFA, 2)]
CROUCH_IDLE_RECORDS = [(0x230F00, 6)]
CROUCH_UP_RECORDS = [(0x230F06, 2)]
CROUCH_GUARD_RECORDS = run(0x230F0C, [4, 3, 3])
CROUCH_GUARD_HOLD_RECORDS = [(0x230F1E, 17)]

# Standing guard (SVC Anim 0x1D, 0x1E, 0x1F)
STANDING_GUARD_RECORDS = run(0x230ED0, [4, 3, 3]) + [(0x230EE2, 17)]
STANDING_GUARD_RELEASE_RECORDS = run(0x230EE8, [3, 3, 4])

# Real Run & Backstep (SVC Anim 0x26, 0x27, 0x28)
RUN_START_RECORDS = [(0x230F36, 3)]
RUN_LOOP_RECORDS = run(0x230F3C, [4] * 6)
RUN_STOP_RECORDS = [(0x230F5A, 3)]

BACKSTEP_START_RECORDS = [(0x230F60, 2)]
BACKSTEP_HOP_RECORDS = [(0x230F66, 3), (0x230F6C, 2), (0x230F72, 4), (0x230F78, 9), (0x230F7E, 2)]
BACKSTEP_LAND_RECORDS = [(0x230F84, 3)]

# Evasive Rolls (SVC Anim 0x45)
ROLL_FWD_START_RECORDS = [(0x231062, 3), (0x23105C, 3)]
ROLL_FWD_ACTIVE_RECORDS = [(0x231062, 10), (0x23105C, 10)]
ROLL_FWD_END_RECORDS = [(0x23105C, 3), (0x231062, 3)]

ROLL_BACK_START_RECORDS = [(0x23105C, 3), (0x231062, 3)]
ROLL_BACK_ACTIVE_RECORDS = [(0x23105C, 10), (0x231062, 10)]
ROLL_BACK_END_RECORDS = [(0x231062, 3), (0x23105C, 3)]

# Standing Normals (SVC Anim 0x4F, 0x51, 0x52, 0x54, 0x5A, 0x5B, 0x5C, 0x5D)
STAND_A_CLOSE_RECORDS = run(0x2311E8, [2, 3, 6])
STAND_A_FAR_RECORDS = run(0x2311FA, [2, 3, 6])
STAND_B_CLOSE_RECORDS = run(0x23120C, [4, 2, 11, 4, 2])
STAND_B_FAR_RECORDS = run(0x23122A, [4, 2, 11, 4, 2])
STAND_C_CLOSE_RECORDS = run(0x23125A, [4, 2, 8, 3, 3, 2, 2, 2])
STAND_C_FAR_RECORDS = run(0x23128A, [4, 3, 8, 3, 3, 2, 2, 2])
STAND_D_CLOSE_RECORDS = run(0x2312BA, [2, 2, 2, 2, 11, 3, 3, 2])
STAND_D_FAR_RECORDS = run(0x2312EA, [4, 2, 9, 4, 2])
STAND_CD_RECORDS = run(0x231644, [2] * 14 + [3])

# Crouching Normals (SVC Anim 0x58, 0x61, 0x62, 0x63)
CROUCH_A_RECORDS = run(0x231248, [2, 3, 6])
CROUCH_B_RECORDS = run(0x231308, [2, 2, 2, 2, 2, 3, 3, 3, 2, 2])
CROUCH_C_RECORDS = run(0x231344, [1, 1, 1, 1, 1, 1, 1, 2, 2, 5, 2, 2, 2])
CROUCH_D_RECORDS = run(0x231392, [2, 2, 2, 2, 2, 2, 5, 3, 3, 3, 2, 2])

# Jumping Normals (SVC Anim 0x66, 0x6A, 0x6B, 0x6C)
JUMP_A_RECORDS = run(0x2313F8, [2, 2, 2, 2, 2, 6, 2, 2, 2])
JUMP_B_RECORDS = run(0x23142E, [2, 1, 1, 1, 1, 2, 3, 3, 7, 3, 2, 2, 2, 2])
JUMP_C_RECORDS = run(0x231482, [2, 1, 1, 1, 1, 1, 1, 2, 2, 2, 3, 2, 2, 2, 2, 2, 2])
JUMP_D_RECORDS = run(0x2314E8, [2, 2, 2, 2, 2, 2, 2, 5, 3, 3, 2, 2])

# Specials & Supers
SB_A = [(0x2319E0, 1), (0x2319E6, 1), (0x2319EC, 1), (0x2319F2, 1), (0x2319FE, 1), (0x231A0A, 1),
        (0x231A16, 2), (0x231A22, 2), (0x231A2E, 2), (0x231A34, 5), (0x231A3A, 7), (0x231A40, 7)]
SB_C = [(0x231A46, 1), (0x231A4C, 1), (0x231A52, 1), (0x231A58, 1), (0x231A64, 1), (0x231A70, 1),
        (0x231A7C, 2), (0x231A88, 2), (0x231A94, 4), (0x231A9A, 7), (0x231AA0, 7), (0x231AA6, 8)]
SB_FLIGHT = run(0x231AD0, [2] * 6)

SK_RISE = [(0x2321BA, 1), (0x2321C0, 1), (0x2321C6, 1), (0x2321CC, 1), (0x2321D2, 1), (0x2321D8, 2),
           (0x232220, 1), (0x232226, 1), (0x23222C, 1), (0x232232, 2), (0x232238, 13), (0x23223E, 2),
           (0x232244, 2), (0x23224A, 2), (0x232250, 2), (0x232256, 2), (0x23225C, 1)]
SK_LAND = [(0x232274, 4), (0x23227A, 4), (0x232280, 9), (0x232292, 6), (0x232298, 6)]
SK_TRAIL = [(0x2322B6, 1), (0x2322BC, 1), (0x2322C2, 1), (0x2322C8, 19)]

STRIKE_AIR = ([(0x231EF6, 30), (0x231F02, 3), (0x231F08, 11), (0x231F0E, 2)] + run(0x231F14, [1] * 5) +
              [(0x231F32, 9), (0x231F38, 2)] + run(0x231F3E, [1] * 12) + [(0x231F86, 9), (0x231F8C, 2), (0x231F92, 2)] +
              run(0x231F98, [1] * 8) + [(0x231FC8, 9), (0x231FCE, 2)] + run(0x231FD4, [1] * 5) +
              [(0x231FF2, 2)] + run(0x2320EE, [1] * 5) + [(0x23210C, 30)])
STRIKE_LAND_RECORDS = [(0x232112, 4), (0x232118, 3), (0x23211E, 3), (0x232124, 2), (0x23212A, 2),
                       (0x232130, 2), (0x232136, 2), (0x23213C, 11)]

SLASH_RECORDS = ([(0x231EFC, 30), (0x231FF8, 3), (0x231FFE, 11), (0x232004, 2)] + run(0x23200A, [1] * 5) +
                 [(0x232028, 9), (0x23202E, 2)] + run(0x232034, [1] * 12) + [(0x23207C, 9), (0x232082, 2),
                 (0x232088, 2)] + run(0x23208E, [1] * 8) + [(0x2320BE, 9), (0x2320C4, 2)] +
                 run(0x2320CA, [1] * 5) + [(0x2320E8, 2)] + run(0x2320E8, [1] * 5) + [(0x232160, 30)] +
                 [(0x232166, 4), (0x23216C, 3), (0x232172, 3), (0x232178, 2), (0x23217E, 2), (0x232184, 2),
                  (0x23218A, 2), (0x232190, 11)])

HURRICANE_RECORDS = ([(0x231BD8, 1), (0x231BDE, 1), (0x231BE4, 29), (0x231BEA, 1), (0x231BF6, 1),
                      (0x231C02, 1), (0x231C0E, 2), (0x231C1A, 2), (0x231C26, 3)] +
                     run(0x231C3E, [2, 2, 2]) * 9 + [(0x231C62, 9), (0x231C68, 3), (0x231C6E, 4)])

HEAVY_STUN = [(0x232784, 12), (0x23278A, 2), (0x232790, 3), (0x232796, 4), (0x23279C, 5), (0x2327A2, 3)]


def action(name, records, end=END_HOLD, cancels=True):
    return dict(name=name, records=records, end=end, timing=TEMPLATE, cancels=cancels)


def build_moveset():
    """Ash's action number -> Guile's records, for legacy unit-test compatibility."""
    moves = {
        SONIC_BOOM_A: action('sonic boom (A)', SB_A, cancels=False),
        SONIC_BOOM_C: action('sonic boom (C)', SB_C, cancels=False),
        SOMERSAULT_B: action('somersault kick (B)', SK_RISE, cancels=False),
        SOMERSAULT_B_LAND: action('somersault kick (B) landing', SK_LAND, cancels=False),
        SOMERSAULT_D: action('somersault kick (D)', SK_RISE, cancels=False),
        SOMERSAULT_D_LAND: action('somersault kick (D) landing', SK_LAND, cancels=False),
        STRIKE: action('somersault strike (super)', STRIKE_AIR, cancels=False),
        STRIKE_LAND: action('somersault strike landing', STRIKE_LAND_RECORDS, cancels=False),
        SLASH: action('somersault slash (super)', SLASH_RECORDS, cancels=False),
        HURRICANE: action('sonic hurricane (leader super)', HURRICANE_RECORDS, cancels=False),
        BLOWBACK: action('C+D blowback (heavy hit-stun art)', HEAVY_STUN),
    }
    for child in BULLET_FLIGHTS:
        moves[child] = action(f'sonic boom projectile (Ash child 0x{child:X})', SB_FLIGHT, END_RESTART)
    for child in BULLET_HITS:
        moves[child] = action(f'sonic boom projectile hit (Ash child 0x{child:X})', SB_FLIGHT)
    for child in TRAILS:
        moves[child] = action(f'somersault kick trail (Ash child 0x{child:X})', SK_TRAIL)
    for child in SPARKS:
        moves[child] = action(f'blank (Ash spark 0x{child:X}, no Guile art)', BLANK)
    return moves


MOVESET = build_moveset()


def build_guile_actions():
    """Build the comprehensive action dictionary for Guile V2."""
    actions = {
        IDLE: dict(name='idle', records=IDLE_RECORDS, end=END_RESTART),
        WALK_FWD: dict(name='walk forward', records=WALK_FWD_RECORDS, end=END_RESTART, travel=(92, 30)),
        WALK_BACK: dict(name='walk back', records=WALK_BACK_RECORDS, end=END_RESTART, travel=(-111, 36)),
        PREJUMP: dict(name='prejump', records=PREJUMP_RECORDS, end=END_HOLD),
        JUMP_RISE: dict(name='jump rise', records=JUMP_RISE_RECORDS, end=END_RESTART),
        JUMP_FALL: dict(name='jump fall', records=JUMP_FALL_RECORDS, end=END_RESTART),
        JUMP_LAND: dict(name='jump land', records=JUMP_LAND_RECORDS, end=END_HOLD),

        CROUCH_DOWN: dict(name='crouch down', records=CROUCH_DOWN_RECORDS, end=END_HOLD),
        CROUCH_IDLE: dict(name='crouch idle', records=CROUCH_IDLE_RECORDS, end=END_RESTART),
        CROUCH_UP: dict(name='crouch up', records=CROUCH_UP_RECORDS, end=END_HOLD),
        CROUCH_DOWN_CROSS: dict(name='crouch down cross', records=CROUCH_DOWN_RECORDS, end=END_HOLD),
        CROUCH_GUARD: dict(name='crouch guard', records=CROUCH_GUARD_RECORDS, end=END_HOLD),
        CROUCH_GUARD_HOLD: dict(name='crouch guard hold', records=CROUCH_GUARD_HOLD_RECORDS, end=END_HOLD),

        STANDING_GUARD: dict(name='standing guard', records=STANDING_GUARD_RECORDS, end=END_HOLD),
        STANDING_GUARD_RELEASE: dict(name='standing guard release', records=STANDING_GUARD_RELEASE_RECORDS, end=END_HOLD),

        RUN_START: dict(name='run start', records=RUN_START_RECORDS, end=END_HOLD),
        RUN_LOOP: dict(name='run loop', records=RUN_LOOP_RECORDS, end=END_RESTART),
        RUN_STOP: dict(name='run stop', records=RUN_STOP_RECORDS, end=END_HOLD),

        BACKSTEP_START: dict(name='backstep start', records=BACKSTEP_START_RECORDS, end=END_HOLD),
        BACKSTEP_HOP: dict(name='backstep hop', records=BACKSTEP_HOP_RECORDS, end=END_HOLD),
        BACKSTEP_LAND: dict(name='backstep land', records=BACKSTEP_LAND_RECORDS, end=END_HOLD),

        FORWARD_ROLL_START: dict(name='fwd roll start', records=ROLL_FWD_START_RECORDS, end=END_HOLD),
        FORWARD_ROLL_ACTIVE: dict(name='fwd roll active', records=ROLL_FWD_ACTIVE_RECORDS, end=END_HOLD),
        FORWARD_ROLL_END: dict(name='fwd roll end', records=ROLL_FWD_END_RECORDS, end=END_HOLD),

        BACK_ROLL_START: dict(name='back roll start', records=ROLL_BACK_START_RECORDS, end=END_HOLD),
        BACK_ROLL_ACTIVE: dict(name='back roll active', records=ROLL_BACK_ACTIVE_RECORDS, end=END_HOLD),
        BACK_ROLL_END: dict(name='back roll end', records=ROLL_BACK_END_RECORDS, end=END_HOLD),

        STAND_A_FAR: dict(name='standing A (far)', records=STAND_A_FAR_RECORDS, end=END_HOLD, sound=0x404D),
        STAND_A_CLOSE: dict(name='standing A (close)', records=STAND_A_CLOSE_RECORDS, end=END_HOLD, sound=0x404D),
        STAND_B_FAR: dict(name='far B', records=STAND_B_FAR_RECORDS, end=END_HOLD, timing=TEMPLATE),
        STAND_B_CLOSE: dict(name='close B', records=STAND_B_CLOSE_RECORDS, end=END_HOLD, timing=TEMPLATE),
        STAND_C_FAR: dict(name='far C', records=STAND_C_FAR_RECORDS, end=END_HOLD, timing=TEMPLATE),
        STAND_C_CLOSE: dict(name='close C', records=STAND_C_CLOSE_RECORDS, end=END_HOLD, timing=TEMPLATE),
        STAND_D_FAR: dict(name='far D', records=STAND_D_FAR_RECORDS, end=END_HOLD, timing=TEMPLATE),
        STAND_D_CLOSE: dict(name='close D', records=STAND_D_CLOSE_RECORDS, end=END_HOLD, timing=TEMPLATE),
        STAND_CD: dict(name='guard cancel attack (CD)', records=STAND_CD_RECORDS, end=END_HOLD),
        BLOWBACK: dict(name='blowback', records=STAND_CD_RECORDS, end=END_HOLD, timing=TEMPLATE),

        CROUCH_A: dict(name='crouch A', records=CROUCH_A_RECORDS, end=END_HOLD, timing=TEMPLATE),
        CROUCH_B: dict(name='crouch B', records=CROUCH_B_RECORDS, end=END_HOLD, timing=TEMPLATE),
        CROUCH_C: dict(name='crouch C', records=CROUCH_C_RECORDS, end=END_HOLD, timing=TEMPLATE),
        CROUCH_D: dict(name='crouch D', records=CROUCH_D_RECORDS, end=END_HOLD, timing=TEMPLATE),

        JUMP_A_HOP: dict(name='jump A hop', records=JUMP_A_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_A_NEUTRAL: dict(name='jump A neutral', records=JUMP_A_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_A_NEUTRAL_FALL: dict(name='jump A neutral fall', records=JUMP_A_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_A_FWD: dict(name='jump A fwd', records=JUMP_A_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_A_BACK: dict(name='jump A back', records=JUMP_A_RECORDS, end=END_HOLD, timing=TEMPLATE),

        JUMP_B_HOP: dict(name='jump B hop', records=JUMP_B_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_B_NEUTRAL: dict(name='jump B neutral', records=JUMP_B_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_B_NEUTRAL_FALL: dict(name='jump B neutral fall', records=JUMP_B_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_B_FWD: dict(name='jump B fwd', records=JUMP_B_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_B_BACK: dict(name='jump B back', records=JUMP_B_RECORDS, end=END_HOLD, timing=TEMPLATE),

        JUMP_C_HOP: dict(name='jump C hop', records=JUMP_C_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_C_NEUTRAL: dict(name='jump C neutral', records=JUMP_C_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_C_NEUTRAL_FALL: dict(name='jump C neutral fall', records=JUMP_C_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_C_FWD: dict(name='jump C fwd', records=JUMP_C_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_C_BACK: dict(name='jump C back', records=JUMP_C_RECORDS, end=END_HOLD, timing=TEMPLATE),

        JUMP_D_HOP: dict(name='jump D hop', records=JUMP_D_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_D_NEUTRAL: dict(name='jump D neutral', records=JUMP_D_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_D_NEUTRAL_FALL: dict(name='jump D neutral fall', records=JUMP_D_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_D_FWD: dict(name='jump D fwd', records=JUMP_D_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_D_BACK: dict(name='jump D back', records=JUMP_D_RECORDS, end=END_HOLD, timing=TEMPLATE),

        JUMP_CD_NEUTRAL: dict(name='jump CD neutral', records=JUMP_D_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_CD_FWD: dict(name='jump CD fwd', records=JUMP_D_RECORDS, end=END_HOLD, timing=TEMPLATE),
        JUMP_CD_BACK: dict(name='jump CD back', records=JUMP_D_RECORDS, end=END_HOLD, timing=TEMPLATE),

    }

    # Add specials, supers, and children from MOVESET
    actions.update(MOVESET)

    return actions


GUILE_ACTIONS = build_guile_actions()
