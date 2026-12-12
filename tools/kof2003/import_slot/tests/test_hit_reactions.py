"""Hit reactions (Basic Combat 07): standing, crouching and air hit reactions, defence rows and Route F voices."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import hit_reactions as hits  # noqa: E402
import kof_compiler as compiler  # noqa: E402
import match_install as match  # noqa: E402
import normal_attacks as normals  # noqa: E402
import prepare_route_f  # noqa: E402
import relocate_action_tables as tables  # noqa: E402
import round_fighter  # noqa: E402
import stage_guard  # noqa: E402
import svc_extract  # noqa: E402
import svc_solo_slice as svc  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE, STOCK_NORMALS  # noqa: E402
from test_round_fighter import _synthetic_fighter, decode_action  # noqa: E402

PRIVATE = ROOT / 'private/work/decryption-mame/results'
SVC_PROGRAM = PRIVATE / 'svc-program-mame/maincpu.bin'
KOF_PROGRAM = PRIVATE / 'kof2003-port/271-pd.bin'
TRIO_TABLES = (19, 20, 18)


def test_hit_reaction_states_are_verified_and_installed_in_round_tables():
    fighter = _synthetic_fighter()
    state_blob, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    matrix = compiler.build_universal_state_matrix()

    for state in hits.ALL_HIT_REACTION_STATES:
        assert state in round_fighter.POSTURE_AND_TAG_STATES
        spec = matrix[state]
        assert spec.status is compiler.MappingStatus.VERIFIED
        assert spec.evidence
        installed_handler = int.from_bytes(state_blob[4 * state:4 * state + 4], 'big')
        assert installed_handler == spec.canonical_handler
        assert installed_handler != stage_guard.FALLBACK_HANDLER

    # $0F0 (standing hit by air normal) and $0FE (hard knockdown, Basic Combat 08) are both installed.
    assert 0x0F0 in hits.GROUND_HIT_STATES
    assert 0x0FE in hits.KNOCKDOWN_STATES
    assert int.from_bytes(state_blob[4 * 0x0FE:4 * 0x0FE + 4], 'big') == hits.reaction_handler(0x0FE)


def test_ground_hit_reactions_match_kof_hitstun_pushback_and_flags():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    ref = GROUND_REFERENCE.hit_reactions

    for spec in hits.GROUND_HIT_SPECS:
        decoded = decode_action(steps_blob, spec.action)
        profile = ref.ground[spec.action]
        assert sum(step['duration'] for step in decoded) == profile.duration, f'${spec.action:03X}'
        assert decoded[0]['command'] == compiler.CMD_LAUNCH_ARC
        # The light-hit push is deliberately scaled (owner, specials ticket 02); heavy/launcher unchanged.
        assert decoded[0]['operands'] == hits.scaled_light_pushback(profile.pushback_operands)
        assert all(step['flags'] == profile.flags for step in decoded)
        assert decoded[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD) == svc.END_RESTART


def test_air_hit_reactions_compile_launch_flip_and_boxless_landing():
    fighter = _synthetic_fighter()
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=GROUND_REFERENCE)
    ref = GROUND_REFERENCE.hit_reactions

    for spec in hits.AIR_HIT_SPECS:
        air_steps = decode_action(steps_blob, spec.air_action)
        land_steps = decode_action(steps_blob, spec.land_action)
        profile = ref.air[spec.air_action]
        assert air_steps[0]['command'] == compiler.CMD_LAUNCH_ARC
        assert air_steps[0]['operands'] == profile.launch_operands
        assert air_steps[0]['flags'] == (profile.jugglable_flags if spec.jugglable else profile.invuln_flags)
        assert air_steps[-1]['flags'] == profile.invuln_flags
        assert air_steps[-1]['control_a'] & (svc.END_RESTART | svc.END_HOLD) == svc.END_RESTART
        # Landing: 3f velocity-zero with zero hurtboxes.
        assert sum(step['duration'] for step in land_steps) == profile.land_duration
        assert land_steps[0]['command'] == compiler.CMD_VELOCITY_ZERO
        assert all(step['mask'] == 0 and not step['boxes'] for step in land_steps)


def test_hit_voices_are_declared_in_route_f_manifest_and_universal_voice_slots():
    for slot in (0x30, 0x31, 0x32):
        light, heavy, hard = prepare_route_f.trio_hit_voices(slot)
        assert len({light, heavy, hard}) == 3
        assert all(0xE001 <= word <= 0xEFFE for word in (light, heavy, hard))
        blob, meta = round_fighter.sound_declaration(
            0x56000, intro=prepare_route_f.trio_intro_word(slot),
            ko=prepare_route_f.trio_ko_word(slot),
            attack_voices=prepare_route_f.trio_attack_voices(slot),
            hit_voices=(light, heavy, hard), voice=True,
        )
        words = {int.from_bytes(blob[i:i + 2], 'big') for i in range(0, len(blob) - 2, 2)}
        assert {light, heavy, hard} <= words
        voices = meta['universal_voices']
        assert voices[str(match.VOICE_SLOT_HIT_LIGHT)] == light
        assert voices[str(match.VOICE_SLOT_HIT_HEAVY)] == heavy
        assert voices[str(match.VOICE_SLOT_HIT_HARD)] == hard


@pytest.mark.skipif(not (SVC_PROGRAM.exists() and KOF_PROGRAM.exists()), reason='programs not found in private/')
def test_stock_hit_reactions_and_uniform_defence_rows_match_real_roms():
    kof = KOF_PROGRAM.read_bytes()
    svc_rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    stock_hits = hits.stock_hit_reactions(kof)
    stock_norm = normals.stock_normals(kof)

    assert stock_hits.ground[0x180].duration == 11
    assert stock_hits.ground[0x182].duration == 19
    assert stock_hits.ground[0x184].duration == 23
    assert stock_hits.ground[0x194].duration == 33
    assert stock_hits.ground[0x18C].duration == 11
    assert stock_hits.ground[0x18E].duration == 19
    assert stock_hits.ground[0x190].duration == 11
    assert stock_hits.air[0x216].land_duration == 3
    assert stock_norm.small_defence == bytes((0x11, 0x27, 0x01, 0x23))
    assert stock_norm.small_guard == bytes((0x0C, 0x01, 0x10, 0x05))

    ground = compiler.stock_ground_reference(kof)
    for table in TRIO_TABLES:
        fighter = svc_extract.extract_fighter(svc_rom, table)
        state_blob, steps_blob = round_fighter.round_tables(fighter, intro_animation=348, ground=ground)
        for spec in hits.GROUND_HIT_SPECS:
            decoded = decode_action(steps_blob, spec.action)
            assert sum(step['duration'] for step in decoded) == stock_hits.ground[spec.action].duration
            # Crouching hit reactions keep only head box ($01); standing keep $01/$02.
            kinds = {box[0] for step in decoded for box in step['boxes'].values()}
            if spec.next_state == 0x005:
                assert kinds == {compiler.BOX_KIND_HURT_HIGH}
            else:
                assert kinds <= {compiler.BOX_KIND_HURT_HIGH, compiler.BOX_KIND_HURT_LOW} and kinds
        for spec in hits.AIR_HIT_SPECS:
            air_steps = decode_action(steps_blob, spec.air_action)
            first_kinds = {box[0] for box in air_steps[0]['boxes'].values()}
            expected_first = compiler.BOX_KIND_HURT_AIR if spec.jugglable else 0x0E
            assert first_kinds == {expected_first}
            # Final flip steps carry non-jugglable air-fall kind $0E and zero v-flip bit ($2000).
            assert all(not (layer[0] & 0x2000) for step in air_steps for layer in step['layers'])
            land_steps = decode_action(steps_blob, spec.land_action)
            assert sum(step['duration'] for step in land_steps) == 3
            assert all(step['mask'] == 0 for step in land_steps)

        rows = normals.slot_rows(svc_rom, table, stock_norm)
        entries = {entry.name: rows[entry.offset:entry.offset + entry.size] for entry in match._action_entries(0x30)}
        assert entries['small action table 0'] == bytes((0x11, 0x27, 0x01, 0x23))
        assert entries['small action table 1'] == bytes((0x0C, 0x01, 0x10, 0x05))
        for idx in range(2, len(tables.SMALL_TABLES)):
            assert entries[f'small action table {idx}'] == bytes(4)
