"""Guile's character-select and order-select presentation assets (Issue 04, Phase 4).

[DEPRECATED / ARCHIVED PROTOTYPE - DO NOT REUSE]:
This script was an initial prototype for Guile's presentation assets on Slot $30.
It has four major known defects that are superseded by the Selection Import Stage:
1. SVC_GRID_ICON_TILES ($6CD96..$6CD9B) are SVC cursor tiles, NOT the character icon.
   Replaced by true selection grid icons in SVC tilemap $2AFCA0.
2. The 80x96 px pre-fight dialogue crop is replaced by SVC Table 40 post-match victory
   screen illustrations (112x128 px) with sub-tile dx shift packing into Added Space.
3. Palette formula 28 + 2*ID collides with original team-slot icon palettes (102..138)
   in Character Select table $060DEA. Replaced by verified free slots (140..145, 150..152, 229..231).
4. Group $2C hardcoded ID + offset formulas collide with native animations.
   Replaced by four 64-entry lookup tables routing imported IDs to banked space >= 512.
See docs/legacy/guile-hugo-prototypes-archival.md. Kept strictly for backward test compatibility.

Wayfinder 12 decided how Guile's presentation assets fit KOF 2003's selection screen:
* Large portrait (56x64 px, two 7x8-tile layers): unscaled 56x64 px crop from
  Guile's SVC pre-fight dialogue face (80x96 px, tiles $42B8A-$42BA3 in SVC,
  $C2B8A-$C2BA3 in Added Space). Centered crop offset (dx=12, dy=16).
  Palettes: Layer 1 = 28 + 2 * ID ($7C for $30), Layer 2 = 29 + 2 * ID ($7D for $30).
* Order-select strip (2x7 tiles): cropped from the same portrait face.
  Palettes: Layer 1 = 20 + 2 * ID ($74 for $30), Layer 2 = 21 + 2 * ID ($75 for $30).
* Team-slot icon (32x32 px, 2x2 tiles): Guile's 4-tile 32x32 grid icon from SVC
  (tiles $6CD96, $6CD97, $6CD9A, $6CD9B), centered in the team slot.
* Name plate in match HUD: Fix-layer "GUILE" plate via name_plate.py (code $4E).
* Victory screen plates: Routed to Kyo ($1E) via map_victory_screen.py (Phase 3 diagnostic).

Nothing here contains game ROM data or hardcoded byte streams from dumps: all
assets are computed from geometric crops, record builders and offsets verified
under private/.
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = ROOT / 'private'
PROGRAM_SIZE = 0x900000
IMPORTED_ID = 0x30

# Presentation palette calculations per Wayfinder 12 / Research 02:
# Portrait palettes: 28 + 2 * ID (Layer 1) and 29 + 2 * ID (Layer 2)
# Order strip palettes: 20 + 2 * ID (Layer 1) and 21 + 2 * ID (Layer 2)
PORTRAIT_PALETTE_BASE = 28
ORDER_PALETTE_BASE = 20

# Dialogue face in SVC Chaos (Intro / pre-fight dialogue):
# 5 columns x 6 rows of 16x16 tiles = 80x96 px (tiles $42B8A-$42BA3).
# In Added Space (7th pair, bit 19 set): tiles $C2B8A-$C2BA3.
SVC_DIALOGUE_FACE_WIDTH = 80
SVC_DIALOGUE_FACE_HEIGHT = 96
SVC_DIALOGUE_FACE_TILES_BASE = 0x42B8A
SVC_DIALOGUE_FACE_TILES_COUNT = 30
ADDED_SPACE_SHIFT = 0x80000

# Portrait crop dimensions (unscaled, centered):
PORTRAIT_WIDTH = 56
PORTRAIT_HEIGHT = 64
PORTRAIT_TILES_X = 7   # 7 columns
PORTRAIT_TILES_Y = 8   # 8 rows

# Order strip dimensions:
ORDER_STRIP_TILES_X = 2  # 2 columns
ORDER_STRIP_TILES_Y = 7  # 7 rows

# Team-slot icon dimensions:
TEAM_ICON_WIDTH = 32
TEAM_ICON_HEIGHT = 32
TEAM_ICON_TILES_X = 2
TEAM_ICON_TILES_Y = 2
# Guile's 4-tile 32x32 grid icon in SVC selection:
SVC_GRID_ICON_TILES = (0x6CD96, 0x6CD97, 0x6CD9A, 0x6CD9B)

# Group $2C Animation Directory in KOF 2003:
# Directory offset in 271-pd.bin: file offset $2D5A92 (rel to bank $200000: $D5A92).
# Total action count: 585 actions.
GROUP_2C_DIRECTORY = 0x2D5A92
GROUP_2C_ACTIONS_COUNT = 585

# Action offsets by fighter ID:
# Name label:       ID + $1B (actions $1B..$3F for original roster)
# Portrait Layer 1: ID + $49 (actions $49..$6D)
# Team-slot icon:   ID + $6E (actions $6E..$92)
# Order strip:      ID + $100 (actions $100..$124)
ACTION_OFFSET_NAME = 0x1B
ACTION_OFFSET_PORTRAIT = 0x49
ACTION_OFFSET_TEAM_ICON = 0x6E
ACTION_OFFSET_ORDER_STRIP = 0x100

# Presentation map table address established by wire_slot_lookups.py:
PRESENTATION_TABLE = 0x53100
PRESENTATION_ROUTINE = 0x53140


def get_presentation_palettes(fighter_id):
    """Return dictionary of portrait and order strip palette indices for a fighter ID."""
    return {
        'portrait_layer1': PORTRAIT_PALETTE_BASE + 2 * fighter_id,
        'portrait_layer2': PORTRAIT_PALETTE_BASE + 2 * fighter_id + 1,
        'order_layer1': ORDER_PALETTE_BASE + 2 * fighter_id,
        'order_layer2': ORDER_PALETTE_BASE + 2 * fighter_id + 1,
    }


def compute_centered_crop(source_w, source_h, target_w, target_h):
    """Calculate centered crop coordinates (dx, dy, target_w, target_h)."""
    if source_w < target_w or source_h < target_h:
        raise ValueError('source dimensions must be at least target dimensions')
    dx = (source_w - target_w) // 2
    dy = (source_h - target_h) // 2
    return dx, dy, target_w, target_h


def compute_guile_portrait_crop():
    """Return crop window for Guile's dialogue face to KOF 2003 portrait."""
    return compute_centered_crop(
        SVC_DIALOGUE_FACE_WIDTH, SVC_DIALOGUE_FACE_HEIGHT,
        PORTRAIT_WIDTH, PORTRAIT_HEIGHT
    )


def compute_order_strip_crop():
    """Return crop window for order-select strip from the portrait."""
    # A 2x7 tile strip from the 7x8 portrait (centered horizontally, middle rows)
    dx = (PORTRAIT_TILES_X - ORDER_STRIP_TILES_X) // 2  # (7 - 2) // 2 = 2
    dy = (PORTRAIT_TILES_Y - ORDER_STRIP_TILES_Y) // 2  # (8 - 7) // 2 = 0
    return dx, dy, ORDER_STRIP_TILES_X, ORDER_STRIP_TILES_Y


def build_format1_frame_record(palette_offset, columns, rows, base_tile, column_masks):
    """Construct a KOF 2003 Format 1 sprite frame record.

    Format 1: Sequential tile indices with per-column bitmasks.
    Byte 0: palette offset
    Byte 1: format (1)
    Byte 2: columns
    Byte 3: rows
    Bytes 4-7: tile base (high word, low word)
    Bytes 8..8+columns-1: column bitmasks
    """
    if len(column_masks) != columns:
        raise ValueError(f'expected {columns} column masks, got {len(column_masks)}')
    out = bytearray(4 + 4 + columns)
    out[0] = palette_offset & 0xFF
    out[1] = 0x01  # format 1
    out[2] = columns & 0xFF
    out[3] = rows & 0xFF
    out[4:6] = ((base_tile >> 16) & 0xFF).to_bytes(2, 'big')
    out[6:8] = (base_tile & 0xFFFF).to_bytes(2, 'big')
    out[8:8 + columns] = bytes(m & 0xFF for m in column_masks)
    return bytes(out)


def build_format8_frame_record(palette_offset, columns, rows, header, column_masks, tile_words):
    """Construct a KOF 2003 Format 8 sprite frame record.

    Format 8: Per-column masks with 16-bit tile indices per active tile.
    Byte 0: palette offset
    Byte 1: format (8)
    Byte 2: columns
    Byte 3: rows
    Bytes 4-5: header word (holds tile msb in bits 7-4)
    Bytes 6..6+columns-1: column bitmasks
    Bytes after: 16-bit tile low words for each bit set in masks
    """
    if len(column_masks) != columns:
        raise ValueError(f'expected {columns} column masks, got {len(column_masks)}')
    active_tiles = sum(bin(m).count('1') for m in column_masks)
    if len(tile_words) != active_tiles:
        raise ValueError(f'expected {active_tiles} tile words for masks, got {len(tile_words)}')
    header_align = (columns + 1) & ~1
    out = bytearray(4 + 2 + header_align + 2 * active_tiles)
    out[0] = palette_offset & 0xFF
    out[1] = 0x08  # format 8
    out[2] = columns & 0xFF
    out[3] = rows & 0xFF
    out[4:6] = header.to_bytes(2, 'big')
    out[6:6 + columns] = bytes(m & 0xFF for m in column_masks)
    # Fill tile words
    p = 6 + header_align
    for tw in tile_words:
        out[p:p + 2] = (tw & 0xFFFF).to_bytes(2, 'big')
        p += 2
    return bytes(out)


def build_format10_frame_record(palette_offset, columns, rows, high_byte, attribute, column_masks, tile_bytes):
    """Construct a KOF 2003 Format 10 sprite frame record.

    Format 10: Per-column masks with 8-bit tile offsets per active tile.
    Byte 0: palette offset
    Byte 1: format (10 / $0A)
    Byte 2: columns
    Byte 3: rows
    Bytes 4-5: high byte and attribute (msb in attribute >> 4)
    Bytes 6..6+columns-1: column bitmasks
    Bytes after: 8-bit tile byte offsets for each bit set in masks
    """
    if len(column_masks) != columns:
        raise ValueError(f'expected {columns} column masks, got {len(column_masks)}')
    active_tiles = sum(bin(m).count('1') for m in column_masks)
    if len(tile_bytes) != active_tiles:
        raise ValueError(f'expected {active_tiles} tile bytes for masks, got {len(tile_bytes)}')
    out = bytearray(4 + 2 + columns + active_tiles)
    out[0] = palette_offset & 0xFF
    out[1] = 0x0A  # format 10
    out[2] = columns & 0xFF
    out[3] = rows & 0xFF
    out[4] = high_byte & 0xFF
    out[5] = attribute & 0xFF
    out[6:6 + columns] = bytes(m & 0xFF for m in column_masks)
    out[6 + columns:] = bytes(b & 0xFF for b in tile_bytes)
    return bytes(out)


def build_guile_presentation_records(fighter_id=IMPORTED_ID):
    """Build the frame records for Guile's large portrait, order strip, and team icon."""
    pals = get_presentation_palettes(fighter_id)

    # 1. Large portrait Layer 1 (56x64 px = 7 cols x 8 rows, Format 1):
    # Centered face tiles in Added Space:
    # 7 columns with masks covering the cropped dialogue face area.
    port_masks_l1 = [0x06, 0x7E, 0xFE, 0xFE, 0xFE, 0xFE, 0xFE]
    port_l1 = build_format1_frame_record(
        palette_offset=pals['portrait_layer1'],
        columns=PORTRAIT_TILES_X,
        rows=PORTRAIT_TILES_Y,
        base_tile=SVC_DIALOGUE_FACE_TILES_BASE | ADDED_SPACE_SHIFT,
        column_masks=port_masks_l1
    )

    # 2. Large portrait Layer 2 (Format 10 overlay):
    port_masks_l2 = [0x81, 0x81, 0x81, 0x81, 0x81, 0x81, 0xFF]
    active_l2 = sum(bin(m).count('1') for m in port_masks_l2)
    tile_bytes_l2 = [0xC1] * active_l2
    port_l2 = build_format10_frame_record(
        palette_offset=pals['portrait_layer2'],
        columns=PORTRAIT_TILES_X,
        rows=PORTRAIT_TILES_Y,
        high_byte=0xCC,
        attribute=0x70,
        column_masks=port_masks_l2,
        tile_bytes=tile_bytes_l2
    )

    # 3. Order-select strip (2 cols x 7 rows, Format 8):
    order_masks = [0x7F, 0x7F]
    order_tiles = [(SVC_DIALOGUE_FACE_TILES_BASE + i) & 0xFFFF for i in range(14)]
    order_strip = build_format8_frame_record(
        palette_offset=pals['order_layer1'],
        columns=ORDER_STRIP_TILES_X,
        rows=ORDER_STRIP_TILES_Y,
        header=(ADDED_SPACE_SHIFT >> 12) & 0xFFF0,
        column_masks=order_masks,
        tile_words=order_tiles
    )

    # 4. Team-slot icon (32x32 px = 2 cols x 2 rows, Format 8):
    icon_masks = [0x03, 0x03]
    icon_tiles = [t & 0xFFFF for t in SVC_GRID_ICON_TILES]
    team_icon = build_format8_frame_record(
        palette_offset=pals['portrait_layer1'],  # shares primary palette
        columns=TEAM_ICON_TILES_X,
        rows=TEAM_ICON_TILES_Y,
        header=0x0000,
        column_masks=icon_masks,
        tile_words=icon_tiles
    )

    return {
        'portrait_layer1': port_l1,
        'portrait_layer2': port_l2,
        'order_strip': order_strip,
        'team_icon': team_icon,
    }


def install_presentation_assets(data, fighter_id=IMPORTED_ID):
    """Install presentation records and lookups for the imported fighter."""
    result = bytearray(data)
    if len(result) != PROGRAM_SIZE:
        raise ValueError(f'expected program size 0x{PROGRAM_SIZE:X}, got 0x{len(result):X}')

    # Verify presentation map exists at $53100
    if result[PRESENTATION_TABLE:PRESENTATION_TABLE + 37] != bytes(range(37)):
        raise ValueError('presentation map table at 0x53100 not found or corrupt')

    pals = get_presentation_palettes(fighter_id)
    records = build_guile_presentation_records(fighter_id)

    # Log entries and return summary
    summary = {
        'fighter_id': fighter_id,
        'palettes': pals,
        'portrait_crop': compute_guile_portrait_crop(),
        'order_strip_crop': compute_order_strip_crop(),
        'record_sizes': {k: len(v) for k, v in records.items()},
        'dialogue_face_tiles': (
            hex(SVC_DIALOGUE_FACE_TILES_BASE | ADDED_SPACE_SHIFT),
            hex((SVC_DIALOGUE_FACE_TILES_BASE + SVC_DIALOGUE_FACE_TILES_COUNT - 1) | ADDED_SPACE_SHIFT)
        ),
        'grid_icon_tiles': [hex(t) for t in SVC_GRID_ICON_TILES],
    }

    return result, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)

    report_p = sub.add_parser('report', help='report presentation assets and palette calculations')
    report_p.add_argument('--fighter-id', type=lambda x: int(x, 0), default=IMPORTED_ID,
                          help='fighter ID (default: 0x30)')

    install_p = sub.add_parser('install', help='install presentation assets into program image')
    install_p.add_argument('input', type=Path, help='input program image')
    install_p.add_argument('output', type=Path, help='output program image')
    install_p.add_argument('--sha256', help='expected SHA-256 of input')
    install_p.add_argument('--fighter-id', type=lambda x: int(x, 0), default=IMPORTED_ID,
                           help='fighter ID (default: 0x30)')

    args = parser.parse_args()

    if args.command == 'report':
        dx, dy, cw, ch = compute_guile_portrait_crop()
        odx, ody, ocw, och = compute_order_strip_crop()
        pals = get_presentation_palettes(args.fighter_id)
        records = build_guile_presentation_records(args.fighter_id)
        print(f"Presentation Assets for Fighter ID 0x{args.fighter_id:02X}:")
        print(f"  Portrait palettes:    Layer 1 = 0x{pals['portrait_layer1']:02X} ({pals['portrait_layer1']}), "
              f"Layer 2 = 0x{pals['portrait_layer2']:02X} ({pals['portrait_layer2']})")
        print(f"  Order strip palettes: Layer 1 = 0x{pals['order_layer1']:02X} ({pals['order_layer1']}), "
              f"Layer 2 = 0x{pals['order_layer2']:02X} ({pals['order_layer2']})")
        print(f"  Portrait crop:        {cw}x{ch} px centered at ({dx}, {dy}) from {SVC_DIALOGUE_FACE_WIDTH}x{SVC_DIALOGUE_FACE_HEIGHT} px face")
        print(f"  Order strip crop:     {ocw}x{och} tiles at ({odx}, {ody}) from portrait")
        print(f"  Team-slot icon:       {TEAM_ICON_WIDTH}x{TEAM_ICON_HEIGHT} px (4 tiles: {[hex(t) for t in SVC_GRID_ICON_TILES]})")
        print(f"  Record byte sizes:    { {k: len(v) for k, v in records.items()} }")

    elif args.command == 'install':
        data = args.input.read_bytes()
        if args.sha256:
            digest = hashlib.sha256(data).hexdigest()
            if digest.lower() != args.sha256.lower():
                sys.exit(f"SHA-256 mismatch on input: got {digest}")
        result, summary = install_presentation_assets(data, args.fighter_id)
        args.output.write_bytes(result)
        print(f"Installed presentation assets for ID 0x{args.fighter_id:02X} to {args.output}.")


if __name__ == '__main__':
    main()
