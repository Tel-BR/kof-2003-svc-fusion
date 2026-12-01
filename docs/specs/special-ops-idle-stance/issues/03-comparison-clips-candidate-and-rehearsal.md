---
title: "Side-by-side SVC comparison clips, integrated candidate and Rehearsal shortcut"
triage: ready-for-agent
status: open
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

- [ ] One deterministic integrated Rehearsal candidate builds cleanly from the approved baseline with both the simultaneous-switch fix and Guile's 8-pose Standing Idle loop.
- [ ] All automated Standing Idle parity tests, unilateral/simultaneous switch-return tests, and approved selection and round-entrance regressions pass on the integrated candidate.
- [ ] Three private side-by-side SVC vs. KOF 2003 comparison clips (Guile, Dhalsim, Chun-Li) are generated under `private/` showing each full Standing Idle cycle and its restart, with post-countdown SVC anchors confirmed against telemetry.
- [ ] `Jogar-Ensaio.cmd` is repointed to the verified integrated candidate (when no other active ticket holds `rehearsal`), confirmed to start, and the report tells the owner which candidate it opens and how to test it.
- [ ] Owner reviews and approves the three side-by-side clips and integrated candidate.

_PT-BR:_

- _[ ] Um candidato integrado determinístico do Ensaio é montado a partir da base aprovada reunindo a correção da troca simultânea e o ciclo de 8 poses do Guile._
- _[ ] Todos os testes automatizados de paridade da Postura Parada, retorno após trocas unilaterais/simultâneas e regressões aprovadas de seleção e entrada de round passam no candidato integrado._
- _[ ] Os três clipes comparativos privados lado a lado SVC vs. KOF 2003 (Guile, Dhalsim, Chun-Li) são gerados em `private/`, exibindo cada ciclo completo e seu reinício com âncoras pós-contagem do SVC confirmadas pela sonda._
- _[ ] O `Jogar-Ensaio.cmd` é reapontado para o candidato integrado verificado (quando nenhum outro ticket ativo segurar `rehearsal`), com abertura conferida e instruções de teste no relatório._
- _[ ] O dono revisa e aprova os três clipes lado a lado e o candidato integrado._
