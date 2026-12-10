---
title: "Special Operations trio Basic Combat"
status: open
triage: ready-for-agent
---

# Special Operations trio Basic Combat

## Problem statement

With Guile, Dhalsim and Chun-Li, the current Rehearsal can stall on `DOWN` after the active fighter runs out of life. Temporary guards keep several other combat inputs and reactions from locking the fight. The trio needs a complete basic fight on the approved `cand-hardened` baseline, starting with KO and team progression.

## Solution

Deliver one Import Stage for all three fighters, with five ordered internal deliveries and one final stage approval. Use the measured Shared Repertoire for comparisons with SVC. Use stock KOF 2003 for its team flow and its own rules. The [KO research](../../wayfinder/special-ops-trio/tickets/16-ko-and-team-replacement-research.md) must establish the KO states and the handoff to `$03F` before the KO delivery is designed or implemented.

## User stories

1. As a player, I want a fighter whose life reaches zero to fall and leave active play so I can finish the fight.
2. As a player, I want the next available teammate to enter and regain control after a KO, and the round to end when the last fighter falls.
3. As a player, I want to move on the ground and in the air with working collision boxes so spacing and contact are readable.
4. As a player, I want standing, crouching and aerial normal attacks to resolve their reach, contact and recovery consistently.
5. As a player, I want normal attack damage to preserve approximately the same fraction of a life bar under comparable conditions.
6. As a player, I want hits, knockdowns, wake-ups and dizzy reactions to progress to their intended outcome so I can continue the fight.
7. As a player, I want standing and crouching defense to engage, block eligible attacks and release correctly.
8. As the owner, I want to compare motion, collision and contact on video and test control and team flow in Rehearsal.
9. As an implementer, I want reusable stage checks and sourced fighter measurements for the next Import Round.

## Implementation decisions

| Order | Internal delivery | Owner proof |
| --- | --- | --- |
| 1 | KO, lie-down, defeat of the final fighter and entry of the next teammate | Rehearsal. Play a KO with a teammate available and a KO on the last fighter. Check the defeated fighter leaves active play and the new fighter can be controlled. |
| 2 | Ground and air movement, pushboxes and hurtboxes during movement | Side-by-side clips. Show displacement, jump trajectory and the relevant boxes over the action. Prove KOF-only movement against KOF 2003. |
| 3 | Standing, crouching and aerial normals | Side-by-side clips with hitbox and hurtbox overlays plus the adapted-damage comparison. Show startup, contact and recovery. |
| 4 | Non-KO hit reactions, including knockdown, wake-up and dizzy | Side-by-side clips and Rehearsal. Show the reaction and its recovery or next state. |
| 5 | Basic standing and crouching defense, including the reaction to a blocked attack | Rehearsal. Check guard entry, hold while blocking and release using verified attacks. |

- Start from the [Basic Combat handoff](../trio-runtime-bug-diagnosis/basic-combat-handoff.md). Install a measured state with its required data and prove it through the normal match path. Use the template-free pipeline. Keep provisional guards for the states they still cover and implement the KO lifecycle through its measured behavior.
- In matched hit scenarios, compare `HP lost / maximum HP` on each side and show the underlying HP values and percentages with the normal clips. Follow KOF 2003 rules for the applied modifiers. Record the test conditions and explain rounding and engine effects when reporting differences. The [Versus rules decision](../../wayfinder/versus-fusion/tickets/01-rules-fidelity.md#resolution) is the precedent for proportional damage.
- Include each part's verified fighter-specific audio through Route F. Keep the original KOF 2003 sound files and stock sound table as specified in the handoff.
- KO while guarding is deferred to delivery 5. The owner observed that a KO differs slightly when life runs out while the fighter is blocking. Research 16 measured only KOs from a hit reaction (`$0F0`/`$0FE` → `$0DA`). Delivery 1 covers that path only. Delivery 5 measures the guarding KO in stock KOF 2003 and SVC and implements it.
- Owner decisions for delivery 1 (2026-12-03). The incoming teammate enters through the stock KOF 2003 `$03F`, with its handler, arc and timing unchanged. Its actions `$384`/`$385` play the fighter's SVC poses that match what stock fighters show there. An imported winner plays its SVC win pose in `$0C3`, so the win pose is in scope; victory screens are not.
- Owner decision (2026-12-03): the last-fighter part of delivery 1 ([ticket 02](issues/02-last-fighter-ko-round-end-and-svc-win-pose.md)) moves to the end of the stage, after ticket 10 and before ticket 11. Until normals exist the imported fighters cannot KO anyone, so an imported win cannot be produced or proven earlier.
- Owner decision (2026-12-09): [ticket 02](issues/02-last-fighter-ko-round-end-and-svc-win-pose.md) also covers the time-over loss and the draw game. The imported fighter shows its SVC time-over pose in stock `$0C4`; a time-over winner shows its SVC win pose in `$0C3`. Victory screens stay out of scope.

- Owner decision (2026-12-06). When an imported fighter has distinct neutral and directional aerial normals, a neutral hop uses the directional version by default and keeps the vertical hop arc. Declare and verify exceptions per fighter and button. Across 36 stock KOF 2003 fighters, 20 neutral-hop D attacks matched only the directional poses and 3 matched only the neutral poses in both ascent and descent. For C the counts were 13 and 3. These comparisons ignore pose duration. Chun-Li follows this rule, including neutral hop+D. [Ticket 12](issues/12-aerial-commands-and-throws.md) applies and verifies the decision in play.

## Testing decisions

- Use the existing native fault replay and normal match path. Cover Guile, Dhalsim and Chun-Li on both sides. For KO, use the research to write checks for zero HP, lie-down, correct teammate identity and return of control, and round completion when the last fighter is defeated.
- When a delivery replaces a guard outcome with measured behavior, update the corresponding replay expectation in the same change, red first. Keep the other replay scenarios and the Standing Idle, intro and Route F batteries green according to the handoff. Build twice and compare all 20 ROM hashes. At implementation, verify and repoint the Rehearsal shortcut as the parallel-work protocol allows.
- Capture comparable action phases and confirm them with telemetry. Save the clips, overlays, traces and other game-derived materials under `private/`. Verify the owner proof in the table for every part. Use the verified normals as a repeatable stimulus for reactions and defense.
- At stage closure, update the three Fighter Declarations and produce one Stage Playbook, stage skill and set of four stage counts for Basic Combat.

## Out of scope

Throws, specials and projectiles, supers and Leader Super, full KOF system mechanics such as rolls, Guard Cancel and Quick Shift, and victory screens. The imported winner's SVC win pose is in scope (delivery 1). Existing guard and transition coverage remains part of the regression battery.

## Further notes

The scope and proof decisions are recorded in the [Basic Combat Wayfinder ticket](../../wayfinder/special-ops-trio/tickets/17-basic-combat-stage.md#resolution--resolução). The KO measurement ticket can run independently of this specification. Its findings are a prerequisite of the KO delivery. The implementation tickets are under [`issues/`](issues/). Each one brings its own verified Route F sounds.

[Ticket 12](issues/12-aerial-commands-and-throws.md) tracks Chun-Li's hop adjustment and wall jump and fixes the Basic Combat bugs found during the [specials stage](../special-ops-specials/spec.md), after that stage closes; the aerial command attacks moved to the specials stage and the air throws to the throws stage (owner, 2026-12-10). [Ticket 13](issues/13-received-grabs-from-every-kof-throw.md) tracks the trio receiving every stock KOF 2003 throw, special grab and super grab, with KOF mechanics and SVC universal victim poses.

## Português (Brasil)

### Problema e solução

No Ensaio atual de Guile, Dhalsim e Chun-Li, zerar a vida do lutador ativo pode deixar a luta parada em `DOWN`. Guardas provisórias evitam travamentos em outros comandos e reações. O trio precisa completar uma luta básica a partir do `cand-hardened` aprovado, começando pelo KO e a progressão da equipe.

Entregar uma etapa de importação para os três, em cinco entregas internas ordenadas e com um aceite final da etapa. Comparar com o SVC no Repertório Comum e seguir o KOF 2003 original nas regras próprias e na progressão da equipe. A [pesquisa de KO](../../wayfinder/special-ops-trio/tickets/16-ko-and-team-replacement-research.md) precisa estabelecer os estados de KO e a passagem a `$03F` antes de desenhar ou implementar a primeira entrega.

### Histórias de usuário

1. Como jogador, quero que o lutador sem vida caia e saia da luta para que ela possa terminar.
2. Como jogador, quero que o próximo parceiro disponível entre com controle após o KO e que o round termine se cair o último lutador.
3. Como jogador, quero me mover no chão e no ar com caixas de colisão funcionais para entender distância e contato.
4. Como jogador, quero que os normais em pé, agachados e aéreos tenham alcance, contato e recuperação consistentes.
5. Como jogador, quero que o dano dos normais preserve aproximadamente a mesma fração da barra de vida em condições comparáveis.
6. Como jogador, quero que golpes recebidos, quedas, levantadas e tontura cheguem ao desfecho esperado para que a luta continue.
7. Como jogador, quero entrar na guarda em pé e agachada, bloquear golpes elegíveis e sair da guarda corretamente.
8. Como dono, quero comparar movimento, caixas e contato em vídeo e testar controle e progressão de equipe no Ensaio.
9. Como implementador, quero reaproveitar os testes da etapa e as medidas com fonte na próxima Rodada de Importação.

### Decisões de implementação

| Ordem | Entrega interna | Prova do dono |
| --- | --- | --- |
| 1 | KO, queda, derrota do último lutador e entrada do próximo parceiro | Ensaio. Jogar um KO com parceiro disponível e outro no último lutador. Conferir a saída do derrotado e o controle de quem entra. |
| 2 | Movimentação no chão e no ar, caixas de empurrão e de vulnerabilidade em movimento | Clipes lado a lado. Mostrar deslocamento, trajetória do pulo e as caixas relevantes durante a ação. Validar movimentos exclusivos do KOF com o KOF 2003. |
| 3 | Normais em pé, agachados e aéreos | Clipes lado a lado com hitbox e hurtbox sobrepostas e comparação de dano adaptado. Mostrar início, contato e recuperação. |
| 4 | Reações fora do KO, incluindo queda, levantar e tontura | Clipes lado a lado e Ensaio. Mostrar a reação e a recuperação ou a passagem ao estado seguinte. |
| 5 | Defesa básica em pé e agachada, incluindo a reação ao bloqueio | Ensaio. Conferir entrada, manutenção durante o bloqueio e saída da guarda com ataques já verificados. |

- Partir do [handoff de Combate Básico](../trio-runtime-bug-diagnosis/basic-combat-handoff.md). Instalar cada estado medido junto com os dados que ele precisa e comprová-lo pelo fluxo normal da luta. Usar o pipeline sem molde. Preservar as guardas provisórias onde ainda se aplicam e implementar o ciclo de KO pelo comportamento medido.
- Em cenários comparáveis, mostrar `vida perdida / vida máxima` em cada jogo, com os valores de vida que geraram os percentuais. Aplicar os modificadores segundo as regras do KOF 2003. Registrar as condições e explicar o efeito de arredondamentos e das regras do jogo quando houver diferença. A [decisão de regras do Versus](../../wayfinder/versus-fusion/tickets/01-rules-fidelity.md#resolução) é a referência para dano proporcional.
- Incluir os sons próprios de cada parte pela Rota F, depois de verificados. Preservar os arquivos de som e a tabela original do KOF 2003 conforme o handoff.
- O KO durante a defesa fica para a entrega 5. O dono observou que o KO funciona um pouco diferente quando a vida acaba com o lutador defendendo. A pesquisa 16 só mediu o KO a partir da reação a um golpe (`$0F0`/`$0FE` → `$0DA`). A entrega 1 cobre só esse caminho. A entrega 5 mede o KO na defesa no KOF 2003 e no SVC originais e o implementa.
- Decisões do dono para a entrega 1 (03/12/2026). O parceiro entra pelo `$03F` do KOF 2003 original, com handler, arco e tempo inalterados. As ações `$384`/`$385` tocam as poses do lutador no SVC que correspondem ao que os originais mostram nelas. O importado vencedor faz a pose de vitória do SVC em `$0C3`, então a pose de vitória entra no escopo; as telas de vitória não.
- Decisão do dono (03/12/2026): a parte de último lutador da entrega 1 ([ticket 02](issues/02-last-fighter-ko-round-end-and-svc-win-pose.md)) vai para o fim da etapa, depois do ticket 10 e antes do ticket 11. Sem normais os importados não nocauteiam ninguém, então a vitória do importado não pode ser produzida nem provada antes.
- Decisão do dono (09/12/2026): o [ticket 02](issues/02-last-fighter-ko-round-end-and-svc-win-pose.md) também cobre a derrota no tempo e o empate. O importado faz a pose de fim de tempo do SVC no `$0C4` original; quem vence no tempo faz a pose de vitória do SVC no `$0C3`. As telas de vitória seguem fora do escopo.

- Decisão do dono (06/12/2026). Quando um importado tem normais aéreos neutro e direcional distintos, o hop neutro usa por padrão a versão direcional e mantém a trajetória vertical. Declare e verifique as exceções por lutador e botão. Dos 36 lutadores do KOF 2003 original, 20 usavam no hop neutro com D apenas as poses do direcional e 3 apenas as do neutro, tanto na subida como na descida. Para o C, foram 13 e 3. A comparação ignora a duração das poses. Chun-Li segue essa regra, inclusive no hop neutro com D. O [ticket 12](issues/12-aerial-commands-and-throws.md) aplica a decisão e a verifica em jogo.

### Decisões de teste

- Reusar o replay de falhas e o fluxo de luta normal. Cobrir Guile, Dhalsim e Chun-Li dos dois lados. Para KO, partir das medidas para testar vida zerada, queda, identidade do próximo parceiro, devolução do controle e encerramento após a derrota do último lutador.
- Ao substituir uma expectativa de guarda pelo comportamento medido, atualizar o cenário correspondente na mesma mudança, com teste vermelho primeiro. Manter verdes os demais cenários e as baterias de Postura Parada, intro e Rota F do handoff. Montar duas vezes e comparar os 20 hashes. Na implementação, verificar e reapontar o atalho do Ensaio conforme o protocolo de trabalho paralelo.
- Capturar fases comparáveis da ação e confirmá-las com telemetria. Guardar em `private/` os clipes, sobreposições, traces e demais materiais derivados dos jogos. Cumprir a prova do dono em cada parte. Usar os normais já verificados como estímulo repetível para testar reações e defesa.
- No fechamento, atualizar as três Declarações dos Lutadores e entregar um Roteiro da etapa, a skill e as quatro contagens do Combate Básico.

### Fora do escopo

Arremessos, especiais e projéteis, supers e Leader Super, mecânicas completas dos sistemas do KOF como esquivas, Guard Cancel e Quick Shift, e telas de vitória. A pose de vitória do SVC do importado vencedor está no escopo (entrega 1). As verificações atuais das guardas e transições continuam na bateria de regressão.

### Acompanhamento do repertório aéreo do trio

O [ticket 12](issues/12-aerial-commands-and-throws.md) reúne o ajuste do hop e o salto na parede da Chun-Li e corrige os defeitos do Combate Básico achados durante a [etapa de especiais](../special-ops-specials/spec.md), depois que ela fechar; os ataques aéreos de comando foram para a etapa de especiais e os arremessos aéreos para a de arremessos (dono, 10/12/2026). O [ticket 13](issues/13-received-grabs-from-every-kof-throw.md) reúne os agarrões sofridos pelo trio em todos os agarrões normais, especiais e supers dos originais do KOF 2003, com a mecânica do KOF e as poses universais de vítima do SVC.
