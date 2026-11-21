"""Exercise the fighter routine table configuration tool with invented program contents."""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOOL = ROOT / 'tools/kof2003/import_slot/map_fighter_handlers.py'

SITES = (0x2B314, 0x2B438)
SITE_BYTES = bytes.fromhex('c26c001ed241d241')
MOVEQ_3F = bytes.fromhex('723f')
TABLE1 = 0x2B336
TABLE2 = 0x2B45A
DEFAULT_TABLE1 = 0x000A1106
DEFAULT_TABLE2 = 0x000A1116
ENTRY_SIZE = 4
TOTAL_TABLE_ENTRIES = 63
FIRST_UNUSED_ID = 0x25
IMPORTED_ID = 0x30

OLD_TRAMPOLINE = 0x53280
OLD_TRAMPOLINE_END = 0x532C0
OLD_TRAMPOLINE_CALL = b'\x4e\xb9' + OLD_TRAMPOLINE.to_bytes(4, 'big') + b'\x4e\x71'

STUB_TABLE = 0x53600
STUB_ROUTINES = 1024
STUB_SIZE = STUB_ROUTINES * ENTRY_SIZE
STUB_END = STUB_TABLE + STUB_SIZE
RTS_TARGET = 0x03C670


def invented_program():
    data = bytearray(0x900000)
    data[0x52B60:0x60000] = b'\xff' * (0x60000 - 0x52B60)
    for site in SITES:
        data[site - 2:site] = MOVEQ_3F
        data[site:site + len(SITE_BYTES)] = SITE_BYTES
    for i in range(FIRST_UNUSED_ID):
        data[TABLE1 + i * 4 : TABLE1 + i * 4 + 4] = (0x080000 + i * 0x1000).to_bytes(4, 'big')
        data[TABLE2 + i * 4 : TABLE2 + i * 4 + 4] = (0x080004 + i * 0x1000).to_bytes(4, 'big')
    for i in range(FIRST_UNUSED_ID, TOTAL_TABLE_ENTRIES):
        data[TABLE1 + i * 4 : TABLE1 + i * 4 + 4] = DEFAULT_TABLE1.to_bytes(4, 'big')
        data[TABLE2 + i * 4 : TABLE2 + i * 4 + 4] = DEFAULT_TABLE2.to_bytes(4, 'big')
    data[RTS_TARGET:RTS_TARGET + 2] = b'\x4e\x75'
    return data


def run(data, temp, extra_args=None):
    source, dest = Path(temp) / 'input.bin', Path(temp) / 'output.bin'
    source.write_bytes(data)
    cmd = [sys.executable, str(TOOL), str(source), str(dest), '--sha256', hashlib.sha256(data).hexdigest()]
    if extra_args:
        cmd.extend(extra_args)
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result, source, dest


def test_command_installs_safe_stub_routine_tables_by_default():
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        data = invented_program()
        result, source, dest = run(data, temp)
        assert result.returncode == 0, result.stderr
        assert source.read_bytes() == data
        out = dest.read_bytes()

        # Sites remain native direct indexing
        for site in SITES:
            assert out[site:site + len(SITE_BYTES)] == SITE_BYTES
            assert out[site - 2:site] == MOVEQ_3F

        # Entry $30 points to STUB_TABLE in both tables
        ptr1 = int.from_bytes(out[TABLE1 + IMPORTED_ID * 4 : TABLE1 + (IMPORTED_ID + 1) * 4], 'big')
        ptr2 = int.from_bytes(out[TABLE2 + IMPORTED_ID * 4 : TABLE2 + (IMPORTED_ID + 1) * 4], 'big')
        assert ptr1 == STUB_TABLE
        assert ptr2 == STUB_TABLE

        # STUB_TABLE contains 1024 pointers to RTS_TARGET
        for i in range(STUB_ROUTINES):
            r = int.from_bytes(out[STUB_TABLE + i * 4 : STUB_TABLE + (i + 1) * 4], 'big')
            assert r == RTS_TARGET

        # Original entries are untouched
        for i in range(FIRST_UNUSED_ID):
            assert out[TABLE1 + i * 4 : TABLE1 + (i + 1) * 4] == data[TABLE1 + i * 4 : TABLE1 + (i + 1) * 4]
            assert out[TABLE2 + i * 4 : TABLE2 + (i + 1) * 4] == data[TABLE2 + i * 4 : TABLE2 + (i + 1) * 4]

        # Other unused entries remain default
        for i in range(FIRST_UNUSED_ID, TOTAL_TABLE_ENTRIES):
            if i != IMPORTED_ID:
                assert int.from_bytes(out[TABLE1 + i * 4 : TABLE1 + (i + 1) * 4], 'big') == DEFAULT_TABLE1
                assert int.from_bytes(out[TABLE2 + i * 4 : TABLE2 + (i + 1) * 4], 'big') == DEFAULT_TABLE2

        # Old trampoline area is untouched / all 0xFF
        assert set(out[OLD_TRAMPOLINE:OLD_TRAMPOLINE_END]) == {0xFF}


def test_command_copies_source_fighter_entries_with_fighter_id():
    for source_id in (0x1E, 0x08):
        with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
            data = invented_program()
            result, _, dest = run(data, temp, ['--fighter-id', hex(source_id)])
            assert result.returncode == 0, result.stderr
            out = dest.read_bytes()

            # Entry $30 receives source fighter's pointers
            expected_ptr1 = int.from_bytes(data[TABLE1 + source_id * 4 : TABLE1 + (source_id + 1) * 4], 'big')
            expected_ptr2 = int.from_bytes(data[TABLE2 + source_id * 4 : TABLE2 + (source_id + 1) * 4], 'big')
            ptr1 = int.from_bytes(out[TABLE1 + IMPORTED_ID * 4 : TABLE1 + (IMPORTED_ID + 1) * 4], 'big')
            ptr2 = int.from_bytes(out[TABLE2 + IMPORTED_ID * 4 : TABLE2 + (IMPORTED_ID + 1) * 4], 'big')
            assert ptr1 == expected_ptr1
            assert ptr2 == expected_ptr2

            # Stub area remains empty ($FF) when copying source fighter entries
            assert set(out[STUB_TABLE:STUB_END]) == {0xFF}


def test_command_restores_original_sites_if_old_trampoline_present():
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        data = invented_program()
        # Install old trampoline call at sites and code at $53280
        for site in SITES:
            data[site:site + len(OLD_TRAMPOLINE_CALL)] = OLD_TRAMPOLINE_CALL
        data[OLD_TRAMPOLINE:OLD_TRAMPOLINE + 16] = bytes.fromhex('c26c001e48e7004043f9000531001231')

        result, _, dest = run(data, temp, ['--stub'])
        assert result.returncode == 0, result.stderr
        out = dest.read_bytes()

        # Sites restored to original SITE_BYTES
        for site in SITES:
            assert out[site:site + len(SITE_BYTES)] == SITE_BYTES

        # Old trampoline area cleared to 0xFF
        assert set(out[OLD_TRAMPOLINE:OLD_TRAMPOLINE_END]) == {0xFF}
        assert int.from_bytes(out[TABLE1 + IMPORTED_ID * 4 : TABLE1 + (IMPORTED_ID + 1) * 4], 'big') == STUB_TABLE


def test_command_rejects_mutually_exclusive_flags_and_invalid_ids():
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        data = invented_program()

        # Mutually exclusive: both --fighter-id and --stub
        result, _, _ = run(data, temp, ['--fighter-id', '0x1e', '--stub'])
        assert result.returncode == 2 or 'not allowed with argument' in result.stderr

        # Invalid fighter-id (0x25 is not an original fighter)
        result, _, _ = run(data, temp, ['--fighter-id', '0x25'])
        assert result.returncode == 1 and 'must name an original fighter' in result.stderr

        # Invalid target-id (0x24 is an original fighter, not imported slot)
        result, _, _ = run(data, temp, ['--target-id', '0x24'])
        assert result.returncode == 1 and 'must be an imported slot' in result.stderr


def test_command_rejects_corrupted_defaults_and_used_stub_area():
    for mutate, message in (
        (lambda d: d.__setitem__(TABLE1 + 0x26 * 4 + 3, 0x99), 'routine table 1 at 0x2B336 has unexpected entries'),
        (lambda d: d.__setitem__(TABLE2 + 0x28 * 4 + 2, 0x99), 'routine table 2 at 0x2B45A has unexpected entries'),
        (lambda d: d.__setitem__(STUB_TABLE + 0x10, 0x00), 'stub table area 0x53600-0x54600 is not empty'),
        (lambda d: d.__setitem__(RTS_TARGET, 0x00), 'expected RTS instruction'),
        (lambda d: d.__setitem__(SITES[0], 0x13), 'unexpected routine index code'),
        (lambda d: d.__setitem__(SITES[1] - 1, 0x3E), 'unexpected instruction before routine index site'),
    ):
        with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
            data = invented_program()
            mutate(data)
            result, _, dest = run(data, temp)
            assert result.returncode == 1 and message in result.stderr
            assert not dest.exists()


def test_command_refuses_a_wrong_hash_and_paths_outside_private():
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        data = invented_program()
        source, dest = Path(temp) / 'input.bin', Path(temp) / 'output.bin'
        source.write_bytes(data)
        result = subprocess.run([sys.executable, str(TOOL), str(source), str(dest), '--sha256', '0' * 64],
                                capture_output=True, text=True)
        assert result.returncode == 1 and 'SHA-256' in result.stderr and not dest.exists()
    with tempfile.TemporaryDirectory() as temp:
        data = invented_program()
        result, _, dest = run(data, temp)
        assert result.returncode == 1 and 'inside private' in result.stderr and not dest.exists()
