---
title: "Side-by-side SVC comparison clips, integrated candidate and Rehearsal shortcut"
triage: ready-for-agent
status: closed
assignee: antigravity
touches: [rehearsal, import-tools]
---

# 03 Side-by-side SVC comparison clips, integrated candidate and Rehearsal shortcut

[Parent specification](../spec.md)

## What to build

Build the integrated Standing Idle Rehearsal candidate on top of the approved `cand-intro` baseline, combining the switch-return fix from ticket 01 and Guile's restored full Standing Idle cycle from ticket 02. Run the full automated verification suite against this candidate: two-cycle Standing Idle parity on both sides for all three fighters, unilateral and simultaneous normal switch return checks, and the approved selection and round-entrance regression replays.

Using the MVS probing and side-by-side clip workflow, generate and publish privately (under `private/`) three SVC vs. KOF 2003 comparison clips — one per fighter (Guile, Dhalsim, Chun-Li) — anchored after the SVC round countdown starts and at KOF 2003 combat release, with each fighter's entire Standing Idle cycle and loop restart clearly visible. Repoint `Jogar-Ensaio.cmd` to the verified integrated candidate (respecting parallel-work rules), verify it launches cleanly, and present the clips and test instructions for owner review.

_PT-BR: Montar o candidato integrado do Ensaio da etapa de Postura Parada a partir do `cand-intro` aprovado, reunindo a correção do retorno após troca do ticket 01 e o ciclo completo do Guile do ticket 02. Rodar a bateria automatizada completa nesse candidato: paridade de dois ciclos da Postura Parada nos dois lados para o trio, retorno após trocas normais unilaterais e simultâneas e regressões aprovadas de seleção e entrada de round._

_Usando o fluxo de sonda MVS e clipe comparativo, gerar e publicar em privado (em `private/`) os três clipes lado a lado SVC vs. KOF 2003 — um por lutador (Guile, Dhalsim, Chun-Li) — ancorados após o cronômetro do SVC começar a contar e na liberação do round do KOF 2003, mostrando o ciclo completo e o reinício. Reapontar o `Jogar-Ensaio.cmd` para o candidato integrado verificado (respeitando as regras de trabalho paralelo), confirmar que ele abre corretamente e entregar os clipes e instruções de conferência para revisão do dono._

## Blocked by

- [01 Return to Standing Idle after unilateral and simultaneous normal switches](01-return-to-standing-idle-after-switches.md)
- [02 Restore Guile full Standing Idle cycle and verify trio parity](02-restore-guile-idle-and-trio-parity.md)

## Acceptance criteria

- [x] One deterministic integrated Rehearsal candidate builds cleanly from the approved baseline with both the simultaneous-switch fix and Guile's 8-pose Standing Idle loop.
- [x] All automated Standing Idle parity tests, unilateral/simultaneous switch-return tests, and approved selection and round-entrance regressions pass on the integrated candidate.
- [x] Three private side-by-side SVC vs. KOF 2003 comparison clips (Guile, Dhalsim, Chun-Li) are generated under `private/` showing each full Standing Idle cycle and its restart, with post-countdown SVC anchors confirmed against telemetry.
- [x] `Jogar-Ensaio.cmd` is repointed to the verified integrated candidate (when no other active ticket holds `rehearsal`), confirmed to start, and the report tells the owner which candidate it opens and how to test it.
- [x] Owner reviews and approves the three side-by-side clips and integrated candidate.

_PT-BR:_

- _[x] Um candidato integrado determinístico do Ensaio é montado a partir da base aprovada reunindo a correção da troca simultânea e o ciclo de 8 poses do Guile._
- _[x] Todos os testes automatizados de paridade da Postura Parada, retorno após trocas unilaterais/simultâneas e regressões aprovadas de seleção e entrada de round passam no candidato integrado._
- _[x] Os três clipes comparativos privados lado a lado SVC vs. KOF 2003 (Guile, Dhalsim, Chun-Li) são gerados em `private/`, exibindo cada ciclo completo e seu reinício com âncoras pós-contagem do SVC confirmadas pela sonda._
- _[x] O `Jogar-Ensaio.cmd` é reapontado para o candidato integrado verificado (quando nenhum outro ticket ativo segurar `rehearsal`), com abertura conferida e instruções de teste no relatório._
- _[x] O dono revisa e aprova os três clipes lado a lado e o candidato integrado._

## Resolution / Resolução

### English

- **Integrated Route F candidate (`private/work/special-ops-trio/cand-idle-integrated/`):** Built deterministically from the approved Selection baseline via `prepare_trio_route_f.py` (preserving stock `271-v1c.v1`, `271-v2c.v2`, `271-m1c.m1`, stock `$016CC2` sound table, and Route F `route-f.bin`, while integrating ticket 01's stationary-action velocity zeroing and Guile's 8-step/40-tick Standing Idle cycle). Two independent builds produced identical SHA-256 hashes across all 20 ROM files (`prepare_trio_route_f.rom_hashes` added and pinned in `test_prepare_trio_route_f.py`), with `271-pd.bin` SHA-256 `def92aab0fd8463f8e663dee55fd98992fe92eb7d36258bcea90136c8551f82a` and `route-f.bin` SHA-256 `9076871beac3547a4274ead1db884e119908ec5eddd86dc765ab37f8d3f5ef6d`.
- **Full automated batteries on `cand-idle-integrated`:**
  - `python -m match.idle_native_replay`: 6/6 leaders passed two full cycles + restart on both sides (Guile 40 ticks from 4666 on P1/P2, Dhalsim 35 ticks from 4705 on P1/P2, Chun-Li 32 ticks from 4666 on P1/P2). Logs under `private/work/special-ops-idle-stance/integrated-idle-battery/`.
  - `python -m match.idle_proof`: 16/16 stretches (`p1-alone`, `p2-alone`, `simultaneous` P1 & P2) passed with 21-tick return to repeating Standing Idle, 0 turn ticks, facing opponent. Logs under `private/work/special-ops-idle-stance/integrated-switch-proof/`.
  - `python -m match.intro_proof --order-frame 4280`: Order Select leader registration, match HUD name plates and leader highlight, and `$0C0/$0370` round entrance -> neutral passed for `$30`, `$31`, `$32`. Proof under `private/work/special-ops-trio/cand-idle-integrated/proof-intro-native/`.
  - `test_route_f_trio_runtime.py`: 3/3 passed (`guile`, `dhalsim-mirror`, `chun-li`), verifying one Route F intro voice per active side and bit-exact stock YM2610 audio.
- **Side-by-side comparison clips (`tools/kof2003/match/idle_clips.py`, `tests/test_idle_clips.py`):** Generated under `private/work/special-ops-idle-stance/clips/` as paired lossless 24-bit animated `.webp` (`15 fps`) and self-contained interactive `.html` viewers (2× side-by-side + pose segment timeline with restart marker + 3× Foot-Origin Light Table at `(80, 204)`), with SVC post-countdown anchors confirmed against telemetry and step-for-step alignment against KOF 2003 combat release:
  - Guile: `postura-parada-guile.html` / `.webp` — SVC `q.2747` (clock started `2710`) ↔ KOF `q.4666` (40 ticks, 8 poses `[5]*8`, 48 frames)
  - Dhalsim: `postura-parada-dhalsim.html` / `.webp` — SVC `q.2824` (clock started `2802`) ↔ KOF `q.4705` (35 ticks, 14 poses `[4] + [3]*5 + [2]*8`, 48 frames)
  - Chun-Li: `postura-parada-chunli.html` / `.webp` — SVC `q.2737` (clock started `2724`) ↔ KOF `q.4666` (32 ticks, 8 poses `[4]*8`, 48 frames)
- **Rehearsal shortcut & owner approval:** `Jogar-Ensaio.cmd` repointed to `private/work/special-ops-trio/cand-idle-integrated/Jogar-Ensaio.ps1` and verified with `-Smoke` (exit 0). On 2026-12-02 the owner inspected the 3× Foot-Origin Light Table for all three fighters and approved the clips and integrated candidate.

### Português (Brasil)

- **Candidato integrado com Rota F (`private/work/special-ops-trio/cand-idle-integrated/`):** Montado de forma determinística a partir da Seleção aprovada via `prepare_trio_route_f.py` (preservando `271-v1c.v1`, `271-v2c.v2`, `271-m1c.m1`, tabela de som `$016CC2` original e `route-f.bin` da Rota F, reunindo a correção de troca simultânea da 01 e o ciclo de 8 passos / 40 ticks do Guile). Duas montagens produziram hashes SHA-256 idênticos nos 20 arquivos de `roms/` (`prepare_trio_route_f.rom_hashes` testado em `test_prepare_trio_route_f.py`).
- **Baterias automatizadas completas no `cand-idle-integrated`:** `idle_native_replay` (6/6 líderes nos dois lados), `idle_proof` (16/16 trechos de trocas unilaterais e simultâneas, retorno em 21 ticks e 0 ticks de virada), `intro_proof --order-frame 4280` (Order Select, HUD e intros do trio) e `test_route_f_trio_runtime.py` (3/3 regressões de voz Rota F e áudio YM2610 original) — todas verdes.
- **Clipes comparativos lado a lado (`tools/kof2003/match/idle_clips.py`):** Gerados em `private/work/special-ops-idle-stance/clips/` no formato pareado `.webp` sem perdas (`15 fps`) + `.html` interativo (Lado a lado 2× + Fita de Segmentos com marca de reinício + Mesa de Luz 3× nos pés em `(80, 204)`), com âncoras pós-contagem do SVC confirmadas pela sonda e alinhamento passo a passo com a liberação do round no KOF 2003:
  - Guile: `postura-parada-guile.html` / `.webp` — SVC `q.2747` ↔ KOF `q.4666` (40 ticks, 8 poses, 48 quadros)
  - Dhalsim: `postura-parada-dhalsim.html` / `.webp` — SVC `q.2824` ↔ KOF `q.4705` (35 ticks, 14 poses, 48 quadros)
  - Chun-Li: `postura-parada-chunli.html` / `.webp` — SVC `q.2737` ↔ KOF `q.4666` (32 ticks, 8 poses, 48 quadros)
- **Atalho do Ensaio e aprovação do dono:** `Jogar-Ensaio.cmd` reapontado para `private/work/special-ops-trio/cand-idle-integrated/Jogar-Ensaio.ps1` e confirmado com `-Smoke` (saída 0). Em 02/12/2026 o dono abriu a Mesa de Luz dos três personagens e aprovou os clipes e o candidato integrado.
