"""Shift hue, saturation and brightness of a group of Color Edit swatches together.

Each selected color moves from its own value at the start of the adjustment: hue wraps around
the color wheel, saturation and brightness are offset in percentage points and clamp at 0 and
100 %. The result is quantized to the Neo Geo's 5-bit channels with the dark bit kept, so what the
preview shows is what the hardware shows. Every preview is computed from the starting words, never
from the previous preview, so moving the controls back and forth cannot accumulate rounding, and a
neutral adjustment returns the exact starting words.
"""
from __future__ import annotations

import colorsys
from typing import Iterable, Sequence

from custom_palettes import neogeo_to_rgb5, rgb5_to_neogeo

HUE_LIMIT = 180     # degrees, each way
LEVEL_LIMIT = 100   # percentage points, each way


def is_neutral(hue: int = 0, saturation: int = 0, brightness: int = 0) -> bool:
    return hue % 360 == 0 and saturation == 0 and brightness == 0


def shift_word(word: int, hue: int = 0, saturation: int = 0, brightness: int = 0) -> int:
    """One Neo Geo color word moved by a relative HSB shift, quantized back to the hardware."""
    if is_neutral(hue, saturation, brightness):
        return word
    h, s, v = colorsys.rgb_to_hsv(*(channel / 31 for channel in neogeo_to_rgb5(word)))
    h = (h + hue / 360) % 1.0
    s = min(1.0, max(0.0, s + saturation / 100))
    v = min(1.0, max(0.0, v + brightness / 100))
    r, g, b = (round(channel * 31) for channel in colorsys.hsv_to_rgb(h, s, v))
    return rgb5_to_neogeo(r, g, b, (word >> 15) & 1)


class GroupAdjustment:
    """A pending HSB adjustment of some swatches of one 16-entry palette.

    It keeps the words at the start of the adjustment; index 0 (transparency) is never shifted.
    """

    def __init__(self, words: Sequence[int], indices: Iterable[int]):
        self.baseline = tuple(words)
        self.indices = tuple(sorted({i for i in indices if 0 < i < len(self.baseline)}))

    def is_neutral(self, hue: int, saturation: int, brightness: int) -> bool:
        return not self.indices or is_neutral(hue, saturation, brightness)

    def preview(self, hue: int, saturation: int, brightness: int) -> list[int]:
        words = list(self.baseline)
        for index in self.indices:
            words[index] = shift_word(self.baseline[index], hue, saturation, brightness)
        return words
