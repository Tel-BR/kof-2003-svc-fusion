"""Unit and integration tests for tools/kof2003/import_slot/kof_compiler.py.

Validates:
1. Ground reference & displacement normalization (signed 8-bit, 2-pixel units).
2. Collision box translation (SVC 4-box format -> KOF 2003 6-byte records).
3. Action $3FF pushbox set generation.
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


def test_translate_collision_box():
    """Verify translation of SVC CollisionBox into KOF 2003 6-byte record."""
    # Slot 1: Hurtbox High
    svc_box1 = E.CollisionBox(slot=1, kind=1, x=-4, y=-50, w=20, h=30, raw_hex='fd05...')
    slot, b_data = C.translate_collision_box(svc_box1)
    assert slot == 1
    assert len(b_data) == 6
    assert b_data[0] == C.BOX_KIND_HURT_HIGH  # 0x01
    assert b_data[1] == 0xFF                 # Defensive
    assert int.from_bytes(b_data[2:3], 'big', signed=True) == -4
    assert b_data[3] == 50                   # abs(y)
    assert b_data[4] == 20                   # half_w
    assert b_data[5] == 30                   # half_h

    # Slot 3: Attack Hitbox
    svc_box3 = E.CollisionBox(slot=3, kind=2, x=15, y=-45, w=25, h=15, raw_hex='fd07...')
    slot, b_data = C.translate_collision_box(svc_box3, attack_index=0)
    assert slot == 3
    assert b_data[0] == C.BOX_KIND_ATTACK     # 0x05
    assert b_data[1] == 0x00                 # Attack property index
    assert int.from_bytes(b_data[2:3], 'big', signed=True) == 15
    assert b_data[3] == 45
    assert b_data[4] == 25
    assert b_data[5] == 15


def test_action_3ff_pushbox_set_generation():
    """Verify that build_action_3ff_pushbox_set generates a valid 4-pushbox step."""
    synthetic_fighter = E.FighterData(
        table_id=99,
        name='Synthetic Fighter',
        record_table_cpu=0,
        record_table_file=0,
    )
    script = C.build_action_3ff_pushbox_set(synthetic_fighter)
    assert len(script) > 0

    decoded = S.decode_script(script, 0)
    assert len(decoded) == 1
    step = decoded[0]
    assert step['control_a'] & C.END_HOLD
    # All 4 boxes present
    assert len(step['boxes']) == 4
    for slot in range(4):
        assert slot in step['boxes']
        assert len(step['boxes'][slot]) == 6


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


# -----------------------------------------------------------------------------
# Integration Tests (Using Real SVC Chaos ROM)
# -----------------------------------------------------------------------------
@pytest.mark.skipif(not SVC_ROM_PATH.exists(), reason="SVC Chaos maincpu.bin not present in private/")
def test_compile_guile_table_19():
    """Validates complete compilation of Guile (Table 19) from decrypted SVC ROM."""
    rom = E.load_svc_rom(SVC_ROM_PATH)
    guile = E.extract_fighter(rom, 19)

    compiled = C.compile_fighter_universal_states(guile)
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

    # Verify Action $3FF pushbox
    pbox_steps = S.decode_script(compiled.pushbox_set, 0)
    assert len(pbox_steps) == 1
    assert len(pbox_steps[0]['boxes']) == 4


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
    compiled_g = C.compile_fighter(guile)
    assert compiled_g.total_actions == 269
    assert 0x00A0 in compiled_g.actions  # Sonic Boom A
    assert 0x00A1 in compiled_g.actions  # Sonic Boom C
    assert 0x00A7 in compiled_g.actions  # Somersault Kick B
    assert 0x0390 in compiled_g.actions  # Sonic Boom Projectile

    hugo = E.extract_fighter(rom, 26)
    compiled_h = C.compile_fighter(hugo)
    assert compiled_h.total_actions == 263
    assert 0x00A0 in compiled_h.actions  # Giant Palm Bomber Light
    assert 0x00A2 in compiled_h.actions  # Monster Lariat Light
    assert 0x00A5 in compiled_h.actions  # Moonsault Leap
    assert 0x00AD in compiled_h.actions  # Megaton Press
