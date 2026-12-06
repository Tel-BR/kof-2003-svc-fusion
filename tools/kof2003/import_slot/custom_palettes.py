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
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Sequence

HERE = Path(__file__).resolve().parent
# The one saved source of Color Edit's C and D palettes, read by the editor and the trio build.
# It holds game-derived colours, so it lives under the git-ignored private/.
PALETTES_JSON = HERE.parents[2] / "private" / "color-edit" / "custom_palettes.json"
SAVED_VARIANTS = ("C", "D")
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


def read_saved_palettes(filepath: Path | None = None) -> tuple[dict[str, dict[str, list[int]]], str | None]:
    """Read one consistent snapshot of the saved C and D palettes and the SHA-256 of its bytes.

    An absent store is an empty snapshot (digest None): every variant keeps its generated colours.
    Anything else that is not a valid store raises ValueError naming the file and, whenever
    possible, the fighter and variant, so a candidate is never published from it.
    """
    path = filepath or PALETTES_JSON
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return {}, None
    except OSError as exc:
        raise ValueError(f"{path.name}: não foi possível ler o arquivo ({exc})") from exc
    return _parse_store(raw, path.name), hashlib.sha256(raw).hexdigest()


def _parse_store(raw: bytes, name: str) -> dict[str, dict[str, list[int]]]:
    try:
        data = json.loads(raw.decode("utf-8"))
    except ValueError as exc:
        raise ValueError(f"{name}: arquivo ilegível ({exc})") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{name}: esperado um objeto com um item por lutador")
    result = {}
    for fighter, variants in data.items():
        if not isinstance(variants, dict):
            raise ValueError(f"{name}: {fighter}: esperado um objeto com as variantes C e D")
        result[fighter] = {}
        for variant, words in variants.items():
            where = f"{name}: {fighter}/{variant}"
            if variant not in SAVED_VARIANTS:
                raise ValueError(f"{where}: só as variantes C e D podem ser salvas")
            if not isinstance(words, list) or len(words) != 16:
                raise ValueError(f"{where}: esperado um conjunto de 16 cores")
            parsed = []
            for value in words:
                if isinstance(value, str):
                    try:
                        value = int(value, 16)
                    except ValueError:
                        raise ValueError(f"{where}: {value!r} não é hexadecimal") from None
                elif type(value) is not int:
                    raise ValueError(f"{where}: esperado hexadecimal ou inteiro, não {value!r}")
                if not 0 <= value <= 0xFFFF:
                    raise ValueError(f"{where}: cor fora do intervalo de 16 bits sem sinal")
                parsed.append(value)
            result[fighter][variant] = parsed
    return result


def load_custom_palettes(
    filepath: Path | None = None, *, strict: bool = False,
) -> dict[str, dict[str, list[int]]]:
    """Load custom palettes dictionary from JSON file; strict refuses an invalid store."""
    try:
        return read_saved_palettes(filepath)[0]
    except ValueError:
        if strict:
            raise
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


def generated_variant(words: Sequence[int], variant: str) -> list[int]:
    """The C or D colours the trio build generates from A or B when nothing is saved."""
    import svc_solo_slice as svc

    delta = svc.HUE_SHIFT_DELTAS["ABCD".index(variant)]
    return [words[0], *(svc.adjust_color(word, delta) if delta else word for word in words[1:])]


def get_fighter_all_palettes(
    fighter_key: str,
    svc_prog: bytes,
    svc_table: int,
    custom_store: dict[str, dict[str, list[int]]] | None = None,
) -> dict[str, list[int]]:
    """Retrieve all 4 palettes (A, B, C, D) of the Standing Idle slot, as the trio build installs them.

    - A: Native SVC palette A (number = 0x100 + table * 0x80)
    - B: Native SVC palette B (number = 0x100 + table * 0x80 + 0x10)
    - C: Saved palette C, or the build's generated C (A hue-shifted)
    - D: Saved palette D, or the build's generated D (B hue-shifted)
    """
    num_a = 0x100 + svc_table * 0x80
    num_b = 0x100 + svc_table * 0x80 + 0x10

    pal_a = read_svc_raw_palette(svc_prog, num_a)
    pal_b = read_svc_raw_palette(svc_prog, num_b)

    store = custom_store if custom_store is not None else load_custom_palettes(strict=True)
    f_data = store.get(fighter_key, {})

    return {
        "A": pal_a,
        "B": pal_b,
        "C": list(f_data["C"]) if "C" in f_data else generated_variant(pal_a, "C"),
        "D": list(f_data["D"]) if "D" in f_data else generated_variant(pal_b, "D"),
    }
