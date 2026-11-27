---
title: "Reintegrate Guile's verified round intro"
triage: ready-for-agent
status: open
---

# 12 Reintegrate Guile's verified round intro

[Parent candidate ticket](08-visual-proof-candidate-and-rehearsal.md) · [Guile's intro and audio](04-guile-intro-animation-and-voice.md) · [Clean composition specification](../../special-ops-trio-composition/spec.md)

## What to build

Start from the approved Selection and register Guile's verified intro and round-start behavior in a private build. Selecting Guile from the extra row carries slot `$30` through Order Select, into his intro and to neutral after `GO`. Use independent per-slot resources with the shared round lifecycle and preserve the native announcer. Use the isolated `cand-guile` replay as the reference for the approved animation. Its borrowed combat tables and rejected sound changes belong to the earlier proof.

_PT-BR: Partir da Seleção aprovada e registrar a intro e o início de round verificados do Guile em uma compilação privada. Ao escolher Guile na fileira extra, o slot `$30` passa pela Seleção de Ordem, executa a intro e fica em neutro após `GO`. Usar recursos próprios do slot com o ciclo de round compartilhado e preservar o narrador nativo. Usar o replay isolado de `cand-guile` como referência visual da animação aprovada. As tabelas de luta emprestadas e as alterações de som reprovadas pertencem àquela prova anterior._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [ ] A private build from the approved Selection keeps the three extra slots and Order Select. Normal menu input takes Guile's actual slot into the match and displays his approved HUD plate.
- [ ] The probe observes advancing poses in state `$0C0` and action `$0370`, the correct handoff to neutral after `GO`, and reserve teammates in the expected standby state for the exercised team.
- [ ] Review verifies independent declarations for Guile's match resources and preservation of the native announcer. The result can be composed alongside Dhalsim's declaration with its program, graphics reservations and build identities recorded.
- [ ] Capture the visible intro from normal selection. Verify voice placement and the wider audio acceptance in the existing Guile audio ticket.

_PT-BR:_

- _[ ] Uma compilação privada a partir da Seleção aprovada conserva os três slots extras e a Seleção de Ordem. Pelos comandos normais do menu, o slot do Guile chega à luta com a placa aprovada do placar._
- _[ ] A sonda observa a progressão dos quadros no estado `$0C0` com a ação `$0370`, a passagem correta para neutro após `GO` e os reservas da equipe exercitada no estado de espera esperado._
- _[ ] A revisão confirma as declarações independentes dos recursos de luta do Guile e o narrador nativo preservado. O resultado pode ser montado em conjunto com a declaração do Dhalsim, com registros de programa, reservas gráficas e identidades da compilação._
- _[ ] Capturar a intro visível a partir da seleção normal. A colocação da voz e o restante do aceite de áudio seguem no ticket de áudio do Guile._

## Reproduction / Reprodução

The current Ensaio reaches `READY` with a silhouette for Guile and lacks the shared intro registration for `$30`. The isolated `cand-guile` reference, reached by forced selection for diagnosis, exercised `$0370` with 14 distinct pose probe values and reached neutral after `GO`. The comparison establishes that the previously verified intro is absent from the current image.

_PT-BR: O Ensaio atual chega a `READY` com a silhueta do Guile e sem registrar `$30` no controlador compartilhado de intro. A referência isolada `cand-guile`, alcançada por seleção forçada no diagnóstico, executou `$0370` com 14 valores distintos de quadro na sonda e chegou ao neutro após `GO`. A comparação confirma a ausência, na imagem atual, da intro já verificada._
