---
title: "Reintegrate Dhalsim's verified round intro"
triage: ready-for-agent
status: open
---

# 13 Reintegrate Dhalsim's verified round intro

[Parent candidate ticket](08-visual-proof-candidate-and-rehearsal.md) · [Dhalsim's intro proof](05-dhalsim-intro-animation-and-voice.md) · [Shared round lifecycle](07-announcer-sync-and-neutral-transition.md)

## What to build

Start from the approved Selection and register Dhalsim's verified intro in a private build. Selecting Dhalsim from the extra row carries slot `$31` through Order Select, his levitation and landing, and the transition to neutral after `GO`. Use `cand-intro-t07` as the animation and lifecycle reference. The owner's prior decision keeps this animation silent until [voice placement](10-dhalsim-intro-voice-placement.md) is resolved.

_PT-BR: Partir da Seleção aprovada e registrar a intro verificada do Dhalsim em uma compilação privada. Ao escolher Dhalsim na fileira extra, o slot `$31` passa pela Seleção de Ordem, pela levitação e pelo pouso, e chega ao neutro após `GO`. Usar `cand-intro-t07` como referência da animação e do ciclo de round. Pela decisão anterior do dono, a animação segue silenciosa até a resolução do [encaixe da voz](10-dhalsim-intro-voice-placement.md)._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [ ] A private build from the approved Selection keeps the three extra slots and Order Select. Normal menu input takes Dhalsim's actual slot into the match and displays his approved HUD plate.
- [ ] The probe observes advancing poses in state `$0C0` and action `$0370`, the correct handoff to neutral after `GO`, and reserve teammates in the expected standby state for the exercised team.
- [ ] Capture the levitation and landing from normal selection. Verify that the cue remains silent and the native announcer sequence is intact.
- [ ] Dhalsim's declared resources can be composed with Guile's from the approved Selection, with program, graphics reservations and build identities recorded.

_PT-BR:_

- _[ ] Uma compilação privada a partir da Seleção aprovada conserva os três slots extras e a Seleção de Ordem. Pelos comandos normais do menu, o slot de Dhalsim chega à luta com a placa aprovada do placar._
- _[ ] A sonda observa a progressão dos quadros no estado `$0C0` com a ação `$0370`, a passagem correta para neutro após `GO` e os reservas da equipe exercitada no estado de espera esperado._
- _[ ] Capturar a levitação e o pouso a partir da seleção normal. Conferir que a intro permanece silenciosa e que a sequência do narrador nativo está intacta._
- _[ ] Os recursos declarados do Dhalsim podem ser montados junto aos do Guile a partir da Seleção aprovada, com registros de programa, reservas gráficas e identidades da compilação._

## Reproduction / Reprodução

The current Ensaio reaches `READY` with a silhouette for Dhalsim and lacks the shared intro registration for `$31`. The isolated `cand-intro-t07` reference, reached by forced selection for diagnosis, exercised `$0370` with 10 distinct pose probe values and reached neutral after `GO`.

_PT-BR: O Ensaio atual chega a `READY` com a silhueta do Dhalsim e sem registrar `$31` no controlador compartilhado de intro. A referência isolada `cand-intro-t07`, alcançada por seleção forçada no diagnóstico, executou `$0370` com 10 valores distintos de quadro na sonda e chegou ao neutro após `GO`._
