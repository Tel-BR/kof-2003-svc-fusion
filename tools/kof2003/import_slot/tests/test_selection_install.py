"""Selection ROM integration, tested at the public installer boundary."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

PROGRAM = Path(__file__).resolve().parents[4] / 'private/work/mvs-control-v0.1.0/roms/271-pd.bin'


def word(data, address):
    return int.from_bytes(data[address:address + 2], 'big')


def long(data, address):
    return int.from_bytes(data[address:address + 4], 'big')


@pytest.mark.skipif(not PROGRAM.exists(), reason='bring your own KOF 2003 dump')
def test_shared_install_preserves_original_art_and_exposes_trio_navigation():
    from selection_install import (install_shared, STEP_DIRECTORY, FRAME_DIRECTORY, LOOKUPS,
                                   TABLE_HELPER, TABLE_HELPER_CODE, TABLE_SITE, TABLE_SITE_CODE)

    original = PROGRAM.read_bytes()
    result = install_shared(original)
    assert install_shared(result) == result
    assert len(result) == len(original)
    assert result[0x9523] == 11
    assert word(result, 0x9556) == 11
    assert result[0x952F] == 13
    assert word(result, 0x9568) == 13
    assert word(result, 0x95DA) == 41
    assert result[0x95E1] == 41
    # Random selection instruction strictly masks with 0x001F (sampling only $00-$1F)
    assert result[0x963C:0x9640] == bytes.fromhex('0240001f')
    # Trampoline loads the relocated table at 0x52A20
    assert result[TABLE_SITE:TABLE_SITE + len(TABLE_SITE_CODE)] == TABLE_SITE_CODE
    assert result[TABLE_HELPER:TABLE_HELPER + len(TABLE_HELPER_CODE)] == TABLE_HELPER_CODE
    for index in range(33):
        before, after = 0x9856 + index * 6, 0x52A20 + index * 6
        assert word(result, after) == word(original, before)
        assert word(result, after + 2) == (word(original, before + 2) + 16) & 0xFFFF
        assert word(result, after + 4) == word(original, before + 4)
    # Row 11: Special Operations trio (Guile, Dhalsim, Chun-Li)
    for column, fighter_id in enumerate((0x30, 0x31, 0x32)):
        cell = 0x52A20 + (33 + column) * 6
        assert (word(result, cell), word(result, cell + 2), word(result, cell + 4)) == (122 + 24 * column, 54, fighter_id)
    # Shifted boss rows: Row 12 (Kusanagi, Adelheid, Mukai) & Row 13 (Chizuru, Maki, second random)
    expected_bosses = [
        (122, 46, 0x21), (146, 46, 0x22), (170, 46, 0x23),
        (122, 38, 0x20), (146, 38, 0x24), (170, 38, 0xFFFF),
    ]
    for column, (bx, by, bid) in enumerate(expected_bosses):
        cell = 0x52A20 + (36 + column) * 6
        assert (word(result, cell), word(result, cell + 2), word(result, cell + 4)) == (bx, by, bid)
    # BACK OBJ is bottom-anchored: increasing its map height by one row
    # already moves the top up 16 px at the original raw Y value 32.
    assert word(result, 0x130A2) == 32
    assert word(result, 0x130E4) == 32
    assert word(result, 0x8E10) == 33
    assert word(result, 0x8E60) == 33
    for directory, base in ((STEP_DIRECTORY, 0x380000), (FRAME_DIRECTORY, 0x200000)):
        old = base + long(original, base + 0x2C * 4)
        for index in range(word(original, old)):
            before = old + 2 * word(original, old + 2 * index)
            after = directory + 2 * word(result, directory + 2 * index)
            assert result[after:after + 4] == original[before:before + 4]
    for family, offset in zip(('name', 'portrait', 'icon', 'order'), (0x1B, 0x49, 0x6E, 0x100)):
        for fighter_id in range(0x25):
            assert word(result, LOOKUPS[family] + fighter_id * 2) == offset + fighter_id


def test_shared_install_navigation_synthetic():
    """Verify relocated selection table, navigation limits, and bounds on synthetic program data."""
    from selection_install import (install_shared, check_installed, STORAGE,
                                   TABLE_HELPER, TABLE_HELPER_CODE, TABLE_SITE, TABLE_SITE_CODE)

    data = bytearray(0x900000)
    for start, end in STORAGE:
        data[start:end] = b'\xff' * (end - start)
    data[0x9523] = 10
    data[0x9556:0x9558] = (10).to_bytes(2, 'big')
    data[0x952F] = 12
    data[0x9568:0x956A] = (12).to_bytes(2, 'big')
    data[0x95DA:0x95DC] = (38).to_bytes(2, 'big')
    data[0x95E1] = 38
    data[0x963C:0x9640] = bytes.fromhex('0240001f')
    for base in (0x200000, 0x380000):
        data[base + 0x2C * 4:base + 0x2C * 4 + 4] = (0x10000).to_bytes(4, 'big')
        data[base + 0x10000:base + 0x10008] = bytes.fromhex('0002 0003 1111 2222')
    data[0xB8C90 + 0x2C * 4:0xB8C90 + 0x2C * 4 + 4] = (0x60000).to_bytes(4, 'big')
    for i in range(33):
        cell = 0x9856 + i * 6
        col, row = i % 3, i // 3
        data[cell:cell + 6] = bytes([0, 122 + 24 * col, 0, (214 - row * 16) & 0xFF, 0, i])
    boss_specs = [
        (122, 46, 0x21), (146, 46, 0x22), (170, 46, 0x23),
        (122, 38, 0x20), (146, 38, 0x24), (170, 38, 0xFFFF),
    ]
    for i, (bx, by, bid) in enumerate(boss_specs):
        cell = 0x9856 + (33 + i) * 6
        data[cell:cell + 6] = bytes([0, bx, 0, by, bid >> 8, bid & 0xFF])

    result = install_shared(bytes(data))
    assert install_shared(result) == result
    check_installed(result, frame_sites=True)

    # 42 cells defined at 0x52A20
    assert result[0x9523] == 11
    assert word(result, 0x9556) == 11
    assert result[0x952F] == 13
    assert word(result, 0x9568) == 13
    assert word(result, 0x95DA) == 41
    assert result[0x95E1] == 41
    assert result[0x963C:0x9640] == bytes.fromhex('0240001f')
    assert result[TABLE_SITE:TABLE_SITE + len(TABLE_SITE_CODE)] == TABLE_SITE_CODE
    assert result[TABLE_HELPER:TABLE_HELPER + len(TABLE_HELPER_CODE)] == TABLE_HELPER_CODE

    # Original 33 cells lifted 16 px
    for i in range(33):
        cell = 0x52A20 + i * 6
        col, row = i % 3, i // 3
        expected_y = ((214 - row * 16) + 16) & 0xFFFF
        assert (word(result, cell), word(result, cell + 2), word(result, cell + 4)) == (122 + 24 * col, expected_y, i)

    # Row 11 trio
    for col, fid in enumerate((0x30, 0x31, 0x32)):
        cell = 0x52A20 + (33 + col) * 6
        assert (word(result, cell), word(result, cell + 2), word(result, cell + 4)) == (122 + 24 * col, 54, fid)

    # Rows 12-13 shifted bosses
    for i, (bx, by, bid) in enumerate(boss_specs):
        cell = 0x52A20 + (36 + i) * 6
        assert (word(result, cell), word(result, cell + 2), word(result, cell + 4)) == (bx, by, bid)


@pytest.mark.skipif(not PROGRAM.exists(), reason='bring your own KOF 2003 dump')
def test_shared_install_rejects_occupied_storage_without_mutating_input():
    from selection_install import install_shared, FRAME_DIRECTORY

    source = bytearray(PROGRAM.read_bytes())
    source[FRAME_DIRECTORY] = 1
    before = bytes(source)
    with pytest.raises(ValueError, match='occupied'):
        install_shared(before)
    assert bytes(source) == before
