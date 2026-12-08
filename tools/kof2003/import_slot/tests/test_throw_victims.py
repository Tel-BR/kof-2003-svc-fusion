"""Received grabs (ticket 13): KOF 2003 throw victims drawn the KOF way with the fighter's own reactions.

Mechanics stay stock KOF 2003 (victim state handler, step timing, placement command, flags,
release); each step draws the fighter's installed reaction frame that the stock victim reuses, with
KOF's flips, mirroring through bit 12 and upside down through ADR 0009 upright copies, never bit 13.
Only ids, frame counts and addresses appear here; no game bytes.
"""
import dataclasses
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import kof_compiler as compiler  # noqa: E402
import match_install as match  # noqa: E402
import round_fighter  # noqa: E402
import stage_guard  # noqa: E402
import svc_extract  # noqa: E402
import throw_victims  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE  # noqa: E402
from test_round_fighter import _synthetic_fighter, decode_action  # noqa: E402

PRIVATE = ROOT / 'private/work/decryption-mame/results'
SVC_PROGRAM = PRIVATE / 'svc-program-mame/maincpu.bin'
KOF_PROGRAM = PRIVATE / 'kof2003-port/271-pd.bin'
TRIO_TABLES = (19, 20, 18)
KYO_THROW_DURATIONS = (3, 16, 5, 5, 4, 5, 9, 4, 4, 17)
UPSIDE_DOWN_BIT = 0x2000
MIRROR_BIT = compiler.KOF_FLIP_H
ROMS = pytest.mark.skipif(not (SVC_PROGRAM.exists() and KOF_PROGRAM.exists()), reason='private ROMs not found')


def test_every_victim_state_escape_and_wire_knockdown_is_installed_with_its_stock_handler():
    fighter = _synthetic_fighter()
    state_blob, _ = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    matrix = compiler.build_universal_state_matrix()
    states = [*throw_victims.THROW_VICTIM_STATES, 0x0D0, 0x0D1, 0x130]
    assert len(throw_victims.THROW_VICTIM_STATES) == 188
    for state in states:
        assert state in round_fighter.POSTURE_AND_TAG_STATES, f'${state:03X} missing'
        spec = matrix[state]
        assert spec.status is compiler.MappingStatus.VERIFIED and spec.evidence
        installed = int.from_bytes(state_blob[4 * state:4 * state + 4], 'big')
        assert installed == spec.canonical_handler != stage_guard.FALLBACK_HANDLER
    assert matrix[0x17C].canonical_handler == 0x03E75E
    assert matrix[0x0D0].canonical_handler == 0x03D996
    assert matrix[0x130].canonical_handler == compiler.reaction_handler(0x130)


def test_victim_actions_keep_kof_timing_placement_and_flags_and_never_send_upside_down():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    for action, stock in GROUND_REFERENCE.throw_victims.actions.items():
        steps = decode_action(steps_blob, action)
        assert [(s['duration'], s['command'], s['operands'], s['flags']) for s in steps] == [
            (v.duration, v.command, v.operands, v.flags) for v in stock], f'${action:03X}'
        assert all(not s['boxes'] and s['sound'] is None for s in steps)
        assert all(not layer[0] & UPSIDE_DOWN_BIT for s in steps for layer in s['layers'])
        assert steps[-1]['control_a'] & 0xF0 == stock[-1].end_control


def test_mirrored_steps_toggle_bit_12_and_upside_down_steps_use_upright_copies():
    fighter = _synthetic_fighter()
    upright = throw_victims.upright_frames(fighter)
    for action, sources in throw_victims.THROW_VICTIM_STEPS.items():
        for index, source in enumerate(sources):
            if source is None:
                continue
            records = throw_victims.step_records(fighter, action, index)
            for record in records:
                word, x, y = throw_victims.victim_layer(record, fighter, upright, upside_down=source[4])
                assert bool(word & MIRROR_BIT) == record.h_flip
                if source[4] and record.v_flip:
                    # Turned over in place: the upright copy keeps the unflipped frame's offsets.
                    plain = compiler.kof_layer(dataclasses.replace(record, v_flip=False), fighter, upright)
                    assert (word & 0x3FF, x, y) == (upright[record.pose_num], plain[1], plain[2])


def test_throw_only_steps_and_substitutes_are_declared():
    throw_only = {action for action, sources in throw_victims.THROW_VICTIM_STEPS.items() if None in sources}
    assert throw_only == set(throw_victims.THROW_ONLY_POSES)
    used = {s[0] for sources in throw_victims.THROW_VICTIM_STEPS.values() for s in sources if s}
    missing = {throw_victims.SOURCE_SUBSTITUTES.get(a, a) for a in used} - set(throw_victims.REACTION_ANIMATIONS)
    assert not missing, sorted(hex(a) for a in missing)


def test_escape_uses_svc_escape_drawings_with_kof_timing_and_sound():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    profile = GROUND_REFERENCE.throw_victims.escape
    steps = decode_action(steps_blob, throw_victims.ESCAPE_ACTION)
    assert sum(s['duration'] for s in steps) == profile.duration
    assert steps[0]['sound'] == profile.sound and all(s['sound'] is None for s in steps[1:])
    assert steps[0]['command'] == profile.first_command
    assert all(s['flags'] == profile.flags and not s['boxes'] for s in steps)


@ROMS
def test_layout_handlers_and_choreographies_match_the_stock_program():
    kof = KOF_PROGRAM.read_bytes()
    for state, (handler, _name, _actions) in throw_victims.THROW_VICTIM_STATES.items():
        handlers = Counter(svc_extract.read_u32(kof, svc_extract.read_u32(kof, match.STATE_DIRECTORY + 4 * f) + 4 * state)
                           for f in compiler.STOCK_FIGHTER_IDS)
        assert handlers.most_common(1)[0] == (handler, len(compiler.STOCK_FIGHTER_IDS)), f'${state:03X}'
    stock = throw_victims.stock_throw_victims(kof)
    for action, sources in throw_victims.THROW_VICTIM_STEPS.items():
        assert len(stock.actions[action]) == len(sources), f'${action:03X}'
    assert tuple(s.duration for s in stock.actions[0x28C]) == KYO_THROW_DURATIONS
    assert stock.escape.duration == 32 and stock.escape.sound == 0xC08A


@ROMS
def test_trio_victims_compile_with_kof_timing_and_fit_the_frame_directory():
    kof = KOF_PROGRAM.read_bytes()
    svc_rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    ground = compiler.stock_ground_reference(kof)
    for table in TRIO_TABLES:
        fighter = svc_extract.extract_fighter(svc_rom, table)
        _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=ground)
        kyo = decode_action(steps_blob, 0x28C)
        assert tuple(s['duration'] for s in kyo) == KYO_THROW_DURATIONS
        assert [s['operands'] for s in kyo] == [v.operands for v in ground.throw_victims.actions[0x28C]]
        for action in throw_victims.THROW_VICTIM_STEPS:
            steps = decode_action(steps_blob, action)
            assert all(not layer[0] & UPSIDE_DOWN_BIT for s in steps for layer in s['layers']), \
                f'{fighter.name} ${action:03X} sends the upside-down bit'
        upright = throw_victims.upright_frames(fighter)
        assert max(upright.values()) < 1024, f'{fighter.name}: frame directory overflows'
        escape = decode_action(steps_blob, throw_victims.ESCAPE_ACTION)
        assert sum(s['duration'] for s in escape) == 32
