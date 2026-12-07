"""Ground normals (Basic Combat 05): damage adaptation, attack boxes and the slot's rows."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import kof_compiler as compiler  # noqa: E402
import match_install as match  # noqa: E402
import normal_attacks as normals  # noqa: E402
import relocate_action_tables as tables  # noqa: E402
import round_fighter  # noqa: E402
import svc_extract  # noqa: E402
import svc_solo_slice as svc  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE, STOCK_NORMALS  # noqa: E402
from test_round_fighter import _synthetic_fighter, decode_action  # noqa: E402

PRIVATE = ROOT / 'private/work/decryption-mame/results'
SVC_PROGRAM = PRIVATE / 'svc-program-mame/maincpu.bin'
KOF_PROGRAM = PRIVATE / 'kof2003-port/271-pd.bin'
TRIO_TABLES = (19, 20, 18)


def test_kof_loss_follows_the_stock_formula():
    # No defence: the hit takes its damage; the random term never lowers it below 1.
    assert normals.kof_loss_range(10, 0) == (9, 10)
    assert normals.kof_loss_range(1, 200) == (1, 1)
    assert normals.kof_expected_loss(0, 17) == 0


def test_adapted_damage_keeps_the_svc_share_of_a_life_bar():
    for value in range(1, 40):
        damage = normals.adapted_damage(value, 200, 30)
        share = normals.svc_expected_loss(value, 200) / normals.SVC_MAX_HP
        error = abs(normals.kof_expected_loss(damage, 30) / normals.KOF_MAX_HP - share)
        for other in (damage - 1, damage + 1):
            if other > 0:
                assert error <= abs(normals.kof_expected_loss(other, 30) / normals.KOF_MAX_HP - share)


def _attack_animation():
    """Startup frame, two frames with an attack box in slot 0, then recovery."""
    fighter = _synthetic_fighter()
    anim = fighter.animations[0x62]
    frame = lambda index, duration: svc_extract.ScriptStep(  # noqa: E731
        step_index=index, cpu_addr=0, file_offset=0, is_frame=True, duration_frames=duration,
        record_index=index, flags=({1: 0x47, 2: 0x07}.get(index, 0x06), 0))
    box = lambda slot, kind, x: svc_extract.ScriptStep(  # noqa: E731
        step_index=0, cpu_addr=0, file_offset=0, is_frame=False, opcode=svc_extract.OP_BOX,
        box=svc_extract.CollisionBox(slot=slot, kind=kind, x=x, y=-30, w=12, h=8, raw_hex=''))
    anim.steps = [box(1, 1, -2), box(2, 2, -4), frame(0, 3), box(0, 13, -20), frame(1, 2), frame(2, 2),
                  frame(3, 5), svc_extract.ScriptStep(step_index=9, cpu_addr=0, file_offset=0, is_frame=False,
                                                      opcode=svc_extract.OP_HOLD)]
    return fighter, anim


def test_attack_boxes_take_the_profile_kind_and_index_and_steps_take_phase_flags():
    fighter, anim = _attack_animation()
    profile = STOCK_NORMALS.profiles[compiler.ACT_STAND_C_CLOSE]
    script = compiler.compile_animation_to_step_script(anim, fighter, compiler.ACT_STAND_C_CLOSE, sound_map={},
                                                       stop_motion=True, attack=profile)
    steps = svc.decode_script(script, 0)
    assert [step['duration'] for step in steps] == [3, 2, 2, 5]
    assert [step['flags'] for step in steps] == [profile.first, profile.active, profile.active, profile.recovery]
    assert steps[0]['sound'] == profile.sound and steps[0]['command'] == compiler.CMD_VELOCITY_ZERO
    assert steps[1]['boxes'][0] == bytes([profile.kind, profile.index, 20, 30, 12, 8])
    assert [step['mask'] & 1 for step in steps] == [0, 1, 1, 0]
    assert steps[-1]['control_a'] & svc.END_HOLD


def test_the_svc_single_hit_mark_becomes_the_kof_single_hit_mask_bit():
    # SVC marks a frame with flag bit 6 (here the first active frame); KOF 2003 arms single-hit
    # mode from step-mask bit 5 ($027A70 -> $027ACC sets +$D8 bit 7), so the second active step
    # cannot hit again after the first one connects.
    fighter, anim = _attack_animation()
    profile = STOCK_NORMALS.profiles[compiler.ACT_STAND_C_CLOSE]
    script = compiler.compile_animation_to_step_script(anim, fighter, compiler.ACT_STAND_C_CLOSE, sound_map={},
                                                       stop_motion=True, attack=profile)
    assert [step['mask'] & compiler.STEP_SINGLE_HIT for step in svc.decode_script(script, 0)] == [
        0, compiler.STEP_SINGLE_HIT, 0, 0]


def test_svc_attack_displacement_becomes_stepwise_kof_velocity_with_the_same_travel():
    # SVC opcode $FB moves the fighter by a signed X delta (negative is forward) before the
    # next frame: Guile's far D goes 16, 16, 16, 8 px forward. KOF 2003 moves through the step
    # velocity (8.8 px/frame, positive forward), so each moved frame step carries the velocity
    # that covers its delta over its duration, the next still step zeroes it, and the 1/256 px
    # left by an uneven duration carries into the next move so the travel stays exact.
    fighter, anim = _attack_animation()
    move = lambda dx: svc_extract.ScriptStep(  # noqa: E731
        step_index=0, cpu_addr=0, file_offset=0, is_frame=False, opcode=svc_extract.OP_VELOCITY, velocity_dx=dx)
    frames = [step for step in anim.steps if step.is_frame]
    frames[2].duration_frames = 3
    anim.steps = [anim.steps[0], anim.steps[1], frames[0], anim.steps[3], move(-16), frames[1],
                  move(-16), frames[2], frames[3], anim.steps[-1]]
    profile = STOCK_NORMALS.profiles[compiler.ACT_STAND_C_CLOSE]
    steps = svc.decode_script(compiler.compile_animation_to_step_script(
        anim, fighter, compiler.ACT_STAND_C_CLOSE, sound_map={}, stop_motion=True, attack=profile), 0)
    commands = [(step['command'], step['operands']) for step in steps]
    assert commands == [
        (compiler.CMD_VELOCITY_ZERO, b''),
        (compiler.CMD_VELOCITY_SET, compiler.struct_pack_velocity(16 * 256 // 2, 0)),
        (compiler.CMD_VELOCITY_SET, compiler.struct_pack_velocity(1366, 0)),
        (compiler.CMD_VELOCITY_ZERO, b''),
    ]
    travel = sum(int.from_bytes(step['operands'][:2], 'big', signed=True) * step['duration']
                 for step in steps if step['command'] == compiler.CMD_VELOCITY_SET)
    assert abs(travel - 32 * 256) < 256


def test_attack_boxes_are_refused_without_a_profile():
    fighter, anim = _attack_animation()
    with pytest.raises(ValueError, match='kind 13'):
        compiler.compile_animation_to_step_script(anim, fighter, compiler.ACT_STAND_C_CLOSE, sound_map={})


def test_round_tables_install_every_ground_normal_with_its_native_handler():
    fighter = _synthetic_fighter()
    state_blob, steps = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    matrix = compiler.build_universal_state_matrix()
    for state, (action, animation) in normals.NORMALS.items():
        spec = matrix[state]
        assert spec.status is compiler.MappingStatus.VERIFIED
        assert spec.actions == [action] and spec.svc_anim_ids == [animation]
        assert int.from_bytes(state_blob[4 * state:4 * state + 4], 'big') == compiler.H_STAND_NORMALS
        script = decode_action(steps, action)
        profile = STOCK_NORMALS.profiles[action]
        assert script[0]['flags'] == profile.first and script[0]['sound'] == profile.sound
        assert len(script) == len([step for step in fighter.animations[animation].steps if step.is_frame])
    # Close comes first in each pair: $024C92 adds one for the far state.
    assert [normals.NORMALS[state][0] for state in (0x040, 0x041, 0x046, 0x047)] == [0x070, 0x071, 0x082, 0x083]


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
def test_slot_rows_follow_the_match_install_layout():
    program = svc_extract.load_svc_rom(SVC_PROGRAM)
    for table in TRIO_TABLES:
        rows = normals.slot_rows(program, table, STOCK_NORMALS)
        assert len(rows) == match.ROWS_SIZE
        entries = {entry.name: rows[entry.offset:entry.offset + entry.size] for entry in match._action_entries(0x30)}
        damage = {row.index: row.kof_damage for row in normals.damage_table(program, table, STOCK_NORMALS)}
        assert set(damage) == {profile.index for profile in STOCK_NORMALS.profiles.values()}
        for number, (address, _) in enumerate(tables.TABLES):
            row = entries[f'fight action table {number}']
            for index in range(tables.ROW_SIZE):
                if index not in damage:
                    assert row[index] == 0
                elif address == normals.DAMAGE:
                    assert row[index] == damage[index]
                elif address == normals.ALT_DAMAGE:
                    assert row[index] == damage[index] + STOCK_NORMALS.damage_offsets[index]
                else:
                    assert row[index] == STOCK_NORMALS.properties[address][index]
        assert entries['small action table 0'] == STOCK_NORMALS.small_defence
        assert entries['small action table 1'] == STOCK_NORMALS.small_guard
        assert all(entries[f'small action table {number}'] == bytes(4) for number in range(2, len(tables.SMALL_TABLES)))
        close = normals.svc_close_thresholds(program, table)
        assert entries['pair matrix row'] == close * match.ID_COUNT
        for fighter in normals.ORIGINAL_IDS:
            assert entries[f'pair matrix entry for original fighter ${fighter:02X}'] == STOCK_NORMALS.thresholds[fighter]


@pytest.mark.skipif(not (SVC_PROGRAM.exists() and KOF_PROGRAM.exists()), reason='programs not found in private/')
def test_imported_rows_never_copy_a_stock_fighters_rows():
    """P3: no relocated row of an imported slot repeats a stock fighter's row, Ash's ($00) included."""
    kof = KOF_PROGRAM.read_bytes()
    program = svc_extract.load_svc_rom(SVC_PROGRAM)
    stock = normals.stock_normals(kof)
    for table in TRIO_TABLES:
        rows = normals.slot_rows(program, table, stock)
        for entry in match._action_entries(0x30)[:len(tables.TABLES)]:
            row = rows[entry.offset:entry.offset + entry.size]
            for fighter in normals.ORIGINAL_IDS:
                original = entry.source - 0x30 * tables.ROW_SIZE + fighter * tables.ROW_SIZE
                assert row != kof[original:original + tables.ROW_SIZE], (entry.name, fighter)


@pytest.mark.skipif(not (SVC_PROGRAM.exists() and KOF_PROGRAM.exists()), reason='programs not found in private/')
def test_svc_and_stock_normals_share_the_attack_index_layout():
    program = svc_extract.load_svc_rom(SVC_PROGRAM)
    stock = normals.stock_normals(KOF_PROGRAM.read_bytes())
    for action, animation in normals.NORMALS.values():
        assert normals.svc_attack_index(program, animation) == stock.profiles[action].index
    for table in TRIO_TABLES:
        for row in normals.damage_table(program, table, stock):
            low, high = row.kof_range
            assert low <= row.kof_mean_loss <= high
            assert abs(row.kof_mean_loss / normals.KOF_MAX_HP - row.svc_mean_loss / normals.SVC_MAX_HP) < 0.01


def test_aerial_normals_table_covers_all_twelve_states_and_seventy_two_actions():
    assert normals.AERIAL_NORMAL_STATES == tuple(range(0x04C, 0x058))
    all_actions = [action for spec in normals.AERIAL_NORMALS.values() for action in spec.actions]
    assert len(all_actions) == len(set(all_actions)) == 72


def test_hop_aerial_normal_uses_hop_hurtbox_kind_until_recovery():
    fighter, anim = _attack_animation()
    profile = compiler.AttackProfile(
        index=14, kind=0x21, first=b'\x00\x03\x00\x00', startup=b'\x00\x03\x00\x00',
        active=b'\x00\x23\x00\x00', recovery=b'\x00\x03\x20\x00', sound=0x7101,
        active_hurt_kind=compiler.BOX_KIND_HURT_HOP,
    )
    script = compiler.compile_animation_to_step_script(
        anim, fighter, 0x174, sound_map={}, stop_motion=False,
        box_kinds=compiler.SVC_AIR_NORMAL_HURT_KINDS, attack=profile,
    )
    steps = svc.decode_script(script, 0)
    # First/startup/active steps carry BOX_KIND_HURT_HOP ($07); recovery switches to BOX_KIND_HURT_AIR ($05).
    assert steps[0]['boxes'][1][0] == compiler.BOX_KIND_HURT_HOP
    assert steps[0]['boxes'][2][0] == compiler.BOX_KIND_HURT_HOP
    assert steps[1]['boxes'][0][0] == 0x21 and steps[1]['boxes'][0][1] == 14
    assert steps[3]['boxes'][1][0] == compiler.BOX_KIND_HURT_AIR
    assert steps[3]['boxes'][2][0] == compiler.BOX_KIND_HURT_AIR


def test_round_tables_install_every_aerial_normal_with_native_handler_and_arc_commands():
    fighter = _synthetic_fighter()
    state_blob, steps = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    matrix = compiler.build_universal_state_matrix()
    for state, spec_info in normals.AERIAL_NORMALS.items():
        spec = matrix[state]
        assert spec.status is compiler.MappingStatus.VERIFIED
        assert list(spec.actions) == list(spec_info.actions)
        assert list(spec.svc_anim_ids) == list(spec_info.svc_anims)
        assert int.from_bytes(state_blob[4 * state:4 * state + 4], 'big') == compiler.H_CROUCH_JUMP_NOR
        for action in spec_info.actions:
            script = decode_action(steps, action)
            profile = STOCK_NORMALS.profiles[action]
            assert script[0]['flags'] == profile.first
            assert script[0]['sound'] == profile.sound
            expected_cmd = compiler.CMD_JUMP_ARC if spec_info.direction == 0 else compiler.CMD_JUMP_ARC_X
            assert script[0]['command'] == expected_cmd
            assert script[-1]['control_a'] & svc.END_HOLD


@pytest.mark.skipif(not (SVC_PROGRAM.exists() and KOF_PROGRAM.exists()), reason='programs not found in private/')
def test_svc_and_stock_aerial_normals_share_indices_and_hop_hurt_kind():
    program = svc_extract.load_svc_rom(SVC_PROGRAM)
    stock = normals.stock_normals(KOF_PROGRAM.read_bytes())
    for state, spec_info in normals.AERIAL_NORMALS.items():
        rise_anim, fall_anim = spec_info.svc_anims
        assert normals.svc_attack_index(program, rise_anim) == normals.svc_attack_index(program, fall_anim)
        expected_index = normals.svc_attack_index(program, rise_anim)
        for action in spec_info.actions:
            profile = stock.profiles[action]
            assert profile.index == expected_index
            if action in spec_info.hop_actions:
                assert profile.active_hurt_kind == compiler.BOX_KIND_HURT_HOP
            else:
                assert profile.active_hurt_kind is None
    for table in TRIO_TABLES:
        rows = normals.damage_table(program, table, stock)
        assert len(rows) == 24
        assert {row.index for row in rows} == set(range(24))
