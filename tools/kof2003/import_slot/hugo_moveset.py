"""Hugo's moveset definitions for KOF 2003 Slot $30 (Ticket 05).

[DEPRECATED / ARCHIVED by ADR 0005]:
Manual Python dictionary moveset definition. Superseded by automated deterministic binary
extraction via svc_extract.py and template-free native C state machines (ADR 0005).
Do NOT use as a pattern for new fighters.

Defines Hugo (SVC Table 26 / $1A) animation records, timings, and action mappings.
All record addresses are 68000 addresses in SVC Chaos ROM; durations are frames.
Hugo is a projectile-free strike and command-grab fighter.

Zero ROM data, zero copyright material.
"""

END_RESTART, END_HOLD = 0x40, 0x80
TEMPLATE = 'template'

TABLE = 26  # SVC Table ID ($1A = 26)
NAME = 'Hugo'

# Name plate letters: H (from ASH), U (from DUOLON), G (from GATO), O (from DUOLON)
LETTER_SOURCES = [(0x00, 2), (0x02, 1), (0x1E, 0), (0x02, 2)]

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

# Crouching Actions (KOF 2003 states $29, $2A, $2B dispatch actions $38, $39, $3A)
CROUCH_DOWN = 0x38
CROUCH_IDLE = 0x39
CROUCH_UP = 0x3A
CROUCH_DOWN_CROSS = 0x3B
CROUCH_IDLE_CROSS = 0x3C
CROUCH_UP_CROSS = 0x3D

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

# Crouching Normals (Universal states $4C, $4F, $52, $55 ground)
CROUCH_A = 0x72
CROUCH_A_FALL = 0x73
CROUCH_B = 0x7B
CROUCH_B_FALL = 0x7C
CROUCH_C = 0x84
CROUCH_C_FALL = 0x85
CROUCH_D = 0x8D
CROUCH_D_FALL = 0x8E

# Jumping Normals (Universal states $4C, $4F, $52, $55, $57 air)
JUMP_A_NEUTRAL = 0x168
JUMP_A_NEUTRAL_FALL = 0x169
JUMP_A_FWD = 0x15C
JUMP_A_BACK = 0x150

JUMP_B_NEUTRAL = 0x16E
JUMP_B_NEUTRAL_FALL = 0x16F
JUMP_B_FWD = 0x15F
JUMP_B_BACK = 0x153

JUMP_C_NEUTRAL = 0x174
JUMP_C_NEUTRAL_FALL = 0x175
JUMP_C_FWD = 0x162
JUMP_C_BACK = 0x156

JUMP_D_NEUTRAL = 0x17A
JUMP_D_NEUTRAL_FALL = 0x17B
JUMP_D_FWD = 0x165
JUMP_D_BACK = 0x159

JUMP_CD_NEUTRAL = 0x17E
JUMP_CD_FWD = 0x167
JUMP_CD_BACK = 0x15B

# Special Moves
GPB_LIGHT = 0xA0
GPB_HEAVY = 0xA1
LARIAT_LIGHT = 0xA2
LARIAT_HEAVY = 0xA3
MOONSAULT_WHIFF = 0xA4
MOONSAULT_LEAP = 0xA5
MOONSAULT_SLAM = 0xA6
SHOOTDOWN_LEAP = 0xA7
SHOOTDOWN_SLAM = 0xA8
SQUASHER_RUN = 0xA9
SQUASHER_SLAM = 0xAA

# Supers
HAMMER_FRENZY_PUNCH = 0xAB
HAMMER_FRENZY_FINISH = 0xAC
MEGATON_PRESS = 0xAD
HAMMER_MOUNTAIN = 0xAE
BLOWBACK = 0x5E

# Actions of the special moves, whose motion the Native C Dispatch Hooks own (src/kof2003_hooks.c):
# the Neutral Template strips their step commands so no velocity is inherited from the template.
HOOK_ACTIONS = tuple(range(GPB_LIGHT, HAMMER_MOUNTAIN + 1))

# Child entity actions from Ash template neutralized to BLANK
BULLET_FLIGHTS = (0x390, 0x391, 0x397, 0x399)
BULLET_HITS = (0x398, 0x39A)
TRAILS = (0x392, 0x393, 0x394, 0x395, 0x396)
SPARKS = (0x39B, 0x39C, 0x39D, 0x39E, 0x39F, 0x3A0)


def run(first, durations):
    """Consecutive 6-byte SVC records starting at `first` with their measured frames."""
    return [(first + 6 * k, d) for k, d in enumerate(durations)]


# Hugo SVC Animations (verified from SVC Table 26 index $0A189C and script table $275AD6)
IDLE_RECORDS = run(0x23FF8A, [2, 1, 2, 1, 2, 1] + [6] * 14)
WALK_FWD_RECORDS = run(0x240002, [4] + [3] * 13)
WALK_BACK_RECORDS = run(0x240056, [5] + [4] * 13)

PREJUMP_RECORDS = [(0x2400AA, 3)]
JUMP_RISE_RECORDS = run(0x2400B6, [4, 3, 3, 2, 2, 2, 1])
JUMP_FALL_RECORDS = run(0x2400E0, [4, 3, 3, 2, 2])
JUMP_LAND_RECORDS = [(0x2400B0, 3)]

# Crouching actions (SVC Anim 0x18, 0x19, 0x1A)
CROUCH_DOWN_RECORDS = run(0x2401FA, [2, 2, 2])
CROUCH_IDLE_RECORDS = run(0x24020C, [2, 2, 2])
CROUCH_UP_RECORDS = run(0x24021E, [5, 5])

# Evasive Roll (SVC Anim 0x17)
ROLL_RECORDS = run(0x2401BE, [3, 2, 2, 5, 5, 5, 5, 5, 5, 5])

# Adapted Run (adapted sprint loop from Monster Lariat run-up, SVC Anim 0x89/0x4D poses 147-151)
RUN_LOOP_RECORDS = run(0x240C14, [2, 2, 2, 2, 2])

# Standing Normals (SVC Anim 0x50, 0x51, 0x59, 0x5A, 0x62, 0x63, 0x6B, 0x6C)
STAND_A_FAR_RECORDS = run(0x24056C, [3, 2, 1, 3, 2, 2, 2, 1, 1])
STAND_A_CLOSE_RECORDS = run(0x2405A2, [3, 2, 1, 3, 2, 2, 2, 1, 1])
STAND_B_FAR_RECORDS = run(0x24065C, [3, 2, 4, 3, 2, 2, 2])
STAND_B_CLOSE_RECORDS = run(0x240686, [3, 2, 4, 3, 2, 2, 2])
STAND_C_FAR_RECORDS = run(0x24071C, [2, 2, 2, 2, 2, 2, 2, 2, 7, 2, 2, 2, 2, 2, 2, 1])
STAND_C_CLOSE_RECORDS = run(0x24077C, [4, 3, 3, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2])
STAND_D_FAR_RECORDS = run(0x240914, [4, 3, 5, 3, 4, 4, 2, 2, 6, 3, 3, 3, 3, 3, 3])
STAND_D_CLOSE_RECORDS = run(0x24096E, [3, 3, 3, 3, 3, 4, 3, 2, 2, 3, 3, 1, 4, 4, 4, 4, 4, 4, 3, 2, 2, 2])

# Crouching Normals (SVC Anim 0x52, 0x5B, 0x64, 0x6D)
CROUCH_A_RECORDS = run(0x2405D8, [2, 2, 11, 2, 2, 2, 1])
CROUCH_B_RECORDS = run(0x2406B0, [2, 2, 16, 2, 2, 1])
CROUCH_C_RECORDS = run(0x240800, [3, 2, 2, 2, 3, 6, 2, 2, 2, 2, 2, 2])
CROUCH_D_RECORDS = run(0x2409F2, [3, 1, 1, 1, 2, 2, 2, 4, 4, 2, 2, 2, 1])

# Jumping Normals (SVC Anim 0x54, 0x58, 0x5D, 0x61, 0x66, 0x6A, 0x6F, 0x73)
JUMP_A_NEUTRAL_RECORDS = run(0x24062C, [3, 2, 1, 2, 2, 2, 2, 2])
JUMP_A_DIAG_RECORDS = run(0x240602, [2, 2, 11, 2, 2, 2, 1])
JUMP_B_NEUTRAL_RECORDS = run(0x2406F8, [4, 3, 2, 2, 2, 1])
JUMP_B_DIAG_RECORDS = run(0x2406D4, [2, 2, 16, 2, 2, 1])
JUMP_C_NEUTRAL_RECORDS = run(0x240890, [4, 3, 3, 2, 2, 2, 3, 3, 3, 2, 2, 2, 2, 2, 2, 6, 4, 5, 6, 4, 4, 3])
JUMP_C_DIAG_RECORDS = run(0x240848, [2, 2, 2, 2, 3, 6, 2, 2, 2, 2, 2, 2])
JUMP_D_NEUTRAL_RECORDS = run(0x240A8E, [9, 5, 4, 4, 3, 3, 3, 2])
JUMP_D_DIAG_RECORDS = run(0x240A40, [3, 1, 1, 1, 2, 2, 2, 4, 4, 2, 2, 2, 1])

# Specials (SVC Anim 0x74, 0x89, 0x77, 0x82, 0x8B, 0x8C, 0x8F, 0x93)
GPB_RECORDS = run(0x240ABE, [2, 1, 2, 1, 1, 2, 1, 1, 15, 5, 4, 4])
LARIAT_LIGHT_RECORDS = run(0x240C14, [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2])
LARIAT_HEAVY_RECORDS = run(0x240C14, [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2])

MOONSAULT_WHIFF_RECORDS = run(0x240B06, [2, 3, 1, 1, 4, 5, 4, 3, 6, 5, 4, 4])
MOONSAULT_LEAP_RECORDS = run(0x240B06, [2, 3, 1, 1, 4, 5, 4, 3, 6, 5, 4, 4])
MOONSAULT_SLAM_RECORDS = run(0x240B06, [2, 3, 1, 1, 4, 5, 4, 3, 6, 5, 4, 4])

SHOOTDOWN_LEAP_RECORDS = run(0x240B4E, [3, 2, 3, 3, 3, 2, 2, 2])
SHOOTDOWN_SLAM_RECORDS = [(0x240B7E, 3)]

SQUASHER_RUN_RECORDS = run(0x240C5C, [4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3])
SQUASHER_SLAM_RECORDS = run(0x240BC6, [2, 1, 1, 1, 1, 5, 4, 3, 3, 3, 3, 3, 3])

HAMMER_FRENZY_PUNCH_RECORDS = run(0x240E36, [4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3])
HAMMER_FRENZY_FINISH_RECORDS = run(0x240E36, [4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3])
MEGATON_PRESS_RECORDS = run(0x240D9A, [3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2])
HAMMER_MOUNTAIN_RECORDS = run(0x240C9E, [3] + [2] * 20)

HUGO_ACTIONS = {
    IDLE: dict(name='idle', records=IDLE_RECORDS, end=END_RESTART),
    WALK_FWD: dict(name='walk forward', records=WALK_FWD_RECORDS, end=END_RESTART, travel=(64, 43)),
    WALK_BACK: dict(name='walk back', records=WALK_BACK_RECORDS, end=END_RESTART, travel=(-50, 57)),
    PREJUMP: dict(name='prejump', records=PREJUMP_RECORDS, end=END_HOLD),
    JUMP_RISE: dict(name='jump rise', records=JUMP_RISE_RECORDS, end=END_RESTART),
    JUMP_FALL: dict(name='jump fall', records=JUMP_FALL_RECORDS, end=END_RESTART),
    JUMP_LAND: dict(name='jump land', records=JUMP_LAND_RECORDS, end=END_HOLD),

    CROUCH_DOWN: dict(name='crouch down', records=CROUCH_DOWN_RECORDS, end=END_HOLD),
    CROUCH_IDLE: dict(name='crouch idle', records=CROUCH_IDLE_RECORDS, end=END_RESTART),
    CROUCH_UP: dict(name='crouch up', records=CROUCH_UP_RECORDS, end=END_HOLD),
    CROUCH_DOWN_CROSS: dict(name='crouch down cross', records=CROUCH_DOWN_RECORDS, end=END_HOLD),
    CROUCH_IDLE_CROSS: dict(name='crouch idle cross', records=CROUCH_IDLE_RECORDS, end=END_RESTART),
    CROUCH_UP_CROSS: dict(name='crouch up cross', records=CROUCH_UP_RECORDS, end=END_HOLD),

    RUN_START: dict(name='run start', records=RUN_LOOP_RECORDS[:2], end=END_HOLD),
    RUN_LOOP: dict(name='run loop', records=RUN_LOOP_RECORDS, end=END_RESTART),
    RUN_STOP: dict(name='run stop', records=RUN_LOOP_RECORDS[-2:], end=END_HOLD),

    BACKSTEP_START: dict(name='backstep start', records=PREJUMP_RECORDS, end=END_HOLD),
    BACKSTEP_HOP: dict(name='backstep hop', records=JUMP_RISE_RECORDS[:3], end=END_HOLD),
    BACKSTEP_LAND: dict(name='backstep land', records=JUMP_LAND_RECORDS, end=END_HOLD),

    FORWARD_ROLL_START: dict(name='fwd roll start', records=ROLL_RECORDS[:3], end=END_HOLD),
    FORWARD_ROLL_ACTIVE: dict(name='fwd roll active', records=ROLL_RECORDS[3:7], end=END_HOLD),
    FORWARD_ROLL_END: dict(name='fwd roll end', records=ROLL_RECORDS[7:], end=END_HOLD),

    BACK_ROLL_START: dict(name='back roll start', records=ROLL_RECORDS[:3], end=END_HOLD),
    BACK_ROLL_ACTIVE: dict(name='back roll active', records=ROLL_RECORDS[3:7], end=END_HOLD),
    BACK_ROLL_END: dict(name='back roll end', records=ROLL_RECORDS[7:], end=END_HOLD),

    STAND_A_FAR: dict(name='far A', records=STAND_A_FAR_RECORDS, end=END_HOLD, timing=TEMPLATE),
    STAND_A_CLOSE: dict(name='close A', records=STAND_A_CLOSE_RECORDS, end=END_HOLD, timing=TEMPLATE),
    STAND_B_FAR: dict(name='far B', records=STAND_B_FAR_RECORDS, end=END_HOLD, timing=TEMPLATE),
    STAND_B_CLOSE: dict(name='close B', records=STAND_B_CLOSE_RECORDS, end=END_HOLD, timing=TEMPLATE),
    STAND_C_FAR: dict(name='far C', records=STAND_C_FAR_RECORDS, end=END_HOLD, timing=TEMPLATE),
    STAND_C_CLOSE: dict(name='close C', records=STAND_C_CLOSE_RECORDS, end=END_HOLD, timing=TEMPLATE),
    STAND_D_FAR: dict(name='far D', records=STAND_D_FAR_RECORDS, end=END_HOLD, timing=TEMPLATE),
    STAND_D_CLOSE: dict(name='close D', records=STAND_D_CLOSE_RECORDS, end=END_HOLD, timing=TEMPLATE),
    STAND_CD: dict(name='stand CD', records=GPB_RECORDS, end=END_HOLD, timing=TEMPLATE),

    CROUCH_A: dict(name='crouch A', records=CROUCH_A_RECORDS, end=END_HOLD, timing=TEMPLATE),
    CROUCH_A_FALL: dict(name='crouch A fall', records=CROUCH_A_RECORDS, end=END_HOLD, timing=TEMPLATE),
    CROUCH_B: dict(name='crouch B', records=CROUCH_B_RECORDS, end=END_HOLD, timing=TEMPLATE),
    CROUCH_B_FALL: dict(name='crouch B fall', records=CROUCH_B_RECORDS, end=END_HOLD, timing=TEMPLATE),
    CROUCH_C: dict(name='crouch C', records=CROUCH_C_RECORDS, end=END_HOLD, timing=TEMPLATE),
    CROUCH_C_FALL: dict(name='crouch C fall', records=CROUCH_C_RECORDS, end=END_HOLD, timing=TEMPLATE),
    CROUCH_D: dict(name='crouch D', records=CROUCH_D_RECORDS, end=END_HOLD, timing=TEMPLATE),
    CROUCH_D_FALL: dict(name='crouch D fall', records=CROUCH_D_RECORDS, end=END_HOLD, timing=TEMPLATE),

    JUMP_A_NEUTRAL: dict(name='jump A neutral', records=JUMP_A_NEUTRAL_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_A_NEUTRAL_FALL: dict(name='jump A neutral fall', records=JUMP_A_NEUTRAL_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_A_FWD: dict(name='jump A fwd', records=JUMP_A_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_A_BACK: dict(name='jump A back', records=JUMP_A_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),

    JUMP_B_NEUTRAL: dict(name='jump B neutral', records=JUMP_B_NEUTRAL_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_B_NEUTRAL_FALL: dict(name='jump B neutral fall', records=JUMP_B_NEUTRAL_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_B_FWD: dict(name='jump B fwd', records=JUMP_B_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_B_BACK: dict(name='jump B back', records=JUMP_B_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),

    JUMP_C_NEUTRAL: dict(name='jump C neutral', records=JUMP_C_NEUTRAL_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_C_NEUTRAL_FALL: dict(name='jump C neutral fall', records=JUMP_C_NEUTRAL_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_C_FWD: dict(name='jump C fwd', records=JUMP_C_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_C_BACK: dict(name='jump C back', records=JUMP_C_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),

    JUMP_D_NEUTRAL: dict(name='jump D neutral', records=JUMP_D_NEUTRAL_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_D_NEUTRAL_FALL: dict(name='jump D neutral fall', records=JUMP_D_NEUTRAL_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_D_FWD: dict(name='jump D fwd', records=JUMP_D_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_D_BACK: dict(name='jump D back', records=JUMP_D_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),

    JUMP_CD_NEUTRAL: dict(name='jump CD neutral', records=JUMP_D_NEUTRAL_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_CD_FWD: dict(name='jump CD fwd', records=JUMP_D_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),
    JUMP_CD_BACK: dict(name='jump CD back', records=JUMP_D_DIAG_RECORDS, end=END_HOLD, timing=TEMPLATE),

    GPB_LIGHT: dict(name='Giant Palm Bomber (A)', records=GPB_RECORDS, end=END_HOLD, timing=TEMPLATE),
    GPB_HEAVY: dict(name='Giant Palm Bomber (C)', records=GPB_RECORDS, end=END_HOLD, timing=TEMPLATE),
    LARIAT_LIGHT: dict(name='Monster Lariat (B)', records=LARIAT_LIGHT_RECORDS, end=END_HOLD, timing=TEMPLATE),
    LARIAT_HEAVY: dict(name='Monster Lariat (D)', records=LARIAT_HEAVY_RECORDS, end=END_HOLD, timing=TEMPLATE),
    MOONSAULT_WHIFF: dict(name='Moonsault Press Whiff', records=MOONSAULT_WHIFF_RECORDS, end=END_HOLD, timing=TEMPLATE),
    MOONSAULT_LEAP: dict(name='Moonsault Press Leap', records=MOONSAULT_LEAP_RECORDS, end=END_HOLD, timing=TEMPLATE),
    MOONSAULT_SLAM: dict(name='Moonsault Press Slam', records=MOONSAULT_SLAM_RECORDS, end=END_HOLD, timing=TEMPLATE),
    SHOOTDOWN_LEAP: dict(name='Shootdown Backbreaker Leap', records=SHOOTDOWN_LEAP_RECORDS, end=END_HOLD, timing=TEMPLATE),
    SHOOTDOWN_SLAM: dict(name='Shootdown Backbreaker Slam', records=SHOOTDOWN_SLAM_RECORDS, end=END_HOLD, timing=TEMPLATE),
    SQUASHER_RUN: dict(name='Meat Squasher Run', records=SQUASHER_RUN_RECORDS, end=END_HOLD, timing=TEMPLATE),
    SQUASHER_SLAM: dict(name='Meat Squasher Slam', records=SQUASHER_SLAM_RECORDS, end=END_HOLD, timing=TEMPLATE),
    HAMMER_FRENZY_PUNCH: dict(name='Hammer Frenzy Punches', records=HAMMER_FRENZY_PUNCH_RECORDS, end=END_HOLD, timing=TEMPLATE),
    HAMMER_FRENZY_FINISH: dict(name='Hammer Frenzy Finish', records=HAMMER_FRENZY_FINISH_RECORDS, end=END_HOLD, timing=TEMPLATE),
    MEGATON_PRESS: dict(name='Megaton Press', records=MEGATON_PRESS_RECORDS, end=END_HOLD, timing=TEMPLATE),
    HAMMER_MOUNTAIN: dict(name='Hammer Mountain', records=HAMMER_MOUNTAIN_RECORDS, end=END_HOLD, timing=TEMPLATE),
    BLOWBACK: dict(name='Blowback CD', records=GPB_RECORDS, end=END_HOLD, timing=TEMPLATE),
}

# Add blank actions for any child entities to avoid residual clone artifacts
for bullet in BULLET_FLIGHTS + BULLET_HITS + TRAILS + SPARKS:
    HUGO_ACTIONS[bullet] = dict(name=f'child 0x{bullet:03X}', records=BLANK, end=END_HOLD, timing=TEMPLATE)
