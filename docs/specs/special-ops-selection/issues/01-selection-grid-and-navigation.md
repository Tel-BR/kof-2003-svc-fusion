---
title: "Selection grid layout, navigation bounds and boss shift"
triage: ready-for-agent
---

# 01 Selection grid layout, navigation bounds and boss shift

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: NO LEGACY PROTOTYPE SHORTCUTS**
> All changes must support the full trio (`$30`, `$31`, `$32`) cleanly. Do NOT hardcode single-ID `$30` assumptions from the early Guile prototype (`selection_table.py` legacy code). See [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md) and ADR 0005.

## What to build

Relocate and expand KOF 2003's selection cell table to accommodate the Special Operations trio in Row 11 (cells 33, 34, 35) directly beneath the common fighters (Row 10) and above the shifted hidden boss rows (Rows 12–13, cells 36–41). Update cursor row navigation limits and wrapping logic in ROM so that normal Down navigation reaches Row 11 from Row 10 and wraps to Row 0 without requiring developer mode, while preserving the Random cell rule (drawing only from the 32 original common fighters) and the imported-cell enable switch.

_PT-BR: Realocar e ampliar a tabela de células de seleção do KOF 2003 para acomodar o trio de Operações Especiais na Linha 11 (células 33, 34, 35) logo abaixo dos lutadores comuns (Linha 10) e acima das linhas deslocadas dos chefes ocultos (Linhas 12–13, células 36–41). Atualizar os limites de navegação do cursor e a lógica de rotação na ROM para que apertar Para Baixo na Linha 10 alcance a Linha 11 e Para Baixo na Linha 11 dê a volta para a Linha 0 sem precisar de modo de desenvolvedor, mantendo a regra da célula aleatória (sorteando só entre os 32 originais) e o interruptor liga/desliga._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [ ] Relocated selection coordinate table at `$052A20` defines 42 cells with Row 11 cells at `X = 132, 156, 180` and `Y_table = 38` (`Y_top = 208..223`).
- [ ] Shifted boss cells (36–41) occupy Rows 12–13 with correct coordinate offsets.
- [ ] Program ROM limits at `$9523` and `$9556` expand from `10` to `11`, enabling seamless circular cursor wrap between Row 11 and Row 0.
- [ ] Total cell index bounds at `$95DA` and `$95E1` expand to index `41`.
- [ ] Random cell logic strictly samples from the 32 original common fighters (`$00`–`$1F`).
- [ ] Pytest unit test battery passes verifying ROM coordinates, navigation limits, and bounds.

_PT-BR:_

- _[ ] Tabela de coordenadas realocada em `$052A20` define 42 células com a Linha 11 em `X = 132, 156, 180` e `Y_table = 38` (`Y_top = 208..223`)._
- _[ ] Células deslocadas dos chefes (36–41) ocupam as Linhas 12–13 com offsets de coordenadas corretos._
- _[ ] Limites no programa em `$9523` e `$9556` sobem de `10` para `11`, permitindo rotação circular suave do cursor entre a Linha 11 e a Linha 0._
- _[ ] Limites superiores de células em `$95DA` e `$95E1` expandem para o índice `41`._
- _[ ] Lógica da célula aleatória sorteia exclusivamente entre os 32 lutadores comuns originais (`$00`–`$1F`)._
- _[ ] Bateria de testes pytest passa conferindo coordenadas na ROM, limites de navegação e bounds._
