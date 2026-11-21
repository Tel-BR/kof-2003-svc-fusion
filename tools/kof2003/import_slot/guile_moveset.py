"""Guile's moveset on the template fighter's code (issue 05).

By the owner's decisions of 2026-11-21 the imported fighter runs on Ash Crimson's code and data
(template ID $00, see build_candidate.TEMPLATE_ID): Ash's command lists, move scripts, own
routines, hit rows and boxes decide how each move works, and Guile's SVC animation records
decide what it looks like. Each move below is one of Ash's actions redrawn with Guile's records
in template timing (svc_solo_slice.convert_on_template): every step keeps Ash's duration, boxes,
flags (projectile-spawn and cancel triggers), command and sound, and draws the Guile pose shown
at the same point of the SVC animation. That keeps collision, damage, priority, juggle,
projectile timing native; the visible timing follows Ash's move, an intentional difference
recorded in the ticket. By ADR 0003 Guile keeps only the cancels of his SVC data: his special
moves drop Ash's cancel permissions (Ash can cancel Ventose and Nivose into supers; Guile could
not cancel his specials in SVC), while his normals still cancel into specials (SVC reference).

| Guile (SVC)                  | Input on Ash's code           | Ash state -> actions          |
|------------------------------|-------------------------------|-------------------------------|
| Sonic Boom (A / C)           | [<-] -> + A / C               | $83 -> $A0 / $84 -> $A1       |
| Sonic Boom projectiles       | spawned by the move           | children $390, $391, $397, $399 (flight), $398, $39A (hit) |
| Somersault Kick (B / D)      | [down] up + B / D             | $80 -> $A7, $A8 / $81 -> $A9, $AA |
| Somersault Kick trails       | spawned by the move           | children $392-$396            |
| Ash's sparks and flashes     | spawned by Ash's moves        | children $39B-$3A0: blank     |
| Somersault Strike (super)    | Ash's kick super command      | $82 -> $AB, $AC               |
| Somersault Slash (super)     | Ash's punch super command     | $87 -> $B1                    |
| Sonic Hurricane (Leader)     | Ash's Leader Super command    | $86 -> $B0                    |
| C+D blowback ("Guard Break") | C + D                         | $62 -> $5E                    |

The super commands are Ash's for now (owner, 2026-11-21); Guile's SVC charge "delta" and the
Sonic Hurricane's [<-]->,<-,-> + A+C are a separate research step. The C+D blowback draws
Guile's SVC heavy hit-stun ("atordoamento pesado", owner's choice). Record addresses are SVC
CPU addresses measured in MAME from the owner's recorded sessions; durations are the measured
frames of each record (they only place the poses on the template's timeline).

Nothing here is game data: addresses, counts and timings only.
"""
END_RESTART, END_HOLD = 0x40, 0x80
TEMPLATE = 'template'

# Ash's actions that Guile's moves replace (KOF 2003 action numbers, read from the native trace).
SONIC_BOOM_A, SONIC_BOOM_C = 0xA0, 0xA1
# Every projectile, trail and spark object Ash's moves spawn (native object scan, ticket 05):
# the children draw from the fighter's own step directory, so an unconverted one would draw
# Guile's idle pose flying across the screen (the "residual clone").
BULLET_FLIGHTS = (0x390, 0x391, 0x397, 0x399)
BULLET_HITS = (0x398, 0x39A)
TRAILS = (0x392, 0x393, 0x394, 0x395, 0x396)
SPARKS = (0x39B, 0x39C, 0x39D, 0x39E, 0x39F, 0x3A0)
BLANK = [(None, 1)]
SOMERSAULT_B, SOMERSAULT_B_LAND = 0xA7, 0xA8
SOMERSAULT_D, SOMERSAULT_D_LAND = 0xA9, 0xAA
STRIKE, STRIKE_LAND = 0xAB, 0xAC
SLASH = 0xB1
HURRICANE = 0xB0
BLOWBACK = 0x5E


def run(first, durations):
    """Consecutive 6-byte SVC records starting at `first` with their measured frames."""
    return [(first + 6 * k, d) for k, d in enumerate(durations)]


# Sonic Boom body, light (A) and heavy (C), as Guile throws it (records skipped by the
# measurement last no frame and are left out).
SB_A = [(0x2319E0, 1), (0x2319E6, 1), (0x2319EC, 1), (0x2319F2, 1), (0x2319FE, 1), (0x231A0A, 1),
        (0x231A16, 2), (0x231A22, 2), (0x231A2E, 2), (0x231A34, 5), (0x231A3A, 7), (0x231A40, 7)]
SB_C = [(0x231A46, 1), (0x231A4C, 1), (0x231A52, 1), (0x231A58, 1), (0x231A64, 1), (0x231A70, 1),
        (0x231A7C, 2), (0x231A88, 2), (0x231A94, 4), (0x231A9A, 7), (0x231AA0, 7), (0x231AA6, 8)]
SB_FLIGHT = run(0x231AD0, [2] * 6)                      # 12-frame loop of the projectile
# Somersault Kick: rise and air (to the apex hold), then the landing.
SK_RISE = [(0x2321BA, 1), (0x2321C0, 1), (0x2321C6, 1), (0x2321CC, 1), (0x2321D2, 1), (0x2321D8, 2),
           (0x232220, 1), (0x232226, 1), (0x23222C, 1), (0x232232, 2), (0x232238, 13), (0x23223E, 2),
           (0x232244, 2), (0x23224A, 2), (0x232250, 2), (0x232256, 2), (0x23225C, 1)]
SK_LAND = [(0x232274, 4), (0x23227A, 4), (0x232280, 9), (0x232292, 6), (0x232298, 6)]
SK_TRAIL = [(0x2322B6, 1), (0x2322BC, 1), (0x2322C2, 1), (0x2322C8, 19)]
# Somersault Strike (kick super, B version): flash, three flips, the hang, then the landing.
STRIKE_AIR = ([(0x231EF6, 30), (0x231F02, 3), (0x231F08, 11), (0x231F0E, 2)] + run(0x231F14, [1] * 5) +
              [(0x231F32, 9), (0x231F38, 2)] + run(0x231F3E, [1] * 12) + [(0x231F86, 9), (0x231F8C, 2), (0x231F92, 2)] +
              run(0x231F98, [1] * 8) + [(0x231FC8, 9), (0x231FCE, 2)] + run(0x231FD4, [1] * 5) +
              [(0x231FF2, 2)] + run(0x2320EE, [1] * 5) + [(0x23210C, 30)])
STRIKE_LAND_RECORDS = [(0x232112, 4), (0x232118, 3), (0x23211E, 3), (0x232124, 2), (0x23212A, 2),
                       (0x232130, 2), (0x232136, 2), (0x23213C, 11)]
# Somersault Slash: the punch super was not captured in any recorded session; until it is,
# it uses the D version of the somersault super (the other flip sequence the owner recorded).
SLASH_RECORDS = ([(0x231EFC, 30), (0x231FF8, 3), (0x231FFE, 11), (0x232004, 2)] + run(0x23200A, [1] * 5) +
                 [(0x232028, 9), (0x23202E, 2)] + run(0x232034, [1] * 12) + [(0x23207C, 9), (0x232082, 2),
                 (0x232088, 2)] + run(0x23208E, [1] * 8) + [(0x2320BE, 9), (0x2320C4, 2)] +
                 run(0x2320CA, [1] * 5) + [(0x2320E8, 2)] + run(0x232142, [1] * 5) + [(0x232160, 30)] +
                 [(0x232166, 4), (0x23216C, 3), (0x232172, 3), (0x232178, 2), (0x23217E, 2), (0x232184, 2),
                  (0x23218A, 2), (0x232190, 11)])
# Sonic Hurricane (SVC Exceed, Leader Super here): flash, the charge loop, the release.
HURRICANE_RECORDS = ([(0x231BD8, 1), (0x231BDE, 1), (0x231BE4, 29), (0x231BEA, 1), (0x231BF6, 1),
                      (0x231C02, 1), (0x231C0E, 2), (0x231C1A, 2), (0x231C26, 3)] +
                     run(0x231C3E, [2, 2, 2]) * 9 + [(0x231C62, 9), (0x231C68, 3), (0x231C6E, 4)])
# Heavy hit-stun ("atordoamento pesado").
HEAVY_STUN = [(0x232784, 12), (0x23278A, 2), (0x232790, 3), (0x232796, 4), (0x23279C, 5), (0x2327A2, 3)]


def action(name, records, end=END_HOLD, cancels=True):
    return dict(name=name, records=records, end=end, timing=TEMPLATE, cancels=cancels)


def build_moveset():
    """Ash's action number -> Guile's records, all converted in template timing."""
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
