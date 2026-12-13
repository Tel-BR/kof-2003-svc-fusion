"""Proof of the trio candidate preparation CLI using the owner's private inputs."""

import hashlib
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import prepare_trio_route_f  # noqa: E402

PRIVATE = ROOT / 'private'
DONOR = PRIVATE / 'work/decryption-mame/results'
SELECTION = PRIVATE / 'work/special-ops-trio/cand-selection/roms'
STOCK = DONOR / 'kof2003-port'
SCRIPT = ROOT / 'tools/kof2003/import_slot/prepare_trio_route_f.py'


def test_trio_preparation_preserves_stock_audio_and_builds_the_same_pack_twice():
    if not all(path.is_dir() for path in (DONOR / 'svc-port', SELECTION, STOCK)):
        pytest.skip('requires approved Selection and private stock and donor dumps')

    with TemporaryDirectory(dir=PRIVATE) as temporary:
        outputs = []
        for name in ('first', 'second', 'control'):
            output = Path(temporary) / name
            result = subprocess.run([
                sys.executable, str(SCRIPT), '--selection', str(SELECTION),
                '--stock', str(STOCK), '--svc-dir', str(DONOR / 'svc-port'),
                '--svc-program', str(DONOR / 'svc-program-mame/maincpu.bin'),
                '--output', str(output),
                *(['--unvoiced'] if name == 'control' else []),
            ], capture_output=True, text=True, timeout=90)
            assert result.returncode == 0, result.stderr
            outputs.append(output / 'roms')

        for name, digest in {
            '271-v1c.v1': 'd62cfd0bbe4974c6e2d4a0968ea8f38ae9a2b06220da11dbb6b3ed912bda0f28',
            '271-v2c.v2': 'e10f0698963c5d17012558c44340ae58543f192d9fae51c7539dfbe2cfdd726a',
            '271-m1c.m1': '13e6ed399292eff412d5c7ddb2285111afda8342efb06ba6d2d865775abfadc6',
        }.items():
            assert hashlib.sha256((outputs[0] / name).read_bytes()).hexdigest() == digest
        table = slice(0x016CC2, 0x018860)
        assert (outputs[0] / '271-pd.bin').read_bytes()[table] == (STOCK / '271-pd.bin').read_bytes()[table]

        assert not (outputs[2] / 'route-f.bin').exists()
        assert (outputs[2] / '271-pd.bin').read_bytes()[table] == (STOCK / '271-pd.bin').read_bytes()[table]
        pack = (outputs[0] / 'route-f.bin').read_bytes()
        assert pack == (outputs[1] / 'route-f.bin').read_bytes()
        assert struct.unpack_from('<4sHHI', pack) == (b'RTF\x00', 1, 54, 1092)
        descriptor = struct.Struct('<HBBB3xIII')
        assert [descriptor.unpack_from(pack, 12 + 20 * index)[:3] for index in range(35)] == [
            (1, 0x30, 0), (2, 0x31, 0), (3, 0x32, 0),
            (4, 0x30, 0), (5, 0x31, 0), (6, 0x32, 0),
            (7, 0x30, 0), (8, 0x30, 0), (9, 0x31, 0), (10, 0x31, 0), (11, 0x32, 0), (12, 0x32, 0),
            (13, 0x31, 1),
            (14, 0x30, 0), (15, 0x30, 0), (16, 0x30, 0),
            (17, 0x31, 0), (18, 0x31, 0), (19, 0x31, 0),
            (20, 0x32, 0), (21, 0x32, 0), (22, 0x32, 0),
            (23, 0x31, 0), (24, 0x32, 0),
            # Win poses (Basic Combat 02): Guile's two, Dhalsim's one, Chun-Li's three.
            (25, 0x30, 0), (26, 0x30, 0), (27, 0x31, 0), (28, 0x32, 0), (29, 0x32, 0), (30, 0x32, 0),
            # Guile's specials & ground command attacks: Sonic Boom, Somersault Kick, Spin/Sobat.
            (31, 0x30, 0), (32, 0x30, 1), (33, 0x30, 0), (34, 0x30, 1), (35, 0x30, 1),
        ]
        # Dhalsim's stretch effect is read past V1, from the second donor V ROM.
        _, _, _, _, _, stretch_offset, stretch_length = descriptor.unpack_from(pack, 12 + 20 * 12)
        assert stretch_length == 5376
        donor_v2 = (DONOR / 'svc-port/269-v2.v2').read_bytes()
        assert pack[stretch_offset:stretch_offset + 5376] == donor_v2[0x398A00:0x398A00 + 5376]
        _, _, _, _, _, offset, length = descriptor.unpack_from(pack, 32)
        assert length == 71 * 256
        donor_voice = (DONOR / 'svc-port/269-v1.v1').read_bytes()[0x110700:0x114E00]
        assert pack[offset:offset + length] == donor_voice
        _, _, _, _, _, ko_offset, ko_length = descriptor.unpack_from(pack, 12 + 20 * 3)
        assert ko_length == 14080
        assert pack[ko_offset:ko_offset + ko_length] == (DONOR / 'svc-port/269-v1.v1').read_bytes()[0x334400:0x334400 + 14080]

        first_hashes = prepare_trio_route_f.rom_hashes(outputs[0])
        second_hashes = prepare_trio_route_f.rom_hashes(outputs[1])
        assert first_hashes == second_hashes
        assert {'271-pd.bin', '271-s1.s1', 'selection-c9.bin', 'selection-c10.bin', 'route-f.bin'} <= set(first_hashes)

        # Relocated universal voice dispatcher ($018E6E, $3100..$310F): stock 37 entries preserved,
        # cap raised to $3F, trio KO screams wired only in $3106 and $310F (silent on DOWN), and the
        # trio's light and heavy attack voices in $3100 and $3101, which follow the $7100/$7101 swing.
        import match_install as match
        stock_pd = (STOCK / '271-pd.bin').read_bytes()
        out_pd = (outputs[0] / '271-pd.bin').read_bytes()
        assert int.from_bytes(out_pd[match.VOICE_DISPATCH_CAP:match.VOICE_DISPATCH_CAP + 2], 'big') == 0x003F
        ko_words = {0x30: 0xE004, 0x31: 0xE005, 0x32: 0xE006}
        attack_words = {0x30: (0xE007, 0xE008), 0x31: (0xE009, 0xE00A), 0x32: (0xE00B, 0xE00C)}
        hit_words = {0x30: (0xE00E, 0xE00F, 0xE010), 0x31: (0xE011, 0xE012, 0xE013),
                     0x32: (0xE014, 0xE015, 0xE016)}
        for row in range(match.VOICE_SLOTS):
            expected_dst = match.VOICE_TABLE_DEST + row * 2 * match.ID_COUNT
            assert int.from_bytes(out_pd[match.VOICE_POINTER_TABLE + 4 * row:match.VOICE_POINTER_TABLE + 4 * row + 4], 'big') == expected_dst
            stock_src = int.from_bytes(stock_pd[match.VOICE_POINTER_TABLE + 4 * row:match.VOICE_POINTER_TABLE + 4 * row + 4], 'big')
            assert out_pd[expected_dst:expected_dst + 74] == stock_pd[stock_src:stock_src + 74]
            for slot, word in ko_words.items():
                got = int.from_bytes(out_pd[expected_dst + 2 * slot:expected_dst + 2 * slot + 2], 'big')
                light, heavy = attack_words[slot]
                hit_light, hit_heavy, hit_hard = hit_words[slot]
                assert got == {match.VOICE_SLOT_KO: word, match.VOICE_SLOT_KO_ALT: word,
                               match.VOICE_SLOT_ATTACK_LIGHT: light,
                               match.VOICE_SLOT_ATTACK_HEAVY: heavy,
                               match.VOICE_SLOT_HIT_LIGHT: hit_light,
                               match.VOICE_SLOT_HIT_HEAVY: hit_heavy,
                               match.VOICE_SLOT_HIT_HARD: hit_hard}.get(row, 0)


def test_prepare_rejects_output_outside_private(tmp_path):
    if not all(path.is_dir() for path in (DONOR / 'svc-port', SELECTION, STOCK)):
        pytest.skip('requires approved Selection and private stock and donor dumps')
    args = SimpleNamespace(
        selection=SELECTION,
        stock=STOCK,
        svc_dir=DONOR / 'svc-port',
        svc_program=DONOR / 'svc-program-mame/maincpu.bin',
        output=tmp_path / 'outside-private',
        unvoiced=False,
    )
    with pytest.raises(ValueError, match='private/'):
        prepare_trio_route_f.prepare(args)


def test_rom_hashes_returns_sorted_sha256_map_and_rejects_subdirectories(tmp_path):
    (tmp_path / 'b.bin').write_bytes(b'bravo')
    (tmp_path / 'a.bin').write_bytes(b'alpha')
    assert prepare_trio_route_f.rom_hashes(tmp_path) == {
        'a.bin': hashlib.sha256(b'alpha').hexdigest(),
        'b.bin': hashlib.sha256(b'bravo').hexdigest(),
    }
    (tmp_path / 'nested').mkdir()
    with pytest.raises(ValueError, match='only files'):
        prepare_trio_route_f.rom_hashes(tmp_path)
