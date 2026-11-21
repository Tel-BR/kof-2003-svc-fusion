"""Universal combat actions for Imported Characters in KOF 2003 (issue 04, phase 5).

Implements the universal actions agreed in Wayfinder and ADRs:
1. Run and Backstep (Wayfinder 09):
   - Run start ($44): dropped start pose 0x230F36, duration 3, END_HOLD.
   - Run loop ($45): candidate A, 6 poses of 4 frames each (24 frames total),
     poses 50-55 (0x230F3C to 0x230F5A), END_RESTART.
   - Run stop ($46): braking pose 0x230F5A, duration 3, END_HOLD.
   - Backstep start ($47): pose 18 (0x230F60), duration 2, END_HOLD.
   - Backstep hop ($48): poses 10, 11, 56, 57, 4 (0x230F66 to 0x230F7E),
     durations [3, 2, 4, 9, 2] (20 frames), END_HOLD.
   - Backstep land ($49): pose 9 (0x230F84), duration 3, END_HOLD.

2. Four Jumps (Wayfinder 10):
   All four KOF 2003 jumps (normal jump, super jump, hop, hyper hop) across neutral,
   forward, and back directions, retimed in height and duration:
   - Pre-jumps (0x03, 0x07, 0x0B, 0x0F, 0x13, 0x17, 0x1B, 0x1F, 0x23, 0x27, 0x2B, 0x2F):
     pose 16 (0x230D2C), duration 4, END_HOLD.
   - Landings (0x06, 0x0A, 0x0E, 0x12, 0x16, 0x1A, 0x1E, 0x22, 0x26, 0x2A, 0x2E, 0x32):
     pose 18 (0x230D38), duration 3, END_HOLD.
   - Normal Jump:
     Neutral rise ($04): 4 poses (19-22), durations [7, 4, 4, 2], END_RESTART.
     Neutral fall ($05): 4 poses (23-25, 27), durations [4, 4, 4, 2], END_RESTART.
     Forward rise ($08): 4 poses (0x801C-0x801F), durations [6, 4, 4, 2], END_RESTART.
     Forward fall ($09): 4 poses (0x8020-0x8023), durations [2, 4, 4, 2], END_RESTART.
     Back rise ($0C): 4 poses (28-31), durations [6, 4, 4, 2], END_RESTART.
     Back fall ($0D): 4 poses (32-35), durations [2, 4, 4, 5], END_RESTART.
   - Super Jump (Hyper Jump):
     Neutral rise ($10): 4 poses (19-22), durations [7, 4, 4, 2], END_RESTART.
     Neutral fall ($11): 4 poses (23-25, 27), durations [4, 4, 4, 2], END_RESTART.
     Forward rise ($14): 4 poses (0x801C-0x801F), durations [7, 4, 4, 2], END_RESTART.
     Forward fall ($15): 4 poses (0x8020-0x8023), durations [4, 4, 4, 2], END_RESTART.
     Back rise ($18): 4 poses (28-31), durations [6, 4, 4, 2], END_RESTART.
     Back fall ($19): 4 poses (32-35), durations [2, 4, 4, 5], END_RESTART.
   - Hop:
     Neutral rise ($28): 4 poses (19-22), durations [3, 3, 3, 2], END_RESTART.
     Neutral fall ($29): 4 poses (23-25, 27), durations [3, 3, 3, 2], END_RESTART.
     Forward rise ($2C): 4 poses (0x801C-0x801F), durations [3, 3, 3, 2], END_RESTART.
     Forward fall ($2D): 4 poses (0x8020-0x8023), durations [3, 3, 3, 2], END_RESTART.
     Back rise ($30): 4 poses (28-31), durations [3, 3, 3, 2], END_RESTART.
     Back fall ($31): 4 poses (32-35), durations [3, 3, 3, 2], END_RESTART.
   - Hyper Hop:
     Neutral rise ($1C): 4 poses (19-22), durations [3, 3, 3, 2], END_RESTART.
     Neutral fall ($1D): 4 poses (23-25, 27), durations [3, 3, 3, 2], END_RESTART.
     Forward rise ($20): 4 poses (0x801C-0x801F), durations [3, 3, 3, 2], END_RESTART.
     Forward fall ($21): 4 poses (0x8020-0x8023), durations [3, 3, 3, 2], END_RESTART.
     Back rise ($24): 4 poses (28-31), durations [3, 3, 3, 2], END_RESTART.
     Back fall ($25): 4 poses (32-35), durations [3, 3, 3, 2], END_RESTART.

3. Evasive Rolls and Guard Cancel Rolls (ADR 0002 & Wayfinder 17):
   Derived from Guile's break-fall recovery (poses 16 & 17, 0x23105C & 0x231062):
   - Backward roll & GC roll ($4D, $4E, $4F):
     Start ($4D): [(0x23105C, 3), (0x231062, 3)], END_HOLD.
     Active ($4E): [(0x23105C, 10), (0x231062, 10)], END_HOLD.
     End ($4F): [(0x231062, 3), (0x23105C, 3)], END_HOLD.
   - Forward roll & GC roll ($4A, $4B, $4C) (break-fall played in reverse):
     Start ($4A): [(0x231062, 3), (0x23105C, 3)], END_HOLD.
     Active ($4B): [(0x231062, 10), (0x23105C, 10)], END_HOLD.
     End ($4C): [(0x23105C, 3), (0x231062, 3)], END_HOLD.

4. Guard Cancel Attack (Wayfinder 11):
   - CD counter in blockstun ($83): Guile's SVC Guard Cancel attack (15 poses over 42 frames,
     0x231644 to 0x231698), durations [2, 2, 2, 2, 2, 2, 13, 2, 2, 2, 2, 2, 2, 2, 3], END_HOLD.
"""

END_RESTART, END_HOLD, LOOP_POINT = 0x40, 0x80, 0x20

# Run actions (State $23)
RUN_START = 0x44
RUN_LOOP = 0x45
RUN_STOP = 0x46
RUN_ACTIONS = (RUN_START, RUN_LOOP, RUN_STOP)

# Backstep actions (State $24)
BACKSTEP_START = 0x47
BACKSTEP_HOP = 0x48
BACKSTEP_LAND = 0x49
BACKSTEP_ACTIONS = (BACKSTEP_START, BACKSTEP_HOP, BACKSTEP_LAND)

# Roll actions (State $30 forward, State $31 backward)
FORWARD_ROLL_START = 0x4A
FORWARD_ROLL_ACTIVE = 0x4B
FORWARD_ROLL_END = 0x4C
BACK_ROLL_START = 0x4D
BACK_ROLL_ACTIVE = 0x4E
BACK_ROLL_END = 0x4F
ROLL_ACTIONS = (
    FORWARD_ROLL_START, FORWARD_ROLL_ACTIVE, FORWARD_ROLL_END,
    BACK_ROLL_START, BACK_ROLL_ACTIVE, BACK_ROLL_END,
)

# Guard Cancel Attack (State $47)
GUARD_CANCEL_ATTACK = 0x83

# Jump pre-jump actions across all 12 variants
PREJUMP_ACTIONS = (
    0x03,  # neutral prejump (common)
    0x07,  # normal forward
    0x0B,  # normal back
    0x0F,  # super jump neutral
    0x13,  # super jump forward
    0x17,  # super jump back
    0x1B,  # hyper hop neutral
    0x1F,  # hyper hop forward
    0x23,  # hyper hop back
    0x27,  # hop neutral
    0x2B,  # hop forward
    0x2F,  # hop back
)

# Jump landing actions across all 12 variants
LANDING_ACTIONS = (
    0x06,  # normal neutral
    0x0A,  # normal forward
    0x0E,  # normal back
    0x12,  # super jump neutral
    0x16,  # super jump forward
    0x1A,  # super jump back
    0x1E,  # hyper hop neutral
    0x22,  # hyper hop forward
    0x26,  # hyper hop back
    0x2A,  # hop neutral
    0x2E,  # hop forward
    0x32,  # hop back
)

# Jump air actions (rise and fall)
JUMP_AIR_ACTIONS = (
    # Normal Jump
    0x04, 0x05, 0x08, 0x09, 0x0C, 0x0D,
    # Super Jump
    0x10, 0x11, 0x14, 0x15, 0x18, 0x19,
    # Hyper Hop
    0x1C, 0x1D, 0x20, 0x21, 0x24, 0x25,
    # Hop
    0x28, 0x29, 0x2C, 0x2D, 0x30, 0x31,
)

JUMP_ACTIONS = PREJUMP_ACTIONS + LANDING_ACTIONS + JUMP_AIR_ACTIONS


def build_universal_actions():
    """Build the dictionary of universal action specifications for ID $30."""
    actions = {}

    # 1. Run (Wayfinder 09)
    actions[RUN_START] = dict(
        name='run start',
        records=[(0x230F36, 3)],
        end=END_HOLD,
    )
    actions[RUN_LOOP] = dict(
        name='run loop',
        records=[(0x230F3C + 6 * i, 4) for i in range(6)],
        end=END_RESTART,
    )
    actions[RUN_STOP] = dict(
        name='run stop',
        records=[(0x230F5A, 3)],
        end=END_HOLD,
    )

    # 2. Backstep (Wayfinder 09)
    actions[BACKSTEP_START] = dict(
        name='backstep start',
        records=[(0x230F60, 2)],
        end=END_HOLD,
    )
    actions[BACKSTEP_HOP] = dict(
        name='backstep hop',
        records=[(0x230F66, 3), (0x230F6C, 2), (0x230F72, 4), (0x230F78, 9), (0x230F7E, 2)],
        end=END_HOLD,
    )
    actions[BACKSTEP_LAND] = dict(
        name='backstep land',
        records=[(0x230F84, 3)],
        end=END_HOLD,
    )

    # 3. Jumps (Wayfinder 10)
    for act in PREJUMP_ACTIONS:
        actions[act] = dict(
            name='prejump',
            records=[(0x230D2C, 4)],
            end=END_HOLD,
        )

    for act in LANDING_ACTIONS:
        actions[act] = dict(
            name='landing',
            records=[(0x230D38, 3)],
            end=END_HOLD,
        )

    # Normal Jump air
    actions[0x04] = dict(
        name='jump neutral rise',
        records=[(0x230D44, 7), (0x230D4A, 4), (0x230D50, 4), (0x230D56, 2)],
        end=END_RESTART,
    )
    actions[0x05] = dict(
        name='jump neutral fall',
        records=[(0x230D5C, 4), (0x230D62, 4), (0x230D68, 4), (0x230D74, 2)],
        end=END_RESTART,
    )
    actions[0x08] = dict(
        name='jump forward rise',
        records=[(0x230D7A, 6), (0x230D80, 4), (0x230D86, 4), (0x230D8C, 2)],
        end=END_RESTART,
    )
    actions[0x09] = dict(
        name='jump forward fall',
        records=[(0x230D92, 2), (0x230D98, 4), (0x230D9E, 4), (0x230DA4, 2)],
        end=END_RESTART,
    )
    actions[0x0C] = dict(
        name='jump back rise',
        records=[(0x230DB0, 6), (0x230DB6, 4), (0x230DBC, 4), (0x230DC2, 2)],
        end=END_RESTART,
    )
    actions[0x0D] = dict(
        name='jump back fall',
        records=[(0x230DC8, 2), (0x230DCE, 4), (0x230DD4, 4), (0x230DDA, 5)],
        end=END_RESTART,
    )

    # Super Jump air
    actions[0x10] = dict(
        name='super jump neutral rise',
        records=[(0x230D44, 7), (0x230D4A, 4), (0x230D50, 4), (0x230D56, 2)],
        end=END_RESTART,
    )
    actions[0x11] = dict(
        name='super jump neutral fall',
        records=[(0x230D5C, 4), (0x230D62, 4), (0x230D68, 4), (0x230D74, 2)],
        end=END_RESTART,
    )
    actions[0x14] = dict(
        name='super jump forward rise',
        records=[(0x230D7A, 7), (0x230D80, 4), (0x230D86, 4), (0x230D8C, 2)],
        end=END_RESTART,
    )
    actions[0x15] = dict(
        name='super jump forward fall',
        records=[(0x230D92, 4), (0x230D98, 4), (0x230D9E, 4), (0x230DA4, 2)],
        end=END_RESTART,
    )
    actions[0x18] = dict(
        name='super jump back rise',
        records=[(0x230DB0, 6), (0x230DB6, 4), (0x230DBC, 4), (0x230DC2, 2)],
        end=END_RESTART,
    )
    actions[0x19] = dict(
        name='super jump back fall',
        records=[(0x230DC8, 2), (0x230DCE, 4), (0x230DD4, 4), (0x230DDA, 5)],
        end=END_RESTART,
    )

    # Hop air
    actions[0x28] = dict(
        name='hop neutral rise',
        records=[(0x230D44, 3), (0x230D4A, 3), (0x230D50, 3), (0x230D56, 2)],
        end=END_RESTART,
    )
    actions[0x29] = dict(
        name='hop neutral fall',
        records=[(0x230D5C, 3), (0x230D62, 3), (0x230D68, 3), (0x230D74, 2)],
        end=END_RESTART,
    )
    actions[0x2C] = dict(
        name='hop forward rise',
        records=[(0x230D7A, 3), (0x230D80, 3), (0x230D86, 3), (0x230D8C, 2)],
        end=END_RESTART,
    )
    actions[0x2D] = dict(
        name='hop forward fall',
        records=[(0x230D92, 3), (0x230D98, 3), (0x230D9E, 3), (0x230DA4, 2)],
        end=END_RESTART,
    )
    actions[0x30] = dict(
        name='hop back rise',
        records=[(0x230DB0, 3), (0x230DB6, 3), (0x230DBC, 3), (0x230DC2, 2)],
        end=END_RESTART,
    )
    actions[0x31] = dict(
        name='hop back fall',
        records=[(0x230DC8, 3), (0x230DCE, 3), (0x230DD4, 3), (0x230DDA, 2)],
        end=END_RESTART,
    )

    # Hyper Hop air
    actions[0x1C] = dict(
        name='hyper hop neutral rise',
        records=[(0x230D44, 3), (0x230D4A, 3), (0x230D50, 3), (0x230D56, 2)],
        end=END_RESTART,
    )
    actions[0x1D] = dict(
        name='hyper hop neutral fall',
        records=[(0x230D5C, 3), (0x230D62, 3), (0x230D68, 3), (0x230D74, 2)],
        end=END_RESTART,
    )
    actions[0x20] = dict(
        name='hyper hop forward rise',
        records=[(0x230D7A, 3), (0x230D80, 3), (0x230D86, 3), (0x230D8C, 2)],
        end=END_RESTART,
    )
    actions[0x21] = dict(
        name='hyper hop forward fall',
        records=[(0x230D92, 3), (0x230D98, 3), (0x230D9E, 3), (0x230DA4, 2)],
        end=END_RESTART,
    )
    actions[0x24] = dict(
        name='hyper hop back rise',
        records=[(0x230DB0, 3), (0x230DB6, 3), (0x230DBC, 3), (0x230DC2, 2)],
        end=END_RESTART,
    )
    actions[0x25] = dict(
        name='hyper hop back fall',
        records=[(0x230DC8, 3), (0x230DCE, 3), (0x230DD4, 3), (0x230DDA, 2)],
        end=END_RESTART,
    )

    # 4. Evasive Rolls and Guard Cancel Rolls (ADR 0002 & Wayfinder 17)
    # Forward roll plays the break-fall in reverse
    actions[FORWARD_ROLL_START] = dict(
        name='forward roll start',
        records=[(0x231062, 3), (0x23105C, 3)],
        end=END_HOLD,
    )
    actions[FORWARD_ROLL_ACTIVE] = dict(
        name='forward roll active',
        records=[(0x231062, 10), (0x23105C, 10)],
        end=END_HOLD,
    )
    actions[FORWARD_ROLL_END] = dict(
        name='forward roll end',
        records=[(0x23105C, 3), (0x231062, 3)],
        end=END_HOLD,
    )

    # Backward roll plays the break-fall forward
    actions[BACK_ROLL_START] = dict(
        name='back roll start',
        records=[(0x23105C, 3), (0x231062, 3)],
        end=END_HOLD,
    )
    actions[BACK_ROLL_ACTIVE] = dict(
        name='back roll active',
        records=[(0x23105C, 10), (0x231062, 10)],
        end=END_HOLD,
    )
    actions[BACK_ROLL_END] = dict(
        name='back roll end',
        records=[(0x231062, 3), (0x23105C, 3)],
        end=END_HOLD,
    )

    # 5. Guard Cancel Attack (Wayfinder 11)
    actions[GUARD_CANCEL_ATTACK] = dict(
        name='guard cancel attack (CD)',
        records=[(0x231644 + 6 * i, [2, 2, 2, 2, 2, 2, 13, 2, 2, 2, 2, 2, 2, 2, 3][i]) for i in range(15)],
        end=END_HOLD,
    )

    return actions


UNIVERSAL_ACTIONS = build_universal_actions()
