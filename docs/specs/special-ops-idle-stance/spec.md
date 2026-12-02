---
title: "Special Operations trio Standing Idle"
status: closed
triage: ready-for-agent
---

# Special Operations trio Standing Idle

## Problem statement

The approved Rehearsal releases the round for all three Imported Characters. Guile's idle repeats after half the donor poses, and one simultaneous normal switch leaves two incoming fighters in their turn action until the next switch. Reliable standing idle gives the next Import Stage a verified starting position.

## Solution

Use the approved `cand-intro` as the baseline and measure SVC against KOF 2003 from the first standing step after a normal round start. Preserve Dhalsim's and Chun-Li's measured cycles, restore Guile's full donor cycle and ensure each incoming fighter reaches and repeats Standing Idle after a normal team switch. Use native replays for automation and short SVC vs. KOF 2003 clips for visual proof.

## User stories

1. As a player, I want each active fighter to leave the entrance and settle into its own standing pose on either side.
2. As a player, I want the full standing loop to follow the fighter's original rhythm while I give no input.
3. As a player, I want a fighter entering on a normal switch to face the opponent and resume standing idle, including when both players switch simultaneously.
4. As the owner, I want one side-by-side clip per fighter with the entire cycle and restart visible.
5. As the owner, I want automatic checks to catch repeated or missing poses, timing drift, a stalled turn, and regressions in the approved round entrance.
6. As a future implementer, I want the standing verification and measurements recorded so the next Import Round can reuse them.

## Implementation decisions

- Use the template-free per-fighter declarations and the KOF 2003 universal combat lifecycle. Read source data from the owner's dumps. Keep the imported frames and any derived data under `private/`.
- Compare each fighter's ordered displayed poses and holds, then confirm the return to the start. Compare the displayed palette for the tested colour selection, facing on both sides and the feet relative to the floor. The two games keep their own HUD, camera, announcer and stage art.
- For round start, anchor KOF 2003 to the first released frame in Standing Idle. In SVC, establish a live round from the countdown before using the standing-animation restart as a comparison anchor. Confirm the captured pose against telemetry. Anchor the post-switch continuity check to the incoming fighter and allow its entry and facing transition to finish.
- Keep the donor idle cycles silent. The donor standing scripts have no character-specific sound commands.

## Testing decisions

- Replay normal round starts with the trio covering both sides. Assert each first idle step, ordered holds, and stable repetition through two full cycles. Expected sequences are 8 × 5 ticks for Guile, 4 then 5 × 3 and 8 × 2 for Dhalsim, and 8 × 4 for Chun-Li.
- Replay both unilateral normal switches and the recorded simultaneous sequence. Check the active fighter's identity, correctly oriented entry and return to a repeating Standing Idle. A fighter that stays in the turn action until the next input fails the check. Track return timing in game ticks.
- Use the approved intro replays as regressions for selection and round release, and the MVS probing and side-by-side clip workflow as the comparison interface. Publish the three clips privately. The owner chose automated proof plus clips based on the prior visual review.
- Update the Fighter Declarations with measured cycles and evidence. Record the replay procedure, stage skill and four stage counts at implementation closure.

## Out of scope

Movement, jump trajectories, hitboxes and hurtboxes, normals, reactions, specials, supers, and the full Multi-Shift rules including Change Attack.

## Further notes

The baseline, remaining discrepancies and private reproduction commands are in the [Standing Idle decision](../../wayfinder/special-ops-trio/tickets/14-idle-stance-stage.md#resolution--resolução).

Update 2026-12-02: issue 02 found that Guile's compiled idle already plays 8 steps of 5 ticks. The "repeats after half the poses" reading came from pose-only telemetry, because the donor's second four poses repeat the first four images. Only the step counter tells the loops apart. See [issue 02](issues/02-restore-guile-idle-and-trio-parity.md#resolution--resolução).

## Português (Brasil)

### Problema e solução

O Ensaio aprovado libera o round com os três Personagens Importados. O Guile repete a animação depois de metade das poses, e uma troca normal simultânea deixa dois lutadores na ação de virar até a troca seguinte. Corrigir o ciclo do Guile e verificar que os três entram na Postura Parada inicial e voltam a ela depois das trocas normais, nos dois lados. Comparar com o SVC e preservar os ciclos medidos do Dhalsim e da Chun-Li.

### Histórias de usuário

1. Como jogador, quero que o lutador termine a intro na sua própria Postura Parada em qualquer lado.
2. Como jogador, quero ver todas as poses no ritmo original enquanto não dou comandos.
3. Como jogador, quero que o lutador que entra na troca normal se vire para o oponente e volte à Postura Parada, inclusive quando os dois trocam ao mesmo tempo.
4. Como dono, quero um clipe por lutador mostrando o ciclo inteiro e o reinício.
5. Como dono, quero testes que encontrem poses puladas ou repetidas, desvio de ritmo, travamento ao virar e regressões na intro aprovada.
6. Como implementador, quero reaproveitar a verificação e as medidas desta etapa na próxima Rodada de Importação.

### Implementação e testes

- Partir do `cand-intro` aprovado, usando as declarações sem molde e o ciclo normal do KOF 2003. Ler os dados dos dumps do dono e manter quadros e demais dados derivados em `private/`.
- Comparar ordem e duração das poses, retorno ao início, paleta da cor escolhida, orientação nos dois lados e pés em relação ao chão. Cada jogo mantém seu cenário, câmera, HUD e narrador. Os ciclos do SVC não têm comandos de som próprios na Postura Parada.
- Na saída da intro do KOF 2003, usar como âncora o primeiro quadro liberado em Postura Parada. No SVC, confirmar que o cronômetro começou a contar antes de usar o reinício da animação em pé como âncora. Conferir o quadro desenhado com a sonda. Verificar dois ciclos completos nos dois lados. Guile tem 8 × 5 ticks, Dhalsim tem 4, depois 5 × 3 e 8 × 2, e Chun-Li tem 8 × 4.
- Repetir as trocas normais de um lado por vez e a sequência de trocas simultâneas. Conferir identidade, orientação e retorno do lutador que entra a um ciclo estável. O teste deve falhar quando a ação de virar persiste até a próxima entrada do jogador.
- Fazer regressão da seleção e da liberação da intro. Gerar os três clipes em privado e registrar os ciclos nas Declarações dos Lutadores. Entregar Roteiro da etapa, skill e as quatro contagens no fechamento da implementação.

### Fora do escopo

Movimentação, arcos de pulo, hitboxes e hurtboxes, normais, reações, especiais, supers e as regras completas do Multi-Shift, incluindo Change Attack.

### Evidência

A medição inicial, as discrepâncias e os comandos privados para reprodução estão na [decisão da Postura Parada](../../wayfinder/special-ops-trio/tickets/14-idle-stance-stage.md#resolution--resolução).

Atualização de 02/12/2026: a issue 02 achou que a Postura Parada compilada do Guile já toca 8 passos de 5 ticks. A leitura "repete após metade das poses" vinha da telemetria de pose, porque as quatro últimas poses do doador repetem as quatro primeiras imagens. Só o contador de passo distingue os ciclos. Veja a [issue 02](issues/02-restore-guile-idle-and-trio-parity.md#resolution--resolução).
