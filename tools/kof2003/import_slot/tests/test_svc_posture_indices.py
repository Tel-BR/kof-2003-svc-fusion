"""Universal SVC animation indices for the installed postures (trio runtime diagnosis, ticket 02).

Holding down showed the crouching guard: states $004-$006 compiled SVC animations $20-$22,
the start, hold and end of SVC's light crouching guard. These tests pin the neutral indices
that SVC's shared fighter code requests, and keep unverified indices out of candidates.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import hit_reactions as hits  # noqa: E402
import kof_compiler as compiler  # noqa: E402
import round_fighter  # noqa: E402
import svc_extract  # noqa: E402
import svc_solo_slice as svc  # noqa: E402
import throw_victims  # noqa: E402
from pushbox_fixture import GROUND_REFERENCE  # noqa: E402

SVC_PROGRAM = ROOT / 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'
TRIO = {'guile': (19, 348), 'dhalsim': (20, 348), 'chunli': (18, 352)}

# 68000 encoding of `move.w #imm,$72(a4)`: opcode, immediate, displacement (ISA, not game data).
MOVE_W_IMM_TO_A4_72 = (0x397C, 0x0072)
# KOF action -> neutral SVC animation, as SVC's engine requests it.
NEUTRAL_POSTURE = {
    compiler.ACT_STAND_TO_CROUCH: 0x15,
    compiler.ACT_CROUCH_IDLE: 0x17,
    compiler.ACT_CROUCH_TO_STAND: 0x16,
    compiler.ACT_CROUCH_TURN: 0x19,
    compiler.ACT_STAND_TURN: 0x18,
}


def test_posture_states_use_the_neutral_svc_animations():
    matrix = compiler.build_universal_state_matrix()
    assert matrix[0x000].svc_anim_ids == [0x00, 0x18]
    assert matrix[0x004].svc_anim_ids == [0x15]
    assert matrix[0x005].svc_anim_ids == [0x17, 0x19]
    assert matrix[0x006].svc_anim_ids == [0x16]


def test_only_guard_states_use_svc_guard_animations():
    matrix = compiler.build_universal_state_matrix()
    for state in round_fighter.POSTURE_AND_TAG_STATES:
        borrowed = set(matrix[state].svc_anim_ids) & compiler.SVC_GUARD_ANIMATIONS
        assert bool(borrowed) == (state in compiler.GUARD_STATES), (
            f'state ${state:03X} uses SVC guard animations {sorted(borrowed)}')


def test_every_installed_state_cites_its_evidence():
    matrix = compiler.build_universal_state_matrix()
    for state in round_fighter.POSTURE_AND_TAG_STATES:
        assert matrix[state].installable, f'state ${state:03X} is installed unverified'
        assert matrix[state].evidence, f'state ${state:03X} is installed without evidence'


def test_tag_choreography_is_approved_not_passed_off_as_svc_verified():
    matrix = compiler.build_universal_state_matrix()
    for state in (0x000, 0x001, 0x002, 0x004, 0x005, 0x006):
        assert matrix[state].status is compiler.MappingStatus.VERIFIED
    for state in (0x038, 0x039, 0x0C1, 0x0C2):
        assert matrix[state].status is compiler.MappingStatus.OWNER_APPROVED


def test_round_tables_refuse_an_unverified_state(monkeypatch):
    # A future posture or tag state must not reach a candidate on a placeholder index.
    monkeypatch.setattr(round_fighter, 'POSTURE_AND_TAG_STATES',
                        round_fighter.POSTURE_AND_TAG_STATES + (0x061,))
    with pytest.raises(ValueError, match=r'\$061'):
        round_fighter.round_tables(None, intro_animation=348, ground=GROUND_REFERENCE)


def test_unverified_states_are_listed_apart_from_verified_ones():
    unverified = compiler.unverified_states()
    for state in (0x000, 0x001, 0x002, 0x004, 0x005, 0x006, *range(0x008, 0x023),
                  *compiler.GUARD_STATES, *range(0x040, 0x04C), *range(0x04C, 0x058)):
        assert state not in unverified
    for state in (0x030, 0x061):
        assert state in unverified


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
def test_verified_indices_are_the_ones_svc_engine_requests():
    """Each verified index matches the SVC engine instruction or KO sequence table that requests it."""
    rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    opcode, displacement = MOVE_W_IMM_TO_A4_72
    for anim, address in {**compiler.SVC_ENGINE_ANIMATION_SITES, **compiler.SVC_ENGINE_GUARD_SITES}.items():
        words = [int.from_bytes(rom[address + i:address + i + 2], 'big') for i in (0, 2, 4)]
        assert words == [opcode, anim, displacement], (
            f'SVC engine site ${address:06X} does not request animation ${anim:02X}')
    # Verify the shared 5-word SVC KO animation table and the five +$C2(a4) -> +$72(a4) sites.
    for anim, (address, offset) in compiler.SVC_ENGINE_KO_SITES.items():
        table_word = int.from_bytes(rom[compiler.SVC_KO_ANIMATION_TABLE + offset:
                                        compiler.SVC_KO_ANIMATION_TABLE + offset + 2], 'big')
        assert table_word == anim, f'SVC KO table +${offset:X} is ${table_word:03X}, expected ${anim:03X}'
        if offset == 0:
            # move.w (a0),$72(a4) = 0x3950 0x0072
            words = [int.from_bytes(rom[address + i:address + i + 2], 'big') for i in (0, 2)]
            assert words == [0x3950, displacement], f'SVC KO site ${address:06X} unexpected encoding'
        else:
            # move.w d16(a0),$72(a4) = 0x3968 <offset> 0x0072
            words = [int.from_bytes(rom[address + i:address + i + 2], 'big') for i in (0, 2, 4)]
            assert words == [0x3968, offset, displacement], f'SVC KO site ${address:06X} unexpected encoding'
    engine = (set(compiler.SVC_ENGINE_ANIMATION_SITES) | set(compiler.SVC_ENGINE_KO_SITES)
              | set(compiler.SVC_ENGINE_GUARD_SITES) | {0x00, compiler.SVC_GUARD_KO_ANIMATION})
    for table, entry, sites, first_anim in compiler.SVC_GROUND_MOTION_TABLES:
        # move.l #table,$C2(a4), then one move.w request from each table word.
        assert [svc.word(rom, entry), svc.long(rom, entry + 2), svc.word(rom, entry + 6)] == [0x297C, table, 0xC2]
        for index, address in enumerate(sites):
            offset = 2 * index
            anim = svc.word(rom, table + offset)
            assert anim == first_anim + index
            expected = [0x3950, displacement] if index == 0 else [0x3968, offset, displacement]
            assert [svc.word(rom, address + 2 * i) for i in range(len(expected))] == expected
            engine.add(anim)
    for table, load_sites, expected_anims in compiler.SVC_AIR_NORMAL_TABLES:
        for site in load_sites:
            # lea table.l,a0 = 0x41F9 <long table>
            assert svc.word(rom, site) == 0x41F9 and svc.long(rom, site + 2) == table
        for index, (anim, site) in enumerate(zip(expected_anims, compiler.SVC_AIR_NORMAL_SITES)):
            offset = 2 * index
            assert svc.word(rom, table + offset) == anim
            expected = [0x3950, displacement] if index == 0 else [0x3968, offset, displacement]
            assert [svc.word(rom, site + 2 * i) for i in range(len(expected))] == expected
            engine.add(anim)
    # Verify the shared SVC reaction animation table ($0AF4C0) and its ground/air request sites.
    rx_table = hits.SVC_REACTION_ANIM_TABLE
    assert svc.word(rom, hits.SVC_REACTION_TABLE_LOAD) == 0x41F9
    assert svc.long(rom, hits.SVC_REACTION_TABLE_LOAD + 2) == rx_table
    assert [svc.word(rom, hits.SVC_GROUND_HIT_SITE + 2 * i) for i in range(2)] == [0x3950, displacement]
    for rx, anim in hits.SVC_GROUND_RX_ANIMS.items():
        off = svc.word(rom, rx_table + 2 * rx)
        assert svc.word(rom, rx_table + off) == anim
        engine.add(anim)
    for index, site in enumerate(hits.SVC_AIR_HIT_SITES):
        offset = 2 * index
        expected = [0x3950, displacement] if index == 0 else [0x3968, offset, displacement]
        assert [svc.word(rom, site + 2 * i) for i in range(len(expected))] == expected
    for rx, seq in hits.SVC_AIR_RX_ANIMS.items():
        off = svc.word(rom, rx_table + 2 * rx)
        assert tuple(svc.word(rom, rx_table + off + 2 * i) for i in range(3)) == seq
        engine.update(seq)
    # Verify knockdown & wake-up request sites ($02D556, sweep $02C85E.., CD $02C56E.. / $02C396..) and $0AF4C0 rows.
    assert [svc.word(rom, compiler.SVC_WAKEUP_SITE + 2 * i) for i in range(3)] == [0x3968, 0x0A, displacement]
    for site_group in (compiler.SVC_KNOCKDOWN_ALT_SITES, compiler.SVC_SWEEP_SITES,
                       compiler.SVC_CD_BLOWBACK_SITES, compiler.SVC_CD_BACK_SITES):
        for index, site in enumerate(site_group):
            offset = 2 * index
            expected = [0x3950, displacement] if index == 0 else [0x3968, offset, displacement]
            assert [svc.word(rom, site + 2 * i) for i in range(len(expected))] == expected
    for spec in hits.KNOCKDOWN_SPECS:
        off = svc.word(rom, rx_table + 2 * spec.svc_rx)
        wakeup_anim = 0x48 if spec.next_state == 0x0D7 else 0x49
        expected_seq = (*spec.svc_air_anims, *(a for b in spec.svc_bounce_anims for a in b),
                        *spec.svc_settle_anims, wakeup_anim)
        assert tuple(svc.word(rom, rx_table + off + 2 * i) for i in range(len(expected_seq))) == expected_seq
        engine.update(expected_seq)
    # Throw victims (ticket 13): victim steps draw the installed reactions; the throw-only steps
    # take SVC universal victim poses, requested by the thrower rather than an engine site, so each
    # must be a single-frame hold every trio donor has. The escaping victim $04C is requested by
    # the shared escape handler $026CE6.
    donors = [svc_extract.extract_fighter(rom, table) for table, _ in TRIO.values()]
    for pose in set(throw_victims.THROW_ONLY_POSES.values()):
        for donor in donors:
            animation = donor.animations[pose]
            assert animation.is_hold and sum(1 for st in animation.steps if st.is_frame) == 1, \
                f'{donor.name} victim pose ${pose:03X} is not a single-frame hold'
        engine.add(pose)
    engine.add(throw_victims.SVC_ESCAPE_ANIMATION)
    # Round win and time-over loss (Basic Combat 02): $01B012 loads $150 or $152 into d0, $01B04E
    # requests d0 and $01B0C2 steps every pose to its hold; $158 is requested by immediate.
    assert [svc.word(rom, compiler.SVC_WIN_SELECT_SITE + i) for i in (0, 2, 0x0E, 0x10)] == [0x303C, 0x150, 0x303C, 0x152]
    assert [svc.word(rom, compiler.SVC_WIN_REQUEST_SITE + 2 * i) for i in range(2)] == [0x3940, displacement]
    assert [svc.word(rom, compiler.SVC_WIN_HOLD_SITE + 2 * i) for i in range(2)] == [0x526C, displacement]
    engine.update(anim for pair in (*compiler.SVC_WIN_POSES, compiler.SVC_TIME_OVER_LOSS) for anim in pair)
    for state, spec in compiler.build_universal_state_matrix().items():
        if spec.status is compiler.MappingStatus.VERIFIED:
            assert set(spec.svc_anim_ids) <= engine, f'${state:03X}'
    assert set(compiler.SVC_ENGINE_ANIMATION_SITES).isdisjoint(compiler.SVC_GUARD_ANIMATIONS)


def compiled_poses(steps_blob, action):
    offset = 2 * svc.word(steps_blob, 2 * action)
    return [step['layers'][0][0] & 0x3FF for step in svc.decode_script(steps_blob, offset)]


@pytest.mark.skipif(not SVC_PROGRAM.exists(), reason='SVC decrypted binary not found in private/')
@pytest.mark.parametrize('name', TRIO)
def test_trio_holds_down_into_neutral_crouch(name):
    table, intro = TRIO[name]
    rom = svc_extract.load_svc_rom(SVC_PROGRAM)
    fighter = svc_extract.extract_fighter(rom, table)
    _, steps_blob = round_fighter.round_tables(fighter, intro_animation=intro, ground=GROUND_REFERENCE)

    def donor(anim):
        steps = fighter.animations[anim].steps
        return [fighter.records[step.record_index].pose_num for step in steps if step.is_frame]

    for action, anim in NEUTRAL_POSTURE.items():
        assert compiled_poses(steps_blob, action) == donor(anim), f'{name} ${action:03X} vs SVC ${anim:02X}'
    crouch = [compiled_poses(steps_blob, action) for action in (
        compiler.ACT_STAND_TO_CROUCH, compiler.ACT_CROUCH_IDLE, compiler.ACT_CROUCH_TO_STAND)]
    assert crouch != [donor(0x20), donor(0x21), donor(0x22)], f'{name} crouches into the guard'
