---
title: "Publish the recovered Rehearsal candidate"
triage: ready-for-agent
status: closed
assignee: Codex
---

# 14 Publish the recovered Rehearsal candidate

[Parent candidate ticket](08-visual-proof-candidate-and-rehearsal.md) · [Clean composition specification](../../special-ops-trio-composition/spec.md)

## What to build

Deliver one cumulative private candidate with the approved Selection and Order Select, the trio's HUD plates, the leader marker on the correct life bar and the recovered intros for Guile and Dhalsim. Verify the actual program, S1, graphics and native player as a set. Repoint the single root Ensaio shortcut once that exact candidate passes the replays.

_PT-BR: Entregar um candidato privado cumulativo com Seleção e Seleção de Ordem aprovadas, placas do trio, indicador de líder na barra de vida correta e as intros recuperadas de Guile e Dhalsim. Conferir o programa, a S1, os gráficos e o player nativo que formam o candidato. Reapontar o único atalho do Ensaio na raiz após os replays passarem nessa compilação._

## Blocked by

- [11 Restore the leader marker to the life bar](11-restore-leader-marker-to-life-bar.md)
- [12 Reintegrate Guile's verified round intro](12-reintegrate-guile-round-intro.md)
- [13 Reintegrate Dhalsim's verified round intro](13-reintegrate-dhalsim-round-intro.md)

## Acceptance criteria

- [x] Compose from the approved Selection and record the input and output identities of the program, S1, graphics and executable. A repeat build with the same inputs produces the same ROM identities.
- [x] Native replays on that one candidate select the trio in the extra row, confirm their order and carry the chosen IDs into the match. Two separate replays select Guile and Dhalsim to confirm each intro advances, then reaches neutral after `GO`.
- [x] Review captures of the approved names and leader placement on the matching bar in both sides. Confirm standby behavior and native announcer routing during the round transition.
- [x] A verification failure for a previously approved behavior blocks moving the shortcut. Exercise this case against the current Selection-plus-HUD build, which reproduces both intro omissions and the marker error.
- [x] After the cumulative check, `Jogar-Ensaio.cmd` opens the verified candidate and passes the startup smoke. Record the actual capabilities and the remaining work in the full-stage proof. [Chun-Li intro](06-chunli-intro-animation-and-voice.md) · [Dhalsim voice](10-dhalsim-intro-voice-placement.md) · [Full-stage proof](08-visual-proof-candidate-and-rehearsal.md)

_PT-BR:_

- _[x] Montar a partir da Seleção aprovada e registrar as identidades de entrada e saída do programa, S1, gráficos e executável. Repetir a compilação com as mesmas entradas reproduz as identidades das ROMs._
- _[x] Replays nativos no mesmo candidato escolhem o trio na fileira extra, confirmam a ordem e levam os IDs escolhidos à luta. Dois replays escolhem Guile e Dhalsim para verificar a progressão de cada intro e a passagem ao neutro após `GO`._
- _[x] Conferir capturas dos nomes aprovados e da posição do indicador na barra correspondente dos dois lados. Confirmar o estado dos reservas e o encaminhamento do narrador nativo durante a transição do round._
- _[x] Uma falha de verificação de um comportamento já aprovado impede o reapontamento do atalho. Exercitar esse caso com o build atual de Seleção e HUD, que reproduz a ausência das duas intros e o erro de posição do indicador._
- _[x] Após a verificação cumulativa, `Jogar-Ensaio.cmd` abre o candidato verificado e passa no teste de inicialização. Registrar as capacidades reais e as pendências na prova da etapa inteira. [Intro da Chun-Li](06-chunli-intro-animation-and-voice.md) · [Voz do Dhalsim](10-dhalsim-intro-voice-placement.md) · [Prova da etapa](08-visual-proof-candidate-and-rehearsal.md)_

## Reproduction / Reprodução

At the time of reproduction, the shortcut resolved to `check-selection-hud`. Applying only the HUD installer to the approved Selection reproduces its program and S1 byte for byte. The private audit under `private/work/special-ops-trio/rehearsal-audit/` reports a passing Selection check, missing intro registrations for `$30` and `$31`, and lifebar caps in the two name rows. Native runs from normal menus and replays of the isolated reference candidates are kept under that same private directory.

_PT-BR: Na reprodução inicial, o atalho abria `check-selection-hud`. Aplicar só o instalador do HUD à Seleção aprovada reproduz byte a byte o programa e a S1. A auditoria privada em `private/work/special-ops-trio/rehearsal-audit/` confirma a Seleção, aponta a ausência dos registros de intro para `$30` e `$31` e encontra as pontas da barra nas duas linhas de nomes. Os replays nativos pelos menus normais e os replays dos candidatos isolados ficam nesse mesmo diretório privado._

## Resolution / Resolução

Published `cand-recovered` from the current approved `cand-selection`. Two builds reproduced all 19 ROM and BIOS file identities. The actual Selection hashes match the input manifest of ticket 13. The earlier Selection snapshot predates the current inputs. Full SHA-256 values for both sets and players are in `private/work/special-ops-trio/cand-recovered/verified-set.json`. The output program starts with hash `45c946f3fa65`, S1 `5b2de6cecbbb`, C9 `071a6de1281f`, C10 `4b6bac50616a` and the player `bd0cfec51663`.

Two normal-menu replays reproduced six approved Selection and Order Select captures each. Guile and Dhalsim followed their reference pose sequences (14 and 10 distinct poses), kept both reserves in standby and entered neutral on frames 4678 and 4704. Each accepted crouch on the following frame. READY and GO retained their native command routing and 45-frame spacing. The tag replay exercised both sides at 5200, 5450, 6150 and 6700. All three replays had zero interpreted instructions. The old Selection-plus-HUD image failed both intro registrations and the leader draw before publication. The root shortcut passed its 30-frame smoke. [Regression procedure](../../../playbooks/rehearsal-integration.md)

_PT-BR: Publicado o `cand-recovered` a partir da Seleção atual, com as mesmas entradas registradas no ticket 13. Duas montagens reproduziram todos os 19 arquivos de ROM e BIOS. Os hashes completos dos dois conjuntos e dos players estão no registro privado acima. Cada replay reproduziu seis capturas aprovadas da grade e da ordem. Guile e Dhalsim apresentaram 14 e 10 poses distintas, com dois reservas em espera, entrada no neutro nos quadros 4678 e 4704 e agachamento no quadro seguinte. READY e GO mantiveram os comandos nativos e o intervalo de 45 quadros. A troca real retirou e restaurou o destaque nos dois lados. Os três replays tiveram zero instruções interpretadas. O build antigo falhou nas duas intros e na barra. O atalho da raiz passou no smoke de 30 quadros._
