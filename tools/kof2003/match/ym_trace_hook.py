"""Add the optional YM2610 trace call to a private copy of the runtime's sound CPU (ticket 04).

    python ym_trace_hook.py PRIVATE/audio.c PRIVATE/audio-trace.c --sha256 HASH

Before each register write reaches the synthesizer, the hooked port handler calls
kof_ym_trace(port, value, frame, z80_clock) from ym_trace.c, but only when the build defines
KOF2003_YM_TRACE (CMake option of the same name). Both paths must be inside private/; the
source must match the given SHA-256; the output must not exist yet. match/ym_trace.py reads
the log the tracer writes.
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = ROOT / 'private'
MARKER = b'        ym2610_write(port & 3, v);'
CALL = (b'#ifdef KOF2003_YM_TRACE',
        b'        { extern void kof_ym_trace(int, unsigned char, long long, long long);',
        b'          kof_ym_trace(port & 3, v, (long long)(ng_cycles / NG_CLOCKS_PER_FRAME), s_z80_clock); }',
        b'#endif')


def prepare(source, destination, expected_hash):
    private = PRIVATE.resolve(strict=True)
    source, destination = Path(source).resolve(strict=True), Path(destination).resolve()
    if not source.is_relative_to(private) or not destination.is_relative_to(private):
        raise ValueError('input and output must be inside private/')
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_hash.lower():
        raise ValueError('runtime SHA-256 does not match the supplied identity')
    if data.count(MARKER) != 1 or b'KOF2003_YM_TRACE' in data:
        raise ValueError('expected one chip write without the trace')
    newline = b'\r\n' if b'\r\n' in data else b'\n'
    result = data.replace(MARKER, newline.join(CALL + (MARKER,)), 1)
    with destination.open('xb') as output:
        output.write(result)
    return hashlib.sha256(result).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--sha256', required=True)
    args = parser.parse_args()
    try:
        digest = prepare(args.source, args.destination, args.sha256)
    except (OSError, ValueError) as error:
        print(f'Cannot prepare YM trace hook: {error}', file=sys.stderr)
        return 1
    print(f'Prepared private runtime YM trace hook; SHA-256 {digest}.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
