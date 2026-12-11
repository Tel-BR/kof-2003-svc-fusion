---
title: "Convert imported damage to KOF 2003's scale"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, import-tools]
---

# 04 Convert imported damage to KOF 2003's scale

[Parent specification](../spec.md) · Owner decision of 2026-12-10, from [ticket 01](01-guile-specials-with-sonic-boom-first.md)

## What to build

Every imported move takes a share of the life bar in line with KOF 2003's fighters, keeping SVC's proportions between moves: **SVC decides how strong a move is next to another, KOF 2003 decides the scale.** Today an imported move takes SVC's fraction of maximum life, so Guile, Dhalsim and Chun-Li hit weaker than the stock fighters.

This amends the combat-numbers rule of the [Versus rules decision](../../../wayfinder/versus-fusion/tickets/01-rules-fidelity.md#resolution) for imported hit damage, and it changes damage already approved in Basic Combat.

First hit on an idle opponent, same fighter in both games (MAME 0.289 and the stock program):

| Fighter | Move | SVC (of 224) | KOF 2003 (of 112) | KOF share ÷ SVC share |
| --- | --- | --- | --- | --- |
| Iori | close C / floor wave A | 16 / 13 | 11 / 11 | 1.4 / 1.7 |
| Terry | close C / Power Wave A | 15 (two hits) / 14 | 12 / 11 | 1.6 / 1.6 |
| Ryo | close C / Kooken C | 18 / 18 | 12 / 16 | 1.3 / 1.8 |

Starting factors, estimates from three fighters: **1.4 for normals, 1.7 for projectiles**, applied to SVC's share of the bar. What the owner approved as the expected result: Sonic Boom near 10–11 (today 6) and Guile's close C near 12–13 (today 9).

## Blocked by

- [01 Guile's specials, with Sonic Boom first and the shared specials patterns](01-guile-specials-with-sonic-boom-first.md) (same files, branch not merged)

## Acceptance criteria

- [ ] Before building, the factors are checked on more fighters that exist in both games, and moves that are neither normals nor projectiles (rising attacks, rushes, throws, multi-hit) are measured. If the sample moves a factor or needs a third one, the owner decides with the numbers in front of them.
- [ ] One conversion rule in one place (today `normal_attacks.adapted_damage`; confirm every damage path goes through it), with the factors named and their evidence recorded. Stock fighters' damage is untouched.
- [ ] Sonic Boom takes 10–11 and Guile's close C 12–13 of 112 on an idle opponent; one table lists every imported move of the three fighters, before and after.
- [ ] Chip and guard damage, stun and gauge are listed before and after; any change to them is the owner's decision.
- [ ] Damage tests updated to the new rule, red first; **Hand-off tier** green, two builds with 20 identical ROM hashes.
- [ ] Owner proof: the before and after table, then the owner plays in Rehearsal. The shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] The rule is written into the Versus rules decision, the spec and the Basic Combat playbook, replacing the SVC-fraction text.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR: **Converter o dano importado para a escala do KOF 2003** (decisão do dono, 10/12/2026). O SVC decide a proporção entre os golpes; o KOF 2003 decide a escala. Hoje os importados batem mais fraco que os originais. Fatores de partida, estimados com três lutadores: 1,4 nos normais e 1,7 nos projéteis; resultado esperado: Sonic Boom em 10–11 (hoje 6) e o C de perto do Guile em 12–13 (hoje 9). Antes de montar, conferir os fatores com mais lutadores e medir os golpes que não são normais nem projéteis; se um fator mudar, o dono decide com os números na mão. Uma regra num lugar só, sem tocar no dano dos originais; tabela de antes e depois de todos os golpes; dano de defesa, tontura e barra só mudam se o dono decidir. Altera dano já aprovado no Combate Básico. Bloqueado pelo ticket 01 (mesmos arquivos)._

## Comments

### 2026-12-11 — Two phases (ADR 0012) (claude)

This ticket runs in the two phases of [ADR 0012](../../../adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md). **High-reasoning phase:** the first criterion (the factors checked on more fighters, the other move kinds measured, the owner's decision with the numbers) and the audit of every damage path, ending with a `Low-reasoning plan` comment here. **Low-reasoning phase:** the single conversion rule, the before-and-after tables, the tests red first, the hand-off tier, the Rehearsal and the documents to update.

_PT-BR: Este ticket roda nas duas fases da ADR 0012. **Raciocínio alto:** o primeiro critério (fatores conferidos em mais lutadores, outros tipos de golpe medidos, decisão do dono com os números) e a auditoria de todos os caminhos de dano, terminando com um comentário `Low-reasoning plan` aqui. **Raciocínio baixo:** a regra única de conversão, as tabelas de antes e depois, os testes vermelhos, o nível de entrega, o Ensaio e os documentos a atualizar._
