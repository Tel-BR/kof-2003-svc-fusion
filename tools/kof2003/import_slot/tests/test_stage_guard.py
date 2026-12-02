"""Tests for the isolated unimplemented-stage safety guard layer (trio runtime diagnosis, ticket 03).

Every program structure here is invented. Only addresses, SHA-256 site hashes and
generic 68000 encodings are checked; nothing is read from a commercial dump.
"""
import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import kof_compiler as compiler  # noqa: E402
import match_install as match  # noqa: E402
import round_fighter  # noqa: E402
import round_intro  # noqa: E402
import stage_guard  # noqa: E402


@pytest.fixture
def program(monkeypatch):
    data = bytearray(b'\xff' * round_intro.PROGRAM_SIZE)
    patches = []
    for pc, _, patch in stage_guard.PATCHES:
        original = b'\x55' * len(patch)
        data[pc:pc + len(patch)] = original
        patches.append((pc, hashlib.sha256(original).hexdigest(), patch))
    monkeypatch.setattr(stage_guard, 'PATCHES', tuple(patches))
    return data


def test_guard_area_is_isolated_from_round_intro_and_fixed_limit():
    intro_end = round_intro.INPUT_GUARD + len(round_intro.INPUT_GUARD_CODE)
    assert intro_end <= stage_guard.AREA < stage_guard.AREA_END < match.FIXED_LIMIT
    assert stage_guard.FALLBACK_HANDLER % 2 == 0
    assert stage_guard.COMMAND_GUARD % 2 == 0
    assert stage_guard.PRE_COMMIT_GUARD % 2 == 0
    assert stage_guard.FALLBACK_HANDLER != round_intro.IDLE


def test_default_state_handlers_route_every_slot_to_fallback_not_idle():
    handlers = stage_guard.default_state_handlers(match.STATE_ENTRIES)
    assert len(handlers) == match.STATE_ENTRIES
    assert set(handlers) == {stage_guard.FALLBACK_HANDLER}
    assert round_intro.IDLE not in handlers


def test_unimplemented_locomotion_is_explicitly_isolated_from_installed_states():
    assert stage_guard.UNIMPLEMENTED_LOCOMOTION_STATES == frozenset({0x001, 0x002})
    assert set(round_fighter.POSTURE_AND_TAG_STATES).isdisjoint(stage_guard.UNIMPLEMENTED_LOCOMOTION_STATES)
    for installed in (0x000, 0x004, 0x005, 0x006, 0x038, 0x039, 0x0C1, 0x0C2):
        assert installed in round_fighter.POSTURE_AND_TAG_STATES


def test_install_writes_routines_and_is_idempotent(program):
    stage_guard.install(program)
    after_first = bytes(program)
    assert after_first[stage_guard.AREA:stage_guard.AREA_END] == stage_guard.routines()
    for pc, _, patch in stage_guard.PATCHES:
        assert after_first[pc:pc + len(patch)] == patch

    stage_guard.install(program)
    assert bytes(program) == after_first


def test_install_refuses_occupied_area_without_modifying_program(program):
    program[stage_guard.AREA + 4] = 0x00
    before = bytes(program)
    with pytest.raises(ValueError, match='stage guard routine area is occupied'):
        stage_guard.install(program)
    assert bytes(program) == before


def test_install_refuses_unexpected_hook_site_without_modifying_program(program):
    pc = stage_guard.PATCHES[0][0]
    program[pc] ^= 0xFF
    before = bytes(program)
    with pytest.raises(ValueError, match=f'unexpected engine hook site at \\${pc:06X}'):
        stage_guard.install(program)
    assert bytes(program) == before


def test_generated_68k_routines_decode_cleanly_to_expected_targets():
    capstone = pytest.importorskip('capstone')
    md = capstone.Cs(capstone.CS_ARCH_M68K, capstone.CS_MODE_M68K_000)
    blob = stage_guard.routines()

    def decode_block(start, end):
        chunk = blob[start - stage_guard.AREA:end - stage_guard.AREA]
        # Strip trailing 0xFF padding bytes
        trimmed = chunk.rstrip(b'\xff')
        insns = list(md.disasm(trimmed, start))
        assert sum(ins.size for ins in insns) == len(trimmed), f'decode gap in ${start:06X}..${end:06X}'
        return insns

    fallback = decode_block(stage_guard.FALLBACK_HANDLER, stage_guard.COMMAND_GUARD)
    mnemonics = [(ins.mnemonic, ins.op_str) for ins in fallback]
    assert ('bclr.b', '#$3, $d8(a4)') in mnemonics
    assert ('bclr.b', '#$1, $e(a4)') in mnemonics
    assert ('jsr', '$4055e.l') in mnemonics
    assert ('jsr', '$2732a.l') in mnemonics
    assert ('jsr', '$26a3c.l') in mnemonics
    assert mnemonics[-1] == ('jmp', '$2580a.l')

    cmd_guard = decode_block(stage_guard.COMMAND_GUARD, stage_guard.PRE_COMMIT_GUARD)
    cmd_ops = [(ins.mnemonic, ins.op_str) for ins in cmd_guard]
    assert ('lea.l', '$55610.l, a0') in cmd_ops
    assert ('moveq', '#$0, d7') in cmd_ops
    assert ('jmp', '$294b0.l') in cmd_ops
    assert ('jmp', '$2946c.l') in cmd_ops
    assert cmd_ops[-1] == ('jmp', '$29482.l')

    pre_commit = decode_block(stage_guard.PRE_COMMIT_GUARD, stage_guard.AREA_END)
    pre_ops = [(ins.mnemonic, ins.op_str) for ins in pre_commit]
    assert ('lea.l', '$55610.l, a0') in pre_ops
    assert ('lea.l', '$704a2.l, a0') in pre_ops
    assert ('jsr', '$26a3c.l') in pre_ops
    assert pre_ops[-1] == ('jmp', '$2434a.l')


def _handler_at(state_blob: bytes, state_id: int) -> int:
    return int.from_bytes(state_blob[4 * state_id:4 * state_id + 4], 'big')


def test_round_tables_routes_installed_states_and_guards_unimplemented_states():
    from test_round_fighter import _synthetic_fighter

    state_blob, steps_blob = round_fighter.round_tables(_synthetic_fighter(), intro_animation=348)
    matrix = compiler.build_universal_state_matrix()

    # Installed posture, tag and round-intro states keep their authentic handlers.
    expected_installed = {
        **{s: matrix[s].canonical_handler for s in round_fighter.POSTURE_AND_TAG_STATES},
        round_intro.INTRO_STATE: round_intro.NATIVE_INTRO,
        round_intro.STANDBY_STATE: round_intro.NATIVE_STANDBY,
    }
    for state_id, expected_pc in expected_installed.items():
        assert _handler_at(state_blob, state_id) == expected_pc, f'state ${state_id:03X}'

    # Every other state (including unmeasured walk $001/$002, prejump $008, guard $029/$02C,
    # roll $030, normals $040-$050, Quick Shift $061, and hits $0E8/$122) uses FALLBACK_HANDLER.
    for state_id in range(match.STATE_ENTRIES):
        if state_id not in expected_installed:
            assert _handler_at(state_blob, state_id) == stage_guard.FALLBACK_HANDLER, (
                f'unimplemented state ${state_id:03X} must route to FALLBACK_HANDLER')

    # Unmeasured walk states must never install walk handlers or fabricated velocities.
    for walk_state in stage_guard.UNIMPLEMENTED_LOCOMOTION_STATES:
        assert _handler_at(state_blob, walk_state) == stage_guard.FALLBACK_HANDLER
        assert _handler_at(state_blob, walk_state) not in (compiler.H_WALK_FWD, compiler.H_WALK_BACK, round_intro.IDLE)
    # Action directory entries for unmeasured walk alias idle (zero fabricated walk speed).
    idle_offset = int.from_bytes(steps_blob[0:2], 'big')
    for walk_action in (compiler.ACT_WALK_FWD, compiler.ACT_WALK_BACK):
        assert int.from_bytes(steps_blob[2 * walk_action:2 * walk_action + 2], 'big') == idle_offset


def test_round_tables_refuses_unmeasured_locomotion_states(monkeypatch):
    monkeypatch.setattr(round_fighter, 'POSTURE_AND_TAG_STATES',
                        round_fighter.POSTURE_AND_TAG_STATES + (0x001,))
    with pytest.raises(ValueError, match=r'unmeasured locomotion physics.*\$001'):
        round_fighter.round_tables(None, intro_animation=348)


def test_installing_a_future_stage_state_replaces_its_guard_entry_in_one_place(monkeypatch):
    from test_round_fighter import _synthetic_fighter

    # Simulates Basic Combat graduating Walk Forward ($001) once its speed is measured.
    monkeypatch.setattr(stage_guard, 'UNIMPLEMENTED_LOCOMOTION_STATES', frozenset({0x002}))
    monkeypatch.setattr(round_fighter, 'POSTURE_AND_TAG_STATES',
                        round_fighter.POSTURE_AND_TAG_STATES + (0x001,))
    state_blob, _ = round_fighter.round_tables(_synthetic_fighter(), intro_animation=348)
    assert _handler_at(state_blob, 0x001) == compiler.H_WALK_FWD
    assert _handler_at(state_blob, 0x002) == stage_guard.FALLBACK_HANDLER


def test_prepare_round_intros_and_single_slot_register_install_stage_guard():
    import tempfile
    from test_match_install import selection_program, trio_declaration, write_declaration, TRIO, put_long

    program = selection_program()
    program[round_intro.ENTRY:stage_guard.AREA_END] = b'\xff' * (stage_guard.AREA_END - round_intro.ENTRY)
    for original, table, readers in match.wire_slot_lookups.INTRO_TABLES:
        program[table:table + 256] = b'\xff' * 256
        for reader in readers:
            put_long(program, reader, original)
    for address, _, patch in (*round_intro.PATCHES, *stage_guard.PATCHES):
        program[address:address + len(patch)] = patch

    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as sub:
        sub_path = Path(sub)
        declarations = [trio_declaration(sub_path, slot) for slot in TRIO]
        out, _ = match.prepare_round_intros(bytes(program), declarations)
        assert out[stage_guard.AREA:stage_guard.AREA_END] == stage_guard.routines()
        for pc, _, patch in stage_guard.PATCHES:
            assert out[pc:pc + len(patch)] == patch

        # Single-slot prepare() also installs stage_guard whenever state.bin uses FALLBACK_HANDLER.
        single_dir = sub_path / 'single'
        single_dir.mkdir()
        def use_guard_state(_, directory):
            state = bytearray((directory / 'state.bin').read_bytes())
            put_long(state, 4 * 0x008, stage_guard.FALLBACK_HANDLER)
            (directory / 'state.bin').write_bytes(state)
        single_decl, _ = write_declaration(single_dir, slot=0x30, change=use_guard_state)
        single_out, _ = match.prepare(bytes(program), single_decl)
        assert single_out[stage_guard.AREA:stage_guard.AREA_END] == stage_guard.routines()
        for pc, _, patch in stage_guard.PATCHES:
            assert single_out[pc:pc + len(patch)] == patch

