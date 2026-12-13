"""Kikoken's burst: an animation of another SVC table, copied onto Chun-Li (specials ticket 03, plan v2 step 5)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import borrowed_animation  # noqa: E402
import special_moves  # noqa: E402
import special_scripts as ss  # noqa: E402
import svc_extract  # noqa: E402
import svc_solo_slice as svc  # noqa: E402
from test_special_moves import BASE, SVC_PROGRAM, STOCK_PROGRAM, scripts_of  # noqa: E402

DONOR = ROOT / 'private/work/decryption-mame/results'
PAIR_3 = tuple(DONOR / f'svc-port/269-c{number}r.c{number}' for number in (7, 8))
BURST_TABLE, BURST_ANIMATION = 0x25, 0x0A2
FIRST_TILE, FIRST_FRAME = 0x91000, 700


@pytest.fixture(scope='module')
def program():
    if not (SVC_PROGRAM.exists() and STOCK_PROGRAM.exists() and all(path.exists() for path in PAIR_3)):
        pytest.skip('requires the private SVC and KOF 2003 programs and SVC graphics')
    return svc_extract.load_svc_rom(SVC_PROGRAM)


@pytest.fixture(scope='module')
def burst(program):
    return borrowed_animation.load(program, BURST_TABLE, BURST_ANIMATION)


def test_the_burst_is_eleven_single_layer_frames_of_299_tiles_in_the_fighters_effect_palette(program, burst):
    assert [index for index, _ in burst.records] == list(range(1124, 1135))
    assert len(burst.frames) == 11 and burst.tile_count == 299
    assert {frame[0] for frame in burst.frames} == {0x18}
    assert burst.tiles[0] == 0x6641C and burst.tiles[-1] == 0x66933


def test_the_tiles_are_packed_and_copied_from_both_chips_of_the_donor_pair(burst):
    odd, even = borrowed_animation.tile_chips(burst, {3: PAIR_3})
    assert len(odd) == len(even) == 299 * 64
    chips = [path.read_bytes() for path in PAIR_3]
    local = burst.tiles[1] - 3 * svc.SVC_PAIR_TILES
    assert odd[64:128] == chips[0][local * 64:(local + 1) * 64]
    assert even[64:128] == chips[1][local * 64:(local + 1) * 64]
    with pytest.raises(ValueError, match='pair 3'):
        borrowed_animation.tile_chips(burst, {})


def test_every_frame_draws_only_the_packed_run_and_the_whole_run_is_drawn(burst):
    tiles = set()
    for record in borrowed_animation.frame_records(burst, FIRST_TILE):
        tiles |= set(svc.frame_tiles(bytes(record) + bytes(8), 0))
    assert tiles == set(range(FIRST_TILE, FIRST_TILE + 299))


def test_the_view_compiles_the_animation_onto_the_appended_frames(program, burst):
    import chunli_round
    fighter = svc_extract.extract_fighter(program, chunli_round.SVC_TABLE)
    view = borrowed_animation.fighter_view(fighter, burst, BURST_ANIMATION, FIRST_FRAME)
    stock = special_moves.stock_specials(STOCK_PROGRAM.read_bytes())
    steps = special_moves._decoded(special_moves._vanish_action(view, BURST_ANIMATION, stock, action=0x1FF))
    assert [step['layers'][0][0] for step in steps] == list(range(FIRST_FRAME, FIRST_FRAME + 11))
    assert sum(step['duration'] for step in steps) == 15


def compile_kikoken(program, borrowed):
    import chunli_round
    fighter = svc_extract.extract_fighter(program, chunli_round.SVC_TABLE)
    stock = special_moves.stock_specials(STOCK_PROGRAM.read_bytes())
    rows = tuple(special for special in chunli_round.SPECIALS if special.name == 'kikoken')
    words = {row: 0xE100 + index for index, row in enumerate((2435, 2464))}
    result = special_moves.compile_specials(
        fighter, program, rows, stock, base=BASE, table=chunli_round.SVC_TABLE,
        free_actions=special_moves.FREE_ACTIONS, sound_words=words, borrowed=borrowed)
    return rows[0], result


def test_only_the_strong_kikoken_bursts_on_contact(program, burst):
    import chunli_round
    fighter = svc_extract.extract_fighter(program, chunli_round.SVC_TABLE)
    view = borrowed_animation.fighter_view(fighter, burst, BURST_ANIMATION, FIRST_FRAME)
    kikoken, result = compile_kikoken(program, {(BURST_TABLE, BURST_ANIMATION): view})
    weak, strong = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, 4)[1::2]
    assert [command.end_state for command in weak] == [0xFFFF]            # deleted on contact, no burst
    burst_action, end = strong
    assert special_moves._decoded(result.actions[burst_action.params[ss.ACTION][0]])[0]['layers'][0][0] == FIRST_FRAME
    assert end.end_state == 0xFFFF


def test_without_the_donor_frames_the_projectile_is_deleted_at_once(program):
    _, result = compile_kikoken(program, None)
    ends = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, 4)[1::2]
    assert [[command.end_state for command in script] for script in ends] == [[0xFFFF], [0xFFFF]]
