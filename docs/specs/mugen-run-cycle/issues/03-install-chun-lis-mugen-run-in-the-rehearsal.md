---
title: "Install Chun-Li's MUGEN run in the Rehearsal"
triage: ready-for-agent
status: open
touches: [rehearsal, program-rom, graphics-rom, import-tools]
---

# 03 Install Chun-Li's MUGEN run in the Rehearsal

[Parent specification](../spec.md)

## What to build

Holding forward with Chun-Li plays the six-pose RYO2005 run for `$023` at 6.2070 px/frame, one pose per 4 frames over KOF 2003's 24-frame loop. Her 15 visible indices map one to one, so both of her variants (C and D included) show the right colors.

## Blocked by

- [02 Install Guile's MUGEN run in the Rehearsal](02-install-guiles-mugen-run-in-the-rehearsal.md)

## Acceptance criteria

- [ ] Red first: a replay scenario for held forward on both sides fails on the SVC dash poses and passes on the installed run poses.
- [ ] Poses arrive upright, with pushboxes and hurtboxes consistent with the existing ground-movement measurements.
- [ ] Chun-Li's colors on the run match her Standing Idle for A, B, C and D; Guile and Dhalsim are unchanged.
- [ ] Regression battery green, two builds give 20 identical ROM hashes, the Rehearsal shortcut is repointed, and the owner confirms by playing.
- [ ] No game data or derived assets are committed outside `private/`.

## Português (Brasil)

Segurar frente com a Chun-Li toca a corrida de 6 poses do RYO2005 em `$023`, a 6,2070 px/quadro, uma pose a cada 4 quadros no ciclo de 24 quadros. Os 15 índices mapeiam 1 para 1, então as variantes C e D mostram as cores certas.
