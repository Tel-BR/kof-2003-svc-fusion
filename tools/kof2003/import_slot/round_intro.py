"""Register installed $0370 actions with the native round-start lifecycle.

Only registered fighter IDs opt in. The shared round director accepts a
finished intro as ready for its announcement and releases it at the native
combat-live edge. Original fighters keep their own handlers and skip behavior.
"""

import argparse
import hashlib
from collections.abc import Iterable, Mapping
from pathlib import Path

import svc_solo_slice as steps

PRIVATE = Path(__file__).resolve().parents[3] / 'private'
PROGRAM_SIZE = 0x900000
FIRST_IMPORTED = 0x25
LAST_IMPORTED = 0x3E
STATE_TABLES = 0x0704A2
INTRO_STATE = 0x0C0
STANDBY_STATE = 0x0C1
INTRO_ACTION = 0x0370
NATIVE_INTRO = 0x0409CC
NATIVE_STANDBY = 0x040CF2

IDLE = 0x02580A
PROLOGUE = 0x026EDC
INIT_PUSHBOX = 0x0279F4
INIT_ACTION = 0x0272FC
STEP_FINISHED = 0x0106D8
DRAW_INTRO = 0x026FA4
SET_WANTED_STATE = 0x02732A
COMMIT_STATE = 0x026A3C
DORMANT = 0x040DDA

# Fixed-ROM space beyond the original program tables, shared by all imports.
ENTRY = 0x0B9F00
WAIT_FADE = ENTRY + 0x20
PLAY = ENTRY + 0x50
WAIT_GO = ENTRY + 0x70
STANDBY = ENTRY + 0xA0
READY = ENTRY + 0xC0
SKIP_P1 = ENTRY + 0xD0
SKIP_P2 = ENTRY + 0xF0
DISPATCH_INTRO = ENTRY + 0x110
DISPATCH_STANDBY = ENTRY + 0x140
SKIP_INPUT = ENTRY + 0x170
INTRO_ACTIVE = ENTRY + 0x1B0
ENABLED_IDS = ENTRY + 0x1D0
ID_COUNT = 64
INPUT_GUARD = ENABLED_IDS + ID_COUNT
INPUT_SCAN = 0x024280
INPUT_RETURN = 0x02434A
PREPARE_INPUT = 0x027330

RTS = bytes.fromhex('4e75')
NOP = bytes.fromhex('4e71')


def longword(value):
    return value.to_bytes(4, 'big')


def jsr(address):
    return bytes.fromhex('4eb9') + longword(address)


def jump(address):
    return bytes.fromhex('4ef9') + longword(address)


def continuation(address):
    return bytes.fromhex('28bc') + longword(address)  # move.l #address,(a4)


def skip(position):
    # Current continuation in [ENTRY, STANDBY) means the intro still owns A4.
    return (bytes.fromhex('0c94') + longword(ENTRY) + bytes.fromhex('6508')
            + bytes.fromhex('0c94') + longword(STANDBY) + bytes.fromhex('650e')
            + jsr(COMMIT_STATE) + bytes.fromhex('297c') + longword(position)
            + bytes.fromhex('0024') + RTS)


def dispatch(native_entry, imported_entry, registry=ENABLED_IDS):
    # Preserve d0/a0, mask the fighter ID, and test its registration byte.
    return (bytes.fromhex('48e78080703fc06c001e41f9') + longword(registry)
            + bytes.fromhex('4a3000004cdf0101660c')
            + jsr(PROLOGUE) + jump(native_entry + 6) + jump(imported_entry))


def routines(standby_registry=ENABLED_IDS):
    code = bytearray(b'\xff' * (ENABLED_IDS - ENTRY))
    blocks = (
        (ENTRY, jsr(PROLOGUE) + jsr(INIT_PUSHBOX) + continuation(WAIT_FADE) + jump(WAIT_FADE)),
        # Wait for the native fade, then arm the animation once, before advancing any steps.
        (WAIT_FADE, bytes.fromhex('0c6dffff07c6661c') + jsr(PROLOGUE)
         + bytes.fromhex('303c0370') + jsr(INIT_ACTION) + continuation(PLAY) + jump(DRAW_INTRO) + RTS),
        (PLAY, jsr(PROLOGUE) + jsr(STEP_FINISHED) + bytes.fromhex('4a406706')
         + continuation(WAIT_GO) + jump(DRAW_INTRO)),
        # $107D60 is the round director's release after GO; $02732A requests a fighter state.
        (WAIT_GO, bytes.fromhex('4a2dfd6067147000') + jsr(SET_WANTED_STATE) + jsr(COMMIT_STATE)
         + jump(IDLE) + jsr(PROLOGUE) + jump(DRAW_INTRO)),
        # The negative step pointer suppresses the standby fighter's shadow as well as its sprite.
        (STANDBY, bytes.fromhex('426c0022297cffffffff0044') + continuation(DORMANT) + RTS),
        (READY, bytes.fromhex('0c90') + longword(WAIT_GO) + bytes.fromhex('67044a680020') + RTS),
        (SKIP_P1, skip(0x01300000)),
        (SKIP_P2, skip(0x01D00000)),
        (DISPATCH_INTRO, dispatch(NATIVE_INTRO, ENTRY)),
        (DISPATCH_STANDBY, dispatch(NATIVE_STANDBY, STANDBY, standby_registry)),
        # Suppress the native button-driven cutscene skip while either intro owns its fighter.
        (SKIP_INPUT, bytes.fromhex('48e78080206dfd1c') + jsr(INTRO_ACTIVE)
         + bytes.fromhex('4a00661c206dfd3c') + jsr(INTRO_ACTIVE)
         + bytes.fromhex('4a00660e4cdf0101102dfd7c802dfd84') + RTS
         + bytes.fromhex('4cdf01014200') + RTS),
        # Return D0=1 for a valid fighter running one of the imported intro continuations.
        (INTRO_ACTIVE, bytes.fromhex('20086b140c90') + longword(ENTRY) + bytes.fromhex('650c0c90')
         + longword(STANDBY) + bytes.fromhex('64047001') + RTS + bytes.fromhex('7000') + RTS),
    )
    for (pc, block), end in zip(blocks, [pc for pc, _ in blocks[1:]] + [ENABLED_IDS]):
        if pc + len(block) > end:
            raise ValueError(f'round intro routine at ${pc:06X} overlaps the next allocation')
        code[pc - ENTRY:pc - ENTRY + len(block)] = block
    return code


# Hash only the affected instructions, to keep original program bytes out of git.
READY_CHECK_HASH = 'e246fea37b77bd339e2b0a3e826af56abe15ce7ce47b46dc933a8284e1c44b39'
PROLOGUE_CALL_HASH = 'c81787275484f32e449d63d7fac2326c9e04550fac426dcb025a1da0aea9b95b'
# The command scan runs before the fighter on the first live frame. While
# WAIT_GO still owns the object, let its handler enter neutral before a held
# direction can request a different state. Other objects resume the native scan.
INPUT_GUARD_CODE = (bytes.fromhex('0c94') + longword(WAIT_GO) + bytes.fromhex('6606')
                    + jump(INPUT_RETURN) + jsr(PREPARE_INPUT) + jump(INPUT_SCAN + 6))
PATCHES = (
    (INPUT_SCAN, hashlib.sha256(jsr(PREPARE_INPUT)).hexdigest(), jump(INPUT_GUARD)),
    (INPUT_GUARD, hashlib.sha256(b'\xff' * len(INPUT_GUARD_CODE)).hexdigest(), INPUT_GUARD_CODE),
    (NATIVE_INTRO, PROLOGUE_CALL_HASH, jump(DISPATCH_INTRO)),
    (NATIVE_STANDBY, PROLOGUE_CALL_HASH, jump(DISPATCH_STANDBY)),
    (0x00C186, READY_CHECK_HASH, jsr(READY)),
    (0x00C19C, READY_CHECK_HASH, jsr(READY)),
    (0x00C0CE, '3b34b89d8a28bae19e6dc760cf84aa3ec798d572d75c3a12dce53b9c97a61a08',
     jsr(SKIP_INPUT) + NOP),
    (0x00C11C, 'd8de80ef3f47415ff74e6071cd57a32d7918d83dca6ca8beb1474ec7b8aabd54',
     jsr(SKIP_P1) + NOP * 4),
    (0x00C13E, 'e53d7c3dbb8238f0ce6e37d56ba4fe8f2f64bd45cdeb2a6c6ea06bc4e4dce797',
     jsr(SKIP_P2) + NOP * 4),
)


def _check_fighter(data: bytearray, fighter_id: int, frame_bank_table: int, step_end: int | None) -> None:
    bank = steps.long(data, frame_bank_table + 4 * fighter_id)
    if not steps.relocate_frames.FRAME_BANK_VALUE < bank < len(data) - 0x100000:
        raise ValueError(f'fighter ${fighter_id:02X} has no installed frame bank')
    directory = (steps.STEP_DIRECTORIES + steps.long(data, steps.STEP_DIRECTORIES + 4 * fighter_id)) & 0xFFFFFFFF
    end = len(data) if step_end is None else step_end
    if not bank + 0x100000 <= directory <= end - INTRO_ACTION * 2 - 2:
        raise ValueError(f'fighter ${fighter_id:02X} has no installed step directory')
    action_data = memoryview(data)[directory:end]
    intro = steps.word(action_data, 2 * INTRO_ACTION)
    idle = steps.word(action_data, 0)
    if not INTRO_ACTION < idle < intro:
        raise ValueError(f'fighter ${fighter_id:02X} has no dedicated intro action')
    if step_end is not None:
        # A declared directory has `idle` words. Keep the intro inside its own
        # action even when later steps share the same declared resource.
        offsets = (2 * steps.word(action_data, 2 * index) for index in range(idle))
        next_action = min((offset for offset in offsets if offset > 2 * intro), default=len(action_data))
        action_data = action_data[:next_action]
    try:
        script = steps.decode_script(action_data, 2 * intro)
    except (IndexError, ValueError) as error:
        raise ValueError(f'fighter ${fighter_id:02X} has an invalid intro script') from error
    if script[-1]['end'] > len(action_data):
        raise ValueError(f'fighter ${fighter_id:02X} has a truncated intro script')
    if not script[-1]['control_a'] & steps.END_HOLD or not all(step['duration'] for step in script):
        raise ValueError(f'fighter ${fighter_id:02X} must end its intro in a held pose after advancing its steps')
    if step_end is not None:
        frame_count = steps.word(data, bank + steps.relocate_frames.BANK_VALUE_BASE)
        for step in script:
            for layer, _, _ in step['layers']:
                frame = layer & 0x3FF
                if frame >= frame_count:
                    raise ValueError(f'fighter ${fighter_id:02X} intro frame {frame} is outside its frame bank')

    source = steps.long(data, STATE_TABLES + 4 * fighter_id)
    if not 0 < source < 0x100000 - STANDBY_STATE * 4 or source % 2:
        raise ValueError(f'fighter ${fighter_id:02X} has no fixed state table')
    if (steps.long(data, source), steps.long(data, source + INTRO_STATE * 4),
            steps.long(data, source + STANDBY_STATE * 4)) != (IDLE, NATIVE_INTRO, NATIVE_STANDBY):
        raise ValueError(f'fighter ${fighter_id:02X} does not have the expected lifecycle handlers')


def install_many(data: bytearray, fighter_ids: Iterable[int], *, frame_bank_table: int = steps.BANK_TABLE,
                 step_ends: Mapping[int, int] | None = None, standby_registry: int = ENABLED_IDS) -> None:
    """Validate installed intros using the supplied bank table and optional step resource ends."""
    fighter_ids = tuple(fighter_ids)
    if len(data) != PROGRAM_SIZE or not fighter_ids or any(
            not FIRST_IMPORTED <= fighter_id <= LAST_IMPORTED for fighter_id in fighter_ids):
        raise ValueError('expected a prepared program and at least one imported fighter ID')
    for fighter_id in fighter_ids:
        _check_fighter(data, fighter_id, frame_bank_table,
                       None if step_ends is None else step_ends[fighter_id])

    code = routines(standby_registry)
    allocated = data[ENTRY:ENABLED_IDS]
    registered = data[ENABLED_IDS:ENABLED_IDS + ID_COUNT]
    if allocated == b'\xff' * len(code) and registered == b'\xff' * ID_COUNT:
        registered = bytearray(ID_COUNT)
    elif (allocated != code or any(registered[:FIRST_IMPORTED]) or any(registered[LAST_IMPORTED + 1:])
          or any(flag not in (0, 1) for flag in registered)):
        raise ValueError('round intro routine area is occupied')
    for pc, expected, patch in PATCHES:
        current = data[pc:pc + len(patch)]
        if current != patch and hashlib.sha256(current).hexdigest() != expected:
            raise ValueError(f'unexpected round director code at ${pc:06X}')

    for fighter_id in fighter_ids:
        registered[fighter_id] = 1
    data[ENTRY:ENABLED_IDS] = code
    data[ENABLED_IDS:ENABLED_IDS + ID_COUNT] = registered
    for pc, _, patch in PATCHES:
        data[pc:pc + len(patch)] = patch


def install(data: bytearray, fighter_id: int) -> None:
    """Enable the shared round lifecycle for one fighter with an installed intro."""
    install_many(data, (fighter_id,))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--id', required=True, action='append', type=lambda value: int(value, 0),
                        dest='fighter_ids', help='imported fighter ID, repeat for each prepared intro')
    args = parser.parse_args()
    try:
        source = args.source.resolve(strict=True)
        destination = args.destination.resolve()
        if not all(path.is_relative_to(PRIVATE.resolve()) for path in (source, destination)):
            raise ValueError('input and output must be inside private/')
        data = bytearray(source.read_bytes())
        if hashlib.sha256(data).hexdigest() != args.sha256.lower():
            raise ValueError('program SHA-256 does not match the supplied identity')
        fighter_ids = tuple(dict.fromkeys(args.fighter_ids))
        install_many(data, fighter_ids)
        with destination.open('xb') as output:
            output.write(data)
    except (OSError, ValueError) as error:
        parser.exit(1, f'Cannot register round intro: {error}\n')
    registered = ', '.join(f'${fighter_id:02X}' for fighter_id in fighter_ids)
    print(f'Registered round intro for {registered}. SHA-256 {hashlib.sha256(data).hexdigest()}')


if __name__ == '__main__':
    main()
