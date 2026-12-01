---
id: "14"
title: "Define the trio's Idle Stance Import Stage, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: open
assignee: ""
blocked_by: ["04", "13", "15"]
---

# 14 Define the trio's Idle Stance Import Stage, ready for /to-spec

## Question

What should the third Import Stage prove about Guile (`$30`), Dhalsim (`$31`) and Chun-Li (`$32`) in Standing Idle (`$000`), frame by frame against SVC? Start from the signed-off cumulative Rehearsal and the normal round start. The [Pre-fight & Intro playbook](../../../playbooks/pre-fight-intro.md) establishes the handoff after `GO`. [Chun-Li's declaration](../../../fighters/chunli.md#round-entrance-and-standing-stance--entrada-de-round-e-postura-de-luta) already records an eight-pose, 32-tick loop for her, so establish what each fighter already does in the cumulative candidate before deciding what needs to change.

- **Reference and parity.** What is the first comparable idle frame in each game? What does each fighter do through one full cycle and the return to the start? Establish the observed pose order, duration in game ticks and loop point. Decide what to require for palette, facing and alignment relative to the floor, and which differences from KOF 2003 presentation the comparison should allow.
- **Runtime and regressions.** Which checks cover the transition out of the intro and continuous idle without input? Which cases cover P1 and P2 and, if required, the return to idle after a native team switch? Decide what should fail in the automated check, such as a skipped pose, timing drift or a frozen loop. Verify whether idle has any fighter-specific sound to include.
- **Owner proof and completion.** Use the [comparison-clip prototype](04-comparison-clip-tool.md) to decide how to show the trio's full cycles side by side and whether an in-game check adds anything. Agree on the acceptance criteria, what goes into each Fighter Declaration, and what belongs in the Stage Playbook, stage skill and four stage counts. Keep captures under `private/`.

Movement, collision boxes and combat belong to later Import Stages. Once these decisions are recorded and the ticket is closed, run `/to-spec` on it.

_PT-BR:_

## Pergunta

O que a terceira etapa de importação deve comprovar sobre Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`) na Postura Parada (`$000`), quadro a quadro contra o SVC? Parta do Ensaio integrado e aprovado e do início normal de um round. O roteiro de Pré-luta e Intro estabelece a passagem ao neutro após o `GO`. A declaração da Chun-Li já registra um ciclo de oito poses em 32 ticks para ela. Confira o que cada lutador já faz no candidato integrado antes de decidir o que precisa mudar.

- **Referência e fidelidade.** Qual é o primeiro quadro parado comparável em cada jogo? O que cada lutador faz ao longo de um ciclo inteiro e na volta ao início? Levante a ordem observada das poses, a duração em ticks do jogo e o ponto de repetição. Decida o que exigir de paleta, orientação e alinhamento em relação ao chão e quais diferenças de apresentação do KOF 2003 a comparação deve aceitar.
- **Execução e regressões.** Quais verificações cobrem a passagem da intro para a postura parada e a repetição contínua sem apertar botões? Quais casos cobrem P1 e P2 e, se for exigido, o retorno à postura parada após a troca nativa de lutador? Decida o que deve fazer o teste automatizado falhar, como pose pulada, desvio no ritmo ou ciclo congelado. Confira se há algum som próprio da postura parada a incluir.
- **Prova do dono e conclusão.** Use o protótipo do clipe comparativo para decidir como mostrar lado a lado os ciclos completos do trio e se vale também conferir jogando. Combine os critérios de aceite, o que entra na Declaração de cada Lutador e o que fica no Roteiro da etapa, na skill e nas quatro contagens. Guarde as capturas em `private/`.

Movimentação, caixas de colisão e combate pertencem às etapas seguintes. Depois de registrar as decisões e fechar o ticket, rode `/to-spec` sobre ele.
