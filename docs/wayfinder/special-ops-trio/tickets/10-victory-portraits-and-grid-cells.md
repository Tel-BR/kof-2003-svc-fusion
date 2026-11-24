---
id: "10"
title: "Measure the trio's SVC victory portraits and KOF 2003's selection grid cells"
label: wayfinder:research
mode: AFK
status: closed
assignee: claude-research
blocked_by: []
research: research/10-victory-portraits-and-grid-cells:docs/wayfinder/special-ops-trio/research/10-victory-portraits-and-grid-cells.md
---

# 10 Measure the trio's SVC victory portraits and KOF 2003's selection grid cells

## Question

While defining the selection Import Stage (ticket 07), the owner chose to draw the trio's large selection portraits (`7×8` tiles, `112×128` px) and order-select strips (`2×7` tiles, `32×112` px) by cropping SVC Chaos's post-match victory screen illustration instead of the smaller `80×96` px pre-fight dialogue face, and to draw the three new Row-11 cells in KOF 2003's center selection grid (`24×16` px each, placed right below the last row of common fighters and before the hidden boss rows) from a head crop of each fighter's in-match sprite while keeping SVC's `32×32` px (`2×2`-tile) grid icon for the picked team-slot boxes (`1/2/3`).

Establish the facts the selection spec needs:

1. **SVC Chaos post-match victory illustrations for Guile (`$13`), Dhalsim (`$14`) and Chun-Li (`$12`):**
   - Where the victory screen lookup, frame records and palette tables live in the decrypted SVC program, and what VRAM sprite chains and palettes MAME shows on the victory quote screen (after winning two rounds) for each of the three fighters.
   - Exact dimensions in columns × rows (tiles and pixels), number of overlaid sprite layers, C-ROM tile ranges (and which SVC graphics pairs they sit in), and whether button colours A/B/C/D change the victory illustration palettes.
   - How a `7×8`-tile (`112×128` px) crop for the KOF 2003 selection portrait and a `2×7`-tile (`32×112` px) crop for the order-select strip map onto the two layers and two palettes (`28+2·ID` / `29+2·ID` and `20+2·ID` / `21+2·ID`).
2. **KOF 2003 center selection grid cells (Row 11) and team-slot icons:**
   - Which 68000 routines and Group `$2C` animation/frame records spawn and draw the 3-column × 11-row center grid (`5` columns at `X=124, Y=32` and `2` columns at `X=148, Y=32`, tiles `$B348`–`$B38D`), and which routine loads its 33 cell palettes (`196`–`228`) into palette RAM.
   - Exact pixel and tile anatomy of one row of three `24×16` px cells across the two overlapping sprite chains (border pixels, inner face area, the 8-pixel split at `X=148`, and per-tile palette indices).
   - How adding Row 11 (and later Row 12 for the Shotos) fits vertically on the `320×224` screen (at `Y=208..223` vs shifting the grid Y origin up), how palettes `229`–`231` (`$E5`–`$E7`) are loaded into palette RAM, and which routine loads the selection portrait (`124`–`129`), order-strip (`116`–`121`) and team-slot icon palettes.
   - Where the SVC `32×32` px (`2×2`-tile) selection grid icons and in-match idle head tiles sit for Guile, Dhalsim and Chun-Li, and how the `32×32` icon fits KOF 2003's `1/2/3` team-slot boxes.

Facts only: addresses, sizes, tile numbers, palette indices and counts, no game data in git. Keep raw MAME captures and dumps under `private/work/`.

_PT-BR:_

## Pergunta

Ao definir a etapa de seleção (ticket 07), o dono escolheu tirar o retrato grande da seleção (`7×8` tiles, `112×128` px) e a faixa da ordem (`2×7` tiles, `32×112` px) de um recorte da ilustração da tela de vitória pós-luta do SVC Chaos em vez do rosto menor de diálogo pré-luta (`80×96` px), e desenhar as três novas células da Linha 11 na grade central de seleção do KOF 2003 (`24×16` px cada, logo abaixo da última linha de lutadores comuns e antes das linhas ocultas dos chefes) com um recorte da cabeça do sprite de luta de cada personagem, mantendo o ícone de `32×32` px (`2×2` tiles) da grade do SVC nas caixas `1/2/3` do time escolhido.

Levantar os fatos de que a spec de seleção precisa:

1. **Ilustrações da tela de vitória pós-luta do SVC Chaos para Guile (`$13`), Dhalsim (`$14`) e Chun-Li (`$12`):** onde ficam a busca, os registros de quadro e as tabelas de paletas no programa decifrado do SVC, e quais cadeias de sprites e paletas o MAME mostra na tela de vitória (após vencer dois rounds) para os três; dimensões em colunas × linhas, camadas sobrepostas, faixas de tiles na C-ROM (e pares gráficos do SVC), efeito dos botões A/B/C/D na paleta e mapeamento para o recorte `7×8` do retrato e `2×7` da faixa da ordem.
2. **Células da grade central do KOF 2003 (Linha 11) e ícones de vaga do time:** quais rotinas 68000 e registros do Grupo `$2C` desenham a grade central de 3 colunas × 11 linhas (`X=124` e `X=148`, `Y=32`) e carregam suas 33 paletas (`196`–`228`), a anatomia exata de cada célula de `24×16` px nas duas cadeias sobrepostas, o espaço vertical na tela para a Linha 11 (e futura Linha 12 dos Shotos), como carregar as paletas `229`–`231`, os retratos (`124`–`129`), faixas (`116`–`121`) e ícones de vaga, e onde ficam os ícones `32×32` e os tiles da cabeça em luta dos três no SVC.

Só fatos: endereços, tamanhos, números de tile, índices de paleta e contagens, sem dados do jogo no git.

## Resolution

Findings: `git show research/10-victory-portraits-and-grid-cells:docs/wayfinder/special-ops-trio/research/10-victory-portraits-and-grid-cells.md` (commit `22191cb`).

- **SVC post-match victory illustrations (VERIFIED, ROM + MAME frame 2600):** Spawned at `$071418`–`$07142E` / `$071618` as two overlaid sprite objects in **Table 40 (`+$70 = $28`)**, animation `2·ID + $AA + layer`, anchored at `(160, 151)`. All tiles sit in **SVC Graphics Pair 3** (`$60000`–`$7FFFF`, `269-c7`/`c8`). Every fighter has **two distinct palette pairs** at `$0713E6` (ROM palette `$23A0 + 4·ID + 2·colour_bit`, file `$5A9938 + (4·ID + 2·colour_bit)·$20`): one pair for buttons A/C (`colour_bit = 0`) and one for B/D (`colour_bit = 1`).
  - **Chun-Li (`$12`):** L1 = `11×8` tiles (`176×128` px, Format 8, `$3ED5AC`, tiles `$6A4B5`–`$6A4FB`, 71 active) at `X=40..215, Y=24..151`; L2 = `8×8` tiles (`128×128` px, Format 1, `$3ED630`, tiles `$6A4FC`–`$6A526`, 43 active) at `X=79..206, Y=24..151` (`dx=+39` px, `dy=0`). Palettes: A/C `$23E8`/`$23E9` (`$5AA238`), B/D `$23EA`/`$23EB` (`$5AA278`).
  - **Guile (`$13`):** L1 = `13×8` tiles (`208×128` px, Format 8, `$3ED69C`, tiles `$68A79`, `$6A527`–`$6A569`, 68 active) at `X=56..263, Y=24..151`; L2 = `9×6` tiles (`144×96` px, Format 1, `$3ED738`, tiles `$6A56A`–`$6A583`, 26 active) at `X=106..249, Y=24..119` (`dx=+50` px, `dy=0`). Palettes: A/C `$23EC`/`$23ED` (`$5AA2B8`), B/D `$23EE`/`$23EF` (`$5AA2F8`).
  - **Dhalsim (`$14`):** L1 = `15×8` tiles (`240×128` px, Format 1, `$3ED75A`, tiles `$6A584`–`$6A5C7`, 68 active) at `X=40..279, Y=24..151`; L2 = `9×8` tiles (`144×128` px, Format 8, `$3ED772`, tiles `$68C1E`, `$68E60`, `$6A5C8`–`$6A5DE`, 25 active) at `X=95..238, Y=24..151` (`dx=+55` px, `dy=0`). Palettes: A/C `$23F0`/`$23F1` (`$5AA338`), B/D `$23F2`/`$23F3` (`$5AA378`).
  - **`7×8` (`112×128` px) portrait and `2×7` (`32×112` px) strip crops:** Exact column masks and tile lists verified for all three fighters (Guile portrait `Cols 3..9` L1 / `Cols 0..6` L2, strip `Cols 4..5` L1 / `Cols 1..2` L2; Dhalsim portrait `Cols 3..9` L1 / `Cols 0..6` L2, strip `Cols 5..6` L1 / `Cols 2..3` L2; Chun-Li portrait `Cols 4..10` L1 / `Cols 1..7` L2, strip `Cols 6..7` L1 / `Cols 4..5` L2). Because L2 sits at a non-multiple-of-16 pixel `dx` over L1 (`+39`, `+50`, `+55` px), a single-frame `7×8` KOF 2003 animation step either shifts L2's pixels by `dx mod 16` (`7`, `2`, `7` px) into new Added Space tiles or uses two child objects.
- **KOF 2003 center grid (`3×11` cells) and pixel anatomy (VERIFIED):** Spawned by `BACK DIR` `$012F52` as two `BACK OBJ` background tilemaps (not Group `$2C`): sub-ID `2` (`$013098`, `X=124, Y=32`, map `$12` at `$2DD328`, `5×11` tiles `$0B348`–`$0B374`) and sub-ID `3` (`$0130DA`, `X=148, Y=32`, map `$13` at `$2DD408`, `2×11` tiles `$0B378`–`$0B38D`). Each `24×16` px cell uses `1.5` horizontal tiles (`16` px in its left tile + `8` px in pixel columns `x=0..7` / `c1,c2` bytes `32..63` of its right half-tile, while `x=8..15` / bytes `0..31` are colour `0` transparent so the `X=148` middle chain overlays cleanly), with a `1` px border of **colour index `15` (`$F`)** around a **`22×14` px inner face window**. Adding Row 11 requires **6 new C-ROM tiles** (`2` per fighter).
- **KOF 2003 selection palette loader and collision found (VERIFIED):** `$001080` copies `256` word palette indices (`$200` bytes) from `$060BEA + (stage_id - $10)·$200` into `$108D3E`, and `$0012EE` uploads each 32-byte palette from `file $100000 + index·32`.
  - In Character Select (`stage_id = $11`, table **`$060DEA`**), slots **`102`–`138` (`$66`–`$8A`) are ALREADY occupied by original team-slot icons (`102+ID` for `$00`–`$24`)**! The formula `28+2·ID` (`124`–`129` for `$30`–`$32`) reported in research 01 therefore **collides** with the team-slot icons of `$16`–`$1B` (Shingo to K').
  - **Free slots in `$060DEA`:** slots **`139`–`191` (`$8B`–`$BF`, 53 slots)** and **`229`–`255` (`$E5`–`$FF`, 27 slots)** are `0000` (unused). Row-11 grid cells take **`229`–`231` (`$060FB4`–`$060FB9`, automatically faded in by `BACK DIR` `$014398`)**; the trio's team-slot icons naturally take **`150`–`152` (`102+ID` = `$96`–`$98`, at `$060F16`–`$060F1B`)**; and the trio's large portraits should use free slots in `139`–`191` (e.g. **`140`–`145` / `$8C`–`$91`** at `$060F02`–`$060F0D`) stored in byte 0 of their Group `$2C` frame records. In Order Select (`stage_id = $12`, table **`$060FEA`**), slots **`116`–`121` (`20+2·ID`, at `$0610D2`–`$0610DD`)** are `0000` (free).
- **Vertical geometry (`320×224`) for Row 11 (and Row 12):** Keeping `Y_top = 32` fits Row 11 at `Y_top = 208..223` (`Y_table = 38` in `$052A20`), but a 13th row (Row 12 for the Shotos) would fall off-screen (`224..239`). Shifting the grid Y origin at `$0130A2` / `$0130E4` by `-16` px to `Y_top = 16` (`$00100000`) fits both Row 11 (`192..207`) and Row 12 (`208..223`).
- **True SVC `32×32` (`2×2`-tile) selection grid icons and in-match idle heads (VERIFIED):** The tiles `0x6CD96`–`0x6CD9B` used in `presentation_assets.py` were the SVC cursor (`$064D04`), not Guile's icon. The real `32×32` icons live in tilemap **`$2AFCA0`** (SVC Graphics Pair 0): **Chun-Li = `$0C1FF, $0C200, $0C20B, $0C20C` (palette `$26C0`, `$5AFD38`)**, **Guile = `$0C219, $0C21A, $0C225, $0C226` (palette `$26C3`, `$5AFD98`)**, **Dhalsim = `$0C201, $0C202, $0C20D, $0C20E` (palette `$26C2`, `$5AFD78`)**. All three fit inside KOF 2003's `3×2`-tile (`48×32` px) team-slot boxes (`X=12/48/84, Y=160`) with col 0 empty or `dx=+8` px. Standing idle Frame 0 head tiles and palettes are catalogued in Section 3.2 of the research note.

_PT-BR: As ilustrações de vitória do SVC (Tabela 40 em `$071418`, Par Gráfico 3, 2 camadas de `8` tiles = `128` px de altura, com pares de paletas distintos para A/C e B/D em `$5A9938+`) foram medidas na ROM e no MAME para Chun-Li (`$12`), Guile (`$13`) e Dhalsim (`$14`), com janelas `7×8` e `2×7` exatas (a Camada 2 tem deslocamento horizontal `dx = +39, +50, +55` px sobre a Camada 1). A grade central 3×11 do KOF 2003 é desenhada por `BACK DIR` `$012F52` (mapas `$2DD328` e `$2DD408`), onde cada célula `24×16` px usa `1,5` tile com borda de `1` px na cor `15` e janela interna de `22×14` px (6 novos tiles para a Linha 11). O carregador de paletas `$001080` lê a tabela `$060DEA` na seleção: os slots `102`–`138` já são usados pelos ícones `1/2/3` do time (`102+ID`), então `124`–`129` (`28+2·ID`) colidem com os ícones de `$16`–`$1B`; a solução limpa usa os slots livres `229`–`231` para as células da Linha 11, `150`–`152` (`102+ID`) para os ícones de time e `140`–`145` (livres na faixa `139`–`191`) para os retratos grandes, mantendo `116`–`121` na tabela `$060FEA` da seleção de ordem. Também foi corrigido um erro antigo do `presentation_assets.py`: os tiles `0x6CD96`–`0x6CD9B` eram o cursor do SVC; os verdadeiros ícones `32×32` da grade do SVC ficam em `$2AFCA0` (`$0C1FF+`, Par 0)._
