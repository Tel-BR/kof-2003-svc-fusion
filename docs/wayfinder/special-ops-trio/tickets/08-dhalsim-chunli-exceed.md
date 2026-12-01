---
id: "08"
title: "Choose what Dhalsim's and Chun-Li's Exceeds become in KOF 2003"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: "antigravity"
blocked_by: []
---

# 08 Choose what Dhalsim's and Chun-Li's Exceeds become in KOF 2003

## Question

Guile's Exceed became a Leader Super (guile-adelheid ticket 34) and the owner chose the same for Ryu on 2026-11-23. Ticket 34 left open whether every Exclusive Character's Exceed follows. Do Dhalsim's and Chun-Li's, and is this now the general rule for every Imported Character? Due before the supers stage.

_PT-BR:_

## Pergunta

O Exceed do Guile virou Leader Super (ticket 34 do mapa guile-adelheid) e o dono escolheu o mesmo para o Ryu em 23/11/2026. O ticket 34 deixou em aberto se todo Exceed de personagem exclusivo segue a mesma regra. Os do Dhalsim e da Chun-Li seguem, e isso passa a ser regra geral para todo personagem importado? Necessário antes da etapa de supers.

## Resolution

Decided with the owner on 2026-12-01 and recorded as [ADR 0007](../../../adr/0007-imported-exceeds-become-leader-supers.md).

- **Dhalsim and Chun-Li.** Dhalsim's SVC Exceed (*Yoga Legend*) and Chun-Li's SVC Exceed (*Hazan Tenshou Kyaku*) both become KOF 2003 Leader Supers, matching Guile's *Sonic Hurricane* ([Choose what Guile's Exceed super becomes in KOF 2003](../../guile-adelheid-slot/tickets/34-exceed-super-in-kof.md)) and Ryu's *Shin Shoryuken*. Outside the Team Leader position, Dhalsim keeps his one-stock supers (*Yoga Inferno* on the ground and *Yoga Drill Zutsuki* / *Yoga Drill Kick* in the air) and Chun-Li keeps hers (*Kikou Shou* and *Houyoku Sen*).
- **General rule for every Imported Character.** Mapping the single SVC Exceed to the KOF 2003 Leader Super is now the standing rule for every Imported Character brought from SVC Chaos into KOF 2003 — both Exclusive Characters (including the upcoming Shotos round: Ryu, Ken, Dan) and the SVC Character Version of any Shared Character when fighting under KOF 2003 rules in the planned Versus fusion. Each SVC Character Version uses its own SVC Exceed rather than borrowing a native KOF 2003 version's Leader Super.
- **System gate vs. move behaviour.** KOF 2003 owns the system eligibility, meter cost and presentation: Team Leader only, 2 Power Stocks (+1 stock on an SVC-permitted Super Cancel per [ADR 0003](../../../adr/0003-imported-cancels-come-from-svc-data.md)), KOF 2003 Leader Super freeze/flash, no `<= 50%` health requirement and no once-per-match cap. SVC Chaos owns the move's input motion, button variants (preserving both the `B` headbutt and `D` drill-kick variants of Dhalsim's *Yoga Legend*), frames, boxes, voices and internal move effects (such as self-damage on Dan's *Otoko Michi*). Because Leader Super is KOF-only, its gate and flash stay outside the Shared Repertoire and are asserted on native KOF 2003 traces.
- **Left for the Supers and Leader Super Import Stage:** confirming in MAME/ROM data which `0xFF,0xFF` move and voice records in SVC Tables 20 and 18 belong to each super versus the Exceed, and specifying Chun-Li's `[↙] ↘ ↙ ↗ + B+D` delta-charge reader alongside Guile's Somersault charge supers.

_PT-BR:_

## Resolução

Decidido com o dono em 01/12/2026 e registrado na [ADR 0007](../../../adr/0007-imported-exceeds-become-leader-supers.md).

- **Dhalsim e Chun-Li.** O Exceed do Dhalsim (*Yoga Legend*) e o Exceed da Chun-Li (*Hazan Tenshou Kyaku*) no SVC Chaos viram Leader Supers do KOF 2003, seguindo a mesma regra do *Sonic Hurricane* do Guile ([Choose what Guile's Exceed super becomes in KOF 2003](../../guile-adelheid-slot/tickets/34-exceed-super-in-kof.md)) e do *Shin Shoryuken* do Ryu. Fora da liderança da equipe, Dhalsim fica com seus supers de um estoque (*Yoga Inferno* no chão e *Yoga Drill Zutsuki* / *Yoga Drill Kick* no ar) e Chun-Li com os dela (*Kikou Shou* e *Houyoku Sen*).
- **Regra geral para todo Personagem Importado.** Transformar o único Exceed do SVC em Leader Super do KOF 2003 passa a ser regra geral para todo Personagem Importado trazido do SVC Chaos para o KOF 2003 — tanto Personagens Exclusivos (incluindo a próxima rodada dos Shotos: Ryu, Ken e Dan) quanto a Versão do Personagem vinda do SVC de qualquer Personagem Compartilhado quando lutar sob as regras do KOF 2003 na futura fusão Versus. Cada Versão do Personagem vinda do SVC usa o próprio Exceed do SVC, sem pegar emprestado o Leader Super da versão nativa do KOF 2003.
- **Acesso de sistema vs. comportamento do golpe.** O KOF 2003 define a condição de uso, o custo e a apresentação de sistema: exclusivo do Líder da equipe, custo de 2 estoques da barra de poder (+1 estoque em Super Cancel permitido pelos dados do SVC conforme a [ADR 0003](../../../adr/0003-imported-cancels-come-from-svc-data.md)), pausa e flash de Leader Super do KOF 2003, sem exigir vida `<= 50%` e sem limite de 1 uso por luta. O SVC Chaos define o comando direcional, as variantes de botão (mantendo as duas aberturas com `B` de cabeçada e `D` de *Drill Kick* no *Yoga Legend* do Dhalsim), animações, caixas, vozes e efeitos internos próprios do golpe (como o autodano do *Otoko Michi* do Dan). Por ser mecânica exclusiva do KOF 2003, o acionamento como Leader Super fica fora do Repertório Comum e é verificado nos rastros nativos do KOF 2003.
- **Fica para a Etapa de Supers e Leader Super:** confirmar nos dados/MAME qual registro de golpe e de voz `0xFF,0xFF` nas Tabelas 20 e 18 do SVC pertence a cada super comum e qual pertence ao Exceed, além de especificar a leitura de carga em delta `[↙] ↘ ↙ ↗ + B+D` da Chun-Li junto com os supers de carga do Guile.
