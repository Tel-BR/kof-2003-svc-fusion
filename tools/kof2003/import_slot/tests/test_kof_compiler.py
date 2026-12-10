"""Unit and integration tests for tools/kof2003/import_slot/kof_compiler.py.

Validates:
1. Ground reference & displacement normalization (signed 8-bit, 2-pixel units).
2. Collision box translation (SVC 4-box format -> KOF 2003 6-byte records).
3. Stock universal Action $3FF pushbox set reading.
4. Short-hop vs. crouch normal separation (preventing $025BDC animation mixup).
5. Universal State Machine coverage (121 states, zero unhandled fallbacks).
6. Full compilation and round-trip decoding on Guile (Table 19) and Hugo (Table 26).
"""

import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kof_compiler as C
import svc_extract as E
import svc_solo_slice as S
from pushbox_fixture import PUSHBOX_SET

SVC_ROM_PATH = ROOT / 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'


# -----------------------------------------------------------------------------
# Unit Tests (Synthetic Data / No Private Assets Required)
# -----------------------------------------------------------------------------
def test_normalize_displacement_ground_reference():
    """Verify ground reference Y normalization from SVC to KOF 2003 units."""
    # Guile standing idle base: y = -111 -> round(-(-111) / 2) = +56
    x, y = C.normalize_displacement(-40, -111)
    assert x == -20
    assert y == 56

    # Guile crouching base: y = -95 -> round(-(-95) / 2) = +48
    x, y = C.normalize_displacement(-32, -95)
    assert x == -16
    assert y == 48

    # Hugo standing idle base: y = -190 -> round(-(-190) / 2) = +95
    x, y = C.normalize_displacement(-65, -190)
    assert x == -32  # -65 / 2 = -32.5 -> -32
    assert y == 95

    # Clamping bounds: signed 8-bit [-128, 127]
    assert C.normalize_displacement(-400, -500) == (-128, 127)
    assert C.normalize_displacement(400, 500) == (127, -128)


def _box(slot, kind, x, y, w, h):
    return E.CollisionBox(slot=slot, kind=kind, x=x, y=y, w=w, h=h, raw_hex='')


def _signed(byte):
    return byte - 256 if byte > 127 else byte


def test_translate_collision_box_mirrors_x_and_maps_hurt_kinds_by_svc_kind():
    """SVC puts the front at -x and up at -y; stock KOF 2003 puts both at +. Kinds follow SVC's kind."""
    slot, record = C.translate_collision_box(_box(1, 1, -7, -49, 15, 13))
    assert slot == 1
    assert record[0] == C.BOX_KIND_HURT_HIGH and record[1] == C.ATTACK_INDEX_DEFENSIVE
    assert (_signed(record[2]), record[3], record[4], record[5]) == (7, 49, 15, 13)

    # A body box in slot 3 stays a body box (it was compiled as an attack-flavoured kind $05).
    slot, record = C.translate_collision_box(_box(3, 2, 11, -23, 19, 43))
    assert slot == 3
    assert record[0] == C.BOX_KIND_HURT_LOW and record[1] == C.ATTACK_INDEX_DEFENSIVE
    assert (_signed(record[2]), record[3], record[4], record[5]) == (-11, 23, 19, 43)


@pytest.mark.parametrize('box', [
    _box(0, 12, -27, -31, 19, 17),   # SVC slot 0 holds attack kinds: they arrive with normals
    _box(1, 8, 3, -9, 33, 17),       # a KO kind outside a KO context
    _box(2, 3, 3, -21, 13, 15),      # a hurt kind with no measured stock counterpart yet
])
def test_translate_collision_box_refuses_kinds_without_a_measured_counterpart(box):
    with pytest.raises(ValueError, match='kind'):
        C.translate_collision_box(box)


def test_translate_collision_box_uses_the_kind_map_of_its_context():
    slot, record = C.translate_collision_box(_box(2, 23, 3, -9, 49, 17), C.SVC_KO_SETTLE_KINDS)
    assert slot == 2 and record[0] == C.SVC_KO_SETTLE_KINDS[23]
    with pytest.raises(ValueError, match='kind'):
        C.translate_collision_box(_box(1, 1, 3, -47, 13, 15), C.SVC_KO_SETTLE_KINDS)


@pytest.mark.parametrize('box', [_box(1, 1, -128, -46, 12, 12), _box(1, 1, 0, 0x7F + 2, 12, 12)])
def test_translate_collision_box_refuses_geometry_kof_cannot_hold(box):
    with pytest.raises(ValueError):
        C.translate_collision_box(box)


def _program_with_pushbox_sets(sets_by_fighter):
    """Invented program: a step directory per fighter whose Action $3FF is the given script."""
    table = S.STEP_DIRECTORIES
    data = bytearray(b'\xff' * (table + 0x100 + 0x1000 * len(sets_by_fighter)))
    for fighter, script in enumerate(sets_by_fighter):
        base = table + 0x100 + 0x1000 * fighter
        data[table + 4 * fighter:table + 4 * fighter + 4] = (base - table).to_bytes(4, 'big')
        data[base + 2 * C.ACT_PUSHBOX_SET:base + 2 * C.ACT_PUSHBOX_SET + 2] = (0x400).to_bytes(2, 'big')
        data[base + 0x800:base + 0x800 + len(script)] = script
    return bytes(data)


def test_stock_universal_pushbox_set_is_the_set_most_stock_fighters_share():
    from pushbox_fixture import pushbox_step
    variant = S.encode_step(pushbox_step(widths=(20, 12, 13, 14)))
    # Each stock fighter's step shows its own pose: only the boxes and flags are shared.
    own_poses = [S.encode_step(pushbox_step(pose=(0xC000 | fighter, -fighter, 50), duration=1 + fighter % 6,
                                            flags=bytes([0, fighter % 4, 0, 0]), command=2 * (fighter % 2)))
                 for fighter in range(30)]
    result = C.stock_universal_pushbox_set(_program_with_pushbox_sets(own_poses + [variant] * 6))
    assert result == PUSHBOX_SET


def test_stock_universal_pushbox_set_refuses_without_a_majority():
    from pushbox_fixture import pushbox_step
    variant = S.encode_step(pushbox_step(widths=(20, 12, 13, 14)))
    with pytest.raises(ValueError, match='majority'):
        C.stock_universal_pushbox_set(_program_with_pushbox_sets([PUSHBOX_SET, variant] * 18))


def test_stock_universal_pushbox_set_refuses_a_set_that_is_not_four_pushboxes():
    from pushbox_fixture import pushbox_step
    not_push = S.encode_step(pushbox_step(kind=0x01))
    with pytest.raises(ValueError, match='pushbox'):
        C.stock_universal_pushbox_set(_program_with_pushbox_sets([not_push] * 36))


def test_compile_synthetic_animation_roundtrip():
    """Verify that an animation compiles into valid binary step script decodable by decode_script."""
    # Synthetic records
    records = [
        E.PoseRecord(index=0, cpu_addr=0x200000, file_offset=0, x=-20, y=-100, pose_num=10, chain_layer=False, v_flip=False, h_flip=False, raw_hex=''),
        E.PoseRecord(index=1, cpu_addr=0x200006, file_offset=6, x=-22, y=-100, pose_num=11, chain_layer=False, v_flip=False, h_flip=False, raw_hex=''),
    ]

    # Synthetic animation
    anim = E.Animation(anim_id=0x01, script_index=1, cpu_addr=0x220000, file_offset=0, is_loop=True)
    box = E.CollisionBox(slot=1, kind=1, x=0, y=-40, w=15, h=25, raw_hex='')
    anim.steps = [
        E.ScriptStep(step_index=0, cpu_addr=0x220000, file_offset=0, is_frame=False, opcode=E.OP_BOX, box=box),
        E.ScriptStep(step_index=1, cpu_addr=0x220006, file_offset=6, is_frame=True, duration_frames=4, record_index=0),
        E.ScriptStep(step_index=2, cpu_addr=0x22000C, file_offset=12, is_frame=True, duration_frames=5, record_index=1),
        E.ScriptStep(step_index=3, cpu_addr=0x220012, file_offset=18, is_frame=False, opcode=E.OP_LOOP),
    ]

    fighter = E.FighterData(
        table_id=99,
        name='Test',
        record_table_cpu=0,
        record_table_file=0,
        records=records,
        animations={0x01: anim},
    )

    compiled_bytes = C.compile_animation_to_step_script(anim, fighter, action_id=C.ACT_WALK_FWD, loop=True)
    assert len(compiled_bytes) > 0

    decoded = S.decode_script(compiled_bytes, 0)
    assert len(decoded) == 2
    assert decoded[0]['duration'] == 4
    assert decoded[1]['duration'] == 5
    assert decoded[1]['control_a'] & C.END_RESTART
    assert 1 in decoded[0]['boxes']


def test_svc_frame_flags_choose_which_box_slots_are_active():
    """SVC keeps a box in each slot it ever set; the frame's first flag byte says which slots count.

    Invented geometry: a head box in slot 1, then a crouched box in slot 2 while slot 1 still holds
    the old one. Frames whose flags name only slot 2 must not carry the stale slot-1 box.
    """
    records = [E.PoseRecord(index=i, cpu_addr=0x200000 + 6 * i, file_offset=6 * i, x=-20, y=-100, pose_num=10 + i,
                            chain_layer=False, v_flip=False, h_flip=False, raw_hex='') for i in range(3)]
    head = E.CollisionBox(slot=1, kind=1, x=0, y=-40, w=15, h=25, raw_hex='')
    low = E.CollisionBox(slot=2, kind=1, x=0, y=-20, w=15, h=12, raw_hex='')
    anim = E.Animation(anim_id=0x08, script_index=1, cpu_addr=0x220000, file_offset=0, is_hold=True)
    anim.steps = [
        E.ScriptStep(step_index=0, cpu_addr=0x220000, file_offset=0, is_frame=False, opcode=E.OP_BOX, box=head),
        E.ScriptStep(step_index=1, cpu_addr=0x220006, file_offset=6, is_frame=True, duration_frames=2,
                     record_index=0, flags=(2, 0)),
        E.ScriptStep(step_index=2, cpu_addr=0x22000C, file_offset=12, is_frame=False, opcode=E.OP_BOX, box=low),
        E.ScriptStep(step_index=3, cpu_addr=0x220012, file_offset=18, is_frame=True, duration_frames=2,
                     record_index=1, flags=(4, 0)),
        E.ScriptStep(step_index=4, cpu_addr=0x220018, file_offset=24, is_frame=True, duration_frames=2,
                     record_index=2, flags=(6, 0)),
        E.ScriptStep(step_index=5, cpu_addr=0x22001E, file_offset=30, is_frame=False, opcode=E.OP_HOLD),
    ]
    fighter = E.FighterData(table_id=99, name='Test', record_table_cpu=0, record_table_file=0,
                            records=records, animations={0x08: anim})
    steps = S.decode_script(C.compile_animation_to_step_script(anim, fighter, action_id=0x008, loop=False), 0)
    assert [sorted(step['boxes']) for step in steps] == [[1], [2], [1, 2]]
    assert [step['control_a'] & 0x0F for step in steps] == [0x2, 0x4, 0x6]


def test_short_hop_and_crouch_normal_separation():
    """Verify that crouching normals (0x74..0x77) and hop normals (0x72, 0x7B, 0x84, 0x8D)

    are compiled into distinct, non-overlapping step scripts and directory word offsets,
    preventing KOF 2003 subroutine $025BDC (+D7 bit 3) from triggering crouching normals
    during short hops.
    """
    records = [
        E.PoseRecord(index=i, cpu_addr=0x200000 + i * 6, file_offset=i * 6, x=-20, y=-90, pose_num=i, chain_layer=False, v_flip=False, h_flip=False, raw_hex='')
        for i in range(10)
    ]
    # Create animations for crouch normals (0x58, 0x61, 0x62, 0x63) and hop normals (0x66, 0x6A, 0x6B, 0x6C)
    animations = {}
    for aid in [0x00, 0x58, 0x61, 0x62, 0x63, 0x66, 0x6A, 0x6B, 0x6C]:
        animations[aid] = E.Animation(
            anim_id=aid, script_index=aid, cpu_addr=0x220000 + aid * 0x20, file_offset=aid * 0x20,
            steps=[
                E.ScriptStep(step_index=0, cpu_addr=0x220000, file_offset=0, is_frame=True, duration_frames=4, record_index=aid % len(records)),
                E.ScriptStep(step_index=1, cpu_addr=0x220006, file_offset=6, is_frame=False, opcode=E.OP_HOLD),
            ]
        )

    fighter = E.FighterData(
        table_id=99,
        name='Synthetic Fighter',
        record_table_cpu=0,
        record_table_file=0,
        records=records,
        animations=animations,
        walk_speed=0x31500,
    )

    compiled = C.compile_fighter_universal_states(fighter)

    # Crouching normal actions (Native KOF 2003 Ground actions: 0x078, 0x081, 0x08A, 0x093)
    crouch_actions = [C.ACT_CROUCH_A, C.ACT_CROUCH_B, C.ACT_CROUCH_C, C.ACT_CROUCH_D]
    # Airborne hop actions (0x072, 0x074, 0x076, 0x07B)
    hop_actions = [C.ACT_HOP_A, C.ACT_HOP_B, C.ACT_HOP_C, C.ACT_HOP_D]

    crouch_offsets = [compiled.directory_words[a] for a in crouch_actions]
    hop_offsets = [compiled.directory_words[a] for a in hop_actions]

    # Verify no offset collisions between crouch and hop actions
    for c_off in crouch_offsets:
        assert c_off not in hop_offsets, f"Crouch action offset {c_off} collides with hop actions!"

    # Verify all 8 actions are present in compiled actions
    for a in crouch_actions + hop_actions:
        assert a in compiled.actions


def test_universal_state_machine_matrix_coverage():
    """Verify that the universal state matrix covers all ~120 states without gaps."""
    matrix = C.UNIVERSAL_STATE_MATRIX
    assert len(matrix) >= 120, f"Expected at least 120 universal states, found {len(matrix)}"

    # Check key core states are present
    assert 0x000 in matrix  # Idle
    assert 0x001 in matrix  # Walk Fwd
    assert 0x002 in matrix  # Walk Back
    assert 0x004 in matrix  # Crouch down
    assert 0x005 in matrix  # Crouch idle
    assert 0x006 in matrix  # Crouch up
    assert 0x00B in matrix  # Normal jump air
    assert 0x00E in matrix  # Short hop air
    assert 0x011 in matrix  # Hyper hop air
    assert 0x014 in matrix  # Super jump air
    assert 0x023 in matrix  # Run
    assert 0x024 in matrix  # Backstep
    assert 0x029 in matrix  # Stand guard start
    assert 0x02C in matrix  # Crouch guard start
    assert 0x030 in matrix  # Roll fwd
    assert 0x031 in matrix  # Roll back
    assert 0x038 in matrix  # Tag-in
    assert 0x039 in matrix  # Tag-out
    assert 0x040 in matrix  # Stand A
    assert 0x047 in matrix  # Stand CD
    assert 0x04C in matrix  # Crouch A / Hop A
    assert 0x060 in matrix  # Shift attack
    assert 0x061 in matrix  # Quick shift
    assert 0x062 in matrix  # Guard cancel CD
    assert 0x0D4 in matrix  # Guard break
    assert 0x0D5 in matrix  # Safe fall roll
    assert 0x0D8 in matrix  # Stun launch
    assert 0x0D9 in matrix  # Dizzy loop


def test_the_win_state_plays_the_svc_win_pairs_through_the_stock_handler():
    """$0C3 (Basic Combat 02): the stock win handler picks $360 or $362 and then holds $361 or $363.

    SVC requests $150 or $152 at $01B04E and holds $151 or $153 at $01B0C2; the pose choice stays
    KOF 2003's (owner rule), so each SVC pair fills one stock pose index.
    """
    spec = C.UNIVERSAL_STATE_MATRIX[0x0C3]
    assert spec.installable and spec.status is C.MappingStatus.VERIFIED
    assert spec.canonical_handler == C.H_WIN_POSE == 0x04072C
    assert spec.actions == [0x360, 0x361, 0x362, 0x363]
    assert spec.svc_anim_ids == [0x150, 0x151, 0x152, 0x153]
    assert '$01B04E' in spec.evidence and '$01B0C2' in spec.evidence
    assert C.WIN_POSE_COUNT == len(C.SVC_WIN_POSES) == 2
    assert set(spec.actions) <= C.STATIONARY_ACTIONS


def test_the_time_over_loss_and_draw_state_plays_the_svc_loss_pose():
    """$0C4 (Basic Combat 02, owner decision 2026-12-09): the time-over loser and both fighters of a
    draw play $368 then hold $369; SVC requests $158 at $01B8A4 and holds $159."""
    spec = C.UNIVERSAL_STATE_MATRIX[0x0C4]
    assert spec.installable and spec.status is C.MappingStatus.VERIFIED
    assert spec.canonical_handler == C.H_TIME_OVER_LOSS == 0x0408A6
    assert spec.actions == [0x368, 0x369]
    assert spec.svc_anim_ids == [0x158, 0x159]
    assert '$01B8A4' in spec.evidence
    assert set(spec.actions) <= C.STATIONARY_ACTIONS


# -----------------------------------------------------------------------------
# Integration Tests (Using Real SVC Chaos ROM)
# -----------------------------------------------------------------------------
@pytest.mark.skipif(not SVC_ROM_PATH.exists(), reason="SVC Chaos maincpu.bin not present in private/")
def test_compile_guile_table_19():
    """Validates complete compilation of Guile (Table 19) from decrypted SVC ROM."""
    rom = E.load_svc_rom(SVC_ROM_PATH)
    guile = E.extract_fighter(rom, 19)

    compiled = C.compile_fighter_universal_states(guile, pushbox_set=PUSHBOX_SET)
    assert compiled.table_id == 19
    assert compiled.name == 'Guile'
    assert compiled.total_actions >= 120
    assert compiled.total_steps > 500
    assert compiled.total_bytes > 15000

    # Verify 100% universal state machine coverage (0 unhandled states)
    unhandled = [s for s, ok in compiled.state_coverage.items() if not ok]
    assert len(unhandled) == 0, f"Unhandled states found: {unhandled}"

    # Round-trip decode verification on key scripts
    # Action 0: Stand Idle
    idle_bytes = compiled.actions[C.ACT_IDLE]
    idle_steps = S.decode_script(idle_bytes, 0)
    assert len(idle_steps) == 8
    assert idle_steps[-1]['control_a'] & C.END_RESTART

    # Action 1: Walk Forward
    walk_bytes = compiled.actions[C.ACT_WALK_FWD]
    walk_steps = S.decode_script(walk_bytes, 0)
    assert len(walk_steps) == 6
    assert walk_steps[-1]['control_a'] & C.END_RESTART

    # Action $3FF is the stock universal set it was given
    assert compiled.actions[C.ACT_PUSHBOX_SET] == PUSHBOX_SET


@pytest.mark.skipif(not SVC_ROM_PATH.exists(), reason="SVC Chaos maincpu.bin not present in private/")
def test_compile_hugo_table_26():
    """Validates complete compilation of Hugo (Table 26) from decrypted SVC ROM."""
    rom = E.load_svc_rom(SVC_ROM_PATH)
    hugo = E.extract_fighter(rom, 26)

    compiled = C.compile_fighter_universal_states(hugo)
    assert compiled.table_id == 26
    assert compiled.name == 'Hugo'
    assert compiled.total_actions >= 120
    assert compiled.total_steps > 500

    # Verify 100% universal state machine coverage
    unhandled = [s for s, ok in compiled.state_coverage.items() if not ok]
    assert len(unhandled) == 0, f"Unhandled states found: {unhandled}"

    # Action 0: Stand Idle (20 frames in Hugo)
    idle_bytes = compiled.actions[C.ACT_IDLE]
    idle_steps = S.decode_script(idle_bytes, 0)
    assert len(idle_steps) == 20
    assert idle_steps[-1]['control_a'] & C.END_RESTART

    # Action 0x35: Crouch Idle (Anim 0x21, 3 frames)
    crouch_bytes = compiled.actions[C.ACT_CROUCH_IDLE]
    crouch_steps = S.decode_script(crouch_bytes, 0)
    assert len(crouch_steps) >= 2


@pytest.mark.skipif(not SVC_ROM_PATH.exists(), reason="SVC Chaos maincpu.bin not present in private/")
def test_install_compiled_fighter_in_mock_prom():
    """Verify that install_compiled_fighter writes script blob and redirects directory pointer."""
    rom = E.load_svc_rom(SVC_ROM_PATH)
    guile = E.extract_fighter(rom, 19)
    compiled = C.compile_fighter_universal_states(guile)

    mock_prom = bytearray(0x900000)
    target_offset = 0x5A3452
    fighter_id = 0x30

    C.install_compiled_fighter(mock_prom, compiled, fighter_id=fighter_id, target_file_offset=target_offset)

    # Check directory pointer at STEP_DIRECTORIES + 4 * 0x30
    rel_expected = (target_offset - S.STEP_DIRECTORIES) & 0xFFFFFFFF
    written_ptr = int.from_bytes(mock_prom[S.STEP_DIRECTORIES + 4 * fighter_id:S.STEP_DIRECTORIES + 4 * fighter_id + 4], 'big')
    assert written_ptr == rel_expected

    # Check written script blob matches
    written_blob = mock_prom[target_offset:target_offset + len(compiled.script_blob)]
    assert written_blob == compiled.script_blob


@pytest.mark.skipif(not SVC_ROM_PATH.exists(), reason="SVC Chaos maincpu.bin not present in private/")
def test_compile_fighter_complete_with_specials():
    """Verify that compile_fighter compiles universal states and special actions for Guile and Hugo."""
    rom = E.load_svc_rom(SVC_ROM_PATH)
    guile = E.extract_fighter(rom, 19)
    compiled_g = C.compile_fighter(guile, pushbox_set=PUSHBOX_SET)
    assert compiled_g.total_actions == 385  # 379 + win $360-$363 and time-over loss $368/$369 (Basic Combat 02)
    assert 0x00A0 in compiled_g.actions  # Sonic Boom A
    assert 0x00A1 in compiled_g.actions  # Sonic Boom C
    assert 0x00A7 in compiled_g.actions  # Somersault Kick B
    assert 0x0390 in compiled_g.actions  # Sonic Boom Projectile

    hugo = E.extract_fighter(rom, 26)
    compiled_h = C.compile_fighter(hugo, pushbox_set=PUSHBOX_SET)
    assert compiled_h.total_actions == 379  # 373 + $360-$363, $368/$369
    assert 0x00A0 in compiled_h.actions  # Giant Palm Bomber Light
    assert 0x00A2 in compiled_h.actions  # Monster Lariat Light
    assert 0x00A5 in compiled_h.actions  # Moonsault Leap
    assert 0x00AD in compiled_h.actions  # Megaton Press
