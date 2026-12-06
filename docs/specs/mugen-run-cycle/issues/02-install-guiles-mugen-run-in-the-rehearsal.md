---
title: "Install Guile's MUGEN run in the Rehearsal"
triage: ready-for-agent
status: open
assignee: qwen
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

### 2026-12-06 — Resumed by qwen; preserved module green; owner picks the cand-colors base

The previous session (claude) ended mid-ticket. Resumed from `b752340` in the repaired local worktree `private/worktrees/mugen-run-cycle-02` (its `.git` pointed at the closed remote session; both `gitdir` pointers were repointed locally, no file content changed). Preserved uncommitted work: `tools/kof2003/import_slot/mugen_run.py` (index fit, mirrored even-grid poses, native tiles/chips, format-1 records, layers, the 8×3-tick `$045` script reusing the dash boxes, frame-directory extension) and `tests/test_mugen_run.py`.

**Fix.** `test_the_script_holds_each_pose_three_ticks_and_keeps_the_dash_motion_and_boxes` used a 4-byte synthetic box; the SVC step format carries 6-byte boxes (`svc_solo_slice.decode_step`, `pushbox_fixture`, `translate_collision_box`). Corrected the fixture to 6 bytes; `run_script` itself was already right. `test_mugen_run.py`: 11/11 pass.

**Owner decision, 2026-12-06:** build the run on `cand-colors` so the Rehearsal keeps the Guile C/D palettes the owner confirmed in Color Edit 01 (criterion 5 of that ticket met by the owner's in-game check). The Color Edit commits on `codex/special-ops-pre-fight-intro` touch no file this branch touches, so they merge cleanly into `codex/impl-mugen-run-cycle-02`. The palette proof must be re-checked against the saved C/D colors.

**Remaining.** Wire `mugen_run` into the trio build (Added Space tiles + frame directory + `$023`/`$045` script), two builds → 20 identical ROM hashes, replay red→green on both sides at 6.2070 px/frame, regression battery, A/B/C/D stray-index check with Dhalsim/Chun-Li unchanged, repoint `Jogar-Ensaio.cmd` per `parallel-work.md` step 5, owner plays.

_PT-BR: A sessão anterior (claude) caiu no meio do ticket. Retomado de `b752340` no worktree local reparado `private/worktrees/mugen-run-cycle-02` (o `.git` apontava para a sessão remota encerrada; os dois ponteiros `gitdir` foram reapontados localmente, sem alterar conteúdo). Trabalho preservado: `mugen_run.py` e `tests/test_mugen_run.py`. **Correção:** o teste do script usava um box sintético de 4 bytes; o formato SVC usa 6 bytes. Corrigido o fixture; `run_script` já estava certo. 11/11 testes passam. **Decisão do dono em 06/12/2026:** montar a corrida sobre o `cand-colors` para manter as cores C/D do Guile que ele confirmou no Color Edit 01. Os commits do Color Edit não tocam arquivos desta branch, então mesclam limpo. A prova de paleta será reconfirida com as cores C/D salvas. **Falta:** ligar o `mugen_run` na montagem do trio, 2 builds com 20 hashes iguais, replay vermelho→verde nos dois lados, bateria, conferência de índice stray em A/B/C/D com Dhalsim/Chun-Li iguais, reapontar o atalho e o dono jogar._
