"""Custom character palettes manager for KOF 2003 extra buttons (C and D).

Allows loading, editing, converting and saving custom Neo Geo 16-bit palettes
for imported fighters where SVC natively only provides two palettes (A and B).

Hardware format:
- Neo Geo 16-bit RGB (RGB555 + dark bit):
  Bits: b = (W & 0x000F) << 1 | ((W >> 12) & 1)
        g = ((W >> 4) & 0x000F) << 1 | ((W >> 13) & 1)
        r = ((W >> 8) & 0x000F) << 1 | ((W >> 14) & 1)
        dark = (W >> 15) & 1
- Each channel (R, G, B) is an integer from 0 to 31.
"""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Sequence

HERE = Path(__file__).resolve().parent
PALETTES_JSON = HERE / "custom_palettes.json"
PALETTE_BASE = 0x562538


def rgb5_to_neogeo(r5: int, g5: int, b5: int, dark: int = 0) -> int:
    """Pack 5-bit RGB (0..31) into a 16-bit Neo Geo color word."""
    r5 = max(0, min(31, int(r5)))
    g5 = max(0, min(31, int(g5)))
    b5 = max(0, min(31, int(b5)))
    r_hi, r_lo = r5 >> 1, r5 & 1
    g_hi, g_lo = g5 >> 1, g5 & 1
    b_hi, b_lo = b5 >> 1, b5 & 1
    return ((dark & 1) << 15) | (r_lo << 14) | (g_lo << 13) | (b_lo << 12) | (r_hi << 8) | (g_hi << 4) | b_hi


def neogeo_to_rgb5(word: int) -> tuple[int, int, int]:
    """Unpack a 16-bit Neo Geo color word into 5-bit RGB (0..31)."""
    fields = ((8, 14), (4, 13), (0, 12))
    return tuple((((word >> high) & 15) << 1) | ((word >> low) & 1) for high, low in fields)


def neogeo_to_rgb24(word: int) -> tuple[int, int, int]:
    """Decode the RGB levels shown by the native renderer, including the dark bit."""
    r5, g5, b5 = neogeo_to_rgb5(word)
    low = 0 if word & 0x8000 else 1
    return tuple(((channel << 1) | low) * 255 // 63 for channel in (r5, g5, b5))


def rgb24_to_rgb5(r: int, g: int, b: int) -> tuple[int, int, int]:
    """Convert 8-bit RGB (0..255) to 5-bit RGB (0..31)."""
    return ((r * 31 + 127) // 255, (g * 31 + 127) // 255, (b * 31 + 127) // 255)


def neogeo_to_hex(word: int) -> str:
    """Format Neo Geo word as standard 24-bit hex color string (#RRGGBB)."""
    r, g, b = neogeo_to_rgb24(word)
    return f"#{r:02X}{g:02X}{b:02X}"


def words_to_rgb_flat(words: Sequence[int]) -> list[int]:
    """Convert a sequence of Neo Geo words to a flat RGB list for PIL Image.putpalette."""
    flat = []
    for w in words:
        flat.extend(neogeo_to_rgb24(w))
    return flat


def load_custom_palettes(
    filepath: Path | None = None, *, strict: bool = False,
) -> dict[str, dict[str, list[int]]]:
    """Load custom palettes dictionary from JSON file."""
    path = filepath or PALETTES_JSON
    try:
        raw_data = json.loads(path.read_text(encoding="utf-8"))
        result = {}
        for fighter, variants in raw_data.items():
            result[fighter] = {}
            for var_key, words in variants.items():
                if strict and (not isinstance(words, list) or len(words) != 16):
                    raise ValueError(f"{fighter}/{var_key}: esperado um conjunto de 16 cores")
                parsed_words = []
                for val in words:
                    if isinstance(val, str):
                        parsed_words.append(int(val, 16))
                    elif strict and type(val) is not int:
                        raise ValueError(f"{fighter}/{var_key}: esperado hexadecimal ou inteiro")
                    else:
                        parsed_words.append(int(val))
                if strict and any(not 0 <= word <= 0xFFFF for word in parsed_words):
                    raise ValueError(f"{fighter}/{var_key}: cor fora do intervalo de 16 bits")
                result[fighter][var_key] = parsed_words
        return result
    except FileNotFoundError:
        return {}
    except (AttributeError, OSError, OverflowError, TypeError, ValueError) as exc:
        if strict:
            raise ValueError(f"Não foi possível ler {path.name}: {exc}") from exc
        return {}


def save_custom_palettes(data: dict[str, dict[str, list[int]]], filepath: Path | None = None) -> None:
    """Save custom palettes dictionary to JSON file in clean hex format."""
    path = filepath or PALETTES_JSON
    json_data = {}
    for fighter, variants in data.items():
        json_data[fighter] = {}
        for var_key, words in variants.items():
            json_data[fighter][var_key] = [f"0x{int(w) & 0xFFFF:04X}" for w in words]
    write_palette_file(path, json_data)


def write_palette_file(path: Path, data: dict) -> None:
    """Replace an editor palette file only after its complete contents are written."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as output:
            temporary = Path(output.name)
            json.dump(data, output, ensure_ascii=False, indent=2, sort_keys=True)
            output.write("\n")
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


@contextmanager
def lock_palette_file(path: Path):
    """Serialize palette store updates across running editors."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(path.suffix + ".lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            yield


def read_svc_raw_palette(svc_prog: bytes, pal_number: int) -> list[int]:
    """Read a 16-word palette directly from SVC program ROM."""
    offset = PALETTE_BASE + pal_number * 32
    if offset < 0 or offset + 32 > len(svc_prog):
        raise ValueError(f"Palette number {pal_number} outside SVC ROM bounds")
    raw = svc_prog[offset:offset + 32]
    return [int.from_bytes(raw[i:i + 2], "big") for i in range(0, 32, 2)]


def get_fighter_all_palettes(
    fighter_key: str,
    svc_prog: bytes,
    svc_table: int,
    custom_store: dict[str, dict[str, list[int]]] | None = None,
) -> dict[str, list[int]]:
    """Retrieve all 4 palettes (A, B, C, D) for a fighter.

    - A: Native SVC palette A (number = 0x100 + table * 0x80)
    - B: Native SVC palette B (number = 0x100 + table * 0x80 + 0x10)
    - C: Custom user palette C (or defaults to copy of A)
    - D: Custom user palette D (or defaults to copy of B)
    """
    num_a = 0x100 + svc_table * 0x80
    num_b = 0x100 + svc_table * 0x80 + 0x10

    pal_a = read_svc_raw_palette(svc_prog, num_a)
    pal_b = read_svc_raw_palette(svc_prog, num_b)

    store = custom_store if custom_store is not None else load_custom_palettes()
    f_data = store.get(fighter_key, {})

    pal_c = list(f_data.get("C", pal_a))
    if len(pal_c) < 16:
        pal_c = list(pal_a)

    pal_d = list(f_data.get("D", pal_b))
    if len(pal_d) < 16:
        pal_d = list(pal_b)

    return {
        "A": pal_a,
        "B": pal_b,
        "C": pal_c,
        "D": pal_d,
    }
