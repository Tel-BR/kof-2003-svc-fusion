---
title: "Install Chun-Li's MUGEN run in the Rehearsal"
triage: ready-for-human
status: closed
touches: [rehearsal, program-rom, graphics-rom, import-tools]
---

# 03 Install Chun-Li's MUGEN run in the Rehearsal

[Parent specification](../spec.md)

## What to build

Holding forward with Chun-Li plays the six-pose RYO2005 run for `$023` at 6.2070 px/frame, one pose per 4 frames over KOF 2003's 24-frame loop. Remap her 15 visible indices to the matching SVC indices so all four variants show the same colours as Standing Idle.

## Blocked by

- [02 Install Guile's MUGEN run in the Rehearsal](02-install-guiles-mugen-run-in-the-rehearsal.md)

## Acceptance criteria

- [x] Red first: a replay scenario for held forward on both sides fails on the SVC dash poses and passes on the installed run poses.
- [x] Poses arrive upright, with pushboxes and hurtboxes consistent with the existing ground-movement measurements.
- [x] Chun-Li's colors on the run match her Standing Idle for A, B, C and D; Guile and Dhalsim are unchanged.
- [x] Regression battery green, two builds give 20 identical ROM hashes, the Rehearsal shortcut is repointed, and the owner confirms by playing.
- [x] No game data or derived assets are committed outside `private/`.

## Português (Brasil)

Segurar frente com a Chun-Li toca a corrida de 6 poses do RYO2005 em `$023`, a 6,2070 px/quadro, uma pose a cada 4 quadros no ciclo de 24 quadros. Os 15 índices são remapeados para seus correspondentes no SVC, de modo que A, B, C e D usem as mesmas cores do repouso.

## Resolution / Resolução

The owner approved `cand-run-palette-fix` by playing on 2026-12-06. The owner had reported wrong colours only in Chun-Li's run in `cand-run` and approved Guile. The run copied the MUGEN index numbers into the tiles. Matching silhouettes in Standing Idle and walk established this one-to-one ordering in SVC for MUGEN indices 1–15: 14, 13, 12, 9, 8, 7, 11, 10, 15, 6, 5, 4, 3, 2, 1. Index 0 stays transparent. The fix changes the six run poses' tile pixels.

_O dono jogou e aprovou a correção em `cand-run-palette-fix` em 06/12/2026. Em `cand-run`, havia identificado cores incorretas só na corrida da Chun-Li e aprovou o Guile. A corrida copiava a numeração dos índices do MUGEN para os tiles. A comparação das silhuetas em repouso e caminhada estabeleceu a correspondência de cada índice com o SVC. O índice 0 continua transparente. A correção altera os pixels dos tiles das seis poses da corrida._

## Comments

### 2026-12-06 — Reproduction and verification

- From the repository root, `python private/work/mugen-run-guile/check_chunli_run_colors.py [candidate]` decodes the actual run tiles and compares their indices with a reference from matching idle and walk poses. In `cand-run`, 15,788 pixels across six poses use the wrong index. The same check on `cand-run-palette-fix` returns 0.
- Native captures matched the installed palette on the visible sprite above the HUD across all six poses for A/B/C/D in P1 and P2. Evidence is under `private/work/mugen-run-guile/palette-fix-runtime-abcd/`. The preceding candidate fails the same comparison.
- Two builds of `cand-run-palette-fix` yield 20 matching SHA-256 values. Against the published `cand-run`, the two graphics chips differ only in 130 tiles of the six run records. Program ROM SHA-256 remains `8507d1b5e2b9c7ff18711d712364edb5dd9082d3a5b6d007adcf5e59c4af9719`. The rebuild uses the C/D palettes extracted from the published candidate because the editor has since saved additional Chun-Li edits. The editor's store remains available for future builds.
- The red and green run replays inherited from the previous session are under `private/work/mugen-run-guile/03-red/` and `03-green/`. The run frame words stay upright, with the measured ground boxes and original sound cadence. The updated declaration test checks both the original donor tiles and the appended run tiles. The round-table test covers both the original and MUGEN sound cadence.
- Regression evidence on the published candidate: 279/279 native scenarios with both MUGEN checks enabled, 6/6 native idle sequences, 16/16 idle proof cases and three native intros. The intro, HUD and Order Select images match the previous candidate pixel for pixel. The isolated importer and path-validation suite passes 58 tests in a source copy outside `private/`.
- `Jogar-Ensaio.cmd` opens `private/work/mugen-run-guile/cand-run-palette-fix`. `-Smoke` exited 0.

_PT-BR: A verificação do candidato anterior detectou 15.788 pixels em índices incorretos. O novo candidato tem zero. O player confirmou as seis poses das quatro cores nos dois lados, comparando a área acima do HUD. Duas montagens produziram 20 hashes iguais. Só mudaram 130 tiles da corrida da Chun-Li. O build usa as paletas do Ensaio que o dono jogou._

### 2026-12-06 — Owner approval and legacy proof

The owner opened the corrected candidate and approved the palette. The Route F runtime suite passed all 12 tests and the focused importer and replay suite passed all 139 tests. The legacy intro/idle builder now explicitly keeps the SVC dash for both fighters. Its original layout cannot accommodate Guile's appended tiles, which caused the legacy idle proof to fail at the Dhalsim allocation. The same proof passes after keeping the original layout, and a fresh Route F build still matches all 20 ROM hashes of the owner-approved candidate.

The broad run in the nested worktree exposed path assumptions in the tests. The boundary checks passed outside `private/`, and the clip comparison passed in the main checkout. The editor GUI test could not be exercised in the broad run because Tcl/Tk did not load reliably in the test environment.

_PT-BR: O dono abriu o candidato e aprovou a paleta. A suíte da Rota F passou 12 testes, e os testes focados de importação e replay passaram 139. O montador legado de intro e repouso volta a usar o dash do SVC para preservar sua disposição original de tiles. A prova voltou a passar e a montagem da Rota F continua com os 20 hashes do candidato aprovado. Os testes de fronteira passaram fora de `private/` e o teste de clipes passou no checkout principal. O teste da GUI do editor ficou sem confirmação porque o Tcl/Tk falhou no ambiente._
