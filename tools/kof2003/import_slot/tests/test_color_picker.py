import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest

pytest.importorskip("tkinter")
from color_picker import parse_hex, sample_screen  # noqa: E402


def test_parse_hex_accepts_with_or_without_hash_and_rejects_the_rest():
    assert parse_hex("#0a141E") == (10, 20, 30)
    assert parse_hex("0a141e") == (10, 20, 30)
    assert parse_hex("#12345") is None
    assert parse_hex("verde") is None


def test_sample_screen_scales_to_a_larger_screenshot():
    shot = Image.new("RGB", (200, 100), (0, 0, 0))
    shot.putpixel((150, 50), (9, 8, 7))
    assert sample_screen(shot, 75, 25, (100, 50)) == (9, 8, 7)
    assert sample_screen(shot, 5000, 5000, (100, 50)) == (0, 0, 0)  # clamped to the edge
