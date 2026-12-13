"""svc_sound_rows resolves SVC sound rows from the donor's tables and agrees with the verified manifest rows."""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import svc_sound_rows  # noqa: E402

pytestmark = pytest.mark.skipif(not (svc_sound_rows.DONOR / 'svc-port').is_dir(), reason='requires private donor dumps')

# Guile's Somersault effect (2545) and Spin Back Knuckle effect (2550) were identified by ear and differ.
HAND_IDENTIFIED_DIFFERENCES = {2545, 2550}


def test_every_other_known_special_and_win_row_is_reproduced():
    program, m1, _ = svc_sound_rows.load_donor()
    agree, differ = svc_sound_rows.check_known(program, m1)
    assert set(differ) == HAND_IDENTIFIED_DIFFERENCES
    assert len(agree) >= 18


def test_an_unverified_driver_command_is_refused_not_guessed():
    program, m1, _ = svc_sound_rows.load_donor()
    with pytest.raises(ValueError, match='no verified rule'):
        svc_sound_rows.descriptor(program, m1, 206)
