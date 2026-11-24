---
id: "11"
title: "Redesign the character selection screen with T-layout for imported teams"
label: wayfinder:task
mode: HITL
status: open
assignee:
blocked_by: ["07"]
---

# 11 Redesign the character selection screen with T-layout for imported teams

## Question

Ticket 07 defined the minimal, temporary selection adaptation for the first Import Round (Row 11 immediately below Row 10 in the existing 3-column central strip). With the owner's decision on 2026-11-24 ([Selection Grid T-Layout and Team Order](../../../ideas/selection-grid-t-layout.md)), the selection screen will be redesigned into a balanced **T-layout**:
- Center column: KOF 2003 base roster intact (`3 × 11` cells).
- Left wing (top): Special Operations (`Row 1: Guile, Dhalsim, Chun-Li`) and Shoto Warriors (`Row 2: Ryu, Ken, Dan`).
- Right wing (top): Shadaloo (`Row 1: M. Bison, Vega, Balrog`) and Extreme Fighters (`Row 2: Akuma, Sagat, Zero`).
- Bottom corners: unobstructed for P1 and P2 large portraits (`112×128` px) and team-slot boxes (`Y = 160`).

What exact tilemap offsets (`BACK DIR $012F52`), cell coordinate tables (`$052A20`), and cursor boundary routines (`$9523`/`$9556`, `$95DA`/`$95E1`, and horizontal branch logic) are required to render the side wings and navigate seamlessly between the center column and the side wings? How are cursor wrapping and multi-column jumps handled in 68000 assembly, and what red/green test battery validates the full 12-fighter Capcom formation?

_PT-BR:_

## Pergunta

O ticket 07 definiu a adaptação mínima e provisória de seleção para a primeira rodada de importação (Linha 11 logo abaixo da Linha 10 na faixa central de 3 colunas existente). Com a decisão do dono em 24/11/2026 ([Layout em T da Grade de Seleção e Ordem dos Times](../../../ideas/selection-grid-t-layout.md)), a tela de seleção será reformulada em um **layout em T** equilibrado:
- Coluna central: elenco base do KOF 2003 intacto (`3 × 11` células).
- Asa esquerda (topo): Operações Especiais (`Linha 1: Guile, Dhalsim, Chun-Li`) e Guerreiros Shoto (`Linha 2: Ryu, Ken, Dan`).
- Asa direita (topo): Shadaloo (`Linha 1: M. Bison, Vega, Balrog`) e Guerreiros Extremos (`Linha 2: Akuma, Sagat, Zero`).
- Cantos inferiores: desobstruídos para os retratos grandes de P1 e P2 (`112×128` px) e caixas de membros do time (`Y = 160`).

Quais deslocamentos exatos de tilemap (`BACK DIR $012F52`), tabela de coordenadas de células (`$052A20`) e rotinas de limites do cursor (`$9523`/`$9556`, `$95DA`/`$95E1` e lógica de desvio horizontal) são necessários para renderizar as asas laterais e navegar suavemente entre a coluna central e as asas? Como as voltas do cursor e saltos entre colunas são implementados em assembly 68000, e qual bateria de testes red/green valida a formação completa de 12 lutadores da Capcom?

## Context and References / Contexto e Referências

- Layout and team order design: [`docs/ideas/selection-grid-t-layout.md`](../../../ideas/selection-grid-t-layout.md)
- Team rosters draft: [`docs/ideas/svc-team-drafts.md`](../../../ideas/svc-team-drafts.md)
- Preceding selection stage ticket: [`docs/wayfinder/special-ops-trio/tickets/07-selection-stage.md`](07-selection-stage.md)
- Selection grid cell measurements: [`docs/wayfinder/special-ops-trio/tickets/10-victory-portraits-and-grid-cells.md`](10-victory-portraits-and-grid-cells.md)
