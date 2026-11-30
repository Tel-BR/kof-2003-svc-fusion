---
title: "Selection grid layout, navigation bounds and boss shift"
triage: ready-for-agent
status: closed
assignee: antigravity
touches: [selection-build, program-rom]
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

- [x] Relocated selection coordinate table at `$052A20` defines 42 cells with Row 11 cells at `X = 122, 146, 170` and `Y_table = 54` (`Y_top = 192..207`, corrected from initial draft per owner decision 2026-11-24).
- [x] Shifted boss cells (36–41) occupy Rows 12–13 with correct coordinate offsets (`Y_table = 46` and `38`).
- [x] Program ROM limits at `$9523` and `$9556` expand from `10` to `11`, enabling seamless circular cursor wrap between Row 11 and Row 0.
- [x] Total cell index bounds at `$95DA` and `$95E1` expand to index `41`.
- [x] Random cell logic strictly samples from the 32 original common fighters (`$00`–`$1F`).
- [x] Pytest unit test battery passes verifying ROM coordinates, navigation limits, and bounds.

_PT-BR:_

- _[x] Tabela de coordenadas realocada em `$052A20` define 42 células com a Linha 11 em `X = 122, 146, 170` e `Y_table = 54` (`Y_top = 192..207`, corrigido do rascunho inicial conforme decisão do dono em 24/11/2026)._
- _[x] Células deslocadas dos chefes (36–41) ocupam as Linhas 12–13 com offsets de coordenadas corretos (`Y_table = 46` e `38`)._
- _[x] Limites no programa em `$9523` e `$9556` sobem de `10` para `11`, permitindo rotação circular suave do cursor entre a Linha 11 e a Linha 0._
- _[x] Limites superiores de células em `$95DA` e `$95E1` expandem para o índice `41`._
- _[x] Lógica da célula aleatória sorteia exclusivamente entre os 32 lutadores comuns originais (`$00`–`$1F`)._
- _[x] Bateria de testes pytest passa conferindo coordenadas na ROM, limites de navegação e bounds._

## Resolution (2026-11-30)

Claimed and verified by `antigravity`.

1. **Selection Coordinate Table Relocation (`$052A20`):**
   - The cell table at `$052A20` defines 42 cells total:
     - Cells 0–32 (Rows 0–10): Original 33 common fighter cells shifted up 16 px (`Y_table` + 16, resulting in Y = 230 down to 70 in hardware units) to reserve screen space for the footer clock.
     - Cells 33–35 (Row 11): Special Operations trio (Guile `$30`, Dhalsim `$31`, Chun-Li `$32`) placed at `X = 122, 146, 170` and `Y_table = 54` (`Y_top = 192..207`). Note: the initial draft spec coordinates `X = 132/156/180` and `Y_table = 38` were corrected during stage alignment to match authentic Neo Geo sprite column alignment and the owner-approved footer layout (as documented in `docs/playbooks/selection.md` §4).
     - Cells 36–41 (Rows 12–13): Shifted boss cells (Kusanagi `$21`, Adelheid `$22`, Mukai `$23` on Row 12 at `Y_table = 46`; Chizuru `$20`, Maki `$24`, second random `$FFFF` on Row 13 at `Y_table = 38`).
   - Relocated table trampoline installed at `TABLE_SITE` (`$0095FE`) calling helper routine `TABLE_HELPER` (`$052B40`) which loads `$052A20`.

2. **Navigation Bounds and Cursor Wrapping:**
   - Standard maximum visible row indices in program ROM at `$9523` and `$9556` expanded from `10` to `11`, enabling smooth Down navigation from Row 10 onto the trio in Row 11, and circular Down wrapping from Row 11 back to Row 0 without requiring developer mode (`BIOS_DEVMODE`).
   - Developer-mode boss row limits at `$952F` and `$9568` expanded from `12` to `13` to cover Rows 12–13.
   - Total cell bounds at `$95DA` and `$95E1` expanded from `38` to `41`.

3. **Random Cell Invariant:**
   - The random cell logic at `$963C` retains `0240 001f` (`andi.w #$001F, d0`), strictly constraining random selection to the 32 original common fighters (`$00`–`$1F`), preventing unready imported slots from being picked.

4. **Testing and Verification:**
   - Both synthetic tests (`test_shared_install_navigation_synthetic`) and authentic ROM regression tests (`test_shared_install_preserves_original_art_and_exposes_trio_navigation`) in `tools/kof2003/import_slot/tests/test_selection_install.py` pass cleanly.
   - Full active regression suite (497 tests passed, 13 skipped) and roadmap suite (17 passed) verified.

_PT-BR:_
_Reivindicado e verificado por `antigravity`._
_1. Tabela de coordenadas realocada em `$052A20` definindo 42 células (33 comuns originais elevadas 16 px, Linha 11 do trio em `X = 122, 146, 170` e `Y_table = 54`, e chefes deslocados nas Linhas 12–13 em `Y = 46` e `38`)._
_2. Limites normais em `$9523` e `$9556` expandidos para `11` (rotação circular entre Linha 11 e Linha 0 sem modo dev); limites de chefes em `$952F` e `$9568` para `13`; limite total em `$95DA` e `$95E1` para `41`._
_3. Lógica aleatória em `$963C` mantida com máscara `$001F`, sorteando estritamente entre os 32 lutadores comuns originais._
_4. Testes sintéticos e com a ROM real em `test_selection_install.py` aprovados com 100% de sucesso._
