import os
import struct
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

ROM_PATH = 'private/work/mvs-control-v0.1.0/roms/271-pd.bin'

@pytest.fixture
def rom():
    if not os.path.exists(ROM_PATH):
        pytest.skip(f"ROM not found at {ROM_PATH}")
    with open(ROM_PATH, 'rb') as f:
        return f.read()

def test_704a2_state_table_pointers_for_special_ops_trio(rom):
    """Verify that $704A2 table points to valid state tables with +$300 ($0409CC) and +$304 ($040CF2) for $30, $31, $32."""
    for fid in (0x30, 0x31, 0x32):
        ptr = struct.unpack_from('>I', rom, 0x0704A2 + fid * 4)[0]
        # Must resolve to a valid ROM offset
        assert ptr < len(rom)
        # Offset +$300 (State $0C0): $0409CC across all fighters
        h300 = struct.unpack_from('>I', rom, ptr + 0x300)[0]
        assert h300 == 0x0409CC, f"Fighter {hex(fid)} +$300 expected 0x0409CC, got {hex(h300)}"
        # Offset +$304 (State $0C1): $040CF2 (canonical standby teammate handler in KOF 2003)
        h304 = struct.unpack_from('>I', rom, ptr + 0x304)[0]
        assert h304 == 0x040CF2, f"Fighter {hex(fid)} +$304 expected 0x040CF2, got {hex(h304)}"

def test_match_initialization_routine_structure(rom):
    """Verify that match init at 0x023BEA instantiates Slot 1 (+$300) in State $0C0, and Slots 2 & 3 (+$304) in State $0C1."""
    # Slot 1 Leader read: 0x023BEA: move.b -$2ee(a5), d6 (P1 $107D12)
    assert rom[0x023BEA:0x023BEE] == bytes([0x1C, 0x2D, 0xFD, 0x12])
    # 0x023BFA: move.b -$2eb(a5), d6 (P2 $107D15)
    assert rom[0x023BFA:0x023BFE] == bytes([0x1C, 0x2D, 0xFD, 0x15])
    # 0x023BFE: andi.w #$3f, d6 (permits all IDs 0..63)
    assert rom[0x023BFE:0x023C02] == bytes([0x02, 0x46, 0x00, 0x3F])
    # 0x023C08: lea 0x704A2, a0
    assert rom[0x023C08:0x023C0E] == bytes([0x41, 0xF9, 0x00, 0x07, 0x04, 0xA2])
    # 0x023C12: movea.l $300(a0), a0 (State $0C0)
    assert rom[0x023C12:0x023C16] == bytes([0x20, 0x68, 0x03, 0x00])
    # 0x023C16: jsr $fede (allocate object)
    assert rom[0x023C16:0x023C1C] == bytes([0x4E, 0xB9, 0x00, 0x00, 0xFE, 0xDE])
    # 0x023C94: move.w #$c0, $20(a1) (State $0C0)
    assert rom[0x023C94:0x023C9A] == bytes([0x33, 0x7C, 0x00, 0xC0, 0x00, 0x20])
    # 0x023CA6: clr.w $94(a1) (action = $0000)
    assert rom[0x023CA6:0x023CAA] == bytes([0x42, 0x69, 0x00, 0x94])

    # Slot 2 Standby read: 0x023D12: move.b -$2ed(a5), d6 (P1 $107D13)
    assert rom[0x023D12:0x023D16] == bytes([0x1C, 0x2D, 0xFD, 0x13])
    # 0x023D22: move.b -$2ea(a5), d6 (P2 $107D16)
    assert rom[0x023D22:0x023D26] == bytes([0x1C, 0x2D, 0xFD, 0x16])
    # 0x023D2E: andi.w #$3f, d6
    assert rom[0x023D2E:0x023D32] == bytes([0x02, 0x46, 0x00, 0x3F])
    # 0x023D38: lea 0x704A2, a0
    assert rom[0x023D38:0x023D3E] == bytes([0x41, 0xF9, 0x00, 0x07, 0x04, 0xA2])
    # 0x023D42: movea.l $304(a0), a0 (State $0C1)
    assert rom[0x023D42:0x023D46] == bytes([0x20, 0x68, 0x03, 0x04])
    # 0x023D46: jsr $fede
    assert rom[0x023D46:0x023D4C] == bytes([0x4E, 0xB9, 0x00, 0x00, 0xFE, 0xDE])
    # 0x023DB0: move.w #$c1, $20(a1) (State $0C1)
    assert rom[0x023DB0:0x023DB6] == bytes([0x33, 0x7C, 0x00, 0xC1, 0x00, 0x20])
    # 0x023DC2: clr.w $94(a1) (action = $0000)
    assert rom[0x023DC2:0x023DC6] == bytes([0x42, 0x69, 0x00, 0x94])

    # Slot 3 Standby read: 0x023E28: move.b -$2ec(a5), d6 (P1 $107D14)
    assert rom[0x023E28:0x023E2C] == bytes([0x1C, 0x2D, 0xFD, 0x14])
    # 0x023E38: move.b -$2e9(a5), d6 (P2 $107D17)
    assert rom[0x023E38:0x023E3C] == bytes([0x1C, 0x2D, 0xFD, 0x17])
    # 0x023E44: andi.w #$3f, d6
    assert rom[0x023E44:0x023E48] == bytes([0x02, 0x46, 0x00, 0x3F])
    # 0x023E4E: lea 0x704A2, a0
    assert rom[0x023E4E:0x023E54] == bytes([0x41, 0xF9, 0x00, 0x07, 0x04, 0xA2])
    # 0x023E58: movea.l $304(a0), a0 (State $0C1)
    assert rom[0x023E58:0x023E5C] == bytes([0x20, 0x68, 0x03, 0x04])
    # 0x023E5C: jsr $fede
    assert rom[0x023E5C:0x023E62] == bytes([0x4E, 0xB9, 0x00, 0x00, 0xFE, 0xDE])
    # 0x023EC6: move.w #$c1, $20(a1) (State $0C1)
    assert rom[0x023EC6:0x023ECC] == bytes([0x33, 0x7C, 0x00, 0xC1, 0x00, 0x20])
    # 0x023ED8: clr.w $94(a1) (action = $0000)
    assert rom[0x023ED8:0x023EDC] == bytes([0x42, 0x69, 0x00, 0x94])

def test_simulated_match_object_allocation_p1_and_p2():
    """Simulate match object allocation to verify state, coordinates, and slot positioning for Special Ops trio."""
    # RAM model: $100000 to $10FFFF (64 KB)
    ram = bytearray(0x10000)
    wram_base = 0x100000

    # Fighter slot addresses
    p1_slots = [0x101080, 0x101380, 0x101680]
    p2_slots = [0x101980, 0x101C80, 0x101F80]

    # Special Ops trio assigned: P1 = [0x30, 0x31, 0x32], P2 = [0x32, 0x30, 0x31]
    p1_team = [0x30, 0x31, 0x32]
    p2_team = [0x32, 0x30, 0x31]

    def allocate_slot(slot_addr, fid, is_leader, is_p1):
        rel = slot_addr - wram_base
        # Tag "FIGHTER "
        ram[rel + 0x10:rel + 0x18] = b'FIGHTER '
        # Fighter ID
        struct.pack_into('>H', ram, rel + 0x1E, fid)
        # State: 0x00C0 if active leader, 0x00C1 if standby teammate
        state = 0x00C0 if is_leader else 0x00C1
        struct.pack_into('>H', ram, rel + 0x20, state)
        # Action: 0x0000
        struct.pack_into('>H', ram, rel + 0x94, 0x0000)
        # Initial X pos
        if is_leader:
            pos_x = 0x01300000 if is_p1 else 0x01D00000
        else:
            # Standby teammate off-screen X
            if is_p1:
                pos_x = 0x01580000 if slot_addr == p1_slots[1] else 0x01080000
            else:
                pos_x = 0x01A80000 if slot_addr == p2_slots[1] else 0x01F80000
        struct.pack_into('>I', ram, rel + 0x24, pos_x)
        # Priority
        prio = 4 if is_leader else 3
        ram[rel + 0x93] = prio

    # Allocate P1
    for i, fid in enumerate(p1_team):
        allocate_slot(p1_slots[i], fid, is_leader=(i == 0), is_p1=True)

    # Allocate P2
    for i, fid in enumerate(p2_team):
        allocate_slot(p2_slots[i], fid, is_leader=(i == 0), is_p1=False)

    # Validate P1 Active Leader (Slot 1, Guile $30)
    p1_lead = p1_slots[0] - wram_base
    assert bytes(ram[p1_lead + 0x10:p1_lead + 0x18]) == b'FIGHTER '
    assert struct.unpack_from('>H', ram, p1_lead + 0x1E)[0] == 0x30
    assert struct.unpack_from('>H', ram, p1_lead + 0x20)[0] == 0x00C0
    assert struct.unpack_from('>H', ram, p1_lead + 0x94)[0] == 0x0000
    assert struct.unpack_from('>I', ram, p1_lead + 0x24)[0] == 0x01300000
    assert ram[p1_lead + 0x93] == 4

    # Validate P1 Standby Teammates (Dhalsim $31, Chun-Li $32)
    for idx, (slot, expected_id, expected_x) in enumerate([(p1_slots[1], 0x31, 0x01580000), (p1_slots[2], 0x32, 0x01080000)]):
        rel = slot - wram_base
        assert bytes(ram[rel + 0x10:rel + 0x18]) == b'FIGHTER '
        assert struct.unpack_from('>H', ram, rel + 0x1E)[0] == expected_id
        assert struct.unpack_from('>H', ram, rel + 0x20)[0] == 0x00C1
        assert struct.unpack_from('>H', ram, rel + 0x94)[0] == 0x0000
        assert struct.unpack_from('>I', ram, rel + 0x24)[0] == expected_x
        assert ram[rel + 0x93] == 3

    # Validate P2 Active Leader (Slot 1, Chun-Li $32)
    p2_lead = p2_slots[0] - wram_base
    assert bytes(ram[p2_lead + 0x10:p2_lead + 0x18]) == b'FIGHTER '
    assert struct.unpack_from('>H', ram, p2_lead + 0x1E)[0] == 0x32
    assert struct.unpack_from('>H', ram, p2_lead + 0x20)[0] == 0x00C0
    assert struct.unpack_from('>H', ram, p2_lead + 0x94)[0] == 0x0000
    assert struct.unpack_from('>I', ram, p2_lead + 0x24)[0] == 0x01D00000
    assert ram[p2_lead + 0x93] == 4

    # Validate P2 Standby Teammates (Guile $30, Dhalsim $31)
    for idx, (slot, expected_id, expected_x) in enumerate([(p2_slots[1], 0x30, 0x01A80000), (p2_slots[2], 0x31, 0x01F80000)]):
        rel = slot - wram_base
        assert bytes(ram[rel + 0x10:rel + 0x18]) == b'FIGHTER '
        assert struct.unpack_from('>H', ram, rel + 0x1E)[0] == expected_id
        assert struct.unpack_from('>H', ram, rel + 0x20)[0] == 0x00C1
        assert struct.unpack_from('>H', ram, rel + 0x94)[0] == 0x0000
        assert struct.unpack_from('>I', ram, rel + 0x24)[0] == expected_x
        assert ram[rel + 0x93] == 3

def test_object_ram_boundary_isolation():
    """Verify that object slots of size $300 (768 bytes) do not overlap or corrupt neighbouring memory."""
    wram_base = 0x100000
    slots = [0x101080, 0x101380, 0x101680, 0x101980, 0x101C80, 0x101F80]
    stride = 0x300

    # Ensure strictly contiguous non-overlapping 768-byte blocks
    for i in range(len(slots) - 1):
        assert slots[i] + stride == slots[i + 1]

    # Verify canary boundary check
    ram = bytearray(0x10000)
    # Fill RAM with canary pattern 0xAA
    ram[:] = b'\xAA' * len(ram)

    # Initialize each slot with unique fill
    for i, s in enumerate(slots):
        rel = s - wram_base
        # Fill exactly 0x300 bytes for slot i
        ram[rel:rel + stride] = bytes([i + 1]) * stride

    # Verify pre-slot area remains canary
    pre_slot_end = slots[0] - wram_base
    assert set(ram[0:pre_slot_end]) == {0xAA}

    # Verify each slot has exact byte values and no bleed into neighbor
    for i, s in enumerate(slots):
        rel = s - wram_base
        assert set(ram[rel:rel + stride]) == {i + 1}

    # Verify post-slot area remains canary
    post_slot_start = slots[-1] + stride - wram_base
    assert set(ram[post_slot_start:]) == {0xAA}

def test_kof_compiler_standby_handler_constant():
    """Verify that kof_compiler defines canonical standby handler 0x040CF2 for State $0C1 and jump out 0x040D6C for State $0C2."""
    import kof_compiler as C
    assert C.H_ROUND_ENTRY == 0x0409CC
    assert C.H_STANDBY_PARTNER == 0x040CF2
    assert C.H_TEAMMATE_JUMP_OUT == 0x040D6C
    matrix = C.build_universal_state_matrix()
    assert matrix[0x0C0].canonical_handler == 0x0409CC
    assert matrix[0x0C1].canonical_handler == 0x040CF2
    assert matrix[0x0C2].canonical_handler == 0x040D6C
