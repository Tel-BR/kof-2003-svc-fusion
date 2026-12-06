"""Clean donor-ROM selection artwork extraction (no prototype dependencies).

All pixel and palette data is read from user-supplied ROMs at runtime. Images use
Neo Geo colour indices, with zero transparent. Source coordinates are pixels.
"""
from __future__ import annotations
from collections.abc import Iterator
import hashlib
from PIL import Image
from svc_extract import FighterData, extract_fighter

PALETTE_BASE = 0x562538

def _word(data, offset):
    if offset < 0 or offset + 2 > len(data):
        raise ValueError("truncated donor structure")
    return int.from_bytes(data[offset:offset+2], "big")

def decode_frame(program: bytes, offset: int) -> list[list[int | None]]:
    """Read one native SVC pose descriptor into a column-major tile map."""
    if offset < 0 or offset + 8 > len(program):
        raise ValueError("truncated donor frame")
    fmt, columns, rows = program[offset+1:offset+4]
    if fmt not in (0,1,7,8,9,10) or not columns or not rows or rows > (16 if fmt in (0,7,9) else 8):
        raise ValueError("unsupported donor frame geometry or format")
    bits = 16 if fmt in (0,7,9) else 8
    cursor = offset + (8 if fmt in (0,1) else 6)
    mask_bytes = 2 if bits == 16 else 1
    masks = []
    for column in range(columns):
        start = cursor + column * mask_bytes
        if start + mask_bytes > len(program):
            raise ValueError("truncated donor masks")
        masks.append(int.from_bytes(program[start:start+mask_bytes], "big"))
    cursor += columns * mask_bytes
    if fmt == 8 and columns % 2:
        cursor += 1
    attribute = _word(program, offset+4)
    if fmt in (0,1):
        sequential = ((attribute & 15) << 16) | _word(program, offset+6)
    elif fmt in (7,8):
        high = (attribute & 0xF0) << 12
    else:
        high = ((attribute & 0xF0) << 12) | (attribute & 0xFF00)
    tilemap = []
    for mask in masks:
        column = []
        for row in range(rows):
            tile = None
            if mask & (1 << (bits - 1 - row)):
                if fmt in (0,1):
                    tile = sequential
                    sequential += 1
                elif fmt in (7,8):
                    tile = high | _word(program, cursor)
                    cursor += 2
                else:
                    if cursor >= len(program):
                        raise ValueError("truncated donor tile list")
                    tile = high | program[cursor]
                    cursor += 1
            column.append(tile)
        tilemap.append(column)
    return tilemap

def decode_tile(graphics: bytes, tile: int) -> Image.Image:
    """Decode an interleaved decrypted 16x16 C-ROM tile."""
    start = tile * 128
    if start < 0 or start + 128 > len(graphics):
        raise ValueError("donor tile outside graphics ROM")
    raw = graphics[start:start+128]
    pixels = []
    for y in range(16):
        for x in range(16):
            base = (64 if x < 8 else 0) + y * 4
            bit = x % 8
            pixels.append(sum(((raw[base+plane_offset] >> bit) & 1) << plane
                              for plane, plane_offset in enumerate((0,2,1,3))))
    image = Image.new("P", (16,16))
    image.putdata(pixels)
    return image

def encode_tiles(image: Image.Image) -> bytes:
    """Encode a whole-tile indexed image column first, for native frame records."""
    if image.width % 16 or image.height % 16:
        raise ValueError("tile image must have whole-tile dimensions")
    output = bytearray()
    for column in range(image.width // 16):
        for row in range(image.height // 16):
            tile = image.crop((column*16,row*16,column*16+16,row*16+16))
            raw = bytearray(128)
            for y in range(16):
                for x in range(16):
                    pixel = tile.getpixel((x,y))
                    if not isinstance(pixel,int) or not 0 <= pixel < 16:
                        raise ValueError("Neo Geo pixels must be colour indices 0..15")
                    base = (64 if x < 8 else 0) + y*4
                    for plane, plane_offset in enumerate((0,2,1,3)):
                        raw[base+plane_offset] |= ((pixel >> plane) & 1) << (x % 8)
            output.extend(raw)
    return bytes(output)

def render_frame(program: bytes, graphics: bytes, offset: int) -> Image.Image:
    tilemap = decode_frame(program,offset)
    image = Image.new("P", (len(tilemap)*16,len(tilemap[0])*16))
    for column, tiles in enumerate(tilemap):
        for row,tile in enumerate(tiles):
            if tile is not None:
                image.paste(decode_tile(graphics,tile),(column*16,row*16))
    return image

def render_idle(program: bytes, graphics: bytes, table: int) -> Image.Image:
    """Render the real first standing animation frame, including chained layers."""
    return next(render_idle_frames(program, graphics, table))


def render_idle_frames(program: bytes, graphics: bytes, table: int) -> Iterator[Image.Image]:
    """Yield each distinct recorded standing pose with its original color indices."""
    fighter = extract_fighter(program,table)
    indices = dict.fromkeys(step.record_index for step in fighter.animations[0].steps if step.is_frame)
    for index in indices:
        yield _render_record(program, graphics, fighter, index)


def _render_record(program: bytes, graphics: bytes, fighter: FighterData, index: int) -> Image.Image:
    layers = []
    while True:
        record = fighter.records[index]
        image = render_frame(program,graphics,fighter.pose_pointers[record.pose_num])
        if record.h_flip:
            image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if record.v_flip:
            image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        layers.append((record.x,record.y,image))
        if not record.chain_layer:
            break
        index += 1
    left = min(x for x,y,image in layers)
    top = min(y for x,y,image in layers)
    right = max(x+image.width for x,y,image in layers)
    bottom = max(y+image.height for x,y,image in layers)
    result = Image.new("P", (right-left,bottom-top))
    for x,y,image in layers:
        result.paste(image,(x-left,y-top),Image.frombytes("L",image.size,bytes(255 if value else 0 for value in image.tobytes())))
    return result

def _palette(program, number):
    offset = PALETTE_BASE + number * 32
    if offset + 32 > len(program):
        raise ValueError("donor palette outside ROM")
    return program[offset:offset+32]

def _aligned_crop(image, origin_x, crop_x, size):
    result = Image.new("P",size)
    result.paste(image,(origin_x-crop_x,0))
    return result

def prepare_assets(profile: dict, svc_program: bytes, svc_graphics: bytes) -> dict:
    """Extract one fighter's authentic selection art, without installing ROM patches."""
    layers = [render_frame(svc_program,svc_graphics,offset) for offset in profile["victory_frames"]]
    portrait = tuple(_aligned_crop(image,x,profile["victory_crop_x"],(112,128))
                     for image,x in zip(layers,(0,profile["victory_dx"])))
    order = tuple(_aligned_crop(image,x,profile["order_crop_x"],(32,112))
                  for image,x in zip(layers,(0,profile["victory_dx"])))
    icon = Image.new("P",(32,32))
    for tile,xy in zip(profile["icon_tiles"],((0,0),(16,0),(0,16),(16,16))):
        icon.paste(decode_tile(svc_graphics,tile),xy)
    idle = render_idle(svc_program,svc_graphics,profile["svc_table"])
    x,y,width,height = profile["head_crop"]
    if (width,height) != (22,14) or x < 0 or y < 0 or x+width > idle.width or y+height > idle.height:
        raise ValueError("head crop must be an in-bounds 22x14 window")
    grid = Image.new("P",(24,16),15)
    grid.paste(idle.crop((x,y,x+width,y+height)),(1,1))
    source_palettes = tuple(_palette(svc_program,pal) for pal in profile["victory_source_palettes"])
    palettes = {"grid":_palette(svc_program,profile.get("head_source_palette",0x100+profile["svc_table"]*0x80)),
                "portrait":source_palettes,"order":source_palettes,
                "icon":_palette(svc_program,profile["icon_source_palette"])}
    return {"grid":grid,"portrait_layers":portrait,"order_layers":order,"icon":icon,"palettes":palettes,
            "metadata":{"slot_id":profile["slot_id"],"name":profile["name"],
                        "source_program_sha256":hashlib.sha256(svc_program).hexdigest(),
                        "source_graphics_sha256":hashlib.sha256(svc_graphics).hexdigest()}}
