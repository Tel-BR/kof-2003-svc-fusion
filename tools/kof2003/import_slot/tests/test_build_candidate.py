"""Unit tests for the reproducible build pipeline (Phase 6)."""
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[4]
TOOL = ROOT / 'tools/kof2003/import_slot/build_candidate.py'
sys.path.insert(0, str(TOOL.parent))
import build_candidate as B  # noqa: E402


def test_check_inside_private_enforces_boundary():
    """Verify paths outside private/ are strictly rejected."""
    outside = ROOT / 'tools'
    with pytest.raises(ValueError, match='must be inside private'):
        B.check_inside_private(outside)

    inside = ROOT / 'private/work'
    # Should not raise
    B.check_inside_private(inside)


def test_reference_hashes_format():
    """Verify reference hash constants are valid 64-char hex strings."""
    for h in [B.CONTROL_PD_HASH, B.CONTROL_S1_HASH, B.SVC_PROG_HASH, B.SVC_C5_HASH, B.SVC_C6_HASH]:
        assert len(h) == 64
        assert all(c in '0123456789abcdefABCDEF' for c in h)
