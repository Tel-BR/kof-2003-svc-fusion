"""Chun-Li selection declaration: authentic donor sources, no prototype code."""
from selection_source import prepare_assets

PROFILE = {
    "slot_id": 0x32,
    "name": "CHUN-LI",
    "team": "special_ops",
    "svc_table": 18,
    "grid_palette": 231,
    "portrait_palettes": (144, 145),
    "order_palettes": (120, 121),
    "icon_palette": 152,
    "victory_frames": (0x3ED618, 0x3ED630),
    "victory_dx": 39,
    "victory_crop_x": 64,
    "order_crop_x": 118,
    "victory_source_palettes": (0x23E8, 0x23E9),
    "icon_tiles": (0x0C201, 0x0C20D, 0x0C202, 0x0C20E),
    "icon_source_palette": 0x26C2,
    "head_crop": (40, 17, 22, 14),
}


def build_assets(svc_program: bytes, svc_graphics: bytes) -> dict:
    return prepare_assets(PROFILE, svc_program, svc_graphics)
