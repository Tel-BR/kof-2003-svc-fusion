---
title: "MUGEN run cycles for Guile and Chun-Li"
status: closed
triage: ready-for-agent
---

# MUGEN run cycles for Guile and Chun-Li / Ciclos de corrida do MUGEN para Guile e Chun-Li

## Problem Statement

KOF 2003 runs while forward is held (state `$023`). SVC has no run, so the [ground-movement resolution](../special-ops-basic-combat/issues/03-ground-movement-with-pushboxes-and-hurtboxes.md#resolution--resolução) and [Guile's run decision](../../wayfinder/guile-adelheid-slot/tickets/09-run-and-backstep.md#resolution) loop the SVC front-step dash a little faster. The owner prefers real run art for Guile and Chun-Li and has permission from the authors of both MUGEN releases to reuse it.

## Solution

Replace the SVC dash loop in `$023` with the MUGEN run for **Guile** (Thedge / SailorMaRs1030, KOF XI, 8 poses) and **Chun-Li** (RYO2005, ROTD, 6 poses). **Dhalsim keeps the SVC dash loop**: no candidate was found for him. The run keeps KOF 2003's speed of 6.2070 px/frame and its 24-frame loop. Source: [research 06](../../wayfinder/from-scratch-fighter/research/06-chun-li-guile-mugen-ikemen-assets.md).

## Implementation Decisions

- Owner decision, 2026-12-06: reopens the 2026-11-16 run decision for Guile and Chun-Li only. The "every imported fighter" scope of that decision no longer holds for the run; Dhalsim is the declared exception.
- Owner confirms permission to reuse both packages. Sources, sprites, palettes and builds stay under `private/`; only hashes, counts and indices are versioned.
- Guile's run uses 16 visible color indices and his full set uses 17, against the 15 an SVC palette holds. One index must be merged or mapped by hand. Chun-Li's 6 poses use a one-to-one remapping from the 15 MUGEN indices to their measured SVC indices.
- Frames arrive upright through the frame pipeline ([ADR 0009](../../adr/0009-imported-frames-arrive-upright.md)).
- A private prototype of Guile's run exists in `private/work/mugen-run-guile/` (8 poses, 3 ticks each, 6.2070 px/frame). The owner approved it on 2026-12-06.

## Out of Scope

- Dhalsim's run, the backstep `$024`, new palette profiles (separate specs).

## Further Notes

Both implementation tickets use the Rehearsal, so they queue behind the other Rehearsal tickets (`parallel-work.md`).

## Português (Brasil)

O KOF 2003 corre enquanto se segura frente (`$023`). O SVC não tem corrida, então hoje o dash do SVC se repete em loop, um pouco mais rápido. O dono prefere a arte de corrida real para Guile (8 poses) e Chun-Li (6 poses) e tem permissão dos autores dos dois pacotes de MUGEN. **O Dhalsim mantém o dash do SVC**, porque não há candidata. A corrida mantém a velocidade de 6,2070 px/quadro e o ciclo de 24 quadros do KOF 2003.

Decisão do dono em 06/12/2026: reabre a decisão de 16/11 só para Guile e Chun-Li. Pacotes, sprites, paletas e builds ficam em `private/`. A corrida do Guile usa 16 índices visíveis e o conjunto usa 17, contra 15 de uma paleta do SVC, então um índice precisa ser fundido ou mapeado à mão. As 6 poses da Chun-Li remapeiam os 15 índices do MUGEN para seus correspondentes medidos no SVC.
