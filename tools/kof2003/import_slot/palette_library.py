"""Private native palette presets and an importer for the XI Guile MUGEN pack."""
from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from io import BytesIO
import json
from pathlib import Path
import re
import struct

from PIL import Image

from custom_palettes import lock_palette_file, rgb24_to_rgb5, rgb5_to_neogeo, write_palette_file


def _palette(words: Sequence[int]) -> tuple[int, ...]:
    if len(words) != 16 or any(type(word) is not int or not 0 <= word <= 0xFFFF for word in words):
        raise ValueError("A paleta precisa ter 16 palavras Neo Geo de 16 bits.")
    return tuple(words)


class PaletteLibrary:
    def __init__(self, path: Path):
        self.path = path

    def _read(self) -> dict[str, dict[str, tuple[int, ...]]]:
        try:
            raw = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return {}
        try:
            return {
                fighter: {name: _palette(words) for name, words in entries.items()}
                for fighter, entries in json.loads(raw).items()
            }
        except (AttributeError, TypeError, ValueError) as exc:
            raise ValueError(f"Biblioteca de paletas inválida: {self.path.name}.") from exc

    def entries(self, fighter: str) -> dict[str, tuple[int, ...]]:
        return self._read().get(fighter, {})

    def save(self, fighter: str, name: str, words: Sequence[int]) -> None:
        name = name.strip()
        if not name:
            raise ValueError("Dê um nome à paleta antes de guardar.")
        palette = _palette(words)
        with lock_palette_file(self.path):
            data = self._read()
            entries = data.setdefault(fighter, {})
            if name in entries and entries[name] != palette:
                raise ValueError(f'A paleta "{name}" já existe. Escolha outro nome.')
            entries[name] = palette
            write_palette_file(self.path, data)

    def import_xi_guile(
        self, pack: Path, native_idle: Iterable[Image.Image], reference: Sequence[int],
    ) -> tuple[str, ...]:
        act_directory = pack / "Act"
        files = sorted(
            (path for path in act_directory.iterdir() if path.is_file() and path.suffix.lower() == ".act"),
            key=lambda path: (path.stem.casefold(), path.name),
        )
        if not files:
            raise ValueError("Nenhuma paleta .act na pasta Act do pacote Guile XI.")
        indices = _match_idle(native_idle, _read_xi_idle(pack / "Resources"))
        baseline = _palette(reference)
        converted = []
        for path in files:
            raw = path.read_bytes()
            if len(raw) != 768:
                raise ValueError(f"{path.name}: esperado um arquivo .act de 768 bytes.")
            words = [baseline[0]]
            for target in range(1, 16):
                offset = 3 * (255 - indices[target])
                color = rgb24_to_rgb5(*raw[offset:offset + 3])
                words.append(rgb5_to_neogeo(*color, dark=baseline[target] >> 15))
            converted.append((path.stem, tuple(words)))
        added = []
        with lock_palette_file(self.path):
            data = self._read()
            entries = data.setdefault("guile", {})
            seen = set(entries.values())
            for stem, palette in converted:
                if palette in seen:
                    continue
                name = stem
                suffix = 2
                while name in entries:
                    name = f"{stem} ({suffix})"
                    suffix += 1
                entries[name] = palette
                seen.add(palette)
                added.append(name)
            if added:
                write_palette_file(self.path, data)
        return tuple(added)


def _read_xi_idle(resources: Path) -> list[Image.Image]:
    air = (resources / "animations.air").read_text(encoding="latin-1")
    actions = re.split(r"(?im)^\s*\[begin action\s+(\d+)\s*\][^\r\n]*", air)
    idle = next((body for number, body in zip(actions[1::2], actions[2::2]) if number == "0"), "")
    keys = dict.fromkeys(
        (int(group), int(image))
        for group, image in re.findall(r"(?m)^\s*(\d+)\s*,\s*(\d+)\s*,", idle)
    )
    sff_path = resources / "guile.sff"
    raw = sff_path.read_bytes()
    if not keys:
        raise ValueError("animations.air: não encontrei a pose parada do Guile XI.")
    if len(raw) < 512 or not raw.startswith(b"ElecbyteSpr\0") or raw[15] != 1:
        raise ValueError(f"{sff_path.name}: esperado um SFF v1 do Guile XI.")
    count, offset, header_size = struct.unpack_from("<III", raw, 20)
    spans = []
    entries = {}
    if header_size != 32 or count > len(raw) // header_size:
        raise ValueError(f"{sff_path.name}: cabeçalho SFF inválido.")
    for _ in range(count):
        if not 512 <= offset <= len(raw) - header_size:
            raise ValueError(f"{sff_path.name}: registro SFF inválido.")
        following, length, _, _, group, image, link = struct.unpack_from("<IIhhHHH", raw, offset)
        start = offset + header_size
        if length:
            span = (start, following or min(start + length, len(raw)))
            if not start < span[1] <= len(raw):
                raise ValueError(f"{sff_path.name}: imagem SFF inválida.")
        else:
            if link >= len(spans):
                raise ValueError(f"{sff_path.name}: referência SFF inválida.")
            span = spans[link]
        spans.append(span)
        entries[group, image] = span
        offset = following
    poses = []
    for key in keys:
        if key not in entries:
            raise ValueError(f"{sff_path.name}: pose parada incompleta.")
        start, end = entries[key]
        try:
            with Image.open(BytesIO(raw[start:end]), formats=["PCX"]) as sprite:
                if sprite.mode not in ("L", "P"):
                    raise ValueError("a pose parada precisa usar cores indexadas")
                poses.append(Image.frombytes("L", sprite.size, sprite.tobytes()))
        except (OSError, ValueError) as exc:
            raise ValueError(f"{sff_path.name}: imagem inválida na pose parada ({exc}).") from exc
    return poses


def _poses_by_outline(
    images: Iterable[Image.Image], *, mirror: bool = False,
) -> dict[tuple[tuple[int, int], bytes], set[bytes]]:
    outlines = defaultdict(set)
    for image in images:
        indexed = Image.frombytes("L", image.size, image.tobytes())
        bbox = indexed.getbbox()
        if bbox is None:
            continue
        cropped = indexed.crop(bbox)
        if mirror:
            cropped = cropped.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        pixels = cropped.tobytes()
        outlines[cropped.size, bytes(bool(pixel) for pixel in pixels)].add(pixels)
    return outlines


def _match_idle(native: Iterable[Image.Image], mugen: Iterable[Image.Image]) -> dict[int, int]:
    target = _poses_by_outline(native)
    source = _poses_by_outline(mugen, mirror=True)
    if not target or target.keys() != source.keys():
        raise ValueError("As silhuetas da pose parada não correspondem ao perfil Guile XI.")
    votes = defaultdict(Counter)
    for outline, target_poses in target.items():
        for dst in target_poses:
            for src in source[outline]:
                for target_index, source_index in zip(dst, src):
                    if target_index:
                        votes[target_index][source_index] += 1
    if set(votes) != set(range(1, 16)):
        raise ValueError("O mapeamento do Guile XI precisa cobrir as 15 cores visíveis do SVC.")
    if sorted(map(len, votes.values())) != [1] * 14 + [2]:
        raise ValueError("O SFF do Guile XI precisa ter uma única cor compartilhada no SVC.")
    indices = {}
    for index, counts in votes.items():
        most_common = counts.most_common(2)
        if len(most_common) == 2 and most_common[0][1] == most_common[1][1]:
            raise ValueError(f"Mapeamento ambíguo na cor {index} do SVC.")
        indices[index] = most_common[0][0]
    if len(set(indices.values())) != len(indices):
        raise ValueError("A distribuição das cores do SFF não corresponde ao perfil do Guile XI.")
    return indices
