"""Unit tests for the reproducible build pipeline (Phase 6)."""
import sys
from pathlib import Path
import tempfile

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


def _record_pipeline(monkeypatch, tmp):
    """Replace every image step with a copy that records the fighter it was given."""
    calls = {}

    def copier(name, key=None):
        def step(source, destination, expected_hash, *args, **kwargs):
            calls[name] = kwargs.get(key) if key else (args, kwargs)
            Path(destination).write_bytes(Path(source).read_bytes())
        return step

    monkeypatch.setattr(B.relocate_action_tables, 'prepare', copier('tables', 'fighter_id'))
    monkeypatch.setattr(B.relocate_frames, 'prepare', copier('frames', 'fighter_id'))
    monkeypatch.setattr(B.rehearsal_palettes, 'prepare', copier('palettes', 'fighter_id'))
    monkeypatch.setattr(B.selection_table, 'prepare', copier('selection'))
    monkeypatch.setattr(B.wire_slot_lookups, 'prepare', copier('wired', 'fighter_id'))
    monkeypatch.setattr(B.map_victory_screen, 'prepare', copier('victory'))
    monkeypatch.setattr(B.map_intro_opponent, 'prepare', copier('intro'))
    monkeypatch.setattr(B.map_fighter_handlers, 'prepare', copier('handlers'))
    monkeypatch.setattr(B.map_opponent_rows, 'prepare', copier('opponents', 'proxy'))
    monkeypatch.setattr(B.map_hitbox_kinds, 'prepare', copier('hitbox', 'fighter_id'))
    monkeypatch.setattr(B.neutral_template, 'prepare', copier('neutral', 'template_id'))

    def slice_step(source, destination, expected_hash, svc_prog, svc_hash, source_id, log_path=None, **kwargs):
        calls['slice'] = source_id
        Path(destination).write_bytes(Path(source).read_bytes())

    monkeypatch.setattr(B.svc_solo_slice, 'prepare', slice_step)
    monkeypatch.setattr(B.presentation_assets, 'install_presentation_assets', lambda data, fighter_id: (data, ''))

    def plate(program_in, program_out, program_hash, srom_in, srom_out, srom_hash, **kwargs):
        Path(program_out).write_bytes(Path(program_in).read_bytes())
        Path(srom_out).write_bytes(Path(srom_in).read_bytes())

    monkeypatch.setattr(B.name_plate, 'prepare', plate)
    monkeypatch.setattr(B.patch_voice_sample, 'patch_candidate_roms', lambda roms, v1: None)

    def graphics(c5, c6, c13, c14, *args, **kwargs):
        Path(c13).write_bytes(b'x')
        Path(c14).write_bytes(b'x')

    monkeypatch.setattr(B.svc_solo_slice, 'prepare_graphics', graphics)
    control = tmp / 'control'
    control.mkdir()
    for name in ('271-pd.bin', '271-s1.s1', 'other.bin'):
        (control / name).write_bytes(name.encode())
    svc = [tmp / name for name in ('svc.bin', 'c5', 'c6', 'v1')]
    for path in svc:
        path.write_bytes(b'svc')
    return calls, control, svc


def test_candidate_uses_the_template_fighter_for_code_and_data(monkeypatch):
    """Guile's moves run on Neutral Template: every per-fighter step names the template."""
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        tmp = Path(temp)
        calls, control, (prog, c5, c6, v1) = _record_pipeline(monkeypatch, tmp)
        B.build_candidate_roms(control, tmp / 'roms', tmp / 'chain', prog, c5, c6, svc_v1=v1, fighter='guile')
    assert B.TEMPLATE_ID == 0x00
    for step in ('tables', 'frames', 'palettes', 'wired', 'hitbox', 'opponents', 'slice'):
        assert calls[step] == B.TEMPLATE_ID, step
    args, kwargs = calls['handlers']
    assert kwargs.get('fighter_id') == B.TEMPLATE_ID and kwargs.get('stub') is True
    assert calls['neutral'] == B.TEMPLATE_ID


def test_candidate_template_can_be_chosen(monkeypatch):
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        tmp = Path(temp)
        calls, control, (prog, c5, c6, v1) = _record_pipeline(monkeypatch, tmp)
        B.build_candidate_roms(control, tmp / 'roms', tmp / 'chain', prog, c5, c6, svc_v1=v1,
                               template_id=0x1E, fighter='guile')
    assert calls['slice'] == 0x1E and calls['handlers'][1]['fighter_id'] == 0x1E


def test_a_chain_built_on_another_template_is_refused(monkeypatch):
    """Cached chain images of one template must not be mixed into a candidate of another."""
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        tmp = Path(temp)
        calls, control, (prog, c5, c6, v1) = _record_pipeline(monkeypatch, tmp)
        B.build_candidate_roms(control, tmp / 'roms', tmp / 'chain', prog, c5, c6, svc_v1=v1)
        with pytest.raises(ValueError, match='was built on'):
            B.build_candidate_roms(control, tmp / 'roms2', tmp / 'chain', prog, c5, c6, svc_v1=v1,
                                   template_id=0x1E)


def test_hugo_candidate_installs_the_neutral_template_on_the_template_fighter(monkeypatch):
    """Hugo runs on the Neutral Template: handler stubs, and the template's shared records only."""
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        tmp = Path(temp)
        calls, control, (prog, c5, c6, v1) = _record_pipeline(monkeypatch, tmp)
        B.build_candidate_roms(control, tmp / 'roms', tmp / 'chain', prog, c5, c6, svc_v1=v1, fighter='hugo')
    assert calls['neutral'] == B.TEMPLATE_ID
    assert calls['handlers'][1].get('stub') is True
