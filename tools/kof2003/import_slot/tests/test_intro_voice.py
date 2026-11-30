"""Clean installation of one imported round-intro voice (pre-fight intro, ticket 04).

Every ROM here is synthetic: zero-filled images with the real table addresses, an invented
sample and invented priority, level and placeholder values. No game data.
"""
import dataclasses
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import intro_voice as V  # noqa: E402

SAMPLE = bytes(range(256)) * 3  # three invented pages
M1_SIZE, V2_SIZE, PD_SIZE, SVC_V1_SIZE = 0x80000, 0x800000, 0x100000, 0x100000
SVC_OFFSET, SVC_ROW = 0x40000, 0x5000


def put16(data, at, value):
    data[at:at + 2] = value.to_bytes(2, 'little')


def kof_m1():
    """Directory, validity maps and empty rows laid out as in the KOF 2003 driver."""
    m1 = bytearray(M1_SIZE)
    for group, (base, validity) in enumerate(zip(V.TABLE_BASES, V.VALIDITY_MAPS)):
        put16(m1, V.TABLE_DIRECTORY + 2 * group, base)
        put16(m1, V.VALIDITY_DIRECTORY + 2 * group, validity)
    for group in range(8):  # empty placeholder rows: pages 0-0 with invented first and last bytes
        for row in range(V.row_count(m1, group)):
            at = V.TABLE_BASES[group] + 6 * row
            m1[at], m1[at + 5] = 0x07, 0x99
    return m1


def svc_sources(priority=0x55, level=0xC3):
    v1 = bytearray(SVC_V1_SIZE)
    v1[SVC_OFFSET:SVC_OFFSET + len(SAMPLE)] = SAMPLE
    m1 = bytearray(M1_SIZE)
    first = SVC_OFFSET >> 8
    m1[SVC_ROW:SVC_ROW + 6] = bytes([priority]) + first.to_bytes(2, 'little') \
        + (first + 2).to_bytes(2, 'little') + bytes([level])
    return bytes(v1), bytes(m1)


VOICE = V.IntroVoice(
    fighter='Test', slot=0x30, svc_offset=SVC_OFFSET, size=len(SAMPLE),
    sha256=hashlib.sha256(SAMPLE).hexdigest(), svc_descriptor=SVC_ROW, svc_word=0x09CA,
    first_page=0xCDAA, group=1, index=2, request=0x4F)


def roms():
    return {'271-m1c.m1': bytes(kof_m1()), '271-v2c.v2': bytes(V2_SIZE), '271-pd.bin': bytes(PD_SIZE)}


def test_voice_is_placed_described_enabled_and_requested():
    svc_v1, svc_m1 = svc_sources()
    out = V.install(roms(), svc_v1, svc_m1, VOICE)
    v2_at = 0xCDAA * 256 - 0x800000
    assert out['271-v2c.v2'][v2_at:v2_at + len(SAMPLE)] == SAMPLE
    row = 0x4410 + 6 * 2
    assert out['271-m1c.m1'][row:row + 6] == bytes([0x55, 0xAA, 0xCD, 0xAC, 0xCD, 0xC3])
    assert out['271-m1c.m1'][0x3F04] == 0x20
    assert out['271-pd.bin'][0x16D60:0x16D62] == bytes([0x1A, 0x02])
    assert VOICE.sound_word == 0x404F


def test_nothing_else_changes():
    before = roms()
    svc_v1, svc_m1 = svc_sources()
    after = V.install(before, svc_v1, svc_m1, VOICE)
    changed = {name: sum(a != b for a, b in zip(before[name], after[name])) for name in before}
    assert changed == {'271-v2c.v2': len(SAMPLE) - 3,  # each invented page starts with a zero byte
                       '271-m1c.m1': 6 + 1,              # the whole row and one validity byte
                       '271-pd.bin': 2}


def test_installing_again_is_byte_identical():
    svc_v1, svc_m1 = svc_sources()
    once = V.install(roms(), svc_v1, svc_m1, VOICE)
    assert V.install(once, svc_v1, svc_m1, VOICE) == once


def test_pages_read_by_any_driver_table_are_refused():
    svc_v1, svc_m1 = svc_sources()
    images = roms()
    m1 = bytearray(images['271-m1c.m1'])
    at = V.TABLE_BASES[8] + 11 * 5  # a group-8 row covering the target run
    put16(m1, at + 1, 0xCDA0)
    put16(m1, at + 3, 0xCDB0)
    images['271-m1c.m1'] = bytes(m1)
    with pytest.raises(ValueError, match='group 8 row 5'):
        V.install(images, svc_v1, svc_m1, VOICE)


def test_disabled_adpcm_b_fillers_do_not_block_the_run():
    svc_v1, svc_m1 = svc_sources()
    images = roms()
    m1 = bytearray(images['271-m1c.m1'])
    at = V.TABLE_BASES[9] + 13 * 3  # disabled whole-V filler, as rows 0-16 of the stock table
    put16(m1, at + 1, 0x0000)
    put16(m1, at + 3, 0xFFFF)
    images['271-m1c.m1'] = bytes(m1)
    V.install(images, svc_v1, svc_m1, VOICE)
    m1[V.VALIDITY_MAPS[9]] = 0x10  # enable row 3
    images['271-m1c.m1'] = bytes(m1)
    with pytest.raises(ValueError, match='group 9 row 3'):
        V.install(images, svc_v1, svc_m1, VOICE)


@pytest.mark.parametrize('taken', ['row', 'request'])
def test_a_driver_row_or_request_in_use_is_refused(taken):
    svc_v1, svc_m1 = svc_sources()
    images = roms()
    name, at = ('271-m1c.m1', 0x441C + 1) if taken == 'row' else ('271-pd.bin', 0x16D60)
    data = bytearray(images[name])
    data[at] = 0x33
    images[name] = bytes(data)
    with pytest.raises(ValueError, match='in use'):
        V.install(images, svc_v1, svc_m1, VOICE)


def test_wrong_sample_or_svc_descriptor_is_refused():
    svc_v1, svc_m1 = svc_sources()
    with pytest.raises(ValueError, match='SHA-256'):
        V.install(roms(), svc_v1[:SVC_OFFSET] + b'\x01' + svc_v1[SVC_OFFSET + 1:], svc_m1, VOICE)
    bad = bytearray(svc_m1)
    bad[SVC_ROW + 3] ^= 1
    with pytest.raises(ValueError, match='SVC descriptor'):
        V.install(roms(), svc_v1, bytes(bad), VOICE)


@pytest.mark.parametrize('index', [0, 1, 3])
def test_an_index_the_driver_interrupt_takes_as_a_command_is_refused(index):
    # The Z80 NMI handles bytes $00, $01 and $03 itself unless the main loop is already
    # waiting for the argument, so such an index can reach the driver as a system command.
    svc_v1, svc_m1 = svc_sources()
    with pytest.raises(ValueError, match='argument'):
        V.install(roms(), svc_v1, svc_m1, dataclasses.replace(VOICE, index=index))


def test_guile_round_start_voice_declaration():
    voice = V.GUILE
    assert (voice.slot, voice.svc_offset, voice.size, voice.first_page, voice.last_page) == (
        0x30, 0x52C900, 7424, 0xCDAA, 0xCDC6)
    assert (voice.group, voice.index, voice.request, voice.svc_word, voice.sound_word) == (
        1, 2, 0x4F, 0x09CA, 0x404F)
    assert voice.command == 0x1A02
    assert voice.sha256 == '0f4ac786ea212f9d737aebb91c49e34ab798192634ab8249bd15dcb9f09c8b8f'


def test_split_voice_across_v2_and_v1_is_placed_described_enabled_and_requested():
    svc_v1, svc_m1 = svc_sources()
    split = dataclasses.replace(
        VOICE,
        continuation=V.VoiceContinuation(
            first_pages=1, step=5, first_page=0x4EDA, group=1, index=0x30, request=0x52))
    images = {**roms(), '271-v1c.v1': bytes(V2_SIZE)}
    out = V.install(images, svc_v1, svc_m1, split)
    v2_at = (0xCDAA - 0x8000) * 256
    v1_at = 0x4EDA * 256
    assert out['271-v2c.v2'][v2_at:v2_at + 256] == SAMPLE[:256]
    assert out['271-v1c.v1'][v1_at:v1_at + 512] == SAMPLE[256:]
    row1 = 0x4410 + 6 * 2
    row2 = 0x4410 + 6 * 0x30
    assert out['271-m1c.m1'][row1:row1 + 6] == bytes([0x55, 0xAA, 0xCD, 0xAA, 0xCD, 0xC3])
    assert out['271-m1c.m1'][row2:row2 + 6] == bytes([0x55, 0xDA, 0x4E, 0xDB, 0x4E, 0xC3])
    assert out['271-m1c.m1'][0x3F04] == 0x20
    assert out['271-m1c.m1'][0x3F0A] == 0x80
    assert out['271-pd.bin'][0x16D60:0x16D62] == bytes([0x1A, 0x02])
    assert out['271-pd.bin'][0x16D66:0x16D68] == bytes([0x1A, 0x30])
    assert split.sound_words == (0x404F, 0x4052)
    assert V.install(out, svc_v1, svc_m1, split) == out


def test_dhalsim_round_start_voice_declaration():
    voice = V.DHALSIM
    assert V.VOICES['dhalsim'] is voice
    assert (voice.slot, voice.svc_offset, voice.size, voice.svc_descriptor, voice.svc_word) == (
        0x31, 0x110700, 71 * 256, 0x5C6A, 0x0A18)
    assert voice.sha256 == '34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8'
    assert [(p.first_page, p.last_page, p.group, p.index, p.request, p.sound_word, p.command, p.step)
            for p in voice.parts] == [
        (0xC060, 0xC06E, 1, 0x2F, 0x51, 0x4051, 0x1A2F, None),
        (0x4EDA, 0x4F11, 1, 0x30, 0x52, 0x4052, 0x1A30, 6),
    ]
    assert voice.sound_words == (0x4051, 0x4052)
