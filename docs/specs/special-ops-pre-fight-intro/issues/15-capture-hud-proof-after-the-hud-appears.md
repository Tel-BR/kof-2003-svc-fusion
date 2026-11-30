---
title: "Capture the HUD proof after the HUD appears"
triage: ready-for-agent
status: open
touches: [rehearsal]
---

# 15 Capture the HUD proof after the HUD appears

[Parent specification](../spec.md) · [Proof runner ticket](08-visual-proof-candidate-and-rehearsal.md) · [Stage playbook](../../../playbooks/pre-fight-intro.md#5-owner-proof--prova-do-dono)

## What to build

The proof command [`intro_proof.py`](../../../../tools/kof2003/match/intro_proof.py) published `match-hud-plates.png` for `cand-intro`. Its three panels show the release frame with no life bars, name plates or leader highlight. The owner confirmed on 2026-11-30 that the plates appear when playing the same candidate through `Jogar-Ensaio.cmd`. In `cand-recovered`, the frame 4705 capture after `GO` shows the HUD. Have the runner choose a frame where the HUD is drawn, and fail when no plate is present in the published panel.

Commit `b90533e` also removed the runner's requirement that the leader's combat flag (bit 3 of `+$15D`) is set. No runtime observation of that flag for an imported leader is recorded. Restore the check, or record from a probe why it does not hold at the sampled frame.

_PT-BR: O `match-hud-plates.png` publicado para o `cand-intro` mostra o quadro da liberação sem barras, placas ou destaque de líder. O dono confirmou em 30/11/2026 que as placas aparecem ao jogar o mesmo candidato. No `cand-recovered`, a captura do quadro 4705, depois do `GO`, mostra o placar. O executor deve escolher um quadro com o placar desenhado e falhar quando o painel publicado não tiver placa. O commit `b90533e` também retirou a exigência do bit 3 de `+$15D` do líder. Não há observação em execução dessa flag para um líder importado. Restaure a verificação ou registre pela sonda por que ela não vale no quadro amostrado._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [ ] A red/green command test rejects a HUD panel without plates and accepts one with them.
- [ ] The published `match-hud-plates.png` for the current Rehearsal candidate shows each leader's plate and life-bar highlight on inspection.
- [ ] The leader combat flag is checked again in the probe data, or a probe record explains its absence.
- [ ] The candidate's ROMs and player are unchanged, and the shortcut still passes `-Smoke`.

_PT-BR:_

- _[ ] Um teste red/green do comando recusa um painel sem placas e aceita um painel com elas._
- _[ ] O `match-hud-plates.png` publicado para o candidato atual mostra, na inspeção, a placa e o destaque de cada líder._
- _[ ] A flag de líder volta a ser conferida nos dados da sonda, ou um registro da sonda explica sua ausência._
- _[ ] As ROMs e o player do candidato ficam inalterados, e o atalho continua passando no `-Smoke`._
