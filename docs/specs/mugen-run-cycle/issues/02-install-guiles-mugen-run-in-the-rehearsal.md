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
