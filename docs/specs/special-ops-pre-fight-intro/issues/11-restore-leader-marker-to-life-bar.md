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

### 2026-11-28 — Native draw and Rehearsal verification / Verificação do desenho no Ensaio

The previous fix removed the extra cap from the name renderer. Its draw test checked the cap shape without its palette, and the shortcut still opened a player compiled before that fix. The new draw test failed on the previous ROM even with the leader active on P1.

The installer now updates the native life bar buffer only when the active slot contains the designated imported leader. It takes the leader attribute from the owner's program. The native redraw restores the ordinary cap on a tag. The 68000 test compares all video cells against the original renderer after each switch, with independent memory for each run. It covers 192 bar draws across both sides, all three leader positions and mixed rosters. Another 162 name draws check the exact tiles and exclude stray writes.

The root shortcut passed its startup smoke with `cand-leader-hud`, built from the approved Selection. Its native replays and screenshots are in `private/work/special-ops-trio/cand-leader-hud/captures/`. In the `leader-tags` replay, both leaders are active at frame 5200. At 5450 and 6150 the reserve bars match the Selection baseline pixel for pixel. At 6700 both leaders regain the highlight. Comparing the approved name rows at 5200 shows changes confined to the two former cap cells. The separate Dhalsim replay confirms his plate on both sides. Guile and Dhalsim intro integration continues in the [cumulative candidate](14-publish-recovered-rehearsal-candidate.md).

_PT-BR: A correção anterior retirou a ponta extra da rotina dos nomes. O teste conferia a forma da ponta sem conferir a paleta, e o atalho ainda abria um player compilado antes da correção. A nova prova falhou na ROM anterior mesmo com o líder ativo em P1._

_O instalador agora usa a paleta de líder do programa do dono na ponta da barra quando o líder importado está ativo. Na troca, o redesenho nativo restaura a ponta comum. O teste no 68000 compara toda a memória de vídeo com o desenho original após cada troca, com memória independente para cada execução. São 192 desenhos de barra nos dois lados, com as três posições de líder e times mistos. Outros 162 desenhos de nome conferem os tiles de cada letra e detectam escritas fora da placa._

_O atalho da raiz passou no teste de inicialização com o `cand-leader-hud`, compilado a partir da Seleção aprovada. Os replays e as capturas estão na pasta privada indicada acima. No replay `leader-tags`, os dois líderes estão ativos no quadro 5200. Nos quadros 5450 e 6150, as barras dos reservas coincidem pixel a pixel com as da Seleção. No quadro 6700, os dois líderes recuperam o destaque. Nas linhas de nomes aprovadas, só mudaram as duas células antes ocupadas pelas pontas. Um replay separado confirmou a placa de Dhalsim nos dois lados. As intros de Guile e Dhalsim seguem na integração do candidato cumulativo._
