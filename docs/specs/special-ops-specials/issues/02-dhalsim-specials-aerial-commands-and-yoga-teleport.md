---
title: "Dhalsim's specials, aerial command attacks and Yoga Teleport"
triage: ready-for-agent
status: open
assignee: claude
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 02 Dhalsim's specials, aerial command attacks and Yoga Teleport

[Parent specification](../spec.md) · Delivery 3 of 4

## What to build

When the player enters one of Dhalsim's special commands, Dhalsim performs the SVC move: Yoga Fire, Yoga Flame and every other special in his SVC inventory, aerial ones included, on both sides. In the air, his command attacks (starting from back+A, back+C, back+B/D, down+C and down+D, as verified against SVC) work as in SVC. The Yoga Teleport vanishes and reappears at SVC's destinations with SVC's vanish time and invulnerability, while its command is read by KOF 2003's reader.

Start from ticket 01's approved candidate. The specials and aerial command attacks are Fighter Declaration rows on top of ticket 01's patterns. The Yoga Teleport is the expected new mechanism (KOF 2003 has no counterpart); it is compared with SVC on its own side only, since it is outside the Shared Repertoire. The aerial command attacks come here from [Basic Combat ticket 12](../../special-ops-basic-combat/issues/12-aerial-commands-and-throws.md).

_PT-BR: Quando o jogador faz um comando de especial do Dhalsim, ele executa o golpe do SVC: Yoga Fire, Yoga Flame e todos os outros especiais do inventário, inclusive aéreos, nos dois lados. No ar, os ataques de comando (a partir de trás+A, trás+C, trás+B/D, baixo+C e baixo+D, conforme o SVC) funcionam como no SVC. O Yoga Teleport some e reaparece nos destinos do SVC, com o tempo de sumiço e a invencibilidade do SVC, mas o comando é lido pelo leitor do KOF 2003. Partir do candidato aprovado do ticket 01. Especiais e ataques aéreos de comando são linhas da Declaração do lutador sobre os padrões do ticket 01. O Yoga Teleport é o mecanismo novo esperado, conferido só no lado do SVC. Os ataques aéreos de comando vêm do ticket 12 do Combate Básico._

## Blocked by

- [01 Guile's specials, with Sonic Boom first and the shared specials patterns](01-guile-specials-with-sonic-boom-first.md)

## Acceptance criteria

- [ ] **One measurement pass.** A single MAME 0.289 capture of Dhalsim, both sides, records his whole special and aerial-command inventory, the Yoga Teleport's destinations, vanish time and invulnerability, and every value the build needs, into one private record with verification labels. Supers and the Exceed are noted only if the same capture shows them.
- [ ] **Red first:** the specials runner gains one scenario per special, strength, aerial command attack and side, generated from the declaration rows, plus Yoga Fire clash controls with Kyo. They fail on ticket 01's candidate.
- [ ] Each special and aerial command attack: KOF 2003 command reading and priority (in the air, priority over ordinary aerial normals), SVC drawings, timing, boxes, trajectory, contact and landing, `VERIFIED` matrix rows with requesting SVC addresses.
- [ ] Yoga Fire (and any other projectile): spawn point and anchors match SVC frame by frame on both sides; speed and trajectory from SVC; clash, one at a time and the outcome when Dhalsim is hit follow stock KOF 2003.
- [ ] Yoga Teleport: every SVC destination, vanish time and invulnerability window verified against SVC; the command goes through KOF 2003's reader; the new mechanism is called out in this ticket with its reason.
- [ ] Damage by SVC's fraction; chip, gauge and properties as stock comparable specials; cancels only by ADR 0003; Route F cues one at a time; Dhalsim always returns to a controllable state, also with the CPU.
- [ ] **Ground command attacks** (direction + button), added by the owner on 2026-12-10: every one Dhalsim has in SVC, measured in this ticket's capture, with KOF 2003's reader and priority and SVC drawings, timing, boxes, movement and sound, a scenario and a clip each, built as in ticket 01.
- [ ] **Hand-off tier** green, two builds with 20 identical ROM hashes.
- [ ] Owner proof: one clip sheet with every move, then the owner plays Dhalsim in Rehearsal. The shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Stage counts (T/E/R/I) recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] **Uma passada de medição** do Dhalsim nos dois lados, com especiais, ataques aéreos de comando e os valores do Yoga Teleport, num registro privado com rótulos de verificação._
- _[ ] **Vermelho primeiro:** um cenário por especial, força, ataque aéreo de comando e lado, gerado da declaração, mais controles de choque com o Kyo; falham no candidato do ticket 01._
- _[ ] Cada golpe com leitura e prioridade do KOF 2003 e desenho, tempo, caixas, trajetória, contato e pouso do SVC, com linhas `VERIFIED`._
- _[ ] Yoga Fire com ponto de criação e âncoras do SVC quadro a quadro nos dois lados e interação pelas regras do KOF 2003._
- _[ ] Yoga Teleport com destinos, sumiço e invencibilidade do SVC e comando pelo leitor do KOF 2003; mecanismo novo justificado aqui._
- _[ ] Dano pela fração do SVC, raspão e barra como os originais, cancelamentos pela ADR 0003, sons pela Rota F, volta ao controle também com a CPU._
- _[ ] **Golpes de comando no chão**, acrescentados pelo dono em 10/12/2026: todos os que Dhalsim tem no SVC, feitos como no ticket 01, cada um com cenário e clipe._
- _[ ] Nível *entrega* verde, duas montagens com 20 hashes iguais._
- _[ ] Prova do dono: folha de clipes e depois o Ensaio com o Dhalsim; atalho reapontado conforme o passo 5._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-10 — Carried over from ticket 01 (claude)

Owner (2026-12-10): imported projectiles must be built to be reused (more fighters, projectile supers later); ticket 01 finishes Guile first and this ticket makes the base generic. What is Guile-only today:

- Motions: the reader records and the scenarios know only the two charge motions (taken from Ash). Yoga Fire needs quarter-circle forward.
- Projectile shape: one object per strength, straight line, one speed, one looping animation, one hit, same damage for both strengths.
- `match.special_rules` compares only against Ash's charge move; the Route F cue test and `declarations()` name only the Sonic Boom and Guile.
- The SVC projectile capture and the side-by-side clip tool are private scripts tied to the Sonic Boom. They should find the thrower's projectile by itself and work from the declaration rows.

- Clash: each projectile row now chooses its `clash_height` (owner, 2026-12-10, ticket 01). Ask the owner whether Yoga Fire and Kikoken are mid, high or low, and run the four `clash-*` rules for them.

Suggested order: map every projectile behaviour (stock KOF 2003, supers included, and the trio's SVC inventory) so the declaration format is settled once; implement each shape when a real move uses it.

SVC measurement already in hand (MAME 0.289, against an idle Guile): Yoga Fire is quarter-circle forward + A/C, animations `$080`/`$081`, damage 12–14 of 224 (`private/work/special-ops-specials/measure/damage_pass.py`). The damage rule changes in [ticket 04](04-convert-imported-damage-to-kof-2003-scale.md) (owner, 2026-12-10).

_PT-BR: O dono quer a base de projéteis reaproveitável (outros lutadores e, depois, supers). O ticket 01 termina o Guile primeiro; este ticket torna genéricos os comandos (hoje só as duas cargas), as formas de projétil (hoje só reta, um acerto), os testes e as ferramentas de medição e clipe, presas ao Sonic Boom. Já medido no SVC: Yoga Fire é quarto de círculo para frente + A/C, animações `$080`/`$081`, dano de 12 a 14 em 224._

### 2026-12-10 — Yoga Fire's vanishing effect (claude)

Owner (2026-12-10): each imported projectile brings its own vanishing frames from SVC; the shared impact spark stays KOF 2003's. Yoga Fire has its own (MAME 0.289, `VERIFIED RUNTIME`): on a clash with the Sonic Boom a red ember stays and fades for about a dozen frames, and a remnant of it also follows the impact spark on a hit. On a hit SVC also tints the burned opponent; check what KOF 2003 does for a fire projectile. Capture: `private/work/special-ops-specials/measure/vanish_dhalsim.py`. The projectile script has no vanishing state yet: the state after "struck" deletes the object at once (`special_moves.projectile_action`).

_PT-BR: Cada magia importada traz o próprio sumiço do SVC; a faísca de impacto continua a do KOF. O Yoga Fire tem o dele: uma brasa vermelha que se apaga, no choque e depois da faísca no acerto. A base ainda não tem estado de sumiço: hoje o objeto é apagado na hora._

### 2026-12-10 — Ground command attacks in scope (claude)

Owner (2026-12-10): Dhalsim's ground command attacks belong to this ticket, besides the aerial ones. Inventory them in the same SVC capture.

_PT-BR: Os golpes de comando no chão também são deste ticket; levantar na mesma captura._

### 2026-12-10 — Sibling reconciliation from ticket 01 closure (antigravity)

[Ticket 01](01-guile-specials-with-sonic-boom-first.md#resolution) closed with owner approval on `private/work/special-ops-specials/cand-guile` (`271-pd.bin` SHA-256 `8478dd8ba6807486dcd7cd2777fb9e380c5caece2f8d8d0153d615359146e397`, `route-f.bin` `4f4f35a94f1bf84cd458033b32887bc6c322be085c1fbf20675b0ebfb9def512`, 20/20 identical ROM hashes). None of ticket 02's acceptance criteria were already met. Reusable step-2 mechanisms now in the codebase for Dhalsim to build on: effect state table `$079772` (`KIND_EFFECT = 8`), `CANCEL_REDIRECT` (`$03C6DC`) for ADR 0003 per-frame special cancels and light-punch rapid chains, and SVC `op=$FB` translation to KOF 2003 `CMD_VELOCITY_ADD` (`$04`) in `special_moves._step_action`.

_PT-BR: O [ticket 01](01-guile-specials-with-sonic-boom-first.md#resolução) fechou aprovado pelo dono em `private/work/special-ops-specials/cand-guile` (`271-pd.bin` `8478dd8...`, `route-f.bin` `4f4f35a...`). Nenhum critério do ticket 02 foi cumprido ainda. Mecanismos reaproveitáveis já prontos do passo 2: tabela de efeitos `$079772` (`KIND_EFFECT = 8`), `CANCEL_REDIRECT` (`$03C6DC`) para cancelamentos rápidos e especiais pela ADR 0003, e tradução de `op=$FB` para `CMD_VELOCITY_ADD` (`$04`)._
