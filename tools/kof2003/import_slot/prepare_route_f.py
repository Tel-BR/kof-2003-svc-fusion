"""Build a private, deterministic Route F audio pack from verified donor files."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct
from tempfile import NamedTemporaryFile

PRIVATE = Path(__file__).resolve().parents[3] / "private"
PACK_NAME = "route-f.bin"
HEADER = struct.Struct("<4sHHI")
ENTRY = struct.Struct("<HBBB3xIII")
CATEGORIES = {"voice": 0, "sfx": 1}
REQUIRED = {"sample_id", "slot", "fighter", "role", "category", "offset", "length",
            "sha256", "descriptor_address"}
# gain_trim_db adjusts the mix; svc_row names the donor sound row a win pose plays (trio_win_sounds).
OPTIONAL = {"gain_trim_db", "svc_row"}
PAGE_SIZE = 256
# The donor's second V ROM sits right after the first one in the YM2610 ADPCM-A space.
V1_SIZE = 0x800000


TRIO_VOICE_MANIFEST = Path(__file__).with_name('trio_route_f.json')


def trio_word(slot, role, category, *, optional=False):
    entries = json.loads(TRIO_VOICE_MANIFEST.read_text(encoding='utf-8'))
    samples = [entry['sample_id'] for entry in entries
               if (entry['slot'], entry['role'], entry['category']) == (slot, role, category)]
    if optional and not samples:
        return None
    if len(samples) != 1 or not 1 <= samples[0] <= 0xFFE:
        raise ValueError(f'expected one Route F {role} {category} for slot ${slot:02X}')
    return 0xE000 | samples[0]


def trio_voice_word(slot, role):
    return trio_word(slot, role, 'voice')


def trio_sfx_word(slot, role):
    return trio_word(slot, role, 'sfx')


def trio_attack_voices(slot):
    """The slot's light (A/B) and heavy (C/D) attack voices, in that order."""
    return trio_voice_word(slot, 'attack-light'), trio_voice_word(slot, 'attack-heavy')


def trio_hit_voices(slot):
    """The slot's light ($3102), heavy ($3103) and hard ($3104) hit-reaction voices."""
    return (
        trio_voice_word(slot, 'hit-light'),
        trio_voice_word(slot, 'hit-heavy'),
        trio_voice_word(slot, 'hit-hard'),
    )


def trio_intro_word(slot):
    return trio_voice_word(slot, 'intro')


def trio_ko_word(slot):
    return trio_voice_word(slot, 'ko')


def trio_safe_fall_voice(slot):
    """The slot's break-fall ($0D5) Route F voice, or None when silent in SVC (Guile uses shared SFX)."""
    return trio_word(slot, 'safe-fall', 'voice', optional=True)


def trio_win_sounds(slot):
    """The slot's win-pose sounds, keyed by the SVC sound row its win animations play (Basic Combat 02).

    Each win entry of the manifest names its donor row (`svc_row`); a row appears once per slot.
    """
    entries = json.loads(TRIO_VOICE_MANIFEST.read_text(encoding='utf-8'))
    sounds = {}
    for entry in entries:
        if entry['slot'] != slot or not entry['role'].startswith('win'):
            continue
        row = entry.get('svc_row')
        if not isinstance(row, int) or row in sounds:
            raise ValueError(f"win sample {entry['sample_id']} needs its own svc_row")
        sounds[row] = 0xE000 | entry['sample_id']
    return sounds


def trio_special_sounds(slot):
    """The slot's special-move sounds, keyed by the SVC sound row the move requests (specials ticket 01)."""
    entries = json.loads(TRIO_VOICE_MANIFEST.read_text(encoding='utf-8'))
    sounds = {}
    for entry in entries:
        if entry['slot'] != slot or not entry['role'].startswith('special'):
            continue
        row = entry.get('svc_row')
        if not isinstance(row, int) or row in sounds:
            raise ValueError(f"special sample {entry['sample_id']} needs its own svc_row")
        sounds[row] = 0xE000 | entry['sample_id']
    return sounds


def private_path(path):
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(PRIVATE.resolve()) or resolved == PRIVATE.resolve():
        raise ValueError(f"path must resolve inside private/: {path}")
    return resolved


def checked_dump(path, expected_hash, label):
    data = private_path(path).read_bytes()
    if not data or hashlib.sha256(data).hexdigest() != expected_hash.lower():
        raise ValueError(f"donor {label} SHA-256 mismatch")
    return data


def integer(entry, key, minimum, maximum):
    value = entry[key]
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{key} must be an integer in [{minimum}, {maximum}]")
    return value


def gain_q15(level, trim):
    # The lower five M1 bits select the YM2610 instrument level. Use the
    # chip's attenuation curve at full total level, with centered pan.
    attenuation = 31 - (level & 31)
    if type(trim) not in (float, int) or not -120 <= trim <= 120:
        raise ValueError("gain_trim_db must be a finite number in [-120, 120]")
    gain = (15 - attenuation % 8) / (1 << (5 + attenuation // 8))
    fixed = round(gain * math.pow(10, trim / 20) * (1 << 15))
    if fixed > 0xFFFFFFFF:
        raise ValueError("gain_trim_db exceeds the Route F pack gain range")
    return fixed


def verified_sample(entry, v1, m1):
    if not isinstance(entry, dict) or REQUIRED - entry.keys() or entry.keys() - REQUIRED - OPTIONAL:
        raise ValueError("manifest entry fields must match the Route F metadata contract")
    sample_id = integer(entry, "sample_id", 1, 4094)
    slot = integer(entry, "slot", 0, 255)
    offset = integer(entry, "offset", 0, min(len(v1), 0x1000000) - 1)
    length = integer(entry, "length", PAGE_SIZE, min(len(v1), 0x1000000) - offset)
    address = integer(entry, "descriptor_address", 0, len(m1) - 6)
    if not all(isinstance(entry[key], str) and entry[key].strip() for key in ("fighter", "role")):
        raise ValueError("fighter and role must be non-empty strings")
    category = entry["category"]
    if not isinstance(category, str) or category not in CATEGORIES:
        raise ValueError("category must be voice or sfx")
    if offset % PAGE_SIZE or length % PAGE_SIZE:
        raise ValueError(f"sample {sample_id}: offset and length must be page-aligned")
    payload = v1[offset:offset + length]
    digest = entry["sha256"]
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
        raise ValueError(f"sample {sample_id}: invalid SHA-256 digest")
    if hashlib.sha256(payload).hexdigest() != digest.lower():
        raise ValueError(f"sample {sample_id}: SHA-256 mismatch")
    first, last, level = struct.unpack_from("<HHB", m1, address + 1)
    if first != offset // PAGE_SIZE or last != (offset + length) // PAGE_SIZE - 1:
        raise ValueError(f"sample {sample_id}: M1 descriptor page bounds mismatch")
    return sample_id, slot, CATEGORIES[category], level, gain_q15(level, entry.get("gain_trim_db", 0)), payload


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"duplicate manifest field: {key}")
        fields[key] = value
    return fields


def prepare(args):
    roms = private_path(args.rom_dir)
    if roms.name != "roms" or not roms.is_dir():
        raise ValueError("output must be the candidate's existing roms directory")
    pack = roms / PACK_NAME
    if pack.is_symlink() or pack.resolve() != pack:
        raise ValueError("output pack must resolve to a file inside the candidate ROM directory")
    manifest = json.loads(private_path(args.manifest).read_text(encoding="utf-8-sig"),
                          object_pairs_hook=unique_fields)
    if not isinstance(manifest, list) or not 1 <= len(manifest) <= 4094:
        raise ValueError("manifest must list 1 to 4094 Route F entries")
    v1 = checked_dump(args.donor_v1, args.v1_sha256, "V1")
    if getattr(args, "donor_v2", None) is not None:
        if not getattr(args, "v2_sha256", None):
            raise ValueError("donor V2 needs its SHA-256")
        if len(v1) != V1_SIZE:
            raise ValueError("donor V1 must be 8 MiB when a donor V2 follows it")
        v1 += checked_dump(args.donor_v2, args.v2_sha256, "V2")
    m1 = checked_dump(args.donor_m1, args.m1_sha256, "M1")
    samples = sorted((verified_sample(entry, v1, m1) for entry in manifest), key=lambda sample: sample[0])
    if len({sample[0] for sample in samples}) != len(samples):
        raise ValueError("duplicate sample_id in the manifest")

    payload_offset = HEADER.size + ENTRY.size * len(samples)
    end = payload_offset + sum(len(sample[-1]) for sample in samples)
    if end > 0xFFFFFFFF:
        raise ValueError("payload exceeds the Route F pack size limit")
    temp = None
    try:
        with NamedTemporaryFile(dir=roms, prefix=".route-f-", delete=False) as output:
            temp = Path(output.name)
            output.write(HEADER.pack(b"RTF\x00", 1, len(samples), payload_offset))
            offset = payload_offset
            for sample_id, slot, category, level, gain, payload in samples:
                output.write(ENTRY.pack(sample_id, slot, category, level, gain, offset, len(payload)))
                offset += len(payload)
            for *_, payload in samples:
                output.write(payload)
        temp.replace(pack)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
    return pack


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("manifest", "donor-v1", "donor-m1", "rom-dir"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--v1-sha256", required=True)
    parser.add_argument("--donor-v2", type=Path, help="second donor V ROM, mapped after an 8 MiB V1")
    parser.add_argument("--v2-sha256")
    parser.add_argument("--m1-sha256", required=True)
    try:
        pack = prepare(parser.parse_args())
    except (OSError, ValueError) as error:
        parser.exit(1, f"Cannot prepare Route F pack: {error}\n")
    print(f"Prepared {pack}")


if __name__ == "__main__":
    main()
