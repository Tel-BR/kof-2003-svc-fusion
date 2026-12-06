"""Group HSB adjustment of Color Edit swatches (crop-adjuster-color-edit 02), with synthetic colors."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from custom_palettes import neogeo_to_rgb5, rgb5_to_neogeo
from group_hsb import GroupAdjustment, shift_word

RED = rgb5_to_neogeo(31, 0, 0)
DARK_RED = rgb5_to_neogeo(15, 0, 0)
MID_BLUE = rgb5_to_neogeo(4, 8, 24)
GREY = rgb5_to_neogeo(16, 16, 16)


def palette(*entries):
    words = [0x0A80] + [rgb5_to_neogeo(1, 2, 3)] * 15
    for index, word in entries:
        words[index] = word
    return words


def test_a_neutral_adjustment_keeps_every_word_exactly():
    assert all(shift_word(word) == word for word in range(0x10000))
    words = palette((1, RED | 0x8000), (2, MID_BLUE))
    adjustment = GroupAdjustment(words, {1, 2})
    assert adjustment.preview(0, 0, 0) == words
    assert adjustment.is_neutral(0, 0, 0)
    assert not adjustment.is_neutral(0, 1, 0)


def test_hue_wraps_around_the_color_wheel():
    assert neogeo_to_rgb5(shift_word(RED, hue=120)) == (0, 31, 0)
    assert neogeo_to_rgb5(shift_word(RED, hue=-120)) == (0, 0, 31)
    assert shift_word(RED, hue=180) == shift_word(RED, hue=-180) == rgb5_to_neogeo(0, 31, 31)
    r, g, b = neogeo_to_rgb5(shift_word(RED, hue=-30))
    assert (r, g) == (31, 0) and 15 <= b <= 16


def test_saturation_and_brightness_clamp_at_their_limits():
    assert neogeo_to_rgb5(shift_word(MID_BLUE, saturation=100)) == (0, 5, 24)
    assert neogeo_to_rgb5(shift_word(MID_BLUE, saturation=-100)) == (24, 24, 24)
    assert max(neogeo_to_rgb5(shift_word(MID_BLUE, brightness=100))) == 31
    assert neogeo_to_rgb5(shift_word(MID_BLUE, brightness=-100)) == (0, 0, 0)
    assert neogeo_to_rgb5(shift_word(GREY, hue=90)) == (16, 16, 16)


def test_each_starting_tone_moves_from_its_own_value_and_keeps_its_dark_bit():
    words = palette((3, RED), (4, DARK_RED | 0x8000))
    shifted = GroupAdjustment(words, {3, 4}).preview(120, 0, 0)
    assert neogeo_to_rgb5(shifted[3]) == (0, 31, 0)
    assert neogeo_to_rgb5(shifted[4]) == (0, 15, 0)
    assert shifted[3] >> 15 == 0 and shifted[4] >> 15 == 1


def test_only_the_selected_swatches_change_and_transparency_is_never_touched():
    words = palette((1, RED), (2, MID_BLUE), (5, GREY))
    original = list(words)
    adjustment = GroupAdjustment(words, {0, 1, 5})
    shifted = adjustment.preview(60, -20, 10)
    assert words == original
    assert shifted[0] == words[0]
    assert shifted[2] == words[2]
    assert all(shifted[i] == words[i] for i in range(16) if i not in (1, 5))
    assert shifted[1] != words[1] and shifted[5] != words[5]
    assert adjustment.indices == (1, 5)


def test_moving_the_controls_back_and_forth_does_not_accumulate_rounding():
    words = palette((1, MID_BLUE), (2, rgb5_to_neogeo(29, 17, 6)), (3, rgb5_to_neogeo(7, 3, 2)))
    adjustment = GroupAdjustment(words, {1, 2, 3})
    for hue in list(range(0, 181, 7)) + list(range(180, -181, -11)):
        adjustment.preview(hue, hue // 3, -hue // 4)
    assert adjustment.preview(37, 12, -9) == GroupAdjustment(words, {1, 2, 3}).preview(37, 12, -9)
    assert adjustment.preview(0, 0, 0) == words
    assert adjustment.baseline == tuple(words)
