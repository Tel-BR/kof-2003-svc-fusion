"""Generic command records for imported specials (specials ticket 02, spec "Delivery speed" 1).

The base builds a KOF 2003 command record from a motion name, buttons and a state, reading every stock
value from the supplied program (ADR 0005). Against the stock program the strongest check is that the
generic builder reproduces the stock records themselves: every single-button special, ground or air, and
the stock command attacks of the directions it knows.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import special_moves  # noqa: E402
import special_records as sr  # noqa: E402

STOCK_PROGRAM = ROOT / 'private/work/decryption-mame/results/kof2003-port/271-pd.bin'
KYO = 0x1E


def synthetic_program(patterns):
    """A program image holding only a pattern table: each pattern is (head, [(window, value), ...]),
    values listed last input first, the way the stock table stores them."""
    table = bytearray(2 * len(patterns))
    for number, (head, steps) in enumerate(patterns):
        table[2 * number:2 * number + 2] = len(table).to_bytes(2, 'big')
        table.append(head)
        for window, value in steps:
            table += bytes([window, 0x0F, value])
        table.append(0)
    program = bytearray(sr.PATTERN_TABLE + len(table))
    program[sr.PATTERN_TABLE:] = table
    return bytes(program)


def test_a_motion_is_found_by_the_shape_of_its_decoded_steps_not_by_a_fixed_number():
    # Pattern 0 is a quarter circle forward, pattern 1 a quarter circle back, listed last input first.
    program = synthetic_program([(3, [(8, 0x08), (11, 0x0A), (11, 0x02)]),
                                 (3, [(8, 0x04), (11, 0x06), (11, 0x02)])])
    assert sr.find_pattern(program, 'quarter-circle-forward') == 0
    assert sr.find_pattern(program, 'quarter-circle-back') == 1


def test_a_motion_the_program_does_not_have_is_refused():
    program = synthetic_program([(3, [(8, 0x08), (11, 0x0A), (11, 0x02)])])
    with pytest.raises(ValueError, match='half-circle-back'):
        sr.find_pattern(program, 'half-circle-back')


def test_an_unknown_motion_name_is_refused():
    with pytest.raises(ValueError, match='unknown motion'):
        sr.find_pattern(synthetic_program([(3, [(8, 0x08)])]), 'spin-the-stick')


def test_buttons_become_the_stock_button_mask():
    assert sr.button_mask('a') == 0x10 and sr.button_mask('d') == 0x80
    assert sr.button_mask('ac') == 0x50 and sr.button_mask('bd') == 0xA0
    with pytest.raises(ValueError):
        sr.button_mask('e')


@pytest.fixture(scope='module')
def stock():
    if not STOCK_PROGRAM.exists():
        pytest.skip('requires the private KOF 2003 program')
    program = STOCK_PROGRAM.read_bytes()
    return program, sr.stock_forms(program)


def test_every_motion_dhalsim_needs_is_found_in_the_supplied_program(stock):
    program, _ = stock
    found = {name: sr.find_pattern(program, name) for name in sr.PATTERN_MOTIONS}
    # The measurement record (VERIFIED STATIC, ticket 02): the step table at $0790AE.
    assert found['quarter-circle-forward'] == 0x03 and found['quarter-circle-back'] == 0x04
    assert found['forward-down-down-forward'] == 0x05 and found['back-down-down-back'] == 0x06
    assert found['half-circle-forward'] == 0x09 and found['half-circle-back'] == 0x0A


def stock_records(program, wanted):
    """Every first-posture record of every stock fighter for which wanted(record) holds."""
    out = []
    for fighter in range(0x24):
        out += [(fighter, r) for r in special_moves.posture_lists(program, fighter)[0] if wanted(r)]
    return out


def test_the_builder_reproduces_every_stock_ground_special_with_one_button(stock):
    program, forms = stock
    numbers = {sr.find_pattern(program, name): name for name in sr.PATTERN_MOTIONS}
    records = stock_records(program, lambda r: r[3] == forms.special[3] and r[0] == forms.special[0]
                            and r[1] == forms.special[1] and r[7] == 0 and r[4] == r[5] and r[6] in numbers)
    assert len(records) > 100
    for fighter, record in records:
        button = next(letter for letter in 'abcd' if sr.button_mask(letter) == record[4])
        built = sr.special_record(program, forms, numbers[record[6]], button, special_moves.record_state(record))
        assert built == record, f'fighter ${fighter:02X}'


def test_the_builder_reproduces_the_stock_air_specials(stock):
    program, forms = stock
    numbers = {sr.find_pattern(program, name): name for name in sr.PATTERN_MOTIONS}
    records = stock_records(program, lambda r: r[:4] == forms.air_special and r[4] == r[5] and r[6] in numbers)
    assert records, 'the stock program has air specials'
    for fighter, record in records:
        button = next(letter for letter in 'abcd' if sr.button_mask(letter) == record[4])
        built = sr.special_record(program, forms, numbers[record[6]], button, special_moves.record_state(record),
                                  air_height=record[7])
        assert built == record, f'fighter ${fighter:02X}'


def test_two_buttons_pressed_together_are_one_record_with_both_bits_in_the_button_field(stock):
    program, forms = stock
    record = sr.special_record(program, forms, 'forward-down-down-forward', 'ac', 0x0A0)
    assert record[4] == record[5] == 0x50 and record[6] == 0x05
    assert record[:4] == forms.special                 # the same plain form as a one-button special
    assert special_moves.record_state(record) == 0x0A0
    assert sr.special_record(program, forms, 'back-down-down-back', 'bd', 0x0A1)[4] == 0xA0


def test_the_builder_reproduces_the_stock_command_attacks_of_the_directions_it_knows(stock):
    program, forms = stock
    records = stock_records(program, lambda r: r[:4] == forms.command and r[7] == 0 and r[6] in sr.DIRECTIONS.values()
                            and r[4] == forms.command_masks.get(r[6]) and r[5] in (0x10, 0x20, 0x40, 0x80))
    assert records
    names = {value: name for name, value in sr.DIRECTIONS.items()}
    for fighter, record in records:
        button = next(letter for letter in 'abcd' if sr.button_mask(letter) == record[5])
        built = sr.command_record(forms, names[record[6]], button, special_moves.record_state(record))
        assert built == record, f'fighter ${fighter:02X}'


def test_an_aerial_command_attack_uses_the_stock_air_form_with_the_declared_height(stock):
    _, forms = stock
    record = sr.command_record(forms, 'down', 'c', 0x0B0, air_height=0x10)
    assert record[:4] == forms.air_command and record[5] == 0x40 and record[7] == 0x10
    assert record[6] == sr.DIRECTIONS['down']
    assert special_moves.record_state(record) == 0x0B0


# --- the declaration and the command directory -----------------------------------------------------------

import specials  # noqa: E402


def row(name, motion, *strengths, **options):
    return specials.Special(name, motion, svc_action=0, svc_request=0, strengths=tuple(strengths), **options)


def test_the_declaration_accepts_pattern_motions_and_two_button_strengths():
    fire = row('yoga-fire', 'quarter-circle-forward', specials.Strength('a', 0x080, 0, 40),
               specials.Strength('c', 0x081, 0, 39))
    teleport = row('yoga-teleport', 'forward-down-down-forward', specials.Strength('ac', 0x082, 0, 64),
                   specials.Strength('bd', 0x083, 0, 64))
    assert specials.validate((fire, teleport)) == (fire, teleport)


def test_an_aerial_row_must_declare_the_height_it_needs():
    air = row('yoga-teleport-air', 'forward-down-down-forward', specials.Strength('ac', 0x084, 0, 77), aerial=True)
    with pytest.raises(ValueError, match='air_height'):
        specials.validate((air,))
    ok = row('yoga-teleport-air', 'forward-down-down-forward', specials.Strength('ac', 0x084, 0, 77), aerial=True,
             air_height=0x20)
    assert specials.validate((ok,)) == (ok,)


def test_the_same_button_twice_is_refused():
    with pytest.raises(ValueError, match='buttons'):
        specials.validate((row('x', 'quarter-circle-forward', specials.Strength('aa', 0x080, 0, 1)),))


def test_a_bounce_belongs_to_an_aerial_command_attack_and_its_state_is_unique():
    bounce = specials.Bounce(0x07E, 0x09D, specials.Arc(0, 0xA0000, 0x9000), 0x00C)
    stomp = row('stomp', 'down', specials.Strength('b', 0x07C, 0, 71), command_attack=True, aerial=True,
                air_height=0x20, bounce=bounce)
    assert specials.validate((stomp,)) == (stomp,)
    with pytest.raises(ValueError, match='aerial command'):
        specials.validate((row('stomp', 'down', specials.Strength('b', 0x07C, 0, 71), bounce=bounce),))
    reused = row('other', 'down', specials.Strength('b', 0x07E, 0, 20), command_attack=True)
    with pytest.raises(ValueError, match='reused'):
        specials.validate((stomp, reused))


def test_a_chained_row_needs_a_parent_that_opens_a_cancel_window():
    parent = row('youshi', 'button', specials.Strength('c', 0x07D, 0, 32, cancel_from_frame=2),
                 command_attack=True, aerial=True, air_height=0x30)
    child = row('youshi-stomp', 'button', specials.Strength('c', 0x088, 0, 22), command_attack=True,
                aerial=True, air_height=0x30, chain_from='youshi')
    assert specials.validate((parent, child)) == (parent, child)
    with pytest.raises(ValueError, match='chain_from'):
        specials.validate((child,))
    plain = row('youshi', 'button', specials.Strength('c', 0x07D, 0, 32), command_attack=True, aerial=True,
                air_height=0x30)
    with pytest.raises(ValueError, match='cancel_from_frame'):
        specials.validate((plain, child))
    with pytest.raises(ValueError, match='chains from'):
        specials.validate((parent,))


def test_a_spin_needs_a_hold_a_recovery_and_a_positive_speed():
    ok = row('bird', 'charge-down-up', specials.Strength('b', 0x084, 0, 58, hold_animation=1, recovery_animation=2,
                                                       spin=(0x28000, 2)))
    assert specials.validate((ok,)) == (ok,)
    for spin in ((0, 2), (0x28000, 0)):
        bad = row('bird', 'charge-down-up', specials.Strength('b', 0x084, 0, 58, hold_animation=1,
                                                             recovery_animation=2, spin=spin))
        with pytest.raises(ValueError, match='spin'):
            specials.validate((bad,))
    with pytest.raises(ValueError, match='spin'):
        specials.validate((row('bird', 'charge-down-up', specials.Strength('b', 0x084, 0, 58, spin=(0x28000, 2))),))


def test_a_vanish_table_needs_a_vanish_animation():
    shot = specials.Projectile(19, 40, 68, 0x1000, vanish_table=0x25)
    ball = row('ball', 'half-circle-forward', specials.Strength('c', 0x081, 0, 55, 0x0A2, 0x50000), projectile=shot)
    with pytest.raises(ValueError, match='vanish'):
        specials.validate((ball,))
    shot = shot._replace(vanish_animation=0x0A2)
    assert specials.validate((ball._replace(projectile=shot),))


def directory_lists(data):
    main = int.from_bytes(data[0:2], 'big')
    lists = []
    for posture in range(special_moves.POSTURES):
        at = main + int.from_bytes(data[main + 2 * posture:main + 2 * posture + 2], 'big')
        records = []
        while data[at:at + 4] != b'\xff' * 4:
            records.append(bytes(data[at:at + sr.RECORD]))
            at += sr.RECORD
        lists.append(records)
    return lists


def test_the_command_directory_builds_the_records_the_donor_does_not_have(stock):
    program, forms = stock
    reference = special_moves.stock_specials(program)
    rows = (row('yoga-fire', 'quarter-circle-forward', specials.Strength('a', 0x080, 0, 40),
                specials.Strength('c', 0x081, 0, 39)),
            row('yoga-teleport', 'forward-down-down-forward', specials.Strength('ac', 0x082, 0, 64)),
            row('yoga-teleport-air', 'forward-down-down-forward', specials.Strength('ac', 0x083, 0, 77),
                aerial=True, air_height=0x20),
            row('back-punch', 'back', specials.Strength('a', 0x084, 0, 20), command_attack=True),
            row('air-dive', 'down', specials.Strength('c', 0x085, 0, 55), command_attack=True, aerial=True,
                air_height=0x20))
    postures = directory_lists(special_moves.command_directory(reference, rows))
    expected = {sr.special_record(program, forms, 'quarter-circle-forward', 'a', 0x080),
                sr.special_record(program, forms, 'quarter-circle-forward', 'c', 0x081),
                sr.special_record(program, forms, 'forward-down-down-forward', 'ac', 0x082),
                sr.special_record(program, forms, 'forward-down-down-forward', 'ac', 0x083, air_height=0x20),
                sr.command_record(forms, 'back', 'a', 0x084),
                sr.command_record(forms, 'down', 'c', 0x085, air_height=0x20)}
    assert expected <= set(postures[0])
    # Longer motions are read before shorter ones and command attacks last, as in the stock lists.
    states = [special_moves.record_state(r) for r in postures[0]]
    assert states.index(0x082) < states.index(0x080) and states.index(0x080) < states.index(0x084)


def test_a_donor_move_and_a_generated_move_share_one_directory(stock):
    program, _ = stock
    reference = special_moves.stock_specials(program)
    rows = (row('sonic-boom', 'charge-back-forward', specials.Strength('a', 0x080, 0, 31)),
            row('yoga-fire', 'quarter-circle-forward', specials.Strength('a', 0x081, 0, 40)))
    states = {special_moves.record_state(r) for r in directory_lists(special_moves.command_directory(reference, rows))[0]}
    assert states == {0x080, 0x081}


def test_an_air_button_record_accepts_any_direction_and_enters_its_state(stock):
    program, forms = stock
    record = sr.air_button_record(forms, 'c', 0x07D, 0x30)
    assert record[:4] == forms.air_command
    assert record[4:8] == bytes([0xF0, sr.button_mask('c'), 0x00, 0x30])
    assert record[10:12] == (0x07D).to_bytes(2, 'big')
    import dataclasses
    odd = dataclasses.replace(forms, air_command=bytes([0x00]) + forms.air_command[1:])
    with pytest.raises(ValueError, match='air command form'):
        sr.air_button_record(odd, 'c', 0x07D, 0x30)


def test_the_directory_puts_the_air_button_record_on_the_air_lists_but_not_a_chained_row(stock):
    program, forms = stock
    reference = special_moves.stock_specials(program)
    parent = row('youshi', 'button', specials.Strength('c', 0x07D, 0, 32, cancel_from_frame=2),
                 command_attack=True, aerial=True, air_height=0x30)
    child = row('youshi-stomp', 'button', specials.Strength('c', 0x088, 0, 22), command_attack=True,
                aerial=True, air_height=0x30, chain_from='youshi')
    states = {int.from_bytes(record[10:12], 'big')
              for records in directory_lists(special_moves.command_directory(reference, (parent, child)))
              for record in records}
    assert 0x07D in states and 0x088 not in states
