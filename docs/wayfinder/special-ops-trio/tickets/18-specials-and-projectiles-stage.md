---
id: "18"
title: "Define the trio's Specials and Projectiles Import Stage, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: claude
blocked_by: ["17"]
---

# 18 Define the trio's Specials and Projectiles Import Stage, ready for /to-spec

## Question

How should the special moves and projectiles of Guile, Dhalsim and Chun-Li be cut and approved? The stage starts from the approved Basic Combat candidate `cand-win` and the [Basic Combat playbook](../../../playbooks/basic-combat.md). On 2026-12-10 the owner moved this stage ahead of throws (see the stage order in the map's Notes).

- Decide which special moves of each fighter are in scope, from an inventory measured in the SVC data, including Dhalsim's Yoga Teleport, which has no KOF 2003 counterpart.
- Decide how imported commands are read: KOF 2003's command reader or SVC timing for motion and charge inputs, and how the charge state of Guile's and Chun-Li's moves is kept ([ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md), [ADR 0005](../../../adr/0005-curated-tier-and-template-free-architecture.md)). No Native Dispatch Hook for a fighter exists yet in `src/`.
- Decide how projectiles behave against KOF 2003 rules: spawning, trajectory, collision with stock projectiles, limits on screen, and adapted damage, applying [ADR 0003](../../../adr/0003-imported-cancels-come-from-svc-data.md) for cancels.
- Decide the internal deliveries and their order (by mechanism or by fighter), and the owner proof for each: screenshot, side-by-side comparison clip or play in Rehearsal.
- Decide whether Basic Combat tickets 12 (aerial commands and throws) and 13 (received grabs) close before this stage, run alongside it, or move to the throws stage.

### Português (Brasil)

Como recortar e aprovar os golpes especiais e projéteis de Guile, Dhalsim e Chun-Li? A etapa parte do candidato aprovado do Combate Básico, `cand-win`, e do [roteiro do Combate Básico](../../../playbooks/basic-combat.md). Em 10/12/2026 o dono adiantou esta etapa para antes dos arremessos (veja a ordem das etapas nas notas do mapa).

- Decidir quais especiais de cada lutador entram, a partir de um inventário medido nos dados do SVC, incluindo o Yoga Teleport do Dhalsim, que não tem equivalente no KOF 2003.
- Decidir como os comandos importados são lidos: leitor de comandos do KOF 2003 ou tempos do SVC para meia-lua e carga, e como fica o estado de carga dos golpes do Guile e da Chun-Li ([ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md), [ADR 0005](../../../adr/0005-curated-tier-and-template-free-architecture.md)). Ainda não existe nenhum Gancho Nativo de Despacho de lutador em `src/`.
- Decidir como os projéteis se comportam pelas regras do KOF 2003: criação, trajetória, choque com projéteis originais, limite na tela e dano adaptado, aplicando o [ADR 0003](../../../adr/0003-imported-cancels-come-from-svc-data.md) aos cancelamentos.
- Decidir as entregas internas e a ordem delas (por mecânica ou por lutador) e a prova do dono de cada uma: print, clipe comparativo lado a lado ou jogar no Ensaio.
- Decidir se os tickets 12 (ataques aéreos de comando e arremessos aéreos) e 13 (agarrões sofridos) do Combate Básico fecham antes desta etapa, correm junto ou vão para a etapa de arremessos.

## Resolution / Resolução

### English

On 2026-12-10 the owner chose one Import Stage for the specials and projectiles of Guile, Dhalsim and Chun-Li, with ordered internal deliveries and one final stage approval.

| Order | Delivery | Owner proof |
| --- | --- | --- |
| 1 | Guile's Sonic Boom end to end: charge read, special state, projectile, collision, Route F sound, damage and sprite anchors. It builds the first Native Dispatch Hooks for a fighter. | Side-by-side clip. |
| 2 | Guile's remaining specials, including aerial ones. | Side-by-side clip per move, then play in Rehearsal. |
| 3 | Dhalsim's specials, including aerial ones, his aerial command attacks and the Yoga Teleport. | Side-by-side clip per move, then play in Rehearsal. |
| 4 | Chun-Li's specials, including aerial ones, and her aerial command attacks (Youshi Ken, Yousou Kyaku). | Side-by-side clip per move, then play in Rehearsal. |

The rules the specification must carry:

- **Scope.** Every special move of the three fighters, aerial specials and the aerial command attacks of [Basic Combat ticket 12](../../../specs/special-ops-basic-combat/issues/12-aerial-commands-and-throws.md) included. The stage starts by measuring each fighter's inventory in the SVC data. Since the inventory is being mapped anyway, it may also record the supers, the Exceed and Guile's charge-super input, as measurement only; implementing them stays in the supers stage.
- **Commands.** KOF 2003's command reader governs input windows, priority and charge for all three fighters, as decided for Guile in [guile-adelheid ticket 35](../../guile-adelheid-slot/tickets/35-guile-charge-rule.md). SVC supplies the move itself: drawings, timing, boxes and sound.
- **Projectiles.** KOF 2003 governs interaction: clashes with stock projectiles, one at a time, cancellation and what happens when the thrower is hit. SVC supplies speed, trajectory and drawings. Sprite anchors and the projectile's spawn point can differ between the games, so they are measured frame by frame against SVC on both sides (owner's warning).
- **Damage and gauge.** Adapted damage removes about the same fraction of maximum life as in SVC, as for normals. Chip damage on block and Power gauge gain follow KOF 2003.
- **Yoga Teleport.** It has no KOF 2003 counterpart, so destinations, vanish time and invulnerability come from SVC; only its command is read by KOF 2003's reader.
- **Cancels** follow [ADR 0003](../../../adr/0003-imported-cancels-come-from-svc-data.md). Super Cancels wait for the supers stage.
- **Outside this stage.** The air throws of ticket 12 move to the throws stage. [Ticket 13](../../../specs/special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md) stays as it is and does not block this stage.

The owner did not answer the proof question or the questions on tickets 12 and 13; the proof levels and their placement above are the recommended defaults stated to the owner and left uncorrected. The automated battery of the [Basic Combat playbook](../../../playbooks/basic-combat.md) applies to every delivery. Next: `/to-spec`.

### Português (Brasil)

Em 10/12/2026, o dono escolheu uma etapa de importação para os especiais e projéteis de Guile, Dhalsim e Chun-Li, com entregas internas ordenadas e um aceite final da etapa.

| Ordem | Entrega | Prova do dono |
| --- | --- | --- |
| 1 | Sonic Boom do Guile de ponta a ponta: leitura da carga, estado do especial, projétil, choque, som pela Rota F, dano e âncoras de sprite. Cria os primeiros Ganchos Nativos de Despacho de um lutador. | Clipe lado a lado. |
| 2 | Os demais especiais do Guile, inclusive os aéreos. | Clipe lado a lado por golpe e depois jogar no Ensaio. |
| 3 | Os especiais do Dhalsim, inclusive os aéreos, os ataques aéreos de comando e o Yoga Teleport. | Clipe lado a lado por golpe e depois jogar no Ensaio. |
| 4 | Os especiais da Chun-Li, inclusive os aéreos, e os ataques aéreos de comando (Youshi Ken, Yousou Kyaku). | Clipe lado a lado por golpe e depois jogar no Ensaio. |

Regras que a especificação precisa levar:

- **Escopo.** Todos os especiais dos três, incluindo os aéreos e os ataques aéreos de comando do ticket 12 do Combate Básico. A etapa começa medindo o inventário de cada lutador nos dados do SVC. Já que o mapeamento vai acontecer, ele pode registrar também os supers, o Exceed e o comando dos supers de carga do Guile, só como medição; a implementação fica na etapa de supers.
- **Comandos.** O leitor de comandos do KOF 2003 define janelas de entrada, prioridade e carga dos três, como já decidido para o Guile no ticket 35 do mapa guile-adelheid. Do SVC vem o golpe em si: desenhos, tempos, caixas e som.
- **Projéteis.** O KOF 2003 define a interação: choque com projéteis originais, um por vez, anulação e o que acontece quando quem lançou apanha. Do SVC vêm velocidade, trajetória e desenhos. As âncoras de sprite e o ponto de criação do projétil podem vir diferentes entre os jogos, então são medidos quadro a quadro contra o SVC nos dois lados (alerta do dono).
- **Dano e barra.** O dano adaptado tira mais ou menos a mesma fração da vida máxima que no SVC, como nos normais. O raspão na defesa e o ganho da barra de Power seguem o KOF 2003.
- **Yoga Teleport.** Sem equivalente no KOF 2003, destinos, tempo de sumiço e invencibilidade vêm do SVC; só o comando é lido pelo leitor do KOF 2003.
- **Cancelamentos** seguem o ADR 0003. Os Super Cancels esperam a etapa de supers.
- **Fora desta etapa.** Os arremessos aéreos do ticket 12 vão para a etapa de arremessos. O ticket 13 fica como está e não bloqueia esta etapa.

O dono não respondeu a pergunta da prova nem as dos tickets 12 e 13; os níveis de prova e os destinos acima são os padrões recomendados apresentados a ele e não corrigidos. A bateria automatizada do roteiro do Combate Básico vale para todas as entregas. Próximo: `/to-spec`.

## Comments

### 2026-12-10 — Specification written

The stage is specified in [`special-ops-specials`](../../../specs/special-ops-specials/spec.md). The owner confirmed the existing test seams only (no C unit tests) and asked for faster deliveries; the spec's "Delivery speed" section carries the resulting rules.

_PT-BR: A etapa está especificada em [`special-ops-specials`](../../../specs/special-ops-specials/spec.md). O dono confirmou só as costuras de teste existentes (sem testes unitários em C) e pediu entregas mais rápidas; a seção "Delivery speed" da spec traz as regras resultantes._
