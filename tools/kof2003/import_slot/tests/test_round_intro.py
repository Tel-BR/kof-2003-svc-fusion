"""The shared round lifecycle registers imports without editing their state tables."""

import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import round_intro as intro  # noqa: E402
import svc_solo_slice as steps  # noqa: E402

FIGHTERS = (0x25, 0x31, 0x3E)


@pytest.fixture
def prepared(monkeypatch):
    program = bytearray(b'\xff' * intro.PROGRAM_SIZE)
    state_table, frame_bank, step_table = 0x80000, 0x600000, 0x710000
    for fighter in FIGHTERS:
        for table, value in ((intro.STATE_TABLES, state_table), (steps.BANK_TABLE, frame_bank),
                             (steps.STEP_DIRECTORIES, step_table - steps.STEP_DIRECTORIES)):
            ptr = table + 4 * fighter
            program[ptr:ptr + 4] = value.to_bytes(4, 'big')
    for state, handler in ((0, intro.IDLE), (intro.INTRO_STATE, intro.NATIVE_INTRO),
                           (intro.STANDBY_STATE, intro.NATIVE_STANDBY), (0x2D2, 0x60000)):
        ptr = state_table + 4 * state
        program[ptr:ptr + 4] = handler.to_bytes(4, 'big')
    idle_word, intro_word = 1024, 1056
    program[step_table:step_table + 2] = idle_word.to_bytes(2, 'big')
    ptr = step_table + 2 * intro.INTRO_ACTION
    program[ptr:ptr + 2] = intro_word.to_bytes(2, 'big')
    pose = steps.encode_step(dict(duration=5, mask=1, flags=b'\0' * 4, layers=[(1, 0, 0)],
                                  control_a=steps.END_HOLD, boxes={}, sound=None,
                                  command=0, operands=b''))
    ptr = step_table + 2 * intro_word
    program[ptr:ptr + len(pose)] = pose

    # Exercise the guards with invented data while leaving the real signatures in production.
    patches = []
    for pc, _, patch in intro.PATCHES:
        original = b'\x77' * len(patch)
        program[pc:pc + len(patch)] = original
        patches.append((pc, hashlib.sha256(original).hexdigest(), patch))
    monkeypatch.setattr(intro, 'PATCHES', patches)
    return program


def test_registration_commutes_and_preserves_every_state_entry(prepared):
    forward = bytearray(prepared)
    reverse = bytearray(prepared)
    for fighter in FIGHTERS:
        intro.install(forward, fighter)
    for fighter in reversed(FIGHTERS):
        intro.install(reverse, fighter)
    intro.install(reverse, 0x31)
    assert forward == reverse
    assert forward[intro.ENABLED_IDS:intro.ENABLED_IDS + intro.ID_COUNT] == \
        bytes(slot in FIGHTERS for slot in range(intro.ID_COUNT))
    assert forward[intro.STATE_TABLES:0x90000] == prepared[intro.STATE_TABLES:0x90000]


def test_missing_intro_leaves_program_intact(prepared):
    before = bytes(prepared)
    with pytest.raises(ValueError, match='no installed frame bank'):
        intro.install(prepared, 0x32)
    assert prepared == before


def test_batch_registration_leaves_program_intact_if_one_intro_is_missing(prepared):
    before = bytes(prepared)
    with pytest.raises(ValueError, match=r'fighter \$32 has no installed frame bank'):
        intro.install_many(prepared, (0x31, 0x32))
    assert prepared == before


def test_batch_registration_matches_individual_registration(prepared):
    expected = bytearray(prepared)
    for fighter in FIGHTERS:
        intro.install(expected, fighter)

    intro.install_many(prepared, reversed(FIGHTERS))
    assert prepared == expected


def test_occupied_routine_area_leaves_program_intact(prepared):
    prepared[intro.ENABLED_IDS] = 0
    before = bytes(prepared)
    with pytest.raises(ValueError, match='routine area is occupied'):
        intro.install(prepared, 0x31)
    assert prepared == before


def test_unknown_registration_cannot_enable_an_original_fighter(prepared):
    intro.install(prepared, 0x31)
    prepared[intro.ENABLED_IDS] = 1
    before = bytes(prepared)
    with pytest.raises(ValueError, match='routine area is occupied'):
        intro.install(prepared, 0x31)
    assert prepared == before
