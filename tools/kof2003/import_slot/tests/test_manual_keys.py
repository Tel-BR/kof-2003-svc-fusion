"""Check the private manual keyboard preparation on invented source text."""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
TOOL = ROOT / 'tools/kof2003/import_slot/manual_keys.py'
BUTTONS = (('UP', 'NG_UP'), ('DOWN', 'NG_DOWN'), ('LEFT', 'NG_LEFT'), ('RIGHT', 'NG_RIGHT'),
           ('Z', 'NG_A'), ('X', 'NG_B'), ('C', 'NG_C'), ('V', 'NG_D'))


def invented_source():
    lines = [f'    if (k[SDL_SCANCODE_{key}]) in->p1 |= {bit};' for key, bit in BUTTONS]
    return ('static void read_keys(ng_input_t *in) {\n' + '\n'.join(lines) + '\n}\n').encode()


def prepare(data):
    with tempfile.TemporaryDirectory(dir=ROOT / 'private/work') as temp:
        source, dest = Path(temp) / 'input.c', Path(temp) / 'output.c'
        source.write_bytes(data)
        run = subprocess.run([sys.executable, str(TOOL), str(source), str(dest),
                              '--sha256', hashlib.sha256(data).hexdigest()], capture_output=True, text=True)
        assert source.read_bytes() == data
        return run, (dest.read_bytes() if dest.exists() else None)


def test_command_maps_manual_player_one_keys_without_changing_source():
    run, result = prepare(invented_source())
    assert run.returncode == 0, run.stderr
    manual = dict(UP='SPACE', DOWN='S', LEFT='A', RIGHT='D', Z='KP_4', X='KP_5', C='KP_1', V='KP_2')
    for key, bit in BUTTONS:
        assert f'if (k[SDL_SCANCODE_{manual[key]}]) in->p1 |= {bit};'.encode() in result


def test_command_adds_player_two_arrows_and_zxcv_beside_player_one():
    run, result = prepare(invented_source())
    assert run.returncode == 0, run.stderr
    for key, bit in BUTTONS:
        assert f'if (k[SDL_SCANCODE_{key}]) in->p2 |= {bit};'.encode() in result
    assert result.count(b'in->p2 |=') == 8
    assert result.count(b'in->p1 |=') == 8


def test_command_refuses_a_source_without_the_eight_default_player_one_lines():
    run, result = prepare(invented_source().replace(b'SDL_SCANCODE_V', b'SDL_SCANCODE_B'))
    assert run.returncode == 1
    assert result is None


def test_command_keeps_windows_line_endings_on_both_players_lines():
    run, result = prepare(invented_source().replace(b'\n', b'\r\n'))
    assert run.returncode == 0, run.stderr
    assert result.count(b'\r\n') == 18 and result.count(b'\n') == 18
    assert b'in->p2 |= NG_D;\r\n' in result
