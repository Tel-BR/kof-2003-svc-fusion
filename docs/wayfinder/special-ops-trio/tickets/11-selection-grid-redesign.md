---
id: "11"
title: "Redesign the character selection screen with T-layout for imported teams"
label: wayfinder:task
mode: HITL
status: closed
assignee: claude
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

## Resolution / Resolução

**Decided with the owner on 2026-12-03, in Brazilian Portuguese, with a clickable grilling session over the owner's edited layout spreadsheet. Ready for `/to-spec`. The exact offsets and 68000 routines the Question asks for are NOT answered here: they are facts to verify, listed under "Facts the spec must verify".**

**Layout (supersedes the 2026-11-24 T-layout drawing).** The owner redrew the screen on a 4 px grid (`Layout em T`, positions faithful, looks not). Everything below is the owner's layout in pixels, rounded to 4 px; the spec pins exact values by measuring the active Rehearsal. Neo Geo screen `320×224`, cell `24×16`.

- **Center column:** `X 124/148/172`, rows 0–10 from `Y 16` (`+16` per row), exactly as ticket 07's already approved "grid up 16 px". **Row 11 (`Y 192`) becomes the secret row:** Adelheid, Chizuru, Kusanagi, selectable by default. **Mukai** is a 13th row at `Y 224` (off-screen), reached by pressing Down on Chizuru's cell; Up returns. Vertical wrap of the center ignores Mukai.
- **Left wing:** row 0 (`Y 16`) Shoto trio Ryu, Ken, Dan at `X 20/44/68` plus solo cell Akuma at `X 96`; row 1 (`Y 32`) Special Operations Guile, Dhalsim, Chun-Li at `X 20/44/68` plus a reserved empty solo cell at `X 96`.
- **Right wing:** row 0 Shadaloo Sagat, Vega, Balrog at `X 228/252/276` plus solo cell M. Bison at `X 200`; row 1 a trio still to be defined at `X 228/252/276` plus a reserved empty solo cell at `X 200`. Margins are symmetric (20 px) and the gap between neighbouring blocks is 4 px.
- **Base UI moved down to make room:** large portraits `Y 48–159` (left `X 12`, right mirrored from `X 202`, visible window `106×112`); fighter names `Y 160–175`; team boxes `Y 176–207` (left `X 12/48/84`, right `X 200/236/272`, order 3-2-1); `SELECT TEAM LEADER/MEMBER` text `Y 208–215`; `TIME COUNT` `X 132–191`, `Y 208–223`; `CREDIT` `X 232–287`, `Y 216–223`; top line and mini texts unchanged. **The thin bottom line is removed** (no room). The `PLAYER 1/2` frame is shrunk to a `P1`/`P2` label `28×16` laid over the portrait's inner top corner (`X 92–119` and `X 200–227`, `Y 48–63`).
- **Checked by calculation:** no two elements overlap except those labels over the portraits. The grid has 16 fighter cells (12 trio cells + 4 solo cells); 11 are named today (Ryu, Ken, Dan, Guile, Dhalsim, Chun-Li, Sagat, Vega, Balrog, Akuma, M. Bison) and 5 are open (the undefined trio and 2 solo cells). Filling all 16 exceeds the 15-ID ceiling (`$30`–`$3E`) of guile-adelheid ticket 06 by one, so an ID decision is due before the last slot is filled.

**Roster changes against the 2026-11-24 idea and the drafts:** Sagat moves to Shadaloo (Sagat, Vega, Balrog); M. Bison and Akuma become solo cells; Zero leaves the first formation; the Extreme Fighters trio is dissolved and its row is "to define". Left-wing rows are swapped against the idea (Shoto on row 0, Special Ops on row 1). `docs/ideas/svc-team-drafts.md` is marked as needing revision.

**Rules.**

1. **Cursor:** on rows 0–1 the cursor moves through an **11-column ring** (wing, solo cell, center, solo cell, wing; empty cells skipped, the wing edge wraps to the opposite wing). Rows 2–11 keep the original 3-column wrap. Up/Down between rows 0 and 1 wraps inside a wing column.
2. **Empty cells** (the two reserved ones, the undefined trio, and any trio not yet imported, such as the Shoto row before the second Import Round) are **invisible and skipped** by the cursor.
3. **Solo cells** (Akuma, M. Bison) use the boss rule: the fighter ends team selection and fights alone, with the kept `336` life. _Assumption confirmed by the owner._
4. **Fighter IDs follow import order** (`$30` Guile, `$31` Dhalsim, `$32` Chun-Li, then the Shotos `$33`…), no holes, as guile-adelheid ticket 06 already says. The owner delegated this choice; the idea's fixed per-team ID blocks (`$33–35` Shadaloo, `$36–38` Shoto, `$39–3B` Extreme) are dropped. Screen position comes from the cell table, not from the ID.
5. **Start on Chizuru selects Maki** as an experiment: the cell's icon is mirrored while Maki is armed. It has its own test. If Start already has another meaning on this screen (for example P2 joining), it becomes a separate ticket instead of blocking the grid.

**Implementation order (owner, 2026-12-03).** Everything starts only after the Special Operations milestone (all Import Stages of the first Import Round) and before the Shotos are imported:
1. Move the base UI down 16 px and shrink the `PLAYER` frame (needs no new fighter).
2. Secret row 11 (Adelheid, Chizuru, Kusanagi) plus off-screen Mukai; this replaces the trio's temporary Row 11 from ticket 07, so the trio's cell table entries move to the wing in step 3.
3. Special Operations wing on row 1 with the 11-column ring.
4. After the Shotos are imported: Shoto row and Akuma solo cell.
5. Start-to-Maki experiment.
Shadaloo, M. Bison and the undefined trio come when those fighters are imported.

**Facts the spec must verify (not known yet).** Whether the `PLAYER` frame is baked into the background tilemaps or a separate object; the exact tilemap and sprite offsets for the `+16 px` shift (`BACK DIR $012F52`, cell table `$052A20`); how the cursor bounds (`$9523`/`$9556`, `$95DA`/`$95E1`) generalise from 3 to 11 columns; the real position of Mukai and of the hidden rows today; what Start does on this screen; and the exact `P2` portrait mirror. Test battery to design in the spec, red/green: every cell reachable and returning to its start (ring and wraps), empty cells skipped, no overlap between elements, ID-to-cell table matches import order, Mukai and Maki reachable, plus a screenshot per step for owner proof.

_PT-BR:_

## Resolução

**Decidido com o dono em 03/12/2026, em português do Brasil, em sessão clicável sobre a planilha editada por ele. Pronto para `/to-spec`. Os deslocamentos exatos e as rotinas 68000 que a Pergunta pede NÃO são respondidos aqui: são fatos a verificar, listados em "Fatos que a spec precisa verificar".**

**Disposição (substitui o desenho em T de 24/11/2026).** O dono redesenhou a tela em grade de 4 px (`Layout em T`, posições fiéis, aparência não). Tudo abaixo é a disposição dele em pixels, arredondada a 4 px; a spec fixa os valores exatos medindo o Ensaio atual. Tela Neo Geo `320×224`, célula `24×16`.

- **Coluna central:** `X 124/148/172`, linhas 0–10 a partir de `Y 16` (`+16` por linha), como na "grade 16 px acima" já aprovada no ticket 07. **A linha 11 (`Y 192`) vira a linha secreta:** Adelheid, Chizuru, Kusanagi, selecionáveis por padrão. **Mukai** é uma 13ª linha em `Y 224` (fora da tela), alcançada apertando para baixo na célula da Chizuru; para cima volta. A volta vertical do centro ignora o Mukai.
- **Asa esquerda:** linha 0 (`Y 16`) trio Shoto Ryu, Ken, Dan em `X 20/44/68` mais a célula solo Akuma em `X 96`; linha 1 (`Y 32`) Operações Especiais Guile, Dhalsim, Chun-Li em `X 20/44/68` mais uma célula solo reservada vazia em `X 96`.
- **Asa direita:** linha 0 Shadaloo Sagat, Vega, Balrog em `X 228/252/276` mais a célula solo M. Bison em `X 200`; linha 1 um trio ainda a definir em `X 228/252/276` mais uma célula solo reservada vazia em `X 200`. As margens são simétricas (20 px) e o vão entre blocos vizinhos é de 4 px.
- **Interface base desceu para abrir espaço:** retratos grandes `Y 48–159` (esquerdo `X 12`, direito espelhado a partir de `X 202`, janela visível `106×112`); nomes `Y 160–175`; caixas de time `Y 176–207` (esquerda `X 12/48/84`, direita `X 200/236/272`, ordem 3-2-1); texto `SELECT TEAM LEADER/MEMBER` `Y 208–215`; `TIME COUNT` `X 132–191`, `Y 208–223`; `CREDIT` `X 232–287`, `Y 216–223`; linha superior e textos mini sem mudança. **A linha fina inferior foi eliminada** (sem espaço). A moldura `PLAYER 1/2` encolhe para um rótulo `P1`/`P2` de `28×16` sobre o canto superior interno do retrato (`X 92–119` e `X 200–227`, `Y 48–63`).
- **Conferido por cálculo:** nenhum par de elementos se sobrepõe, exceto esses rótulos sobre os retratos. A grade tem 16 células de lutador (12 de trio + 4 solo); 11 já têm nome (Ryu, Ken, Dan, Guile, Dhalsim, Chun-Li, Sagat, Vega, Balrog, Akuma, M. Bison) e 5 estão abertas (o trio indefinido e 2 células solo). Preencher as 16 passa em 1 o teto de 15 IDs (`$30`–`$3E`) do ticket 06 do mapa guile-adelheid, então falta uma decisão de IDs antes da última vaga.

**Mudanças de elenco contra a ideia de 24/11 e os rascunhos:** Sagat vai para a Shadaloo (Sagat, Vega, Balrog); M. Bison e Akuma viram células solo; Zero sai da primeira formação; o trio Lutadores Extremos se desfaz e a linha fica "a definir". As linhas da asa esquerda trocaram de lugar em relação à ideia (Shoto na linha 0, Operações Especiais na linha 1). O `docs/ideas/svc-team-drafts.md` foi marcado como precisando de revisão.

**Regras.**

1. **Cursor:** nas linhas 0–1 o cursor anda por um **anel de 11 colunas** (asa, célula solo, centro, célula solo, asa; células vazias puladas, a borda da asa dá a volta para a asa oposta). As linhas 2–11 mantêm a volta original de 3 colunas. Cima/baixo entre as linhas 0 e 1 dá a volta dentro da coluna da asa.
2. **Células vazias** (as duas reservadas, o trio indefinido e qualquer trio ainda não importado, como a linha dos Shotos antes da segunda rodada) ficam **invisíveis e puladas** pelo cursor.
3. **Células solo** (Akuma, M. Bison) usam a regra de chefe: o lutador encerra a seleção de time e luta sozinho, com a vida `336` mantida. _Suposição confirmada pelo dono._
4. **IDs seguem a ordem de importação** (`$30` Guile, `$31` Dhalsim, `$32` Chun-Li, depois os Shotos `$33`…), sem buracos, como o ticket 06 do mapa guile-adelheid já diz. O dono delegou a escolha; os blocos fixos de IDs por time da ideia (`$33–35` Shadaloo, `$36–38` Shoto, `$39–3B` Extremos) caem. A posição na tela vem da tabela de células, não do ID.
5. **Start na Chizuru seleciona a Maki** como experimento: o ícone da célula é espelhado enquanto a Maki está armada. Tem teste próprio. Se o Start já tiver outro significado nesta tela (por exemplo, o P2 entrar na partida), vira um ticket separado em vez de travar a grade.

**Ordem de implantação (dono, 03/12/2026).** Tudo começa só depois do marco de Operações Especiais (todas as etapas de importação da primeira rodada) e antes de importar os Shotos:
1. Descer a interface base 16 px e encolher a moldura `PLAYER` (não precisa de lutador novo).
2. Linha secreta 11 (Adelheid, Chizuru, Kusanagi) mais Mukai fora da tela; isso substitui a Linha 11 provisória do trio do ticket 07, então as entradas do trio na tabela de células vão para a asa na etapa 3.
3. Asa Operações Especiais na linha 1 com o anel de 11 colunas.
4. Depois de importar os Shotos: linha Shoto e célula solo do Akuma.
5. Experimento do Start virando Maki.
Shadaloo, M. Bison e o trio indefinido vêm quando esses lutadores forem importados.

**Fatos que a spec precisa verificar (ainda desconhecidos).** Se a moldura `PLAYER` está embutida nos tilemaps de fundo ou é um objeto separado; os deslocamentos exatos de tilemap e sprites para o `+16 px` (`BACK DIR $012F52`, tabela de células `$052A20`); como os limites do cursor (`$9523`/`$9556`, `$95DA`/`$95E1`) se generalizam de 3 para 11 colunas; a posição real do Mukai e das linhas ocultas hoje; o que o Start faz nesta tela; e o espelho exato do retrato de `P2`. Bateria de testes a desenhar na spec, red/green: toda célula alcançável e voltando ao início (anel e voltas), células vazias puladas, nenhuma sobreposição entre elementos, tabela ID→célula igual à ordem de importação, Mukai e Maki alcançáveis, mais um print por etapa para prova do dono.

## Context and References / Contexto e Referências

- Layout and team order design: [`docs/ideas/selection-grid-t-layout.md`](../../../ideas/selection-grid-t-layout.md)
- Team rosters draft: [`docs/ideas/svc-team-drafts.md`](../../../ideas/svc-team-drafts.md)
- Preceding selection stage ticket: [`docs/wayfinder/special-ops-trio/tickets/07-selection-stage.md`](07-selection-stage.md)
- Selection grid cell measurements: [`docs/wayfinder/special-ops-trio/tickets/10-victory-portraits-and-grid-cells.md`](10-victory-portraits-and-grid-cells.md)
