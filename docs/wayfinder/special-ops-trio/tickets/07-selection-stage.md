---
id: "07"
title: "Define the selection Import Stage for the trio, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: owner
blocked_by: ["01", "02", "03", "10"]
---

# 07 Define the selection Import Stage for the trio, ready for /to-spec

## Question

The first Import Stage: Guile, Dhalsim and Chun-Li appear on the selection screen with the right portraits and names. Which elements are in (cells and their order, cursor, name label, portrait, order-select strip, team-slot icon, colours per button, any selection voice), what each is drawn from, what the stage's red/green tests check, which proof level the owner uses, and what "done" means for this stage. When closed, run `/to-spec` on it.

_PT-BR:_

## Pergunta

A primeira etapa: Guile, Dhalsim e Chun-Li aparecem na tela de seleção com portraits e nomes certos. Quais elementos entram (células e sua ordem, cursor, nome, portrait, faixa da seleção de ordem, ícone de time, cores por botão, alguma voz de seleção), de onde cada um é desenhado, o que os testes red/green da etapa conferem, qual nível de prova o dono usa e o que significa "pronto" nesta etapa. Ao fechar, rodar `/to-spec` sobre ele.

## Resolution

Decided with the owner on 2026-11-23 and 2026-11-24, backed by [What the import tools need to fill IDs $31 and $32](01-what-slots-31-and-32-need.md), [Choose how the trio's names are lettered on the selection screen and in the match HUD](02-trio-name-lettering.md), [Choose how a Stage Playbook, its stage skill and the stage counts are written and kept](03-stage-playbook-format.md) and [Measure the trio's SVC victory portraits and KOF 2003's selection grid cells](10-victory-portraits-and-grid-cells.md).

1. **Cells, order and vertical layout (`$052A20`, `$9523`/`$9556`):**
   - **Row 11 (cells 33, 34, 35) sits immediately below the last row of common fighters (Row 10: K', Maxima, Whip) and before the hidden boss rows**, which shift down to Rows 12–13 (cells 36–41: Kusanagi, Adelheid, Mukai, Chizuru, Maki, second random).
   - **Order left to right in Row 11:** Guile (`$30`, col 0, `X = 132`), Dhalsim (`$31`, col 1, `X = 156`), Chun-Li (`$32`, col 2, `X = 180`), all at `Y_table = 38` (`Y_top = 208..223`).
   - **Grid vertical origin stays at `Y_top = 32` for this first Import Round:** Row 11 fits at `Y_top = 208..223` without moving `TIME COUNT` or the 33 original cells. If the first two Import Rounds succeed, the selection grid will be redesigned completely; until then, this minimal adaptation is used.
   - **Cursor navigation:** The normal (non-developer-mode) maximum row index at `$9523` and `$9556` rises from `10` to **`11`** (36 visible cells, `0`–`35`), so pressing Down from Row 10 lands directly on the trio and pressing Down from Row 11 wraps to Row 0 without needing `BIOS_DEVMODE`. The upper cell-index bounds at `$95DA` and `$95E1` cover the shifted boss rows. The imported-cells on/off switch and the Random cell rule (drawing from the 32 original fighters) from guile-adelheid ticket 07 stay in place.

2. **Center grid cell thumbnails (`24×16` px each in `BACK DIR` `$012F52`):**
   - Reversing guile-adelheid ticket 07's deferral, Row 11 receives **`24×16` px grid thumbnails** in KOF 2003's two overlapping `BACK OBJ` background tilemaps: sub-ID `2` (`$013098`, `X = 124, Y = 32`, map `$12` at `$2DD328` extended from `5×11` to `5×12` tiles) and sub-ID `3` (`$0130DA`, `X = 148, Y = 32`, map `$13` at `$2DD408` extended from `2×11` to `2×12` tiles).
   - **Pixel and tile anatomy ([research 10](10-victory-portraits-and-grid-cells.md) §2.2):** Each `24×16` px cell spans `1.5` horizontal tiles (`16` px in its left tile + `8` px in pixel columns `x = 0..7` / `c1,c2` bytes `32..63` of its right half-tile, while `x = 8..15` / bytes `0..31` are colour `0` transparent so the `X = 148` middle chain overlays cleanly), with a `1` px border in **colour index `15` (`$F`)** around a **`22×14` px inner face window**.
   - **Art source:** A **`22×14` px head crop from each fighter's in-match standing idle Frame 0 sprite** ([research 10](10-victory-portraits-and-grid-cells.md) §3.2), matching the visual style of KOF 2003's 33 original cells. Uses **6 new C-ROM tiles** (`2` per fighter) and stage-`$11` palette slots **`229`, `230`, `231` (`$E5`–`$E7` at `$060FB4`–`$060FB9` in `$060DEA`, automatically faded in by `BACK DIR` `$014398`)**.

3. **Large selection portrait (`7×8` tiles, `112×128` px) and order-select strip (`2×7` tiles, `32×112` px):**
   - **Art source:** Cropped from **SVC Chaos's post-match victory screen illustration** (Table 40 at `$071418`, Step 1 held pose, SVC Graphics Pair 3, natively `8` tiles = `128` px tall across two overlaid sprite layers), replacing the smaller `80×96` px pre-fight dialogue face (and fixing the earlier 8×8 vs 16×16 tile-size bug, empty installer in `presentation_assets.py`, Group `$2C` collisions and palette collision).
   - **Verified crop windows ([research 10](10-victory-portraits-and-grid-cells.md) §1.3):**
     - **Guile (`$30`, SVC `$13`):** Portrait = `Cols 3..9` (`X_rel = 48..159`) of L1 (`13×8`, `$3ED69C`) + `Cols 0..6` of L2 (`9×6`, `$3ED738`, `dx = +50` px); Order strip = `Cols 4..5` (`X_rel = 64..95`, rows `0..6`) of L1 + `Cols 1..2` of L2.
     - **Dhalsim (`$31`, SVC `$14`):** Portrait = `Cols 3..9` (`X_rel = 48..159`) of L1 (`15×8`, `$3ED75A`) + `Cols 0..6` of L2 (`9×8`, `$3ED772`, `dx = +55` px); Order strip = `Cols 5..6` (`X_rel = 80..111`, rows `0..6`) of L1 + `Cols 2..3` of L2.
     - **Chun-Li (`$32`, SVC `$12`):** Portrait = `Cols 4..10` (`X_rel = 64..175`) of L1 (`11×8`, `$3ED5AC`) + `Cols 1..7` of L2 (`8×8`, `$3ED630`, `dx = +39` px); Order strip = `Cols 6..7` (`X_rel = 96..127`, rows `0..6`) of L1 + `Cols 4..5` of L2.
   - **Sub-tile layer alignment:** Because SVC's L2 sits at `dx = +50, +55, +39` px (`dx mod 16 = 2, 7, 7` px) over L1 while KOF 2003's Group `$2C` multi-layer frame shares one origin (`X = 6, Y = 32`), the build tool shifts/packs the cropped L2 pixels onto the aligned `7×8` (`112×128` px) and `2×7` (`32×112` px) tile grids in the Added Space (`$80000+`).

4. **Team-slot icon (`1/2/3` picked member boxes at `Y = 160`):**
   - **Art source:** Each fighter's true **`32×32` px (`2×2`-tile) selection grid icon from SVC Chaos** (tilemap `$2AFCA0` in SVC Graphics Pair 0; [research 10](10-victory-portraits-and-grid-cells.md) §3.1 showed `$6CD96` was the SVC cursor):
     - **Guile (`$30`, SVC `$13`):** tiles `$0C219, $0C21A, $0C225, $0C226`, palette `$26C3` (`$5AFD98`).
     - **Dhalsim (`$31`, SVC `$14`):** tiles `$0C201, $0C202, $0C20D, $0C20E`, palette `$26C2` (`$5AFD78`).
     - **Chun-Li (`$32`, SVC `$12`):** tiles `$0C1FF, $0C200, $0C20B, $0C20C`, palette `$26C0` (`$5AFD38`).
   - Placed in KOF 2003's `3×2`-tile (`48×32` px) team-slot boxes (`X = 12/48/84` P1, `X = 274/238/202` P2, `Y = 160`) with column 0 empty (`masks = [0x00, 0x03, 0x03]`).

5. **Name label (`7×1` tiles, `112×16` px at `X = 12, Y = 145`, palette `19`):**
   - Spelt `GUILE`, `DHALSIM`, `CHUN-LI` from the selection-label **Name Alphabet** built once from KOF 2003's Group `$2C` name labels (`$1B`–`$3F`), plus the drawn hyphen glyph in the same style ([ticket 02](02-trio-name-lettering.md)).

6. **Group `$2C` per-family lookup tables ([ticket 01](01-what-slots-31-and-32-need.md)):**
   - Replace the colliding `ID + offset` / presentation-map lookups at the selection and order art sites with **four 64-entry word tables** (name label, large portrait, team-slot icon, order-select strip) pointing to new animation entries (`>= 512`) in a relocated Group `$2C` directory in free banked space (up to the `1,024`-entry cap at `$10758`).

7. **Palettes and button colours (`$001080`, `$060DEA`, `$060FEA`):**
   - Buttons **A, B, C, D** set the 2 colour bits in the team byte (`$107D0C`/`$107D0F`: `A = 00, B = 10, C = 01, D = 11`) for the fighter's in-match palettes.
   - Following KOF 2003's native rule, the selection portrait and order-select strip always use the default (**A/C**) victory illustration palette pair (`$23EC`/`$23ED` Guile, `$23F0`/`$23F1` Dhalsim, `$23E8`/`$23E9` Chun-Li at `$5A9938+`).
   - Avoiding the collision with original team-slot icons at slots `102`–`138` (`$66`–`$8A`) in Character Select (`stage_id = $11`, table `$060DEA`), palettes use verified free (`0000`) stage-table entries installed in `PALETTE_BANK` (`file $100000 + pal_id·32`):
     - **Large portraits (`$060DEA`):** slots **`140`–`145` (`$8C`–`$91` at `$060F02`–`$060F0D`)** — Guile `140`/`141`, Dhalsim `142`/`143`, Chun-Li `144`/`145` (stored in byte 0 of each portrait layer's frame record).
     - **Team-slot icons (`$060DEA`):** slots **`150`–`152` (`102+ID` = `$96`–`$98` at `$060F16`–`$060F1B`)** — Guile `150`, Dhalsim `151`, Chun-Li `152`.
     - **Row-11 grid cells (`$060DEA`):** slots **`229`–`231` (`$E5`–`$E7` at `$060FB4`–`$060FB9`)** — Guile `229`, Dhalsim `230`, Chun-Li `231`.
     - **Order-select strips (`$060FEA`, `stage_id = $12`):** slots **`116`–`121` (`20+2·ID` = `$74`–`$79` at `$0610D2`–`$0610DD`)** — Guile `116`/`117`, Dhalsim `118`/`119`, Chun-Li `120`/`121`.

8. **Selection sound:**
   - Native KOF 2003 UI sound effects only (cursor movement and pick confirmation); zero VROM pages or M1 rows spent on selection.

9. **Red/green automated test battery:**
   - Cell table at `$052A20` holds Row 11 (`cells 33..35` = `$30, $31, $32` at `X = 132, 156, 180, Y_table = 38`) before the shifted boss rows (`36..41`), with normal row wrap at `$9523`/`$9556` = `11` and updated upper bounds at `$95DA`/`$95E1`.
   - `BACK DIR` `$012F52` maps `$12` (`5×12`) and `$13` (`2×12`) include Row 11's 6 new C-ROM tiles with colour-`15` 1 px borders, transparent right-half overlay bytes `0..31`, and palette attributes `229`–`231`.
   - Group `$2C` per-family word tables map `$30`–`$32` to valid animations (`>= 512`) in the relocated Group `$2C` directory for name, portrait, icon and strip, while `$00`–`$24` preserve their original indices.
   - Frame records for all three fighters have valid Format 1 / 8 / 10 layouts, Added Space tile indices (`$80000+`), and palette bytes (`19` name, `140`–`145` portrait, `150`–`152` icon, `116`–`121` strip).
   - Name Alphabet renders `GUILE`, `DHALSIM`, `CHUN-LI` (with drawn hyphen) in `7×1` tiles.
   - Stage palette tables `$060DEA` and `$060FEA` reference valid non-zero RGB555 palettes in `PALETTE_BANK`.
   - Shared-install and per-ID (`--id 0x30`, `0x31`, `0x32`) tools are idempotent and pass all unit/ROM tests.

10. **Owner proof level:**
    - **Automated screenshots only** (captured from MAME / native player runs), showing: (a) the 12-row center grid with Row 11's three `24×16` cells above the hidden boss rows; (b) P1 and P2 cursor hovering and picking Guile (`$30`), Dhalsim (`$31`) and Chun-Li (`$32`) with their `112×128` victory-cropped large portraits, `GUILE` / `DHALSIM` / `CHUN-LI` name labels, and `1/2/3` team-slot icons; and (c) the Order Select screen displaying all three `32×112` order-select strips.

11. **Definition of done:**
    - All three fighters selectable on P1 and P2 in Row 11 with A/B/C/D colour bits; all visual assets (grid cells, large portraits, name labels, team-slot icons, order strips) aligned and verified by automated screenshots; 100% red/green test battery passing; and the Stage Playbook (`docs/playbooks/selection.md`), stage skill (`.agents/skills/import-stage-selection/SKILL.md`), fighter declarations (`docs/fighters/guile.md`, `dhalsim.md`, `chunli.md`) and four stage counts (`docs/playbooks/stage-counts.md`) written and approved by the owner.

_PT-BR:_

## Resolução

Decidido com o dono em 23/11/2026 e 24/11/2026, apoiado nos tickets [01](01-what-slots-31-and-32-need.md), [02](02-trio-name-lettering.md), [03](03-stage-playbook-format.md) e na [pesquisa 10](10-victory-portraits-and-grid-cells.md).

1. **Células, ordem e posição vertical (`$052A20`, `$9523`/`$9556`):**
   - **A Linha 11 (células 33, 34, 35) entra logo abaixo da última linha de lutadores comuns (Linha 10: K', Maxima, Whip) e antes das linhas ocultas dos chefes**, que descem para as Linhas 12–13 (células 36–41).
   - **Ordem na Linha 11:** Guile (`$30`, col 0, `X = 132`), Dhalsim (`$31`, col 1, `X = 156`), Chun-Li (`$32`, col 2, `X = 180`), em `Y_table = 38` (`Y_top = 208..223`).
   - **Origem Y da grade mantida em `Y_top = 32` nesta 1ª rodada:** a Linha 11 cabe em `Y_top = 208..223` sem mexer no `TIME COUNT` nem nas 33 células originais (se os dois primeiros trios derem certo, a grade será refeita por completo depois).
   - **Cursor:** o limite de linha normal em `$9523`/`$9556` sobe de `10` para **`11`** (36 células visíveis, `0`–`35`), alcançando o trio sem modo desenvolvedor; os limites superiores em `$95DA`/`$95E1` cobrem as linhas deslocadas dos chefes. Mantidos o interruptor liga/desliga e a célula aleatória entre os 32 originais (ticket 07 do mapa guile-adelheid).

2. **Miniaturas das células da grade central (`24×16` px em `BACK DIR` `$012F52`):**
   - A Linha 11 ganha miniaturas de **`24×16` px** nos dois mapas `BACK OBJ` sobrepostos: sub-ID `2` (`$013098`, `X = 124, Y = 32`, mapa `$12` em `$2DD328` ampliado de `5×11` para `5×12` tiles) e sub-ID `3` (`$0130DA`, `X = 148, Y = 32`, mapa `$13` em `$2DD408` ampliado de `2×11` para `2×12` tiles).
   - Cada célula ocupa `1,5` tile com borda de `1` px na **cor `15` (`$F`)** e janela interna de **`22×14` px**, preenchida com um **recorte da cabeça do quadro 0 da pose parada em luta** ([pesquisa 10](10-victory-portraits-and-grid-cells.md) §3.2), usando **6 novos tiles C-ROM** (`2` por lutador) e as paletas livres **`229`–`231` (`$E5`–`$E7` em `$060FB4`–`$060FB9` de `$060DEA`)**.

3. **Retrato grande (`7×8` tiles, `112×128` px) e faixa da seleção de ordem (`2×7` tiles, `32×112` px):**
   - Recortados da **ilustração da tela de vitória pós-luta do SVC Chaos** (Tabela 40 em `$071418`, Passo 1, Par Gráfico 3, `8` tiles = `128` px de altura nativa em 2 camadas), com as janelas verificadas na [pesquisa 10](10-victory-portraits-and-grid-cells.md) §1.3 (Guile `Cols 3..9` L1 / `0..6` L2 no retrato e `4..5` L1 / `1..2` L2 na faixa; Dhalsim `Cols 3..9` L1 / `0..6` L2 e `5..6` L1 / `2..3` L2; Chun-Li `Cols 4..10` L1 / `1..7` L2 e `6..7` L1 / `4..5` L2), alinhando o deslocamento sub-tile `dx` da Camada 2 (`+50, +55, +39` px) ao gravar os tiles no Espaço Acrescentado (`$80000+`).

4. **Ícone da vaga do time (caixas `1/2/3` em `Y = 160`):**
   - Usa o verdadeiro **ícone `32×32` px (`2×2` tiles) da grade de seleção do SVC Chaos** em `$2AFCA0` (Par Gráfico 0: Guile `$0C219`–`$0C226` paleta `$26C3`; Dhalsim `$0C201`–`$0C20E` paleta `$26C2`; Chun-Li `$0C1FF`–`$0C20C` paleta `$26C0`), posicionado nas caixas `3×2` (`48×32` px) do KOF 2003 com a coluna 0 vazia (`[0x00, 0x03, 0x03]`).

5. **Nome sob o retrato (`7×1` tiles, `112×16` px em `X = 12, Y = 145`, paleta `19`):**
   - `GUILE`, `DHALSIM` e `CHUN-LI` montados a partir do **Alfabeto de nomes** extraído uma vez do Grupo `$2C` do KOF 2003 (`$1B`–`$3F`), mais o glifo do hífen desenhado no mesmo estilo ([ticket 02](02-trio-name-lettering.md)).

6. **Tabelas de busca por família no Grupo `$2C` ([ticket 01](01-what-slots-31-and-32-need.md)):**
   - Quatro tabelas de 64 words (nome, retrato, ícone de time e faixa de ordem) substituem `ID + deslocamento` e apontam `$30`–`$32` para entradas novas (`>= 512`) numa cópia realocada do diretório do Grupo `$2C` em espaço com banco livre.

7. **Paletas e cores por botão (`$001080`, `$060DEA`, `$060FEA`):**
   - Os botões **A, B, C, D** gravam os 2 bits de cor no byte do time (`$107D0C`/`$107D0F`) para a luta, enquanto o retrato da seleção e a faixa de ordem usam sempre o par de paletas titular (**A/C**) da ilustração de vitória do SVC (`$23EC`/`$23ED` Guile, `$23F0`/`$23F1` Dhalsim, `$23E8`/`$23E9` Chun-Li), seguindo a regra nativa do KOF 2003.
   - Sem colidir com os ícones originais em `102`–`138` de `$060DEA`, os slots livres usados são: **retratos grandes em `140`–`145` (`$8C`–`$91`)**, **ícones de vaga do time em `150`–`152` (`102+ID` = `$96`–`$98`)**, **células da Linha 11 em `229`–`231` (`$E5`–`$E7`)**, e **faixas da seleção de ordem em `116`–`121` (`20+2·ID` = `$74`–`$79` em `$060FEA`)**, todos instalados em `PALETTE_BANK` (`$100000 + id·32`).

8. **Som na seleção:** apenas os efeitos sonoros nativos de interface do KOF 2003 (bip do cursor e confirmação); zero gasto de VROM ou linhas M1.

9. **Bateria de testes red/green, nível de prova e critério de pronto:**
   - **Testes red/green:** conferem a tabela de células em `$052A20` (Linha 11 em `33..35`, chefes em `36..41`, limites `$9523`/`$9556` = `11`), os mapas `BACK DIR` `$12`/`$13` (`5×12` e `2×12` com os 6 novos tiles e paletas `229`–`231`), as 4 tabelas do Grupo `$2C` (`>= 512`), os registros Formato 1/8/10 no Espaço Acrescentado (`$80000+`), a escrita do Alfabeto de nomes (`GUILE`, `DHALSIM`, `CHUN-LI`), as tabelas de paletas `$060DEA`/`$060FEA` e a execução idempotente das ferramentas com `--id 0x30`, `0x31`, `0x32`.
   - **Prova do dono:** **apenas screenshots automáticos** mostrando a grade de 12 linhas com as 3 células `24×16` da Linha 11, o cursor e a escolha em P1/P2 de Guile, Dhalsim e Chun-Li (retrato `112×128`, nome e ícone nas caixas `1/2/3`) e a tela de seleção de ordem com as três faixas `32×112`.
   - **Pronto (Done):** trio selecionável em P1 e P2 na Linha 11 com cores A/B/C/D, arte e paletas alinhadas nos screenshots automáticos, 100% dos testes red/green verdes, e Roteiro da etapa (`docs/playbooks/selection.md`), skill (`.agents/skills/import-stage-selection/SKILL.md`), Declarações dos lutadores (`docs/fighters/<fighter>.md`) e contagens (`docs/playbooks/stage-counts.md`) documentados e aprovados.
