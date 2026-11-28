---
title: "Reintegrate Dhalsim's verified round intro"
triage: ready-for-agent
status: closed
assignee: Codex
---

# 13 Reintegrate Dhalsim's verified round intro

[Parent candidate ticket](08-visual-proof-candidate-and-rehearsal.md) · [Dhalsim's intro proof](05-dhalsim-intro-animation-and-voice.md) · [Shared round lifecycle](07-announcer-sync-and-neutral-transition.md)

## What to build

Start from the approved Selection and register Dhalsim's verified intro in a private build. Selecting Dhalsim from the extra row carries slot `$31` through Order Select, his levitation and landing, and the transition to neutral after `GO`. Use `cand-intro-t07` as the animation and lifecycle reference. The owner's prior decision keeps this animation silent until [voice placement](10-dhalsim-intro-voice-placement.md) is resolved.

_PT-BR: Partir da Seleção aprovada e registrar a intro verificada do Dhalsim em uma compilação privada. Ao escolher Dhalsim na fileira extra, o slot `$31` passa pela Seleção de Ordem, pela levitação e pelo pouso, e chega ao neutro após `GO`. Usar `cand-intro-t07` como referência da animação e do ciclo de round. Pela decisão anterior do dono, a animação segue silenciosa até a resolução do [encaixe da voz](10-dhalsim-intro-voice-placement.md)._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [x] A private build from the approved Selection keeps the three extra slots and Order Select. Normal menu input takes Dhalsim's actual slot into the match and displays his approved HUD plate.
- [x] The probe observes advancing poses in state `$0C0` and action `$0370`, the correct handoff to neutral after `GO`, and reserve teammates in the expected standby state for the exercised team.
- [x] Capture the levitation and landing from normal selection. Verify that the cue remains silent and the native announcer sequence is intact.
- [x] Dhalsim's declared resources can be composed with Guile's from the approved Selection, with program, graphics reservations and build identities recorded.

_PT-BR:_

- _[x] Uma compilação privada a partir da Seleção aprovada conserva os três slots extras e a Seleção de Ordem. Pelos comandos normais do menu, o slot de Dhalsim chega à luta com a placa aprovada do placar._
- _[x] A sonda observa a progressão dos quadros no estado `$0C0` com a ação `$0370`, a passagem correta para neutro após `GO` e os reservas da equipe exercitada no estado de espera esperado._
- _[x] Capturar a levitação e o pouso a partir da seleção normal. Conferir que a intro permanece silenciosa e que a sequência do narrador nativo está intacta._
- _[x] Os recursos declarados do Dhalsim podem ser montados junto aos do Guile a partir da Seleção aprovada, com registros de programa, reservas gráficas e identidades da compilação._

## Reproduction / Reprodução

The current Ensaio reaches `READY` with a silhouette for Dhalsim and lacks the shared intro registration for `$31`. The isolated `cand-intro-t07` reference, reached by forced selection for diagnosis, exercised `$0370` with 10 distinct pose probe values and reached neutral after `GO`.

_PT-BR: O Ensaio atual chega a `READY` com a silhueta do Dhalsim e sem registrar `$31` no controlador compartilhado de intro. A referência isolada `cand-intro-t07`, alcançada por seleção forçada no diagnóstico, executou `$0370` com 10 valores distintos de quadro na sonda e chegou ao neutro após `GO`._

## Resolution / Resolução

The private `dhalsim-round-13` build starts from the approved `cand-selection` image, applies the HUD from the same source and composes the independently declared slots `$30` and `$31`. Dhalsim declares silent sound routing with zero requests. His isolated match program reserves fixed storage `[$59000, $5BC06)`, a frame bank at `$300000`, steps at `$306000` and palettes at index `$7040`. Its graphics reservation `[$85149, $873B7)` follows Guile's `[$82B6F, $85149)` in the same graphics pair. Guile uses bank `$800000` and palette index `$7000`.

The normal menu replay ordered Dhalsim, Chun-Li and Guile on P1. Dhalsim ran state `$0C0`, action `$0370`, on frames 4502–4703 with 10 distinct pose values. The probe in `rehearsal-audit/reference-dhalsim/` for `cand-intro-t07` recorded the same pose order and the same durations between the first and final poses. Both reserves stayed in `$0C1` with action `$0000` and the hidden step pointer. Frame 4704 entered neutral on release. The input-pressure replay confirmed that controls were locked in the intro and accepted crouch after release. Captures show Order Select, levitation, landing and the approved HUD plate on both sides. The sound command trace preserved the native `READY` and `GO` sequence and spacing. Dhalsim's intro emitted no voice cue, and M1 and both V ROMs matched the approved Selection by hash.

Evidence under `private/work/special-ops-trio/dhalsim-round-13/` includes `metadata.json` with Selection and output ROM identities, program and graphics reservations, declaration identities and the executable SHA-256. The normal menu input is `round-intro-31.txt`. Captures and probe logs are in `proof/`. The separate private `Testar-Dhalsim.cmd -Smoke` passed. Publishing the cumulative root shortcut is tracked in [ticket 14](14-publish-recovered-rehearsal-candidate.md).

_PT-BR: A compilação privada `dhalsim-round-13` parte da Seleção aprovada `cand-selection`, aplica o HUD nessa imagem e compõe as declarações independentes de `$30` e `$31`. Dhalsim declara som silencioso, com zero pedidos. O programa reserva a área fixa `[$59000, $5BC06)`, o banco de quadros em `$300000`, os passos em `$306000` e as paletas a partir do índice `$7040`. A faixa gráfica `[$85149, $873B7)` começa onde termina a do Guile, `[$82B6F, $85149)`, no mesmo par de chips. Guile usa o banco `$800000` e o índice de paleta `$7000`._

_O replay pelos menus ordenou Dhalsim, Chun-Li e Guile em P1. Dhalsim executou o estado `$0C0` e a ação `$0370` nos quadros 4502–4703, com dez valores distintos de pose. A sonda de `cand-intro-t07` em `rehearsal-audit/reference-dhalsim/` registrou a mesma ordem de poses e as mesmas durações entre a primeira e a última. Os dois reservas ficaram em `$0C1`, com ação `$0000` e ponteiro de passo oculto. No quadro 4704, o lutador entrou em neutro com a liberação. O replay com comandos confirmou o bloqueio durante a intro e aceitou o agachamento após a liberação. As capturas mostram a Seleção de Ordem, a levitação, o pouso e a placa aprovada do HUD nos dois lados. O registro de som confirmou a sequência nativa de `READY` e `GO` e o intervalo entre eles. A intro do Dhalsim ficou sem voz. M1 e as duas ROMs V coincidiram por hash com a Seleção aprovada._

_As evidências ficam em `private/work/special-ops-trio/dhalsim-round-13/`. O arquivo `metadata.json` registra as identidades das ROMs de Seleção e de saída, as reservas de programa e gráficos, as declarações e o SHA-256 do executável. A entrada pelo menu está em `round-intro-31.txt`. As capturas e a sonda ficam em `proof/`. O teste de abertura do lançador privado `Testar-Dhalsim.cmd -Smoke` passou. A publicação do atalho cumulativo da raiz segue no [ticket 14](14-publish-recovered-rehearsal-candidate.md)._

**Metrics / Contagens** — T=2, E=2, R=0, I=0. Two red/green CLI regressions cover explicit silence and rejection of a non-boolean setting. Two validation edits followed the first green. / _Dois testes de regressão da CLI cobrem o silêncio explícito e a rejeição de uma opção que não seja booleana. Duas edições de validação vieram após o primeiro teste passar._
