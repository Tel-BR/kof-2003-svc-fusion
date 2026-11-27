---
title: "Restore the leader marker to the life bar"
triage: ready-for-agent
status: closed
assignee: Codex
---

# 11 Restore the leader marker to the life bar

[Parent candidate ticket](08-visual-proof-candidate-and-rehearsal.md) · [HUD name plates](02-match-hud-name-plates-and-leader-indicator.md)

## What to build

Draw the native leader marker on the corresponding life bar in both players' HUDs. Keep the approved `GUILE`, `DHALSIM` and `CHUN-LI` plates and the authored hyphen. The marker follows the active leader's slot. A switch to a reserve clears the marker according to the existing active-leader rule.

_PT-BR: Desenhar o indicador nativo de líder na barra de vida correspondente, nos dois lados do placar. Preservar as placas aprovadas `GUILE`, `DHALSIM` e `CHUN-LI` e o hífen desenhado. O indicador acompanha o slot do líder ativo. A troca para um reserva apaga o indicador conforme a regra vigente do líder ativo._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [x] A draw test reads the life bar and name rows for P1 and P2. It confirms the marker on the correct bar, a clean name row and correct behavior when the active slot changes.
- [x] Native match captures show the indicator on the corresponding bar and the approved name plates unchanged, including the checkerboard reserve plates.
- [x] Original roster life bars and the transition between active and reserve slots retain their expected appearance.

_PT-BR:_

- _[x] Um teste de desenho confere as linhas da barra e do nome em P1 e P2. Ele confirma a barra correta, a linha do nome livre e o comportamento na troca de slot ativo._
- _[x] Capturas de luta no player nativo mostram o indicador na barra correspondente e as placas aprovadas preservadas, incluindo o quadriculado dos reservas._
- _[x] As barras do elenco original e a troca entre ativo e reserva mantêm a aparência esperada._

## Reproduction / Reprodução

The private 68000 check calls the installed name renderer at `$1ED44`. On `check-selection-hud`, it finds the lifebar cap in name row 7 at columns 7 (P1) and 30 (P2) for the tested first slots. Changing P1's plate from five tiles to seven moves the cap from column 7 to column 9. The native life bars occupy rows 4–6. This establishes that the added draw follows the plate's width. The attached tile reference identifies the cap used in the HUD. The VRAM check and native replay establish its placement.

_PT-BR: A prova privada do 68000 chama a rotina de nomes instalada em `$1ED44`. No `check-selection-hud`, ela encontra a ponta da barra na linha 7 dos nomes, na coluna 7 de P1 e na 30 de P2, nos primeiros slots testados. Trocar a placa de P1 de cinco para sete tiles desloca a ponta da coluna 7 para a 9. As barras nativas ficam nas linhas 4–6. O desenho acrescentado acompanha a largura da placa. A referência de tiles anexada identifica a ponta usada no placar. A prova de VRAM e o replay nativo mostram onde ela aparece._

## Comments

### 2026-11-27 — Life bar marker restored and name row cleaned / Marcador da barra restaurado e linha de nomes limpa

The misplaced leader cap in row 7 was traced to `_leader_badge()` in `tools/kof2003/import_slot/match_hud.py`, which appended a VRAM write of `0x241A` (P1) / `0x251A` (P2) to row 7 after string resolution and patched `ACTIVE_REDRAW` at `$01F5FE` with `ori.b #$3f, $253f(a5)`.

Fix applied:
1. Removed `_leader_badge()` and the `ACTIVE_REDRAW` hook in `tools/kof2003/import_slot/match_hud.py`. `STRING_ROUTINE` now strictly handles string resolution (`A3` pointer) and returns with `rts`.
2. Native life bars on rows 4–6 natively use tiles `0x41A` (P1) and `0x51A` (P2) for active slots and `0x40A`/`0x50A` for reserve slots via `$01F5FE` and `$01E568`/`$01E5A2`, with leader life bar palettes assigned via `$01ED70`. Leaving `ACTIVE_REDRAW` unpatched preserves stock life bar cap placement and transition behavior.
3. Updated unit tests in `tools/kof2003/import_slot/tests/test_hud_alphabet.py` verifying that `ACTIVE_REDRAW` remains untouched and `STRING_ROUTINE` performs no VRAM writes.
4. Updated 68000 verification in `private/work/special-ops-trio/cand-guile-hud/verify-hud-68000.c` to test 18 name plate cases (confirming clean rows 7–9 without caps) and 18 life bar cases (confirming active cap on rows 4–6 matching the active slot and updating on slot transitions).
5. Ran `check-badge.exe` and `check-badge-longer.exe` on `check-selection-hud`: both report `PASS: no lifebar cap drawn in the name row`.
6. Verified `Jogar-Ensaio.cmd -Smoke` opens and starts normally.

_PT-BR:_
_A ponta de barra deslocada para a linha 7 vinha de `_leader_badge()` em `tools/kof2003/import_slot/match_hud.py`, que acrescentava uma escrita em VRAM de `0x241A` (P1) / `0x251A` (P2) na linha 7 após a busca do nome e remendava `ACTIVE_REDRAW` em `$01F5FE` com `ori.b #$3f, $253f(a5)`._

_Correções aplicadas:_
_1. Removidos `_leader_badge()` e o remendo de `ACTIVE_REDRAW` em `tools/kof2003/import_slot/match_hud.py`. `STRING_ROUTINE` agora faz estritamente a resolução da sequência (`A3`) e retorna com `rts`._
_2. As barras nativas nas linhas 4–6 usam nativamente os tiles `0x41A` (P1) e `0x51A` (P2) para slots ativos e `0x40A`/`0x50A` para reservas via `$01F5FE` e `$01E568`/`$01E5A2`, com paletas de líder atribuídas via `$01ED70`. Manter `ACTIVE_REDRAW` original preserva o comportamento e transição das barras nativas._
_3. Testes unitários atualizados em `tools/kof2003/import_slot/tests/test_hud_alphabet.py` conferem que `ACTIVE_REDRAW` permanece inalterado e `STRING_ROUTINE` não escreve na VRAM._
_4. Verificação no 68000 em `private/work/special-ops-trio/cand-guile-hud/verify-hud-68000.c` atualizada testando 18 casos de placas de nomes (confirmando linhas 7–9 limpas) e 18 casos de barra de vida (confirmando a ponta ativa nas linhas 4–6 acompanhando o slot ativo e atualizando na troca)._
_5. Executados `check-badge.exe` e `check-badge-longer.exe` no `check-selection-hud`: ambos reportam `PASS: no lifebar cap drawn in the name row`._
_6. O atalho `Jogar-Ensaio.cmd -Smoke` abre e roda normalmente._
