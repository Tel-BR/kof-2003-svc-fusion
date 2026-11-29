"""The YM2610 trace hook added to a private runtime copy, checked on invented source (ticket 04).

Only the hooked line itself matches the runtime; the lines around it are invented."""
import hashlib
import tempfile
from pathlib import Path

import pytest

from match.ym_trace_hook import prepare

ROOT = Path(__file__).resolve().parents[4]
PORTS = (b"    case CHIP_PORTS:\n"
         b"        before_chip();\n"
         b"        ym2610_write(port & 3, v);\n"
         b"        break;\n")
TRACE = (b"#ifdef KOF2003_YM_TRACE\n"
         b"        { extern void kof_ym_trace(int, unsigned char, long long, long long);\n"
         b"          kof_ym_trace(port & 3, v, (long long)(ng_cycles / NG_CLOCKS_PER_FRAME), s_z80_clock); }\n"
         b"#endif\n")


@pytest.fixture
def private_dir():
    with tempfile.TemporaryDirectory(dir=ROOT / "private" / "work") as temp:
        yield Path(temp)


def write(folder, data):
    source = folder / "audio.c"
    source.write_bytes(data)
    return source, hashlib.sha256(data).hexdigest()


def test_hook_reports_each_chip_write_only_under_its_macro(private_dir):
    source, digest = write(private_dir, PORTS)
    prepare(source, private_dir / "out.c", digest)
    assert source.read_bytes() == PORTS
    assert (private_dir / "out.c").read_bytes() == PORTS.replace(
        b"        ym2610_write(port & 3, v);\n", TRACE + b"        ym2610_write(port & 3, v);\n")


def test_hook_keeps_windows_line_endings(private_dir):
    source, digest = write(private_dir, PORTS.replace(b"\n", b"\r\n"))
    prepare(source, private_dir / "out.c", digest)
    result = (private_dir / "out.c").read_bytes()
    assert b"#ifdef KOF2003_YM_TRACE\r\n" in result
    assert b"\n" not in result.replace(b"\r\n", b"")


def test_wrong_identity_second_hook_or_public_path_is_refused(private_dir):
    source, digest = write(private_dir, PORTS)
    with pytest.raises(ValueError, match="SHA-256"):
        prepare(source, private_dir / "out.c", "0" * 64)
    prepare(source, private_dir / "once.c", digest)
    hooked = (private_dir / "once.c").read_bytes()
    with pytest.raises(ValueError, match="one chip write"):
        prepare(private_dir / "once.c", private_dir / "twice.c", hashlib.sha256(hooked).hexdigest())
    with pytest.raises(ValueError, match="private"):
        prepare(source, ROOT / "out.c", digest)
