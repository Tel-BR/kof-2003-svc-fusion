---
title: "Capture the HUD proof after the HUD appears"
triage: ready-for-agent
status: closed
assignee: antigravity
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

- [x] A red/green command test rejects a HUD panel without plates and accepts one with them.
- [x] The published `match-hud-plates.png` for the current Rehearsal candidate shows each leader's plate and life-bar highlight on inspection.
- [x] The leader combat flag is checked again in the probe data, or a probe record explains its absence.
- [x] The candidate's ROMs and player are unchanged, and the shortcut still passes `-Smoke`.

_PT-BR:_

- _[x] Um teste red/green do comando recusa um painel sem placas e aceita um painel com elas._
- _[x] O `match-hud-plates.png` publicado para o candidato atual mostra, na inspeção, a placa e o destaque de cada líder._
- _[x] A flag de líder volta a ser conferida nos dados da sonda, ou um registro da sonda explica sua ausência._
- _[x] As ROMs e o player do candidato ficam inalterados, e o atalho continua passando no `-Smoke`._

## Resolution / Resolução

Completed all acceptance criteria for capturing verified HUD proof after fix-layer HUD rendering, validating plates and highlights, and establishing the probe record for the `+$15D` leader combat flag:

1. **HUD frame selection & plate verification in `intro_proof.py`:**
   - **Root cause:** In stock KOF 2003, at the immediate frame of combat release (`last + 1`), the engine transitions object states, but the Neo-Geo fix-layer HUD (life bars, name plates, and leader indicator) is only rendered on the following frames (`last + 2` onwards). Sampling `last + 1` produced panels showing background graphics without life bars or name plates.
   - **Fix:** In `match_frames`, updated HUD frame selection to sample a neutral frame after release where the HUD has appeared (`hud_shot = neutral_frames[min(4, len(neutral_frames) - 1)]`). Added `verify_hud_plate(image, fighter)` to validate both the white leader life-bar highlight tip at `(18, 19, 20), y=19` and the active name plate white text pixels in row 1 (`y=40..47, x=26..82`). The runner rejects panels lacking either element with a clear `ValueError`.

2. **Automated red/green command test:**
   - Extended `tools/kof2003/match/tests/test_intro_proof.py` with failure parametrization (`without_plate`, `without_highlight`) and dedicated red/green test `test_capture_cli_rejects_hud_panel_without_plates_and_accepts_one_with_them`. All 8 tests pass.

3. **Rehearsal visual proof regeneration (`cand-intro`):**
   - Executed `intro_proof.py` with `--order-frame 4280`, publishing verified proofs in `private/work/special-ops-trio/cand-intro/proof-intro-native/`:
     - Guile (`$30`): HUD frame 4670 (tip white=True, 70 white plate pixels)
     - Dhalsim (`$31`): HUD frame 4709 (tip white=True, 115 white plate pixels)
     - Chun-Li (`$32`): HUD frame 4670 (tip white=True, 93 white plate pixels)
   - Published composite `match-hud-plates.png` (960×224) shows each leader's fix-layer name plate and life-bar highlight clearly rendered.

4. **Probe record on leader combat flag (`+$15D` bit 3):**
   - Disassembly and runtime tracing revealed that `0x0232FA` (which invokes `IS_LEADER` `$028120` and executes `bset.b #3, $15d(a4)`) is entry `0xF0` of the move-script opcode dispatch table at `0x021E3A`, called via `0x0208B6` (`jsr (a1)`) exclusively when an action script step executes command byte `0xF0` (used in Leader Desperation Moves).
   - In standing neutral (State `$0000`, `action $0000`) and round intro (State `$00C0`, `action $0370`), command byte `0xF0` is never executed, and routine `0x0208A4` explicitly clears bit 1 (`bclr.b #1, $15d(a4)`) without setting bit 3.
   - Runtime probe logs across thousands of frames in both `cand-intro` and `cand-recovered` confirm `+$15D` (`0x1011DD`) is `0x00` during intro and neutral combat.
   - True runtime leader designation is established by `$107D18` (leader slot index), `$107D12` (ordered team IDs), and the verified HUD life-bar highlight rendered at fix-layer VRAM (`$7044`/`$74A4`).

5. **Stability & Rehearsal shortcut:**
   - Candidate ROMs and native player remain completely unchanged. Root shortcut `.\Jogar-Ensaio.cmd -Smoke` passes with code 0.
   - Metrics: T = 3 red/green tests, E = 0 rework edits, R = 0, I = 0 (inference resolved by probe record).

_PT-BR: Todos os critérios de aceite foram concluídos com sucesso:_
- _Ajustada a escolha do quadro do HUD no `intro_proof.py` para capturar após a renderização da camada fixa pelo motor (`last + 5`), com verificação obrigatória da ponta branca na barra de vida (`y=19`) e das letras da placa de nome (`y=40..47, x=26..82`)._
- _Bateria red/green implementada em `test_intro_proof.py` (8 testes passando)._
- _Regeneradas as provas visuais em `cand-intro`: `match-hud-plates.png` exibe as placas de Guile, Dhalsim e Chun-Li e os destaques de líder nas barras._
- _Registro de sonda documenta que o bit 3 de `+$15D` só é acionado pelo opcode de script `0xF0` (especiais de líder), permanecendo zero no neutro e na intro. A liderança é sustentada por `$107D18`, `$107D12` e pelo destaque na barra do HUD._
- _ROMs e player inalterados; `Jogar-Ensaio.cmd -Smoke` passa com sucesso._
