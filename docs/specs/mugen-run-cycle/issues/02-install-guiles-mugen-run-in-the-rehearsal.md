---
title: "Install Guile's MUGEN run in the Rehearsal"
triage: ready-for-agent
status: closed
touches: [rehearsal, program-rom, graphics-rom, import-tools]
---

# 02 Install Guile's MUGEN run in the Rehearsal

[Parent specification](../spec.md)

## What to build

Holding forward in the Rehearsal with Guile plays the chosen MUGEN run for `$023` at 6.2070 px/frame over KOF 2003's 24-frame loop, with the start and stop actions (`$44`, `$46`) kept. The colors follow the mapping the owner chose in ticket 01. Other fighters and Guile's other moves are unchanged.

## Blocked by

- [01 Fit Guile's MUGEN run into the SVC palette](01-fit-guiles-mugen-run-into-the-svc-palette.md)

## Acceptance criteria

- [x] Red first: a replay scenario for held forward on both sides fails on the SVC dash poses and passes on the installed run poses, at the KOF speed.
- [x] Poses arrive upright through the frame pipeline (ADR 0009), with pushboxes and hurtboxes consistent with the existing ground-movement measurements.
- [x] Guile's A, B, C and D colors show no stray index on the run; Dhalsim and Chun-Li are unchanged.
- [x] Regression battery green, two builds give 20 identical ROM hashes, the Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows, and the owner confirms by playing.
- [x] No game data or derived assets are committed outside `private/`.

## Português (Brasil)

Segurar frente com o Guile no Ensaio toca a corrida do MUGEN escolhida em `$023`, a 6,2070 px/quadro no ciclo de 24 quadros do KOF 2003, mantendo início e parada (`$44`, `$46`). As cores seguem o mapeamento escolhido no ticket 01. Os outros lutadores e golpes ficam iguais.

## Resolution / Resolução

The owner approved Guile's run in the combined `cand-run` Rehearsal on 2026-12-06. The preceding machine evidence, including the restored stock run sound, is recorded in Comments.

_O dono aprovou a corrida do Guile em 06/12/2026 no Ensaio integrado `cand-run`. As provas de máquina, inclusive a restauração do som da corrida, estão em Comments._

## Comments

### 2026-12-06 — Red replay and indexed source measurements

The native replay against `private/work/basic-combat-normals/cand-normals` fails for Guile on both sides with 2 poses where the approved 24-frame loop requires 8. Guile passes the preceding ground-speed check at 6.2070 px/frame. Dhalsim and Chun-Li both pass the existing run checks on both sides. Replay command: `python -m match.trio_fault_replay <candidate> <private-output> --scenario run --scenario run-p2 --guile-mugen-run` from `tools/kof2003`. Logs: `private/work/mugen-run-guile/02-red/replay-59w8zawq/`.

The indexed source is Guile's MUGEN run in `private/work/mugen-svc-visual-review/review-data.json`. Pixel correspondence from 8 idle and 6 walk matches gives the following map from MUGEN indices 1 through 15 to SVC indices: 1, 2, 3, 4, 5, 10, 9, 11, 12, 13, 14, 15, 6, 7, 8. The owner-approved merges send 48 to SVC 6 and 221 to SVC 10. The same 14 matching silhouettes have equal horizontal origins and put the MUGEN image 1 px lower than the SVC image. The installed dash loop's two steps carry identical defensive boxes, which gives a measured reference for the eight new steps.

_PT-BR: O replay nativo do candidato anterior falha nos dois lados do Guile porque encontra 2 poses onde o ciclo aprovado pede 8. A velocidade medida passa a 6,2070 px/quadro. Dhalsim e Chun-Li passam nos dois lados. A comparação de 8 poses de repouso e 6 de caminhada confirmou a correspondência de índices, a mesma origem horizontal e a origem vertical do MUGEN 1 px abaixo da do SVC. Os dois passos do dash instalado usam as mesmas caixas defensivas._

**Offline graphics proof.** All 8 poses round-trip through 270 native tiles with the same transparency mask and remapped pixels. The resulting loop uses exactly indices 1–15 across the 4 installed variant palettes of the baseline. The contact sheet is `private/work/mugen-run-guile/02-palette-proof/guile-c-rom-palettes.png`. The proof uses the baseline palette tables and does not exercise a rebuilt match.

_Prova gráfica local: as 8 poses foram codificadas e decodificadas em 270 tiles nativos, preservando a transparência e todos os pixels remapeados. O ciclo usa os índices 1–15 e foi renderizado com as 4 paletas instaladas no candidato anterior. A validação em um novo candidato ainda está pendente._

### 2026-12-06 — Resumed by qwen; preserved module green; owner picks the cand-colors base

The previous session (claude) ended mid-ticket. Resumed from `b752340` in the repaired local worktree `private/worktrees/mugen-run-cycle-02` (its `.git` pointed at the closed remote session; both `gitdir` pointers were repointed locally, no file content changed). Preserved uncommitted work: `tools/kof2003/import_slot/mugen_run.py` (index fit, mirrored even-grid poses, native tiles/chips, format-1 records, layers, the 8×3-tick `$045` script reusing the dash boxes, frame-directory extension) and `tests/test_mugen_run.py`.

**Fix.** `test_the_script_holds_each_pose_three_ticks_and_keeps_the_dash_motion_and_boxes` used a 4-byte synthetic box; the SVC step format carries 6-byte boxes (`svc_solo_slice.decode_step`, `pushbox_fixture`, `translate_collision_box`). Corrected the fixture to 6 bytes; `run_script` itself was already right. `test_mugen_run.py`: 11/11 pass.

**Owner decision, 2026-12-06:** build the run on `cand-colors` so the Rehearsal keeps the Guile C/D palettes the owner confirmed in Color Edit 01 (criterion 5 of that ticket met by the owner's in-game check). The Color Edit commits on `codex/special-ops-pre-fight-intro` touch no file this branch touches, so they merge cleanly into `codex/impl-mugen-run-cycle-02`. The palette proof must be re-checked against the saved C/D colors.

**Remaining.** Wire `mugen_run` into the trio build (Added Space tiles + frame directory + `$023`/`$045` script), two builds → 20 identical ROM hashes, replay red→green on both sides at 6.2070 px/frame, regression battery, A/B/C/D stray-index check with Dhalsim/Chun-Li unchanged, repoint `Jogar-Ensaio.cmd` per `parallel-work.md` step 5, owner plays.

_PT-BR: A sessão anterior (claude) caiu no meio do ticket. Retomado de `b752340` no worktree local reparado `private/worktrees/mugen-run-cycle-02` (o `.git` apontava para a sessão remota encerrada; os dois ponteiros `gitdir` foram reapontados localmente, sem alterar conteúdo). Trabalho preservado: `mugen_run.py` e `tests/test_mugen_run.py`. **Correção:** o teste do script usava um box sintético de 4 bytes; o formato SVC usa 6 bytes. Corrigido o fixture; `run_script` já estava certo. 11/11 testes passam. **Decisão do dono em 06/12/2026:** montar a corrida sobre o `cand-colors` para manter as cores C/D do Guile que ele confirmou no Color Edit 01. Os commits do Color Edit não tocam arquivos desta branch, então mesclam limpo. A prova de paleta será reconfirida com as cores C/D salvas. **Falta:** ligar o `mugen_run` na montagem do trio, 2 builds com 20 hashes iguais, replay vermelho→verde nos dois lados, bateria, conferência de índice stray em A/B/C/D com Dhalsim/Chun-Li iguais, reapontar o atalho e o dono jogar._

### 2026-12-06 — Run wired into the trio build (qwen)

Merged `codex/special-ops-pre-fight-intro` (Color Edit) into the branch cleanly (`9648df8`). The install now lives in the build: `round_fighter.prepare_round` appends the 270 MUGEN tiles right after Guile's donor tiles in the Added Space (dest `0x85149`), extends the frame directory with 8 records at frame 474 (slot 0, palette byte `$10`), and `round_tables` rebuilds `$045` with `mugen_run.run_script` (8 steps × 3 ticks, dash boxes and velocity kept). Guile's declaration gains a second identity graphics range; `dhalsim_round` shifts its destination by the tile count (`extra_tiles`) so nothing overlaps; Chun-Li is untouched. `guile_round.prepare` loads the run from `private/work/mugen-svc-visual-review/review-data.json` and returns the tile count.

Added Space layout (probe): Guile `0x82b6f..0x85148`, MUGEN `0x85149..0x85256`, Dhalsim shifted to `0x85257..0x874c4`, Chun-Li `0x8f597..0x92b6e` unchanged. `test_mugen_run.py` 12/12 (incl. `first_free_frame`); `test_saved_palettes.py` 24/24 — the trio builds deterministically with the run and the saved C/D palettes still differ only by the palette bytes.

**Remaining.** Full import_slot suite, the Windows candidate build (two builds → 20 hashes), replay red→green on both sides, regression battery, A/B/C/D stray-index check, repoint `Jogar-Ensaio.cmd`, owner plays.

_PT-BR: Merge limpo do Color Edit (`9648df8`). A instalação entrou na montagem: `prepare_round` acrescenta os 270 tiles MUGEN logo após os do Guile no Added Space (`0x85149`), estende o diretório de frames com 8 registros no frame 474 (slot 0, byte `$10`), e `round_tables` refaz o `$045` com `run_script` (8 passos × 3 ticks, boxes e velocidade do dash mantidos). A declaração do Guile ganha um segundo intervalo de tiles; Dhalsim desloca o destino pela contagem (`extra_tiles`); Chun-Li intacta. Layout: Guile `0x82b6f..0x85148`, MUGEN `0x85149..0x85256`, Dhalsim `0x85257..0x874c4`, Chun-Li `0x8f597..0x92b6e`. Testes 12/12 e 24/24. **Falta:** suíte ampla, build Windows (2 builds → 20 hashes), replay vermelho→verde, bateria, conferência A/B/C/D, reapontar o atalho, dono jogar._

### 2026-12-06 — Candidate built and the run replay is green (qwen)

`private/work/mugen-run-guile/build_run_cand.py` (run from the worktree so the MUGEN-aware prepare is used) built `cand-run`: two builds give **20/20 identical ROM hashes** (`271-pd.bin` SHA-256 `f44aaeb8822826ae0fad94e496ba66dd7498a4f7bffa59b404915b21a2adde39`), native player built with clang. `installed_palettes` reports every Standing Idle on slot 0 and A/B baseline, C/D saved for Guile and Dhalsim, Chun-Li baseline; its stray-byte FAIL is expected (the run install adds frames/steps/tiles, which a Color Edit-only baseline check flags) — pose correctness is proven by the replay, not that byte count.

**Red→green.** `python -m match.trio_fault_replay cand-run 02-green --scenario run --scenario run-p2 --guile-mugen-run` (from `tools/kof2003`): Guile run and run-p2 **PASS** at ±6.2070 px/frame for 29 frames (8 poses × 3 ticks + restart, upright, no flip/cull); Dhalsim (12 frames) and Chun-Li (15 frames) run checks PASS unchanged on both sides. Logs: `private/work/mugen-run-guile/02-green/replay-ipoqru8k/`. The `b752340` red (2 poses) is now green (8 poses).

**Remaining.** Full regression battery (all replays, idle/intro proofs, Route F, Selection/Order RGB), repoint `Jogar-Ensaio.cmd` per step 5, owner plays.

_PT-BR: `build_run_cand.py` montou o `cand-run`: 2 builds com **20/20 hashes iguais** (`271-pd.bin` `f44aaeb8…`), player nativo com clang. `installed_palettes`: Standing Idle no slot 0 nos três, A/B baseline e C/D salvas (Guile/Dhalsim), Chun-Li baseline; o FAIL de bytes fora da paleta é esperado (a instalação acrescenta frames/steps/tiles). **Vermelho→verde:** replay `--guile-mugen-run` — Guile run/run-p2 **PASS** a ±6,2070 px/quadro por 29 quadros (8 poses × 3 ticks + restart, upright); Dhalsim (12) e Chun-Li (15) PASS inalterados. Logs em `02-green/replay-ipoqru8k/`. **Falta:** bateria completa, reapontar o atalho, dono jogar._

### 2026-12-06 — Regression battery green and Rehearsal repointed (qwen)

Full battery against `cand-run`, all from the worktree's `tools/kof2003`:

- `trio_fault_replay --guile-mugen-run` (every scenario, all three fighters): **all PASS** — walk, run, backstep, push/pushed/push-both, crouch, jumps/hops/hyper hops, normals, hit, KO. Guile run = 8 MUGEN poses (29 frames); Dhalsim (12) and Chun-Li (15) unchanged. Logs `02-battery/replay-f3743eek/`.
- `idle_native_replay` + `idle_proof`: idle periods Guile 20 / Dhalsim 35 / Chun-Li 32, round-intro cycles verified.
- `intro_proof --order-frame 4280`: intro frame 4540, HUD frames, Order Select 4280 (visual inspection pending owner).
- Route F `test_route_f_trio_runtime` + `test_route_f_normals_runtime`: **12 passed**.
- `test_recovered_rehearsal` (Selection grid + Order Select RGB vs approved Selection): **1 passed, 0 px**.
- Intro captures RGB `cand-run` vs `cand-colors` (`compare_intro.py`): match-hud-plates, order-select-leader, round-intro-poses **0 px**.

`Jogar-Ensaio.cmd` repointed to `private/work/mugen-run-guile/Jogar-Ensaio.ps1` (`cand-run`); `-Smoke` exits 0 and names `cand-run`. `--agora` shows only this ticket's own claim holding `rehearsal` (step 5 allows). The previous Color Edit launcher stays at `private/work/crop-adjuster-color-edit-01/Jogar-Ensaio.ps1`.

**Note on two non-blocking checks.** `installed_palettes` stray-byte FAIL is expected (the run adds frames/steps/tiles; its palette-slot lines all match). Three import_slot path-boundary tests (`test_build_candidate`, `test_prepare_route_f`) fail only inside a worktree under `private/` (the worktree root resolves inside `private`, so an "outside" path is not outside); they pass in the main checkout with identical code. Neither is a regression from this ticket.

**Remaining.** Owner plays `cand-run` (hold forward with Guile) to confirm criterion 4; then close.

_PT-BR: Bateria completa contra o `cand-run`, tudo verde: replay completo (todos os cenários, três lutadores) PASS; idle/intro proofs ok; Route F 12 passed; RGB da Seleção/Order 0 px; RGB do intro vs cand-colors 0 px. `Jogar-Ensaio.cmd` reapontado para `cand-run` (`-Smoke` sai 0). O stray-byte do `installed_palettes` é esperado (a instalação acrescenta frames/steps/tiles; os slots de paleta batem). Três testes de fronteira de caminho falham só dentro de worktree sob `private/` (passam no main com código idêntico) — não são regressões. **Falta:** o dono jogar o `cand-run` (segurar frente com o Guile) para confirmar o critério 4 e fechar._

### 2026-12-06 — Two-axis review; criteria 1/2/3/5 ticked (qwen)

Code review of `030ec6f` (since the Color Edit merge `9648df8`): **Standards** — no hard violations; ADR 0009 upheld (run frames carry no flip bits), comments only for non-obvious constraints, game data stays private. Two judgement calls noted (run_script vs preserve_stock_run_cadence share a loop-extension shape but differ in purpose; the `mugen_run` parameter shadows the module aliased `mugen`). **Spec** — faithful: `$045` rebuilt as 8×3 ticks with the dash velocity/boxes, `$044`/`$046` untouched, INDEX_FIT matches ticket 01, only the run-loop branch changes so Dhalsim/Chun-Li behavior is unchanged (replay + RGB confirm). One observation: Dhalsim's `tile_shift` relocates its tiles (ROM bytes move, art/behavior identical).

Criteria 1, 2, 3 and 5 ticked on machine evidence (red→green replay, upright + boxes, indices 1–15 + palette tables + Dhalsim/Chun-Li replays, code-only commits). Criterion 4 stays open for the owner's playtest of `cand-run`.

_PT-BR: Revisão de dois eixos do `030ec6f`: Standards sem violações rígidas (ADR 0009 ok, dados do jogo em private/); Spec fiel (8×3 ticks, velocidade/boxes do dash, início/parada intocados, INDEX_FIT do ticket 01, só o run loop muda). Critérios 1/2/3/5 marcados por evidência de máquina; o 4 fica para o dono jogar o `cand-run`._

### 2026-12-06 — Owner playtest found the run silent; stock run sound restored (qwen)

The owner played `cand-run`: poses/speed/colors right, but Guile's run was **silent**. Cause: `mugen_run.run_script` builds the loop with `sound=None`, and the first install replaced `preserve_stock_run_cadence` instead of composing with it. Fix: `round_tables` now applies `preserve_stock_run_cadence` to the MUGEN script too, so the stock run sound cadence stays. The pose cycle (24 ticks) repeats over `lcm(24, 32) = 96` ticks with the stock run sound `$C080` every 32 ticks — the same mechanism the original dash used.

Machine proof (`probe_sound.py` on the rebuilt `cand-run`, `271-pd.bin` SHA-256 `8507d1b5…`): Guile `$045` = 34 steps / 96 ticks, sound `$C080` at ticks 0/32/64; Chun-Li likewise; Dhalsim unchanged (2 steps / 32 ticks). Full replay battery green again (Guile run 29 frames, 8 poses). Criterion 4 still awaits the owner re-playing to hear the sound.

_PT-BR: O dono jogou o `cand-run`: poses/velocidade/cores certas, mas a corrida do Guile estava **silenciosa**. Causa: `run_script` monta o loop com `sound=None` e a primeira instalação substituía o `preserve_stock_run_cadence` em vez de compor com ele. Correção: `round_tables` agora aplica o `preserve_stock_run_cadence` também ao script MUGEN, mantendo o som de corrida do KOF. O ciclo de poses (24 ticks) se repete em `lcm(24,32)=96` ticks com o som `$C080` a cada 32 — o mesmo mecanismo do dash original. Prova de máquina: Guile `$045` com som `$C080` nos ticks 0/32/64; Chun-Li idem; Dhalsim igual. Bateria verde de novo. O critério 4 aguarda o dono jogar de novo para ouvir o som._
