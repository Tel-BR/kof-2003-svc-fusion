---
id: "06"
title: "Inventory the trio's SVC sound profiles by Import Stage"
label: wayfinder:research
mode: AFK
status: closed
assignee: claude-research
blocked_by: []
research: research/06-trio-sound-inventory:docs/wayfinder/special-ops-trio/research/06-trio-sound-inventory.md
---

# 06 Inventory the trio's SVC sound profiles by Import Stage

## Question

For Guile, Dhalsim and Chun-Li, list every own sound range SVC plays (size, pages, inferred or confirmed role) and assign each to the Import Stage where it first plays (intro, normals, reactions, throws, specials, supers, victory...). Total the M1 descriptor rows and 68000 request positions the trio needs against the 111 free rows and 1,093 free positions, and say whether the whole trio fits Route B's pages. Reuse the guile-adelheid research 30, 32 and ticket 33 results for Guile; measure Dhalsim and Chun-Li.

_PT-BR:_

## Pergunta

Para Guile, Dhalsim e Chun-Li, listar cada faixa de som própria que o SVC toca (tamanho, páginas, papel inferido ou confirmado) e atribuir cada uma à etapa em que toca primeiro (intro, normais, reações, arremessos, especiais, supers, vitória...). Somar as linhas de descritor do M1 e posições de pedido do 68000 que o trio precisa contra as 111 linhas e 1.093 posições livres, e dizer se o trio inteiro cabe nas páginas da Rota B. Reaproveitar as pesquisas 30 e 32 e o ticket 33 do mapa guile-adelheid para o Guile; medir Dhalsim e Chun-Li.

## Resolution

Findings: `git show research/06-trio-sound-inventory:docs/wayfinder/special-ops-trio/research/06-trio-sound-inventory.md` (commit `929de42`).

- **Size.** The trio owns 97 own V ranges, 604,160 bytes, 2,360 pages (shared effects excluded per guile-adelheid ticket 27 rule 2). Per fighter, M1 rows / 68000 positions / pages: Guile 33 / 33 / 772, Dhalsim 29 / 35 / 856, Chun-Li 35 / 37 / 732; trio 97 of 111 rows, 105 of 1,093 positions. Totals reproduce research 32 exactly. After the trio only 14 rows remain, too few for the Shotos (Ryu 25, Ken 32, Dan 61 ranges).
- **By first Import Stage (pages, running total):** intro 131 (131), normals 97 (228), reactions 499 (727), throws 115 (842), specials 385 (1,227), supers and Leader Super 573 (1,800), KOF systems 170 (1,970), victory 217 (2,187); 11 ranges (173 pages) have no trigger found.
- **New trigger.** An animation-script sound command (handler `0x00737A`, 6-byte entries) that research 32 did not read; it matches every role ticket 33 confirmed for Guile, and its animation indices are standard across the roster, which places Dhalsim's and Chun-Li's intro, round-win and some throw voices. Specials vs supers split by a move-record header pattern (INFERRED).
- **Fit (as computed):** fits the full 6,441 pages (36.6%); does not fit the 206 non-inferred pages except the 64-page tail, which takes the three fighters' attack voices (51 pages).
- **Fit after research 05 (this resolution):** research 05 shows only 269 pages are safe, conditionally, of which 205 are new room (largest run 58 pages). The trio's 2,360 pages do **not** fit (about 11% of them would; which stages that covers was not packed). The sound route for the trio is reopened (see ticket 09).
- **Unverified:** no Dhalsim or Chun-Li role was heard or run in MAME; which super-class record is the Exceed; four open roles (Dhalsim +30, +60; Chun-Li +37, +9); 11 ranges without trigger; break-fall voices counted under reactions though the first import keeps break-fall silent.

_PT-BR: O trio tem 97 faixas próprias (604.160 bytes, 2.360 páginas): 97 das 111 linhas livres e 105 das 1.093 posições. A pesquisa 06 dizia que cabia nas 6.441 páginas da Rota B, mas a pesquisa 05 mostrou que só 269 páginas são seguras (205 novas); então o trio não cabe e a rota do som precisa ser decidida de novo (ticket 09). Depois do trio sobram só 14 linhas, pouco para os Shotos._
