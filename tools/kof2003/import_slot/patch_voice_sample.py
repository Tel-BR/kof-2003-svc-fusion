"""Patch imported voice samples into KOF 2003 ROMs (Tickets 11 and 12).

Implements the voice sample placement approved in Ticket 09 / sound-space-verification.md,
Wayfinder 27, and Ticket 12:
1. Extracts Guile's standing weak punch voice sample (1,792 bytes) from SVC V1 (offset 0x722900).
2. Extracts Guile's Guard Cancel attack voice sample (2,048 bytes) from SVC V1 (offset 0x724A00).
3. Installs both samples into the free tail of KOF 2003 V space:
   - Voice 1: [$FFC000, $FFC700) (physical offset 0x7FC000 in 271-v2c.v2)
   - Voice 2: [$FFC700, $FFCF00) (physical offset 0x7FC700 in 271-v2c.v2)
   - Free tail remaining: [$FFCF00, $1000000) (12,544 bytes free)
4. Configures M1 Z80 program descriptors:
   - Voice 1: Group 1, index 2 at $441C [0x70, 0xC0, 0xFF, 0xC6, 0xFF, 0xDA]
   - Voice 2: Group 1, index 3 at $4422 [0x70, 0xC7, 0xFF, 0xCE, 0xFF, 0xDA]
5. Sets validity bits in M1 byte $3F04 (0x0F -> 0x3F):
   - Bit 5 (0x20) for index 2
   - Bit 4 (0x10) for index 3
6. Maps 68000 sound table entries (0x16CC2 + index * 2):
   - Entry 0x4D (offset 0x16D5C): 0x1A02 (Group 1, index 0x02)
   - Entry 0x4E (offset 0x16D5E): 0x1A03 (Group 1, index 0x03)
7. Connects Guile's ($30) action step 0 sound words:
   - Standing A far ($70) and close ($71): 0x404D
   - Guard Cancel attack ($83): 0x404E (replacing stand-in 0x7101)

Hard rule of AGENTS.md:
This script contains only addresses, offsets, sizes, counts and hashes.
No game bytes, ROM dumps, or audio assets are stored in tracked git files.
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = ROOT / 'private'
sys.path.insert(0, str(Path(__file__).resolve().parent))

import svc_solo_slice as S  # noqa: E402

# Sample 1: Guile standing weak punch voice (Ticket 11)
VOICE1_NAME = 'standing light punch'
VOICE1_SIZE = 1792  # 7 pages of 256 bytes
VOICE1_SVC_OFFSET = 0x722900
VOICE1_SHA256 = 'b514db91a0452cb6350dbdff0890fe51db24ab5bf780724ced0847bdfc15b250'
VOICE1_V2_OFFSET = 0x7FC000  # [$FFC000, $FFC700)
VOICE1_START_PAGE = 0xFFC0
VOICE1_END_PAGE = 0xFFC6
VOICE1_M1_VALIDITY_BIT = 0x20  # bit 5 for Group 1, index 2
VOICE1_M1_DESCRIPTOR_OFFSET = 0x441C  # Group 1, index 2 (0x4410 + 2 * 6)
VOICE1_M1_DESCRIPTOR_BYTES = bytes([0x70, 0xC0, 0xFF, 0xC6, 0xFF, 0xDA])
VOICE1_SOUND_INDEX_68K = 0x4D
VOICE1_SOUND_CMD_68K = 0x1A02  # Command 0x1A (Group 1), index 0x02
VOICE1_SOUND_WORD_STEP = 0x404D  # 0x4000 | 0x4D
VOICE1_ACTIONS = (0x70, 0x71)  # Standing A far, Standing A close

# Sample 2: Guile Guard Cancel attack voice (Ticket 12)
VOICE2_NAME = 'guard cancel attack'
VOICE2_SIZE = 2048  # 8 pages of 256 bytes
VOICE2_SVC_OFFSET = 0x724A00
VOICE2_SHA256 = 'acde6185776f24fa28d7bd623540ce28c4ce36360f17334b6acfadf6ea86d1cb'
VOICE2_V2_OFFSET = 0x7FC700  # [$FFC700, $FFCF00)
VOICE2_START_PAGE = 0xFFC7
VOICE2_END_PAGE = 0xFFCE
VOICE2_M1_VALIDITY_BIT = 0x10  # bit 4 for Group 1, index 3
VOICE2_M1_DESCRIPTOR_OFFSET = 0x4422  # Group 1, index 3 (0x4410 + 3 * 6)
VOICE2_M1_DESCRIPTOR_BYTES = bytes([0x70, 0xC7, 0xFF, 0xCE, 0xFF, 0xDA])
VOICE2_SOUND_INDEX_68K = 0x4E
VOICE2_SOUND_CMD_68K = 0x1A03  # Command 0x1A (Group 1), index 0x03
VOICE2_SOUND_WORD_STEP = 0x404E  # 0x4000 | 0x4E
VOICE2_ACTIONS = (0x83,)  # Guard Cancel attack (CD counter)

# Sample 3: Guile round-start intro voice +10 (anim 348, Ticket 04)
# Allocated within Route B safe Run 61: [$CDAA00, $CDC700) (29 pages, 7,424 bytes)
VOICE3_NAME = 'round-start intro voice'
VOICE3_SIZE = 7424  # 29 pages of 256 bytes
VOICE3_SVC_OFFSET = 0x52C900
VOICE3_SHA256 = '0f4ac786ea212f9d737aebb91c49e34ab798192634ab8249bd15dcb9f09c8b8f'
VOICE3_V2_OFFSET = 0x4DAA00  # 0xCDAA00 - 0x800000 physical offset in 271-v2c.v2
VOICE3_START_PAGE = 0xCDAA
VOICE3_END_PAGE = 0xCDC6
VOICE3_M1_VALIDITY_BIT = 0x40  # bit 6 for Group 1, index 1
VOICE3_M1_DESCRIPTOR_OFFSET = 0x4416  # Group 1, index 1 (0x4410 + 1 * 6)
VOICE3_M1_DESCRIPTOR_BYTES = bytes([0x70, 0xAA, 0xCD, 0xC6, 0xCD, 0xDA])
VOICE3_SOUND_INDEX_68K = 0x4F
VOICE3_SOUND_CMD_68K = 0x1A01  # Command 0x1A (Group 1), index 0x01
VOICE3_SOUND_WORD_STEP = 0x404F  # 0x4000 | 0x4F
VOICE3_ACTIONS = (0x370,)  # State $0C0 round intro (anim 348)

# Route B Safe Pages & Trio Intro Budget
ROUTE_B_SAFE_PAGES = 269  # Total safe unreferenced pages under Condition S (research 05)
ROUTE_B_SAFE_BYTES = ROUTE_B_SAFE_PAGES * 256  # 68,864 bytes
ROUTE_B_TRIO_BUDGET_PAGES = 131  # Budget reserved for trio intro voices (ticket 12)
ROUTE_B_TRIO_BUDGET_BYTES = ROUTE_B_TRIO_BUDGET_PAGES * 256  # 33,536 bytes
ROUTE_B_RUN61_START = 0xCDAA00
ROUTE_B_RUN61_END = 0xCDC700
ROUTE_B_RUN61_PAGES = 29
ROUTE_B_RUN61_BYTES = 7424

# V tail constants
V_TAIL_START = 0xFFC000
V_TAIL_TOTAL_SIZE = 16384  # 16 KiB ([$FFC000, $1000000))
V_TAIL_USED_SIZE = VOICE1_SIZE + VOICE2_SIZE  # 3,840 bytes
V_TAIL_REMAINING_SIZE = V_TAIL_TOTAL_SIZE - V_TAIL_USED_SIZE  # 12,544 bytes
V2_PADDING_BYTE = 0x08

# Z80 NMI argument pass-through fix:
# In stock M1 at $0081: 'fe 03 ca c9 0d' (cp $03; jp z, $0DC9) unconditionally
# triggers driver reset on byte 0x03 before checking ($fdba) (argument expected).
# Moving the ($fdba) != 0 check ahead of 'cp $03' allows argument 0x03 to enter
# the queue without interfering with the global reset command when idle.
M1_NMI_FIX_OFFSET = 0x0081
M1_NMI_OLD_BYTES = bytes.fromhex('fe03cac90d573abafdb77a2005fe01cabb0d')
M1_NMI_NEW_BYTES = bytes.fromhex('573abafdb77a200afe03cac90dfe01cabb0d')

# Backwards compatibility aliases for Ticket 11
SAMPLE_SIZE = VOICE1_SIZE
SAMPLE_SVC_OFFSET = VOICE1_SVC_OFFSET
SAMPLE_SHA256 = VOICE1_SHA256
V2_TAIL_OFFSET = VOICE1_V2_OFFSET
V_START_PAGE = VOICE1_START_PAGE
V_END_PAGE = VOICE1_END_PAGE
M1_VALIDITY_OFFSET = 0x3F04
M1_VALIDITY_BIT = VOICE1_M1_VALIDITY_BIT
M1_DESCRIPTOR_OFFSET = VOICE1_M1_DESCRIPTOR_OFFSET
M1_DESCRIPTOR_BYTES = VOICE1_M1_DESCRIPTOR_BYTES
SOUND_TABLE_68K_BASE = 0x16CC2
SOUND_INDEX_68K = VOICE1_SOUND_INDEX_68K
SOUND_CMD_68K = VOICE1_SOUND_CMD_68K
SOUND_WORD_STEP = VOICE1_SOUND_WORD_STEP
GUILE_FIGHTER_ID = 0x30
GUILE_ACTIONS = VOICE1_ACTIONS


def check_inside_private(*paths):
    private = PRIVATE.resolve(strict=True)
    for p in paths:
        if not Path(p).resolve().is_relative_to(private):
            raise ValueError(f'Path {p} must be inside private/')


def extract_sample_from_svc_v1(v1_bytes: bytes, offset: int = VOICE1_SVC_OFFSET,
                               size: int = VOICE1_SIZE, expected_hash: str = VOICE1_SHA256) -> bytes:
    """Extract a voice sample from SVC V1 ROM bytes and verify its SHA-256."""
    if len(v1_bytes) < offset + size:
        raise ValueError(f'SVC V1 data too short: {len(v1_bytes)} bytes')
    sample = v1_bytes[offset:offset + size]
    actual_hash = hashlib.sha256(sample).hexdigest()
    if actual_hash != expected_hash:
        raise ValueError(f'Extracted sample hash mismatch: got {actual_hash}, expected {expected_hash}')
    return bytes(sample)


def patch_v2_tail(v2_bytes: bytes, sample: bytes, offset: int = V2_TAIL_OFFSET) -> bytes:
    """Place sample at physical offset in 271-v2c.v2."""
    if len(v2_bytes) < offset + len(sample):
        raise ValueError(f'V2 data too short: {len(v2_bytes)} bytes')

    data = bytearray(v2_bytes)
    current_tail = bytes(data[offset:offset + len(sample)])
    expected_pad = bytes([V2_PADDING_BYTE] * len(sample))

    # Verify tail is either virgin padding or already patched with this exact sample
    if current_tail != expected_pad and current_tail != sample:
        raise ValueError('V2 tail is not free padding and does not match sample')

    data[offset:offset + len(sample)] = sample
    return bytes(data)


def patch_v2_sample(v2_bytes: bytes, sample: bytes, offset: int = VOICE3_V2_OFFSET) -> bytes:
    """Place sample at physical offset in 271-v2c.v2 (e.g. Route B safe pages)."""
    if len(v2_bytes) < offset + len(sample):
        raise ValueError(f'V2 data too short: {len(v2_bytes)} bytes')

    data = bytearray(v2_bytes)
    data[offset:offset + len(sample)] = sample
    return bytes(data)


def patch_m1_program(m1_bytes: bytes) -> bytes:
    """Enable Group 1 indices 1, 2 and 3 in M1 program and install descriptors at $4416, $441C and $4422."""
    if len(m1_bytes) < VOICE2_M1_DESCRIPTOR_OFFSET + 6:
        raise ValueError(f'M1 data too short: {len(m1_bytes)} bytes')

    data = bytearray(m1_bytes)
    # Enable bit 6 (index 1), bit 5 (index 2) and bit 4 (index 3) at $3F04
    data[M1_VALIDITY_OFFSET] |= (VOICE1_M1_VALIDITY_BIT | VOICE2_M1_VALIDITY_BIT | VOICE3_M1_VALIDITY_BIT)

    # Write descriptor 3 at $4416 (Group 1, index 1)
    data[VOICE3_M1_DESCRIPTOR_OFFSET:VOICE3_M1_DESCRIPTOR_OFFSET + 6] = VOICE3_M1_DESCRIPTOR_BYTES
    # Write descriptor 1 at $441C (Group 1, index 2)
    data[VOICE1_M1_DESCRIPTOR_OFFSET:VOICE1_M1_DESCRIPTOR_OFFSET + 6] = VOICE1_M1_DESCRIPTOR_BYTES
    # Write descriptor 2 at $4422 (Group 1, index 3)
    data[VOICE2_M1_DESCRIPTOR_OFFSET:VOICE2_M1_DESCRIPTOR_OFFSET + 6] = VOICE2_M1_DESCRIPTOR_BYTES

    # Install Z80 NMI argument pass-through fix if present in stock form
    nmi_slice = bytes(data[M1_NMI_FIX_OFFSET:M1_NMI_FIX_OFFSET + len(M1_NMI_OLD_BYTES)])
    if nmi_slice == M1_NMI_OLD_BYTES:
        data[M1_NMI_FIX_OFFSET:M1_NMI_FIX_OFFSET + len(M1_NMI_NEW_BYTES)] = M1_NMI_NEW_BYTES
    elif nmi_slice != M1_NMI_NEW_BYTES:
        raise ValueError('M1 NMI handler does not match expected stock or patched bytes')

    return bytes(data)


def patch_68k_sound_table(pd_bytes: bytes) -> bytes:
    """Map sound indices 0x4D, 0x4E, and 0x4F in 68000 sound table ($16CC2)."""
    data = bytearray(pd_bytes)
    for idx, cmd in [(VOICE1_SOUND_INDEX_68K, VOICE1_SOUND_CMD_68K),
                     (VOICE2_SOUND_INDEX_68K, VOICE2_SOUND_CMD_68K),
                     (VOICE3_SOUND_INDEX_68K, VOICE3_SOUND_CMD_68K)]:
        offset = SOUND_TABLE_68K_BASE + idx * 2
        if len(data) < offset + 2:
            raise ValueError(f'PD data too short: {len(data)} bytes')

        current_word = int.from_bytes(data[offset:offset + 2], 'big')
        if current_word != 0 and current_word != cmd:
            raise ValueError(f'Sound table entry at index 0x{idx:02X} is not free: 0x{current_word:04X}')

        data[offset:offset + 2] = cmd.to_bytes(2, 'big')
    return bytes(data)


def patch_guile_action_step_sounds(pd_bytes: bytes, fighter_id: int = GUILE_FIGHTER_ID) -> bytes:
    """Set step 0 sound word for Guile's actions (0x70/0x71 -> 0x404D, 0x83 -> 0x404E)."""
    data = bytearray(pd_bytes)
    dir_entry_offset = S.STEP_DIRECTORIES + 4 * fighter_id
    if len(data) < dir_entry_offset + 4:
        raise ValueError('PD data too short for step directories')

    step_dir = S.STEP_DIRECTORIES + S.long(data, dir_entry_offset)
    count = S.word(data, step_dir)

    actions_to_patch = [
        (VOICE1_ACTIONS, VOICE1_SOUND_WORD_STEP),
        (VOICE2_ACTIONS, VOICE2_SOUND_WORD_STEP),
    ]

    for actions, target_sound_word in actions_to_patch:
        for action in actions:
            if action >= count:
                raise ValueError(f'Action 0x{action:02X} beyond script directory count {count}')
            action_offset = step_dir + 2 * S.word(data, step_dir + 2 * action)
            step0 = S.decode_step(data, action_offset)
            if not (step0['control_b'] & 0x80):
                raise ValueError(f'Action 0x{action:02X} step 0 does not have sound flag set')

            old_sound = step0['sound']
            if old_sound is None:
                raise ValueError(f'Action 0x{action:02X} step 0 sound is None')
            if old_sound == target_sound_word:
                continue

            raw = data[step0['at']:step0['end']]
            old_bytes = old_sound.to_bytes(2, 'big')
            idx = raw.find(old_bytes)
            if idx == -1:
                raise ValueError(f'Cannot find sound word 0x{old_sound:04X} in step 0 bytes')

            data[step0['at'] + idx:step0['at'] + idx + 2] = target_sound_word.to_bytes(2, 'big')

    return bytes(data)


# Backward compatibility alias
patch_guile_standing_punch_steps = patch_guile_action_step_sounds


def patch_candidate_roms(roms_dir: Path, svc_v1_path: Path):
    """Patch 271-v2c.v2, 271-m1c.m1, and 271-pd.bin in-place within candidate roms dir."""
    roms_dir = Path(roms_dir)
    svc_v1_path = Path(svc_v1_path)
    check_inside_private(roms_dir, svc_v1_path)

    v2_path = roms_dir / '271-v2c.v2'
    m1_path = roms_dir / '271-m1c.m1'
    pd_path = roms_dir / '271-pd.bin'

    if not v2_path.exists():
        raise FileNotFoundError(f'Missing ROM: {v2_path}')
    if not m1_path.exists():
        raise FileNotFoundError(f'Missing ROM: {m1_path}')
    if not pd_path.exists():
        raise FileNotFoundError(f'Missing ROM: {pd_path}')

    svc_v1 = svc_v1_path.read_bytes()

    # 1. Extract samples
    sample1 = extract_sample_from_svc_v1(svc_v1, VOICE1_SVC_OFFSET, VOICE1_SIZE, VOICE1_SHA256)
    sample2 = extract_sample_from_svc_v1(svc_v1, VOICE2_SVC_OFFSET, VOICE2_SIZE, VOICE2_SHA256)
    sample3 = extract_sample_from_svc_v1(svc_v1, VOICE3_SVC_OFFSET, VOICE3_SIZE, VOICE3_SHA256)

    # 2. Patch V2 tail (Voice 1 & 2) and safe pages (Voice 3)
    v2_data = v2_path.read_bytes()
    patched_v2 = patch_v2_tail(v2_data, sample1, VOICE1_V2_OFFSET)
    patched_v2 = patch_v2_tail(patched_v2, sample2, VOICE2_V2_OFFSET)
    patched_v2 = patch_v2_sample(patched_v2, sample3, VOICE3_V2_OFFSET)
    v2_path.write_bytes(patched_v2)

    # 3. Patch M1 program
    m1_data = m1_path.read_bytes()
    patched_m1 = patch_m1_program(m1_data)
    m1_path.write_bytes(patched_m1)

    # 4. Patch PD (sound table mapping and Guile step scripts)
    pd_data = pd_path.read_bytes()
    patched_pd = patch_68k_sound_table(pd_data)
    patched_pd = patch_guile_action_step_sounds(patched_pd)
    pd_path.write_bytes(patched_pd)

    return {
        'voice1_bytes': len(sample1),
        'voice1_sha256': hashlib.sha256(sample1).hexdigest(),
        'voice2_bytes': len(sample2),
        'voice2_sha256': hashlib.sha256(sample2).hexdigest(),
        'voice3_bytes': len(sample3),
        'voice3_sha256': hashlib.sha256(sample3).hexdigest(),
        'total_placed_bytes': len(sample1) + len(sample2) + len(sample3),
        'remaining_tail_bytes': V_TAIL_REMAINING_SIZE,
        'v2_sha256': hashlib.sha256(patched_v2).hexdigest(),
        'm1_sha256': hashlib.sha256(patched_m1).hexdigest(),
        'pd_sha256': hashlib.sha256(patched_pd).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('roms_dir', type=Path, help='Candidate ROMs directory (under private/)')
    parser.add_argument('--svc-v1', type=Path,
                        default=PRIVATE / 'work/decryption-mame/results/svc-port/269-v1.v1',
                        help='SVC V1 ROM path (under private/)')
    args = parser.parse_args()

    try:
        res = patch_candidate_roms(args.roms_dir, args.svc_v1)
        print('Voice samples successfully patched:')
        print(f"  Voice 1 (standing punch): {res['voice1_bytes']} bytes (SHA-256: {res['voice1_sha256']})")
        print(f"  Voice 2 (Guard Cancel): {res['voice2_bytes']} bytes (SHA-256: {res['voice2_sha256']})")
        print(f"  Voice 3 (intro voice): {res['voice3_bytes']} bytes (SHA-256: {res['voice3_sha256']})")
        print(f"  Total placed: {res['total_placed_bytes']} bytes")
        print(f"  Free tail remaining: {res['remaining_tail_bytes']} bytes")
        print(f"  271-v2c.v2 SHA-256: {res['v2_sha256']}")
        print(f"  271-m1c.m1 SHA-256: {res['m1_sha256']}")
        print(f"  271-pd.bin SHA-256: {res['pd_sha256']}")
    except Exception as e:
        print(f'Error patching voice sample: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
