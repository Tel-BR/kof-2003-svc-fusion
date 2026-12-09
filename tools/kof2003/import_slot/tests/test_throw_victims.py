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
import svc_solo_slice  # noqa: E402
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


def test_iori_b_uses_the_matching_settled_frame_when_the_victim_reaches_the_floor():
    _, airborne, _, settled = throw_victims.THROW_VICTIM_STEPS[0x319]
    assert airborne[0] == 0x196
    assert settled[:3] == (0x197, 0, 1)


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
        assert [s['boxes'] for s in steps] == [dict(v.boxes) for v in stock]
        assert [s['mask'] for s in steps] == [v.box_mask for v in stock]
        assert all(s['sound'] is None for s in steps)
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


def _rect_bounds(layers, dims):
    """Pixel bounds as drawn, with KOF's one-pixel correction on each reflected axis."""
    boxes = []
    for (word, x, y), (cols, rows) in zip(layers, dims):
        x0 = 2 * x if not word & MIRROR_BIT else 1 - 2 * x - 16 * cols
        bottom = 1 - 2 * y if word & UPSIDE_DOWN_BIT else 2 * y - 16 * rows
        boxes.append((x0, bottom, x0 + 16 * cols, bottom + 16 * rows))
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


@pytest.mark.parametrize('mirrored', (False, True))
@pytest.mark.parametrize('upside_down', (False, True))
def test_victim_layers_land_on_the_stock_frame_by_center_and_bottom(mirrored, upside_down):
    # Bug 1 (owner, 2026-12-08): a horizontal SVC frame (8x7) drawn where KOF has a vertical one (7x8)
    # with the SVC frame's own offsets landed far from the stock frame (120 px in Kyo's throw, step 4).
    stock_word = 0x0123 | (MIRROR_BIT if mirrored else 0) | (UPSIDE_DOWN_BIT if upside_down else 0)
    stock = throw_victims.StockFrame(((stock_word, -9, 44, 7, 8),))
    imported = [(0x0045 | (MIRROR_BIT if mirrored else 0), 30, -12)]
    aligned = throw_victims.align_layers(imported, [(8, 7)], stock)
    want = _rect_bounds([(stock.layers[0][0], *stock.layers[0][1:3])], [stock.layers[0][3:5]])
    got = _rect_bounds(aligned, [(8, 7)])
    assert abs((got[0] + got[2]) // 2 - (want[0] + want[2]) // 2) <= 1  # same center column
    assert abs(got[1] - want[1]) <= 1                                   # same floor line
    assert [word for word, _, _ in aligned] == [word for word, _, _ in imported]  # flips untouched


def test_victim_layers_keep_their_relative_layout_when_aligned():
    stock = throw_victims.StockFrame(((0x0001, 0, 30, 6, 6),))
    layers = [(0x0010, 10, 20), (0x0011, 30, 20), (0x0012, 10, 0)]
    dims = [(4, 4), (2, 4), (4, 2)]
    aligned = throw_victims.align_layers(layers, dims, stock)
    assert {(x - ox, y - oy) for (_, x, y), (_, ox, oy) in zip(aligned, layers)} == {(aligned[0][1] - 10, aligned[0][2] - 20)}


def test_frame_choice_prefers_the_nearest_frame_of_the_stock_orientation():
    dims = [(4, 8), (4, 8), (8, 4), (8, 4), (8, 4), (4, 8)]  # (cols, rows): vertical, vertical, horizontal...
    pick = throw_victims.pick_frame_index
    assert pick(dims, 1, True) == 2 and pick(dims, 4, False) == 5 and pick(dims, 3, True) == 3
    assert pick(dims, 0, False) == 0
    assert pick([(4, 8)] * 3, 1, True) == 1  # no frame of that orientation: keep the time choice
    assert pick([], 0, True) == 0 and pick([(0, 0)] * 2, 1, True) == 1  # unknown sizes: keep the time choice


@ROMS
def test_whip_victim_keeps_the_defensive_slots_required_by_the_follow_up():
    program = KOF_PROGRAM.read_bytes()
    ground = compiler.stock_ground_reference(program)
    fighter = _synthetic_fighter()
    action = 0x315
    stock = compiler.stock_action_steps(program, 0x1E, action)
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=ground)
    step, = decode_action(steps_blob, action)
    assert set(step['boxes']) == {1, 2}
    assert step['boxes'] == stock[0]['boxes']
    assert step['mask'] == stock[0]['mask'] != 0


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


@ROMS
def test_trio_victim_steps_stand_where_stock_draws_them_and_mostly_keep_its_orientation():
    # Verify the encoded offsets after compilation, including stock frames that the engine reflects vertically.
    kof = KOF_PROGRAM.read_bytes()
    svc_rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    stock = throw_victims.stock_throw_victims(kof)
    for table in TRIO_TABLES:
        fighter = svc_extract.extract_fighter(svc_rom, table)
        steps = wrong_shape = 0
        for action, stock_steps in stock.actions.items():
            encoded = throw_victims.compile_victim_action(fighter, action, stock_steps)
            rendered_steps = svc_solo_slice.decode_script(encoded, 0)
            for index, step in enumerate(stock_steps):
                assert rendered_steps[index]['boxes'] == dict(step.boxes)
                assert all(slot != 0 and data[1] == compiler.ATTACK_INDEX_DEFENSIVE
                           for slot, data in step.boxes)
                assert rendered_steps[index]['mask'] == step.box_mask
                records = throw_victims.step_records(fighter, action, index)
                dims = [(fighter.pose_cols[r.pose_num], fighter.pose_rows[r.pose_num]) for r in records]
                got = _rect_bounds(rendered_steps[index]['layers'], dims)
                want = _rect_bounds([layer[:3] for layer in step.frame.layers], [layer[3:] for layer in step.frame.layers])
                case = f'{fighter.name} ${action:03X}/{index}'
                assert abs((got[0] + got[2]) // 2 - (want[0] + want[2]) // 2) <= 1, case
                assert abs(got[1] - want[1]) <= 1, case
                source = throw_victims.THROW_VICTIM_STEPS[action][index]
                if source is not None:
                    steps += 1
                    wrong_shape += (dims[0][0] > dims[0][1]) != source[5]
        # Dhalsim's reactions lack a lying frame in a few animations ($234/$236): the time choice stays there.
        assert wrong_shape <= 0.12 * steps, f'{fighter.name}: {wrong_shape} of {steps} steps keep the wrong orientation'
