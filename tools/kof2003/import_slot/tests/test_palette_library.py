"""A user's local palette pack can be converted and saved without any game files."""
from io import BytesIO
from pathlib import Path
import struct
import sys

from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from palette_library import PaletteLibrary


def fake_pack(root):
    (root / "Act").mkdir(parents=True)
    resources = root / "Resources"
    resources.mkdir()
    (resources / "animations.air").write_text("[Begin Action 0]\n0,0, 0,0, 5\n", encoding="ascii")
    pixels = [0, *range(100, 115), 115, 100, 100, 0]
    pose = Image.frombytes("P", (5, 4), bytes(pixels)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    pcx = BytesIO()
    pose.save(pcx, "PCX")
    header = bytearray(512)
    header[:16] = b"ElecbyteSpr\0\0\x01\0\x01"
    struct.pack_into("<III", header, 20, 1, 512, 32)
    sprite = bytearray(32)
    struct.pack_into("<I", sprite, 4, len(pcx.getvalue()))
    (resources / "guile.sff").write_bytes(header + sprite + pcx.getvalue())
    return Image.frombytes("P", (5, 4), bytes([0, *range(1, 16), 1, 1, 1, 0]))


def fake_act(main_tone):
    colors = bytearray(768)
    colors[(255 - 100) * 3:(256 - 100) * 3] = bytes(main_tone)
    colors[(255 - 115) * 3:(256 - 115) * 3] = b"\xff\xff\xff"
    return colors


def test_imports_distinct_native_palettes_and_reopens(tmp_path):
    pack = tmp_path / "XI_Guile"
    native = fake_pack(pack)
    path = tmp_path / "private" / "library.json"
    library = PaletteLibrary(path)
    reference = [0x1234, 0x8000, *([0] * 14)]
    (pack / "Act/red.act").write_bytes(fake_act((255, 0, 0)))
    (pack / "Act/red-copy.act").write_bytes(fake_act((255, 0, 0)))
    (pack / "Act/blue.act").write_bytes(fake_act((0, 0, 255)))

    imported = library.import_xi_guile(pack, (native,), reference)
    assert len(imported) == 2
    reloaded = PaletteLibrary(path)
    entries = reloaded.entries("guile")
    assert entries == {
        "blue": (0x1234, 0x900F, *([0] * 14)),
        "red": (0x1234, 0xCF00, *([0] * 14)),
    }
    assert reloaded.import_xi_guile(pack, (native,), reference) == ()
    assert reloaded.entries("guile") == entries


def test_an_invalid_file_does_not_publish_half_an_import(tmp_path):
    pack = tmp_path / "XI_Guile"
    native = fake_pack(pack)
    library = PaletteLibrary(tmp_path / "library.json")
    original = (1,) * 16
    library.save("dhalsim", "My original", original)
    (pack / "Act/a-valid.act").write_bytes(fake_act((255, 0, 0)))
    (pack / "Act/z-invalid.act").write_bytes(b"short")

    with pytest.raises(ValueError, match="z-invalid.act"):
        library.import_xi_guile(pack, (native,), [0] * 16)

    assert library.entries("guile") == {}
    assert library.entries("dhalsim") == {"My original": original}


def test_saving_a_named_copy_preserves_other_fighters(tmp_path):
    private = tmp_path / "library.json"
    library = PaletteLibrary(private)
    working = [0xFFFF] * 16
    library.save("guile", "C de antes", working)
    working[1] = 0x0123
    library.save("dhalsim", "C de antes", working)
    with pytest.raises(ValueError, match="C de antes"):
        library.save("guile", "C de antes", working)

    reloaded = PaletteLibrary(private)
    assert reloaded.entries("guile")["C de antes"] == (0xFFFF,) * 16
    assert reloaded.entries("dhalsim")["C de antes"][1] == 0x0123
