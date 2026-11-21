"""Guile's moveset on Ash's code (issue 05): which of Ash's actions each move redraws, and how."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import guile_moveset as M  # noqa: E402
import svc_solo_slice as S  # noqa: E402


def frames(spec):
    return sum(duration for _, duration in spec['records'])


def test_agreed_moves_redraw_ashs_actions():
    assert set(M.MOVESET) == ({0xA0, 0xA1, 0xA7, 0xA8, 0xA9, 0xAA, 0xAB, 0xAC, 0xB1, 0xB0, 0x5E}
                              | set(range(0x390, 0x3A1)))
    assert all(spec['timing'] == 'template' for spec in M.MOVESET.values())


def test_records_are_consecutive_svc_animation_records():
    for spec in M.MOVESET.values():
        for address, duration in spec['records']:
            if address is None:
                assert spec['records'] == M.BLANK
                continue
            assert 0x230000 <= address < 0x234000 and (address - 0x230000) % 6 == 0
            assert 1 <= duration <= 30


def test_measured_lengths_match_the_svc_captures():
    assert frames(M.MOVESET[M.SONIC_BOOM_A]) == 31          # ticket 03: Sonic Boom, 31 frames
    assert frames(M.MOVESET[M.SOMERSAULT_D]) + frames(M.MOVESET[M.SOMERSAULT_D_LAND]) == 65
    assert frames(M.MOVESET[M.STRIKE]) + frames(M.MOVESET[M.STRIKE_LAND]) == 177
    assert frames(M.MOVESET[M.SLASH]) == 177
    assert frames(M.MOVESET[M.HURRICANE]) == 111
    assert frames(M.MOVESET[M.BLOWBACK]) == 29             # SVC heavy hit-stun
    assert all(M.MOVESET[child]['end'] == M.END_RESTART for child in M.BULLET_FLIGHTS)
    assert all(M.MOVESET[child]['records'] == M.BLANK for child in M.SPARKS)


def test_moveset_is_part_of_guiles_slice_and_leaves_universal_actions_alone():
    for action, spec in M.MOVESET.items():
        assert S.GUILE['actions'][action] is spec
    assert S.GUILE['actions'][0x83]['name'] == 'guard cancel attack (CD)'
    assert 'timing' not in S.GUILE['actions'][0x70]


def test_specials_drop_ashs_cancels_and_normals_keep_theirs():
    """ADR 0003: no special-into-super cancel for Guile (not in his SVC data)."""
    for action in (M.SONIC_BOOM_A, M.SONIC_BOOM_C, M.SOMERSAULT_B, M.SOMERSAULT_B_LAND,
                   M.SOMERSAULT_D, M.SOMERSAULT_D_LAND, M.STRIKE, M.STRIKE_LAND, M.SLASH, M.HURRICANE):
        assert M.MOVESET[action]['cancels'] is False
    assert M.MOVESET[M.BLOWBACK]['cancels'] is True    # a KOF universal action, not an imported move
