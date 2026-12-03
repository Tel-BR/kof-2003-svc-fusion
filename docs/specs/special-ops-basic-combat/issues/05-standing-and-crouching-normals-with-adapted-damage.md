---
title: "Standing and crouching normals with adapted damage"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 05 Standing and crouching normals with adapted damage

[Parent specification](../spec.md) · Delivery 3 of 5

## What to build

Guile, Dhalsim and Chun-Li use their standing and crouching normal attacks (A, B, C, D, including the close and far variants KOF 2003 distinguishes). Each attack has its measured reach, startup, active frames, recovery, hitbox and hurtbox. It hits a stock opponent for approximately the same fraction of a life bar as in SVC under comparable conditions, following KOF 2003 rules for the applied modifiers. The [Versus rules decision](../../../wayfinder/versus-fusion/tickets/01-rules-fidelity.md#resolution) is the precedent for proportional damage.

The victim in this ticket is a stock fighter, whose reactions are already stock. The imported fighters' own reactions belong to ticket 07. Before a normal reads any per-fighter-ID table, prove that the imported slots do not fall back to Ash's entry (handoff pattern P3, ADR 0005).

_PT-BR: Guile, Dhalsim e Chun-Li usam os normais em pé e agachados (A, B, C, D, com as variantes de perto e de longe que o KOF 2003 distingue). Cada golpe tem alcance, início, quadros ativos, recuperação, hitbox e hurtbox medidos. Ele tira de um adversário original aproximadamente a mesma fração da barra de vida que no SVC em condições comparáveis, com os modificadores do KOF 2003; a decisão de regras do Versus é a referência. A vítima aqui é um lutador original, com reações originais. As reações dos importados são do ticket 07. Antes de um normal ler qualquer tabela por ID de lutador, provar que os slots importados não caem na entrada do Ash (padrão P3, ADR 0005)._

## Blocked by

- [04 Air movement with collision boxes](04-air-movement-with-collision-boxes.md)

## Acceptance criteria

- [ ] Red first: the `normal-*` scenarios of the native fault replay change from the guard outcome to the measured attack, and every standing and crouching normal has a scenario, for each fighter on both sides.
- [ ] Each normal uses `VERIFIED` animations, measured `rows.bin` hit data and measured hitboxes and hurtboxes. Startup, active frames and recovery match the source within the recorded tolerance.
- [ ] A damage table for each fighter's normals shows `HP lost / maximum HP` in SVC and in the candidate, with the raw HP values, the test conditions and an explanation of any difference (rounding, KOF 2003 modifiers).
- [ ] No imported slot reads Ash's per-ID data. Command dispatch for the normals is proven native.
- [ ] Attack voices and swing and impact sounds play through Route F, verified one attack at a time.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: side-by-side clips with hitbox and hurtbox overlays showing startup, contact and recovery, plus the damage table. Clips are kept under `private/`.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Teste vermelho primeiro: os cenários `normal-*` trocam o resultado da guarda pelo golpe medido, e cada normal em pé e agachado ganha um cenário, para cada lutador nos dois lados._
- _[ ] Cada normal usa animações `VERIFIED`, dados de golpe do `rows.bin` e caixas medidos. Início, quadros ativos e recuperação batem com a fonte dentro da tolerância registrada._
- _[ ] Tabela de dano dos normais de cada lutador com `vida perdida / vida máxima` no SVC e no candidato, valores de vida, condições do teste e explicação de diferenças (arredondamento, modificadores do KOF 2003)._
- _[ ] Nenhum slot importado lê dados do Ash por ID; o despacho de comandos dos normais é nativo e comprovado._
- _[ ] Vozes e sons de golpe e impacto pela Rota F, verificados um golpe por vez._
- _[ ] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: clipes lado a lado com hitbox e hurtbox sobrepostas mostrando início, contato e recuperação, mais a tabela de dano. Clipes em `private/`._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._
