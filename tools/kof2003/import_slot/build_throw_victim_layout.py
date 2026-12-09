"""Generate throw_victim_layout.py (ticket 13) from the stock KOF 2003 program and the private grab inventory.

The inventory (private/work/received-grabs/kof/kof_throw_inventory.json) lists every stock throw,
command grab and grab-like hit, the victim state it requests and the victim state's reaction script.
This tool keeps, for each victim state, its stock handler and the actions of its script, and for each
throw-victim choreography action the stock reaction frame every step reuses: (source action, source
step, source step count, mirrored, upside down), by majority over the stock fighters, or None for a
throw-only pose. Only ids, addresses and counts are written; no game bytes.

usage: python build_throw_victim_layout.py INVENTORY.json STOCK_271-pd.bin OUTPUT.py
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kof_compiler as compiler  # noqa: E402
import svc_solo_slice as S  # noqa: E402

# Yamazaki's $1C8 script decodes $800/$112 after $2D8/$32B, but live it leaves to $115 after $32B.
UNVERIFIED_SCRIPT_ACTIONS = {0x1C8: (0x800, 0x112)}

# Attacker-relative floor contacts verified in native replay. Use the shared settled frame
# when it is also present in the source knockdown's airborne animation.
GROUNDED_REACTION_STEPS = {(0x319, 3)}


def reaction_sources(matrix):
    """Stock actions whose frames a victim may reuse: every installed reaction, idle and crouch."""
    out = []
    order = [*range(0x0E0, 0x0F6), *range(0x122, 0x126), *range(0x0F6, 0x122), *range(0x126, 0x12D),
             0x0D5, 0x0D6, 0x0D7, 0x0D8, 0x0D9, 0x0DA, 0x0DB, 0x0DC, 0x0DD, 0x000, 0x004, 0x005, 0x006]
    for state in order:
        if state in matrix:
            out += [action for action in matrix[state].actions if action not in out]
    return out + [0x22F]  # guard-crush reel: reused by a few victims, substituted at compile time


def frame_is_horizontal(program, fighter, word):
    """True when the stock frame is wider than tall (a victim lying or flying), from its tile columns/rows."""
    base = S.FRAME_DIRECTORIES + S.long(program, S.FRAME_DIRECTORIES + 4 * fighter)
    record = base + 2 * S.word(program, base + 2 * (word & 0x3FF))
    return program[record + 2] > program[record + 3]


def step_sources(program, actions, sources):
    cache = {}
    settles = {air: settle for _, air, _, settle, *_ in compiler.KNOCKDOWN_LAYOUT}

    def steps(fighter, action):
        if (fighter, action) not in cache:
            try:
                cache[fighter, action] = compiler.stock_action_steps(program, fighter, action)
            except (ValueError, IndexError):
                cache[fighter, action] = []
        return cache[fighter, action]

    index = {}
    for fighter in compiler.STOCK_FIGHTER_IDS:
        frames = {}
        for action in sources:
            st = steps(fighter, action)
            for i, step in enumerate(st):
                word = step['layers'][0][0]
                frames.setdefault(word & 0x3FF, []).append((action, i, len(st), word & 0x3000))
        index[fighter] = frames
    def signature(st):
        return tuple((x['duration'], x['command'], x['operands'], x['flags'], x['control_a'] & 0xF0) for x in st)

    out = {}
    for action in actions:
        # Vote only among the victims that carry the most common choreography (as throw_victims reads it).
        common = Counter(signature(steps(f, action)) for f in compiler.STOCK_FIGHTER_IDS).most_common(1)[0][0]
        votes = defaultdict(Counter)
        shapes = defaultdict(lambda: defaultdict(Counter))  # step -> source key -> horizontal votes
        for fighter in compiler.STOCK_FIGHTER_IDS:
            if signature(steps(fighter, action)) != common:
                continue
            for i, step in enumerate(steps(fighter, action)):
                word = step['layers'][0][0]
                hits = index[fighter].get(word & 0x3FF)
                if not hits:
                    votes[i][None] += 1
                else:
                    # Prefer a reaction that shows the frame in the same orientation (no flip to add).
                    same = [hit for hit in hits if hit[3] == word & 0x3000]
                    src, k, n, flips = (same or hits)[0]
                    if ((action, i) in GROUNDED_REACTION_STEPS and step['command'] == 0x04
                            and step['operands'][2:] == bytes(2)):
                        # At floor height, prefer the matching settled pose of the same knockdown.
                        # A stock fighter can reuse this exact frame in both phases, while a donor
                        # can draw a different pose at the equivalent point of its airborne reel.
                        src, k, n, flips = next((hit for hit in same if hit[0] == settles.get(src)),
                                                (src, k, n, flips))
                    rel = (word & 0x3000) ^ flips
                    key = (src, k, n, bool(rel & 0x1000), bool(rel & 0x2000))
                    votes[i][key] += 1
                    shapes[i][key][frame_is_horizontal(program, fighter, word)] += 1
        selected = []
        for step_index, counts in sorted(votes.items()):
            source = counts.most_common(1)[0][0]
            if source is None:
                selected.append(None)
            else:
                horizontal = shapes[step_index][source].most_common(1)[0][0]
                selected.append((*source, horizontal))
        out[action] = tuple(selected)
    return out


def main():
    inventory, program_path, output = (Path(arg) for arg in sys.argv[1:4])
    inv = json.loads(inventory.read_text())
    program = program_path.read_bytes()
    choreo = {a['action'] for a in inv['victim_actions'] if a['role'] == 'throw-victim choreography'}
    states = []
    for record in sorted(inv['victim_states'], key=lambda r: r['state']):
        state = record['state']
        drop = UNVERIFIED_SCRIPT_ACTIONS.get(state, ())
        actions = tuple(dict.fromkeys(s['action'] for s in record['steps'] if s['action'] not in drop))
        who = ', '.join(record['requested_by'][:2]) or 'follow-up'
        states.append((state, record['handler'], f'Throw Victim ({who})', actions))
    used = {a for _, _, _, actions in states for a in actions}
    compiled_elsewhere = {0x18B}  # Stand Hit Low Super Back, already a ground hit reaction
    victim_actions = sorted((choreo & used) - compiled_elsewhere)
    sources = step_sources(program, victim_actions, reaction_sources(compiler.build_universal_state_matrix()))
    lines = ['"""Generated by build_throw_victim_layout.py (ticket 13). Ids and addresses only; do not edit."""',
             '', '# (state, stock handler, name, actions of its reaction script)', 'THROW_VICTIM_STATES = (']
    for state, handler, name, actions in states:
        acts = ', '.join(f'0x{a:03X}' for a in actions)
        lines.append(f"    (0x{state:03X}, 0x{handler:06X}, {name!r}, ({acts},)),")
    lines += [')', '',
              '# victim action -> per stock step: (source action, source step, source steps, mirrored, upside down,',
              '# stock frame wider than tall)',
              '# or None for a throw-only pose (drawn from an SVC posture group in throw_victims.py)',
              'THROW_VICTIM_STEPS = {']
    for action in victim_actions:
        steps = ', '.join('None' if s is None else f'(0x{s[0]:03X}, {s[1]}, {s[2]}, {s[3]}, {s[4]}, {s[5]})'
                          for s in sources[action])
        lines.append(f'    0x{action:03X}: ({steps},),')
    lines += ['}', '']
    output.write_text('\n'.join(lines), encoding='ascii')
    print(f'{len(states)} victim states, {len(victim_actions)} victim actions -> {output}')


if __name__ == '__main__':
    main()
