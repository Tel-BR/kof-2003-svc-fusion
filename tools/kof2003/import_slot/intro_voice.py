"""Install one imported fighter's round-intro voice on the stock sound path (pre-fight intro, ticket 04).

    py -3 intro_voice.py ROMS_DIR SVC_PORT_DIR [--voice guile]

writes, in ROMS_DIR (under private/), exactly three things for the declared voice:

1. the SVC sample, whole and page-aligned, at its declared Route B pages in 271-v2c.v2;
2. its M1 sample row (KOF page numbers, with the SVC row's own priority and level byte)
   and the row's validity bit; the row index travels as the driver command's argument
   byte, so indices the driver's NMI treats as commands ($00, $01, $03) are refused;
3. the 68000 sound-table position that turns the step-script word into the driver command.

Nothing else changes: the sound driver program, the announcer, other rows and other
positions stay as they are. The step script triggers the voice with `sound_word`, compiled
from the SVC animation's own sound command (guile_round.py, `--voice`).

Refusals keep the stock sound intact: the pages must be outside every row the driver can
read (the ten sample tables, research 05 of the special-ops-trio map; disabled ADPCM-B
whole-V fillers are the documented condition S), and the M1 row and 68000 position must be
the stock empty ones or already this voice. Installing twice gives identical files.

Hard rule of AGENTS.md: this file holds addresses, page numbers, sizes and hashes only.
"""
import argparse
import hashlib
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = ROOT / 'private'

# KOF 2003 M1 sound driver (research 05, special-ops-trio map).
TABLE_DIRECTORY = 0x2E0E      # ten sample-table bases: groups 0-7 (6-byte rows), 8 (11), 9 ADPCM-B (13)
VALIDITY_DIRECTORY = 0x2E22   # ten validity maps, bit 7 of byte 0 = row 0
TABLE_BASES = (0x3FE4, 0x4410, 0x49B0, 0x4E6C, 0x540C, 0x59AC, 0x5F4C, 0x64EC, 0x6AAC, 0x751C)
VALIDITY_MAPS = (0x3EE4, 0x3F04, 0x3F24, 0x3F44, 0x3F64, 0x3F84, 0x3FA4, 0x3FC4, 0x6A8C, 0x74FC)
ROW_SIZES = (6,) * 8 + (11, 13)
ADPCM_B_GROUP, ADPCM_B_ROWS = 9, 45
GROUP_COMMANDS = {1: 0x1A}    # driver command byte that selects the group (index follows)
# The NMI at $0066 takes $00 (ignored), $03 (driver reset, $0DC9) and, unless the main loop
# is already waiting for an argument ($FDBA), $01 ($0DBB) as commands of its own. A row
# index with one of these values can arrive as that command instead of as the argument:
# ticket 04 traced index 1 silencing the voice and replacing the round-start music and
# announcer calls.
INTERCEPTED_ARGUMENTS = (0x00, 0x01, 0x03)

SOUND_TABLE = 0x16CC2         # 68000 request index -> driver command word
REQUEST_FLAGS = 0x4000        # step-script word for the direct table path
V2_FIRST_PAGE = 0x8000        # 271-v2c.v2 holds V pages $8000-$FFFF


def word_le(data, at):
    return data[at] | data[at + 1] << 8


@dataclass(frozen=True)
class IntroVoice:
    fighter: str
    slot: int
    svc_offset: int       # in SVC 269-v1.v1, which is V page 0 onwards
    size: int
    sha256: str
    svc_descriptor: int   # the SVC M1 row that plays this sample
    svc_word: int         # SVC animation sound command row
    first_page: int       # KOF V page of the placed sample
    group: int
    index: int
    request: int          # 68000 sound-table index

    @property
    def last_page(self):
        return self.first_page + self.size // 256 - 1

    @property
    def sound_word(self):
        return REQUEST_FLAGS | self.request

    @property
    def command(self):
        return GROUP_COMMANDS[self.group] << 8 | self.index


# Guile's round-start voice (+10, SVC row $09CA, animation 348; confirmed by ear in
# guile-adelheid ticket 33) in Route B Run 61, `$CDAA00`-`$CDC6FF`, M1 group 1 row 2.
GUILE = IntroVoice(
    fighter='Guile', slot=0x30, svc_offset=0x52C900, size=7424,
    sha256='0f4ac786ea212f9d737aebb91c49e34ab798192634ab8249bd15dcb9f09c8b8f',
    svc_descriptor=0x5BCE, svc_word=0x09CA, first_page=0xCDAA, group=1, index=2, request=0x4F)
# Chun-Li's +9, Route B Run 59. Guile keeps Run 61 and his driver row.
CHUNLI = IntroVoice(
    fighter='Chun-Li', slot=0x32, svc_offset=0x51BB00, size=31 * 256,
    sha256='12d0222de765753ca9bf893c7b30b075483ee4c5e95eb724b9ea63c5499311ac',
    svc_descriptor=0x5B1A, svc_word=0x0979, first_page=0xCAAB, group=1, index=0x2E, request=0x50)
VOICES = {'guile': GUILE, 'chunli': CHUNLI}


def row_count(m1, group):
    bases = [word_le(m1, TABLE_DIRECTORY + 2 * g) for g in range(10)]
    if group == ADPCM_B_GROUP:
        return ADPCM_B_ROWS
    end = bases[group + 1] if group < 7 else word_le(m1, VALIDITY_DIRECTORY + 2 * (group + 1))
    return (end - bases[group]) // ROW_SIZES[group]


def _validity(m1, group, row):
    """Address of the row's validity byte and its bit (bit 7 of byte 0 is row 0)."""
    return word_le(m1, VALIDITY_DIRECTORY + 2 * group) + row // 8, 0x80 >> row % 8


def _enabled(m1, group, row):
    at, bit = _validity(m1, group, row)
    return bool(m1[at] & bit)


def _rows(m1):
    for group in range(10):
        base = word_le(m1, TABLE_DIRECTORY + 2 * group)
        for row in range(row_count(m1, group)):
            at = base + ROW_SIZES[group] * row
            yield group, row, at, word_le(m1, at + 1), word_le(m1, at + 3)


def _descriptor(voice, svc_m1):
    row = svc_m1[voice.svc_descriptor:voice.svc_descriptor + 6]
    first = voice.svc_offset >> 8
    if word_le(row, 1) != first or word_le(row, 3) != first + voice.last_page - voice.first_page:
        raise ValueError(f'SVC descriptor at ${voice.svc_descriptor:04X} does not play the declared sample')
    return bytes([row[0]]) + voice.first_page.to_bytes(2, 'little') \
        + voice.last_page.to_bytes(2, 'little') + bytes([row[5]])


def install(roms, svc_v1, svc_m1, voice):
    """Return a copy of `roms` (file name -> bytes) with the voice installed."""
    if voice.size % 256 or voice.first_page < V2_FIRST_PAGE or voice.last_page > 0xFFFF:
        raise ValueError('the voice must be whole pages inside 271-v2c.v2')
    if voice.group not in GROUP_COMMANDS:
        raise ValueError(f'no driver command is known for group {voice.group}')
    if voice.index in INTERCEPTED_ARGUMENTS:
        raise ValueError(f'row {voice.index} would send argument ${voice.index:02X}, which the driver NMI '
                         'can take as a command')
    sample = svc_v1[voice.svc_offset:voice.svc_offset + voice.size]
    if hashlib.sha256(sample).hexdigest() != voice.sha256:
        raise ValueError(f'{voice.fighter} sample SHA-256 does not match the declaration')
    descriptor = _descriptor(voice, svc_m1)

    m1 = bytearray(roms['271-m1c.m1'])
    target = word_le(m1, TABLE_DIRECTORY + 2 * voice.group) + ROW_SIZES[voice.group] * voice.index
    validity, bit = _validity(m1, voice.group, voice.index)
    ours = m1[target:target + 6] == descriptor and m1[validity] & bit
    stock_empty = word_le(m1, target + 1) == 0 and word_le(m1, target + 3) == 0 and not m1[validity] & bit
    if not (ours or stock_empty):
        raise ValueError(f'M1 group {voice.group} row {voice.index} is in use')
    for group, row, at, start, end in _rows(m1):
        if at == target or (group == ADPCM_B_GROUP and not _enabled(m1, group, row)):
            continue
        low, high = (start, end) if start <= end else (0, 0xFFFF)
        if low <= voice.last_page and voice.first_page <= high:
            raise ValueError(f'group {group} row {row} reads pages ${low:04X}-${high:04X}')
    m1[target:target + 6] = descriptor
    m1[validity] |= bit

    pd = bytearray(roms['271-pd.bin'])
    position = SOUND_TABLE + 2 * voice.request
    current = int.from_bytes(pd[position:position + 2], 'big')
    if current not in (0, voice.command):
        raise ValueError(f'68000 sound position ${voice.request:02X} is in use (${current:04X})')
    pd[position:position + 2] = voice.command.to_bytes(2, 'big')

    v2 = bytearray(roms['271-v2c.v2'])
    at = (voice.first_page - V2_FIRST_PAGE) * 256
    v2[at:at + voice.size] = sample

    return {**roms, '271-m1c.m1': bytes(m1), '271-pd.bin': bytes(pd), '271-v2c.v2': bytes(v2)}


def install_candidate(roms_dir, svc_dir, voice):
    roms_dir, svc_dir = Path(roms_dir), Path(svc_dir)
    private = PRIVATE.resolve(strict=True)
    if not all(p.resolve().is_relative_to(private) for p in (roms_dir, svc_dir)):
        raise ValueError('ROM and SVC directories must be inside private/')
    names = ('271-m1c.m1', '271-v2c.v2', '271-pd.bin')
    roms = {name: (roms_dir / name).read_bytes() for name in names}
    result = install(roms, (svc_dir / '269-v1.v1').read_bytes(), (svc_dir / '269-m1.m1').read_bytes(), voice)
    for name in names:
        if result[name] != roms[name]:
            path = roms_dir / name
            if path.stat().st_nlink > 1:  # never write through a hard link shared with another candidate
                path.unlink()
            path.write_bytes(result[name])
    return {name: hashlib.sha256(result[name]).hexdigest() for name in names}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('roms_dir', type=Path)
    parser.add_argument('svc_dir', type=Path)
    parser.add_argument('--voice', choices=sorted(VOICES), default='guile')
    args = parser.parse_args()
    try:
        digests = install_candidate(args.roms_dir, args.svc_dir, VOICES[args.voice])
    except (OSError, ValueError) as error:
        print(f'Cannot install the intro voice: {error}', file=sys.stderr)
        return 1
    for name, digest in digests.items():
        print(f'{name}\t{digest}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
