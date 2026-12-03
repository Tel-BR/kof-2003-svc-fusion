---
id: "17"
title: "Define the trio's Basic Combat Import Stage, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: codex
blocked_by: ["14", "15"]
---

# 17 Define the trio's Basic Combat Import Stage, ready for /to-spec

## Question

How should Basic Combat for Guile, Dhalsim and Chun-Li be cut and approved? Start from [`cand-hardened` and the Basic Combat handoff](../../../specs/trio-runtime-bug-diagnosis/basic-combat-handoff.md), including its automated regression floor and the boundary between pre-stage guards and measured behavior.

- Decide whether movement and collision boxes, normals, hit reactions and defense are parts of one Import Stage or separately approved Import Stages. State how the parts that depend on each other will be reviewed.
- The owner put KO lie-down and exit to the next teammate first. [Measure KO and team replacement in KOF 2003 and SVC Chaos](16-ko-and-team-replacement-research.md) supplies the evidence before KO implementation. KOF 2003 governs the team transition. Comparisons with SVC apply to the Shared Repertoire.
- Choose the owner proof for KO and for each other part: screenshot, side-by-side comparison clip or play in Rehearsal. Keep the automated checks in the handoff as the baseline for all parts.

### Português (Brasil)

Como recortar e aprovar o Combate Básico de Guile, Dhalsim e Chun-Li? Parta do [`cand-hardened` e do handoff de Combate Básico](../../../specs/trio-runtime-bug-diagnosis/basic-combat-handoff.md), incluindo a base de regressão automatizada e a distinção entre guardas provisórias e comportamento medido.

- Decidir se movimentação e caixas, normais, reações e defesa são partes de uma etapa de importação ou etapas com aceites próprios. Definir como revisar as partes que dependem umas das outras.
- O dono priorizou a queda de KO e a saída para o próximo parceiro. [Measure KO and team replacement in KOF 2003 and SVC Chaos](16-ko-and-team-replacement-research.md) fornece as medidas antes da implementação do KO. A troca de equipe segue o KOF 2003. A comparação com o SVC vale para o Repertório Comum.
- Escolher a prova do dono para o KO e para cada outra parte: print, clipe comparativo lado a lado ou jogar no Ensaio. Manter os testes automatizados do handoff como base para todas as partes.

## Resolution / Resolução

### English

On 2026-12-03 the owner chose one Import Stage for Guile, Dhalsim and Chun-Li, with the following internal deliveries in order and one final stage approval.

| Order | Delivery | Owner proof |
| --- | --- | --- |
| 1 | KO lie-down and exit, next teammate or round end | Play in Rehearsal. |
| 2 | Movement and collision boxes | Side-by-side clips. |
| 3 | Normals | Side-by-side clips with hitbox and hurtbox overlays and an adapted-damage comparison. |
| 4 | Non-KO reactions | Side-by-side clips and play in Rehearsal. |
| 5 | Defense | Play in Rehearsal. |

Adapted normal damage should remove approximately the same fraction of maximum life under comparable conditions. The KO delivery starts from the [KOF 2003 and SVC KO research](16-ko-and-team-replacement-research.md), which remains open and supplies the measured KO states and the transition around `$03F`. The existing automated battery in the handoff applies to every delivery. The [Basic Combat specification](../../../specs/special-ops-basic-combat/spec.md) records the acceptance criteria and testing decisions.

### Português (Brasil)

Em 03/12/2026, o dono escolheu uma etapa de importação para Guile, Dhalsim e Chun-Li, com as entregas internas na ordem abaixo e um aceite final da etapa.

| Ordem | Entrega | Prova do dono |
| --- | --- | --- |
| 1 | Queda e saída por KO, com entrada do próximo parceiro ou fim do round | Jogar no Ensaio. |
| 2 | Movimentação e caixas | Clipes lado a lado. |
| 3 | Normais | Clipes lado a lado com hitbox e hurtbox sobrepostas e comparação de dano adaptado. |
| 4 | Reações fora do KO | Clipes lado a lado e jogar no Ensaio. |
| 5 | Defesa | Jogar no Ensaio. |

O dano adaptado dos normais deve tirar aproximadamente a mesma fração da vida máxima em condições comparáveis. A entrega de KO parte da [pesquisa de KO no KOF 2003 e no SVC](16-ko-and-team-replacement-research.md), que segue aberta e vai medir os estados de KO e a transição em torno de `$03F`. A bateria automatizada do handoff vale para todas as entregas. A [especificação de Combate Básico](../../../specs/special-ops-basic-combat/spec.md) registra os critérios de aceite e as decisões de teste.

## Comments

- 2026-12-03 (claude): [Research 16](16-ko-and-team-replacement-research.md) is now closed. Its Resolution has the KO states and the `$03F` handoff, plus the fix contract for the KO delivery (1). The KO delivery is unblocked. / _A pesquisa 16 foi fechada. A resolução dela traz os estados de KO, a passagem a `$03F` e o contrato de correção da entrega de KO, que fica desbloqueada._
