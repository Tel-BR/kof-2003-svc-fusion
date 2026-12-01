"""Build per-fighter pre-fight declarations from the private SVC donor."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import kof_compiler as compiler
import match_install as match
import round_intro
import svc_extract
import svc_solo_slice as svc


POSTURE_AND_TAG_STATES = (0, 1, 2, 4, 5, 6, 0x38, 0x39, 0x0C1, 0x0C2)


def _set_step_sound(step, sound_word):
    if sound_word is None:
        step['control_b'] &= ~0x80
        step['sound'] = None
    else:
        step['control_b'] |= 0x80
        step['sound'] = sound_word


def round_tables(fighter, intro_animation, voice=None):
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
            loop = spec.loop and action not in compiler.ONE_SHOT_POSTURE_ACTIONS
            actions[action] = compiler.compile_animation_to_step_script(
                animation, fighter, action, loop=loop, sound_map={},
                stop_motion=action in compiler.STATIONARY_ACTIONS)
    handlers[round_intro.INTRO_STATE] = round_intro.NATIVE_INTRO
    handlers[round_intro.STANDBY_STATE] = round_intro.NATIVE_STANDBY
    intro_script = compiler.compile_animation_to_step_script(
        fighter.animations[intro_animation], fighter, round_intro.INTRO_ACTION,
        sound_map={voice.svc_word: voice.sound_word} if voice else {})
    if voice:
        decoded = svc.decode_script(intro_script, 0)
        # Original step 0 load occurs during $023BEA match init on the same frame the stage BGM is queued
        # and before the 8-frame pre‑intro hold; we now defer the leading trigger to display step 1.
        if len(decoded) > 1 and decoded[0]['sound'] is not None and decoded[1]['sound'] is None:
            _set_step_sound(decoded[1], decoded[0]['sound'])
            _set_step_sound(decoded[0], None)
        for part in voice.parts:
            if part.step is not None:
                _set_step_sound(decoded[part.step], part.sound_word)
        intro_script = b''.join(svc.encode_step(step) for step in decoded)
    actions[round_intro.INTRO_ACTION] = intro_script
    steps = bytearray(2 * match.DIRECTORY_ENTRIES)
    offsets = {}
    for action, script in sorted(actions.items()):
        offsets[action] = len(steps) // 2
        steps.extend(script)
    for action in range(match.DIRECTORY_ENTRIES):
        match.put_word(steps, 2 * action, offsets.get(action, offsets[0]))
    return b''.join(pc.to_bytes(4, 'big') for pc in handlers), steps


def round_palettes(program, table):
    spec = {'table': table}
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


def prepare_round(svc_program, pairs, selection_roms, output, *, slot, table, intro_animation,
                  fixed, bank, steps_at, palette_index, tile_shift, voice, play_voice=True):
    """Append the donor tiles to both graphics chips and publish the slot declaration together.

    pairs maps each zero-based SVC graphics pair to its odd and even chip paths.
    tile_shift maps original SVC tile numbers into the final KOF graphics set.
    """
    private = match.PRIVATE.resolve()
    paths = [svc_program, selection_roms, output, *(path for pair in pairs.values() for path in pair)]
    if not all(path.resolve().is_relative_to(private) for path in paths):
        raise ValueError('inputs and output must stay under private/')
    if output.exists():
        raise ValueError('choose a new output directory')
    if voice.slot != slot:
        raise ValueError(f'the voice belongs to slot ${voice.slot:02X}')
    program = svc_extract.load_svc_rom(svc_program)
    fighter = svc_extract.extract_fighter(program, table)
    frames, _, (first, last) = svc.build_frame_directory(program, table, allow_multiple_pairs=True)
    pair_tiles = svc.SVC_PAIR_TILES
    source_pairs = range(first // pair_tiles, last // pair_tiles + 1)
    if set(source_pairs) != set(pairs):
        raise ValueError(f'{fighter.name}: the supplied graphics pairs do not cover its tiles')
    state, steps = round_tables(fighter, intro_animation, voice if play_voice else None)
    destination = first + tile_shift
    if not match.ADDED_SPACE[0] <= destination <= last + tile_shift < match.ADDED_SPACE[1]:
        raise ValueError('destination tiles are outside Added Space')
    count = last - first + 1
    # No fighter-specific command handlers are installed for the pre-fight stage.
    callbacks = match.handlers.RTS_TARGET.to_bytes(4, 'big') * match.handlers.STUB_ROUTINES
    files = {
        'state': (state, {'at': fixed}),
        'routines_1': (callbacks, {'at': fixed + 0xC00}),
        'routines_2': (callbacks, {'at': fixed + 0x1C00}),
        'commands': (b'\xff' * 4, {'at': fixed + 0x2C00}),
        # The intro's sound request(s). Without --voice the scripts emit none.
        'sound': (b''.join(w.to_bytes(2, 'big') for w in voice.sound_words) + b'\xff\xff',
                  {'at': fixed + 0x2C04}),
        'rows': (bytes(match.ROWS_SIZE), {}),
        'frames': (frames, {'bank': bank}),
        'steps': (steps, {'at': steps_at}),
        'palettes': (round_palettes(program, table), {'index': palette_index}),
    }
    with TemporaryDirectory(dir=output.parent) as temporary:
        staged = Path(temporary) / 'fighter'
        staged.mkdir()
        resources = {}
        for name, (blob, placement) in files.items():
            filename = name + '.bin'
            (staged / filename).write_bytes(blob)
            resources[name] = {'file': filename, **placement}
        resources['tiles'] = [{'source_first': first + svc.ADDED_SPACE_SHIFT,
                               'first': destination, 'count': count}]
        declaration = {'fighter': fighter.name, 'slot_id': slot, 'resources': resources}
        (staged / 'declaration.json').write_text(json.dumps(declaration, indent=2), encoding='utf-8')
        for half, name in enumerate(('selection-c9.bin', 'selection-c10.bin')):
            existing = (selection_roms / name).read_bytes()
            start = (destination - svc.ADDED_SPACE_SHIFT) * 64
            if len(existing) > start:
                raise ValueError(f'{name}: destination overlaps existing graphics')
            with (staged / name).open('wb') as output_chip:
                output_chip.write(existing)
                output_chip.seek(start)
                for index in source_pairs:
                    chip = pairs[index][half].read_bytes()
                    if len(chip) != pair_tiles * 64:
                        raise ValueError(f'{name}: unexpected size for source pair {index}')
                    low = max(first - index * pair_tiles, 0)
                    high = min(last + 1 - index * pair_tiles, pair_tiles)
                    output_chip.write(chip[low * 64:high * 64])
        staged.rename(output)
