---
title: "Chun-Li (Slot $32) selection presentation assets and Fighter Declaration"
triage: ready-for-agent
---

# 06 Chun-Li (Slot $32) selection presentation assets and Fighter Declaration

[Parent specification](../spec.md)

## What to build

Implement the complete selection presentation assets for Chun-Li (Slot `$32`, SVC Table 18) using parameterized tooling (`--id 0x32`):
1. Center grid `24×16` px thumbnail in `BACK DIR` `$012F52` (sub-ID 3 map `$13`, column 2 of Row 11) using a head crop of standing idle Frame 0, 2 Added Space tiles, and free palette slot `231` in `$060DEA`.
2. Large selection portrait (`7×8` tiles, `112×128` px) and order-select strip (`2×7` tiles, `32×112` px) cropped from SVC Table 40 (`Cols 4..10` L1, `Cols 1..7` L2 with `dx = +39` px shift packing into Added Space), using default A/C illustration palettes mapped to free slots `144`/`145` in `$060DEA` and `120`/`121` in `$060FEA`.
3. Picked team-slot icon (`32×32` px) from SVC tilemap `$2AFCA0` (`$0C1FF`–`$0C20C`, palette `$26C0`) positioned in `3×2`-tile team boxes (`Y = 160`) using free palette slot `152` in `$060DEA`.
4. Selection name label `CHUN-LI` (using the custom hyphen glyph) mapped via the Group `$2C` lookup table.
5. Create Chun-Li's centralized Fighter Declaration at `docs/fighters/chunli.md` recording all selection stage parameters.

_PT-BR: Implementar os ativos completos de apresentação de seleção para a Chun-Li (Slot `$32`, Tabela 18 do SVC) usando ferramentas parametrizadas (`--id 0x32`): miniatura `24×16` px na grade central (mapa `$13` de `BACK DIR`, coluna 2 da Linha 11) com recorte da cabeça da pose parada, 2 tiles no Espaço acrescentado e paleta livre `231` em `$060DEA`; retrato grande `7×8` e faixa de ordem `2×7` recortados da Tabela 40 do SVC com compactação sub-tile `dx = +39` px no Espaço acrescentado e paletas livres `144`/`145` em `$060DEA` e `120`/`121` em `$060FEA`; ícone de time `32×32` px do tilemap `$2AFCA0` do SVC na caixa `3×2` com paleta livre `152` em `$060DEA`; etiqueta de nome `CHUN-LI` (com o hífen desenhado); e criação da Declaração da lutadora em `docs/fighters/chunli.md`._

## Blocked by

- [01 Selection grid layout, navigation bounds and boss shift](01-selection-grid-and-navigation.md)
- [02 Group $2C lookup tables and relocated banked directory](02-group-2c-lookup-tables.md)
- [03 KOF 2003 Name Alphabet and hyphen glyph generator](03-name-alphabet-and-hyphen.md)

## Acceptance criteria

- [ ] Row 11 col 2 displays Chun-Li's `24×16` px thumbnail with 1 px colour-15 border and palette `231`.
- [ ] Hovering over Slot `$32` displays Chun-Li's `112×128` px victory-cropped portrait on P1 and P2 without layer tearing or distortion.
- [ ] Name label `CHUN-LI` displays at `X = 12, Y = 145` with authentic hyphen (palette 19).
- [ ] Picking Slot `$32` displays Chun-Li's genuine `32×32` px SVC icon in team boxes `1/2/3` with palette `152`.
- [ ] Order Select displays Chun-Li's `32×112` px order strip with palettes `120`/`121`.
- [ ] Fighter Declaration initiated at `docs/fighters/chunli.md` detailing tiles, crop offsets, and palette entries.
- [ ] Pytest unit test battery passes for Chun-Li's selection ROM assets and tool idempotence.

_PT-BR:_

- _[ ] Linha 11 col 2 exibe a miniatura `24×16` px da Chun-Li com borda de 1 px na cor 15 e paleta `231`._
- _[ ] Posicionar o cursor no Slot `$32` exibe o retrato `112×128` px da Chun-Li em P1 e P2 sem rasgos na sobreposição das camadas._
- _[ ] Rótulo de nome `CHUN-LI` aparece em `X = 12, Y = 145` com o hífen autêntico (paleta 19)._
- _[ ] Escolher o Slot `$32` exibe o ícone genuíno `32×32` px do SVC nas caixas `1/2/3` com a paleta `152`._
- _[ ] Tela de ordem exibe a faixa de `32×112` px da Chun-Li com as paletas `120`/`121`._
- _[ ] Declaração da lutadora iniciada em `docs/fighters/chunli.md` com tiles, janelas de recorte e paletas._
- _[ ] Bateria de testes pytest passa conferindo os ativos de seleção da Chun-Li na ROM e a idempotência da ferramenta._
