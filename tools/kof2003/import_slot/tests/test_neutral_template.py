"""The Neutral Template installer, exercised on an invented program image only."""
import struct
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL))
import neutral_template as N  # noqa: E402

TEMPLATE_TABLE = 0x060000      # invented: the template fighter's 721-entry state table
TEMPLATE_BLOCK = 0x079A00      # invented: the template fighter's command block


def invented_image():
    data = bytearray(b'\x5a' * 0x400000)
    data[0x380000:0x380100] = bytes(0x100)  # no step directory installed
    for fighter in range(0x40):
        struct.pack_into('>I', data, N.STATE_TABLE_DIR + 4 * fighter, TEMPLATE_TABLE)
        struct.pack_into('>H', data, N.CMD_SPECIAL_DIR + 2 * fighter, TEMPLATE_BLOCK - N.CMD_SPECIAL_DIR)
        struct.pack_into('>H', data, N.CMD_NORMAL_DIR + 2 * fighter, 0x1000 + fighter)
    for state in range(721):
        struct.pack_into('>I', data, TEMPLATE_TABLE + 4 * state, 0x020000 + 2 * state)
    # stance word table: every stance points at the list that follows it
    for stance in range(8):
        struct.pack_into('>h', data, TEMPLATE_BLOCK + 2 * stance, 16)
    targets = [0x087, 0x061, 0x004, 0x080, 0x000, 0x001, 0x07B, 0x086]
    for k, target in enumerate(targets):
        struct.pack_into('>IBBBBHH', data, TEMPLATE_BLOCK + 16 + 12 * k,
                         0x30000000 + k, 0x10, 0x10, 0x08, 0, 0, target)
    struct.pack_into('>I', data, TEMPLATE_BLOCK + 16 + 12 * len(targets), 0xFFFFFFFF)
    data[N.SLOT30_STATE_TABLE:0x060000] = b'\xff' * (0x060000 - N.SLOT30_STATE_TABLE)
    return data


def installed():
    original = invented_image()
    return original, N.install_neutral_template(bytearray(original), fighter_id=0x30, template_id=0x00)


def test_command_directories_are_word_tables_and_stay_untouched():
    original, data = installed()
    span = slice(N.CMD_SPECIAL_DIR, N.CMD_NORMAL_DIR + 2 * 0x40 + 0x80)
    assert data[span] == original[span]


def test_universal_states_come_from_the_template_and_specials_from_hook_slots():
    _, data = installed()
    table = struct.unpack_from('>I', data, N.STATE_TABLE_DIR + 4 * 0x30)[0]
    assert table == N.SLOT30_STATE_TABLE
    entry = lambda s: struct.unpack_from('>I', data, table + 4 * s)[0]  # noqa: E731
    for state in list(range(0x000, 0x070)) + list(range(0x0C0, 0x2C5)):
        assert entry(state) == 0x020000 + 2 * state
    for state in range(0x070, 0x0C0):
        assert entry(state) == N.SLOT30_HOOK_BASE + 2 * (state - 0x070)


def test_main_command_list_keeps_only_universal_targets():
    _, data = installed()
    targets = []
    p = N.SLOT30_CMD_MAIN_LIST
    while struct.unpack_from('>I', data, p)[0] != 0xFFFFFFFF:
        targets.append(struct.unpack_from('>H', data, p + 10)[0])
        p += 12
    assert targets == [0x061, 0x004, 0x000, 0x001]
    assert struct.unpack_from('>I', data, N.SLOT30_CMD_EMPTY_LIST)[0] == 0xFFFFFFFF


def test_hook_slots_hold_rts():
    _, data = installed()
    for slot in range(N.SLOT30_HOOK_BASE, N.SLOT30_HOOK_BASE + 512, 2):
        assert struct.unpack_from('>H', data, slot)[0] == 0x4E75


# ---- step-script sanitization (invented scripts in the real step format) ----

import svc_solo_slice as S  # noqa: E402


def step(command=0x06, flags0=0x00, end=0, operands=None):
    if operands is None:
        operands = bytes(S.COMMAND_OPERANDS.get(command, 0))
    return S.encode_step(dict(duration=4, mask=0x06, flags=bytes([flags0, 0, 0, 0]),
                              layers=[(0x0001, 0, 0)], control_a=end, boxes={}, sound=None,
                              command=command, operands=operands))


def image_with_step_directories():
    data = invented_image()
    template_dir, fighter_dir, count = 0x381000, 0x390000, 4
    struct.pack_into('>I', data, S.STEP_DIRECTORIES + 0x00 * 4, template_dir - S.STEP_DIRECTORIES)
    struct.pack_into('>I', data, S.STEP_DIRECTORIES + 0x30 * 4, fighter_dir - S.STEP_DIRECTORIES)
    struct.pack_into('>H', data, template_dir, count)          # template: first script after its table
    scripts = [
        step(0x06, 0x18) + step(0x1B, 0x00, S.END_HOLD, bytes(range(12))),   # burn bits + odd command
        step(0x06, 0x00, S.END_RESTART),                                     # clean
        step(0x05, 0x00, S.END_HOLD, bytes(range(6))),                       # $05: kept as is
    ]
    at = fighter_dir + 2 * 0x100                                             # converted scripts sit far away
    offsets = []
    for blob in scripts:
        offsets.append((at - fighter_dir) // 2)
        data[at:at + len(blob)] = blob
        at += len(blob) + (len(blob) & 1)
    for k, off in enumerate([offsets[0], offsets[1], offsets[2], offsets[1]]):
        struct.pack_into('>H', data, fighter_dir + 2 * k, off)
    return data, fighter_dir, offsets, scripts


def test_sanitizer_reads_the_template_action_count_and_the_real_step_format():
    data, fighter_dir, offsets, scripts = image_with_step_directories()
    before = bytes(data)
    totals = N.sanitize_step_directory(data, 0x30, 0x00)
    assert totals == dict(scripts=3, burns=1, converted=1, kept=1)
    first = S.decode_script(data, fighter_dir + 2 * offsets[0])
    assert [s['flags'][0] for s in first] == [0x00, 0x00]
    assert first[1]['command'] == 0x1A and first[1]['operands'] == bytes(range(8))
    clean = fighter_dir + 2 * offsets[1]
    assert data[clean:clean + len(scripts[1])] == before[clean:clean + len(scripts[1])]
    kept = fighter_dir + 2 * offsets[2]
    assert data[kept:kept + len(scripts[2])] == before[kept:kept + len(scripts[2])]
    assert data[fighter_dir:fighter_dir + 8] == before[fighter_dir:fighter_dir + 8]
    changed = [a for a in range(len(data)) if data[a] != before[a]]
    script0 = fighter_dir + 2 * offsets[0]
    assert all(script0 <= a < script0 + len(scripts[0]) for a in changed)


def test_hook_owned_actions_lose_every_step_command():
    data, fighter_dir, offsets, scripts = image_with_step_directories()
    N.sanitize_step_directory(data, 0x30, 0x00, hook_actions=(0,))
    first = S.decode_script(data, fighter_dir + 2 * offsets[0])
    assert [s['command'] for s in first] == [0x00, 0x00]
    assert [s['flags'][0] for s in first] == [0x00, 0x00]
    kept = S.decode_script(data, fighter_dir + 2 * offsets[2])
    assert kept[0]['command'] == 0x05
