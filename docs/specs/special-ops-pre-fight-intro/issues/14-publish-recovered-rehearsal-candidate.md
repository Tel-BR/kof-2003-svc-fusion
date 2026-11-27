---
title: "Publish the recovered Rehearsal candidate"
triage: ready-for-agent
status: open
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

- [ ] Compose from the approved Selection and record the input and output identities of the program, S1, graphics and executable. A repeat build with the same inputs produces the same ROM identities.
- [ ] Native replays on that one candidate select the trio in the extra row, confirm their order and carry the chosen IDs into the match. Two separate replays select Guile and Dhalsim to confirm each intro advances, then reaches neutral after `GO`.
- [ ] Review captures of the approved names and leader placement on the matching bar in both sides. Confirm standby behavior and native announcer routing during the round transition.
- [ ] A verification failure for a previously approved behavior blocks moving the shortcut. Exercise this case against the current Selection-plus-HUD build, which reproduces both intro omissions and the marker error.
- [ ] After the cumulative check, `Jogar-Ensaio.cmd` opens the verified candidate and passes the startup smoke. Record the actual capabilities and the remaining work in the full-stage proof. [Chun-Li intro](06-chunli-intro-animation-and-voice.md) · [Dhalsim voice](10-dhalsim-intro-voice-placement.md) · [Full-stage proof](08-visual-proof-candidate-and-rehearsal.md)

_PT-BR:_

- _[ ] Montar a partir da Seleção aprovada e registrar as identidades de entrada e saída do programa, S1, gráficos e executável. Repetir a compilação com as mesmas entradas reproduz as identidades das ROMs._
- _[ ] Replays nativos no mesmo candidato escolhem o trio na fileira extra, confirmam a ordem e levam os IDs escolhidos à luta. Dois replays escolhem Guile e Dhalsim para verificar a progressão de cada intro e a passagem ao neutro após `GO`._
- _[ ] Conferir capturas dos nomes aprovados e da posição do indicador na barra correspondente dos dois lados. Confirmar o estado dos reservas e o encaminhamento do narrador nativo durante a transição do round._
- _[ ] Uma falha de verificação de um comportamento já aprovado impede o reapontamento do atalho. Exercitar esse caso com o build atual de Seleção e HUD, que reproduz a ausência das duas intros e o erro de posição do indicador._
- _[ ] Após a verificação cumulativa, `Jogar-Ensaio.cmd` abre o candidato verificado e passa no teste de inicialização. Registrar as capacidades reais e as pendências na prova da etapa inteira. [Intro da Chun-Li](06-chunli-intro-animation-and-voice.md) · [Voz do Dhalsim](10-dhalsim-intro-voice-placement.md) · [Prova da etapa](08-visual-proof-candidate-and-rehearsal.md)_

## Reproduction / Reprodução

The current shortcut resolves to `check-selection-hud`. Applying only the HUD installer to the approved Selection reproduces its program and S1 byte for byte. The private audit under `private/work/special-ops-trio/rehearsal-audit/` reports a passing Selection check, missing intro registrations for `$30` and `$31`, and lifebar caps in the two name rows. Native runs from normal menus and replays of the isolated reference candidates are kept under that same private directory.

_PT-BR: O atalho atual resolve para `check-selection-hud`. Aplicar só o instalador do HUD à Seleção aprovada reproduz byte a byte o programa e a S1. A auditoria privada em `private/work/special-ops-trio/rehearsal-audit/` confirma a Seleção, aponta a ausência dos registros de intro para `$30` e `$31` e encontra as pontas da barra nas duas linhas de nomes. Os replays nativos pelos menus normais e os replays dos candidatos isolados ficam nesse mesmo diretório privado._
