"""Build the declared selection font once from owner-supplied native labels.

The declarations identify unique font glyphs, never recipes for imported names.
All extracted pixels remain runtime data. The hyphen is original project art.
"""
from __future__ import annotations

from collections.abc import Mapping

from PIL import Image
from selection_source import render_frame

# One declared glyph per letter, shared by all names and later rounds. Each entry
# identifies a native Group $2C font specimen (animation, ink x, ink width).
# These are alphabet-source metrics, not per-imported-name assembly recipes.
# Only coordinates and sizes are stored; pixels are read from private ROMs.
GLYPH_SOURCES = {
    "A": (0x2A, 44, 8), "B": (0x30, 20, 8), "C": (0x25, 30, 8),
    "D": (0x32, 28, 8), "E": (0x1D, 53, 8), "F": (0x28, 62, 8),
    "G": (0x2A, 35, 8), "H": (0x1D, 44, 8), "I": (0x24, 52, 2),
    "J": (0x1F, 38, 10), "K": (0x24, 43, 8), "L": (0x27, 31, 8),
    "M": (0x24, 55, 9), "N": (0x1D, 62, 9), "O": (0x21, 58, 8),
    "P": (0x38, 59, 8), "R": (0x21, 40, 8), "S": (0x1D, 35, 8),
    "T": (0x1E, 31, 8), "U": (0x23, 47, 8), "W": (0x38, 37, 9),
    "X": (0x37, 45, 8), "Y": (0x21, 49, 8), "Z": (0x3B, 46, 8),
}


def _word(data: bytes, offset: int, size: int = 2) -> int:
    if offset < 0 or offset + size > len(data):
        raise ValueError("truncated KOF name alphabet structure")
    return int.from_bytes(data[offset:offset + size], "big")


def _cpu_order(program: bytes) -> bytes:
    """Accept CPU-order programs and word-swapped MAME region exports."""
    relative = _word(program, 0x3800B0, 4)
    if 0 < relative < len(program) - 0x380000:
        return program
    if len(program) % 2:
        raise ValueError("KOF program must contain complete words")
    swapped = bytearray(len(program))
    swapped[::2], swapped[1::2] = program[1::2], program[::2]
    if not 0 < _word(swapped, 0x3800B0, 4) < len(program) - 0x380000:
        raise ValueError("unrecognized KOF name directory")
    return bytes(swapped)


def _label(program: bytes, graphics: bytes, animation: int) -> Image.Image:
    steps = 0x380000 + _word(program, 0x3800B0, 4)
    frames = 0x200000 + _word(program, 0x2000B0, 4)
    index = _word(program, 0xB8D90 + animation * 2)
    step = steps + 2 * _word(program, steps + index * 2)
    frame_index = _word(program, step + 6) & 0x3FF
    offset = frames + 2 * _word(program, frames + frame_index * 2)
    if program[offset] != 19 or tuple(program[offset + 2:offset + 4]) != (7, 1):
        raise ValueError("native name label must use palette 19 and seven tiles")
    return render_frame(program, graphics, offset)


def extract_alphabet(kof_program: bytes, kof_graphics: bytes) -> dict[str, Image.Image]:
    """Compile the font's reusable glyph dictionary; no extracted art is persisted."""
    program = _cpu_order(kof_program)
    alphabet = {}
    specimens = {}
    for letter, (animation, x, width) in GLYPH_SOURCES.items():
        if animation not in specimens:
            specimens[animation] = _label(program, kof_graphics, animation)
        glyph = specimens[animation].crop((x, 3, x + width, 12))
        if glyph.getbbox() is None:
            raise ValueError(f"empty native glyph {letter}")
        alphabet[letter] = glyph
    # Authored short bar: the 2-pixel stroke matches the font's horizontal
    # strokes, centred at its midline. No ROM pixels are embedded in this code.
    hyphen = Image.new("P", (7, 9))
    ink = alphabet["E"].getpixel((0, 0))
    hyphen.paste(ink, (1, 4, 6, 6))
    alphabet["-"] = hyphen
    return alphabet


def compose_name(alphabet: Mapping[str, Image.Image], text: str) -> Image.Image:
    """Spell an uppercase name in 112x16 pixels using the full extract_alphabet result."""
    missing = set(text) - alphabet.keys()
    if missing:
        raise ValueError(f"unavailable name glyph: {','.join(sorted(missing))}")
    if not text:
        raise ValueError("name must contain at least one glyph")
    width = sum(alphabet[letter].width for letter in text) + len(text) - 1
    if width > 106:
        raise ValueError("name exceeds the seven-tile label's six-pixel edge")
    image = Image.new("P", (112, 16))
    x = (107 - width) // 2
    # Recreate the font's neutral dotted baseline; it is UI layout, not glyph art.
    ink = alphabet["E"].getpixel((0, 0))
    for dot in range(0, 106, 3):
        if dot < x - 3 or dot >= x + width + 3:
            image.putpixel((dot, 7), ink)
    for letter in text:
        glyph = alphabet[letter]
        image.paste(glyph, (x, 3))
        x += glyph.width + 1
    return image


def render_name(kof_program: bytes, kof_graphics: bytes, text: str) -> Image.Image:
    """Extract and compose a single selection name from local KOF data."""
    return compose_name(extract_alphabet(kof_program, kof_graphics), text)
