"""YM2610 sample key-on logs from the native player (pre-fight intro, ticket 04).

A player built with the CMake option KOF2003_YM_TRACE and the hook from
ym_trace_hook.py writes one line per sample register write when KOF_YM_TRACE names a
log file: "<frame>\t<z80 clock>\t<A|B>\t<register hex>\t<value hex>". Port B carries
the six ADPCM-A channels (key-on register $00, start pages $10-$1D, end pages $20-$2D)
and port A the ADPCM-B registers $10-$15.

    py -3 -m match.ym_trace LOG [--first F] [--last L]

lists the key-ons and any sample cut before its end. Logs describe the game's sound
program at work: keep them under private/.
"""
import argparse
import sys
from dataclasses import dataclass
from typing import NamedTuple, Optional

ADPCM_A_RATE = 8_000_000 / 432  # samples per second of each ADPCM-A channel
FRAME_RATE = 59.185606          # Neo Geo video frames per second
SAMPLES_PER_PAGE = 512          # 256 bytes of 4-bit ADPCM


class Write(NamedTuple):
    frame: int
    clock: int
    port: str
    register: int
    value: int


@dataclass(frozen=True)
class KeyOn:
    frame: int
    engine: str   # "A" for ADPCM-A, "B" for ADPCM-B
    channel: int
    start: int    # first 256-byte page
    end: int      # last page, inclusive

    @property
    def frames(self):
        """Playing time of an ADPCM-A sample, in video frames."""
        return (self.end - self.start + 1) * SAMPLES_PER_PAGE / ADPCM_A_RATE * FRAME_RATE


@dataclass(frozen=True)
class Interruption:
    frame: int
    victim: KeyOn
    intruder: Optional[KeyOn]  # None when the driver dumped the channel


def read_log(text):
    writes = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        fields = line.split("\t")
        try:
            if len(fields) != 5 or fields[2] not in ("A", "B"):
                raise ValueError
            register, value = int(fields[3], 16), int(fields[4], 16)
            if not (0 <= register <= 0xFF and 0 <= value <= 0xFF):
                raise ValueError
            writes.append(Write(int(fields[0]), int(fields[1]), fields[2], register, value))
        except ValueError:
            raise ValueError(f"line {number}: expected frame, clock, A|B, register and value") from None
    return writes


def _events(writes):
    """Yield ("on", KeyOn) and ("dump", frame, channel) in log order."""
    adpcm_a, adpcm_b = {}, {}  # latest value of each register: port B and port A
    for w in writes:
        if w.port == "B" and w.register == 0x00:
            for channel in range(6):
                if w.value & (1 << channel):
                    if w.value & 0x80:
                        yield "dump", w.frame, channel
                    else:
                        page = lambda base: adpcm_a.get(base + channel, 0) | adpcm_a.get(base + 8 + channel, 0) << 8
                        yield "on", KeyOn(w.frame, "A", channel, page(0x10), page(0x20))
        elif w.port == "B":
            adpcm_a[w.register] = w.value
        elif w.register == 0x10 and w.value & 0x80:
            yield "on", KeyOn(w.frame, "B", 0, adpcm_b.get(0x12, 0) | adpcm_b.get(0x13, 0) << 8,
                              adpcm_b.get(0x14, 0) | adpcm_b.get(0x15, 0) << 8)
        else:
            adpcm_b[w.register] = w.value


def keyons(writes):
    return [event[1] for event in _events(writes) if event[0] == "on"]


def interruptions(writes):
    """ADPCM-A samples that a key-on or dump on their channel stopped before their end."""
    playing, cut = {}, []
    for event in _events(writes):
        if event[0] == "on" and event[1].engine != "A":
            continue
        frame, channel = (event[1].frame, event[1].channel) if event[0] == "on" else event[1:]
        victim = playing.pop(channel, None)
        if victim and frame < victim.frame + int(victim.frames):
            cut.append(Interruption(frame, victim, event[1] if event[0] == "on" else None))
        if event[0] == "on":
            playing[channel] = event[1]
    return cut


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("log")
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--last", type=int, default=sys.maxsize)
    args = parser.parse_args(argv)
    with open(args.log, encoding="ascii") as handle:
        writes = [w for w in read_log(handle.read()) if args.first <= w.frame <= args.last]
    for k in keyons(writes):
        print(f"{k.frame}\t{k.engine}{k.channel}\t${k.start:04X}-${k.end:04X}")
    for c in interruptions(writes):
        by = f"${c.intruder.start:04X}" if c.intruder else "dump"
        print(f"cut {c.frame}\tA{c.victim.channel}\t${c.victim.start:04X} by {by}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
