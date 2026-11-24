---
title: "Dhalsim (Slot $31) selection presentation assets and Fighter Declaration"
triage: ready-for-agent
---

# 05 Dhalsim (Slot $31) selection presentation assets and Fighter Declaration

[Parent specification](../spec.md)

> [!CAUTION]
> **CRITICAL DIRECTIVE: DO NOT REUSE LEGACY GUILE/HUGO PROTOTYPE CODE OR METHODS**
> All previous prototype methods from the Guile/Hugo phase (`presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, letter-splicing in `name_plate.py`, and `is_guile()` in `src/kof2003_hooks.c`) are **officially deprecated and strictly BANNED** (see [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md) and ADR 0005).
>
> **Strict Bans for this Ticket:**
> 1. **DO NOT copy patterns from `presentation_assets.py`**: Do NOT use `80×96` px dialogue face crops, cursor tiles, or colliding palette formula `28 + 2·ID`.
> 2. **DO NOT splice letters from other fighters' plates**: Use the declared KOF 2003 Name Alphabet from Ticket 03.
> 3. **DO NOT use Template Fighter logic, Ash Crimson wrappers, or tag-sniffing hooks**.
>
> All assets must be implemented cleanly from scratch using:
> - True SVC selection grid icon from tilemap `$2AFCA0` (`$0C201`–`$0C20E`, palette `$26C2`).
> - SVC post-match victory illustration Table 40 (`$071418`, Pair 3, L1 `15×8` at `$3ED75A`, L2 `9×8` at `$3ED772`, `dx = +55` px).
> - Verified free palette slots: `230` (grid cell), `142`/`143` (portrait), `151` (team icon), `118`/`119` (order strip).
> - The relocated Group `$2C` directory and lookup tables from Ticket 02.
>
> _PT-BR: **DIRETRIZ CRÍTICA: NÃO REUTILIZAR CÓDIGO OU MÉTODOS DO PROTÓTIPO LEGADO DE GUILE/HUGO**_
> _Todos os métodos de protótipo da fase anterior de Guile/Hugo (`presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, `name_plate.py` recorte e ganchos em C) estão **oficialmente descontinuados e terminantemente BANIDOS** (ver [docs/legacy/guile-hugo-prototypes-archival.md](../../../legacy/guile-hugo-prototypes-archival.md) e ADR 0005). Proibido usar moldes, fórmulas antigas de paleta (`28 + 2·ID`), recortes de diálogo ou de placas. Toda a implementação do Dhalsim deve ser feita do zero com os ativos autênticos catalogados na spec._

## What to build

Implement the complete selection presentation assets for Dhalsim (Slot `$31`, SVC Table 20) using parameterized tooling (`--id 0x31`):
1. Center grid `24×16` px thumbnail in `BACK DIR` `$012F52` (sub-ID 3 map `$13`, column 1 of Row 11) using a head crop of standing idle Frame 0, 2 Added Space tiles, and free palette slot `230` in `$060DEA`.
2. Large selection portrait (`7×8` tiles, `112×128` px) and order-select strip (`2×7` tiles, `32×112` px) cropped from SVC Table 40 (`Cols 3..9` L1, `Cols 0..6` L2 with `dx = +55` px shift packing into Added Space), using default A/C illustration palettes mapped to free slots `142`/`143` in `$060DEA` and `118`/`119` in `$060FEA`.
3. Picked team-slot icon (`32×32` px) from SVC tilemap `$2AFCA0` (`$0C201`–`$0C20E`, palette `$26C2`) positioned in `3×2`-tile team boxes (`Y = 160`) using free palette slot `151` in `$060DEA`.
4. Selection name label `DHALSIM` mapped via the Group `$2C` lookup table.
5. Create Dhalsim's centralized Fighter Declaration at `docs/fighters/dhalsim.md` recording all selection stage parameters.

_PT-BR: Implementar os ativos completos de apresentação de seleção para o Dhalsim (Slot `$31`, Tabela 20 do SVC) usando ferramentas parametrizadas (`--id 0x31`): miniatura `24×16` px na grade central (mapa `$13` de `BACK DIR`, coluna 1 da Linha 11) com recorte da cabeça da pose parada, 2 tiles no Espaço acrescentado e paleta livre `230` em `$060DEA`; retrato grande `7×8` e faixa de ordem `2×7` recortados da Tabela 40 do SVC com compactação sub-tile `dx = +55` px no Espaço acrescentado e paletas livres `142`/`143` em `$060DEA` e `118`/`119` em `$060FEA`; ícone de time `32×32` px do tilemap `$2AFCA0` do SVC na caixa `3×2` com paleta livre `151` em `$060DEA`; etiqueta de nome `DHALSIM`; e criação da Declaração do lutador em `docs/fighters/dhalsim.md`._

## Blocked by

- [01 Selection grid layout, navigation bounds and boss shift](01-selection-grid-and-navigation.md)
- [02 Group $2C lookup tables and relocated banked directory](02-group-2c-lookup-tables.md)
- [03 KOF 2003 Name Alphabet and hyphen glyph generator](03-name-alphabet-and-hyphen.md)

## Acceptance criteria

- [ ] Row 11 col 1 displays Dhalsim's `24×16` px thumbnail with 1 px colour-15 border and palette `230`.
- [ ] Hovering over Slot `$31` displays Dhalsim's `112×128` px victory-cropped portrait on P1 and P2 without layer tearing or distortion.
- [ ] Name label `DHALSIM` displays at `X = 12, Y = 145` (palette 19).
- [ ] Picking Slot `$31` displays Dhalsim's genuine `32×32` px SVC icon in team boxes `1/2/3` with palette `151`.
- [ ] Order Select displays Dhalsim's `32×112` px order strip with palettes `118`/`119`.
- [ ] Fighter Declaration initiated at `docs/fighters/dhalsim.md` detailing tiles, crop offsets, and palette entries.
- [ ] Pytest unit test battery passes for Dhalsim's selection ROM assets and tool idempotence.

_PT-BR:_

- _[ ] Linha 11 col 1 exibe a miniatura `24×16` px do Dhalsim com borda de 1 px na cor 15 e paleta `230`._
- _[ ] Posicionar o cursor no Slot `$31` exibe o retrato `112×128` px do Dhalsim em P1 e P2 sem rasgos na sobreposição das camadas._
- _[ ] Rótulo de nome `DHALSIM` aparece em `X = 12, Y = 145` (paleta 19)._
- _[ ] Escolher o Slot `$31` exibe o ícone genuíno `32×32` px do SVC nas caixas `1/2/3` com a paleta `151`._
- _[ ] Tela de ordem exibe a faixa de `32×112` px do Dhalsim com as paletas `118`/`119`._
- _[ ] Declaração do lutador iniciada em `docs/fighters/dhalsim.md` com tiles, janelas de recorte e paletas._
- _[ ] Bateria de testes pytest passa conferindo os ativos de seleção do Dhalsim na ROM e a idempotência da ferramenta._
