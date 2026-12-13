"""Compiled seam of the specials ticket: command lists, special-move scripts and projectile damage."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/kof2003/import_slot'))

import guile_round  # noqa: E402
import special_moves  # noqa: E402
import special_scripts as ss  # noqa: E402

DONOR = ROOT / 'private/work/decryption-mame/results'
SVC_PROGRAM = DONOR / 'svc-program-mame/maincpu.bin'
STOCK_PROGRAM = DONOR / 'kof2003-port/271-pd.bin'
BASE = 0x56000


def word(data, at):
    return int.from_bytes(data[at:at + 2], 'big')


def long(data, at):
    return int.from_bytes(data[at:at + 4], 'big')


def test_a_command_encodes_its_parameters_in_reader_order_and_decodes_back():
    first = ss.command(action=0x0A0, wait=(ss.WAIT_EVENT, 16))
    spawn = ss.command(spawn=(0x8100, 47, 65), on_hit=1, wait=(ss.WAIT_STEP, 0))
    last = ss.command(end=0)
    script = first.encode() + spawn.encode() + last.encode()
    assert len(spawn.encode()) == 4 + 3 * 2 + 2 + 2
    assert word(spawn.encode(), 4) == 0x8100          # the spawn bit is read before the on-hit bit
    decoded = ss.decode(script, 0)
    assert [c.word for c in decoded] == [first.word, spawn.word, last.word]
    assert decoded[1].params == spawn.params and decoded[2].end_state == 0


def test_the_command_directory_keeps_only_declared_motions_and_names_their_states():
    sonic = guile_round.installed_specials()[0]
    declared = (sonic.motion, sonic.strengths[0].button)
    records = [[(declared, bytes(range(12))), (('other', 'a'), bytes(12))]
               for _ in range(special_moves.POSTURES)]
    data = special_moves.command_directory(SimpleNamespace(records=records), [sonic])
    main = word(data, 0)
    assert word(data, 2) == 0 and word(data, 4) == 0  # no cancel list
    lists = {main + word(data, main + 2 * posture) for posture in range(special_moves.POSTURES)}
    assert len(lists) == 1                            # identical postures share one list
    at = lists.pop()
    assert data[at:at + 10] == bytes(range(10))
    assert word(data, at + 10) == sonic.strengths[0].state
    assert data[at + 12:at + 16] == b'\xff' * 4


def test_a_declaration_with_no_stock_command_record_is_refused():
    records = [[] for _ in range(special_moves.POSTURES)]
    with pytest.raises(ValueError, match='no declared special'):
        special_moves.command_directory(SimpleNamespace(records=records), guile_round.installed_specials())


@pytest.fixture(scope='module')
def compiled():
    if not (SVC_PROGRAM.exists() and STOCK_PROGRAM.exists()):
        pytest.skip('requires the private SVC and KOF 2003 programs')
    import svc_extract
    program = svc_extract.load_svc_rom(SVC_PROGRAM)
    fighter = svc_extract.extract_fighter(program, guile_round.SVC_TABLE)
    stock = special_moves.stock_specials(STOCK_PROGRAM.read_bytes())
    result = special_moves.compile_specials(
        fighter, program, guile_round.installed_specials(), stock, base=BASE, table=guile_round.SVC_TABLE,
        free_actions=special_moves.FREE_ACTIONS,
        sound_words={2511: 0xE01F, 2544: 0xE020, 2512: 0xE021, 2545: 0xE022, 2550: 0xE023})
    return stock, result


def scripts_of(blob, root, kind, count):
    table = root - BASE + long(blob, root - BASE + 4 * kind)
    return [ss.decode(blob, table + long(blob, table + 4 * variant)) for variant in range(count)]


def test_the_sonic_boom_compiles_to_a_move_that_spawns_its_projectile_at_the_declared_point(compiled):
    stock, result = compiled
    installed = guile_round.installed_specials()
    sonic = installed[0]
    expected_states = sorted(s.state for m in installed for s in m.strengths)
    assert sorted(result.handlers) == expected_states
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, len(expected_states))
    for strength, script in zip(sonic.strengths, moves[:len(sonic.strengths)]):
        action, spawn, end = script
        assert action.params[ss.ACTION][0] in result.actions
        flags_and_variant, x, y = spawn.params[ss.SPAWN]
        speed = round(strength.projectile_speed / 0x10000)
        assert (x, y) == (sonic.projectile.offset_x - speed, sonic.projectile.offset_y)
        assert flags_and_variant >> 8 == stock.spawn_flags
        # Bit 15 would keep the projectile behind its thrower ($02A8B2); SVC draws the boom over Guile.
        assert not flags_and_variant & 0x8000
        assert end.end_state == 0


def test_each_projectile_ends_on_hit_guard_or_clash_and_is_deleted(compiled):
    _, result = compiled
    strengths = guile_round.installed_specials()[0].strengths
    projectiles = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, 2 * len(strengths))
    for flying in range(0, len(projectiles), 2):
        fly, gone = projectiles[flying]
        assert {fly.params[bit][0] for bit in (ss.ON_HIT, ss.ON_GUARD, ss.ON_STRUCK)} == {flying + 1}
        assert gone.end_state == 0xFFFF and projectiles[flying + 1][0].end_state == 0xFFFF
    states = result.projectile_states - BASE
    for variant in range(len(projectiles)):
        stub = long(result.blob, states + 4 * variant) - BASE
        assert ss.state_stub(result.blob, stub) == (variant, ss.KIND_PROJECTILE, ss.PROJECTILE_INTERPRETER)


def test_the_projectile_clash_box_covers_the_declared_heights_and_its_attack_box_stays_svc(compiled):
    stock, result = compiled
    import svc_solo_slice as S
    sonic = guile_round.installed_specials()[0]
    low, high = sonic.projectile.clash_height
    # Under the lowest top (44 px) and over the highest bottom (79 px) measured on stock projectiles.
    assert low < 44 and high > 79
    projectiles = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, 4)
    proj_actions = [projectiles[i][0].params[ss.ACTION][0] for i in (0, 2)]
    for projectile in proj_actions:
        script, at, bands = result.actions[projectile], 0, {}
        while at < len(script):
            step = S.decode_step(script, at)
            for box in step['boxes'].values():
                centre = sonic.projectile.offset_y + 2 * int.from_bytes(box[3:4], 'big', signed=True)
                bands.setdefault(box[0], set()).add((centre - box[5], centre + box[5]))
            at = step['end']
        assert bands[stock.clash_kind] == {(low, high)}
        assert bands[stock.projectile_kind] == {(57, 73)}      # what it hits is still SVC's own box


def test_the_projectile_damage_keeps_svc_fraction_of_life_and_the_cues_are_on_their_steps(compiled):
    stock, result = compiled
    assert result.attacks[stock.projectile_index] == 7         # table value; KOF's modifiers take 6 of 112 from Kyo
    import svc_solo_slice as S
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, len(result.handlers))
    boom_bodies = [moves[i][0].params[ss.ACTION][0] for i in (0, 1)]
    sounds = []
    for action in boom_bodies:
        script, at = result.actions[action], 0
        while at < len(script):
            step = S.decode_step(script, at)
            if step['sound']:
                sounds.append((action, step['sound']))
            at = step['end']
    assert sounds == [(body, cue) for body in boom_bodies for cue in (0xE01F, 0xE020)]


def test_somersault_kick_and_ground_command_attacks_compile_with_effects_and_states(compiled):
    stock, result = compiled
    assert result.effect_states is not None
    effects = scripts_of(result.blob, result.root, ss.KIND_EFFECT, 2)
    for script in effects:
        assert script[0].word & (1 << ss.FOLLOW_OWNER)
        assert script[1].end_state == 0xFFFF
    states = result.effect_states - BASE
    for variant in range(2):
        stub = long(result.blob, states + 4 * variant) - BASE
        assert ss.state_stub(result.blob, stub) == (variant, ss.KIND_EFFECT, ss.EFFECT_INTERPRETER)
    all_strengths = [s for m in guile_round.installed_specials() for s in m.strengths]
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, len(all_strengths))
    by_state = {s.state: script for s, script in zip(all_strengths, moves)}
    assert by_state[0x07B][-1].end_state == ss.END_CROUCH
    assert any(cmd.wait == (ss.WAIT_LAND, 0) for cmd in by_state[0x07C])
    assert any(cmd.wait == (ss.WAIT_LAND, 0) for cmd in by_state[0x082])
    assert any(ss.SPAWN_EFFECT in cmd.params for cmd in by_state[0x082])


def test_command_attacks_compile_svc_step_displacements_as_kof_shift_commands(compiled):
    import struct
    import kof_compiler as kc
    import svc_solo_slice as S
    _, result = compiled
    all_strengths = [s for m in guile_round.installed_specials() for s in m.strengths]
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, len(all_strengths))
    by_state = {s.state: script for s, script in zip(all_strengths, moves)}

    def shifts(state):
        action = by_state[state][0].params[ss.ACTION][0]
        script = result.actions[action]
        out, at, idx = [], 0, 0
        while at < len(script):
            step = S.decode_step(script, at)
            if step['command'] == kc.CMD_VELOCITY_ADD:
                dx, dy = struct.unpack('>hh', step['operands'])
                out.append((idx, dx, dy))
            at, idx = step['end'], idx + 1
        return out

    assert shifts(0x078) == [(1, 16, 0), (2, 16, 0), (3, 16, 0), (10, -16, 0), (11, -16, 0), (12, -16, 0)]
    assert shifts(0x079) == [(2, 8, 0), (3, 8, 0), (4, 8, 0)]
    assert shifts(0x07A) == [(2, -8, 0), (3, -8, 0), (4, -8, 0)]
    assert shifts(0x07B) == []


def test_guile_normal_cancel_flags_preserve_svc_per_frame_special_and_rapid_windows():
    if not (SVC_PROGRAM.exists() and STOCK_PROGRAM.exists()):
        pytest.skip('requires the private SVC and KOF 2003 programs')
    import kof_compiler as kc
    import round_fighter
    import svc_extract
    import svc_solo_slice as S
    svc_prog = svc_extract.load_svc_rom(SVC_PROGRAM)
    kof_prog = STOCK_PROGRAM.read_bytes()
    fighter = svc_extract.extract_fighter(svc_prog, guile_round.SVC_TABLE)
    ground = kc.stock_ground_reference(kof_prog)
    _, steps_dir = round_fighter.round_tables(
        fighter, guile_round.INTRO_ANIMATION, ground=ground,
        voice_step=guile_round.VOICE_STEP, special_handlers={0x080: BASE})

    def flags2(action):
        off = 2 * word(steps_dir, 2 * action)
        out = []
        while off < len(steps_dir):
            step = S.decode_step(steps_dir, off)
            out.append(step['flags'][2])
            if step['control_a'] & 0xC0:
                break
            off = step['end']
        return out

    # Close/far/crouch A: active step 1 allows both special (0x07) and rapid (0x08); recovery keeps 0x08.
    for action in (kc.ACT_STAND_A_CLOSE, kc.ACT_STAND_A_FAR, kc.ACT_CROUCH_A):
        f = flags2(action)
        assert f[0] & 0x0F == 0
        assert f[1] & 0x0F == 0x0F
        assert f[2] & 0x0F == 0x08
    # Crouch B: never special-cancelable in SVC.
    assert all((v & 0x07) == 0 for v in flags2(kc.ACT_CROUCH_B))
    # Close C: SVC marks frames 7, 8 and 9 (including post-hitbox frame 9) as special-cancelable.
    cl_c = flags2(kc.ACT_STAND_C_CLOSE)
    assert [cl_c[i] & 0x0F for i in (6, 7, 8, 9, 10)] == [0, 7, 7, 7, 0]
    # Far C and Crouch D: no special or rapid cancel.
    assert all((v & 0x0F) == 0 for v in flags2(kc.ACT_STAND_C_FAR))
    assert all((v & 0x0F) == 0 for v in flags2(kc.ACT_CROUCH_D))


# --- a projectile's own vanishing animation (specials ticket 02) -----------------------------------------

@pytest.fixture(scope='module')
def yoga_fire():
    if not (SVC_PROGRAM.exists() and STOCK_PROGRAM.exists()):
        pytest.skip('requires the private SVC and KOF 2003 programs')
    import dhalsim_round
    import svc_extract
    program = svc_extract.load_svc_rom(SVC_PROGRAM)
    fighter = svc_extract.extract_fighter(program, dhalsim_round.SVC_TABLE)
    stock = special_moves.stock_specials(STOCK_PROGRAM.read_bytes())
    fire = next(s for s in dhalsim_round.SPECIALS if s.name == 'yoga-fire')
    result = special_moves.compile_specials(
        fighter, program, (fire,), stock, base=BASE, table=dhalsim_round.SVC_TABLE,
        free_actions=special_moves.FREE_ACTIONS, sound_words={2593: 0xE001, 2624: 0xE002})
    return fire, stock, result


def test_a_projectile_that_ends_plays_its_vanishing_animation_before_it_is_deleted(yoga_fire):
    fire, _, result = yoga_fire
    assert fire.projectile.vanish_animation == 0x09D
    projectiles = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, 2 * len(fire.strengths))
    for flying in range(0, len(projectiles), 2):
        fly, gone = projectiles[flying]
        ends = {fly.params[bit][0] for bit in (ss.ON_HIT, ss.ON_GUARD, ss.ON_STRUCK)}
        assert ends == {flying + 1}
        vanish, delete = projectiles[flying + 1]
        assert vanish.params[ss.ACTION][0] in result.actions
        assert vanish.params[ss.ACTION][0] != fly.params[ss.ACTION][0]
        assert vanish.wait == (ss.WAIT_STEP, 0) and delete.end_state == 0xFFFF


def test_the_vanishing_steps_carry_no_box_and_only_stop_the_object_where_it_ended(yoga_fire):
    import kof_compiler as kc
    import svc_solo_slice as S
    fire, _, result = yoga_fire
    projectiles = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, 2 * len(fire.strengths))
    for flying in range(0, len(projectiles), 2):
        action = projectiles[flying + 1][0].params[ss.ACTION][0]
        script, at = result.actions[action], 0
        while at < len(script):
            step = S.decode_step(script, at)
            assert not step['boxes'] and step['command'] in (kc.CMD_NONE, kc.CMD_VELOCITY_ZERO)
            at = step['end']


# --- Dhalsim's full specials, attached flames, teleports and command attacks (specials ticket 02) --------

@pytest.fixture(scope='module')
def dhalsim_compiled():
    if not (SVC_PROGRAM.exists() and STOCK_PROGRAM.exists()):
        pytest.skip('requires the private SVC and KOF 2003 programs')
    import dhalsim_round
    import svc_extract
    program = svc_extract.load_svc_rom(SVC_PROGRAM)
    fighter = svc_extract.extract_fighter(program, dhalsim_round.SVC_TABLE)
    stock = special_moves.stock_specials(STOCK_PROGRAM.read_bytes())
    sounds = {**dhalsim_round.move_sounds(), **dhalsim_round.special_sounds()}
    result = special_moves.compile_specials(
        fighter, program, dhalsim_round.installed_specials(), stock, base=BASE,
        table=dhalsim_round.SVC_TABLE, free_actions=special_moves.FREE_ACTIONS, sound_words=sounds)
    return stock, result


def test_dhalsim_compiles_all_29_strengths_plus_the_air_teleport_fall_stub(dhalsim_compiled):
    import dhalsim_round
    _, result = dhalsim_compiled
    declared = {s.state for sp in dhalsim_round.installed_specials() for s in sp.strengths}
    assert declared < set(result.handlers)
    assert len(result.handlers) == len(declared) + 1
    assert 0x09F in result.handlers
    assert result.run_state == 0x090


def test_attached_flames_follow_their_owner_and_vanish_on_hit_owner_hurt_or_end(dhalsim_compiled):
    _, result = dhalsim_compiled
    # Projectiles: 4 for Yoga Fire (2 flying + 2 vanish), 4 for Yoga Flame, 4 for Yoga Blast = 12.
    projectiles = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, 12)
    for flying in (4, 6, 8, 10):
        active, vanish_end, delete = projectiles[flying]
        assert active.word & (1 << ss.FOLLOW_OWNER)
        assert ss.OWNER_HURT in active.params and active.params[ss.OWNER_HURT] == (flying + 1,)
        assert {active.params[b][0] for b in (ss.ON_HIT, ss.ON_GUARD, ss.ON_STRUCK)} == {flying + 1}
        assert active.wait == (ss.WAIT_STEP, 0)
        assert vanish_end.word & (1 << ss.FOLLOW_OWNER) and delete.end_state == 0xFFFF
        vanish_only, v_del = projectiles[flying + 1]
        assert vanish_only.word & (1 << ss.FOLLOW_OWNER) and v_del.end_state == 0xFFFF


def test_only_the_attached_flame_spawns_use_the_contact_wait(dhalsim_compiled):
    import dhalsim_round
    _, result = dhalsim_compiled
    strengths = [s for sp in dhalsim_round.installed_specials() for s in sp.strengths]
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, len(strengths))
    waits = {strength.state: [(i, cmd.wait[1] & ss.ATTACHED_CONTACT_GUARD)
                              for i, cmd in enumerate(move)
                              if cmd.wait and cmd.wait[0] == ss.WAIT_ATTACHED_CONTACT]
             for strength, move in zip(strengths, moves)}
    assert result.attached_contact_wait
    assert {state: wait for state, wait in waits.items() if wait} == {
        0x082: [(2, ss.ATTACHED_CONTACT_GUARD)], 0x083: [(2, ss.ATTACHED_CONTACT_GUARD)],
        0x084: [(2, 0)], 0x085: [(2, 0)],
    }
    for state in (0x082, 0x083, 0x084, 0x085):
        assert ss.SPAWN in moves[next(i for i, s in enumerate(strengths) if s.state == state)][2].params


def test_attached_contact_wait_install_requires_free_space_and_is_repeatable():
    program = bytearray(b'\xff' * (ss.ATTACHED_CONTACT_WAIT_PC + 8))
    table_entry = ss.WAIT_TABLE + 4 * ss.WAIT_ATTACHED_CONTACT
    program[table_entry:table_entry + 4] = ss.WAIT_STEP_PC.to_bytes(4, 'big')
    occupied = bytearray(program)
    occupied[ss.ATTACHED_CONTACT_WAIT_PC] = 0
    with pytest.raises(ValueError, match='occupied'):
        ss.install_attached_contact_wait(occupied)
    ss.install_attached_contact_wait(program)
    assert int.from_bytes(program[table_entry:table_entry + 4], 'big') == ss.ATTACHED_CONTACT_WAIT_PC
    assert int.from_bytes(program[-4:], 'big') == ss.WAIT_STEP_PC
    first = bytes(program)
    ss.install_attached_contact_wait(program)
    assert bytes(program) == first


def test_teleports_have_no_hurtboxes_during_vanish_shift_on_reappear_and_air_enters_fall(dhalsim_compiled):
    import struct
    import dhalsim_round
    import kof_compiler as kc
    import svc_solo_slice as S
    _, result = dhalsim_compiled
    all_strengths = [s for sp in dhalsim_round.installed_specials() for s in sp.strengths]
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, len(all_strengths))
    by_state = {s.state: script for s, script in zip(all_strengths, moves)}
    for state, expected_dx, expected_end in (
        (0x097, 32, 0), (0x098, 160, 0), (0x099, -32, 0), (0x09A, -160, 0),
        (0x09B, 32, 0x09F), (0x09C, 160, 0x09F), (0x09D, -32, 0x09F), (0x09E, -160, 0x09F),
    ):
        vanish, hidden, reappear, end = by_state[state]
        assert end.end_state == expected_end
        for cmd in (vanish, hidden):
            act = result.actions[cmd.params[ss.ACTION][0]]
            assert all(not step['boxes'] for step in S.decode_script(act, 0))
        reapp_steps = S.decode_script(result.actions[reappear.params[ss.ACTION][0]], 0)
        assert reapp_steps[0]['command'] == kc.CMD_VELOCITY_ADD
        assert struct.unpack('>hh', reapp_steps[0]['operands']) == (expected_dx, 0)


def test_command_directory_keeps_both_ground_and_air_back_commands_and_run_kick(dhalsim_compiled):
    _, result = dhalsim_compiled
    main = word(result.commands, 0)
    at = main + word(result.commands, main)
    records = []
    while result.commands[at:at + 4] != b'\xff' * 4:
        records.append(result.commands[at:at + special_moves.RECORD])
        at += special_moves.RECORD
    states = {special_moves.record_state(r) for r in records}
    # Ground back+A/B/C/D ($078-$07B), air back+A/B/C/D ($091-$094), and run+D ($090) all present.
    assert {0x078, 0x079, 0x07A, 0x07B, 0x090, 0x091, 0x092, 0x093, 0x094} <= states


# --- the owner's playtest of 2026-12-11: multi-hit command attacks, knockdown, burn, air teleport fall ----

def _attack_kinds(step):
    return [box[0] for box in step['boxes'].values() if box[0] & 0x7F >= 0x20]


def hit_windows(script):
    """Box kind of each step that sends an attack box: KOF 2003 takes every attack record as a new hit."""
    return [kinds for kinds in (_attack_kinds(step) for step in special_moves._decoded(script)) if kinds]


def attacking(script):
    """Per step: does an attack box stay active in the step's mask?"""
    boxes, flags = {}, []
    for step in special_moves._decoded(script):
        boxes.update(step['boxes'])
        flags.append(any(step['mask'] >> slot & 1 and box[0] & 0x7F >= 0x20 for slot, box in boxes.items()))
    return flags


def single_hit_steps(script):
    import kof_compiler as kc
    return [i for i, step in enumerate(special_moves._decoded(script)) if step['mask'] & kc.STEP_SINGLE_HIT]


def dhalsim_body_actions(result):
    """State -> the action of the first command of its move script (single-phase moves)."""
    import dhalsim_round
    strengths = [s for sp in dhalsim_round.installed_specials() for s in sp.strengths]
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, len(strengths))
    return {s.state: script[0].params[ss.ACTION][0] for s, script in zip(strengths, moves)}


BACK_C, DOWN_FORWARD_C, RUN_D = 0x07A, 0x07D, 0x090


def test_the_stock_multi_hit_kind_is_the_light_hit_kind_the_stock_two_window_actions_use(dhalsim_compiled):
    stock, _ = dhalsim_compiled
    assert stock.multi_hit_kind == 0x20


def test_back_c_hits_twice_with_the_light_kind_on_the_first_hit(dhalsim_compiled):
    stock, result = dhalsim_compiled
    script = result.actions[dhalsim_body_actions(result)[BACK_C]]
    assert hit_windows(script) == [[stock.multi_hit_kind], [stock.command.box_kind]]
    assert single_hit_steps(script) == []
    attack_boxes = [box for step in special_moves._decoded(script) for box in step['boxes'].values()
                    if box[0] & 0x7F >= 0x20]
    first, second = attack_boxes
    assert first[2:4] == second[2:4]
    assert first[5] == second[5]
    assert (first[4], second[4]) == (15, 16)


def test_down_forward_c_hits_three_times_and_keeps_no_single_hit_mark_from_its_startup(dhalsim_compiled):
    stock, result = dhalsim_compiled
    script = result.actions[dhalsim_body_actions(result)[DOWN_FORWARD_C]]
    assert hit_windows(script) == [[stock.multi_hit_kind], [stock.multi_hit_kind], [stock.command.box_kind]]
    assert single_hit_steps(script) == []


def test_every_other_command_attack_keeps_one_kind_and_marks_single_hit_only_from_its_first_attacking_step(dhalsim_compiled):
    stock, result = dhalsim_compiled
    bodies = dhalsim_body_actions(result)
    multi = {bodies[BACK_C], bodies[DOWN_FORWARD_C]}
    for action, script in result.actions.items():
        if action in multi:
            continue
        kinds = {kind for window in hit_windows(script) for kind in window}
        assert len(kinds) <= 1, f'action ${action:03X} mixes attack kinds {kinds}'
        marked, active = single_hit_steps(script), attacking(script)
        first = active.index(True) if True in active else len(active)
        assert all(i >= first for i in marked), f'action ${action:03X} marks single hit before its attack is out'


def test_the_run_kick_knocks_the_opponent_down_with_the_stock_rising_properties(dhalsim_compiled):
    stock, result = dhalsim_compiled
    script = result.actions[dhalsim_body_actions(result)[RUN_D]]
    windows = hit_windows(script)
    assert windows and all(kind == [stock.rising.box_kind] for kind in windows)
    index = next(box[1] for step in special_moves._decoded(script) for box in step['boxes'].values()
                 if box[0] == stock.rising.box_kind)
    assert result.attacks[index][1] == stock.rising


def test_the_declaration_records_how_many_times_each_multi_hit_command_attack_hits_in_svc():
    import dhalsim_round
    hits = {s.state: s.svc_hits for sp in dhalsim_round.SPECIALS for s in sp.strengths if s.svc_hits}
    assert hits == {BACK_C: 2, DOWN_FORWARD_C: 3}


def test_the_three_fire_moves_are_declared_burning_and_the_stock_burn_class_is_kyos_red_fire(dhalsim_compiled):
    import dhalsim_round
    stock, _ = dhalsim_compiled
    assert {s.name for s in dhalsim_round.SPECIALS if s.projectile and s.projectile.burn} == {
        'yoga-fire', 'yoga-flame', 'yoga-blast'}
    assert stock.fire_class == 1


def burn_classes(result, scripts):
    classes = set()
    for script in scripts:
        if ss.ACTION not in script[0].params:
            continue
        action = script[0].params[ss.ACTION][0]
        steps = special_moves._decoded(result.actions[action])
        if any(_attack_kinds(step) for step in steps):
            classes |= {step['flags'][0] >> 3 & 7 for step in steps}
    return classes


def test_every_dhalsim_fire_projectile_step_carries_the_stock_burn_class(dhalsim_compiled):
    stock, result = dhalsim_compiled
    scripts = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, 12)
    assert burn_classes(result, scripts) == {stock.fire_class}


def test_the_sonic_boom_stays_unburnt(compiled):
    _, result = compiled
    count = 2 * sum(len(sp.strengths) for sp in guile_round.installed_specials() if sp.projectile is not None)
    scripts = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, count)
    assert burn_classes(result, scripts) == {0}


def test_the_air_teleport_fall_clears_the_attack_started_byte_so_jump_attacks_are_accepted():
    stub = ss.air_fall_stub(0x0A5)
    assert len(stub) == 52
    # andi.l #$ffbffeff,$d4(a4) is followed by clr.b $d6(a4)
    assert bytes.fromhex('02acffbffeff00d4' '422c00d6') in stub


# --- Chun-Li's rows (plan v2 step 2) ---------------------------------------------------------------------

@pytest.fixture(scope='module')
def chunli_compiled():
    if not (SVC_PROGRAM.exists() and STOCK_PROGRAM.exists()):
        pytest.skip('requires the private SVC and KOF 2003 programs')
    import chunli_round
    import svc_extract
    program = svc_extract.load_svc_rom(SVC_PROGRAM)
    fighter = svc_extract.extract_fighter(program, chunli_round.SVC_TABLE)
    stock = special_moves.stock_specials(STOCK_PROGRAM.read_bytes())
    rows = {row for special in chunli_round.SPECIALS
            for row in (special.start_sound_row, special.spawn_sound_row, special.extra_start_sound_row,
                        special.extra_spawn_sound_row) if row}
    words = {row: 0xE100 + index for index, row in enumerate(sorted(rows))}

    def compile_rows(names):
        chosen = tuple(special for special in chunli_round.SPECIALS if special.name in names)
        return chosen, special_moves.compile_specials(
            fighter, program, chosen, stock, base=BASE, table=chunli_round.SVC_TABLE,
            free_actions=special_moves.FREE_ACTIONS, sound_words=words)
    return stock, compile_rows


def test_each_kikoken_strength_has_its_own_attack_index_spawn_point_and_lifetime(chunli_compiled):
    stock, compile_rows = chunli_compiled
    rows, result = compile_rows({'kikoken'})
    kikoken = rows[0]
    weak, strong = kikoken.strengths
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, 2)
    for strength, script in zip(kikoken.strengths, moves):
        _, x, y = script[1].params[ss.SPAWN]
        _, spawn_x, spawn_y = strength.projectile_spawn
        assert (x, y) == (spawn_x - round((strength.projectile_speed or 0) / 0x10000), spawn_y)
    assert moves[0][1].params[ss.SPAWN][1:] == (0, 0) and moves[1][1].params[ss.SPAWN][1:] == (35, 68)
    # Two SVC attack indices ($20, $21): two damage slots, unless SVC gives them the same damage.
    assert len(result.attacks) >= 1
    projectiles = scripts_of(result.blob, result.root, ss.KIND_PROJECTILE, 4)
    # A ball that does not travel ends with its animation or on contact; a travelling one only on contact.
    assert projectiles[0][0].wait == (ss.WAIT_STEP, 0)
    assert projectiles[2][0].wait == (ss.WAIT_STEP, 0xFF)
    assert weak.projectile_speed == 0 and strong.projectile_speed == 5 * specials_one()


def specials_one():
    import specials
    return specials.ONE_PIXEL


def action_ticks(script):
    return sum(step['duration'] for step in special_moves._decoded(script))


def test_tenshokyaku_rises_only_to_the_apex_hits_from_its_startup_and_plays_the_rise_sound(chunli_compiled):
    stock, compile_rows = chunli_compiled
    rows, result = compile_rows({'tenshokyaku'})
    tensho = rows[0]
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, 2)
    for strength, script, ticks in zip(tensho.strengths, moves, (19, 22)):
        startup, rise, fall, land, end = script
        assert [c.wait for c in (startup, rise, fall, land)] == [(ss.WAIT_STEP, 0), (ss.WAIT_STEP, 0),
                                                                 (ss.WAIT_LAND, 0), (ss.WAIT_STEP, 0)]
        assert strength.arc.vy // strength.arc.gravity == ticks
        rise_action = result.actions[rise.params[ss.ACTION][0]]
        assert action_ticks(rise_action) == ticks
        first = special_moves._decoded(rise_action)[0]
        assert first['sound'] is not None                       # spawn_sound_row on the rise's first step
        startup_steps = special_moves._decoded(result.actions[startup.params[ss.ACTION][0]])
        kinds = {box[0] for step in startup_steps for box in step['boxes'].values()}
        assert stock.rising.box_kind in kinds                   # the knockdown attack box is already out


def test_the_stock_program_yields_the_ordinary_special_hit_kind(chunli_compiled):
    stock, _ = chunli_compiled
    assert stock.special_hit.box_kind == 0x34
    assert stock.special_hit.box_kind not in (stock.rising.box_kind, stock.projectile_kind)


def test_the_spinning_bird_plays_its_spin_action_once_with_every_turn_voiced_and_every_hit_light(chunli_compiled):
    stock, compile_rows = chunli_compiled
    rows, result = compile_rows({'spinning-bird-kick'})
    bird = rows[0]
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, 2)
    for strength, script in zip(bird.strengths, moves):
        cycles = strength.spin[1]
        startup, spin_command, recovery, end = script
        assert all(c.wait == (ss.WAIT_STEP, 0) for c in script[:-1])
        spin = special_moves._decoded(result.actions[spin_command.params[ss.ACTION][0]])
        turn = len(spin) // cycles
        assert len(spin) == turn * cycles
        # every turn starts with the spin speed and the voiced spawn sound
        assert all(spin[index * turn]['sound'] is not None for index in range(cycles))
        assert all(spin[index * turn]['command'] == spin[0]['command'] for index in range(cycles))
        # a window is a run of steps that emit an attack box; every hit but the last is the light kind
        kinds = [box[0] for step in spin for box in step['boxes'].values()
                 if box[0] in (stock.special_hit.box_kind, stock.multi_hit_kind)]
        # SVC's last spin hit neither knocks down nor pushes more: every hit is the light kind
        assert kinds and set(kinds) == {stock.multi_hit_kind}
        assert end.end_state == 0


def test_the_hop_kick_hops_on_its_arc_plays_the_rise_sound_and_lands(chunli_compiled):
    _, compile_rows = chunli_compiled
    rows, result = compile_rows({'hop-kick'})
    for script in scripts_of(result.blob, result.root, ss.KIND_MOVE, 2):
        startup, rise, land, end = script
        assert rise.wait == (ss.WAIT_LAND, 0) and land.wait == (ss.WAIT_STEP, 0)
        assert special_moves._decoded(result.actions[rise.params[ss.ACTION][0]])[0]['sound'] is not None


def test_the_root_names_the_row_that_needs_a_diagonal_jump_and_other_fighters_name_none(chunli_compiled, compiled):
    _, compile_rows = chunli_compiled
    _, result = compile_rows({'youshi-ken'})
    assert long(result.blob, result.root - BASE + special_moves.AIR_JUMP_WORD) >> 16 == 0x07D
    _, guile = compiled
    assert long(guile.blob, guile.root - BASE + special_moves.AIR_JUMP_WORD) >> 16 == 0


def test_the_cancel_redirect_stays_under_its_256_bytes_and_gates_the_air_jump_before_the_run_gate():
    code = special_moves._cancel_redirect_code(bytes(6))
    assert len(code) < 256
    gate = bytes.fromhex('22703000b069') + special_moves.AIR_JUMP_WORD.to_bytes(2, 'big')
    run_gate = bytes.fromhex('e24b41f9')
    assert 0 < code.index(gate) < code.index(run_gate)


def test_youshi_ken_opens_a_cancel_list_from_frame_2_and_the_stomp_lives_only_in_that_list(chunli_compiled):
    stock, compile_rows = chunli_compiled
    rows, result = compile_rows({'youshi-ken', 'youshi-ken-stomp'})
    directory = result.commands
    cancel_sub, count = int.from_bytes(directory[2:4], 'big'), int.from_bytes(directory[4:6], 'big')
    assert count == 1 and cancel_sub > 0
    at = cancel_sub + int.from_bytes(directory[cancel_sub:cancel_sub + 2], 'big')
    cancel_states = []
    while directory[at:at + 4] != b'\xff' * 4:
        cancel_states.append(int.from_bytes(directory[at + 10:at + 12], 'big'))
        at += 12
    assert cancel_states == [0x088]
    main_states = {int.from_bytes(record[10:12], 'big') for records in directory_of(directory) for record in records}
    assert 0x07D in main_states and 0x088 not in main_states
    # The parent's move carries the list index; its steps allow the cancel from frame 2 on.
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, 2)
    parent = moves[0]
    assert parent[0].params[ss.CANCEL_INDEX] == (0,)
    assert ss.CANCEL_INDEX not in moves[1][0].params
    steps = special_moves._decoded(result.actions[parent[0].params[ss.ACTION][0]])
    assert [step['flags'][2] & 7 for step in steps[:2]] == [0, 0] and all(step['flags'][2] & 7 == 7 for step in steps[2:])
    # The chained stomp carries no sound of its own.
    stomp = special_moves._decoded(result.actions[moves[1][0].params[ss.ACTION][0]])
    assert stomp[0]['sound'] is None


def directory_of(data):
    main = int.from_bytes(data[0:2], 'big')
    lists = []
    for posture in range(special_moves.POSTURES):
        at = main + int.from_bytes(data[main + 2 * posture:main + 2 * posture + 2], 'big')
        records = []
        while data[at:at + 4] != b'\xff' * 4:
            records.append(bytes(data[at:at + 12]))
            at += 12
        lists.append(records)
    return lists


def test_the_stomp_bounces_only_on_a_hit_through_a_stub_that_borrows_the_forward_jump(chunli_compiled):
    _, compile_rows = chunli_compiled
    rows, result = compile_rows({'yousou-kyaku'})
    bounce = rows[0].bounce
    stomp = scripts_of(result.blob, result.root, ss.KIND_MOVE, 1)[0][0]
    assert stomp.params[ss.ON_HIT] == (bounce.state,)
    assert ss.ON_GUARD not in stomp.params and stomp.wait == (ss.WAIT_LAND, 0)
    at = result.handlers[bounce.state] - BASE
    stub = result.blob[at:at + len(ss.air_fall_stub(0, carry_vx=bounce.carry_vx))]
    # a moving jump keeps its vx and gains one pixel forward; a neutral one stays vertical
    assert stub.startswith(bytes.fromhex('4aac00346708'))
    assert bytes.fromhex('397c') + bounce.jump_state.to_bytes(2, 'big') + bytes.fromhex('0020') in stub
    assert bounce.state in result.handlers


def test_the_neutral_air_fall_stub_keeps_the_neutral_jump_by_default():
    assert bytes.fromhex('397c000b0020') in ss.air_fall_stub(0x123)
    assert bytes.fromhex('397c000c0020') in ss.air_fall_stub(0x123, 0x00C)


# --- Rehearsal findings (ticket 03, high-reasoning phase 3) ---------------------------------------------------

def test_the_hit_branch_is_the_reader_that_needs_the_not_guarded_bits():
    # +$D9 bits 2/3 are set when the defender did not guard ($02364C/$03D096): bit 21's reader ($02AB56) needs
    # them, so it is the hit branch; bit 20's ($02AB24) is the guard branch.
    assert (ss.ON_HIT, ss.ON_GUARD) == (21, 20)
    stomp = ss.command(action=1, on_hit=0x7E, wait=(ss.WAIT_LAND, 0))
    assert stomp.word >> 21 & 1 and not stomp.word >> 20 & 1


def test_the_air_jump_gate_divides_a_clean_long():
    code = special_moves._cancel_redirect_code(bytes(6))
    assert len(code) < 256
    assert bytes.fromhex('48c284fc0003') in code      # ext.l d2 right before divu.w #3,d2


def test_normals_chain_only_into_the_command_attacks_a_fighter_marks(chunli_compiled):
    _, compile_rows = chunli_compiled
    rows, result = compile_rows({'forward-command', 'down-forward-low-command', 'down-forward-hop-command',
                                 'kikoken'})
    word = result.blob[result.root - BASE + special_moves.CHAIN_MASK_WORD:][:2]
    states = {strength.state for row in rows if row.normal_chain for strength in row.strengths}
    assert int.from_bytes(word, 'big') == sum(1 << (state - 0x078) for state in states) == 0x0F
    code = special_moves._cancel_redirect_code(bytes(6))
    assert bytes.fromhex('0529') + (special_moves.CHAIN_MASK_WORD + 1).to_bytes(2, 'big') in code


def test_the_chained_stomp_record_is_not_a_command_attack_class(chunli_compiled):
    _, compile_rows = chunli_compiled
    _, result = compile_rows({'youshi-ken', 'youshi-ken-stomp'})
    directory = result.commands
    cancel_sub = int.from_bytes(directory[2:4], 'big')
    at = cancel_sub + int.from_bytes(directory[cancel_sub:cancel_sub + 2], 'big')
    record = directory[at:at + 12]
    assert record[3] & 7 == 0 and record[7] == 0x01 and int.from_bytes(record[10:12], 'big') == 0x088


def test_the_hazanshu_cannot_be_guarded_crouching(chunli_compiled):
    _, compile_rows = chunli_compiled
    rows, result = compile_rows({'hop-kick'})
    for script in scripts_of(result.blob, result.root, ss.KIND_MOVE, 2):
        actions = [c.params[ss.ACTION][0] for c in script if ss.ACTION in c.params]
        rise = special_moves._decoded(result.actions[actions[1]])
        assert all(step['flags'][1] & 0x20 for step in rise)


def test_the_weak_kikoken_hits_once(chunli_compiled):
    stock, compile_rows = chunli_compiled
    _, result = compile_rows({'kikoken'})
    weak = scripts_of(result.blob, result.root, ss.KIND_MOVE, 2)[0]
    body = special_moves._decoded(result.actions[weak[0].params[ss.ACTION][0]])
    sent = [i for i, step in enumerate(body) if any(b[0] == stock.projectile_kind for b in step['boxes'].values())]
    assert len(sent) == 1
    assert all(step['mask'] & special_moves.compiler.STEP_SINGLE_HIT for step in body[sent[0]:])


def test_the_aerial_rows_hit_like_a_jump_attack_and_tenshokyaku_keeps_its_launch_on_every_hit(chunli_compiled):
    stock, compile_rows = chunli_compiled
    rows, result = compile_rows({'yousou-kyaku', 'tenshokyaku'})
    moves = scripts_of(result.blob, result.root, ss.KIND_MOVE, 3)
    kinds = lambda action: [b[0] for step in special_moves._decoded(result.actions[action])
                            for b in step['boxes'].values() if b[0] & 0x7F >= 0x20]
    # declaration order: Tenshokyaku B, D, then Yousou Kyaku
    yousou = moves[2][0].params[ss.ACTION][0]
    assert stock.air_normal.box_kind in kinds(yousou)
    assert stock.air_command.box_kind not in kinds(yousou) or stock.air_command.box_kind == stock.air_normal.box_kind
    tensho_d = moves[1]
    hits = [k for c in tensho_d if ss.ACTION in c.params for k in kinds(c.params[ss.ACTION][0])
            if k in (stock.rising.box_kind, stock.multi_hit_kind)]
    assert hits and set(hits) == {stock.rising.box_kind}


def test_only_the_last_spin_turn_ends_the_action(chunli_compiled):
    _, compile_rows = chunli_compiled
    rows, result = compile_rows({'spinning-bird-kick'})
    import svc_solo_slice as S
    for strength, script in zip(rows[0].strengths, scripts_of(result.blob, result.root, ss.KIND_MOVE, 2)):
        spin = special_moves._decoded(result.actions[script[1].params[ss.ACTION][0]])
        ends = [i for i, step in enumerate(spin) if step['control_a'] & (S.END_RESTART | S.END_HOLD)]
        assert ends == [len(spin) - 1]
