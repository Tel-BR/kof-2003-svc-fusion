---
title: "Special Operations trio specials and projectiles"
status: open
triage: ready-for-agent
---

# Special Operations trio specials and projectiles

## Problem statement

Guile, Dhalsim and Chun-Li now finish a complete basic fight in the approved candidate `cand-win`, but none of them has a special move. Pressing a special command does nothing, because the provisional `COMMAND_GUARD` keeps the imported fighters away from Ash Crimson's inherited command lists and nothing has replaced it. Without Sonic Boom, Yoga Fire or Kikoken the trio cannot be played as the fighters they are, and the next stages (supers and Leader Super, then throws) have nothing to cancel from or build on. No Native Dispatch Hook for a fighter exists yet in the repository.

The owner also finds the Import Stages slow to deliver. Basic Combat ran its full regression battery, two builds and per-part owner proofs on every delivery, and the owner stopped the last battery at 464 of 792 cases.

## Solution

Deliver one Import Stage for the specials and projectiles of the three fighters, with four ordered internal deliveries and one final stage approval, as the owner set in the [stage ticket](../../wayfinder/special-ops-trio/tickets/18-specials-and-projectiles-stage.md#resolution--resolução).

| Order | Delivery | Owner proof |
| --- | --- | --- |
| 1 | Guile's Sonic Boom end to end: charge read, special state, projectile, collision, Route F sound, damage and sprite anchors. It builds the first Native Dispatch Hooks for a fighter and every generic mechanism the stage needs. | Side-by-side clip. |
| 2 | Guile's remaining specials, including aerial ones. | Side-by-side clip per move, then play in Rehearsal. |
| 3 | Dhalsim's specials, including aerial ones, his aerial command attacks and the Yoga Teleport. | Side-by-side clip per move, then play in Rehearsal. |
| 4 | Chun-Li's specials, including aerial ones, and her aerial command attacks (Youshi Ken, Yousou Kyaku). Closes the stage. | Side-by-side clip per move, then play in Rehearsal. |

The rule of the earlier stages holds: **KOF 2003 decides input reading, rules, interaction, chip and gauge; SVC Chaos decides the move itself: drawings, timing, boxes, speed, trajectory and the fighter's own sounds.** Delivery 1 pays for the patterns once, so deliveries 2 to 4 are mostly Fighter Declaration data. The stage also runs lighter checks during iteration and keeps the full battery for its start and its end (see Delivery speed).

## User stories

1. As a player, I want each imported fighter to perform a special move when I enter its command, so that the trio plays as the fighters I know from SVC.
2. As a player, I want motion commands (quarter circles, dragon punch, half circles) to accept the same input windows as stock KOF 2003 fighters, so that the imported fighters feel like the rest of the roster.
3. As a player, I want Guile's and Chun-Li's charge specials to charge like Ash's, so that I do not have to relearn charge timing for imported fighters.
4. As a player, I want a charge to be kept or lost under the same conditions as a stock KOF 2003 charge fighter, so that charge partitioning works as I expect.
5. As a player, I want a special command to take priority over a normal pressed on the same frame the way stock KOF 2003 resolves it, so that I do not get a stray normal.
6. As a player, I want the button strength (A/C or B/D) to choose the light or heavy version of each special when SVC has both, so that I can control speed and range.
7. As a player, I want each special to draw the SVC animation with SVC timing and boxes, so that it looks and hits like the original move.
8. As a player, I want Sonic Boom, Yoga Fire and Kikoken to leave the hand at the point where SVC spawns them, so that projectiles do not appear from the floor or behind the fighter.
9. As a player, I want projectiles to travel at SVC speed along SVC's trajectory on both sides of the screen, so that their pace matches the original.
10. As a player, I want an imported projectile to clash with a stock KOF 2003 projectile by KOF 2003's rules, so that projectile wars between the two games are fair.
11. As a player, I want each fighter to have only as many projectiles on screen as KOF 2003 allows, so that I cannot flood the screen.
12. As a player, I want a projectile to disappear or continue by KOF 2003's rules when its thrower is hit, so that trading hits behaves like the rest of the game.
13. As a player, I want a projectile hit to remove about the same fraction of maximum life as in SVC, so that special damage is balanced like the normals already are.
14. As a player, I want chip damage on block and Power gauge gain from specials to follow KOF 2003, so that meter and guard rules stay consistent across the roster.
15. As a player, I want hits from specials to send the opponent into the reactions and knockdowns already installed, so that specials combine with the Basic Combat stage.
16. As a player, I want normals to cancel into specials exactly where SVC data allows, and nowhere else, so that combos follow ADR 0003.
17. As a player, I want Guile's Somersault Kick and his other specials, including aerial ones, so that his full special set is available.
18. As a player, I want Dhalsim's specials, including aerial ones, so that his zoning game works.
19. As a player, I want Dhalsim's aerial command attacks (back+A, back+C, back+B/D, down+C, down+D, as verified against SVC), so that his air game is complete.
20. As a player, I want Dhalsim's Yoga Teleport to vanish and reappear at SVC's destinations, with SVC's vanish time and invulnerability, so that the move keeps its identity even though KOF 2003 has no counterpart.
21. As a player, I want the Yoga Teleport's command to be read by the KOF 2003 reader, so that it is entered like any other special.
22. As a player, I want Chun-Li's specials, including aerial ones, so that her full special set is available.
23. As a player, I want Chun-Li's Youshi Ken (diagonal jump C,C) and Yousou Kyaku (down+B stomp) with their follow-ups on hit, block and whiff, so that her air game matches SVC.
24. As a player, I want each special's own voice and effects to play through Route F, so that the fighters sound like themselves.
25. As a player, I want every special to work the same on player 1 and player 2 sides, so that side does not change the move.
26. As a player, I want specials to leave the fighter in a controllable state when they end, are blocked or are interrupted, so that the fight never locks.
27. As a player, I want the CPU opponent to be able to use the imported specials without locking the game, so that arcade play stays stable.
28. As the owner, I want Sonic Boom delivered first, end to end, so that I can judge the whole pipeline on one move before it is repeated.
29. As the owner, I want one side-by-side clip per move, SVC beside the candidate with the boxes drawn, so that I can judge drawing, timing and spawn point without playing.
30. As the owner, I want to play each finished fighter in Rehearsal through `Jogar-Ensaio.cmd`, so that I can judge feel and command input myself.
31. As the owner, I want all of one delivery's clips handed to me at once, so that I review in one sitting instead of one move at a time.
32. As the owner, I want deliveries to come faster than in Basic Combat, without losing the checks that caught real bugs, so that the trio reaches supers sooner.
33. As the owner, I want the inventory of each fighter's specials measured from SVC data before any is built, so that scope is a fact, not a guess.
34. As the owner, I want the supers, the Exceed and Guile's charge-super input recorded during the same measurement when they show up, so that the supers stage starts with facts and no extra pass.
35. As the owner, I want no code reused from the failed Guile prototypes, so that old mistakes do not come back.
36. As an implementer, I want the command, special-state and projectile mechanisms built once in delivery 1, so that the later deliveries add data, not new machinery.
37. As an implementer, I want each special declared as one row of its fighter's declaration, from which the build and the replay scenarios are generated, so that adding a move is one change in one place.
38. As an implementer, I want a fixed, small check to run while iterating and the full battery only at the stage's start and end, so that each try costs minutes instead of hours.
39. As an implementer, I want the measured spawn points and sprite anchors stored with their SVC source address, so that a disagreement can be traced.
40. As an implementer of the next Import Round (Shotos), I want a Stage Playbook, a stage skill and sourced stage counts for specials, so that Hadoken and Shoryuken reuse this stage's patterns.

## Implementation decisions

### Starting point

- Start from `cand-win` and the [Basic Combat playbook](../../playbooks/basic-combat.md). Its rules, matrix statuses and banned shortcuts carry over unless this spec says otherwise.
- Basic Combat closed with part of its battery not rerun on `cand-win` (`idle_proof`, `intro_proof`, the Route F runtime tests and the rest of `trio_fault_replay`). Delivery 1 runs the full battery once on `cand-win` first. That run becomes the stage's baseline. A failure found there is fixed or recorded before Sonic Boom work starts.

### Inventory

- Each delivery that opens a fighter starts by measuring that fighter's special inventory in SVC's data and in MAME 0.289 on both sides: command, strengths, state sequence, animations with the SVC addresses that request them, boxes, spawned objects, spawn point, speed and trajectory, sound cues, and the cancel permissions of ADR 0003. Facts carry the `VERIFIED RUNTIME` / `VERIFIED STATIC` / `HYPOTHESIS` labels of the playbook.
- The inventory decides scope: every special, aerial ones included. Supers, the Exceed and Guile's charge-super input are recorded only if the same capture already shows them; they are not built here. Guile's charge supers stay undescribed until measured or described by the owner ([guile-adelheid ticket 35](../../wayfinder/guile-adelheid-slot/tickets/35-guile-charge-rule.md)). **Amended by the owner, 2026-12-10:** each fighter's ground command attacks (direction + button) are in scope too, delivered with that fighter.
- The legacy Guile material (the archived prototype hooks, the template-era moveset module and the compiler's old Guile special table that maps the Sonic Boom to Ash child objects) is not a source. Any value in it is re-derived from the measurement or dropped.

### Commands

- KOF 2003's command reader governs input windows, priority and charge for all three fighters. Charge follows Ash's rule, which is KOF 2003's usual one.
- `COMMAND_GUARD` keeps blocking Ash's inherited command directories; Quick Shift and template supers stay unreachable. The replacement it names comes into being here: the stock command check reads the imported fighter's own command records, registered in the per-ID command table the match stage already reserves.
- Command records are written for the imported fighter in KOF 2003's record format. A record parameter that comes from a stock fighter (for example a charge threshold) is named and read from the supplied program at build time, never typed by hand or copied as a table (ADR 0005).
- The main list carries the specials; the cancel list carries only the normal-to-special cancels SVC data permits (ADR 0003). No special-to-special cancel and no Super Cancel.

### Special states and Native Dispatch Hooks

- Each special is a state in the fighter's own state table. Its animation, boxes and step timing are ROM data compiled from SVC through the template-free pipeline, with matrix rows promoted to `VERIFIED` and the requesting SVC address recorded. The state leaves the provisional guard in the same change that installs it.
- **Amended by the owner, 2026-12-10 (ticket 01).** Stock KOF 2003 specials are data: each special state names a script in the fighter's own special-move table (`$07DC28`), and a shared interpreter runs it (`$02A600` for moves, `$02B07E` for projectiles); a script command (`$02A820`) creates the stock projectile object. Imported specials use that format: state progression and projectile spawn are script rows compiled from the Fighter Declaration, and the imported slot finds its own script table through a 68000 redirect like the other per-ID tables. Reason: KOF 2003's rules (clash, one projectile at a time, cancellation) then come from the stock interpreter itself, and no C is written for moves the scripts can express.
- Logic the scripts cannot express (expected: the Yoga Teleport's movement and invulnerability) runs as Native Dispatch Hooks in C (ADR 0004), calling KOF 2003's shared helpers. The ticket that first needs one builds the hook modules, the `--verify` registry and the `parallel-work.md` note below, and says why the scripts were not enough.
- The hook code is original C tracked under `src/`, one module per fighter plus one shared module for special states and projectiles, the dedicated-module direction of ADR 0005. It enters the native player the way Route F does, adapted into the player's dispatcher at build time. Slot ID alone decides fighter identity; no tag sniffing.
- The `--verify` oracle skips exactly the hooked routine addresses, listed in one registry, and nothing else.

### Projectiles

- An imported projectile is a KOF 2003 projectile object created through the stock object helpers, so the stock rules apply unchanged: clashes with stock projectiles, one projectile at a time per fighter, cancellation, and the outcome when the thrower is hit. **Amended by the owner, 2026-12-10:** a mid-height imported projectile must clash with high and low ones, so its declaration may give a taller box for meeting projectiles (`clash_height`); the attack box stays SVC's.
- Speed, trajectory and drawings come from SVC. Spawn point and sprite anchors are measured frame by frame against SVC on both sides (owner's warning); they can differ between the games.
- A projectile's hit, block and clash sounds are the stock KOF 2003 shared effects; its own sounds, if any, go through Route F.

### Damage, chip and gauge

- Adapted damage keeps the SVC fraction of maximum life, as for normals (SVC life 224, KOF 112), with KOF 2003 modifiers. The [Versus rules decision](../../wayfinder/versus-fusion/tickets/01-rules-fidelity.md#resolution) is the precedent. **Amended by the owner, 2026-12-10:** imported damage will be converted to KOF 2003's scale by [ticket 04](issues/04-convert-imported-damage-to-kof-2003-scale.md); until it lands the SVC fraction stays. Each imported projectile also brings its own vanishing frames from SVC.
- Chip damage, Power gauge gain and every other attack property follow what most stock KOF 2003 fighters do for a comparable special (projectile, rising attack, rush, aerial), read from the supplied program.

### Yoga Teleport

- Destinations, vanish time and invulnerability come from SVC; only the command is read by KOF 2003's reader. It is compared with SVC on its own side only, since it is outside the Shared Repertoire.

### Sound

- Each special's voice and own effects are declared in the trio's Route F manifest and the voice rows, one cue at a time, and proven with the Route F runtime tests. Stock sound ROMs and the `$016CC2` table stay stock.

### Delivery speed

The owner asked for faster deliveries. These rules apply to this stage and, by the owner's decision of 2026-12-10, to every later stage of the [trio map](../../wayfinder/special-ops-trio/map.md). They override the per-delivery battery of the Basic Combat playbook:

1. **Patterns once, data after.** Delivery 1 builds every generic mechanism: own command records, the special-state hook, the projectile object, damage rows, anchor measurement, the clip sheet and the declaration-driven scenarios. Deliveries 2 to 4 add declaration rows. A new mechanism there is allowed only for a move the patterns cannot express (the Yoga Teleport is expected to be one), and is called out in its ticket. **Amended by the owner, 2026-12-10:** ticket 01 finishes Guile first; making the projectile base generic (measurement and clip tools, motions, projectile shapes) belongs to ticket 02.
2. **One measurement pass per fighter.** A single MAME capture per fighter, both sides, records the whole inventory and every value the build needs into one private record. Tickets cite it instead of measuring move by move.
3. **Declaration-driven scenarios.** Each special is one row of its Fighter Declaration; the build and the native scenarios (both sides, plus the stock clash controls) are generated from that row.
4. **Three test tiers.**
   - *Focused*, while iterating: the delivery's own scenarios and matrix tests, one build.
   - *Hand-off*, when a delivery goes to the owner: the focused tier, one smoke scenario per earlier behavior per fighter on both sides (KO, movement, normals, reactions, knockdown, guard, last fighter, idle, intro), one Route F cue per stage, and two builds with all 20 ROM hashes compared.
   - *Full*, twice: the baseline on `cand-win` at the start of delivery 1, and at stage approval in delivery 4 (every native battery, every Route F runtime test, idle and intro proofs, full suite).
5. **One review per delivery.** All of a delivery's clips are handed over together as one clip sheet (one file per move, all made by the clip tool in one run), with the Rehearsal check, so the owner reviews once.
6. **Three tickets** (owner, 2026-12-10; first planned as four). Guile's ticket covers deliveries 1 and 2, with the Sonic Boom as an internal checkpoint whose clip the owner approves before the rest of Guile is built; Dhalsim and Chun-Li get one ticket each. The Fighter Declarations, Stage Playbook, stage skill and stage counts are acceptance criteria of delivery 4 (Chun-Li's ticket), not a separate ticket. Each ticket brings its measurement, sounds and tests with it.

### Parallel work

- Every delivery holds `rehearsal`, `program-rom`, `graphics-rom`, `sound-rom` and `import-tools`; `/to-tickets` declares them. The new per-fighter hook modules fall under `program-rom`; the first ticket that adds them updates that resource's description in `docs/agents/parallel-work.md` in the same commit.
- The deliveries are sequential: each starts from the previous delivery's approved candidate.

### Basic Combat tickets 12 and 13

- The aerial command attacks of [ticket 12](../special-ops-basic-combat/issues/12-aerial-commands-and-throws.md) are delivered here with each fighter. Its air throws go to the throws stage; its neutral-hop adjustment and wall jump stay in ticket 12.
- [Ticket 13](../special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md) stays as it is and does not block this stage.

## Testing decisions

- **Seams (owner, 2026-12-10): only the existing ones.**
  - The compiled matrix: verified SVC sites per special state, mapping status, command records in the fighter's own list, damage rows, Route F cue declarations.
  - The native match path: one scenario per special, strength, fighter and side, red on the previous candidate before installation; stock controls with Kyo for projectile clashes, as `guard_replay --stock` does for guard.
  - Route F runtime: each special's cue replayed one at a time against a silent twin and an `--unvoiced` control.
  - Deterministic candidate hashing.
- No C unit tests. The Native Dispatch Hooks are proven only through the native match path.
- A good test checks what the player and the owner can observe: the state entered after the input, the frames drawn, the projectile's position each frame, the collision outcome, HP lost as a fraction of maximum life, gauge gained, the sound cue and the state the fighter returns to. It never inspects a hook's internal variables.
- New native scenarios live in a dedicated specials runner beside `guard_replay` and `last_fighter_replay`, sharing their session and input-script tools, so the existing batteries keep their size.
- Prior art: `trio_fault_replay` (match path, both sides, worker pool and `--scenario` filter), `guard_replay --stock` (stock controls), `last_fighter_replay`, the compiler, normals and damage-row tests, `test_route_f_normals_runtime`, and the projectile detection of `svc_capture`.
- Comparison clips are lossless WebP with green hurtboxes, red attack boxes and yellow pushboxes, SVC beside the candidate, aligned by telemetry, with the frame JSON beside each. Clips, traces and captures stay under `private/`.
- Each ticket records its T/E/R/I stage counts in its Resolution.

## Out of scope

Supers, Leader Super, the Exceed, Super Cancels and Guile's charge supers (measurement only, when seen); all throws, air throws included; received grabs (ticket 13); KOF system mechanics such as rolls, Guard Cancel, Quick Shift and MAX; victory screens; Chun-Li's neutral-hop adjustment and wall jump (ticket 12).

## Further notes

- Source of the decisions: [stage ticket 18](../../wayfinder/special-ops-trio/tickets/18-specials-and-projectiles-stage.md#resolution--resolução). The proof levels there are the recommended defaults left uncorrected by the owner.
- The owner's main worry about Guile is code reused from earlier failed attempts; the inventory rule above is the guard against it.
- [Research 06](../../wayfinder/special-ops-trio/tickets/06-trio-sound-inventory.md) placed 385 pages of the trio's own sound in the specials stage (inferred split between specials and supers); the inventory confirms each cue.
- Tickets: [01 Guile](issues/01-guile-specials-with-sonic-boom-first.md), [02 Dhalsim](issues/02-dhalsim-specials-aerial-commands-and-yoga-teleport.md), [03 Chun-Li and stage approval](issues/03-chun-li-specials-aerial-commands-and-stage-approval.md). [Basic Combat ticket 12](../special-ops-basic-combat/issues/12-aerial-commands-and-throws.md) now waits for this stage as its bug fixer.

## Português (Brasil)

### Problema e solução

Guile, Dhalsim e Chun-Li já fazem uma luta básica completa no `cand-win`, mas nenhum tem golpe especial: o `COMMAND_GUARD` provisório afasta os importados das listas de comando herdadas do Ash e nada o substituiu. Ainda não existe Gancho Nativo de Despacho de lutador. O dono também acha as etapas lentas de entregar: o Combate Básico rodou a bateria inteira, duas montagens e provas por parte em toda entrega, e o dono parou a última bateria em 464 de 792 casos.

Entregar uma etapa de importação para especiais e projéteis dos três, com quatro entregas internas ordenadas e um aceite final, como decidido no ticket 18: (1) Sonic Boom do Guile de ponta a ponta, criando os primeiros Ganchos Nativos e todos os mecanismos genéricos (clipe lado a lado); (2) demais especiais do Guile, inclusive aéreos; (3) especiais do Dhalsim, aéreos, ataques aéreos de comando e Yoga Teleport; (4) especiais da Chun-Li, aéreos, Youshi Ken e Yousou Kyaku, fechando a etapa. Nas entregas 2 a 4, clipe lado a lado por golpe e depois jogar no Ensaio. **O KOF 2003 decide leitura de comando, regras, interação, raspão e barra; o SVC decide o golpe: desenhos, tempos, caixas, velocidade, trajetória e sons próprios.**

### Histórias de usuário

As 40 histórias acima, em resumo: o jogador quer cada especial com o comando, a carga e a prioridade do KOF 2003, o desenho, os tempos e as caixas do SVC, projéteis saindo da mão no ponto do SVC, com velocidade e trajetória do SVC, choque, limite na tela e anulação pelas regras do KOF 2003, dano pela fração da vida do SVC, raspão e barra do KOF 2003, cancelamentos conforme a ADR 0003, os aéreos e o Yoga Teleport com destinos, sumiço e invencibilidade do SVC, sons pela Rota F e o mesmo comportamento nos dois lados, sem travar a luta nem com a CPU. O dono quer o Sonic Boom primeiro, clipes por golpe entregues juntos, o Ensaio por lutador, entregas mais rápidas sem perder as checagens que já pegaram defeitos, o inventário medido antes de construir (com supers, Exceed e o comando dos supers de carga do Guile anotados se aparecerem na mesma captura) e nenhum código reaproveitado das tentativas fracassadas do Guile. O implementador quer os mecanismos feitos uma vez, cada especial como uma linha da declaração, testes rápidos durante as tentativas e roteiro, skill e contagens para a próxima rodada (Shotos).

### Decisões de implementação

- **Partida.** `cand-win` e o roteiro do Combate Básico. A entrega 1 roda a bateria completa uma vez no `cand-win`, que ficou com partes não rodadas no fechamento; esse resultado é a linha de base.
- **Inventário.** Cada lutador começa medindo seus especiais nos dados do SVC e no MAME 0.289, nos dois lados, com os rótulos de verificação do roteiro. Supers, Exceed e comando dos supers de carga do Guile só são anotados se a mesma captura já os mostrar. O material legado do Guile (ganchos do protótipo arquivado, módulo de golpes da era do molde, tabela antiga do compilador que liga o Sonic Boom a objetos filhos do Ash) não é fonte.
- **Comandos.** O leitor do KOF 2003 define janelas, prioridade e carga (regra do Ash). O `COMMAND_GUARD` continua bloqueando as listas herdadas do Ash; o leitor original passa a ler os registros de comando próprios do lutador, na tabela por ID já reservada. Parâmetro vindo de um original é nomeado e lido do programa na montagem. A lista de cancelamento só leva o que os dados do SVC permitem; sem especial em especial e sem Super Cancel.
- **Emenda do dono (10/12/2026, ticket 01).** Os especiais originais do KOF 2003 são dados: cada estado chama um script da tabela de golpes do próprio lutador (`$07DC28`), executado por um interpretador comum, e um comando de script (`$02A820`) cria o projétil original. Os importados usam esse formato, com scripts compilados da Declaração do Lutador e um desvio em 68000 para a vaga achar a própria tabela. Motivo: as regras do KOF (choque, um projétil por vez, anulação) vêm do próprio interpretador original, e nenhum C é escrito para golpes que os scripts expressam. Ganchos Nativos só para o que os scripts não expressam (esperado: Yoga Teleport); o primeiro ticket que precisar cria os módulos, o registro do `--verify` e a nota no `parallel-work.md`.
- **Estados e ganchos (texto original).** Cada especial é um estado da tabela própria do lutador, com dados compilados do SVC e linhas `VERIFIED`, saindo da guarda na mesma mudança. A lógica que as tabelas não expressam roda em Ganchos Nativos em C, em `src/`, um módulo por lutador e um compartilhado, entrando no player como a Rota F. A identidade vem só do ID da vaga. O `--verify` ignora só os endereços registrados.
- **Projéteis.** Objeto de projétil do KOF 2003 criado pelos helpers originais, com choque, um por vez, anulação e o caso de quem lançou apanhar pelas regras do KOF 2003; velocidade, trajetória e desenho do SVC; ponto de criação e âncoras medidos quadro a quadro nos dois lados.
- **Dano e barra.** Fração da vida máxima do SVC, como nos normais; raspão, barra e demais propriedades como a maioria dos originais faz num especial comparável.
- **Yoga Teleport.** Destinos, sumiço e invencibilidade do SVC; só o comando pelo leitor do KOF 2003; conferido só no lado do SVC.
- **Som.** Cada som próprio declarado na Rota F, um por vez; som original intocado.
- **Velocidade de entrega.** (1) Padrões uma vez, dados depois: a entrega 1 cria todos os mecanismos e as seguintes acrescentam linhas de declaração, com mecanismo novo só quando um golpe exigir (o Yoga Teleport deve ser um). (2) Uma captura por lutador cobre o inventário e todos os valores. (3) Cenários gerados da linha de cada especial na declaração. (4) Três níveis de teste: *foco* durante as tentativas (cenários e testes da entrega, uma montagem); *entrega* ao dono (foco, um cenário de fumaça por comportamento anterior por lutador nos dois lados, um som da Rota F por etapa, duas montagens com os 20 hashes); *completo* só duas vezes, no início sobre o `cand-win` e no aceite da etapa. (5) Uma revisão por entrega, com todos os clipes juntos e o Ensaio. (6) Três tickets (dono, 10/12/2026; antes eram quatro): o do Guile junta as entregas 1 e 2, com o Sonic Boom como marco interno cujo clipe o dono aprova antes do resto do Guile; Dhalsim e Chun-Li têm um cada; declarações, roteiro, skill e contagens são critérios da entrega 4 (ticket da Chun-Li). Por decisão do dono (10/12/2026), essas regras valem também para as etapas seguintes do mapa do trio.
- **Trabalho paralelo.** Cada entrega segura `rehearsal`, `program-rom`, `graphics-rom`, `sound-rom` e `import-tools`; os módulos de gancho entram em `program-rom`, cuja descrição o primeiro ticket atualiza. As entregas são sequenciais.
- **Tickets 12 e 13.** Os ataques aéreos de comando do ticket 12 vêm para cá; os arremessos aéreos vão para a etapa de arremessos; o ajuste do hop e o salto na parede ficam no ticket 12. O ticket 13 não bloqueia.

### Decisões de teste

- **Costuras (dono, 10/12/2026): só as existentes**: a matriz compilada, o fluxo nativo da luta (um cenário por especial, força, lutador e lado, vermelho antes da instalação, com controles originais usando o Kyo para o choque de projéteis), os testes da Rota F um som por vez e os hashes determinísticos. Sem testes unitários em C: os ganchos se provam pela luta nativa.
- Bom teste confere o que se vê e ouve: estado após o comando, quadros desenhados, posição do projétil por quadro, resultado do choque, fração de vida perdida, barra ganha, som e estado de volta; nunca variáveis internas do gancho.
- Os cenários novos ficam num executor próprio de especiais, ao lado de `guard_replay` e `last_fighter_replay`. Referências: `trio_fault_replay`, `guard_replay --stock`, `last_fighter_replay`, testes do compilador, dos normais e da Rota F, e a detecção de projéteis do `svc_capture`. Clipes, traces e capturas ficam em `private/`. Cada ticket registra T/E/R/I.

### Fora do escopo

Supers, Leader Super, Exceed, Super Cancels e os supers de carga do Guile (só medição, se aparecerem); todos os arremessos, inclusive aéreos; agarrões sofridos (ticket 13); sistemas do KOF; telas de vitória; ajuste do hop neutro e salto na parede da Chun-Li (ticket 12).

### Notas

As decisões vêm do ticket 18. A maior preocupação do dono com o Guile é reaproveitar código errado das tentativas anteriores; a regra do inventário protege contra isso. A pesquisa 06 colocou 385 páginas de som próprio na etapa de especiais (divisão inferida); o inventário confirma cada som. Tickets: 01 Guile, 02 Dhalsim, 03 Chun-Li e aceite da etapa; o ticket 12 do Combate Básico agora espera esta etapa como ajustador de bugs.
