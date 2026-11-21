"""The SVC solo-slice converter, exercised on invented program data only."""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOOL = ROOT / 'tools/kof2003/import_slot/svc_solo_slice.py'
sys.path.insert(0, str(TOOL.parent))
import svc_solo_slice as S  # noqa: E402

TEMPLATE_STEP = dict(duration=7, mask=0x06, flags=bytes.fromhex('00030000'),
                     layers=[(0x8005, -21, 56)], control_a=0x00,
                     boxes={1: bytes.fromhex('01ff00100810'), 2: bytes.fromhex('02ff00200820')},
                     sound=0x1234, command=0x02, operands=b'')


def test_step_encoding_round_trips_through_the_decoder():
    encoded = S.encode_step(dict(TEMPLATE_STEP, control_a=S.END_HOLD))
    decoded = S.decode_step(encoded, 0)
    assert decoded['end'] == len(encoded)
    assert decoded['layers'] == [(0x8005, -21, 56)]
    assert decoded['boxes'] == TEMPLATE_STEP['boxes']
    assert decoded['sound'] == 0x1234 and decoded['command'] == 0x02
    assert decoded['control_a'] & S.END_HOLD


def test_multi_layer_steps_chain_their_frame_words_and_redirect_in_place():
    step = dict(TEMPLATE_STEP, layers=[(0x0010, 0, 0), (0x0011, 2, 2), (0x0012, 4, 4)],
                boxes={}, sound=None, command=0x06, operands=b'\x01\x00\x00\x00', control_a=S.END_RESTART)
    data = bytearray(S.encode_step(step))
    steps = S.decode_script(data, 0)
    assert [layer[0] & 0x3FF for layer in steps[0]['layers']] == [0x10, 0x11, 0x12]
    S.redirect_frames(data, steps, 0, 444)
    again = S.decode_step(data, 0)
    assert [layer[0] & 0x3FF for layer in again['layers']] == [0, 444, 444]
    assert again['end'] == len(data) and again['operands'] == b'\x01\x00\x00\x00'


def svc_image(records):
    """Invented SVC program: animation records at CPU addresses, as (x, y, pose)."""
    svc = bytearray(S.SVC_PROGRAM_SIZE)
    for address, (x, y, pose) in records.items():
        at = address + S.SVC_RECORD_OFFSET
        svc[at:at + 6] = (x & 0xFFFF).to_bytes(2, 'big') + (y & 0xFFFF).to_bytes(2, 'big') + pose.to_bytes(2, 'big')
    return svc


def test_converted_action_takes_pose_offset_and_duration_from_svc_and_the_rest_from_the_template():
    svc = svc_image({0x230000: (-40, -111, 4), 0x230006: (-56, -111, 5), 0x23000C: (-48, -111, 6)})
    template = [S.decode_step(S.encode_step(TEMPLATE_STEP), 0)]
    spec = dict(name='walk', records=[(0x230000, 5), (0x230006, 5), (0x23000C, 5)],
                end=S.END_RESTART, travel=(92, 30))
    log = []
    block = S.convert_action(0x01, spec, template, svc, log)
    steps = S.decode_script(block, 0)
    assert [s['duration'] for s in steps] == [5, 5, 5]
    assert [s['layers'][0][0] for s in steps] == [0x8004, 0x8005, 0x8006]  # template bits 14-15 kept
    assert [s['layers'][0][1:] for s in steps] == [(-20, 56), (-28, 56), (-24, 56)]
    assert steps[0]['boxes'] == TEMPLATE_STEP['boxes'] and steps[1]['boxes'] == {}
    assert steps[0]['command'] == S.SET_VELOCITY and steps[0]['operands'] == (785).to_bytes(2, 'big') + b'\0\0'
    assert steps[0]['sound'] == 0x1234 and steps[1]['sound'] is None
    assert steps[-1]['control_a'] & S.END_RESTART and not steps[0]['control_a'] & 0xC0
    assert len(log) == 3 and 'SVC record 0x230000' in log[0]


# A format-1 record: palette $10, 2 columns x 2 rows, start tile $42B70, both columns full.
FRAME = bytes.fromhex('1001 0202 0004 2B70 C0C0')
FRAME_B = bytes.fromhex('1001 0101 0004 2B74 8000')


def svc_with_poses():
    svc = svc_image({})
    records_cpu, table_cpu, next_cpu = 0x269000, 0x26A000, 0x26B000
    at = records_cpu + S.SVC_WINDOW_OFFSET
    svc[at:at + 10] = FRAME
    svc[at + 10:at + 20] = FRAME_B
    table = table_cpu + S.SVC_WINDOW_OFFSET
    for k, pointer in enumerate((records_cpu + 10, records_cpu, next_cpu)):  # pose 0 is not first
        svc[table + 4 * k:table + 4 * k + 4] = pointer.to_bytes(4, 'big')
    svc[S.SVC_TABLE_LIST + 4 * 19:S.SVC_TABLE_LIST + 4 * 21] = table_cpu.to_bytes(4, 'big') + next_cpu.to_bytes(4, 'big')
    for colour in (0, 1):
        number = 19 * 0x80 + colour * 0x10 + 0x100
        for slot in range(16):
            p = 0x562538 + (number + slot) * 32
            svc[p:p + 2] = (number + slot).to_bytes(2, 'big')
            svc[p + 2:p + 32] = bytes([colour + 1, slot]) * 15
    for k in range(4):  # the fighter's effect palettes, ID x $40 + $1300 + k
        number = 19 * 0x40 + 0x1300 + k
        p = 0x562538 + number * 32
        svc[p:p + 2] = number.to_bytes(2, 'big')
        svc[p + 2:p + 32] = bytes([0x05, 0x20 + k]) * 15
    return svc, records_cpu + S.SVC_WINDOW_OFFSET


def test_frame_directory_keeps_pose_numbers_moves_tiles_to_the_added_space_and_adds_a_blank():
    svc, _ = svc_with_poses()
    directory, poses, tiles = S.build_frame_directory(svc, 19)
    assert poses == 2 and tiles == (0x42B70, 0x42B74)
    assert S.word(directory, 0) == S.FRAME_ENTRIES
    offsets = [2 * S.word(directory, 2 * k) for k in range(S.FRAME_ENTRIES)]
    pose0, pose1, blank = offsets[0], offsets[1], offsets[2]
    assert S.frame_tiles(directory, pose0) == [0xC2B74]
    assert S.frame_tiles(directory, pose1) == [0xC2B70, 0xC2B71, 0xC2B72, 0xC2B73]
    assert directory[blank:blank + len(S.BLANK_FRAME)] == S.BLANK_FRAME
    assert set(offsets[3:]) == {pose0}


def kof_image(svc_frames_len=0x100):
    data = bytearray(S.PROGRAM_SIZE)
    data[0x300000:] = b'\xff' * (S.PROGRAM_SIZE - 0x300000)
    for i in range(64):
        value = 0x600000 if i == 0x30 else 0x100000
        data[S.BANK_TABLE + 4 * i:S.BANK_TABLE + 4 * i + 4] = value.to_bytes(4, 'big')
    for fighter, offset in ((0x1E, 0x1000), (0x1F, 0x1000 + svc_frames_len)):
        data[S.FRAME_DIRECTORIES + 4 * fighter:S.FRAME_DIRECTORIES + 4 * fighter + 4] = offset.to_bytes(4, 'big')
    data[0x700000:0x700000 + svc_frames_len] = b'\x11' * svc_frames_len  # the rehearsal copy
    base = 0x390000
    for fighter in (0x1E, 0x30):
        at = S.STEP_DIRECTORIES + 4 * fighter
        data[at:at + 4] = (base - S.STEP_DIRECTORIES).to_bytes(4, 'big')
    data[base:base + 2048] = (1024).to_bytes(2, 'big') * 1024
    script = S.encode_step(dict(TEMPLATE_STEP, layers=[(0x0123, 0, 0), (0x0124, 0, 0)], control_a=S.END_HOLD))
    data[base + 2048:base + 2048 + len(script)] = script
    for variant, table in enumerate(S.PALETTE_TABLES):
        for fighter, index in ((0x1E, 0x880 + 16 * variant), (0x30, 0x2D00 + 16 * variant)):
            data[table + 2 * fighter:table + 2 * fighter + 2] = index.to_bytes(2, 'big')
    return data, base


def test_slice_replaces_frames_steps_and_palettes_of_id_30_only():
    svc, _ = svc_with_poses()
    for k, address in enumerate((0x2311FA, 0x231200, 0x231206)):
        at = address + S.SVC_RECORD_OFFSET
        svc[at:at + 6] = bytes.fromhex('FFC8FF91') + (k % 2).to_bytes(2, 'big')
    spec = dict(table=19, actions={0x70: dict(name='A', records=[(0x2311FA, 2), (0x231200, 3), (0x231206, 7)],
                                               end=S.END_HOLD)})
    data, base = kof_image()
    result, log = S.install_slice(bytes(data), bytes(svc), 0x1E, spec)
    # Frames replaced in $30's bank; nothing outside the slice's spaces changed for originals.
    assert S.word(result, 0x700000) == S.FRAME_ENTRIES
    assert result[S.FRAME_DIRECTORIES:S.FRAME_DIRECTORIES + 0x100] == data[S.FRAME_DIRECTORIES:S.FRAME_DIRECTORIES + 0x100]
    assert result[base:base + 0x1000] == data[base:base + 0x1000]
    # Own step directory: every copied script redirected, the converted action rewritten.
    own = S.STEP_DIRECTORIES + S.long(result, S.STEP_DIRECTORIES + 4 * 0x30)
    assert own != base and S.long(result, S.STEP_DIRECTORIES + 4 * 0x1E) == base - S.STEP_DIRECTORIES
    idle = S.decode_script(result, own + 2 * S.word(result, own))
    assert [layer[0] & 0x3FF for layer in idle[0]['layers']] == [0, 2]
    attack = S.decode_script(result, own + 2 * S.word(result, own + 2 * 0x70))
    assert [s['duration'] for s in attack] == [2, 3, 7]
    assert [s['layers'][0][0] & 0x3FF for s in attack] == [0, 1, 0]
    assert attack[-1]['control_a'] & S.END_HOLD
    # Palettes: SVC colours 1-15 into $30's blocks; the source fighter's blocks untouched.
    for variant in range(4):
        at = S.PALETTE_BANK + (0x2D00 + 16 * variant) * 32
        delta = S.HUE_SHIFT_DELTAS[variant]
        src_colour_bytes = bytes([variant % 2 + 1, 0])
        src_word = S.word(src_colour_bytes, 0)
        expected_word = S.adjust_color(src_word, delta) if delta != 0 else src_word
        assert S.word(result, at + 2) == expected_word
        # All 16 slots are installed
        for slot in range(16):
            slot_at = at + slot * 32
            # color 0 keeps original value
            assert result[slot_at:slot_at + 2] == data[slot_at:slot_at + 2]
            # colors 1-15 are filled
            assert result[slot_at + 2:slot_at + 32] != data[slot_at + 2:slot_at + 32]
        src = S.PALETTE_BANK + (0x880 + 16 * variant) * 32
        assert result[src:src + 512] == data[src:src + 512]
    assert any(line.startswith('action 0x070') for line in log)


def test_tile_pair_keeps_only_the_fighters_tiles():
    chip = S.SVC_PAIR_TILES * 64
    odd, even = bytes([1]) * chip, bytes([2]) * chip
    a, b = S.write_tile_pair(odd, even, 0x40002, 0x40003)
    assert a[0x80:0x100] == bytes([1]) * 0x80 and b[0x80:0x100] == bytes([2]) * 0x80
    assert not any(a[:0x80]) and not any(a[0x100:])


def test_descriptor_swaps_one_pair_and_refuses_paths():
    text = b'.crom_size = 0x8000000,\n.crom_pairs = {\n' + b''.join(
        b'    {"c%d", "d%d"},\n' % (i, i) for i in range(8)) + b'},\n'
    out = S.replace_descriptor_pair(text, 6, 'g-odd.c1', 'g-even.c2')
    assert b'{"g-odd.c1", "g-even.c2"}' in out and b'{"c6", "d6"}' not in out
    assert out.count(b'{"c0", "d0"}') == 1 and out.count(b'{"c7", "d7"}') == 1
    for index, odd in ((6, '../x'), (8, 'x'), (-1, 'x')):
        try:
            S.replace_descriptor_pair(text, index, odd, 'y')
        except ValueError:
            pass
        else:
            raise AssertionError(f'pair {index} / {odd} was accepted')


def test_command_refuses_a_wrong_hash_and_leaves_no_output():
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        source, svc, out = Path(temp) / 'in.bin', Path(temp) / 'svc.bin', Path(temp) / 'out.bin'
        source.write_bytes(b'\0' * 16)
        svc.write_bytes(b'\0' * 16)
        run = subprocess.run([sys.executable, str(TOOL), 'program', str(source), str(out), '--sha256', '0' * 64,
                              '--svc-program', str(svc), '--svc-sha256', hashlib.sha256(b'\0' * 16).hexdigest(),
                              '--source-id', '0x1e'], capture_output=True, text=True)
        assert run.returncode == 1 and 'SHA-256' in run.stderr and not out.exists()


def test_a_converted_pose_outside_the_verified_palette_slots_is_refused():
    svc, records = svc_with_poses()
    svc[records + 10] = 0x20  # pose 0 now uses an offset past slot 15 ($10-$1F)
    at = 0x2311FA + S.SVC_RECORD_OFFSET
    svc[at:at + 6] = bytes(6)
    spec = dict(table=19, actions={0x70: dict(name='A', records=[(0x2311FA, 2)], end=S.END_HOLD)})
    data, _ = kof_image()
    try:
        S.install_slice(bytes(data), bytes(svc), 0x1E, spec)
    except ValueError as error:
        assert 'palette offset 0x20' in str(error)
    else:
        raise AssertionError('an unverified palette reference was accepted')


def test_poses_using_upper_palette_offsets_are_accepted():
    svc, records = svc_with_poses()
    # Test all 4 upper offsets used in Guile's poses: 0x18, 0x19, 0x1A, 0x1B
    for off in (0x18, 0x19, 0x1A, 0x1B):
        svc[records + 10] = off
        at = 0x2311FA + S.SVC_RECORD_OFFSET
        svc[at:at + 6] = bytes(6)
        spec = dict(table=19, actions={0x70: dict(name='A', records=[(0x2311FA, 2)], end=S.END_HOLD)})
        data, _ = kof_image()
        result, log = S.install_slice(bytes(data), bytes(svc), 0x1E, spec)
        assert any('all 16 palette slots mapped and verified' in line for line in log)


def test_adjust_color_hue_shift_and_invariants():
    # Delta 0 returns color unchanged
    assert S.adjust_color(0x7FEB, 0) == 0x7FEB
    # Neutrals (white, grey, black) stay unchanged
    for neutral in (0x7FFF, 0x0000, 0x3DEE):
        assert S.adjust_color(neutral, -3) == neutral
        assert S.adjust_color(neutral, 3) == neutral
    # Dark bit 15 preserved
    assert S.adjust_color(0x8000 | 0x7FEB, -3) & 0x8000 == 0x8000
    # Cool saturated color (green / cyan / blue) shifts
    green = 0x07E0  # saturated green
    shifted_c = S.adjust_color(green, -3)
    shifted_d = S.adjust_color(green, 3)
    assert shifted_c != green
    assert shifted_d != green
    assert shifted_c != shifted_d


def test_command_writes_nothing_when_the_log_path_is_not_allowed():
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        source, svc, out = Path(temp) / 'in.bin', Path(temp) / 'svc.bin', Path(temp) / 'out.bin'
        log = Path(temp) / 'existing.log'
        log.write_text('kept')
        source.write_bytes(b'\0' * 16)
        svc.write_bytes(b'\0' * 16)
        run = subprocess.run([sys.executable, str(TOOL), 'program', str(source), str(out),
                              '--sha256', hashlib.sha256(b'\0' * 16).hexdigest(), '--svc-program', str(svc),
                              '--svc-sha256', hashlib.sha256(b'\0' * 16).hexdigest(), '--source-id', '0x1e',
                              '--log', str(log)], capture_output=True, text=True)
        assert run.returncode == 1 and not out.exists() and log.read_text() == 'kept'


def test_slice_converts_universal_actions_with_correct_timing_and_flags():
    svc, _ = svc_with_poses()
    # Populate records for run, backstep, forward jump, rolls, GC CD
    # Run loop: 0x230F3C..0x230F5A
    for i in range(6):
        at = (0x230F3C + 6 * i) + S.SVC_RECORD_OFFSET
        svc[at:at + 6] = bytes.fromhex('FFC8FF91') + (0).to_bytes(2, 'big')
    # Run start (0x230F36) and stop (0x230F5A)
    svc[0x230F36 + S.SVC_RECORD_OFFSET:0x230F36 + S.SVC_RECORD_OFFSET + 6] = bytes.fromhex('FFD8FF91') + (0).to_bytes(2, 'big')

    # Backstep hop: 0x230F66..0x230F7E
    for i, addr in enumerate((0x230F66, 0x230F6C, 0x230F72, 0x230F78, 0x230F7E)):
        at = addr + S.SVC_RECORD_OFFSET
        svc[at:at + 6] = bytes.fromhex('FFD8FF91') + (0).to_bytes(2, 'big')

    # Forward jump rise (0x230D7A..) with 0x8000 flag
    for i in range(4):
        at = (0x230D7A + 6 * i) + S.SVC_RECORD_OFFSET
        svc[at:at + 6] = bytes.fromhex('FFC8FF81') + (0x8000 | 1).to_bytes(2, 'big')

    # Break-fall (0x23105C, 0x231062)
    svc[0x23105C + S.SVC_RECORD_OFFSET:0x23105C + S.SVC_RECORD_OFFSET + 6] = bytes.fromhex('FFD8FF91') + (0).to_bytes(2, 'big')
    svc[0x231062 + S.SVC_RECORD_OFFSET:0x231062 + S.SVC_RECORD_OFFSET + 6] = bytes.fromhex('FFD8FFA1') + (1).to_bytes(2, 'big')

    # GC CD: 0x231644.. (15 records)
    for i in range(15):
        at = (0x231644 + 6 * i) + S.SVC_RECORD_OFFSET
        svc[at:at + 6] = bytes.fromhex('FFD8FF91') + (i % 2).to_bytes(2, 'big')

    import universal_actions as U
    univ = U.build_universal_actions()
    spec = dict(table=19, actions={
        U.RUN_START: univ[U.RUN_START],
        U.RUN_LOOP: univ[U.RUN_LOOP],
        U.RUN_STOP: univ[U.RUN_STOP],
        U.BACKSTEP_HOP: univ[U.BACKSTEP_HOP],
        0x08: univ[0x08],  # forward jump rise
        U.FORWARD_ROLL_ACTIVE: univ[U.FORWARD_ROLL_ACTIVE],
        U.BACK_ROLL_ACTIVE: univ[U.BACK_ROLL_ACTIVE],
        U.GUARD_CANCEL_ATTACK: univ[U.GUARD_CANCEL_ATTACK],
    })

    data, base = kof_image()
    result, log = S.install_slice(bytes(data), bytes(svc), 0x1E, spec)
    own = S.STEP_DIRECTORIES + S.long(result, S.STEP_DIRECTORIES + 4 * 0x30)

    # 1. Run loop (0x45): 6 steps of 4 frames = 24 frames, END_RESTART
    run_loop = S.decode_script(result, own + 2 * S.word(result, own + 2 * U.RUN_LOOP))
    assert [s['duration'] for s in run_loop] == [4, 4, 4, 4, 4, 4]
    assert run_loop[-1]['control_a'] & S.END_RESTART

    # 2. Backstep hop (0x48): 5 steps of [3, 2, 4, 9, 2] = 20 frames, END_HOLD
    hop = S.decode_script(result, own + 2 * S.word(result, own + 2 * U.BACKSTEP_HOP))
    assert [s['duration'] for s in hop] == [3, 2, 4, 9, 2]
    assert hop[-1]['control_a'] & S.END_HOLD

    # 3. Forward jump rise (0x08): 4 steps of [6, 4, 4, 2], carrying H-flip 0x8000
    f_jump = S.decode_script(result, own + 2 * S.word(result, own + 2 * 0x08))
    assert [s['duration'] for s in f_jump] == [6, 4, 4, 2]
    assert all((s['layers'][0][0] & 0x8000) == 0x8000 for s in f_jump)
    assert f_jump[-1]['control_a'] & S.END_RESTART

    # 4. Evasive rolls: forward active (0x4B) and back active (0x4E)
    f_roll = S.decode_script(result, own + 2 * S.word(result, own + 2 * U.FORWARD_ROLL_ACTIVE))
    b_roll = S.decode_script(result, own + 2 * S.word(result, own + 2 * U.BACK_ROLL_ACTIVE))
    assert [s['duration'] for s in f_roll] == [10, 10]
    assert [s['duration'] for s in b_roll] == [10, 10]
    # Forward roll has pose 1 then pose 0 (reverse of break-fall)
    assert f_roll[0]['layers'][0][0] & 0x3FF == 1
    assert f_roll[1]['layers'][0][0] & 0x3FF == 0
    # Backward roll has pose 0 then pose 1 (forward break-fall)
    assert b_roll[0]['layers'][0][0] & 0x3FF == 0
    assert b_roll[1]['layers'][0][0] & 0x3FF == 1

    # 5. Guard Cancel Attack (0x83): 15 steps of [2, 2, 2, 2, 2, 2, 13, 2, 2, 2, 2, 2, 2, 2, 3] = 42 frames
    gc = S.decode_script(result, own + 2 * S.word(result, own + 2 * U.GUARD_CANCEL_ATTACK))
    assert [s['duration'] for s in gc] == [2, 2, 2, 2, 2, 2, 13, 2, 2, 2, 2, 2, 2, 2, 3]
    assert gc[-1]['control_a'] & S.END_HOLD



def test_template_timing_keeps_every_template_step_and_draws_the_svc_pose_shown_at_that_time():
    """Moves run on the template's code (ticket 05): one KOF step per template step, so the
    durations, boxes, flags (spawn and cancel triggers), commands and sounds stay the template's,
    and only the drawn pose and its offset come from the SVC animation, scaled onto the template's time."""
    svc = svc_image({0x230000: (-40, -111, 4), 0x230006: (-56, -111, 5), 0x23000C: (-48, -111, 0x8006)})
    trigger = dict(TEMPLATE_STEP, duration=2, flags=bytes.fromhex('00031380'), boxes={}, sound=None,
                   command=0, operands=b'')
    hit = dict(TEMPLATE_STEP, duration=6, boxes={2: bytes.fromhex('02ff00100810')}, sound=0x44B6,
               command=0, operands=b'')
    last = dict(TEMPLATE_STEP, duration=4, boxes={}, sound=None, command=0, operands=b'', control_a=0x80)
    template = [S.decode_step(S.encode_step(step), 0) for step in (TEMPLATE_STEP, trigger, hit, last)]
    spec = dict(name='sonic boom', records=[(0x230000, 3), (0x230006, 3), (0x23000C, 6)],
                end=S.END_HOLD, timing='template')
    log = []
    steps = S.decode_script(S.convert_action(0xA0, spec, template, svc, log), 0)
    assert [s['duration'] for s in steps] == [7, 2, 6, 4]
    # Template time 0, 7, 9 and 15 of 19 frames fall on SVC time 0, 4.4, 5.7 and 9.5 of 12.
    assert [s['layers'][0][0] & 0x3FF for s in steps] == [4, 5, 5, 6]
    assert steps[3]['layers'][0][0] & 0xC000 == 0x8000          # the record's flip flag is kept
    assert steps[0]['layers'][0][0] & 0xC000 == 0x8000          # template bits when the record has none
    assert [s['layers'][0][1:] for s in steps][:2] == [(-20, 56), (-28, 56)]
    assert [s['flags'] for s in steps] == [t['flags'] for t in template]
    assert [s['boxes'] for s in steps] == [t['boxes'] for t in template]
    assert [s['sound'] for s in steps] == [0x1234, None, 0x44B6, None]
    assert steps[0]['command'] == TEMPLATE_STEP['command']
    assert steps[-1]['control_a'] & S.END_HOLD and not any(s['control_a'] & 0xC0 for s in steps[:-1])
    assert len(log) == 4 and 'template step 1' in log[1]


def test_template_timing_drops_the_template_extra_layers():
    two_layers = dict(TEMPLATE_STEP, layers=[(0x8005, -21, 56), (0x0123, 4, 4)])
    template = [S.decode_step(S.encode_step(two_layers), 0)]
    svc = svc_image({0x230000: (0, 0, 7)})
    spec = dict(name='x', records=[(0x230000, 4)], end=S.END_HOLD, timing='template')
    steps = S.decode_script(S.convert_action(0x5E, spec, template, svc, []), 0)
    assert len(steps[0]['layers']) == 1 and steps[0]['layers'][0][0] & 0x3FF == 7


def test_template_timing_draws_svc_records_that_chain_a_second_layer():
    """Bit 13 of an SVC pose word chains the next record as one more layer (the Sonic Boom arm)."""
    svc = svc_image({0x230000: (-64, -111, 0x20FA), 0x230006: (-40, -100, 0x00FB), 0x23000C: (0, 0, 4)})
    template = [S.decode_step(S.encode_step(TEMPLATE_STEP), 0)] * 2
    spec = dict(name='boom', records=[(0x230000, 1), (0x23000C, 1)], end=S.END_HOLD, timing='template')
    steps = S.decode_script(S.convert_action(0xA0, spec, template, svc, []), 0)
    assert [(w & 0x3FF, x, y) for w, x, y in steps[0]['layers']] == [(0xFA, -32, 56), (0xFB, -20, 50)]
    assert all(not w & 0x2000 for w, _, _ in steps[0]['layers'])
    assert len(steps[1]['layers']) == 1


def test_upper_slots_take_the_fighters_effect_palettes():
    """SVC loads hardware palettes $18-$1B for a fighter from numbers ID x $40 + $1300 + 0..3
    (measured in MAME, ticket 05): the Sonic Boom and the somersault trails draw with them. The
    fighter's colour sets leave slots 8-15 empty, so slots 8-11 of every KOF block take the four
    effect palettes, the same in every colour variant (no hue shift)."""
    svc, _ = svc_with_poses()
    for k in range(4):
        number = 19 * 0x40 + 0x1300 + k
        p = S.SVC_PALETTES + number * 32
        svc[p:p + 2] = number.to_bytes(2, 'big')
        svc[p + 2:p + 32] = bytes([0x0A, 0x40 + k]) * 15
    spec = dict(table=19, actions={})
    data, _ = kof_image()
    result, log = S.install_slice(bytes(data), bytes(svc), 0x1E, spec)
    for variant in range(4):
        block = S.PALETTE_BANK + (0x2D00 + 16 * variant) * 32
        for k in range(4):
            at = block + (8 + k) * 32
            assert result[at + 2:at + 32] == bytes([0x0A, 0x40 + k]) * 15
            assert result[at:at + 2] == data[at:at + 2]
    assert any('effect palettes' in line for line in log)


def test_template_timing_can_draw_the_blank_frame():
    """Template effects with no Guile art (Ash's hit sparks) keep their timing and draw nothing."""
    template = [S.decode_step(S.encode_step(TEMPLATE_STEP), 0)] * 2
    spec = dict(name='spark', records=[(None, 1)], end=S.END_HOLD, timing='template')
    steps = S.decode_script(S.convert_action(0x39C, spec, template, svc_image({}), [], blank_frame=444), 0)
    assert [s['layers'][0][0] & 0x3FF for s in steps] == [444, 444]
    assert [s['boxes'] for s in steps] == [TEMPLATE_STEP['boxes']] * 2


def test_template_timing_can_drop_the_templates_cancel_permissions():
    """ADR 0003: an import keeps only the cancels of its SVC data. The low nibble of a step's third
    flag byte opens the template's cancels into supers and specials; the high nibbles (move-script
    triggers such as the projectile spawn) stay."""
    step = dict(TEMPLATE_STEP, flags=bytes.fromhex('00031380'))
    template = [S.decode_step(S.encode_step(step), 0)]
    spec = dict(name='boom', records=[(0x230000, 1)], end=S.END_HOLD, timing='template', cancels=False)
    out = S.decode_script(S.convert_action(0xA0, spec, template, svc_image({0x230000: (0, 0, 4)}), []), 0)
    assert out[0]['flags'] == bytes.fromhex('00031080')
    spec['cancels'] = True
    out = S.decode_script(S.convert_action(0xA0, spec, template, svc_image({0x230000: (0, 0, 4)}), []), 0)
    assert out[0]['flags'] == bytes.fromhex('00031380')


def test_an_own_voice_plays_once_on_step_zero_whatever_the_template():
    """Tickets 11-12: the imported voice word plays on step 0 only. With a template whose action has
    more steps (Ash's standing A, ticket 05) the voice must not repeat on later steps."""
    svc = svc_image({0x230000: (0, 0, 4), 0x230006: (0, 0, 5), 0x23000C: (0, 0, 6)})
    template = [S.decode_step(S.encode_step(dict(TEMPLATE_STEP, sound=0x4BE0)), 0)] * 3
    spec = dict(name='A', records=[(0x230000, 2), (0x230006, 3), (0x23000C, 7)], end=S.END_HOLD, sound=0x404D)
    steps = S.decode_script(S.convert_action(0x70, spec, template, svc, []), 0)
    assert [s['sound'] for s in steps] == [0x404D, None, None]
