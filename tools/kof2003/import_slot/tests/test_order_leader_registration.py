import os
import struct
import pytest

ROM_PATH = 'private/work/mvs-control-v0.1.0/roms/271-pd.bin'

@pytest.fixture
def rom():
    if not os.path.exists(ROM_PATH):
        pytest.skip(f"ROM not found at {ROM_PATH}")
    with open(ROM_PATH, 'rb') as f:
        return f.read()

def test_is_leader_routine_structure(rom):
    """Verify that routine 0x028120 inspects 107D18/107D19 and dereferences slot pointers."""
    # 0x02812C: move.b -$2e8(a5), d1 -> 12 2d fd 18
    assert rom[0x02812C:0x028130] == bytes([0x12, 0x2D, 0xFD, 0x18])
    # 0x028140: move.b -$2e7(a5), d1 -> 12 2d fd 19
    assert rom[0x028140:0x028144] == bytes([0x12, 0x2D, 0xFD, 0x19])
    # Pointer table at 0x028162 for P1 slots (107D12, 107D13, 107D14)
    p1_ptrs = [struct.unpack_from('>I', rom, 0x028162 + i * 4)[0] for i in range(3)]
    assert p1_ptrs == [0x00107D12, 0x00107D13, 0x00107D14]
    # Pointer table at 0x02816E for P2 slots (107D15, 107D16, 107D17)
    p2_ptrs = [struct.unpack_from('>I', rom, 0x02816E + i * 4)[0] for i in range(3)]
    assert p2_ptrs == [0x00107D15, 0x00107D16, 0x00107D17]

def test_combat_object_leader_flag_wiring(rom):
    """Verify that caller at 0x0232F4 invokes 0x028120 and sets bit 3 of +$15D in fighter object."""
    # 0x0232FA: jsr 0x028120 -> 4e b9 00 02 81 20
    assert rom[0x0232FA:0x023300] == bytes([0x4E, 0xB9, 0x00, 0x02, 0x81, 0x20])
    # 0x023308: bset.b #3, $15d(a4) -> 08 ec 00 03 01 5d
    assert rom[0x023308:0x02330E] == bytes([0x08, 0xEC, 0x00, 0x03, 0x01, 0x5D])

def test_order_select_leader_assignment_logic(rom):
    """Verify that interactive order selection at 0x00A226 writes leader slot index to 107D18/107D19."""
    # 0x00A200: lea -$2f4(a5), a0 ($107D0C, P1 selected fighters)
    assert rom[0x00A200:0x00A204] == bytes([0x41, 0xED, 0xFD, 0x0C])
    # 0x00A204: lea -$2ee(a5), a1 ($107D12, P1 ordered slots)
    assert rom[0x00A204:0x00A208] == bytes([0x43, 0xED, 0xFD, 0x12])
    # 0x00A208: lea -$2e8(a5), a2 ($107D18, P1 leader index)
    assert rom[0x00A208:0x00A20C] == bytes([0x45, 0xED, 0xFD, 0x18])
    # 0x00A226: move.b (a0, d0.w), (a1, d1.w)
    assert rom[0x00A226:0x00A22C] == bytes([0x13, 0xB0, 0x00, 0x00, 0x10, 0x00])
    # 0x00A22C: tst.b d0 (check if member 0, the first chosen leader)
    assert rom[0x00A22C:0x00A22E] == bytes([0x4A, 0x00])
    # 0x00A232: move.b d1, (a2) (store slot index to leader RAM)
    assert rom[0x00A232:0x00A234] == bytes([0x14, 0x81])

def test_order_select_timeout_permutations(rom):
    """Verify that timeout/CPU order selection sets 107D18 to 0, 1, or 2 across permutations."""
    # Permutation 0: clr.b -$2e8(a5) -> 42 2d fd 18
    assert rom[0x00B79C:0x00B7A0] == bytes([0x42, 0x2D, 0xFD, 0x18])
    # Permutation 2: move.b #1, -$2e8(a5) -> 1b 7c 00 01 fd 18
    assert rom[0x00B7DC:0x00B7E2] == bytes([0x1B, 0x7C, 0x00, 0x01, 0xFD, 0x18])
    # Permutation 4: move.b #2, -$2e8(a5) -> 1b 7c 00 02 fd 18
    assert rom[0x00B820:0x00B826] == bytes([0x1B, 0x7C, 0x00, 0x02, 0xFD, 0x18])

def test_match_initialization_slot_reads(rom):
    """Verify that match init at 0x023BEA reads 107D12/107D15 and maps through 704A2."""
    # 0x023BEA: move.b -$2ee(a5), d6 ($107D12)
    assert rom[0x023BEA:0x023BEE] == bytes([0x1C, 0x2D, 0xFD, 0x12])
    # 0x023BFA: move.b -$2eb(a5), d6 ($107D15)
    assert rom[0x023BFA:0x023BFE] == bytes([0x1C, 0x2D, 0xFD, 0x15])
    # 0x023C08: lea 0x704A2, a0
    assert rom[0x023C08:0x023C0E] == bytes([0x41, 0xF9, 0x00, 0x07, 0x04, 0xA2])
    # 0x023C12: movea.l $300(a0), a0 (State $0C0 handler)
    assert rom[0x023C12:0x023C16] == bytes([0x20, 0x68, 0x03, 0x00])
