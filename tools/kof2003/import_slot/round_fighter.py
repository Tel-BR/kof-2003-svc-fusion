"""Build per-fighter pre-fight declarations from the private SVC donor."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

import kof_compiler as compiler
import match_install as match
import round_intro
import stage_guard
import svc_extract
import svc_solo_slice as svc


# States installed through the current Import Stage (Standing Idle, walk with its measured
# SVC speed, Neutral Crouch, approved Multi-Shift tag choreography, and KO fall / lie-down /
# next-teammate entry).
POSTURE_AND_TAG_STATES = (0, 1, 2, 4, 5, 6, 0x38, 0x39, 0x3F, 0x0C1, 0x0C2, 0x0DA, 0x0DB, 0x0DC, 0x0DD)
# Walk actions start with CMD_VELOCITY_SET at the SVC speed: forward positive, back negative.
WALK_DIRECTIONS = {compiler.ACT_WALK_FWD: 1, compiler.ACT_WALK_BACK: -1}


def round_tables(fighter, intro_animation, *, sound_word=None, voice_step=None, ko_sound_word=None):
    """Compile installed states, entrance and optional Route F intro voice.

    ko_sound_word is accepted for declaration parity (sound.bin) and reserved for the
    round-ending K.O. engine dispatch ($3106, ticket 02); $19E itself stays silent on DOWN.
    """
    del ko_sound_word
    matrix = compiler.build_universal_state_matrix()
    unverified = [state for state in POSTURE_AND_TAG_STATES if not matrix[state].installable]
    if unverified:
        names = ', '.join(f'${state:03X}' for state in unverified)
        raise ValueError(f'unverified SVC animation ids for state {names}: measure them first')
    unmeasured = [state for state in POSTURE_AND_TAG_STATES if state in stage_guard.UNIMPLEMENTED_LOCOMOTION_STATES]
    if unmeasured:
        names = ', '.join(f'${state:03X}' for state in unmeasured)
        raise ValueError(f'unmeasured locomotion physics for state {names}: keep guarded until Basic Combat')
    handlers = stage_guard.default_state_handlers(match.STATE_ENTRIES)
    actions = {compiler.ACT_PUSHBOX_SET: compiler.build_action_3ff_pushbox_set(fighter)}
    for state in POSTURE_AND_TAG_STATES:
        spec = matrix[state]
        handlers[state] = spec.canonical_handler
        if state == 0x0DA:
            actions.update(compiler.compile_ko_action_scripts(fighter))
            continue
        for index, action in enumerate(spec.actions):
            animation = fighter.animations[spec.svc_anim_ids[min(index, len(spec.svc_anim_ids) - 1)]]
            loop = spec.loop and action not in compiler.ONE_SHOT_POSTURE_ACTIONS
            velocity = None
            if action in WALK_DIRECTIONS:
                velocity = (WALK_DIRECTIONS[action] * compiler.walk_velocity(fighter), 0)
            actions[action] = compiler.compile_animation_to_step_script(
                animation, fighter, action, loop=loop, sound_map={},
                velocity_override=velocity,
                stop_motion=action in compiler.STATIONARY_ACTIONS)
    handlers[round_intro.INTRO_STATE] = round_intro.NATIVE_INTRO
    handlers[round_intro.STANDBY_STATE] = round_intro.NATIVE_STANDBY
    intro_script = compiler.compile_animation_to_step_script(
        fighter.animations[intro_animation], fighter, round_intro.INTRO_ACTION,
        sound_map={})
    if sound_word is not None:
        decoded = svc.decode_script(intro_script, 0)
        if voice_step is None or not 0 <= voice_step < len(decoded):
            raise ValueError(f'intro voice step {voice_step} is outside the display script')
        step = decoded[voice_step]
        step['control_b'] |= 0x80
        step['sound'] = sound_word
        intro_script = b''.join(svc.encode_step(step) for step in decoded)
    actions[round_intro.INTRO_ACTION] = intro_script
    steps = bytearray(2 * match.DIRECTORY_ENTRIES)
    offsets = {}
    blob_offsets = {}
    for action, script in sorted(actions.items()):
        if action != round_intro.INTRO_ACTION and script in blob_offsets:
            offsets[action] = blob_offsets[script]
        else:
            offset = len(steps) // 2
            offsets[action] = offset
            if action != round_intro.INTRO_ACTION:
                blob_offsets[script] = offset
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


def publish_prepared_directory(staged, output):
    # Windows scanners can briefly hold a newly written ROM open.
    for delay in (0.1, 0.3, 0.7):
        try:
            staged.rename(output)
            return
        except PermissionError as error:
            if getattr(error, 'winerror', None) not in (5, 32) or output.exists():
                raise
            sleep(delay)
    staged.rename(output)


def prepare_round(svc_program, pairs, selection_roms, output, *, slot, table, intro_animation,
                  fixed, bank, steps_at, palette_index, tile_shift, voice_step, sound_word, voice,
                  ko_sound_word=None):
    """Append the donor tiles to both graphics chips and publish the slot declaration together.

    pairs maps each zero-based SVC graphics pair to its odd and even chip paths.
    tile_shift maps original SVC tile numbers into the final KOF graphics set.
    """
    private = match.PRIVATE.resolve()
    svc_program = svc_program.resolve()
    pairs = {index: tuple(path.resolve() for path in pair) for index, pair in pairs.items()}
    existing_chips = [(selection_roms / name).resolve() for name in ('selection-c9.bin', 'selection-c10.bin')]
    sources = [svc_program, *existing_chips, *(path for pair in pairs.values() for path in pair)]
    if not output.resolve().is_relative_to(private) or any(
            not path.is_relative_to(private) for path in sources):
        raise ValueError('inputs and output must stay under private/')
    if output.exists():
        raise ValueError('choose a new output directory')
    program = svc_extract.load_svc_rom(svc_program)
    fighter = svc_extract.extract_fighter(program, table)
    frames, _, (first, last) = svc.build_frame_directory(program, table, allow_multiple_pairs=True)
    pair_tiles = svc.SVC_PAIR_TILES
    source_pairs = range(first // pair_tiles, last // pair_tiles + 1)
    if set(source_pairs) != set(pairs):
        raise ValueError(f'{fighter.name}: the supplied graphics pairs do not cover its tiles')
    state, steps = round_tables(fighter, intro_animation, voice_step=voice_step,
                                sound_word=sound_word if voice else None,
                                ko_sound_word=ko_sound_word if voice else None)
    destination = first + tile_shift
    if not match.ADDED_SPACE[0] <= destination <= last + tile_shift < match.ADDED_SPACE[1]:
        raise ValueError('destination tiles are outside Added Space')
    count = last - first + 1
    # No fighter-specific command handlers are installed for the pre-fight stage.
    callbacks = match.handlers.RTS_TARGET.to_bytes(4, 'big') * match.handlers.STUB_ROUTINES
    declared_sounds = [sound_word] + ([ko_sound_word] if ko_sound_word is not None else [])
    sound_blob = b''.join(word.to_bytes(2, 'big') for word in declared_sounds) + b'\xff\xff'
    sound_meta = {'at': fixed + 0x2C04}
    if voice and ko_sound_word is not None:
        sound_meta['universal_voices'] = {
            str(match.VOICE_SLOT_KO): ko_sound_word,
            str(match.VOICE_SLOT_KO_ALT): ko_sound_word,
        }
    files = {
        'state': (state, {'at': fixed}),
        'routines_1': (callbacks, {'at': fixed + 0xC00}),
        'routines_2': (callbacks, {'at': fixed + 0x1C00}),
        'commands': (b'\xff' * 4, {'at': fixed + 0x2C00}),
        # Sound routing declares the available requests even in the unvoiced control.
        'sound': (sound_blob, sound_meta),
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
            existing = existing_chips[half].read_bytes()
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
        publish_prepared_directory(staged, output)
