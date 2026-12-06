---
title: "Fit Guile's MUGEN run into the SVC palette"
triage: ready-for-human
status: closed
touches: [docs]
---

# 01 Fit Guile's MUGEN run into the SVC palette

[Parent specification](../spec.md)

## What to build

Guile's run needs 16 visible indices and his full set 17, but an SVC palette holds 15. Prepare side-by-side options for losing the surplus index (merge it into the nearest shade, or map it by hand), each on the full run loop at 6.2070 px/frame, next to the SVC dash for reference. The owner picks one, recorded in the Resolution. Work and evidence stay under `private/`.

## Blocked by

- None.

## Acceptance criteria

- [x] At least two ways to fit the surplus index are shown on the 8-pose loop, with the original 17-index version as reference.
- [x] The comparison also shows the SVC dash loop for the same fighter and speed.
- [x] The owner's choice is recorded in the Resolution with the index mapping as counts and indices only.
- [x] No game data or derived assets are committed outside `private/`.

## Resolution / Resolução

**Owner choice, 2026-12-06: fit the surplus index the way the flag already appears in the SVC palette.** Guile's run used 17 indices; only two exceeded the SVC set, MUGEN 48 (8 px, already merged into 13 as in the idle and walk) and MUGEN 221 (91 px, the orange flag stripe on the shoulder). 221 maps to MUGEN index 6, the dark red that carries the same flag stripe in his SVC idle and walk (SVC index 10 in the stock palette). Index 6 is unused by the run, so the loop then holds 15 visible indices and no existing shade changes. Evidence: `private/work/mugen-run-guile/index-fit-options.png` (original, two options and the SVC dash). Counts and indices only; no color values are versioned.

_**Escolha do dono em 06/12/2026: ajustar o índice excedente como a bandeira já aparece na paleta do SVC.** Só dois índices passavam do conjunto do SVC: o 48 (8 px, já fundido ao 13 como em repouso e caminhada) e o 221 (91 px, a listra laranja da bandeira no ombro). O 221 vai para o índice 6 do MUGEN, o vermelho escuro que leva a mesma listra no repouso e na caminhada do SVC. O 6 não é usado pela corrida, então o ciclo fica com 15 índices visíveis sem alterar nenhum tom existente._

## Português (Brasil)

Preparar opções lado a lado para perder o índice excedente da corrida do Guile (fundir com o tom mais próximo ou mapear à mão), no ciclo completo a 6,2070 px/quadro, com o dash do SVC ao lado. O dono escolhe uma, e a escolha vai na Resolution. Tudo fica em `private/`.
