"""HUD lettering reads owner-supplied game data only at runtime."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hud_alphabet import render_name

@pytest.fixture(scope="module")
def roms():
    root = Path(os.environ.get("KOF_PRIVATE_ROOT", Path(__file__).resolve().parents[4] / "private"))
    p = root / "work/mvs-control-v0.1.0/roms/271-pd.bin"
    s = root / "work/mvs-control-v0.1.0/roms/271-s1.s1"
    if not p.exists() or not s.exists():
        pytest.skip("Owner-supplied game files unavailable")
    return p.read_bytes(), s.read_bytes()

@pytest.mark.parametrize("text,count", [("GUILE", 5), ("DHALSIM", 7), ("CHUN-LI", 7)])
def test_native_hud_names_fit_both_players(roms, text, count):
    for alignment in ("left", "right"):
        tiles = render_name(*roms, text, alignment)
        assert len(tiles) == count
        assert all(len(tile) == 32 for tile in tiles)
        assert any(any(tile) for tile in tiles)
        assert render_name(*roms, text, alignment) == tiles


def test_chun_li_has_a_short_outlined_hyphen_on_both_sides(roms):
    for alignment, stroke_start in (('left', 31), ('right', 37)):
        tiles = render_name(*roms, 'CHUN-LI', alignment)
        columns = []
        for x in range(stroke_start, stroke_start + 3):
            tile, column = divmod(x, 8)
            group = (0x10, 0x18, 0, 8)[column // 2]
            shift = 4 * (column % 2)
            columns.append([(value >> shift) & 0xf for value in tiles[tile][group:group + 8]])
        ink = columns[0][4]
        assert ink not in (0, 10)
        assert columns == [[0, 0, 0, 10, ink, 10, 0, 0]] * 3


def test_installed_plates_reference_tiles_for_both_players(roms):
    from match_hud import install_hud

    original, fix = roms
    program, srom = install_hud(original, fix)
    position_table = int.from_bytes(program[0x1F8AE:0x1F8B2], 'big')
    assert program[position_table:position_table + 0x4E] == original[0x6EA50:0x6EA9E]
    used = set()
    for slot, text, count, position in (
        (0x30, 'GUILE', 5, 0x7427),
        (0x31, 'DHALSIM', 7, 0x73E7),
        (0x32, 'CHUN-LI', 7, 0x73E7),
    ):
        left, right = program[0x6E9D0 + slot * 2:0x6E9D2 + slot * 2]
        assert left == right and right >= 0x4E and right % 2 == 0
        at = position_table + right
        assert int.from_bytes(program[at:at + 2], 'big') == position

        extension = 0x53554
        at = extension + right - 0x4E
        string = extension + int.from_bytes(program[at:at + 2], 'big')
        codes = program[string + 1:string + 1 + count]
        assert program[string] == len(set(codes)) == count
        assert all(code >= 0xB6 for code in codes) and used.isdisjoint(codes)
        used.update(codes)
        for alignment, page in (('left', 0xB00), ('right', 0xC00)):
            expected = render_name(original, fix, text, alignment)
            for bank in range(4):
                offsets = [(bank * 0x1000 + page + code) * 32 for code in codes]
                bank_tiles = [srom[offset:offset + 32] for offset in offsets]
                if bank in (0, 3):
                    assert bank_tiles == expected
                else:
                    # Banks 1 and 2 alternate the retained pixel across each 8-pixel row.
                    phase = bank - 1
                    assert bank_tiles == [bytes(value & (0x0F if i % 2 == phase else 0xF0)
                                                for i, value in enumerate(tile)) for tile in expected]

    assert program[0x6EA50:0x6EBCE] == original[0x6EA50:0x6EBCE]
    assert install_hud(original, fix) == (program, srom)


def test_installer_rejects_an_existing_name_for_an_import_slot(roms):
    from match_hud import install_hud

    program, fix = roms
    conflict = bytearray(program)
    conflict[0x6E9D0 + 2 * 0x31] = 0
    with pytest.raises(ValueError, match=r'\$31.*name'):
        install_hud(bytes(conflict), fix)


def test_installer_leaves_active_redraw_unmodified(roms):
    from match_hud import install_hud, ACTIVE_REDRAW

    original, fix = roms
    program, srom = install_hud(original, fix)
    assert program[ACTIVE_REDRAW:ACTIVE_REDRAW + 8] == original[ACTIVE_REDRAW:ACTIVE_REDRAW + 8]


def test_draws_only_the_active_imported_leader_highlight_and_clean_names(roms):
    from match_hud import PRIVATE, install_hud

    work = Path(os.environ.get('KOF_PRIVATE_ROOT', PRIVATE)) / 'work'
    build = work / 'mvs-native-build'
    cache = build / 'CMakeCache.txt'
    musashi = build / 'toolkit/libmusashi.a'
    if not (cache.exists() and musashi.exists()):
        pytest.skip('Requires the private native player build with Musashi')
    settings = dict(line.split('=', 1) for line in cache.read_text().splitlines()
                    if '=' in line and not line.startswith(('#', '//')))
    include = Path(settings['NEOGEORECOMP_SOURCE:PATH']) / 'ext/musashi'
    program, _ = install_hud(*roms)
    with TemporaryDirectory(dir=work) as temp:
        private = Path(temp)
        installed = private / 'hud.bin'
        installed.write_bytes(program)
        probe = private / 'hud_draw.exe'
        subprocess.run([settings['CMAKE_C_COMPILER:STRING'], '-I', include,
                        Path(__file__).with_name('hud_draw.c'), musashi, '-o', probe], check=True)
        subprocess.run([probe, work / 'mvs-control-v0.1.0/roms/271-pd.bin', installed],
                       check=True)


def test_installer_requires_the_native_name_mirror_in_bank_three(roms):
    from match_hud import install_hud

    program, fix = roms
    damaged = bytearray(fix)
    damaged[(0x3000 + 0xB00) * 32] ^= 1
    with pytest.raises(ValueError, match='HUD name pages.*bank 3'):
        install_hud(program, bytes(damaged))
