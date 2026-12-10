---
title: "Aerial commands and throws"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 12 Aerial commands and throws

[Parent specification](../spec.md) · After Basic Combat

## What to build

Deliver the trio's aerial command attacks, Chun-Li's wall jump and the aerial throws for Chun-Li and Guile. Include the approved neutral-hop adjustment for Chun-Li. Treat Dhalsim's Yoga Teleport and aerial supers as part of their respective import stages.

_PT-BR: Entregar os ataques aéreos de comando do trio, o salto na parede da Chun-Li e os arremessos aéreos de Chun-Li e Guile. Incluir o ajuste aprovado para o hop neutro da Chun-Li. O Yoga Teleport e os supers aéreos do Dhalsim ficam nas respectivas etapas de importação._

## Blocked by

- [11 Fighter Declarations, Stage Playbook, Stage Skill and Stage Counts](11-fighter-declarations-stage-playbook-skill-and-counts.md)

## Acceptance criteria

- [ ] Chun-Li uses the directional normal on a neutral hop whenever the neutral and directional attacks differ, including D. Verify the vertical hop arc, attack contact and landing on both sides, and keep the neutral full jump's normal available.
- [ ] Verify Chun-Li's wall jump (Sankaku Tobi) at both walls. Away from the wall, keep the [airborne jump-restart regression](04-air-movement-with-collision-boxes.md#2026-12-05--airborne-jump-restart-after-an-action-button) green.
- [ ] Verify the input windows, jump eligibility and priority over ordinary normals for Chun-Li's diagonal jump C,C (Youshi Ken) and down+B stomp (Yousou Kyaku). Check first C into stomp and follow-ups after the stomp hits, is blocked or misses, applying [ADR 0003](../../../adr/0003-imported-cancels-come-from-svc-data.md).
- [ ] Inventory and verify Dhalsim's aerial command attacks against arcade SVC. Start with back+A, back+C, back+B/D, down+C and down+D. Check input priority, trajectory, contact and landing for each verified variant.
- [ ] Verify Chun-Li's Ryuusei Raku and Guile's Flying Mayor aerial throws. Check the supported inputs, target distance and height, outcomes with an ineligible target, priority over aerial normals and Multi-Shift inputs, and when both fighters regain control.
- [ ] Verify both player sides in the normal match path, run the handoff regression battery and verify the rebuilt Rehearsal candidate. Repoint the shortcut when the parallel-work protocol permits.

_PT-BR:_

- _[ ] Chun-Li usa o normal direcional no hop neutro quando os golpes neutro e direcional são distintos, inclusive com D. Conferir o arco vertical, o contato e o pouso nos dois lados e preservar o normal do pulo neutro completo._
- _[ ] Conferir o salto da Chun-Li (Sankaku Tobi) nas duas paredes. Longe da parede, manter verde o teste contra o reinício indevido de pulo no ar._
- _[ ] Conferir janelas de comando, pulos permitidos e prioridade sobre os normais para o C,C no pulo diagonal (Youshi Ken) e a pisada com baixo+B (Yousou Kyaku). Testar a passagem do primeiro C para a pisada e as continuações quando a pisada acerta, é defendida ou erra, conforme a ADR 0003._
- _[ ] Inventariar e verificar os ataques aéreos de comando do Dhalsim no SVC arcade. Partir de trás+A, trás+C, trás+B/D, baixo+C e baixo+D. Conferir prioridade do comando, trajetória, contato e pouso de cada variante confirmada._
- _[ ] Conferir os arremessos aéreos da Chun-Li (Ryuusei Raku) e do Guile (Flying Mayor). Testar os comandos aceitos, a distância e a altura do alvo, o que acontece sem alvo elegível, a prioridade sobre normais aéreos e comandos do Multi-Shift e quando os dois lutadores recuperam o controle._
- _[ ] Conferir os dois lados no fluxo normal de luta, executar a bateria de regressão do handoff e verificar o candidato recompilado do Ensaio. Reapontar o atalho quando o protocolo de trabalho paralelo permitir._

## References / Referências

- [Arcade SVC move guide / Guia do SVC arcade](https://gamefaqs.gamespot.com/arcade/577829-svc-chaos-snk-vs-capcom/faqs/24105)
- [KOF 2003 wall-jump findings / Pesquisa do salto na parede no KOF 2003](../../../wayfinder/from-scratch-fighter/tickets/04-neutral-template-and-engine-boundary.md)

## Comments

### 2026-12-10 — Split by the specials stage decision

The owner's [specials stage decision](../../../wayfinder/special-ops-trio/tickets/18-specials-and-projectiles-stage.md#resolution--resolução) moves this ticket's aerial command attacks (Chun-Li's Youshi Ken and Yousou Kyaku, Dhalsim's aerial command attacks) into the specials and projectiles stage, delivered with each fighter. Chun-Li's and Guile's air throws move to the throws stage. The neutral-hop adjustment and the wall jump were not discussed and stay in this ticket, which stays open.

_PT-BR: A [decisão da etapa de especiais](../../../wayfinder/special-ops-trio/tickets/18-specials-and-projectiles-stage.md#resolution--resolução) leva os ataques aéreos de comando deste ticket (Youshi Ken e Yousou Kyaku da Chun-Li, ataques aéreos de comando do Dhalsim) para a etapa de especiais e projéteis, entregues com cada lutador. Os arremessos aéreos da Chun-Li e do Guile vão para a etapa de arremessos. O ajuste do hop neutro e o salto na parede não foram discutidos e ficam neste ticket, que continua aberto._
