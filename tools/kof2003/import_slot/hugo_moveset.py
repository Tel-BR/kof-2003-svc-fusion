"""Hugo's moveset definitions for KOF 2003 Slot $30 (Ticket 05).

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

CROUCH_DOWN = 0x33
CROUCH_IDLE = 0x35
CROUCH_UP = 0x34

RUN_START = 0x44
RUN_LOOP = 0x45
RUN_STOP = 0x46
BACKSTEP_START = 0x47
BACKSTEP_HOP = 0x48
BACKSTEP_LAND = 0x49

FORWARD_ROLL_START = 0x4A
FORWARD_ROLL_ACTIVE = 0x4B
FORWARD_ROLL_END = 0x4C
BACK_ROLL_START = 0x4D
BACK_ROLL_ACTIVE = 0x4E
BACK_ROLL_END = 0x4F

STAND_A_FAR = 0x70
STAND_A_CLOSE = 0x71
STAND_B_FAR = 0x78
STAND_B_CLOSE = 0x79
STAND_C_FAR = 0x81
STAND_C_CLOSE = 0x82
STAND_D_FAR = 0x8A
STAND_D_CLOSE = 0x8B
STAND_CD = 0x83

CROUCH_A = 0x72
CROUCH_B = 0x7B
CROUCH_C = 0x84
CROUCH_D = 0x8D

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


# Hugo SVC Animations
IDLE_RECORDS = run(0x23FF8A, [2, 1, 2, 1, 2, 1] + [6] * 14)
WALK_FWD_RECORDS = run(0x240002, [4] + [3] * 13)
WALK_BACK_RECORDS = run(0x240056, [5] + [4] * 13)

PREJUMP_RECORDS = [(0x2400AA, 3)]
JUMP_RISE_RECORDS = run(0x2400B6, [4, 3, 3, 2, 2, 2, 1])
JUMP_FALL_RECORDS = run(0x2400E0, [4, 3, 3, 2, 2])
JUMP_LAND_RECORDS = [(0x2400B0, 3)]

CROUCH_DOWN_RECORDS = run(0x2401FA, [2, 2, 2])
CROUCH_IDLE_RECORDS = run(0x24020C, [2, 2, 2])
CROUCH_UP_RECORDS = run(0x24021E, [5, 5])

ROLL_RECORDS = run(0x2401BE, [3, 2, 2, 5, 5, 5, 5, 5, 5, 5])
RUN_LOOP_RECORDS = run(0x2403BC, [5, 4, 4, 3, 3, 3, 3, 3])

STAND_A_FAR_RECORDS = run(0x24029C, [1, 1, 1, 1])
STAND_A_CLOSE_RECORDS = run(0x2402B4, [2, 1, 1, 1, 1, 1])
STAND_B_FAR_RECORDS = [(0x2402D8, 2)]
STAND_B_CLOSE_RECORDS = run(0x2402DE, [2, 1, 1, 1])
STAND_C_FAR_RECORDS = run(0x2402F6, [2, 1, 1, 1, 1, 1])
STAND_C_CLOSE_RECORDS = [(0x24031A, 2)]
STAND_D_FAR_RECORDS = run(0x240320, [1, 1, 1, 1])
STAND_D_CLOSE_RECORDS = run(0x240338, [2, 1, 1, 1, 1, 1])

CROUCH_A_RECORDS = run(0x2403BC, [5, 4, 4, 3, 3, 3, 3, 3])
CROUCH_B_RECORDS = run(0x2403EC, [6, 5, 5, 5, 5, 5, 5, 5, 5, 5, 11, 5, 5, 5, 5, 5])
CROUCH_C_RECORDS = run(0x24044C, [8, 7, 7, 7])
CROUCH_D_RECORDS = run(0x240464, [5, 7, 6])

GPB_RECORDS = run(0x2404B2, [2, 9, 2, 6, 5, 5, 4])
LARIAT_LIGHT_RECORDS = run(0x2404DC, [1, 1, 1, 1, 1, 5, 1, 1, 1, 1, 1, 1])
LARIAT_HEAVY_RECORDS = run(0x240524, [1, 1, 1, 1, 1, 5, 1, 1, 1, 1, 1, 1])

MOONSAULT_WHIFF_RECORDS = run(0x2405D8, [3, 3, 3, 3, 3, 3, 4])
MOONSAULT_LEAP_RECORDS = run(0x24056C, [3, 2, 1, 3, 2, 2, 2, 1, 1])
MOONSAULT_SLAM_RECORDS = run(0x2405A2, [3, 2, 1, 3, 2, 2, 2, 1, 1])

SHOOTDOWN_LEAP_RECORDS = run(0x240602, [2, 2, 11, 2, 2, 2, 1])
SHOOTDOWN_SLAM_RECORDS = run(0x24062C, [3, 2, 1, 2, 2, 2, 2, 2])

SQUASHER_RUN_RECORDS = run(0x2406B0, [2, 2, 16, 2, 2, 1])
SQUASHER_SLAM_RECORDS = run(0x24071C, [2, 2, 2, 2, 2, 2, 2, 2, 7, 2, 2, 2, 2, 2, 2, 1])

HAMMER_FRENZY_PUNCH_RECORDS = run(0x240890, [4, 3, 3, 2, 2, 2, 3, 3, 3, 2, 2, 2, 2, 2, 2, 6, 4, 5, 6, 4, 4, 3])
HAMMER_FRENZY_FINISH_RECORDS = run(0x240914, [4, 3, 5, 3, 4, 4, 2, 2, 6, 3, 3, 3, 3, 3, 3])
MEGATON_PRESS_RECORDS = run(0x24096E, [3, 3, 3, 3, 3, 4, 3, 2, 2, 3, 3, 1, 4, 4, 4, 4, 4, 4, 3, 2, 2, 2])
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
    CROUCH_B: dict(name='crouch B', records=CROUCH_B_RECORDS, end=END_HOLD, timing=TEMPLATE),
    CROUCH_C: dict(name='crouch C', records=CROUCH_C_RECORDS, end=END_HOLD, timing=TEMPLATE),
    CROUCH_D: dict(name='crouch D', records=CROUCH_D_RECORDS, end=END_HOLD, timing=TEMPLATE),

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
