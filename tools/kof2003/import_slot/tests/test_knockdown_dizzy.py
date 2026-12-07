"""Knockdown, wake-up, safe-fall ($0D5) and dizzy ($0D8/$0D9) tests (Basic Combat 08)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import hit_reactions as hits  # noqa: E402
import kof_compiler as compiler  # noqa: E402
import prepare_route_f  # noqa: E402
import round_fighter  # noqa: E402
import stage_guard  # noqa: E402
import svc_extract  # noqa: E402
import svc_solo_slice as svc  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE  # noqa: E402
from test_round_fighter import _synthetic_fighter, decode_action  # noqa: E402

PRIVATE = ROOT / 'private/work/decryption-mame/results'
SVC_PROGRAM = PRIVATE / 'svc-program-mame/maincpu.bin'
KOF_PROGRAM = PRIVATE / 'kof2003-port/271-pd.bin'
TRIO_TABLES = (19, 20, 18)


def test_knockdown_wakeup_safefall_and_dizzy_states_are_verified_and_installed():
    fighter = _synthetic_fighter()
    state_blob, _ = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    matrix = compiler.build_universal_state_matrix()

    expected_states = (
        0x0D5, 0x0D6, 0x0D7, 0x0D8, 0x0D9,
        *range(0x0F6, 0x122), *range(0x126, 0x12D),
    )
    for state in expected_states:
        assert state in round_fighter.POSTURE_AND_TAG_STATES, f'${state:03X} missing'
        spec = matrix[state]
        assert spec.status is compiler.MappingStatus.VERIFIED, f'${state:03X} not VERIFIED'
        assert spec.evidence, f'${state:03X} missing evidence'
        installed = int.from_bytes(state_blob[4 * state:4 * state + 4], 'big')
        assert installed == spec.canonical_handler
        assert installed != stage_guard.FALLBACK_HANDLER

    assert matrix[0x0D5].canonical_handler == compiler.H_SAFE_FALL_ROLL == 0x03DB30
    assert matrix[0x0D6].canonical_handler == compiler.H_WAKEUP_FACEDOWN == 0x03DB52
    assert matrix[0x0D7].canonical_handler == compiler.H_WAKEUP_FACEUP == 0x03DB80
    assert matrix[0x0D8].canonical_handler == compiler.H_STUN_LAUNCH == 0x03DBAE
    assert matrix[0x0D9].canonical_handler == compiler.H_STUN_LOOP == 0x03DBC6


def test_wakeup_safefall_and_dizzy_actions_compile_with_kof_contracts():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(
        fighter, intro_animation=348, ground=GROUND_REFERENCE, safe_fall_voice=0xE017,
    )

    # Wake-up face-up ($059) and face-down ($05A): boxless, invulnerable, velocity-zero, END_HOLD, silent.
    for action in (compiler.ACT_WAKEUP_1, compiler.ACT_WAKEUP_2):
        steps = decode_action(steps_blob, action)
        assert steps[0]['command'] == compiler.CMD_VELOCITY_ZERO
        assert all(step['mask'] == 0 and not step['boxes'] for step in steps)
        assert all(step['flags'] == bytes((0x00, 0x03, 0x00, 0x0F)) for step in steps)
        assert all(step['sound'] is None for step in steps)
        assert steps[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD) == svc.END_HOLD

    # Safe fall ($056): boxless, invulnerable, backward slide CMD_LAUNCH_ARC, END_HOLD, Route F voice on step 0.
    sf_steps = decode_action(steps_blob, compiler.ACT_TECH_ROLL)
    assert sf_steps[0]['command'] == compiler.CMD_LAUNCH_ARC
    assert sf_steps[0]['sound'] == 0xE017
    assert all(step['mask'] == 0 and not step['boxes'] for step in sf_steps)
    assert all(step['flags'] == bytes((0x00, 0x03, 0x00, 0x0F)) for step in sf_steps)
    assert sf_steps[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD) == svc.END_HOLD

    # Standing dizzy loop ($058): velocity-zero, vulnerable flags, looping END_RESTART, stock $C08B sound on step 0.
    dz_steps = decode_action(steps_blob, compiler.ACT_DIZZY_LOOP)
    assert dz_steps[0]['command'] == compiler.CMD_VELOCITY_ZERO
    assert dz_steps[0]['sound'] == hits.STOCK_DIZZY_SOUND == 0xC08B
    assert all(step['flags'] == bytes((0x00, 0x03, 0x00, 0x00)) for step in dz_steps)
    assert dz_steps[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD) == svc.END_RESTART


def test_safe_fall_voices_in_route_f_manifest_and_declaration():
    assert prepare_route_f.trio_safe_fall_voice(0x30) is None
    assert prepare_route_f.trio_safe_fall_voice(0x31) == 0xE017
    assert prepare_route_f.trio_safe_fall_voice(0x32) == 0xE018

    for slot in (0x31, 0x32):
        sf_word = prepare_route_f.trio_safe_fall_voice(slot)
        blob, _ = round_fighter.sound_declaration(
            0x56000, intro=prepare_route_f.trio_intro_word(slot),
            ko=prepare_route_f.trio_ko_word(slot),
            attack_voices=prepare_route_f.trio_attack_voices(slot),
            hit_voices=prepare_route_f.trio_hit_voices(slot),
            safe_fall_voice=sf_word, voice=True,
        )
        words = {int.from_bytes(blob[i:i + 2], 'big') for i in range(0, len(blob) - 2, 2)}
        assert sf_word in words


@pytest.mark.skipif(not (SVC_PROGRAM.exists() and KOF_PROGRAM.exists()), reason='programs not found in private/')
def test_stock_knockdowns_and_trio_compiled_actions_match_real_roms():
    kof = KOF_PROGRAM.read_bytes()
    svc_rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    stock_hits = hits.stock_hit_reactions(kof)

    # Stock KOF 2003 unanimous sweep ($120), hard knockdown ($0FE), CD ($116), standard ($0FA), dizzy ($058).
    assert stock_hits.knockdowns[0x120].settle_duration == 9
    assert stock_hits.knockdowns[0x0FA].settle_duration == 9
    assert stock_hits.knockdowns[0x0FB].settle_duration == 13
    assert stock_hits.knockdowns[0x0FE].air_flags == bytes((0x00, 0x03, 0x00, 0x08))
    assert stock_hits.knockdowns[0x116].settle_duration == 9
    assert stock_hits.dizzy.sound == 0xC08B

    ground = compiler.stock_ground_reference(kof)
    for table in TRIO_TABLES:
        fighter = svc_extract.extract_fighter(svc_rom, table)
        _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=ground)
        # Sweep $120: 21f air ($210), bounce with CMD_BOUNCE_DUST ($211), 9f ground ($212).
        sweep_air = decode_action(steps_blob, 0x210)
        sweep_bounce = decode_action(steps_blob, 0x211)
        sweep_settle = decode_action(steps_blob, 0x212)
        assert sum(s['duration'] for s in sweep_air) == 21
        assert sweep_air[0]['command'] == compiler.CMD_JUMP_ARC_X
        assert sweep_bounce[0]['command'] == compiler.CMD_BOUNCE_DUST
        assert sum(s['duration'] for s in sweep_settle) == 9
        assert sweep_settle[0]['command'] == compiler.CMD_VELOCITY_ZERO

        # Hard knockdown $0FE ($1AA): jugglable flags + hurt kinds ($05/$0C).
        fe_air = decode_action(steps_blob, 0x1AA)
        assert fe_air[0]['flags'] == bytes((0x00, 0x03, 0x00, 0x08))
        fe_kinds = {box[0] for s in fe_air for box in s['boxes'].values()}
        assert fe_kinds == {compiler.BOX_KIND_HURT_AIR, compiler.BOX_KIND_HURT_JUGGLE}

        # Dizzy $058 keeps SVC standing hurtboxes ($01/$02) and stock $C08B sound.
        dz = decode_action(steps_blob, compiler.ACT_DIZZY_LOOP)
        dz_kinds = {box[0] for s in dz for box in s['boxes'].values()}
        assert dz_kinds == {compiler.BOX_KIND_HURT_HIGH, compiler.BOX_KIND_HURT_LOW}
        assert dz[0]['sound'] == 0xC08B

        # Hard knockdown $0F7 (R.E.D. Kick): 2-step no-bounce ($198 -> $199, shared with $0DB KO lie face-down).
        rk_air = decode_action(steps_blob, 0x198)
        rk_settle = decode_action(steps_blob, 0x199)
        assert rk_air[0]['command'] == compiler.CMD_VELOCITY_ZERO
        assert rk_air[4]['command'] == compiler.CMD_JUMP_ARC_X
        assert sum(s['duration'] for s in rk_settle) == 21
        assert rk_settle[0]['command'] == compiler.CMD_VELOCITY_ZERO

        # Hard knockdown $11C (Kyo air Down+C): 3-step ($205 -> $206 -> $207, shared with $0DA KO fall).
        ac_air = decode_action(steps_blob, 0x205)
        ac_bounce = decode_action(steps_blob, 0x206)
        ac_settle = decode_action(steps_blob, 0x207)
        assert ac_air[0]['command'] == compiler.CMD_VELOCITY_SET
        assert ac_bounce[0]['command'] == compiler.CMD_BOUNCE_LAUNCH
        assert sum(s['duration'] for s in ac_settle) == 17
        assert ac_settle[0]['command'] == compiler.CMD_VELOCITY_ZERO

        # No vertical flip bit ($2000) leaks into any knockdown/wake-up/safe-fall/dizzy layer.
        for act in (0x056, 0x058, 0x059, 0x05A, 0x198, 0x199, 0x19E, 0x1A1, 0x1AA, 0x1F2, 0x1F5, 0x205, 0x206, 0x207, 0x210, 0x213):
            decoded = decode_action(steps_blob, act)
            assert all(not (layer[0] & 0x2000) for step in decoded for layer in step['layers'])
