---
id: "07"
title: "Define the selection Import Stage for the trio, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: open
assignee: owner
blocked_by: ["01", "02", "03", "10"]
---

# 07 Define the selection Import Stage for the trio, ready for /to-spec

## Question

The first Import Stage: Guile, Dhalsim and Chun-Li appear on the selection screen with the right portraits and names. Which elements are in (cells and their order, cursor, name label, portrait, order-select strip, team-slot icon, colours per button, any selection voice), what each is drawn from, what the stage's red/green tests check, which proof level the owner uses, and what "done" means for this stage. When closed, run `/to-spec` on it.

_PT-BR:_

## Pergunta

A primeira etapa: Guile, Dhalsim e Chun-Li aparecem na tela de seleção com portraits e nomes certos. Quais elementos entram (células e sua ordem, cursor, nome, portrait, faixa da seleção de ordem, ícone de time, cores por botão, alguma voz de seleção), de onde cada um é desenhado, o que os testes red/green da etapa conferem, qual nível de prova o dono usa e o que significa "pronto" nesta etapa. Ao fechar, rodar `/to-spec` sobre ele.

## Progress (2026-11-23, waiting on research ticket 10)

Decisions locked with the owner in Round 1 and Round 2 before pausing for [Measure the trio's SVC victory portraits and KOF 2003's selection grid cells](10-victory-portraits-and-grid-cells.md):

- **Cell position and order:** Row 11 (cells 33, 34, 35), placed **immediately below the last row of common fighters (Row 10: K', Maxima, Whip) and before the hidden boss rows** (which shift down to Rows 12–13). Left to right: Guile (`$30`), Dhalsim (`$31`), Chun-Li (`$32`). Normal cursor navigation row limit rises from 10 to 11 so the trio is selectable without developer mode.
- **Center grid cell thumbnails (`24×16` px):** Drawn for Row 11 (reversing guile-adelheid ticket 07's deferral of grid thumbnails for imported rows), using a **`24×16` px head crop from each fighter's in-match sprite** to match KOF 2003's native 33 cells, with dedicated cell palettes (`229`–`231`).
- **Large selection portrait (`7×8` tiles, `112×128` px) and order-select strip (`2×7` tiles, `32×112` px):** Cropped from **SVC Chaos's post-match victory screen illustration** (which is natively `8` tiles = `128` px tall and uses 2 overlaid sprite layers/palettes, matching KOF 2003's 2-layer `7×8`-tile portrait format), replacing the earlier `80×96` px pre-fight dialogue face rule (which also suffered from an 8×8 vs 16×16 tile-size bug, an empty installer in `presentation_assets.py`, Group `$2C` offset collisions and unloaded palettes).
- **Team-slot icon (`1/2/3` picked member boxes):** Drawn from each fighter's **`32×32` px (`2×2`-tile) selection grid icon from SVC Chaos**.
- **Name label (`7×1` tiles):** Spelt `GUILE`, `DHALSIM`, `CHUN-LI` from KOF 2003's selection name alphabet with the drawn hyphen ([ticket 02](02-trio-name-lettering.md)).
- **Selection sound:** KOF 2003's native UI sound effects only (cursor move and pick confirmation); no character voice or VROM space spent on selection.
- **Owner proof level:** Automated screenshots showing the cursor, grid cells, large portraits, name labels, picked team-slot icons and order-select strips for all three fighters.
- **Definition of done:** All three fighters selectable on P1 and P2 in Row 11, names spelt from the KOF 2003 alphabet, portraits/grid cells/team icons/order strips and button colour bits aligned, 100% red/green test battery passing, and Stage Playbook (`docs/playbooks/selection.md`), stage skill (`.agents/skills/import-stage-selection/SKILL.md`), fighter declarations (`docs/fighters/<fighter>.md`) and stage counts recorded and approved.

_PT-BR: Decisões travadas com o dono antes da pausa para a [pesquisa 10](10-victory-portraits-and-grid-cells.md): Linha 11 (células 33–35: Guile `$30`, Dhalsim `$31`, Chun-Li `$32`) logo abaixo da última linha de lutadores comuns (Linha 10) e antes das linhas ocultas dos chefes, com limite normal do cursor subindo de 10 para 11; células da grade central (`24×16` px, paletas `229`–`231`) desenhadas com recorte da cabeça do sprite de luta (estilo nativo do KOF 2003); retrato grande (`7×8` tiles, `112×128` px) e faixa da ordem (`2×7` tiles, `32×112` px) recortados da ilustração da tela de vitória pós-luta do SVC Chaos (que já tem `8` tiles = `128` px de altura e 2 camadas/paletas); ícone das caixas `1/2/3` do time tirado do ícone `32×32` px (`2×2` tiles) da grade do SVC; nomes pelo alfabeto do KOF 2003 (ticket 02); som apenas com os efeitos nativos de interface do KOF 2003; prova do dono apenas por screenshots automáticos; e critério completo de pronto (P1/P2, arte, testes red/green e playbook/skill/declarações/contagens)._
