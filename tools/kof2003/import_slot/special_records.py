"""Generic KOF 2003 command records for imported specials (specials ticket 02, spec "Delivery speed" 1).

A fighter's declaration names a motion ("quarter-circle-forward"), the buttons and the state it enters.
This module turns that into the 12-byte record KOF 2003's own reader ($029510) understands, reading every
stock value from the supplied program (ADR 0005); nothing here is game data, only field positions,
shapes and the rules to pick the most common stock value of each field.

Record fields (VERIFIED STATIC against the reader, $029510 and its sub-checks; checked against every
stock single-button special by the tests):

* +0 button-check mode and flags, +1 posture/air flags (the air form differs here), +2 unused,
* +3 type: bit 1 = buttons must be held, bits 6-7 = power level, bit 2 = costs power (a super);
* +4/+5 button mask (all bits required together: two buttons pressed together are one record);
* +6 pattern number (a motion) or direction nibble (a command attack);
* +7 minimum height for air records, +10/+11 the state to enter.

A command attack (direction + button) has the same shape: +3 is 2, +4 allows some directions around
the required one at +6.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

PATTERN_TABLE = 0x0790AE             # motion step table, read by $029D80
BUTTONS = {'a': 0x10, 'b': 0x20, 'c': 0x40, 'd': 0x80}
FORWARD, BACK, DOWN, UP = 0x08, 0x04, 0x02, 0x01

# Motions as the inputs the player makes, in input order, relative to the facing (forward 8, back 4,
# down 2, up 1). The stock table stores each pattern's steps last input first.
PATTERN_MOTIONS: Dict[str, Tuple[int, ...]] = {
    'quarter-circle-forward': (DOWN, DOWN | FORWARD, FORWARD),
    'quarter-circle-back': (DOWN, DOWN | BACK, BACK),
    'half-circle-forward': (BACK, DOWN | BACK, DOWN, DOWN | FORWARD, FORWARD),
    'half-circle-back': (FORWARD, DOWN | FORWARD, DOWN, DOWN | BACK, BACK),
    'forward-down-down-forward': (FORWARD, DOWN, DOWN | FORWARD),
    'back-down-down-back': (BACK, DOWN, DOWN | BACK),
}
# Direction nibble of a command attack (+6).
DIRECTIONS = {'forward': FORWARD, 'back': BACK, 'down': DOWN, 'down-forward': DOWN | FORWARD}
RECORD = 12


def _word(data, at):
    return int.from_bytes(data[at:at + 2], 'big')


def button_mask(buttons: str) -> int:
    """Stock button mask of one or more buttons pressed together ('a', 'ac', 'bd')."""
    if not buttons or len(set(buttons)) != len(buttons) or any(letter not in BUTTONS for letter in buttons):
        raise ValueError(f'bad buttons {buttons!r}')
    mask = 0
    for letter in buttons:
        mask |= BUTTONS[letter]
    return mask


def decode_pattern(program: bytes, number: int):
    """(head, steps) of motion pattern `number`; each step is (kind, window, mask, value, extra)."""
    at = PATTERN_TABLE + _word(program, PATTERN_TABLE + 2 * number)
    head = program[at]
    at += 1
    steps = []
    while program[at]:
        flags = program[at]
        mask, value = program[at + 1], program[at + 2]
        at += 3
        extra = None
        if flags & 0x80:
            extra = program[at]
            at += 1
        steps.append((('charge' if flags & 0x80 else 'step') + ('-any' if flags & 0x40 else ''),
                      flags & 0x3F, mask, value, extra))
    return head, steps


def pattern_count(program: bytes) -> int:
    return _word(program, PATTERN_TABLE) // 2


def _shape(program: bytes, number: int) -> Optional[Tuple[int, ...]]:
    """The inputs of a plain direction pattern in input order, or None for charges and other shapes."""
    _, steps = decode_pattern(program, number)
    if not steps or any(kind != 'step' or mask != 0x0F for kind, _, mask, _, _ in steps):
        return None
    return tuple(value for _, _, _, value, _ in reversed(steps))


def find_pattern(program: bytes, motion: str, usage: Optional[Counter] = None) -> int:
    """The pattern number whose decoded steps are `motion`. Several patterns with the same steps
    (different windows) are told apart by how many stock records use each; a tie is refused."""
    if motion not in PATTERN_MOTIONS:
        raise ValueError(f'unknown motion {motion!r}')
    wanted = PATTERN_MOTIONS[motion]
    found = [number for number in range(pattern_count(program)) if _shape(program, number) == wanted]
    if not found:
        raise ValueError(f'the supplied program has no pattern for {motion}')
    if len(found) == 1:
        return found[0]
    ranked = sorted(found, key=lambda number: -(usage or Counter())[number])
    if usage is None or usage[ranked[0]] == usage[ranked[1]]:
        raise ValueError(f'{motion}: patterns {found} have the same steps and no clear most used one')
    return ranked[0]


def _mode(values, what='value'):
    ranked = Counter(values).most_common(2)
    if not ranked or (len(ranked) == 2 and ranked[0][1] == ranked[1][1]):
        raise ValueError(f'no single most common value for {what}: {ranked}')
    return ranked[0][0]


@dataclass(frozen=True)
class RecordForms:
    """The stock record forms, each the most common one in the supplied program."""
    special: bytes               # +0..+3 of a ground one-button special
    air_special: bytes           # +0..+3 of an air special
    command: bytes               # +0..+3 of a ground command attack
    air_command: bytes           # +0..+3 of an air command attack
    command_masks: Dict[int, int]    # direction nibble -> +4 (the directions the attack tolerates)
    air_command_masks: Dict[int, int]


def stock_forms(program: bytes, fighters=range(0x24)) -> RecordForms:
    """Read the forms from the first posture list of every stock fighter."""
    import special_moves
    records: List[bytes] = []
    for fighter in fighters:
        records += special_moves.posture_lists(program, fighter)[0]
    one_button = [r for r in records if r[5] in BUTTONS.values()]
    plain = [r for r in one_button if r[4] == r[5]]          # specials: the mask is the button
    special = [r for r in plain if r[3] == 0x03 and r[7] == 0]
    air_special = [r for r in plain if r[3] == 0x03 and r[7] != 0]
    command = [r for r in one_button if r[3] == 0x02 and r[7] == 0]    # +4 tolerates directions instead
    air_command = [r for r in one_button if r[3] == 0x02 and r[7] != 0]
    form = _mode(tuple(r[:4]) for r in special)
    air_form = _mode(tuple(r[:4]) for r in air_special)
    command_form = _mode(tuple(r[:4]) for r in command)
    air_command_form = _mode(tuple(r[:4]) for r in air_command)
    masks, air_masks = {}, {}
    for found, records_for, form_head in ((masks, command, command_form), (air_masks, air_command, air_command_form)):
        for value in DIRECTIONS.values():
            seen = [r[4] for r in records_for if tuple(r[:4]) == form_head and r[6] == value]
            if seen:
                # A tie keeps the widest mask: SVC reads a diagonal as its direction (HYPOTHESIS until the
                # scenarios run), so the tolerant stock form fits the declared commands.
                ranked = Counter(seen).most_common()
                found[value] = max(mask for mask, count in ranked if count == ranked[0][1])
    return RecordForms(bytes(form), bytes(air_form), bytes(command_form), bytes(air_command_form),
                       masks, air_masks)


def special_record(program: bytes, forms: RecordForms, motion: str, buttons: str, state: int,
                   *, air_height: Optional[int] = None, usage: Optional[Counter] = None) -> bytes:
    """One command record: the motion, then the buttons together, entering `state`."""
    mask = button_mask(buttons)
    head = forms.air_special if air_height else forms.special
    return _finish(head + bytes([mask, mask, find_pattern(program, motion, usage), air_height or 0]), state)


def command_record(forms: RecordForms, direction: str, buttons: str, state: int,
                   *, air_height: Optional[int] = None) -> bytes:
    """One command attack: a direction held with the buttons, entering `state`."""
    if direction not in DIRECTIONS:
        raise ValueError(f'unknown direction {direction!r}')
    value = DIRECTIONS[direction]
    masks = forms.air_command_masks if air_height else forms.command_masks
    if value not in masks:
        raise ValueError(f'the supplied program has no {"air " if air_height else ""}command attack for {direction}')
    mask = button_mask(buttons)
    head = forms.air_command if air_height else forms.command
    return _finish(head + bytes([masks[value], mask, value, air_height or 0]), state)


def run_record(forms: RecordForms, buttons: str, state: int) -> bytes:
    """A run-only command attack (any direction + buttons; gated to state $023 in CANCEL_REDIRECT)."""
    # +0 bits 4-5 = 0x10 ($02993E exact dir match): +4 = 0xF0 masks all buttons and zero direction bits,
    # so (held & 0) == 0 always matches while CANCEL_REDIRECT restricts the state to Run ($023).
    if forms.command[0] & 0x30 != 0x10:
        raise ValueError(f'unexpected stock command form header {forms.command.hex()}')
    return _finish(forms.command + bytes([0xF0, button_mask(buttons), 0x00, 0x00]), state)


def air_button_record(forms: RecordForms, buttons: str, state: int, air_height: int, *, chained=False) -> bytes:
    """An aerial command attack on a bare button (Youshi Ken's C): the run record's trick on the air form, so
    +4 = $F0 masks every direction bit and any direction matches; CANCEL_REDIRECT gates which air states enter.

    A chained record (read from a running move's cancel list) clears the class in +3 bits 0-2: the reader refuses
    class 2-5 records while the matching +$DC bit is set ($029782), and a special state sets +$DC to $3D, so a
    command-attack-class record never matches inside a move (Youshi Ken's second C, ticket 03, VERIFIED RUNTIME)."""
    if forms.air_command[0] & 0x30 != 0x10:
        raise ValueError(f'unexpected stock air command form header {forms.air_command.hex()}')
    head = bytearray(forms.air_command)
    if chained:
        head[3] &= 0xF8
    return _finish(bytes(head) + bytes([0xF0, button_mask(buttons), 0x00, air_height]), state)


def _finish(first_eight: bytes, state: int) -> bytes:
    """+8/+9 are zero in every stock one-button record; +10/+11 hold the state."""
    return first_eight + bytes(2) + state.to_bytes(2, 'big')
