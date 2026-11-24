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
    from selection_install import install_shared, STEP_DIRECTORY, FRAME_DIRECTORY, LOOKUPS

    original = PROGRAM.read_bytes()
    result = install_shared(original)
    assert install_shared(result) == result
    assert len(result) == len(original)
    assert result[0x9523] == 11
    assert word(result, 0x9556) == 11
    assert word(result, 0x95DA) == 41
    assert result[0x95E1] == 41
    for index in range(33):
        before, after = 0x9856 + index * 6, 0x52A20 + index * 6
        assert word(result, after) == word(original, before)
        assert word(result, after + 2) == (word(original, before + 2) + 16) & 0xFFFF
        assert word(result, after + 4) == word(original, before + 4)
    for column, fighter_id in enumerate((0x30, 0x31, 0x32)):
        cell = 0x52A20 + (33 + column) * 6
        assert (word(result, cell), word(result, cell + 2), word(result, cell + 4)) == (122 + 24 * column, 54, fighter_id)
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


@pytest.mark.skipif(not PROGRAM.exists(), reason='bring your own KOF 2003 dump')
def test_shared_install_rejects_occupied_storage_without_mutating_input():
    from selection_install import install_shared, FRAME_DIRECTORY

    source = bytearray(PROGRAM.read_bytes())
    source[FRAME_DIRECTORY] = 1
    before = bytes(source)
    with pytest.raises(ValueError, match='occupied'):
        install_shared(before)
    assert bytes(source) == before
