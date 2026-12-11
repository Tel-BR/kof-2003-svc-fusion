"""Isolated pre-stage safety guards for unimplemented Import Stages.

Architectural boundary (docs/specs/trio-runtime-bug-diagnosis/spec.md):
- Officially measured and implemented behaviour lives in kof_compiler.py
  (verified SVC animations), round_fighter.py (installed stage states),
  and future Basic Combat physics declarations.
- Everything in this module is a temporary, removable safety guard that
  prevents unimplemented states from soft-locking an Imported Character,
  draining power stocks into a dead state, or running half-wired mechanics
  before their Import Stage measures and installs them.

Three isolated guards live together in fixed ROM ($0BA140-$0BA29F), right
after round_intro.INPUT_GUARD:
1. FALLBACK_HANDLER ($0BA140): installed in every unimplemented slot of a
   fighter's 721-entry state table instead of the unsafe H_IDLE catch-all.
   Any forced entry (such as taking an opponent hit $0E8/$122 or any direct
   COMMIT_STATE call) clears hitstop/hitstun/freeze/lock flags via KOF
   2003's own hit-exit helper ($04055E), zeroes velocities, commits
   Standing Idle ($000), and resumes H_IDLE immediately.
2. COMMAND_GUARD ($0BA1A0, hooked at $029462): runs after the engine's
   built-in lock/hitstun checks ($029436-$02945E) and stops registered
   imported fighters from reading Ash Crimson's inherited $79872/$798F2
   command directories (ADR 0005), preventing Quick Shift ($061) and
   template supers from spending power stocks while leaving intro and
   hitstun timing untouched. Since specials ticket 01 a registered import
   reads its own lists from match_install.COMMAND_LISTS instead
   (special_moves.COMMAND_DISPATCH); an import without commands still
   matches nothing.
3. PRE_COMMIT_GUARD ($0BA1E0, hooked at $024340): before INPUT_SCAN commits
   a player-initiated state (< $0D0) for a registered imported fighter,
   checks whether that state still points to FALLBACK_HANDLER. If so, it
   refuses entry cleanly without disturbing the current valid posture or jump
   and restores scanner scratch flags.

When Basic Combat installs real walk, jump, guard, roll, normals or hit
reactions, replacing a state's handler in state.bin automatically bypasses
PRE_COMMIT_GUARD and FALLBACK_HANDLER for that state in one place.

Zero ROM data: holds only addresses, SHA-256 site digests, and generic
68000 encodings.
"""
from __future__ import annotations

import hashlib

import round_intro

# Fixed-ROM layout, immediately after round_intro.INPUT_GUARD ($0BA100-$0BA129).
AREA = 0x0BA140
FALLBACK_HANDLER = AREA             # $0BA140..$0BA19F
COMMAND_GUARD = AREA + 0x60         # $0BA1A0..$0BA1DF
PRE_COMMIT_GUARD = AREA + 0xA0      # $0BA1E0..$0BA29F
AREA_END = AREA + 0x160             # $0BA2A0

# Engine entry points and shared match table addresses (addresses only, zero ROM bytes).
MATCH_REGISTRY = 0x055610           # match_install.REGISTRY (64 bytes: 1 = registered import)
HIT_EXIT_CLEANUP = 0x04055E         # engine hit-reaction cleanup helper
COMMAND_CHECK_SITE = 0x029462       # post-lock/hitstun entry before inherited command lookup (10B)
COMMAND_CHECK_CANCEL = 0x02946C     # native cancel-command list lookup
COMMAND_CHECK_MAIN = 0x029482       # native main-command list lookup
COMMAND_CHECK_RETURN = 0x0294B0     # native command-check epilogue
OWN_COMMAND_DISPATCH = 0x0BB040     # special_moves.COMMAND_DISPATCH: a registered import's own lists
INPUT_COMMIT_SITE = 0x024340        # input-scanner state commit call site (10B)
REACTION_STATE_FLOOR = 0x00D0       # states >= $0D0 are hit/knockdown/guard-break reactions

# Locomotion states whose SVC animations are verified but whose step-script velocities
# (CMD_VELOCITY_SET) are not yet measured. Enforced by round_fighter.round_tables so no
# fighter moves in place with delta-x = 0. Walk ($001/$002) left in Basic Combat ticket 03
# together with its measured SVC speed.
UNIMPLEMENTED_LOCOMOTION_STATES = frozenset()

# 68000 short conditional/unconditional branch opcodes (ISA constants, not game data).
BRA = 0x60
BHI = 0x62
BCC = 0x64
BNE = 0x66
BEQ = 0x67


def _branch_short(opcode: int, offset: int) -> bytes:
    if not 0 < offset <= 0x7E or offset % 2:
        raise ValueError(f'invalid short branch displacement: {offset}')
    return bytes((opcode, offset))


def _build_fallback_handler() -> bytes:
    return (
        bytes.fromhex('08ac000300d8')    # clear hitstop-active flag (+$D8 bit 3)
        + bytes.fromhex('08ac0001000e')  # clear step-freeze flag (+$0E bit 1)
        + bytes.fromhex('422c00ce')      # clear hitstop timer (+$CE)
        + bytes.fromhex('422c015d')      # clear hitstop countdown (+$15D)
        + bytes.fromhex('426c015a')      # clear hit reaction index (+$15A)
        + round_intro.jsr(HIT_EXIT_CLEANUP)
        + bytes.fromhex('42ac0034')      # zero vel_x
        + bytes.fromhex('42ac0038')      # zero vel_y
        + bytes.fromhex('42ac003c')      # zero acc_x
        + bytes.fromhex('42ac0040')      # zero acc_y
        + bytes.fromhex('7000')          # select state $000 (Standing Idle)
        + round_intro.jsr(round_intro.SET_WANTED_STATE)
        + round_intro.jsr(round_intro.COMMIT_STATE)
        + round_intro.jump(round_intro.IDLE)
    )


def _build_command_guard() -> bytes:
    # A registered import never reads the inherited directories: its own command lists (special_moves,
    # specials ticket 01) are read there, and an empty list refuses (no command matched, D7 = 0).
    refuse = (
        bytes.fromhex('4cdf0101')
        + round_intro.jump(OWN_COMMAND_DISPATCH)
    )
    check_registry = (
        bytes.fromhex('41f9') + round_intro.longword(MATCH_REGISTRY)
        + bytes.fromhex('4a300000')
        + _branch_short(BEQ, len(refuse))
    )
    cancel_jump = round_intro.jump(COMMAND_CHECK_CANCEL)
    original = (
        bytes.fromhex('4cdf0101')
        # Re-execute the original cancel-slot sentinel check before resuming native lookup.
        + bytes.fromhex('3029000a')
        + bytes.fromhex('0c40ffff')
        + _branch_short(BEQ, len(cancel_jump))
        + cancel_jump
        + round_intro.jump(COMMAND_CHECK_MAIN)
    )
    return (
        bytes.fromhex('48e78080')
        + bytes.fromhex('302c001e')
        + bytes.fromhex('0c40003f')
        + _branch_short(BHI, len(check_registry) + len(refuse))
        + check_registry
        + refuse
        + original
    )


def _build_pre_commit_guard() -> bytes:
    # Restore posture flags that input sub-scanners can mutate before the commit point:
    # - Standing Idle ($000): clear crouch bits (+$D7 0..2) and restore ready flag (+$DE bit 2).
    # - Crouch Idle ($005): preserve crouch-idle flag (+$D7 bit 0) and ready flag (+$DE bit 2).
    crouch_restore = (
        bytes.fromhex('08ec000000d7')    # set +$D7 bit 0 (crouch idle)
        + bytes.fromhex('08ec000200de')  # set +$DE bit 2 (posture ready)
    )
    check_crouch = (
        bytes.fromhex('0c6c00050020')    # current state == $005?
        + _branch_short(BNE, len(crouch_restore))
        + crouch_restore
    )
    idle_restore = (
        bytes.fromhex('02acfffffff800d4')  # clear +$D7 bits 0..2
        + bytes.fromhex('08ec000200de')    # set +$DE bit 2 (posture ready)
        + _branch_short(BRA, len(check_crouch))  # skip crouch check
    )
    refuse_body = (
        bytes.fromhex('396c00200140')      # restore wanted state = current state
        # +$D7 bits 3..6 belong to the normal jump, hop, hyper hop and super jump
        # handlers. Preserve them when declining an aerial attack.
        + bytes.fromhex('02ac3fffffff00d4')  # clear scanner scratch (+$D4 6..7)
        + bytes.fromhex('022c00f000df')    # clear scanner jump/attack scratch (+$DF 0..3)
        + bytes.fromhex('4a6c0020')        # current state == $000?
        + _branch_short(BNE, len(idle_restore))
        + idle_restore
        + check_crouch
        + bytes.fromhex('4cdf0102')
        + round_intro.jump(round_intro.INPUT_RETURN)
    )
    lookup_state = (
        bytes.fromhex('d241d241')
        + bytes.fromhex('41f9') + round_intro.longword(round_intro.STATE_TABLES)
        + bytes.fromhex('20701000')
        + bytes.fromhex('3200d241d241')
        + bytes.fromhex('22301000')
        + bytes.fromhex('0c81') + round_intro.longword(FALLBACK_HANDLER)
        + _branch_short(BNE, len(refuse_body))
    )
    check_reaction = (
        bytes.fromhex('0c40') + REACTION_STATE_FLOOR.to_bytes(2, 'big')
        + _branch_short(BCC, len(lookup_state) + len(refuse_body))
    )
    check_registry = (
        bytes.fromhex('41f9') + round_intro.longword(MATCH_REGISTRY)
        + bytes.fromhex('4a301000')
        + _branch_short(BEQ, len(check_reaction) + len(lookup_state) + len(refuse_body))
    )
    commit = (
        bytes.fromhex('4cdf0102')
        + round_intro.jsr(round_intro.COMMIT_STATE)
        + round_intro.jump(round_intro.INPUT_RETURN)
    )
    return (
        bytes.fromhex('302c0140')
        + bytes.fromhex('48e74080')
        + bytes.fromhex('322c001e')
        + bytes.fromhex('0c41003f')
        + _branch_short(BHI, len(check_registry) + len(check_reaction) + len(lookup_state) + len(refuse_body))
        + check_registry
        + check_reaction
        + lookup_state
        + refuse_body
        + commit
    )


def routines() -> bytes:
    """Assemble the fixed-ROM block for all three isolated pre-stage safety guards."""
    code = bytearray(b'\xff' * (AREA_END - AREA))
    blocks = (
        (FALLBACK_HANDLER, _build_fallback_handler()),
        (COMMAND_GUARD, _build_command_guard()),
        (PRE_COMMIT_GUARD, _build_pre_commit_guard()),
    )
    for (pc, block), end in zip(blocks, [pc for pc, _ in blocks[1:]] + [AREA_END]):
        if pc + len(block) > end:
            raise ValueError(f'stage guard routine at ${pc:06X} overlaps the next allocation')
        code[pc - AREA:pc - AREA + len(block)] = block
    return bytes(code)


# SHA-256 digests of the 10-byte original engine sites (no game bytes in git).
COMMAND_CHECK_HASH = 'b8c7f60409f6b9aa2f12d3b05383637a5459b49a6c1b5a9b84a9f6735da3fe07'
INPUT_COMMIT_HASH = '7ef39d167c3a3450271694cdd17ce36188cbe62581c04e738e109a5a04569e54'

PATCHES = (
    (COMMAND_CHECK_SITE, COMMAND_CHECK_HASH, round_intro.jump(COMMAND_GUARD) + round_intro.NOP * 2),
    (INPUT_COMMIT_SITE, INPUT_COMMIT_HASH, round_intro.jump(PRE_COMMIT_GUARD) + round_intro.NOP * 2),
)


def default_state_handlers(count: int) -> list[int]:
    """Return a state handler table initialised to the isolated pre-stage safety guard."""
    return [FALLBACK_HANDLER] * count


def state_table_uses_guard(state_blob: bytes) -> bool:
    """Return True if any 4-byte state pointer references FALLBACK_HANDLER."""
    needle = round_intro.longword(FALLBACK_HANDLER)
    return any(state_blob[i:i + 4] == needle for i in range(0, len(state_blob), 4))


def install(data: bytearray) -> None:
    """Install the isolated pre-stage safety guard routines and engine hook sites."""
    if len(data) != round_intro.PROGRAM_SIZE:
        raise ValueError('expected a 9 MiB CPU-order KOF 2003 program')
    code = routines()
    allocated = bytes(data[AREA:AREA_END])
    if allocated != b'\xff' * len(code) and allocated != code:
        raise ValueError('stage guard routine area is occupied')
    for pc, expected, patch in PATCHES:
        current = bytes(data[pc:pc + len(patch)])
        if current != patch and hashlib.sha256(current).hexdigest() != expected:
            raise ValueError(f'unexpected engine hook site at ${pc:06X}')
    data[AREA:AREA_END] = code
    for pc, _, patch in PATCHES:
        data[pc:pc + len(patch)] = patch
