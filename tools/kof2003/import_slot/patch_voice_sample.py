"""Patch imported voice sample into KOF 2003 ROMs (Ticket 11).

Implements the voice sample placement approved in Ticket 09 / sound-space-verification.md
and Wayfinder 27:
1. Extracts Guile's standing weak punch voice sample (1,792 bytes) from SVC V1 (offset 0x722900).
2. Installs the sample into the free tail of KOF 2003 V space: [$FFC000, $FFC700)
   (physical offset 0x7FC000 in 271-v2c.v2).
3. Configures the 6-byte descriptor in M1 program at $441C (Group 1, index 2):
   [0x70, 0xC0, 0xFF, 0xC6, 0xFF, 0xDA] (pages $FFC0-$FFC6).
4. Sets bit 5 in M1 byte $3F04 (0x0F -> 0x2F) to make Group 1 index 2 valid.
5. Maps 68000 sound table entry 0x16CC2 + 0x4D * 2 (offset 0x16D5C) to 0x1A02
   (sound command 0x1A, index 0x02).
6. Connects Guile's ($30) standing A far ($70) and close ($71) step 0 to sound word 0x404D.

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

# Sample parameters
SAMPLE_SIZE = 1792  # 7 pages of 256 bytes
SAMPLE_SVC_OFFSET = 0x722900
SAMPLE_SHA256 = 'b514db91a0452cb6350dbdff0890fe51db24ab5bf780724ced0847bdfc15b250'

# V tail placement: [$FFC000, $FFC700) in logical V space
# In 271-v2c.v2 (second 8 MiB), offset is 0xFFC000 - 0x800000 = 0x7FC000
V2_TAIL_OFFSET = 0x7FC000
V_START_PAGE = 0xFFC0
V_END_PAGE = 0xFFC6
V2_PADDING_BYTE = 0x08

# M1 Z80 program parameters
# Note on index selection:
# Group 1 indices 0, 1, 2, 3 are all virgin/unused in stock M1 (validity byte at $3F04 is 0x0F).
# In KOF 2003, the 68000 sound queue dispatch ($16C5E / $16A5A) drops bytes 0x00 and 0x01
# (0x00 is the queue padding/empty sentinel, 0x01 is the end-of-packet sentinel).
# Multi-byte sound commands sent via table 0x16CC2 must therefore use an argument >= 0x02.
# We use Group 1, index 2 (argument 0x02), enabled via bit 5 (0x20) at $3F04.
M1_VALIDITY_OFFSET = 0x3F04
M1_VALIDITY_BIT = 0x20  # bit 5 for index 2
M1_DESCRIPTOR_OFFSET = 0x441C  # Group 1, index 2 (0x4410 + 2 * 6)
M1_DESCRIPTOR_BYTES = bytes([0x70, 0xC0, 0xFF, 0xC6, 0xFF, 0xDA])

# 68000 sound mapping parameters
SOUND_TABLE_68K_BASE = 0x16CC2
SOUND_INDEX_68K = 0x4D
SOUND_CMD_68K = 0x1A02  # Command 0x1A (Group 1), index 0x02
SOUND_WORD_STEP = 0x404D  # 0x4000 | 0x4D: direct sound command for step script

# Guile action IDs
GUILE_FIGHTER_ID = 0x30
GUILE_ACTIONS = (0x70, 0x71)  # Standing A far, Standing A close


def check_inside_private(*paths):
    private = PRIVATE.resolve(strict=True)
    for p in paths:
        if not Path(p).resolve().is_relative_to(private):
            raise ValueError(f'Path {p} must be inside private/')


def extract_sample_from_svc_v1(v1_bytes: bytes) -> bytes:
    """Extract Guile's standing weak punch voice sample from SVC V1 ROM bytes."""
    if len(v1_bytes) < SAMPLE_SVC_OFFSET + SAMPLE_SIZE:
        raise ValueError(f'SVC V1 data too short: {len(v1_bytes)} bytes')
    sample = v1_bytes[SAMPLE_SVC_OFFSET:SAMPLE_SVC_OFFSET + SAMPLE_SIZE]
    actual_hash = hashlib.sha256(sample).hexdigest()
    if actual_hash != SAMPLE_SHA256:
        raise ValueError(f'Extracted sample hash mismatch: got {actual_hash}, expected {SAMPLE_SHA256}')
    return bytes(sample)


def patch_v2_tail(v2_bytes: bytes, sample: bytes) -> bytes:
    """Place sample at physical offset 0x7FC000 in 271-v2c.v2."""
    if len(sample) != SAMPLE_SIZE:
        raise ValueError(f'Sample size must be {SAMPLE_SIZE}, got {len(sample)}')
    if len(v2_bytes) < V2_TAIL_OFFSET + SAMPLE_SIZE:
        raise ValueError(f'V2 data too short: {len(v2_bytes)} bytes')

    data = bytearray(v2_bytes)
    current_tail = bytes(data[V2_TAIL_OFFSET:V2_TAIL_OFFSET + SAMPLE_SIZE])
    expected_pad = bytes([V2_PADDING_BYTE] * SAMPLE_SIZE)

    # Verify tail is either virgin padding or already patched with this exact sample
    if current_tail != expected_pad and current_tail != sample:
        raise ValueError('V2 tail is not free padding and does not match sample')

    data[V2_TAIL_OFFSET:V2_TAIL_OFFSET + SAMPLE_SIZE] = sample
    return bytes(data)


def patch_m1_program(m1_bytes: bytes) -> bytes:
    """Enable Group 1 index 0 in M1 program and install 6-byte descriptor at $4410."""
    if len(m1_bytes) < M1_DESCRIPTOR_OFFSET + 6:
        raise ValueError(f'M1 data too short: {len(m1_bytes)} bytes')

    data = bytearray(m1_bytes)
    # 1. Enable bit 7 in validity byte at $3F04
    data[M1_VALIDITY_OFFSET] |= M1_VALIDITY_BIT

    # 2. Write 6-byte descriptor at $4410
    data[M1_DESCRIPTOR_OFFSET:M1_DESCRIPTOR_OFFSET + 6] = M1_DESCRIPTOR_BYTES
    return bytes(data)


def patch_68k_sound_table(pd_bytes: bytes) -> bytes:
    """Map sound index 0x4D in 68000 sound table ($16CC2) to command 0x1A00."""
    offset = SOUND_TABLE_68K_BASE + SOUND_INDEX_68K * 2
    if len(pd_bytes) < offset + 2:
        raise ValueError(f'PD data too short: {len(pd_bytes)} bytes')

    data = bytearray(pd_bytes)
    current_word = int.from_bytes(data[offset:offset + 2], 'big')
    if current_word != 0 and current_word != SOUND_CMD_68K:
        raise ValueError(f'Sound table entry at index 0x{SOUND_INDEX_68K:X} is not free: 0x{current_word:04X}')

    data[offset:offset + 2] = SOUND_CMD_68K.to_bytes(2, 'big')
    return bytes(data)


def patch_guile_standing_punch_steps(pd_bytes: bytes, fighter_id: int = GUILE_FIGHTER_ID) -> bytes:
    """Set step 0 sound word to 0x404D for Guile's actions $70 and $71."""
    data = bytearray(pd_bytes)
    dir_entry_offset = S.STEP_DIRECTORIES + 4 * fighter_id
    if len(data) < dir_entry_offset + 4:
        raise ValueError('PD data too short for step directories')

    step_dir = S.STEP_DIRECTORIES + S.long(data, dir_entry_offset)
    count = S.word(data, step_dir)

    for action in GUILE_ACTIONS:
        if action >= count:
            raise ValueError(f'Action 0x{action:02X} beyond script directory count {count}')
        action_offset = step_dir + 2 * S.word(data, step_dir + 2 * action)
        step0 = S.decode_step(data, action_offset)
        if not (step0['control_b'] & 0x80):
            raise ValueError(f'Action 0x{action:02X} step 0 does not have sound flag set')

        # Find sound word offset in step 0
        raw = data[step0['at']:step0['end']]
        old_sound = step0['sound']
        if old_sound is None:
            raise ValueError(f'Action 0x{action:02X} step 0 sound is None')
        old_bytes = old_sound.to_bytes(2, 'big')
        idx = raw.find(old_bytes)
        if idx == -1:
            raise ValueError(f'Cannot find sound word 0x{old_sound:04X} in step 0 bytes')

        data[step0['at'] + idx:step0['at'] + idx + 2] = SOUND_WORD_STEP.to_bytes(2, 'big')

    return bytes(data)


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

    # 1. Extract sample
    svc_v1 = svc_v1_path.read_bytes()
    sample = extract_sample_from_svc_v1(svc_v1)

    # 2. Patch V2 tail
    v2_data = v2_path.read_bytes()
    patched_v2 = patch_v2_tail(v2_data, sample)
    v2_path.write_bytes(patched_v2)

    # 3. Patch M1 program
    m1_data = m1_path.read_bytes()
    patched_m1 = patch_m1_program(m1_data)
    m1_path.write_bytes(patched_m1)

    # 4. Patch PD (sound table mapping and Guile step scripts)
    pd_data = pd_path.read_bytes()
    patched_pd = patch_68k_sound_table(pd_data)
    patched_pd = patch_guile_standing_punch_steps(patched_pd)
    pd_path.write_bytes(patched_pd)

    return {
        'sample_bytes': len(sample),
        'sample_sha256': hashlib.sha256(sample).hexdigest(),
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
        print('Voice sample successfully patched:')
        print(f"  Sample size: {res['sample_bytes']} bytes (SHA-256: {res['sample_sha256']})")
        print(f"  271-v2c.v2 SHA-256: {res['v2_sha256']}")
        print(f"  271-m1c.m1 SHA-256: {res['m1_sha256']}")
        print(f"  271-pd.bin SHA-256: {res['pd_sha256']}")
    except Exception as e:
        print(f'Error patching voice sample: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
