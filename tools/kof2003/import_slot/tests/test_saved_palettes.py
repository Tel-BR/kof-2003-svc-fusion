"""Saved Color Edit palettes reach the trio build (crop-adjuster-color-edit ticket 01).

Every colour here is invented: the SVC program is a blank image holding synthetic
palette headers, so these tests run without any dump.
"""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import round_fighter  # noqa: E402
import svc_solo_slice as svc  # noqa: E402

GUILE, DHALSIM = 19, 20
SLOT_BYTES, VARIANT_BYTES = 32, 16 * 32
C, D = 2, 3

# Saved variants as Color Edit writes them: index 0 is the SVC header, never a colour.
GUILE_C = [0x0A80, 0x8111, 0x0222, 0x0333, 0x0444, 0x0555, 0x0666, 0x0777,
           0x0888, 0x0999, 0x0AAA, 0x0BBB, 0x0CCC, 0x0DDD, 0x0EEE, 0x8FFF]
GUILE_D = [0x0A80, 0x1001, 0x1002, 0x1003, 0x1004, 0x1005, 0x1006, 0x1007,
           0x1008, 0x1009, 0x100A, 0x100B, 0x100C, 0x100D, 0x100E, 0x900F]
DHALSIM_C = [0x0B00, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2007,
             0x2008, 0x2009, 0x200A, 0x200B, 0x200C, 0x200D, 0x200E, 0x200F]
DHALSIM_D = [0x0B00, 0x3001, 0x3002, 0x3003, 0x3004, 0x3005, 0x3006, 0x3007,
             0x3008, 0x3009, 0x300A, 0x300B, 0x300C, 0x300D, 0x300E, 0x300F]


def synthetic_svc(*tables):
    """A blank SVC program whose palette headers match their numbers, with invented colours."""
    program = bytearray(svc.SVC_PROGRAM_SIZE)
    for table in tables:
        numbers = [table * 0x80 + 0x100 + n for n in range(0x20)]
        numbers += [table * 0x40 + 0x1300 + n for n in range(svc.EFFECT_PALETTES)]
        for number in numbers:
            at = svc.SVC_PALETTES + number * SLOT_BYTES
            program[at:at + 2] = number.to_bytes(2, 'big')
            for colour in range(1, 16):
                # Saturated colours, so the C and D hue shifts visibly change them.
                value = (0x0F00 if number & 1 else 0x00F0) | colour
                program[at + 2 * colour:at + 2 * colour + 2] = value.to_bytes(2, 'big')
    return bytes(program)


def words(blob, variant, slot):
    at = variant * VARIANT_BYTES + slot * SLOT_BYTES
    return [int.from_bytes(blob[at + 2 * n:at + 2 * n + 2], 'big') for n in range(16)]


@pytest.fixture(scope='module')
def program():
    return synthetic_svc(GUILE, DHALSIM)


def test_a_saved_variant_replaces_only_the_standing_idle_slot_of_that_variant(program):
    built = round_fighter.round_palettes(program, GUILE)
    saved = round_fighter.round_palettes(program, GUILE, {'C': GUILE_C})

    assert words(saved, C, 0)[1:] == GUILE_C[1:]          # visible words, dark bits included
    assert words(saved, C, 0)[0] == words(built, C, 0)[0]  # index zero stays transparent
    changed = {at // SLOT_BYTES for at in range(len(built)) if saved[at] != built[at]}
    assert changed == {C * 16}                             # D, A, B, effects, other slots untouched


# ---------------------------------------------------------------- the saved store

import hashlib  # noqa: E402
import json  # noqa: E402

import custom_palettes  # noqa: E402


def write_store(path, data):
    path.write_text(json.dumps(data), encoding='utf-8')
    return path


def test_an_absent_store_is_an_empty_snapshot(tmp_path):
    assert custom_palettes.read_saved_palettes(tmp_path / 'missing.json') == ({}, None)


def test_the_store_accepts_hex_strings_and_integers_and_names_its_bytes(tmp_path):
    store = write_store(tmp_path / 'custom_palettes.json', {
        'guile': {'C': [f'0x{word:04X}' for word in GUILE_C], 'D': GUILE_D},
        'dhalsim': {'D': [f'{word:04x}' for word in DHALSIM_D]},
    })
    saved, digest = custom_palettes.read_saved_palettes(store)
    assert saved == {'guile': {'C': GUILE_C, 'D': GUILE_D}, 'dhalsim': {'D': DHALSIM_D}}
    assert digest == hashlib.sha256(store.read_bytes()).hexdigest()


@pytest.mark.parametrize('variants, named', [
    ({'C': GUILE_C[:15]}, 'guile/C'),
    ({'D': GUILE_D[:15] + [0x10000]}, 'guile/D'),
    ({'D': GUILE_D[:15] + [-1]}, 'guile/D'),
    ({'C': GUILE_C[:15] + ['zz']}, 'guile/C'),
    ({'C': GUILE_C[:15] + [True]}, 'guile/C'),
    ({'C': GUILE_C[:15] + [1.5]}, 'guile/C'),
    ({'C': 'not a list'}, 'guile/C'),
    ({'E': GUILE_C}, 'guile/E'),
])
def test_an_invalid_variant_is_refused_with_its_fighter_and_variant(tmp_path, variants, named):
    store = write_store(tmp_path / 'custom_palettes.json', {'dhalsim': {'C': DHALSIM_C}, 'guile': variants})
    with pytest.raises(ValueError, match=named):
        custom_palettes.read_saved_palettes(store)


@pytest.mark.parametrize('content', ['{"guile": {"C": [', '["guile"]', '{"guile": ["C"]}'])
def test_an_unreadable_store_is_refused_naming_the_file(tmp_path, content):
    store = tmp_path / 'custom_palettes.json'
    store.write_text(content, encoding='utf-8')
    with pytest.raises(ValueError, match='custom_palettes.json'):
        custom_palettes.read_saved_palettes(store)


# ---------------------------------------------------------------- what Color Edit previews

def test_color_edit_previews_the_colours_the_build_installs_for_each_variant(program):
    store = {'guile': {'C': GUILE_C}}
    preview = custom_palettes.get_fighter_all_palettes('guile', program, GUILE, store)
    built = round_fighter.round_palettes(program, GUILE, store['guile'])
    for variant, name in enumerate('ABCD'):
        assert preview[name][1:] == words(built, variant, 0)[1:], name
    generated = round_fighter.round_palettes(program, GUILE)
    assert words(generated, D, 0) != words(generated, 1, 0)   # D's fallback is the shifted B, not a copy
    assert preview['C'] == GUILE_C


def test_a_fighter_without_saved_variants_previews_the_generated_c_and_d(program):
    preview = custom_palettes.get_fighter_all_palettes('dhalsim', program, DHALSIM, {'guile': {'C': GUILE_C}})
    built = round_fighter.round_palettes(program, DHALSIM)
    assert preview['C'][1:] == words(built, C, 0)[1:]
    assert preview['D'][1:] == words(built, D, 0)[1:]
    assert preview['C'][0] == preview['A'][0]   # the editor keeps the SVC header at index zero


# ---------------------------------------------------------------- the trio build

import importlib  # noqa: E402
from tempfile import TemporaryDirectory  # noqa: E402
from types import SimpleNamespace  # noqa: E402


@pytest.mark.parametrize('module, fighter', [
    ('guile_round', 'guile'), ('dhalsim_round', 'dhalsim'), ('chunli_round', 'chunli')])
def test_the_build_and_color_edit_name_each_fighter_and_table_alike(module, fighter):
    built = importlib.import_module(module)
    profile = importlib.import_module(f'selection_{fighter}').PROFILE
    assert built.FIGHTER == fighter
    assert built.SVC_TABLE == profile['svc_table']


PRIVATE = ROOT / 'private'
DONOR = PRIVATE / 'work/decryption-mame/results'
SELECTION = PRIVATE / 'work/special-ops-trio/cand-selection/roms'
needs_dumps = pytest.mark.skipif(
    not all(path.is_dir() for path in (DONOR / 'svc-port', DONOR / 'kof2003-port', SELECTION)),
    reason='requires the approved Selection and private stock and donor dumps')

SYNTHETIC_STORE = {
    'guile': {'C': GUILE_C, 'D': GUILE_D},
    'dhalsim': {'C': DHALSIM_C},          # D missing: keeps the generated colours
}                                         # Chun-Li absent: keeps both generated variants


def build_trio(output, palettes):
    import prepare_trio_route_f
    return prepare_trio_route_f.prepare(SimpleNamespace(
        selection=SELECTION, stock=DONOR / 'kof2003-port', svc_dir=DONOR / 'svc-port',
        svc_program=DONOR / 'svc-program-mame/maincpu.bin', output=output, unvoiced=True,
        palettes=palettes))


@pytest.fixture(scope='module')
def trio_builds():
    with TemporaryDirectory(dir=PRIVATE) as temporary:
        root = Path(temporary)
        store = write_store(root / 'custom_palettes.json', SYNTHETIC_STORE)
        yield {name: build_trio(root / name, palettes) / 'roms'
               for name, palettes in (('saved', store), ('again', store),
                                      ('generated', root / 'absent.json'))}


@needs_dumps
def test_saved_variants_are_installed_in_the_standing_idle_slot(trio_builds):
    import installed_palettes as installed
    program = (trio_builds['saved'] / '271-pd.bin').read_bytes()
    generated = (trio_builds['generated'] / '271-pd.bin').read_bytes()
    for slot in (0x30, 0x31, 0x32):
        assert installed.standing_idle_palette_slots(program, slot) == {0}
    assert installed.palette(program, 0x30, 'C', 0)[1:] == GUILE_C[1:]
    assert installed.palette(program, 0x30, 'D', 0)[1:] == GUILE_D[1:]
    assert installed.palette(program, 0x31, 'C', 0)[1:] == DHALSIM_C[1:]
    assert installed.palette(program, 0x31, 'D', 0) == installed.palette(generated, 0x31, 'D', 0)
    for variant in 'ABCD':
        assert installed.palette(program, 0x32, variant, 0) == installed.palette(generated, 0x32, variant, 0)
    for slot, variant in ((0x30, 'C'), (0x30, 'D'), (0x31, 'C')):
        assert installed.palette(program, slot, variant, 0)[0] == installed.palette(generated, slot, variant, 0)[0]


@needs_dumps
def test_only_the_saved_palettes_differ_from_the_generated_build(trio_builds):
    import installed_palettes as installed
    program = (trio_builds['saved'] / '271-pd.bin').read_bytes()
    generated = (trio_builds['generated'] / '271-pd.bin').read_bytes()
    expected = {installed.palette_address(generated, slot, variant, 0) + 2 * colour
                for slot, variant in ((0x30, 'C'), (0x30, 'D'), (0x31, 'C')) for colour in range(1, 16)}
    changed = {at & ~1 for at in range(len(program)) if program[at] != generated[at]}
    assert changed and changed <= expected
    for name in sorted(path.name for path in trio_builds['saved'].iterdir()):
        if name != '271-pd.bin':
            assert (trio_builds['saved'] / name).read_bytes() == (trio_builds['generated'] / name).read_bytes(), name


@needs_dumps
def test_the_same_store_builds_the_same_candidate(trio_builds):
    import prepare_trio_route_f
    assert prepare_trio_route_f.rom_hashes(trio_builds['saved']) == prepare_trio_route_f.rom_hashes(trio_builds['again'])


@needs_dumps
def test_an_invalid_store_publishes_nothing_and_names_the_variant():
    with TemporaryDirectory(dir=PRIVATE) as temporary:
        root = Path(temporary)
        store = write_store(root / 'custom_palettes.json',
                            {'guile': {'C': GUILE_C}, 'dhalsim': {'D': DHALSIM_D[:15] + ['0x1FFFF']}})
        with pytest.raises(ValueError, match='dhalsim/D'):
            build_trio(root / 'candidate', store)
        assert not (root / 'candidate').exists()


@needs_dumps
def test_the_installed_check_passes_the_saved_build_and_flags_a_missing_publication(trio_builds):
    import installed_palettes as installed
    program = (trio_builds['saved'] / '271-pd.bin').read_bytes()
    generated = (trio_builds['generated'] / '271-pd.bin').read_bytes()
    assert installed.check(program, generated, SYNTHETIC_STORE)[1] == 0
    assert installed.check(generated, generated, SYNTHETIC_STORE)[1] == 3   # guile C, guile D, dhalsim C
