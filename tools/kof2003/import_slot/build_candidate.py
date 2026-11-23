"""Reproducible build pipeline for KOF 2003 Imported Character candidates (Phase 6).

Chains the complete candidate assembly starting from the base MVS control
(mvs-control-v0.1.0) under private/, applying all transformation tools from
tools/kof2003/import_slot/:
  * relocate_action_tables.py
  * relocate_frames.py
  * selection_table.py
  * wire_slot_lookups.py
  * map_victory_screen.py
  * map_intro_opponent.py
  * map_fighter_handlers.py
  * map_opponent_rows.py
  * map_hitbox_kinds.py
  * svc_solo_slice.py (includes universal_actions.py)
  * presentation_assets.py
  * name_plate.py
  * rehearsal_descriptor.py

Configures the 128 MiB descriptor with Guile's tile pairs in the Added Space,
and compiles the native player (KOF 2003.exe).
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = ROOT / 'private'
sys.path.insert(0, str(Path(__file__).resolve().parent))

import guile_moveset  # noqa: E402
import hugo_moveset  # noqa: E402
import kof_compiler  # noqa: E402
import map_fighter_handlers  # noqa: E402
import map_hitbox_kinds  # noqa: E402
import map_intro_opponent  # noqa: E402
import map_opponent_rows  # noqa: E402
import map_victory_screen  # noqa: E402
import name_plate  # noqa: E402
import neutral_template  # noqa: E402
import patch_voice_sample  # noqa: E402
import presentation_assets  # noqa: E402
import rehearsal_descriptor  # noqa: E402
import rehearsal_palettes  # noqa: E402
import relocate_action_tables  # noqa: E402
import relocate_frames  # noqa: E402
import selection_table  # noqa: E402
import svc_solo_slice  # noqa: E402
import wire_slot_lookups  # noqa: E402

# Known reference hashes
CONTROL_PD_HASH = 'f6ad2e2d7496eb094b92108b85aca6c71cf6fb397c690e49a04048da27143215'
CONTROL_S1_HASH = 'd6327c711ac102ef01abbadd2e03127384cf65ffc0a6213c121129da6839eebc'
SVC_PROG_HASH = '7e2025976c1cdacb37cda878bd12d81dff2dd788115cb5e1a083137787b02dc7'
SVC_C5_HASH = 'b0005ffc43bcc86e055f1c84d1a544f55f659d5402365b7d12e7b1ef3f9b5242'
SVC_C6_HASH = '56970a0c1a162af4a02c9df04c42296bfe940a99f9d238b80cfc136c22a28801'

# The original fighter whose code and data the imported fighter runs on (its "template"):
# command lists, move scripts, own routines, hit rows, boxes and step scripts are copied
# from it, and only the art comes from SVC. Ash Crimson ($00) by the owner's decision of
# 2026-11-21 (ticket 05): his charge moves match Guile's (ticket 35). The Kyo rehearsal used $1E.
TEMPLATE_ID = 0x00


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_inside_private(*paths):
    private = PRIVATE.resolve(strict=True)
    for p in paths:
        if not Path(p).resolve().is_relative_to(private):
            raise ValueError(f'Path {p} must be inside private/')


def build_candidate_roms(control_dir, out_roms_dir, chain_dir, svc_prog, svc_c5, svc_c6,
                         svc_v1=None, template_id=TEMPLATE_ID, imported_id=0x30, frame_offset=0x700000,
                         fighter='hugo', pipeline='automated'):
    """Build the complete patched ROM set for the candidate on the given template fighter."""
    fighter_id = template_id
    check_inside_private(control_dir, out_roms_dir, chain_dir, svc_prog, svc_c5, svc_c6)
    out_roms_dir.mkdir(parents=True, exist_ok=True)
    chain_dir.mkdir(parents=True, exist_ok=True)
    # Every cached chain image depends on the template and fighter; refuse to mix.
    marker = chain_dir / 'template.txt'
    expected_marker = f'0x{template_id:02X}_{fighter}'
    if marker.exists() and marker.read_text().strip() != expected_marker:
        raise ValueError(f'chain {chain_dir} was built on {marker.read_text().strip()}, '
                         f'not {expected_marker}; use a new chain directory')
    marker.write_text(f'{expected_marker}\n')

    # 1. Copy base ROMs (except 271-pd.bin and 271-s1.s1 which will be modified)
    for item in control_dir.iterdir():
        if item.is_file() and item.name not in ('271-pd.bin', '271-s1.s1'):
            dest = out_roms_dir / item.name
            if not dest.exists():
                shutil.copy2(item, dest)

    base_pd = control_dir / '271-pd.bin'
    base_s1 = control_dir / '271-s1.s1'

    # 2. Sequential pipeline of program modifications
    cur_pd = base_pd
    cur_hash = sha256(cur_pd)

    # 2.1 Relocate action tables
    tables_bin = chain_dir / 'tables.bin'
    if not tables_bin.exists():
        relocate_action_tables.prepare(cur_pd, tables_bin, cur_hash, fighter_id=fighter_id)
    cur_pd = tables_bin
    cur_hash = sha256(cur_pd)

    # 2.2 Relocate frames (own bank at frame_offset)
    frames_bin = chain_dir / 'frames.bin'
    if not frames_bin.exists():
        relocate_frames.prepare(cur_pd, frames_bin, cur_hash, fighter_id=fighter_id, file_offset=frame_offset)
    cur_pd = frames_bin
    cur_hash = sha256(cur_pd)

    # 2.3 Allocate dedicated palette blocks for ID $30
    palettes_bin = chain_dir / 'palettes.bin'
    if not palettes_bin.exists():
        rehearsal_palettes.prepare(cur_pd, palettes_bin, cur_hash, fighter_id=fighter_id)
    cur_pd = palettes_bin
    cur_hash = sha256(cur_pd)

    # 2.4 Selection table (expand grid to 45 cells, slot $30 at cell 39)
    selection_bin = chain_dir / 'selection.bin'
    if not selection_bin.exists():
        selection_table.prepare(cur_pd, selection_bin, cur_hash)
    cur_pd = selection_bin
    cur_hash = sha256(cur_pd)

    # 2.4 Wire slot lookups
    wired_bin = chain_dir / 'wired.bin'
    if not wired_bin.exists():
        wire_slot_lookups.prepare(cur_pd, wired_bin, cur_hash, fighter_id=fighter_id)
    cur_pd = wired_bin
    cur_hash = sha256(cur_pd)

    # 2.5 Map victory screen
    victory_bin = chain_dir / 'victory.bin'
    if not victory_bin.exists():
        map_victory_screen.prepare(cur_pd, victory_bin, cur_hash)
    cur_pd = victory_bin
    cur_hash = sha256(cur_pd)

    # 2.6 Map intro opponent
    intro_bin = chain_dir / 'intro.bin'
    if not intro_bin.exists():
        map_intro_opponent.prepare(cur_pd, intro_bin, cur_hash)
    cur_pd = intro_bin
    cur_hash = sha256(cur_pd)

    # 2.7 Map fighter handlers: stub if neutral template is used (Hugo/Guile), else Ash template routines
    handlers_bin = chain_dir / 'handlers.bin'
    if not handlers_bin.exists():
        stub = (fighter in ('hugo', 'guile'))
        map_fighter_handlers.prepare(cur_pd, handlers_bin, cur_hash, fighter_id=fighter_id, stub=stub)
    cur_pd = handlers_bin
    cur_hash = sha256(cur_pd)

    # 2.8 Map opponent rows (proxy to source fighter)
    opponents_bin = chain_dir / 'opponents.bin'
    if not opponents_bin.exists():
        map_opponent_rows.prepare(cur_pd, opponents_bin, cur_hash, proxy=fighter_id)
    cur_pd = opponents_bin
    cur_hash = sha256(cur_pd)

    # 2.9 Map hitbox kinds (copy hitbox kind bitset pointer)
    hitbox_bin = chain_dir / 'hitbox.bin'
    if not hitbox_bin.exists():
        map_hitbox_kinds.prepare(cur_pd, hitbox_bin, cur_hash, fighter_id=fighter_id)
    cur_pd = hitbox_bin
    cur_hash = sha256(cur_pd)

    # 2.10 SVC solo slice (poses, step scripts, palettes, universal actions)
    slice_bin = chain_dir / 'slice.bin'
    slice_log = chain_dir / 'slice.log'
    if not slice_bin.exists():
        if pipeline == 'automated' and svc_prog.stat().st_size >= 0x800000:
            table_id = 19 if fighter == 'guile' else 26
            raw_svc = svc_prog.read_bytes()
            cur_data = bytearray(cur_pd.read_bytes())
            patched, log_lines, compiled = kof_compiler.install_fighter_slice(
                cur_data, raw_svc, table_id=table_id, fighter_id=imported_id
            )
            slice_bin.write_bytes(patched)
            slice_log.write_text('\n'.join(log_lines) + '\n', encoding='utf-8')
        else:
            spec = svc_solo_slice.HUGO if fighter == 'hugo' else svc_solo_slice.GUILE_V2
            svc_solo_slice.prepare(cur_pd, slice_bin, cur_hash, svc_prog, sha256(svc_prog),
                                   fighter_id, slice_log, spec=spec)
    cur_pd = slice_bin
    cur_hash = sha256(cur_pd)

    # 2.11 Neutral template & sanitized engine boundary (Hugo/Guile)
    if fighter in ('hugo', 'guile'):
        neutral_bin = chain_dir / 'neutral.bin'
        if not neutral_bin.exists():
            hook_actions = hugo_moveset.HOOK_ACTIONS if fighter == 'hugo' else guile_moveset.HOOK_ACTIONS
            fighter_tag = b'HUGO' if fighter == 'hugo' else b'GUIL'
            neutral_template.prepare(cur_pd, neutral_bin, cur_hash, fighter_id=imported_id,
                                     template_id=template_id, hook_actions=hook_actions,
                                     fighter_tag=fighter_tag)
        cur_pd = neutral_bin
        cur_hash = sha256(cur_pd)

    # 2.12 Presentation assets validation and installation
    pres_bin = chain_dir / 'presentation.bin'
    if not pres_bin.exists():
        data = cur_pd.read_bytes()
        result, summary = presentation_assets.install_presentation_assets(data, fighter_id=imported_id)
        pres_bin.write_bytes(result)
    cur_pd = pres_bin
    cur_hash = sha256(cur_pd)

    # 2.13 In-fight name plate
    final_pd = out_roms_dir / '271-pd.bin'
    final_s1 = out_roms_dir / '271-s1.s1'
    if not final_pd.exists() or not final_s1.exists():
        if final_pd.exists():
            final_pd.unlink()
        if final_s1.exists():
            final_s1.unlink()
        letter_sources = hugo_moveset.LETTER_SOURCES if fighter == 'hugo' else guile_moveset.LETTER_SOURCES
        name_plate.prepare(cur_pd, final_pd, cur_hash, base_s1, final_s1, sha256(base_s1),
                           letter_sources=letter_sources)

    # 2.14 Imported voice sample (Ticket 11, Guile only)
    if fighter == 'guile':
        if svc_v1 is None:
            svc_v1 = PRIVATE / 'work/decryption-mame/results/svc-port/269-v1.v1'
        patch_voice_sample.patch_candidate_roms(out_roms_dir, svc_v1)

    # 3. Graphics pair: extract fighter tiles into Added Space pair
    c13 = out_roms_dir / f'{fighter}-svc.c13'
    c14 = out_roms_dir / f'{fighter}-svc.c14'
    if not c13.exists() or not c14.exists():
        table = hugo_moveset.TABLE if fighter == 'hugo' else guile_moveset.TABLE
        svc_solo_slice.prepare_graphics(svc_c5, svc_c6, c13, c14, svc_prog, sha256(svc_prog),
                                        sha256(svc_c5), sha256(svc_c6), table=table)

    return final_pd, final_s1, c13, c14

    return final_pd, final_s1, c13, c14


def build_candidate_port(port_src_dir, out_port_dir, odd_name='guile-svc.c13', even_name='guile-svc.c14'):
    """Prepare port source with 128 MiB descriptor and Added Space graphics pair."""
    check_inside_private(port_src_dir, out_port_dir)
    src_dir = out_port_dir / 'src'
    src_dir.mkdir(parents=True, exist_ok=True)

    for name in ('game.h', 'main.c', 'recomp_main.c'):
        dest = src_dir / name
        if not dest.exists():
            shutil.copy2(port_src_dir / name, dest)

    orig_game_c = port_src_dir / 'game.c'
    game_c = src_dir / 'game.c'
    if not game_c.exists():
        tmp_128 = src_dir / 'game_128.c'
        rehearsal_descriptor.prepare(orig_game_c, tmp_128, sha256(orig_game_c))
        svc_solo_slice.prepare_descriptor(tmp_128, game_c, sha256(tmp_128), 6, odd_name, even_name)
        tmp_128.unlink()

    return game_c


# Native C Dispatch Hooks (ADR 0004) need to run a 68000 subroutine to completion from C.
# The recompiled code is flat (each routine returns to the dispatcher at its first JSR/RTS),
# so calling a routine's C function directly is wrong. This dispatcher loop, added to the
# runtime's exec.c, pushes a sentinel return address and runs until the subroutine returns
# to it at the same stack depth, taking interrupts and interpreting uncovered code as
# exec_run() does.
EXEC_CALL_68K = """/* kof2003: run a 68000 subroutine to completion for a Native C Dispatch Hook. */
void exec_call_68k(uint32_t addr) {
    uint32_t sp = CPU.a[7], saved_pc = CPU.pc;
    uint64_t guard = 0;
    ng_push32(KOF_HOOK_CALL_SENTINEL);
    CPU.pc = addr;
    while (!((CPU.pc & 0xFFFFFE) == KOF_HOOK_CALL_SENTINEL && CPU.a[7] == sp)) {
        if (++guard > 20000000u) {
            fprintf(stderr, "fatal: native hook call to $%06X did not return\\n", addr);
            abort();
        }
        int level = ng_irq_level();
        if (level > CPU.ipl || level == 7) take_irq(level);
        ng_func_t fn = s_interp_only ? NULL : lookup(CPU.pc);
        if (fn) {
            uint64_t i0 = ng_icount;
            fn();
            exec_native_instrs += ng_icount - i0;
            exec_native_blocks++;
        } else {
            to_musashi();
            ng_cycles += m68k_execute(1);
            exec_interp_instrs++;
            from_musashi();
        }
    }
    CPU.pc = saved_pc;
}

"""


def patch_exec_c(exec_path):
    """Patch exec.c with kof2003_hooks header, hook registration, and verify bypass."""
    text = Path(exec_path).read_text(encoding='utf-8')
    modified = False
    if '#include "kof2003_hooks.h"' not in text:
        text = '#include "kof2003_hooks.h"\n' + text
        modified = True
    target_init = 'm68k_init();'
    if target_init in text and 'kof2003_register_native_hooks' not in text:
        text = text.replace(target_init, 'kof2003_register_native_hooks(s_tab_fixed);\n    m68k_init();', 1)
        modified = True
    target_verified = 'static void run_verified(ng_func_t fn) {\n'
    if target_verified in text and 'kof2003_is_native_hook_pc' not in text:
        text = text.replace(
            target_verified,
            'static void run_verified(ng_func_t fn) {\n    if (kof2003_is_native_hook_pc(CPU.pc)) {\n        fn();\n        return;\n    }\n',
            1
        )
        modified = True
    target_run = 'void exec_run(int64_t until) {\n'
    if target_run in text and 'void exec_call_68k(' not in text:
        text = text.replace(target_run, EXEC_CALL_68K + target_run, 1)
        modified = True
    if modified:
        Path(exec_path).write_text(text, encoding='utf-8')


def build_candidate_runtime(runtime_fix_dir, out_runtime_dir):
    """Copy patched runtime with PVC byte writes, monitor hook, manual keys, and C hooks."""
    check_inside_private(runtime_fix_dir, out_runtime_dir)
    if not out_runtime_dir.exists():
        shutil.copytree(runtime_fix_dir, out_runtime_dir)
    exec_c = out_runtime_dir / 'src' / 'exec.c'
    if exec_c.exists():
        patch_exec_c(exec_c)
    return out_runtime_dir


def compile_candidate(cand_dir, entries_path, parallel=4):
    """Run CMake configure and build target kof2003_player."""
    check_inside_private(cand_dir)
    build_dir = cand_dir / 'build'
    build_dir.mkdir(parents=True, exist_ok=True)

    tc_dir = 'C:/Users/Admin/.local/share/retcomm/toolchains/cmake-clang-v1/latest/bin'
    clang = f'{tc_dir}/clang.exe'
    clangxx = f'{tc_dir}/clang++.exe'
    ninja = f'{tc_dir}/ninja.exe'
    cmake = f'{tc_dir}/cmake.exe'
    sdl2 = str(PRIVATE / 'work/SDL2-2.32.10/x86_64-w64-mingw32/lib/cmake/SDL2')

    env = os.environ.copy()
    env['PATH'] = f'{tc_dir};' + env.get('PATH', '')

    cmd_config = [
        cmake,
        '-S', str(ROOT / 'tools/kof2003'),
        '-B', str(build_dir),
        '-G', 'Ninja',
        '-DCMAKE_BUILD_TYPE=Release',
        f'-DCMAKE_C_COMPILER={clang}',
        f'-DCMAKE_CXX_COMPILER={clangxx}',
        f'-DCMAKE_MAKE_PROGRAM={ninja}',
        f'-DKOF2003_SOURCE={cand_dir / "port"}',
        f'-DNEOGEORECOMP_SOURCE={cand_dir / "runtime"}',
        f'-DKOF2003_ROMS={cand_dir / "roms"}',
        f'-DKOF2003_ENTRIES={entries_path}',
        f'-DSDL2_DIR={sdl2}',
        '-DKOF2003_REHEARSAL_MONITOR=ON',
    ]

    log_file = cand_dir / 'build.log'
    with open(log_file, 'w', encoding='utf-8') as log:
        res = subprocess.run(cmd_config, env=env, stdout=log, stderr=subprocess.STDOUT, text=True)
        if res.returncode != 0:
            raise RuntimeError(f'CMake configure failed with code {res.returncode}; see {log_file}')

        cmd_build = [
            cmake,
            '--build', str(build_dir),
            '--target', 'kof2003_player',
            '--parallel', str(parallel),
        ]
        res = subprocess.run(cmd_build, env=env, stdout=log, stderr=subprocess.STDOUT, text=True)
        if res.returncode != 0:
            raise RuntimeError(f'CMake build failed with code {res.returncode}; see {log_file}')

    exe = build_dir / 'KOF 2003.exe'
    if not exe.exists():
        raise FileNotFoundError(f'Expected executable not found: {exe}')
    return exe


def build_candidate(out_dir=None, control_dir=None, svc_prog=None, svc_c5=None, svc_c6=None,
                    svc_v1=None, port_src=None, runtime_src=None, entries_path=None, parallel=4,
                    template_id=TEMPLATE_ID, fighter='hugo', pipeline='automated'):
    """Main orchestration function to build the complete candidate."""
    if control_dir is None:
        control_dir = PRIVATE / 'work/mvs-control-v0.1.0/roms'
    if svc_prog is None:
        svc_prog = PRIVATE / 'work/decryption-mame/results/svc-program-mame/maincpu.bin'
    if svc_c5 is None:
        svc_c5 = PRIVATE / 'work/decryption-mame/results/svc-port/269-c5r.c5'
    if svc_c6 is None:
        svc_c6 = PRIVATE / 'work/decryption-mame/results/svc-port/269-c6r.c6'
    if svc_v1 is None:
        svc_v1 = PRIVATE / 'work/decryption-mame/results/svc-port/269-v1.v1'
    if port_src is None:
        port_src = PRIVATE / 'work/kof2003-port/src'
    if runtime_src is None:
        runtime_src = PRIVATE / 'work/first-import/diag-t17/runtime-fix'
    if entries_path is None:
        entries_path = PRIVATE / 'work/first-import/native-t13/entries.txt'

    if out_dir is None:
        out_dir = PRIVATE / 'work/definitive-pipeline' / f'cand-{fighter}'

    out_dir = Path(out_dir)
    check_inside_private(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f'[1/4] Building candidate ROMs ({fighter}, pipeline={pipeline}) into {out_dir / "roms"}...')
    build_candidate_roms(control_dir, out_dir / 'roms', out_dir / 'chain',
                         svc_prog, svc_c5, svc_c6, svc_v1=svc_v1, template_id=template_id,
                         fighter=fighter, pipeline=pipeline)

    odd_name = f'{fighter}-svc.c13'
    even_name = f'{fighter}-svc.c14'
    print(f'[2/4] Building 128 MiB port descriptor into {out_dir / "port"}...')
    build_candidate_port(port_src, out_dir / 'port', odd_name=odd_name, even_name=even_name)

    print(f'[3/4] Setting up runtime into {out_dir / "runtime"}...')
    build_candidate_runtime(runtime_src, out_dir / 'runtime')

    print(f'[4/4] Compiling native player in {out_dir / "build"}...')
    exe = compile_candidate(out_dir, entries_path, parallel=parallel)
    print(f'Candidate built successfully: {exe}')

    # Generate Jogar-Ensaio-{fighter}.ps1 inside the candidate directory
    ps1_path = out_dir / f'Jogar-Ensaio-{fighter}.ps1'
    fighter_title = fighter.capitalize()
    ps1_content = f'''# Abre o candidato do pipeline definitivo ({fighter_title} no ID $30)
# no player nativo build\\KOF 2003.exe, com janela. Fica em private/, nunca vai para o git.
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
foreach ($name in 'KOF_REHEARSAL_FORCE', 'KOF_REHEARSAL_POKE', 'KOF_REHEARSAL_DUMP', 'KOF_REHEARSAL_P2_TEAM',
                  'KOF_REHEARSAL_TRACE', 'KOF_REHEARSAL_LONE_ID', 'KOF_DBG_PCTRACE', 'KOF_T17', 'KOF_T17R') {{
    Remove-Item "Env:$name" -ErrorAction SilentlyContinue
}}
$env:KOF_REHEARSAL_MONITOR = '1'
$logDir = "$here\\logs"
if (-not (Test-Path $logDir)) {{ New-Item -ItemType Directory -Path $logDir | Out-Null }}
$log = "$logDir\\sessao-$(Get-Date -Format 'yyyyMMdd-HHmmss').log"
Write-Host "Abrindo o jogo ({fighter_title} gerado pelo pipeline definitivo no `$30). Registro da sessao: $log"
$game = Start-Process -FilePath "$here\\build\\KOF 2003.exe" -Wait -PassThru -RedirectStandardError $log `
    -ArgumentList @('--rom-path', "`"$here\\roms`"", '--bios', 'sp-s2.sp1')
Write-Host "Jogo encerrado (codigo $($game.ExitCode))."
'''
    ps1_path.write_text(ps1_content, encoding='utf-8')

    # Update root Jogar-Ensaio.cmd to point to this candidate launcher
    cmd_path = ROOT / 'Jogar-Ensaio.cmd'
    rel_ps1 = ps1_path.relative_to(ROOT)
    cmd_content = f'''@echo off
rem Atalho pessoal (ignorado pelo git): abre o candidato do Ensaio gerado pelo pipeline definitivo ({rel_ps1}).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0{rel_ps1}"
if errorlevel 1 pause
'''
    cmd_path.write_text(cmd_content, encoding='utf-8')
    print(f'Repointed Jogar-Ensaio.cmd -> {rel_ps1}')

    return exe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, nargs='?', default=None,
                        help='Output candidate directory (must be in private/, default: private/work/definitive-pipeline/cand-<fighter>)')
    parser.add_argument('--parallel', type=int, default=4, help='Parallel compile jobs')
    parser.add_argument('--template-id', type=lambda v: int(v, 0), default=TEMPLATE_ID,
                        help='original fighter whose code and data the import runs on (default Ash, 0x00)')
    parser.add_argument('--fighter', choices=['hugo', 'guile'], default='hugo',
                        help='Imported fighter candidate (default: hugo)')
    parser.add_argument('--pipeline', choices=['automated', 'manual'], default='automated',
                        help='Pipeline mode (default: automated)')
    args = parser.parse_args()

    try:
        exe = build_candidate(args.destination, parallel=args.parallel, template_id=args.template_id,
                              fighter=args.fighter, pipeline=args.pipeline)
        print(f'Done: {exe}')
    except Exception as e:
        print(f'Error building candidate: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
