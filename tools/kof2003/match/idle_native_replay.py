"""Replay a candidate's normal round starts and verify each trio fighter's Standing Idle on both sides.

Run from tools/kof2003 on the machine that plays the native player:

    py -3 -m match.idle_native_replay CANDIDATE_DIR OUTPUT_DIR [--svc-program MAINCPU.BIN]

CANDIDATE_DIR holds `build/KOF 2003.exe`, `roms/` and the round-intro-30/31/32.txt replays (P1 Guile
with P2 Chun-Li, both sides Dhalsim, P1 Chun-Li with P2 Guile). The expected cycles come from the
declared step scripts compiled from the owner's SVC dump; the native probe must reproduce them for two
cycles plus the restart. Every output stays under private/ (probe logs hold game memory).
"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "import_slot"))

from match import idle_native
from match.intro_proof import clean_native_run
from match.run import ROOT, run_native

FRAMES = 4800
GUILE, DHALSIM, CHUNLI = 0x30, 0x31, 0x32
# replay number -> (P1 leader, P2 leader)
REPLAYS = {GUILE: (GUILE, CHUNLI), DHALSIM: (DHALSIM, DHALSIM), CHUNLI: (CHUNLI, GUILE)}
# Palette word the engine reports for each fighter at the tested (default) colour selection.
PALETTES = {GUILE: "0070", DHALSIM: "0072", CHUNLI: "0070"}
SVC_PROGRAM = ROOT / "private/work/decryption-mame/results/svc-program-mame/maincpu.bin"
STOCK_PROGRAM = ROOT / "private/work/decryption-mame/results/kof2003-port/271-pd.bin"
SVC_TABLES = {GUILE: 19, DHALSIM: 20, CHUNLI: 18}
INTRO_ANIMATIONS = {GUILE: 348, DHALSIM: 348, CHUNLI: 352}


def declared_cycles(svc_program):
    """Fighter id -> the Standing Idle steps the round tables declare."""
    import idle_cycle
    import kof_compiler
    import round_fighter
    import svc_extract
    program = svc_extract.load_svc_rom(Path(svc_program))
    ground = kof_compiler.stock_ground_reference(STOCK_PROGRAM.read_bytes())
    cycles = {}
    for fighter, table in SVC_TABLES.items():
        _, steps = round_fighter.round_tables(svc_extract.extract_fighter(program, table),
                                              INTRO_ANIMATIONS[fighter], ground=ground)
        cycles[fighter] = idle_cycle.compiled_idle_cycle(steps)
    return cycles


def check(candidate, output, replay, side, fighter, cycle, run=run_native):
    out = output / f"idle-{replay:02x}-{side.name}"
    probe = out / "probe.tsv"
    run(candidate / f"round-intro-{replay:02x}.txt", FRAMES, [], out,
        player=candidate / "build" / "KOF 2003.exe", rom_path=candidate / "roms", verify=False,
        runner=clean_native_run, environment={
            "KOF_NATIVE_PROBE": idle_native.probe_spec(side), "KOF_NATIVE_PROBE_LOG": str(probe),
            "KOF_NATIVE_PROBE_FIRST": "0"})
    return idle_native.verify_side(probe.read_text(), side, fighter, cycle, PALETTES[fighter])


def run_battery(candidate, output, cycles, run=run_native, workers=3):
    """Return {(replay, side name): ('ok', fighter, anchor, period) or ('FAIL', fighter, diagnostic)}."""
    jobs = [(replay, idle_native.SIDES[name], fighter)
            for replay, fighters in REPLAYS.items() for name, fighter in zip(("P1", "P2"), fighters)]

    def one(job):
        replay, side, fighter = job
        try:
            anchor, period = check(candidate, output, replay, side, fighter, cycles[fighter], run)
            return (replay, side.name), ("ok", fighter, anchor, period)
        except ValueError as error:
            return (replay, side.name), ("FAIL", fighter, str(error))

    with ThreadPoolExecutor(max_workers=workers) as pool:
        return dict(pool.map(one, jobs))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--svc-program", type=Path, default=SVC_PROGRAM)
    options = parser.parse_args(argv)
    if not options.output.resolve().is_relative_to((ROOT / "private").resolve()):
        parser.error("OUTPUT_DIR must be under private/ (probe logs hold game memory)")
    results = run_battery(options.candidate, options.output, declared_cycles(options.svc_program))
    for (replay, side), result in sorted(results.items()):
        status, fighter, *detail = result
        print(f"round-intro-{replay:02x} {side} ${fighter:02X}: "
              + (f"two {detail[1]}-tick cycles and restart verified from tick {detail[0]}"
                 if status == "ok" else f"FAIL {detail[0]}"))
    return int(any(result[0] != "ok" for result in results.values()))


if __name__ == "__main__":
    sys.exit(main())
