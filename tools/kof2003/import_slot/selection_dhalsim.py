"""Dhalsim's selection-stage declaration; all artwork comes from owner ROMs.

No prototype presentation or Template Fighter modules are used. Source coordinates
refer to the held Table 40 illustration and idle Frame 0 of SVC Table 20.
"""
from __future__ import annotations


PROFILE = {
    "slot_id": 0x31,
    "name": "DHALSIM",
    "team": "special_ops",
    "svc_table": 20,
    "grid_palette": 230,
    "portrait_palettes": (142, 143),
    "order_palettes": (118, 119),
    "icon_palette": 151,
    "victory_frames": (0x3ED75A, 0x3ED772),
    "victory_dx": 55,
    "victory_crop_x": 48,
    "order_crop_x": 80,
    "victory_source_palettes": (0x23F0, 0x23F1),
    # Row-major: SVC's ROM tilemap itself stores these column-major.
    "icon_tiles": (0x0C203, 0x0C20F, 0x0C204, 0x0C210),
    "icon_source_palette": 0x26C4,
    "head_crop": (29, 14, 22, 14),
    "head_source_palette": 0x0B00,
}


def build_assets(svc_program: bytes, svc_graphics: bytes) -> dict:
    """Extract fresh pixel layers and palettes for the Dhalsim public seam."""
    from selection_source import prepare_assets

    return prepare_assets(PROFILE, svc_program, svc_graphics)
