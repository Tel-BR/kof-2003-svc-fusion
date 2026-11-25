"""HUD lettering reads owner-supplied game data only at runtime."""
import os
from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hud_alphabet import render_name

@pytest.fixture(scope="module")
def roms():
    root = Path(os.environ.get("KOF_PRIVATE_ROOT", Path(__file__).resolve().parents[4] / "private"))
    p = root / "work/mvs-control-v0.1.0/roms/271-pd.bin"
    s = root / "work/mvs-control-v0.1.0/roms/271-s1.s1"
    if not p.exists() or not s.exists():
        pytest.skip("Owner-supplied game files unavailable")
    return p.read_bytes(), s.read_bytes()

@pytest.mark.parametrize("text,count", [("GUILE", 5), ("DHALSIM", 7), ("CHUN-LI", 7)])
def test_native_hud_names_fit_both_players(roms, text, count):
    for alignment in ("left", "right"):
        tiles = render_name(*roms, text, alignment)
        assert len(tiles) == count
        assert all(len(tile) == 32 for tile in tiles)
        assert any(any(tile) for tile in tiles)
        assert render_name(*roms, text, alignment) == tiles
