---
title: "Guile (Slot $30) selection presentation assets and Fighter Declaration"
triage: ready-for-agent
---

# 04 Guile (Slot $30) selection presentation assets and Fighter Declaration

[Parent specification](../spec.md)

## What to build

Implement the complete selection presentation assets for Guile (Slot `$30`, SVC Table 19) using parameterized tooling (`--id 0x30`):
1. Center grid `24×16` px thumbnail in `BACK DIR` `$012F52` (sub-ID 2 map `$12`, column 0 of Row 11) using a head crop of standing idle Frame 0, 2 Added Space tiles, and free palette slot `229` in `$060DEA`.
2. Large selection portrait (`7×8` tiles, `112×128` px) and order-select strip (`2×7` tiles, `32×112` px) cropped from SVC Table 40 (`Cols 3..9` L1, `Cols 0..6` L2 with `dx = +50` px shift packing into Added Space), using default A/C illustration palettes mapped to free slots `140`/`141` in `$060DEA` and `116`/`117` in `$060FEA`.
3. Picked team-slot icon (`32×32` px) from SVC tilemap `$2AFCA0` (`$0C219`–`$0C226`, palette `$26C3`) positioned in `3×2`-tile team boxes (`Y = 160`) using free palette slot `150` in `$060DEA`.
4. Selection name label `GUILE` mapped via the Group `$2C` lookup table.
5. Create Guile's centralized Fighter Declaration at `docs/fighters/guile.md` recording all selection stage parameters.

_PT-BR: Implementar os ativos completos de apresentação de seleção para o Guile (Slot `$30`, Tabela 19 do SVC) usando ferramentas parametrizadas (`--id 0x30`): miniatura `24×16` px na grade central (mapa `$12` de `BACK DIR`, coluna 0 da Linha 11) com recorte da cabeça da pose parada, 2 tiles no Espaço acrescentado e paleta livre `229` em `$060DEA`; retrato grande `7×8` e faixa de ordem `2×7` recortados da Tabela 40 do SVC com compactação sub-tile `dx = +50` px no Espaço acrescentado e paletas livres `140`/`141` em `$060DEA` e `116`/`117` em `$060FEA`; ícone de time `32×32` px do tilemap `$2AFCA0` do SVC na caixa `3×2` com paleta livre `150` em `$060DEA`; etiqueta de nome `GUILE`; e criação da Declaração do lutador em `docs/fighters/guile.md`._

## Blocked by

- [01 Selection grid layout, navigation bounds and boss shift](01-selection-grid-and-navigation.md)
- [02 Group $2C lookup tables and relocated banked directory](02-group-2c-lookup-tables.md)
- [03 KOF 2003 Name Alphabet and hyphen glyph generator](03-name-alphabet-and-hyphen.md)

## Acceptance criteria

- [ ] Row 11 col 0 displays Guile's `24×16` px thumbnail with 1 px colour-15 border and palette `229`.
- [ ] Hovering over Slot `$30` displays Guile's `112×128` px victory-cropped portrait on P1 and P2 without layer tearing or distortion.
- [ ] Name label `GUILE` displays at `X = 12, Y = 145` (palette 19).
- [ ] Picking Slot `$30` displays Guile's genuine `32×32` px SVC icon in team boxes `1/2/3` with palette `150`.
- [ ] Order Select displays Guile's `32×112` px order strip with palettes `116`/`117`.
- [ ] Fighter Declaration initiated at `docs/fighters/guile.md` detailing tiles, crop offsets, and palette entries.
- [ ] Pytest unit test battery passes for Guile's selection ROM assets and tool idempotence.

_PT-BR:_

- _[ ] Linha 11 col 0 exibe a miniatura `24×16` px do Guile com borda de 1 px na cor 15 e paleta `229`._
- _[ ] Posicionar o cursor no Slot `$30` exibe o retrato `112×128` px do Guile em P1 e P2 sem rasgos na sobreposição das camadas._
- _[ ] Rótulo de nome `GUILE` aparece em `X = 12, Y = 145` (paleta 19)._
- _[ ] Escolher o Slot `$30` exibe o ícone genuíno `32×32` px do SVC nas caixas `1/2/3` com a paleta `150`._
- _[ ] Tela de ordem exibe a faixa de `32×112` px do Guile com as paletas `116`/`117`._
- _[ ] Declaração do lutador iniciada em `docs/fighters/guile.md` com tiles, janelas de recorte e paletas._
- _[ ] Bateria de testes pytest passa conferindo os ativos de seleção do Guile na ROM e a idempotência da ferramenta._
