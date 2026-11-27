---
title: "Restore the leader marker to the life bar"
triage: ready-for-agent
status: open
---

# 11 Restore the leader marker to the life bar

[Parent candidate ticket](08-visual-proof-candidate-and-rehearsal.md) · [HUD name plates](02-match-hud-name-plates-and-leader-indicator.md)

## What to build

Draw the native leader marker on the corresponding life bar in both players' HUDs. Keep the approved `GUILE`, `DHALSIM` and `CHUN-LI` plates and the authored hyphen. The marker follows the active leader's slot. A switch to a reserve clears the marker according to the existing active-leader rule.

_PT-BR: Desenhar o indicador nativo de líder na barra de vida correspondente, nos dois lados do placar. Preservar as placas aprovadas `GUILE`, `DHALSIM` e `CHUN-LI` e o hífen desenhado. O indicador acompanha o slot do líder ativo. A troca para um reserva apaga o indicador conforme a regra vigente do líder ativo._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [ ] A draw test reads the life bar and name rows for P1 and P2. It confirms the marker on the correct bar, a clean name row and correct behavior when the active slot changes.
- [ ] Native match captures show the indicator on the corresponding bar and the approved name plates unchanged, including the checkerboard reserve plates.
- [ ] Original roster life bars and the transition between active and reserve slots retain their expected appearance.

_PT-BR:_

- _[ ] Um teste de desenho confere as linhas da barra e do nome em P1 e P2. Ele confirma a barra correta, a linha do nome livre e o comportamento na troca de slot ativo._
- _[ ] Capturas de luta no player nativo mostram o indicador na barra correspondente e as placas aprovadas preservadas, incluindo o quadriculado dos reservas._
- _[ ] As barras do elenco original e a troca entre ativo e reserva mantêm a aparência esperada._

## Reproduction / Reprodução

The private 68000 check calls the installed name renderer at `$1ED44`. On `check-selection-hud`, it finds the lifebar cap in name row 7 at columns 7 (P1) and 30 (P2) for the tested first slots. Changing P1's plate from five tiles to seven moves the cap from column 7 to column 9. The native life bars occupy rows 4–6. This establishes that the added draw follows the plate's width. The attached tile reference identifies the cap used in the HUD. The VRAM check and native replay establish its placement.

_PT-BR: A prova privada do 68000 chama a rotina de nomes instalada em `$1ED44`. No `check-selection-hud`, ela encontra a ponta da barra na linha 7 dos nomes, na coluna 7 de P1 e na 30 de P2, nos primeiros slots testados. Trocar a placa de P1 de cinco para sete tiles desloca a ponta da coluna 7 para a 9. As barras nativas ficam nas linhas 4–6. O desenho acrescentado acompanha a largura da placa. A referência de tiles anexada identifica a ponta usada no placar. A prova de VRAM e o replay nativo mostram onde ela aparece._
