---
id: 06
title: "Prototype Guile with corrected projectile spawn and clean state"
label: wayfinder:prototype
mode: HITL
status: closed
assignee: ""
blocked_by: ["03", "04"]
---

# 06 Prototype Guile with corrected projectile spawn and clean state

## Question

Can Guile's moveset be migrated to the neutral/sanitized engine architecture, with Sonic Boom projectile spawn offsets derived directly from SVC child object data (fixing the floor-level projectile bug and eliminating the Ash green burn and Sans-Culotte side-effects)?

### Purpose:
Measure the delta engineering cost between a simple strike character (Ticket 05) and a complex projectile/charge character.

_PT-BR: O repertório do Guile pode ser migrado para a arquitetura de motor neutra/sanitizada, com a origem do Sonic Boom corrigida via dados de objetos filhos do SVC (corrigindo a magia no chão e eliminando a queimação verde e o Sans-Culotte do Ash)?_

## Resolution

Closed as wontfix/superseded per ADR 0005. The prototype-phase attempt to construct Guile within this experimental map on top of Ash Crimson was superseded by the formal Special Operations trio pipeline (special-ops-selection and special-ops-pre-fight-intro). Legacy prototype scripts and dictionaries were archived in docs/legacy/guile-hugo-prototypes-archival.md.

_PT-BR: Fechado como wontfix/superado conforme a ADR 0005. A tentativa da fase de protótipos de construir o Guile dentro deste mapa experimental sobre o molde do Ash Crimson foi superada pelo pipeline formal do trio Operações Especiais (special-ops-selection e special-ops-pre-fight-intro). Scripts legados e dicionários de protótipo foram arquivados em docs/legacy/guile-hugo-prototypes-archival.md._

