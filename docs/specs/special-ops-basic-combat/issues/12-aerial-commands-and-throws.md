---
title: "Neutral hop, wall jump and Basic Combat bug fixes"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 12 Neutral hop, wall jump and Basic Combat bug fixes

[Parent specification](../spec.md) · After the specials and projectiles stage

## What to build

Deliver Chun-Li's approved neutral-hop adjustment and her wall jump, and fix the Basic Combat bugs found along the way. This ticket is the stage's bug fixer (owner, 2026-12-10): any Basic Combat defect found while building the specials stage that is not fixed in its own ticket is recorded under `## Comments` here, with its evidence, and fixed in this ticket.

The aerial command attacks (Chun-Li's Youshi Ken and Yousou Kyaku, Dhalsim's aerial command attacks) moved to the [specials and projectiles stage](../../special-ops-specials/spec.md) ([02](../../special-ops-specials/issues/02-dhalsim-specials-aerial-commands-and-yoga-teleport.md), [03](../../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md)). Chun-Li's Ryuusei Raku and Guile's Flying Mayor air throws moved to the throws stage. Dhalsim's Yoga Teleport is in the specials stage; aerial supers belong to the supers stage.

_PT-BR: Entregar o ajuste aprovado do hop neutro da Chun-Li e o salto dela na parede, e corrigir os defeitos do Combate Básico encontrados no caminho. Este ticket é o ajustador de bugs da etapa (dono, 10/12/2026): qualquer defeito do Combate Básico achado durante a etapa de especiais e não corrigido no próprio ticket é registrado aqui em `## Comments`, com a evidência, e corrigido neste ticket. Os ataques aéreos de comando (Youshi Ken e Yousou Kyaku da Chun-Li, ataques aéreos do Dhalsim) foram para a etapa de especiais e projéteis (tickets 02 e 03). Os arremessos aéreos (Ryuusei Raku da Chun-Li e Flying Mayor do Guile) foram para a etapa de arremessos. O Yoga Teleport está na etapa de especiais; supers aéreos ficam na etapa de supers._

## Blocked by

- [11 Fighter Declarations, Stage Playbook, Stage Skill and Stage Counts](11-fighter-declarations-stage-playbook-skill-and-counts.md)
- [special-ops-specials 03 Chun-Li's specials, aerial command attacks and stage approval](../../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md)

## Acceptance criteria

- [ ] Chun-Li uses the directional normal on a neutral hop whenever the neutral and directional attacks differ, including D. Verify the vertical hop arc, attack contact and landing on both sides, and keep the neutral full jump's normal available.
- [ ] Verify Chun-Li's wall jump (Sankaku Tobi) at both walls. Away from the wall, keep the [airborne jump-restart regression](04-air-movement-with-collision-boxes.md#2026-12-05--airborne-jump-restart-after-an-action-button) green.
- [ ] Every Basic Combat bug recorded under `## Comments` is fixed red first (a native scenario that fails before the fix), or the owner moves it elsewhere.
- [ ] Verify both player sides in the normal match path, run the test tier the specials spec sets for a hand-off (its "Delivery speed" rules) and verify the rebuilt Rehearsal candidate. Repoint the shortcut when the parallel-work protocol permits.

_PT-BR:_

- _[ ] Chun-Li usa o normal direcional no hop neutro quando os golpes neutro e direcional são distintos, inclusive com D. Conferir o arco vertical, o contato e o pouso nos dois lados e preservar o normal do pulo neutro completo._
- _[ ] Conferir o salto da Chun-Li (Sankaku Tobi) nas duas paredes. Longe da parede, manter verde o teste contra o reinício indevido de pulo no ar._
- _[ ] Cada defeito do Combate Básico registrado em `## Comments` é corrigido com teste vermelho primeiro, ou o dono o leva para outro lugar._
- _[ ] Conferir os dois lados no fluxo normal de luta, rodar o nível de teste de entrega definido na spec de especiais e verificar o candidato recompilado do Ensaio. Reapontar o atalho quando o protocolo de trabalho paralelo permitir._

## References / Referências

- [Arcade SVC move guide / Guia do SVC arcade](https://gamefaqs.gamespot.com/arcade/577829-svc-chaos-snk-vs-capcom/faqs/24105)
- [KOF 2003 wall-jump findings / Pesquisa do salto na parede no KOF 2003](../../../wayfinder/from-scratch-fighter/tickets/04-neutral-template-and-engine-boundary.md)

## Comments

### 2026-12-10 — Split by the specials stage decision

The owner's [specials stage decision](../../../wayfinder/special-ops-trio/tickets/18-specials-and-projectiles-stage.md#resolution--resolução) moves this ticket's aerial command attacks (Chun-Li's Youshi Ken and Yousou Kyaku, Dhalsim's aerial command attacks) into the specials and projectiles stage, delivered with each fighter. Chun-Li's and Guile's air throws move to the throws stage. The neutral-hop adjustment and the wall jump were not discussed and stay in this ticket, which stays open.

_PT-BR: A [decisão da etapa de especiais](../../../wayfinder/special-ops-trio/tickets/18-specials-and-projectiles-stage.md#resolution--resolução) leva os ataques aéreos de comando deste ticket (Youshi Ken e Yousou Kyaku da Chun-Li, ataques aéreos de comando do Dhalsim) para a etapa de especiais e projéteis, entregues com cada lutador. Os arremessos aéreos da Chun-Li e do Guile vão para a etapa de arremessos. O ajuste do hop neutro e o salto na parede não foram discutidos e ficam neste ticket, que continua aberto._

### 2026-12-10 — Bug fixer after the specials stage

By the owner's decision while the specials tickets were cut, the moved criteria were removed from this ticket, it now waits for the specials stage, and it collects the Basic Combat bugs found along the way.

_PT-BR: Por decisão do dono ao criar os tickets de especiais, os critérios que saíram foram retirados deste ticket, ele passa a esperar a etapa de especiais e reúne os defeitos do Combate Básico encontrados no caminho._
