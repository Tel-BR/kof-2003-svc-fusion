"""YM2610 sample key-on logs from the native player (pre-fight intro, ticket 04).

The logs here are invented register writes, not game data.
"""
import pytest

from match.ym_trace import KeyOn, interruptions, keyons, read_log


def adpcm_a(frame, channel, start, end):
    """Register writes the sound driver makes to start one ADPCM-A channel."""
    return "".join(f"{frame}\t0\tB\t{reg:02x}\t{value:02x}\n" for reg, value in (
        (0x10 + channel, start & 0xFF), (0x18 + channel, start >> 8),
        (0x20 + channel, end & 0xFF), (0x28 + channel, end >> 8), (0x00, 1 << channel)))


def test_adpcm_a_key_on_carries_the_channel_page_range():
    events = keyons(read_log(adpcm_a(100, 3, 0xCDAA, 0xCDC6)))
    assert events == [KeyOn(frame=100, engine="A", channel=3, start=0xCDAA, end=0xCDC6)]


def test_one_key_on_write_can_start_several_channels():
    log = adpcm_a(7, 0, 0x2065, 0x206F) + "7\t0\tB\t11\t70\n7\t0\tB\t19\t20\n7\t0\tB\t21\t79\n" \
        "7\t0\tB\t29\t20\n7\t0\tB\t00\t03\n"
    starts = [(e.channel, e.start, e.end) for e in keyons(read_log(log))]
    assert starts == [(0, 0x2065, 0x206F), (0, 0x2065, 0x206F), (1, 0x2070, 0x2079)]


def test_dump_write_starts_nothing():
    log = adpcm_a(5, 2, 0x1000, 0x1001) + "6\t0\tB\t00\t84\n"
    assert [e.frame for e in keyons(read_log(log))] == [5]


def test_adpcm_b_start_bit_reports_its_range():
    log = "".join(f"9\t0\tA\t{reg:02x}\t{value:02x}\n" for reg, value in (
        (0x12, 0x90), (0x13, 0xFC), (0x14, 0x4C), (0x15, 0xFE), (0x10, 0x80)))
    assert keyons(read_log(log)) == [KeyOn(frame=9, engine="B", channel=0, start=0xFC90, end=0xFE4C)]


def test_malformed_line_is_refused_with_its_number():
    with pytest.raises(ValueError, match="line 2"):
        read_log("1\t0\tB\t00\t01\n1\t0\tC\t00\t01\n")


def test_a_sample_restarted_on_its_channel_before_its_end_is_an_interruption():
    # 29 pages play for about 47.5 frames at 18.5 kHz, so frame 120 is still inside it.
    log = adpcm_a(100, 4, 0x2065, 0x2081) + adpcm_a(120, 4, 0xCDAA, 0xCDC6)
    cut = interruptions(read_log(log))
    assert [(c.victim.start, c.intruder.start, c.frame) for c in cut] == [(0x2065, 0xCDAA, 120)]


def test_a_finished_sample_or_another_channel_is_not_an_interruption():
    log = adpcm_a(100, 4, 0x2065, 0x2066) + adpcm_a(110, 4, 0xCDAA, 0xCDC6) \
        + adpcm_a(111, 5, 0x3000, 0x3010)
    assert interruptions(read_log(log)) == []


def test_a_dump_before_the_end_is_an_interruption_without_intruder():
    log = adpcm_a(100, 4, 0x2065, 0x2081) + "110\t0\tB\t00\t90\n"
    cut = interruptions(read_log(log))
    assert [(c.victim.start, c.intruder, c.frame) for c in cut] == [(0x2065, None, 110)]
