---
title: "Install Guile's MUGEN run in the Rehearsal"
triage: ready-for-agent
status: open
touches: [rehearsal, program-rom, graphics-rom, import-tools]
---

# 02 Install Guile's MUGEN run in the Rehearsal

[Parent specification](../spec.md)

## What to build

Holding forward in the Rehearsal with Guile plays the chosen MUGEN run for `$023` at 6.2070 px/frame over KOF 2003's 24-frame loop, with the start and stop actions (`$44`, `$46`) kept. The colors follow the mapping the owner chose in ticket 01. Other fighters and Guile's other moves are unchanged.

## Blocked by

- [01 Fit Guile's MUGEN run into the SVC palette](01-fit-guiles-mugen-run-into-the-svc-palette.md)

## Acceptance criteria

- [ ] Red first: a replay scenario for held forward on both sides fails on the SVC dash poses and passes on the installed run poses, at the KOF speed.
- [ ] Poses arrive upright through the frame pipeline (ADR 0009), with pushboxes and hurtboxes consistent with the existing ground-movement measurements.
- [ ] Guile's A, B, C and D colors show no stray index on the run; Dhalsim and Chun-Li are unchanged.
- [ ] Regression battery green, two builds give 20 identical ROM hashes, the Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows, and the owner confirms by playing.
- [ ] No game data or derived assets are committed outside `private/`.

## Português (Brasil)

Segurar frente com o Guile no Ensaio toca a corrida do MUGEN escolhida em `$023`, a 6,2070 px/quadro no ciclo de 24 quadros do KOF 2003, mantendo início e parada (`$44`, `$46`). As cores seguem o mapeamento escolhido no ticket 01. Os outros lutadores e golpes ficam iguais.

## Comments

### 2026-12-06 — Red replay and indexed source measurements

The native replay against `private/work/basic-combat-normals/cand-normals` fails for Guile on both sides with 2 poses where the approved 24-frame loop requires 8. Guile passes the preceding ground-speed check at 6.2070 px/frame. Dhalsim and Chun-Li both pass the existing run checks on both sides. Replay command: `python -m match.trio_fault_replay <candidate> <private-output> --scenario run --scenario run-p2 --guile-mugen-run` from `tools/kof2003`. Logs: `private/work/mugen-run-guile/02-red/replay-59w8zawq/`.

The indexed source is Guile's MUGEN run in `private/work/mugen-svc-visual-review/review-data.json`. Pixel correspondence from 8 idle and 6 walk matches gives the following map from MUGEN indices 1 through 15 to SVC indices: 1, 2, 3, 4, 5, 10, 9, 11, 12, 13, 14, 15, 6, 7, 8. The owner-approved merges send 48 to SVC 6 and 221 to SVC 10. The same 14 matching silhouettes have equal horizontal origins and put the MUGEN image 1 px lower than the SVC image. The installed dash loop's two steps carry identical defensive boxes, which gives a measured reference for the eight new steps.

_PT-BR: O replay nativo do candidato anterior falha nos dois lados do Guile porque encontra 2 poses onde o ciclo aprovado pede 8. A velocidade medida passa a 6,2070 px/quadro. Dhalsim e Chun-Li passam nos dois lados. A comparação de 8 poses de repouso e 6 de caminhada confirmou a correspondência de índices, a mesma origem horizontal e a origem vertical do MUGEN 1 px abaixo da do SVC. Os dois passos do dash instalado usam as mesmas caixas defensivas._

**Offline graphics proof.** All 8 poses round-trip through 270 native tiles with the same transparency mask and remapped pixels. The resulting loop uses exactly indices 1–15 across the 4 installed variant palettes of the baseline. The contact sheet is `private/work/mugen-run-guile/02-palette-proof/guile-c-rom-palettes.png`. The proof uses the baseline palette tables and does not exercise a rebuilt match.

_Prova gráfica local: as 8 poses foram codificadas e decodificadas em 270 tiles nativos, preservando a transparência e todos os pixels remapeados. O ciclo usa os índices 1–15 e foi renderizado com as 4 paletas instaladas no candidato anterior. A validação em um novo candidato ainda está pendente._
