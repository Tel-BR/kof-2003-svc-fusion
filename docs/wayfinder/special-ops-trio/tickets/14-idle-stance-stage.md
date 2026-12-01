---
id: "14"
title: "Define the trio's Idle Stance Import Stage, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: codex
blocked_by: ["04", "13"]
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

## Resolution / Resolução

### English

On 2026-12-01 the owner accepted the stance as seen after the intro and chose side-by-side clips and automated checks as the proof for this stage. Include return to Standing Idle after a normal team switch. The baseline was measured on the approved native `cand-intro` and on SVC in MAME 0.289, starting rounds through the normal menus.

| Fighter | SVC reference | Approved Rehearsal at round release, both sides |
| --- | --- | --- |
| Guile | 8 poses of 5 ticks, 40 ticks | 4 poses of 5 ticks, 20 ticks |
| Dhalsim | 14 poses, 35 ticks | 14 poses, 35 ticks, with the same measured hold sequence |
| Chun-Li | 8 poses of 4 ticks, 32 ticks | 8 poses of 4 ticks, 32 ticks |

The SVC motion data for all three idle cycles has zero fighter-specific sound commands. On the KOF 2003 side, align the start-of-round comparison to combat release with state and action both zero. On the SVC side, align to the first observed step of standing animation 0 after the entrance. Confirm the pose seen on screen at the anchor. Keep the background, HUD and announcer outside the comparison, and check fighter palette, facing and feet relative to the floor.

All six normal switches with input on one side returned to a repeating Standing Idle. On the simultaneous switch replay, the first switch on each side and both returns to the original leaders passed. After the second simultaneous switch, Chun-Li on P1 and Dhalsim on P2 stayed in standing-turn action `$036` for 522 and 546 ticks respectively, until the next switch input.

The stage must restore Guile's full donor loop and pass the return-to-idle checks for unilateral and simultaneous normal switches. The requested clips and checks cover the owner's review. Each Fighter Declaration records the verified cycle and any fighter-specific adaptation. The Stage Playbook, stage skill and ledger capture the reusable verification and the four stage counts. [Standing Idle implementation spec](../../../specs/special-ops-idle-stance/spec.md)

### Português (Brasil)

Em 01/12/2026, o dono aprovou visualmente a postura que viu após a intro e escolheu clipes lado a lado e testes automatizados para a prova da etapa. O retorno à Postura Parada depois de uma troca normal entra no aceite. A referência inicial foi medida no `cand-intro` nativo aprovado e no SVC no MAME 0.289, iniciando os rounds pelo menu normal.

| Lutador | Referência SVC | Ensaio aprovado após a liberação, nos dois lados |
| --- | --- | --- |
| Guile | 8 poses de 5 ticks, 40 ticks | 4 poses de 5 ticks, 20 ticks |
| Dhalsim | 14 poses, 35 ticks | 14 poses, 35 ticks, com a mesma sequência de durações medida |
| Chun-Li | 8 poses de 4 ticks, 32 ticks | 8 poses de 4 ticks, 32 ticks |

As três animações de Postura Parada do SVC têm zero comandos de som próprios do lutador. No KOF 2003, alinhar o início após a liberação do round, com estado e ação em zero. No SVC, usar o primeiro passo observado da animação 0 após a entrada. Conferir qual pose aparece no quadro escolhido. Comparar paleta e orientação do lutador e alinhamento dos pés relativo ao chão. Cenário, HUD e narrador ficam fora da comparação.

Nos ensaios de troca normal com entrada de um lado por vez, as seis trocas voltaram a um ciclo de Postura Parada. No replay com trocas simultâneas, a primeira troca dos dois lados e as duas voltas ao líder original passaram. Após a segunda troca simultânea, Chun-Li no J1 e Dhalsim no J2 ficaram na ação de virar em pé `$036` por 522 e 546 ticks, respectivamente, até o próximo comando de troca.

A etapa deve restaurar o ciclo completo do Guile e fazer passar o retorno à Postura Parada nas trocas normais de um lado e simultâneas. Os clipes e testes solicitados cobrem a revisão do dono. A Declaração de cada Lutador registra o ciclo verificado e as adaptações próprias. Roteiro, skill e livro de contagens registram os procedimentos reaproveitáveis e as quatro contagens. [Especificação de implementação da Postura Parada](../../../specs/special-ops-idle-stance/spec.md)

### Reproduction / Reprodução

The 48-frame clips at quarter speed are in `private/work/special-ops-idle-baseline/clipes/`. The SVC captures and logs are in `private/work/special-ops-idle-donor/`. Run these commands from the repository root to check the saved baseline, report the switch outcomes, and regenerate the clips. / _Os três clipes de 48 quadros a ¼ da velocidade ficam em `private/work/special-ops-idle-baseline/clipes/`. Capturas e logs do SVC ficam em `private/work/special-ops-idle-donor/`. Execute na raiz para conferir a referência salva, reportar o resultado das trocas e regenerar os clipes._

```powershell
python private/work/special-ops-idle-baseline/measure.py --existing
python private/work/special-ops-idle-baseline/verify_tags.py
python private/work/special-ops-idle-baseline/make_clips.py
```

The first clips anchored SVC to an early instance of the standing pose and included pre-fight dialogue. The refreshed clips select the first full loop after the SVC timer counts down to 59, and the second loop after KOF 2003 releases each fighter. Two uninterrupted SVC loops per fighter confirmed the same counts and holds in the table. The Guile clip now starts at SVC frame 2,747 and KOF 2003 frame 4,686. At elapsed tick 20 the KOF animation repeats and the SVC continues into the second half. The comparison measures animation fidelity. Combat timing and collision need their own tests. The private refresh scripts are `special-ops-idle-donor/live_idle.py` and `special-ops-idle-baseline/capture_native.py --live`, under `private/work/`.

_Os primeiros clipes alinharam o SVC a uma ocorrência antecipada da pose e incluíram diálogo de pré-luta. Os clipes refeitos usam o primeiro ciclo completo depois de o cronômetro do SVC cair para 59 e o segundo ciclo depois da liberação no KOF 2003. Dois ciclos consecutivos por lutador no SVC confirmaram as mesmas contagens e durações da tabela. O clipe do Guile agora começa no quadro 2.747 do SVC e no 4.686 do KOF 2003. No tick relativo 20, a animação do KOF reinicia e a do SVC segue pela segunda metade. A comparação mede fidelidade de animação. Tempos de combate e colisão terão testes próprios. Os scripts privados para renovar as capturas são `special-ops-idle-donor/live_idle.py` e `special-ops-idle-baseline/capture_native.py --live`, em `private/work/`._
