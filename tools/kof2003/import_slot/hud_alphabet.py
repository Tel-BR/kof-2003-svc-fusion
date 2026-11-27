"""Reusable HUD alphabet compiled from owner-supplied KOF 2003 files.

Glyph source coordinates are metadata. Extracted artwork exists only in memory.
"""
# Native fix-layer tiles use four 8-byte groups, each holding a pair of pixels.
_FIX_HALVES = (0x10, 0x18, 0x00, 0x08)


def _decode(srom, tile):
    data = srom[tile * 32:tile * 32 + 32]
    if len(data) != 32:
        raise ValueError("truncated S ROM")
    return [[(data[base + y] >> (4 * (x & 1))) & 15
             for half, base in enumerate(_FIX_HALVES)
             for x in (2 * half, 2 * half + 1)] for y in range(8)]


def encode_tile(pixels):
    data = bytearray(32)
    for y in range(8):
        for half, base in enumerate(_FIX_HALVES):
            data[base + y] = pixels[y][2 * half] | (pixels[y][2 * half + 1] << 4)
    return bytes(data)


def _specimen(program, srom, code):
    directory = 0x6EA9E
    if len(program) < directory + code + 2:
        raise ValueError("truncated HUD directory")
    offset = directory + int.from_bytes(program[directory + code:directory + code + 2], "big")
    if offset >= len(program):
        raise ValueError("invalid HUD string pointer")
    count = program[offset]
    tile_codes = program[offset + 1:offset + 1 + count]
    if len(tile_codes) != count or not count:
        raise ValueError("invalid HUD string")
    rows = [[] for _ in range(8)]
    for tile_code in tile_codes:
        tile = _decode(srom, 0xC00 + tile_code)
        for row, data in zip(rows, tile):
            row.extend(data)
    used = [x for x in range(len(rows[0])) if any(row[x] for row in rows)]
    if not used:
        raise ValueError("empty HUD specimen")
    rows = [row[used[0]:used[-1] + 1] for row in rows]
    cuts = [x for x in range(len(rows[0])) if all(row[x] in (0, 10) for row in rows)]
    return [[row[a:b + 1] for row in rows] for a, b in zip(cuts, cuts[1:]) if b - a > 1]


def _compose(glyphs):
    rows = [[] for _ in range(8)]
    for glyph in glyphs:
        for y in range(8):
            if rows[y]:
                rows[y][-1] = rows[y][-1] or glyph[y][0]
                rows[y].extend(glyph[y][1:])
            else:
                rows[y].extend(glyph[y])
    return rows

GLYPH_SOURCES = {
    "A": (0x00, 0), "B": (0x20, 0), "C": (0x14, 0),
    "D": (0x02, 0), "E": (0x18, 1), "F": (0x0A, 3),
    "G": (0x1E, 0), "H": (0x00, 2), "I": (0x10, 3),
    "J": (0x08, 0), "K": (0x12, 0), "L": (0x18, 0),
    "M": (0x26, 0), "N": (0x18, 3), "O": (0x02, 2),
    "P": (0x3A, 3), "R": (0x0C, 0), "S": (0x00, 1),
    "T": (0x06, 0), "U": (0x02, 1), "W": (0x3A, 0),
    "X": (0x38, 2), "Y": (0x10, 0), "Z": (0x4A, 2),
}


def extract_alphabet(program: bytes, srom: bytes):
    """Construct a reusable alphabet from the native plates in memory."""
    cache = {}
    alphabet = {}
    for char, (code, index) in GLYPH_SOURCES.items():
        if code not in cache:
            cache[code] = _specimen(program, srom, code)
        if index >= len(cache[code]):
            raise ValueError(f"unavailable native HUD glyph {char}")
        alphabet[char] = cache[code][index]
    # Original art: an outlined bar, matching the native plate's palette.
    ink = next(pixel for row in alphabet["E"] for pixel in row if pixel not in (0, 10))
    alphabet["-"] = [[0] * 5 for _ in range(8)]
    alphabet["-"][3] = [10] * 5
    alphabet["-"][4] = [10, ink, ink, ink, 10]
    alphabet["-"][5] = [10] * 5
    return alphabet


def render_plate(alphabet, text: str, *, right_aligned: bool) -> list[bytes]:
    """Render a name from an extracted alphabet at the player's native edge."""
    if not text or set(text) - alphabet.keys():
        raise ValueError("unavailable HUD glyph")
    pixels = _compose([alphabet[c] for c in text])
    width = len(pixels[0])
    count = max(len(text), (width + 6 + 7) // 8)
    if not 2 <= count <= 7:
        raise ValueError("HUD name does not fit")
    left = count * 8 - 6 - width if right_aligned else 6
    padded = [[0] * left + row + [0] * (count * 8 - width - left) for row in pixels]
    return [encode_tile([row[8*i:8*i+8] for row in padded]) for i in range(count)]


def render_name(program: bytes, srom: bytes, text: str, alignment: str) -> list[bytes]:
    """Return fix tiles, aligned to the requested player's native edge."""
    if alignment not in ("left", "right"):
        raise ValueError("alignment must be left or right")
    return render_plate(extract_alphabet(program, srom), text, right_aligned=alignment == "right")
