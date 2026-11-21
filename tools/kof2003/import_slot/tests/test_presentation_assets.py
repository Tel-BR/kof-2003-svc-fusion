"""Unit tests for Guile's presentation assets (Phase 4)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOOL = ROOT / 'tools/kof2003/import_slot/presentation_assets.py'
sys.path.insert(0, str(TOOL.parent))
import presentation_assets as P  # noqa: E402


def test_presentation_palettes_formula():
    """Verify portrait and order-strip palette index formulas per Wayfinder 12."""
    for fid in [0, 1, 0x1E, 0x30]:
        pals = P.get_presentation_palettes(fid)
        assert pals['portrait_layer1'] == P.PORTRAIT_PALETTE_BASE + 2 * fid
        assert pals['portrait_layer2'] == P.PORTRAIT_PALETTE_BASE + 2 * fid + 1
        assert pals['order_layer1'] == P.ORDER_PALETTE_BASE + 2 * fid
        assert pals['order_layer2'] == P.ORDER_PALETTE_BASE + 2 * fid + 1

    # For imported ID $30:
    p30 = P.get_presentation_palettes(0x30)
    assert p30['portrait_layer1'] == 0x7C  # 124
    assert p30['portrait_layer2'] == 0x7D  # 125
    assert p30['order_layer1'] == 0x74     # 116
    assert p30['order_layer2'] == 0x75     # 117


def test_portrait_centered_crop():
    """Verify 56x64 px unscaled crop from 80x96 px dialogue face is centered."""
    dx, dy, w, h = P.compute_guile_portrait_crop()
    assert (w, h) == (56, 64)
    # Centering check:
    assert dx == (P.SVC_DIALOGUE_FACE_WIDTH - P.PORTRAIT_WIDTH) // 2   # 12
    assert dy == (P.SVC_DIALOGUE_FACE_HEIGHT - P.PORTRAIT_HEIGHT) // 2 # 16
    assert dx * 2 + w == P.SVC_DIALOGUE_FACE_WIDTH
    assert dy * 2 + h == P.SVC_DIALOGUE_FACE_HEIGHT


def test_order_strip_crop():
    """Verify order strip is a 2x7 tile strip cropped from the portrait."""
    dx, dy, cols, rows = P.compute_order_strip_crop()
    assert (cols, rows) == (P.ORDER_STRIP_TILES_X, P.ORDER_STRIP_TILES_Y)
    assert dx >= 0 and dx + cols <= P.PORTRAIT_TILES_X
    assert dy >= 0 and dy + rows <= P.PORTRAIT_TILES_Y


def test_team_icon_layout():
    """Verify team-slot icon uses Guile's 4-tile 32x32 grid icon from SVC."""
    assert len(P.SVC_GRID_ICON_TILES) == 4
    assert P.SVC_GRID_ICON_TILES == (0x6CD96, 0x6CD97, 0x6CD9A, 0x6CD9B)


def test_format1_frame_record_encoding():
    """Verify Format 1 frame record layout: palette, fmt, cols, rows, base tile, masks."""
    masks = [0x06, 0x7E, 0xFE, 0xFE, 0xFE, 0xFE, 0xFE]
    record = P.build_format1_frame_record(
        palette_offset=0x7C,
        columns=7,
        rows=8,
        base_tile=0xC2B8A,
        column_masks=masks
    )
    assert len(record) == 4 + 4 + 7
    assert record[0] == 0x7C
    assert record[1] == 0x01
    assert record[2] == 7
    assert record[3] == 8
    # High word of tile base: (0xC2B8A >> 16) = 0x000C
    assert int.from_bytes(record[4:6], 'big') == 0x000C
    # Low word of tile base: 0x2B8A
    assert int.from_bytes(record[6:8], 'big') == 0x2B8A
    assert list(record[8:15]) == masks


def test_format8_frame_record_encoding():
    """Verify Format 8 frame record layout: palette, fmt, cols, rows, header, masks, tiles."""
    masks = [0x03, 0x03]
    tiles = [0xCD96, 0xCD97, 0xCD9A, 0xCD9B]
    record = P.build_format8_frame_record(
        palette_offset=0x7C,
        columns=2,
        rows=2,
        header=0x0000,
        column_masks=masks,
        tile_words=tiles
    )
    assert record[0] == 0x7C
    assert record[1] == 0x08
    assert record[2] == 2
    assert record[3] == 2
    assert int.from_bytes(record[4:6], 'big') == 0x0000
    assert list(record[6:8]) == masks
    # Tiles at offset 8 (2 columns aligned to 2 bytes):
    for i, t in enumerate(tiles):
        assert int.from_bytes(record[8 + 2 * i:10 + 2 * i], 'big') == t


def test_format10_frame_record_encoding():
    """Verify Format 10 frame record layout: palette, fmt, cols, rows, high/attr, masks, bytes."""
    masks = [0x81, 0x81, 0x81, 0x81, 0x81, 0x81, 0xFF]
    active = sum(bin(m).count('1') for m in masks)
    tile_bytes = [0xC1] * active
    record = P.build_format10_frame_record(
        palette_offset=0x7D,
        columns=7,
        rows=8,
        high_byte=0xCC,
        attribute=0x70,
        column_masks=masks,
        tile_bytes=tile_bytes
    )
    assert record[0] == 0x7D
    assert record[1] == 0x0A
    assert record[2] == 7
    assert record[3] == 8
    assert record[4] == 0xCC
    assert record[5] == 0x70
    assert list(record[6:13]) == masks
    assert list(record[13:]) == tile_bytes


def test_guile_presentation_records_generation():
    """Verify all 4 presentation records for ID $30 are generated with correct properties."""
    records = P.build_guile_presentation_records(P.IMPORTED_ID)
    assert set(records.keys()) == {
        'portrait_layer1', 'portrait_layer2', 'order_strip', 'team_icon'
    }
    # Layer 1 uses palette $7C
    assert records['portrait_layer1'][0] == 0x7C
    assert records['portrait_layer1'][1] == 0x01
    # Layer 2 uses palette $7D
    assert records['portrait_layer2'][0] == 0x7D
    assert records['portrait_layer2'][1] == 0x0A
    # Order strip uses palette $74
    assert records['order_strip'][0] == 0x74
    assert records['order_strip'][1] == 0x08
    # Team icon uses palette $7C
    assert records['team_icon'][0] == 0x7C
    assert records['team_icon'][1] == 0x08


def test_install_presentation_assets():
    """Verify install_presentation_assets validates image size and presentation map."""
    # Build dummy image with valid presentation map
    data = bytearray(0x900000)
    data[P.PRESENTATION_TABLE:P.PRESENTATION_TABLE + 64] = bytes(range(64))
    result, summary = P.install_presentation_assets(data, P.IMPORTED_ID)
    assert len(result) == 0x900000
    assert summary['fighter_id'] == 0x30
    assert summary['palettes']['portrait_layer1'] == 0x7C
    assert summary['palettes']['portrait_layer2'] == 0x7D
    assert summary['palettes']['order_layer1'] == 0x74
    assert summary['palettes']['order_layer2'] == 0x75
    assert summary['portrait_crop'] == (12, 16, 56, 64)
    assert summary['order_strip_crop'] == (2, 0, 2, 7)


def test_cli_report():
    """Verify CLI report subcommand runs successfully."""
    res = subprocess.run([sys.executable, str(TOOL), 'report', '--fighter-id', '0x30'],
                         capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    assert 'Layer 1 = 0x7C' in res.stdout
    assert 'Layer 2 = 0x7D' in res.stdout
    assert '56x64 px centered' in res.stdout
    assert '32x32 px' in res.stdout
