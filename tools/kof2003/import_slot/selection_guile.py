"""Guile selection declaration: authentic SVC art and collision-free slots."""
from selection_source import prepare_assets
PROFILE = {
    "slot_id":0x30, "name":"GUILE", "svc_table":19,
    "team":"special_ops",
    "grid_palette":229,"portrait_palettes":(140,141),
    "order_palettes":(116,117),"icon_palette":150,
    "victory_frames":(0x3ED69C,0x3ED738),"victory_dx":50,
    "victory_crop_x":63,"order_crop_x":80,
    "victory_source_palettes":(0x23EC,0x23ED),
    "icon_tiles":(0xC219,0xC225,0xC21A,0xC226),
    "icon_source_palette":0x26C3,
    "head_crop":(16, 19, 22, 14),"head_source_palette":0x0A80,
}
def build_assets(svc_program: bytes, svc_graphics: bytes) -> dict:
    return prepare_assets(PROFILE,svc_program,svc_graphics)
