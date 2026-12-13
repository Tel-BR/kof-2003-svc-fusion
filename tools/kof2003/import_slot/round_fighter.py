"""Build per-fighter pre-fight declarations from the private SVC donor."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import borrowed_animation
import guard
import hit_reactions
import jump_motion
import kof_compiler as compiler
import match_install as match
import mugen_run as mugen
import normal_attacks
import round_intro
import special_moves
import stage_guard
import throw_victims
import svc_extract
import svc_solo_slice as svc


# Standing Idle, ground movement, Neutral Crouch, the four jumps, ground and aerial normals,
# tag choreography, KO/team entry, the round win and the time-over loss or draw, hit reactions,
# knockdowns, wake-up, safe-fall, dizzy and guards and throw victims.
POSTURE_AND_TAG_STATES = (0, 1, 2, 4, 5, 6, *jump_motion.JUMP_STATES, 0x023, 0x024,
                          *compiler.GUARD_STATES, 0x038, 0x039, 0x03F,
                          *normal_attacks.ALL_NORMAL_STATES, 0x0C1, 0x0C2, 0x0C3, 0x0C4,
                          0x0DA, 0x0DB, 0x0DC, 0x0DD,
                          *hit_reactions.ALL_HIT_REACTION_STATES,
                          *hit_reactions.ALL_KNOCKDOWN_AND_DIZZY_STATES,
                          *throw_victims.INSTALLED_STATES)


WIN_STATE = 0x0C3


def attack_sound_map(animation, move_sounds):
    """Route a normal's (or a win pose's) SVC sound cues.

    The swing and the hit stay stock KOF 2003 (the attack profile's $7100/$7101 on the first
    step and the engine's impact); only move-specific donor effects survive, as Route F words.
    move_sounds maps each SVC cue row to its word; None is the unvoiced control, where every
    cue is silent. A voiced map that misses a cue is refused rather than replaying the swing.
    """
    cues = {step.sound_id for step in animation.steps
            if step.opcode == svc_extract.OP_SOUND and step.sound_id}
    if move_sounds is None:
        return {cue: None for cue in cues}
    missing = sorted(cues - move_sounds.keys())
    if missing:
        raise ValueError(f'SVC sound cue {missing[0]} has no Route F effect or explicit silence')
    return {cue: move_sounds[cue] for cue in cues}


def sound_declaration(fixed, *, intro, ko=None, attack_voices=None, hit_voices=None,
                      safe_fall_voice=None, move_sounds=None, win_sounds=None, special_sounds=None, voice,
                      at=None):
    """Declare every Route F request the slot can make and, when voiced, its universal voices.

    attack_voices is the (light, heavy) pair the stock $7100/$7101 swing dispatcher plays after
    $3014 (rows 0 and 1 of the $3100 tables): every normal speaks, as stock KOF 2003 does.
    hit_voices is the (light, heavy, hard) triple dispatched via $3102/$3103/$3104 on unblocked
    hits (rows 2, 3 and 4 of the $3100 tables, including the short damage grunt heard on DOWN).
    safe_fall_voice is the optional break-fall ($0D5/$056) Route F word (Dhalsim, Chun-Li; None for Guile).
    win_sounds maps the SVC sound rows of the win animations to their Route F words (Basic Combat 02).
    """
    light, heavy = attack_voices if attack_voices is not None else (None, None)
    hit_light, hit_heavy, hit_hard = hit_voices if hit_voices is not None else (None, None, None)
    declared = [intro, ko, light, heavy, hit_light, hit_heavy, hit_hard, safe_fall_voice,
                *sorted(set((move_sounds or {}).values()) - {None}),
                *sorted(set((win_sounds or {}).values()) - {None}),
                *sorted(set((special_sounds or {}).values()) - {None})]
    blob = b''.join(word.to_bytes(2, 'big') for word in declared if word is not None) + b'\xff\xff'
    meta = {'at': fixed + 0x2C04 if at is None else at}
    voices = {}
    if voice and attack_voices is not None:
        voices[str(match.VOICE_SLOT_ATTACK_LIGHT)] = light
        voices[str(match.VOICE_SLOT_ATTACK_HEAVY)] = heavy
    if voice and hit_voices is not None:
        voices[str(match.VOICE_SLOT_HIT_LIGHT)] = hit_light
        voices[str(match.VOICE_SLOT_HIT_HEAVY)] = hit_heavy
        voices[str(match.VOICE_SLOT_HIT_HARD)] = hit_hard
    if voice and ko is not None:
        voices[str(match.VOICE_SLOT_KO)] = ko
        voices[str(match.VOICE_SLOT_KO_ALT)] = ko
    if voices:
        meta['universal_voices'] = voices
    return blob, meta


def round_tables(fighter, intro_animation, *, ground, sound_word=None, voice_step=None,
                 ko_sound_word=None, safe_fall_voice=None, move_sounds=None, win_sounds=None,
                 mugen_run=None, mugen_first_frame=None, special_handlers=None, special_actions=None):
    """Compile installed states, entrance and optional Route F intro voice.

    ground holds the original KOF 2003 pushboxes, run, backstep, jump and normals reference.

    ko_sound_word is accepted for declaration parity (sound.bin) and reserved for the
    round-ending K.O. engine dispatch ($3106, ticket 02); $19E itself stays silent on DOWN.

    win_sounds maps the SVC win animations' sound rows to Route F words; None is the unvoiced
    control, where the win poses stay silent (Basic Combat 02).
    """
    del ko_sound_word
    matrix = compiler.build_universal_state_matrix(svc_table_id=getattr(fighter, 'table_id', None))
    unverified = [state for state in POSTURE_AND_TAG_STATES if not matrix[state].installable]
    if unverified:
        names = ', '.join(f'${state:03X}' for state in unverified)
        raise ValueError(f'unverified SVC animation ids for state {names}: measure them first')
    unmeasured = [state for state in POSTURE_AND_TAG_STATES if state in stage_guard.UNIMPLEMENTED_LOCOMOTION_STATES]
    if unmeasured:
        names = ', '.join(f'${state:03X}' for state in unmeasured)
        raise ValueError(f'unmeasured locomotion physics for state {names}: keep guarded until Basic Combat')
    if ground.normals is None:
        raise ValueError('the stock reference has no ground normals')
    if ground.hit_reactions is None:
        raise ValueError('the stock reference has no hit reactions')
    handlers = stage_guard.default_state_handlers(match.STATE_ENTRIES)
    actions = {compiler.ACT_PUSHBOX_SET: ground.pushboxes}
    actions.update(jump_motion.compile_jump_actions(fighter, ground.jump))
    actions.update(normal_attacks.compile_aerial_normal_actions(
        fighter, ground.jump, ground.normals, attack_sound_map_fn=attack_sound_map,
        move_sounds=move_sounds))
    # Populate the 36 KO fallback scripts first so the 51 measured knockdown states overwrite their
    # own actions (including $197/$199 shared with $0DC/$0DB and $1F9-$20F shared with $0DA).
    actions.update(compiler.compile_ko_action_scripts(fighter))
    actions.update(hit_reactions.compile_hit_reaction_actions(
        fighter, ground.hit_reactions, safe_fall_voice=safe_fall_voice))
    actions.update(throw_victims.compile_throw_victim_actions(fighter, ground.throw_victims))
    actions.update(guard.compile_guard_actions(fighter, ground.guard, matrix))
    for state in POSTURE_AND_TAG_STATES:
        spec = matrix[state]
        handlers[state] = spec.canonical_handler
        if (state in (0x0DA, 0x0DB, 0x0DC, 0x0DD) or state in compiler.GUARD_STATES
                or state in jump_motion.JUMP_STATES
                or state in normal_attacks.AERIAL_NORMALS
                or state in hit_reactions.ALL_HIT_REACTION_STATES
                or state in hit_reactions.ALL_KNOCKDOWN_AND_DIZZY_STATES
                or state in throw_victims.INSTALLED_STATES):
            continue
        for index, action in enumerate(spec.actions):
            animation = fighter.animations[spec.svc_anim_ids[min(index, len(spec.svc_anim_ids) - 1)]]
            loop = spec.loop and action not in compiler.ONE_SHOT_ACTIONS
            attack = ground.normals.profiles[action] if state in normal_attacks.NORMALS else None
            if attack is not None:
                sound_map = attack_sound_map(animation, move_sounds)
            elif state == WIN_STATE:
                sound_map = attack_sound_map(animation, win_sounds)
            else:
                sound_map = {}
            command = compiler.ground_motion_command(fighter, action, ground.motion)
            script = compiler.compile_animation_to_step_script(
                animation, fighter, action, loop=loop,
                sound_map=sound_map,
                sound_override=compiler.stock_movement_sound(action, ground.motion),
                stop_motion=action in compiler.STATIONARY_ACTIONS or attack is not None,
                step_commands={0: command} if command else None,
                box_kinds=compiler.box_kinds_for(action), attack=attack)
            if attack is not None and special_handlers:
                # ADR 0003: special-cancel permission comes per-frame from SVC flags[1] & 0x04.
                # Rapid/chain-cancel permission (KOF 2003 bit 3, 0x08) follows SVC flags[1] & 0x10
                # on light A punches ($040/$041/$042), carried through active and recovery steps
                # like stock Ash.
                svc_frames = [step for step in animation.steps if step.is_frame]
                chain_normal = state in (0x040, 0x041, 0x042)
                chain_open = False
                decoded = svc.decode_script(script, 0)
                for idx, step in enumerate(decoded):
                    svc_f1 = svc_frames[idx].flags[1] if idx < len(svc_frames) and svc_frames[idx].flags else 0
                    if chain_normal and (svc_f1 & 0x10):
                        chain_open = True
                    low_nibble = (0x07 if (svc_f1 & 0x04) else 0) | (0x08 if chain_open else 0)
                    step_flags = bytearray(step['flags'])
                    step_flags[2] = (step_flags[2] & 0xF0) | low_nibble
                    step['flags'] = bytes(step_flags)
                script = b''.join(svc.encode_step(step) for step in decoded)
            if action == compiler.ACT_RUN_LOOP:
                if mugen_run is not None:
                    script = mugen.run_script(script, mugen_run.layers(mugen_first_frame),
                                              mugen_run.pose_ticks)
                # The MUGEN poses replace the dash, but the stock run sound cadence stays: it
                # repeats the pose cycle over the sound period (lcm) so the run is not silent.
                script = compiler.preserve_stock_run_cadence(script, ground.motion)
            actions[action] = script
    # Specials (specials ticket 01): stubs that run the fighter's own special-move scripts.
    for action, script in (special_actions or {}).items():
        if action in actions:
            raise ValueError(f'special action ${action:03X} is already compiled')
        actions[action] = script
    for state, pc in (special_handlers or {}).items():
        if handlers[state] != stage_guard.FALLBACK_HANDLER:
            raise ValueError(f'special state ${state:03X} is already installed')
        handlers[state] = pc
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


# Color Edit edits one 16-colour palette per variant: the slot every Standing Idle frame draws
# with (frame palette offset $10). Measured in the installed trio, crop-adjuster-color-edit 01.
COLOR_EDIT_SLOT = 0
SAVED_VARIANTS = {'C': 2, 'D': 3}


def round_palettes(program, table, saved=None):
    """The four variants of 16 palettes; saved maps 'C'/'D' to a Color Edit palette.

    A saved variant replaces colours 1-15 of the Standing Idle slot of that variant as saved,
    dark bit included. Index zero, the other slots, the effects and a missing variant keep the
    generated colours.
    """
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
    for name, words in (saved or {}).items():
        base = SAVED_VARIANTS[name] * svc.PALETTE_SLOTS * svc.PALETTE_SIZE + COLOR_EDIT_SLOT * svc.PALETTE_SIZE
        for colour in range(1, 16):
            match.put_word(palettes, base + 2 * colour, words[colour])
    return palettes


def prepare_round(svc_program, pairs, selection_roms, output, *, slot, table, intro_animation,
                  fixed, bank, steps_at, palette_index, tile_shift, voice_step, sound_word, voice,
                  ground, ko_sound_word=None, attack_voices=None, hit_voices=None, safe_fall_voice=None,
                  move_sounds=None, win_sounds=None, saved_palettes=None, mugen_run=None,
                  specials=(), stock_specials=None, special_sounds=None, specials_at=None, borrowed_pairs=None):
    """Append the donor tiles to both graphics chips and publish the slot declaration together.

    saved_palettes maps 'C'/'D' to this fighter's saved Color Edit palettes (round_palettes).

    pairs maps each zero-based SVC graphics pair to its odd and even chip paths.
    borrowed_pairs does the same for the pairs a borrowed vanish (another table's animation) draws from.
    tile_shift maps original SVC tile numbers into the final KOF graphics set.
    """
    private = match.PRIVATE.resolve()
    svc_program = svc_program.resolve()
    pairs = {index: tuple(path.resolve() for path in pair) for index, pair in pairs.items()}
    existing_chips = [(selection_roms / name).resolve() for name in ('selection-c9.bin', 'selection-c10.bin')]
    borrowed_pairs = {index: tuple(path.resolve() for path in pair) for index, pair in (borrowed_pairs or {}).items()}
    sources = [svc_program, *existing_chips, *(path for pair in pairs.values() for path in pair),
               *(path for pair in borrowed_pairs.values() for path in pair)]
    if not output.resolve().is_relative_to(private) or any(
            not path.is_relative_to(private) for path in sources):
        raise ValueError('inputs and output must stay under private/')
    if output.exists():
        raise ValueError('choose a new output directory')
    program = svc_extract.load_svc_rom(svc_program)
    fighter = svc_extract.extract_fighter(program, table)
    frames, _, (first, last) = svc.build_frame_directory(program, table, allow_multiple_pairs=True,
                                                    upright=throw_victims.upright_frames(fighter))
    pair_tiles = svc.SVC_PAIR_TILES
    source_pairs = range(first // pair_tiles, last // pair_tiles + 1)
    if set(source_pairs) != set(pairs):
        raise ValueError(f'{fighter.name}: the supplied graphics pairs do not cover its tiles')
    # The MUGEN run poses are new art: their tiles follow the donor's in the Added Space and their
    # frames append after every used entry. The next fighter's tile_shift moves by the tile count.
    mugen_tiles = []
    mugen_first_frame = None
    if mugen_run is not None:
        mugen_dest = last + tile_shift + 1
        if mugen_dest + mugen_run.tile_count > match.ADDED_SPACE[1]:
            raise ValueError(f'{fighter.name}: the MUGEN run tiles exceed the Added Space')
        mugen_first_frame = mugen.first_free_frame(frames)
        records = mugen_run.records(mugen_dest, mugen.RUN_PALETTE)
        frames = mugen.extend_frames(frames, mugen_first_frame, records)
        mugen_tiles = [{'source_first': mugen_dest, 'first': mugen_dest, 'count': mugen_run.tile_count}]
    # A vanish another table owns (Kikoken's burst): its tiles are packed after the donor's and the MUGEN run's,
    # its frames follow theirs, and the animation is compiled from a view that names the new frames.
    borrowed_views, borrowed_donors = {}, []
    wanted = sorted({(row.projectile.vanish_table, row.projectile.vanish_animation) for row in specials
                     if row.projectile is not None and row.projectile.vanish_table is not None})
    next_tile = last + tile_shift + 1 + (mugen_run.tile_count if mugen_run is not None else 0)
    for donor_table, animation_id in wanted:
        donor = borrowed_animation.load(program, donor_table, animation_id)
        if next_tile + donor.tile_count > match.ADDED_SPACE[1]:
            raise ValueError(f'{fighter.name}: the borrowed animation tiles exceed the Added Space')
        first_frame = mugen.first_free_frame(frames)
        frames = mugen.extend_frames(frames, first_frame, borrowed_animation.frame_records(donor, next_tile))
        borrowed_views[(donor_table, animation_id)] = borrowed_animation.fighter_view(
            fighter, donor, animation_id, first_frame)
        borrowed_donors.append((donor, next_tile))
        next_tile += donor.tile_count
    # Specials: own command lists at +$2C00, the sound routing after them, then the specials resource.
    commands_at = fixed + 0x2C00
    commands = special_moves.command_directory(stock_specials, specials) if specials else b'\xff' * 4
    sound_at = commands_at + len(commands) + len(commands) % 2
    sound_blob, sound_meta = sound_declaration(fixed, intro=sound_word, ko=ko_sound_word,
                                               attack_voices=attack_voices, hit_voices=hit_voices,
                                               safe_fall_voice=safe_fall_voice,
                                               move_sounds=move_sounds, win_sounds=win_sounds,
                                               special_sounds=special_sounds,
                                               voice=voice, at=sound_at if specials else None)
    compiled = None
    if specials:
        base = specials_at if specials_at is not None else (sound_at + len(sound_blob) + 3) // 4 * 4
        all_special_sounds = {**(move_sounds or {}), **(special_sounds or {})} if voice else None
        compiled = special_moves.compile_specials(
            fighter, program, specials, stock_specials, base=base, table=table,
            free_actions=special_moves.FREE_ACTIONS, sound_words=all_special_sounds, borrowed=borrowed_views)
    state, steps = round_tables(fighter, intro_animation, ground=ground, voice_step=voice_step,
                                sound_word=sound_word if voice else None,
                                ko_sound_word=ko_sound_word if voice else None,
                                safe_fall_voice=safe_fall_voice if voice else None,
                                move_sounds=move_sounds if voice else None,
                                win_sounds=win_sounds if voice else None,
                                mugen_run=mugen_run, mugen_first_frame=mugen_first_frame,
                                special_handlers=compiled and compiled.handlers,
                                special_actions=compiled and compiled.actions)
    rows = normal_attacks.slot_rows(program, table, ground.normals,
                                    projectiles=(stock_specials, compiled.attacks) if compiled else None)
    if len(rows) != match.ROWS_SIZE:
        raise ValueError(f'rows must be {match.ROWS_SIZE} bytes')
    destination = first + tile_shift
    if not match.ADDED_SPACE[0] <= destination <= last + tile_shift < match.ADDED_SPACE[1]:
        raise ValueError('destination tiles are outside Added Space')
    count = last - first + 1
    # No fighter-specific command handlers are installed for the pre-fight stage.
    callbacks = match.handlers.RTS_TARGET.to_bytes(4, 'big') * match.handlers.STUB_ROUTINES
    files = {
        # The stock win handler picks one of this many poses from the slot's win table row.
        'state': (state, {'at': fixed, 'win_poses': compiler.WIN_POSE_COUNT}),
        'routines_1': (callbacks, {'at': fixed + 0xC00}),
        'routines_2': (callbacks, {'at': fixed + 0x1C00}),
        'commands': (commands, {'at': commands_at}),
        # Sound routing declares the available requests even in the unvoiced control.
        'sound': (sound_blob, sound_meta),
        'rows': (rows, {}),
        'frames': (frames, {'bank': bank}),
        'steps': (steps, {'at': steps_at}),
        'palettes': (round_palettes(program, table, saved_palettes), {'index': palette_index}),
    }
    if compiled is not None:
        meta = {'at': base, 'root': compiled.root, 'projectile_states': compiled.projectile_states}
        if compiled.effect_states is not None:
            meta['effect_states'] = compiled.effect_states
        if compiled.run_state is not None:
            meta['run_state'] = compiled.run_state
        if compiled.attached_contact_wait:
            meta['attached_contact_wait'] = True
        files['specials'] = (compiled.blob, meta)
    with TemporaryDirectory(dir=output.parent) as temporary:
        staged = Path(temporary) / 'fighter'
        staged.mkdir()
        resources = {}
        for name, (blob, placement) in files.items():
            filename = name + '.bin'
            (staged / filename).write_bytes(blob)
            resources[name] = {'file': filename, **placement}
        resources['tiles'] = [{'source_first': first + svc.ADDED_SPACE_SHIFT,
                               'first': destination, 'count': count}] + mugen_tiles + [
            {'source_first': at, 'first': at, 'count': donor.tile_count} for donor, at in borrowed_donors]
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
                if mugen_run is not None:
                    odd, even = mugen_run.chips()
                    output_chip.write(odd if half == 0 else even)
                for donor, _ in borrowed_donors:
                    output_chip.write(borrowed_animation.tile_chips(donor, borrowed_pairs)[half])
        match.publish_prepared_directory(staged, output)
