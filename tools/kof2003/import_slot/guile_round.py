"""Prepare Guile's pre-fight declaration and two extended Selection graphics chips in private/.

With --voice the intro step script requests Guile's round-start voice, which
intro_voice.py installs in the same candidate's sound ROMs (ticket 04).
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import intro_voice
import kof_compiler as compiler
import match_install as match
import round_intro
import svc_extract
import svc_solo_slice as svc


SLOT = 0x30
SVC_TABLE = 19
INTRO_ANIMATION = 348
POSTURE_AND_TAG_STATES = (0, 1, 2, 4, 5, 6, 0x38, 0x39)
FRAME_BANK = 0x800000
STEP_ADDRESS = 0x806000


def round_tables(fighter, intro_animation=INTRO_ANIMATION, voice=None):
    """State and step tables; `voice` (an intro_voice.IntroVoice) maps its SVC sound row
    to the KOF request in the intro, and every other SVC sound stays silent."""
    matrix = compiler.build_universal_state_matrix()
    handlers = [round_intro.IDLE] * match.STATE_ENTRIES
    actions = {compiler.ACT_PUSHBOX_SET: compiler.build_action_3ff_pushbox_set(fighter)}
    for state in POSTURE_AND_TAG_STATES:
        spec = matrix[state]
        handlers[state] = spec.canonical_handler
        for index, action in enumerate(spec.actions):
            animation = fighter.animations[spec.svc_anim_ids[min(index, len(spec.svc_anim_ids) - 1)]]
            actions[action] = compiler.compile_animation_to_step_script(
                animation, fighter, action, loop=spec.loop, sound_map={})
    handlers[round_intro.INTRO_STATE] = round_intro.NATIVE_INTRO
    handlers[round_intro.STANDBY_STATE] = round_intro.NATIVE_STANDBY
    actions[round_intro.INTRO_ACTION] = compiler.compile_animation_to_step_script(
        fighter.animations[intro_animation], fighter, round_intro.INTRO_ACTION,
        sound_map={voice.svc_word: voice.sound_word} if voice else {})
    steps = bytearray(2 * match.DIRECTORY_ENTRIES)
    offsets = {}
    for action, script in sorted(actions.items()):
        offsets[action] = len(steps) // 2
        steps.extend(script)
    for action in range(match.DIRECTORY_ENTRIES):
        match.put_word(steps, 2 * action, offsets.get(action, offsets[0]))
    return b''.join(pc.to_bytes(4, 'big') for pc in handlers), steps


def round_palettes(program):
    spec = {'table': SVC_TABLE}
    sets = svc.svc_colour_sets(program, spec)
    _, effects = svc.svc_effect_palettes(program, spec)
    palettes = bytearray(match.PALETTE_BYTES)
    for variant, delta in enumerate(svc.HUE_SHIFT_DELTAS):
        base = variant * svc.PALETTE_SLOTS * svc.PALETTE_SIZE
        for slot in range(svc.PALETTE_SLOTS):
            for colour in range(1, 16):
                offset = slot * svc.PALETTE_SIZE + 2 * colour
                value = svc.word(sets[variant % 2], offset)
                match.put_word(palettes, base + offset, svc.adjust_color(value, delta) if delta else value)
        for slot, effect in enumerate(effects, start=svc.EFFECT_SLOT):
            start = base + slot * svc.PALETTE_SIZE
            palettes[start + 2:start + svc.PALETTE_SIZE] = effect[2:]
    return palettes


def prepare(svc_program, odd, even, selection_roms, output, voice=None):
    private = match.PRIVATE.resolve()
    if not all(path.resolve().is_relative_to(private) for path in (svc_program, odd, even, selection_roms, output)):
        raise ValueError('inputs and output must stay under private/')
    if output.exists():
        raise ValueError('choose a new output directory')
    if voice is not None and voice.slot != SLOT:
        raise ValueError(f'the voice belongs to slot ${voice.slot:02X}')
    program = svc_extract.load_svc_rom(svc_program)
    fighter = svc_extract.extract_fighter(program, SVC_TABLE)
    frames, _, (first, last) = svc.build_frame_directory(program, SVC_TABLE)
    if first // svc.SVC_PAIR_TILES != 2 or last // svc.SVC_PAIR_TILES != 2:
        raise ValueError('expected Guile frames in SVC graphics pair C5/C6')
    state, steps = round_tables(fighter, voice=voice)
    tile = first % svc.SVC_PAIR_TILES
    count = last - first + 1
    # No fighter-specific command handlers are installed for the pre-fight stage.
    callbacks = match.handlers.RTS_TARGET.to_bytes(4, 'big') * match.handlers.STUB_ROUTINES
    files = {
        'state': (state, {'at': 0x56000}),
        'routines_1': (callbacks, {'at': 0x56C00}),
        'routines_2': (callbacks, {'at': 0x57C00}),
        'commands': (b'\xff' * 4, {'at': 0x58C00}),
        # The intro's one request. Without --voice the scripts emit none.
        'sound': ((voice.sound_word if voice else 0x404F).to_bytes(2, 'big') + b'\xff\xff', {'at': 0x58C04}),
        'rows': (bytes(match.ROWS_SIZE), {}),
        'frames': (frames, {'bank': FRAME_BANK}),
        'steps': (steps, {'at': STEP_ADDRESS}),
        'palettes': (round_palettes(program), {'index': 0x7200}),
    }
    with TemporaryDirectory(dir=output.parent) as temporary:
        staged = Path(temporary) / 'guile'
        staged.mkdir()
        resources = {}
        for name, (blob, placement) in files.items():
            filename = name + '.bin'
            (staged / filename).write_bytes(blob)
            resources[name] = {'file': filename, **placement}
        resources['tiles'] = [{'source_first': first + svc.ADDED_SPACE_SHIFT,
                               'first': tile + svc.ADDED_SPACE_SHIFT, 'count': count}]
        declaration = {'fighter': 'Guile', 'slot_id': SLOT, 'resources': resources}
        (staged / 'declaration.json').write_text(json.dumps(declaration, indent=2), encoding='utf-8')
        for source, name in ((odd, 'selection-c9.bin'), (even, 'selection-c10.bin')):
            chip = source.read_bytes()
            existing = (selection_roms / name).read_bytes()
            start, end = tile * 64, (tile + count) * 64
            if len(chip) != svc.SVC_PAIR_TILES * 64 or len(existing) > start:
                raise ValueError(f'{name}: unexpected chip size or occupied Guile tiles')
            (staged / name).write_bytes(existing + bytes(start - len(existing)) + chip[start:end])
        staged.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('svc_program', 'odd', 'even', 'selection_roms', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--voice', action='store_true',
                        help="request Guile's round-start voice in the intro (install it with intro_voice.py)")
    args = parser.parse_args()
    try:
        prepare(args.svc_program, args.odd, args.even, args.selection_roms, args.output,
                voice=intro_voice.GUILE if args.voice else None)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare Guile: {error}\n')
