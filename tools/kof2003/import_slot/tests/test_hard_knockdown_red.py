"""Hard knockdown red scenarios (Basic Combat 08): R.E.D. Kick ($0F7) and Kyo air Down+C ($11C).

Expected values come from the stock KOF 2003 measurements recorded in
docs/specs/special-ops-basic-combat/issues/08-knockdown-wake-up-and-dizzy.md (2026-12-07 entries).
Only ids, frame counts and state chains appear here; no game bytes.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import kof_compiler as compiler  # noqa: E402

# state -> (stock action chain with frame counts, wake-up state, wake-up action, wake-up frames)
HARD_KNOCKDOWN_SCENARIOS = {
    'red_kick_0F7': dict(
        state=0x0F7,
        chain=((0x198, 27), (0x199, 21)),
        next_state=0x0D6, wake_action=0x05A, wake_frames=20,
    ),
    'air_down_c_11C': dict(
        state=0x11C,
        chain=((0x205, None), (0x206, 20), (0x207, 17)),  # first step 8-11f, depends on hit height
        next_state=0x0D7, wake_action=0x059, wake_frames=27,
    ),
}


def _layout_row(state):
    rows = [r for r in compiler.KNOCKDOWN_LAYOUT if r[0] == state]
    return rows[0] if rows else None


@pytest.mark.parametrize('name', HARD_KNOCKDOWN_SCENARIOS)
def test_hard_knockdown_state_is_in_knockdown_layout(name):
    sc = HARD_KNOCKDOWN_SCENARIOS[name]
    row = _layout_row(sc['state'])
    assert row is not None, f'${sc["state"]:03X} missing from KNOCKDOWN_LAYOUT (defender gets no reaction)'
    state, air_act, bounce_acts, settle_act, _name, _svc_air, _svc_b, _svc_settle, _rx, next_state = row
    actions = (air_act, *bounce_acts, settle_act)
    assert actions[0] == sc['chain'][0][0]
    assert set(a for a, _ in sc['chain']) <= set(actions)
    assert next_state == sc['next_state']


@pytest.mark.parametrize('name', HARD_KNOCKDOWN_SCENARIOS)
def test_hard_knockdown_state_is_verified_in_state_matrix(name):
    sc = HARD_KNOCKDOWN_SCENARIOS[name]
    spec = compiler.build_universal_state_matrix().get(sc['state'])
    assert spec is not None, f'${sc["state"]:03X} not in universal state matrix'
    assert spec.status is compiler.MappingStatus.VERIFIED
    assert spec.evidence
