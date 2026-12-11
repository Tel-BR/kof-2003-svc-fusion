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

### 2026-12-11 — Measurement pass (MAME 0.289) and KOF 2003 reader facts (claude)

One scripted pass, Dhalsim mirror match (SVC ID `$14`), every trial from the same round start on both sides, in three batches of the same script (79 trials × 2 sides). Private record: `private/work/special-ops-specials/measure/dhalsim/dhalsim-specials-record.md` (tools `pass.py`, `analyze.py`, `evals.py`; runs under `measure/runs/dh-*`). Timings, animations, spawn points and motion are identical on both sides; damage varies by 1–2 as it did for Guile.

**Inventory (VERIFIED STATIC, evaluators `$021A8E` standing, `$021CD6` crouching; SVC keeps the air cases inside the standing evaluator).**

| Move | SVC action | Command | Where |
| --- | --- | --- | --- |
| Yoga Fire | `$050B6E` | quarter circle forward + A/C | ground |
| Yoga Flame | `$050C9E` | half circle back + A/C | ground |
| Yoga Blast | `$050E78` | half circle back + B/D | ground |
| Yoga Teleport forward / back | `$050FC0` / `$0510D2`; air `$051100` / `$05135C` | forward-down-down/forward or back-down-down/back + **A+C or B+D together** | ground and air (height ≥ 32 px) |
| Ground command attacks | `$052068` back + A/B/C/D; `$05213E` down-forward + A/C; `$0521B6` down-forward + B/D (slides); `$0524E2` D during the dash start | ground |
| Aerial command attacks | `$0522BE` back + A/B/C/D; `$0523B0` down + C/D (dives) | air (height ≥ 32 px) |

Supers `$05149C` (ground) and `$05138A` (air) and the Exceed `$051694` were only seen in the program; nothing built. There is no other aerial special besides the teleport.

**Runtime (VERIFIED RUNTIME, both sides).**
- Yoga Fire: A 40 frames, C 39; the fireball is first drawn on frame 15, 56 px ahead and 64 px up, straight at 4 (A) / 7 (C) px per frame; on hit it plays its own vanishing animation (the "ember" of the earlier comment). Hit 13–14 of 224.
- Yoga Flame: A 38, C 39 frames; the flame object appears on frame 19/20 attached to Dhalsim. Hit 18–20.
- Yoga Blast: an anti-air (whiffs a standing opponent); B 48 / D 64 frames on whiff, 33 on hit; hit 21–23 against a jump.
- **Yoga Teleport:** ground 64 frames (vanish 15 + hidden 31 + reappear 18); **no hurtbox on frames 0–45**, the move happens on frame 46. A+C moves 32 px, B+D 160 px, forward or back; the stage edge clamps it and the pushboxes correct it (a long forward teleport lands behind the opponent). A heavy Yoga Fire thrown at him passed through during the vanish, no damage. In the air: the same 46 frames, then he falls from the same height and **may attack during the fall** (air normals, both aerial command attacks, the air super).
- Ground command attacks: back + A (an upward punch) / B / C (two hits) / D: 20/34/46/41 frames, no movement; down-forward + A/C are long low stretched punches (hit 9–11 from round-start distance); down-forward + B/D are slides (+37/+55 px, hit 10/15); D during the dash start is a long high kick (hit 19).
- Aerial command attacks: back + A/B/C/D last until landing (C hit 15 when pressed late in a jump; A/B/D were not made to hit, their damage comes from SVC's table); down + C / D are dives at 6.5 px per frame (hit 15–17).

**KOF 2003 reader facts (VERIFIED STATIC, stock program, for the generic base).**
- The motion patterns live in a small step table at `$0790AE` (read by `$029D80`). Pattern `$03` is quarter circle forward (the most used: 140 stock special records), `$04` quarter circle back, `$05` forward-down-down/forward, `$06` its back version, `$09` half circle forward, `$0A` half circle back. So every motion Dhalsim needs is already in KOF 2003's own reader; the declaration can name the motion and the build can find its pattern number in the supplied program (ADR 0005) instead of borrowing a fixed fighter's record.
- Two buttons pressed together are an existing record form: the stock climax supers require A+C together. So the teleport command is read by KOF 2003's reader as SVC asks (A+C or B+D).
- Air specials and aerial command attacks are records in the same list as the ground ones, marked as air in the record (one stock fighter has the same quarter-circle-back + B record twice, once for the ground and once for the air). The stock aerial command attacks (direction + button in the air) exist in the same form.
- Today `CANCEL_REDIRECT` lets a registered import start any command from any state below `$40`; whether jumps fall in that range, and so whether ground records could fire in the air, still has to be checked at runtime (H).

**What this means for the Yoga Teleport (H until built).** Its three parts look expressible as script data without C: the vanish and reappear are SVC animations, the invulnerability is "no hurtbox" frames (what SVC itself does), and the move is one instant shift with the stage and pushbox clamp (`CMD_VELOCITY_ADD`, already used by Guile's command attacks). If the build confirms it, the new mechanism is only the air teleport's fall that allows attacks. Decisions for the owner follow below.

_PT-BR: **Medição (MAME 0.289) e fatos do leitor do KOF 2003.** Uma passada com o Dhalsim contra ele mesmo, cada tentativa a partir do mesmo início de round nos dois lados (registro privado em `measure/dhalsim/`). Tempos, animações, pontos de criação e deslocamentos são iguais nos dois lados; o dano varia 1–2, como no Guile. **Inventário:** Yoga Fire (quarto de círculo + A/C), Yoga Flame (meia-lua para trás + A/C), Yoga Blast (meia-lua para trás + B/D, anti-aéreo), Yoga Teleport para frente e para trás (Shoryu ou Shoryu invertido + A+C ou B+D juntos), também no ar; no chão, golpes de comando com trás + A/B/C/D, baixo-frente + A/C (socos longos baixos), baixo-frente + B/D (rasteiras) e D no início da corrida; no ar, trás + A/B/C/D e baixo + C/D (mergulhos). Supers e Exceed só vistos no programa. **Teleporte:** 64 quadros no chão, sem caixa de dano do quadro 0 ao 45 (um Yoga Fire atravessou sem dano), deslocamento de 32 px com socos e 160 px com chutes, limitado pela borda e pelas caixas de empurrão; no ar, depois de reaparecer ele cai e pode atacar. **Leitor do KOF 2003:** todos os movimentos do Dhalsim já existem na tabela de padrões do KOF (`$0790AE`), dois botões juntos já existem (supers climax com A+C) e os especiais e golpes de comando aéreos são registros marcados como aéreos na mesma lista. Assim a base fica genérica: a declaração diz o movimento e a montagem acha o padrão no programa fornecido. O teleporte parece caber em dados de script, sem C; falta confirmar na montagem._

### 2026-12-11 — Owner decisions and Low-reasoning plan (claude)

High-reasoning phase done ([ADR 0012](../../../adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md)); the build plan below is the low-reasoning phase's plan. Open points it must settle: whether ground records fire in the air under today's `CANCEL_REDIRECT`, whether KOF 2003's jump-fall state accepts attacks (decision 3), and whether "no hurtbox" frames also keep Dhalsim from being thrown during the vanish (KOF 2003 throws may not use hurtboxes; if not, the high phase returns).

**Owner decisions (2026-12-11).**
1. **Yoga Fire clash height: mid, as the Sonic Boom** (`clash_height` 33–97 px); the attack box stays SVC's. Run the four `clash-*` rules for it.
2. **Yoga Teleport: KOF 2003 scripts, C only if something does not fit**, as for Guile. Any part that needs a Native Dispatch Hook is called out here with its reason; that ticket then also adds the hook modules, the `--verify` registry and the `parallel-work.md` note.
3. **Air teleport: Dhalsim may attack during the fall, as in SVC** (air normals, aerial command attacks; the air super is out of scope). Preferred route: end the move in KOF 2003's own jump-fall state if it already accepts attacks; otherwise a small new mechanism, called out here.
4. **D during the run: at any point of the run** (KOF 2003 state `$023`, which the imported Dhalsim uses for forward-forward), not only its first frames as in SVC. No stock fighter has a command attack that depends on running, so this needs a small new condition (expected in `CANCEL_REDIRECT`: target allowed from `$023`), called out here.

**Build plan (next session).** Start from `cand-guile`; worktree `private/worktrees/special-ops-specials-02`, branch `impl/special-ops-specials-02`.
1. *Generic base (spec "Delivery speed" 1, owner 2026-12-10).* Motions by name → KOF pattern number found in the supplied program by its decoded step shape (`$0790AE`; quarter circle forward `$03`, half circle back `$0A`, forward-down-down/forward `$05`, back version `$06`; the two charge motions keep working), with the record's other bytes from the most common stock record of that type (ADR 0005); two-button records (A+C, B+D) in the stock climax-super form; air records in the stock air form (air flag, minimum height). Projectile row gains its vanishing animation; Flame/Blast are attached flame objects (effect table `$079772` pattern), not travelling projectiles. `specials_replay` learns the new motions, air entry and two-button presses; the measurement and clip tools find the thrower's projectile by itself.
2. *Red first:* `dhalsim_round.SPECIALS` rows from the record above, scenarios generated on both sides plus Yoga Fire clash controls with Kyo; they must fail on `cand-guile`.
3. *Install:* specials (Fire, Flame, Blast), the teleport (ground and air), ground and aerial command attacks, run + D; check at runtime whether ground records can fire in the air under today's `CANCEL_REDIRECT` (if so, it is a Basic Combat bug for ticket 12 or fixed here).
4. Route F cues, damage by SVC fraction, ADR 0003 cancels, CPU safety, hand-off tier, clip sheet, Rehearsal.

_PT-BR: **Decisões do dono (11/12/2026).** (1) Yoga Fire choca como magia média, igual ao Sonic Boom (33 a 97 px). (2) Yoga Teleport em scripts do KOF 2003, C só se algo não couber, justificado aqui. (3) No teleporte aéreo o Dhalsim pode atacar na queda, como no SVC (normais e golpes de comando aéreos; o super aéreo fica fora). (4) O D durante a corrida sai em qualquer ponto da corrida, não só no começo. **Plano:** base genérica (movimento pelo nome → padrão achado no programa do KOF, registros de dois botões e aéreos no formato original, sumiço próprio do projétil, ferramentas sem amarra ao Sonic Boom), cenários vermelhos gerados da declaração do Dhalsim, instalação, sons, dano, cancelamentos, CPU, nível de entrega, folha de clipes e Ensaio._

### 2026-12-11 — Build progress: generic command records and the red scenarios (claude)

Done on `impl/special-ops-specials-02` (commits `df6642b`, `eab290d`; the six modified `throw_victims` / `trio_fault_replay` files of the main checkout are not part of them).

- **Generic command records (`import_slot/special_records.py`).** A record is built from a motion name, the buttons and the state; the motion's pattern number is found in the supplied program by its decoded steps (`$0790AE`), and every other byte is the most common stock value (ADR 0005). Checked against the stock program: the builder reproduces byte for byte every stock one-button special (ground and air) and the stock command attacks of the directions it knows. Reader facts behind it (VERIFIED STATIC, `$029510` and its sub-checks): record `+3` bit 1 = buttons held, bits 6-7 = power level, bit 2 = costs power (the stock two-button records are climax supers, so they are not the form to copy); `+4`/`+5` = button mask, all bits required together; command attacks keep the tolerated directions in `+4` and the required direction in `+6`.
- **Declaration.** `specials.py` takes pattern motions, `down`, `run`, two buttons pressed together (`ac`, `bd`) and aerial rows with `air_height`. `special_moves.command_directory` adds generated records for every (motion, button) the donor lists do not hold (two-button and air first, then longer motions; command attacks last); Guile's directory is unchanged.
- **Scenarios.** `dhalsim_round.SPECIALS` has 29 strengths (Fire, Flame, Blast, four teleports, nine ground and six aerial command attacks); `match.specials_replay` generates 58 scenarios from it (pattern motions, two-button press, aerial entry after a jump, run + D). All 58 fail on `cand-guile` (the move state is never entered; evidence under `private/work/special-ops-specials/dh-red`).

Open points (HYPOTHESIS, to settle at runtime): the unit of `air_height` in the reader (SVC says 32 px; stock air records use 4 to 48); whether a two-button record in the held form (`+3` = 3, as the one-button specials) fires when A+C are pressed together; whether ground records fire in the air under today's `CANCEL_REDIRECT`; the `run` command (D at any point of the run, state `$023`) has no record form yet.

Not built yet: projectile vanishing animation and Flame/Blast flame objects in `special_moves`; the stock reference for the Yoga Fire clash controls (a stock quarter-circle fighter, Kyo, instead of Ash) in `match.special_rules`; the thrower-projectile detection in the private measurement and clip tools; installing Dhalsim's specials in the candidate (teleport scripts, air teleport fall, command attacks, Route F cues, SVC attack indices of the command attacks: only Fire `$2A`/`$2B`, Flame `$2C`/`$2D` and Blast `$2E`/`$2F` are read so far).

Environment notes: in the worktree, `private` is a junction to the main checkout's `private/` (as in the ticket 01 worktree) so the ROM-dependent tests run; with it, `test_idle_clips` and `test_ym_trace_hook` fail in the worktree only (they write under `private/`). Four tests already fail on the main checkout without this ticket (`test_dhalsim_round` and `test_guile_round` voice and jump-sound checks).

_PT-BR: **Andamento da construção.** Feito: o construtor genérico de registros de comando (movimento pelo nome, padrão achado no programa do KOF, botões juntos, registros aéreos), conferido byte a byte contra os registros da própria ROM; a declaração aceita movimentos de padrão, `down`, `run`, dois botões e linhas aéreas com altura; `dhalsim_round.SPECIALS` com 29 forças e 58 cenários gerados, todos vermelhos no candidato do ticket 01. Em aberto (hipóteses): a unidade da altura aérea, se o registro de dois botões no formato "segurado" dispara, se registros de chão disparam no ar e o registro do `run`. Falta: sumiço do projétil e objetos de chama do Flame/Blast, referência do choque (Kyo) em `special_rules`, ferramentas sem amarra ao Sonic Boom, instalação no candidato, índices de ataque dos golpes de comando e sons da Rota F._

### 2026-12-11 — Build progress: stock reference and projectile vanishing (claude)

Commits `2514310` and `6c984f2` on `impl/special-ops-specials-02`.

- **Stock reference by motion.** `match.specials_replay` and `match.special_rules` pick the stock fighter for the stock controls and the clash rules from the declared motion: Ash for the charge motions, fighter `0x06` (a stock quarter-circle projectile, A/C in states `$080`/`$081`) for a quarter circle. Kyo stays the standing opponent. The four stock controls pass natively on both sides.
- **Projectile vanishing animation.** `Projectile.vanish_animation` compiles a second projectile state (the SVC animation, no boxes, the object stopped where it ended) between the flying state and the delete; the hit, guard and clash exits go to it. Yoga Fire uses SVC animation `$09D`. Guile has no such row and its output is unchanged.
- **Clash height recorded as 32–96, not 33–97.** A clash box is centred in 2 px steps around a projectile drawn 64 px up, so 33–97 (centre 65) cannot be encoded. 32–96 keeps the same reach against the stock projectiles (the lowest stock top is 44, the highest stock bottom 79). Owner decision 1 stands; this is its nearest encodable form.
- **Install is blocked on one input.** `compile_specials` needs the SVC attack index of each command attack (the damage table is `SVC_DAMAGE_TABLE + table * 64 + index`); the record holds them only for Fire, Flame and Blast, so the command-attack rows (index `None`) stop the build. Reading them (`+$EF` of the animation's parameter block) is the next step; Dhalsim also has no `special` entries in the Route F manifest yet, and its resource area (`fixed` `0x59000`, Guile's specials at `0x5F000`) needs a free address checked before `specials_at` is chosen.

_PT-BR: **Andamento.** Feitos: referência stock escolhida pelo movimento (quarto de círculo usa o lutador `0x06`, Kyo continua de alvo) e a animação própria de sumiço do projétil (Yoga Fire usa a `$09D`; Guile não muda). A altura do choque ficou 32–96 porque 33–97 não se codifica (caixa centrada em passos de 2 px); o alcance contra os projéteis do jogo é o mesmo. A instalação depende de ler os índices de ataque dos golpes de comando no SVC, dos sons do Dhalsim na Rota F e de um endereço livre para `specials_at`._

### 2026-12-11 — Worktree handoff (codex)

The owner transferred the claim from Claude after Antigravity continued in the same worktree. At handoff, `private/worktrees/special-ops-specials-02` on `impl/special-ops-specials-02` already had 11 modified files. The existing declaration assigns distinct attack indices to all 15 command strengths (9 ground, 6 air). This is a check of the declaration; source ROM parity and candidate installation were not checked in this pass.

Seven selected command-record tests and six selected input-replay tests passed without a native run. The private SVC clip capture still filters by fixed Sonic Boom handler and animation IDs. On the KOF side, the replay already reads a per-side projectile list and the clip takes the first live object from it. The private measurement and clip tools still need a verified way to identify which object was created by the move under test.

_PT-BR: O dono transferiu o claim do Claude após o Antigravity continuar no mesmo worktree. Na passagem, `private/worktrees/special-ops-specials-02`, na branch `impl/special-ops-specials-02`, já tinha 11 arquivos modificados. A declaração existente tem índices de ataque distintos para todas as 15 variantes de comando (9 no chão e 6 aéreas). A conferência foi feita na declaração. A correspondência com a ROM de origem e a instalação no candidato continuam sem verificação nesta passada._

_PT-BR: Passaram sete testes selecionados dos registros de comando e seis da reprodução de entradas, sem execução nativa. A captura privada dos clipes do SVC ainda filtra pelos identificadores fixos da rotina e das animações do Sonic Boom. No lado do KOF, a reprodução já lê uma lista de projéteis por jogador, e o clipe pega o primeiro objeto ativo dessa lista. Falta um critério verificado para identificar nas ferramentas privadas o objeto criado pelo golpe testado._

### 2026-12-11 — Projectile capture follows the thrower (codex)

The capture now records the owner, slot and animation of live SVC objects. The clip selects the declared projectile animation among new objects belonging to that side and follows the same slot through its remaining phases. The SVC owner pointer (`+$84`) can remain in the slot after the animation finishes (`+$7C` bit 7); the capture excludes those finished slots. The native replay and private clip share the same allocation tracker and use the declared spawn window when available. The private measurement report also selects the projectile using the declared animation for the observed move. Older single-thrower clip logs still render through their original format.

Evidence: synthetic frames cover an existing object, same-frame ambiguity, a second thrower, phase changes, slot reuse and allocations outside the declared spawn window. In headless MAME captures on both sides, the light projectile is tracked for 21 flight frames and 18 vanishing frames, then drops out of the trace. Four native replays on `cand-guile` passed. The private measurement and clip scripts were updated in `private/work/special-ops-specials/`. The fighter installation and the Dhalsim proof in Rehearsal are still pending.

_PT-BR: A captura agora registra dono, endereço e animação dos objetos ativos do SVC. O clipe procura a animação declarada entre os objetos novos daquele jogador e acompanha o mesmo endereço nas fases seguintes. O ponteiro do dono (`+$84`) pode ficar no objeto depois do fim da animação (`+$7C`, bit 7), então a captura exclui esses objetos finalizados. A reprodução nativa e o clipe privado usam o mesmo rastreador e a janela declarada de surgimento quando ela está disponível. O relatório privado de medição também seleciona o projétil pela animação declarada do golpe observado. Os logs antigos dos clipes com um só lutador lançando continuam aceitos._

_PT-BR: Os testes sintéticos cobrem projétil preexistente, criação simultânea ambígua, segundo jogador, mudança de fase, reutilização de endereço e objetos criados fora da janela declarada. No MAME sem vídeo, em ambos os lados, o projétil fraco foi acompanhado por 21 quadros de voo e 18 de sumiço e depois saiu do rastreio. Os quatro replays nativos de `cand-guile` passaram. Os scripts de medição e clipes foram atualizados em `private/work/special-ops-specials/`. A instalação do lutador e a prova do Dhalsim no Ensaio seguem pendentes._

### 2026-12-11 — Dhalsim candidate ready for Rehearsal (codex)

Rebuilt `private/work/special-ops-specials/cand-dhalsim-ensaio-jbgz4l` from worktree `private/worktrees/special-ops-specials-02`, including its inherited implementation edits. Two assemblies matched on all 20 ROM hashes. Program SHA-256 `3ad1dea836d8f31ef6a0707366d2cf62494da7a3e742324aa9ef98d881819612`, Route F SHA-256 `0d7f57d2b8cb75b7821f7b76508859ba5896427fc67c2458d6ec6b72f42727d4`. The root `Jogar-Ensaio.cmd` points to it and `-Smoke` exits 0. A replay from the standard menu confirmed Dhalsim as leader after Order Select, followed by his intro, HUD and combat release.

Native replay passed 58/58 scenarios across both player sides after keeping positions and motion identical in the planning and projectile runs. That correction let the Yoga Flame hit occur at the same distance in both passes. The four Yoga Blast variants by strength and side also hit a jumping opponent in a separate check. Evidence is under `cand-dhalsim-ensaio-jbgz4l-replays/run-gd_zbtre` and the candidate's `smoke-menu-dhalsim` and `smoke-blast-anti-air` folders. Owner play and the full acceptance matrix remain pending.

_PT-BR: O candidato `private/work/special-ops-specials/cand-dhalsim-ensaio-jbgz4l` foi recompilado a partir do worktree `private/worktrees/special-ops-specials-02`, com a implementação que já estava nele. Duas montagens produziram os mesmos 20 hashes. O `Jogar-Ensaio.cmd` da raiz abre esse candidato e passou em `-Smoke`. A reprodução pelo menu normal confirmou o Dhalsim líder após a seleção de ordem, a entrada, o HUD e a liberação do combate._

_PT-BR: Passaram os 58 cenários nativos nos dois lados após usar a mesma distância e a mesma entrada nas duas passadas do teste de projétil. Assim o Yoga Flame acertou à mesma distância nas duas. Um teste separado confirmou o Yoga Blast B e D contra um adversário pulando, nos dois lados. O teste do dono e a matriz completa de aceitação seguem pendentes._

### 2026-12-11 — Owner playtest feedback and handoff to Claude

The owner tested `cand-dhalsim-ensaio-jbgz4l` and reported the following observations. Reproduce and compare against SVC before correcting them. The 58/58 replay result above does not establish these behaviors.

- Dhalsim's fire moves do not apply the burn effect to the opponent. SVC applies it; compare the KOF effects used by Kyo and K'.
- After the aerial Yoga Teleport, SVC permits the commands available during a normal jump. The candidate does not.
- The running D special kick should knock the opponent down.
- Down-forward + C should hit multiple times.
- Back + C is a headbutt and should hit twice.
- The owner again requests a damage review across imported fighters. They consider the current rule substantially weaker than the stock KOF roster. See [ticket 04](04-convert-imported-damage-to-kof-2003-scale.md), which already documents this discrepancy, measured starting estimates and the owner's decision process. Do not claim its factors are final.

The worktree `private/worktrees/special-ops-specials-02` on branch `impl/special-ops-specials-02` contains 11 uncommitted implementation files inherited from the prior agents. Preserve and inspect them. The six unrelated modified files in the main checkout remain outside this work. The owner has not approved this candidate.

_PT-BR: O dono testou `cand-dhalsim-ensaio-jbgz4l` e relatou que os golpes de fogo não queimam o oponente, o teleporte aéreo não libera todos os comandos de um pulo normal, corrida + D não derruba, baixo-frente + C deveria atingir várias vezes e trás + C é uma cabeçada que deveria atingir duas vezes. Reproduzir e comparar com o SVC. Os 58/58 cenários acima não comprovam esses comportamentos._

_PT-BR: O dono voltou a pedir revisão do dano de todos os importados, pois considera a regra atual muito fraca frente ao elenco do KOF. O [ticket 04](04-convert-imported-damage-to-kof-2003-scale.md) já registra a diferença, estimativas iniciais e o processo de decisão. Os fatores ainda precisam de validação. O worktree informado contém 11 arquivos de implementação não commitados, herdados dos agentes anteriores. Preserve e confira esse trabalho. Os seis arquivos sem relação no checkout principal ficam fora desta tarefa. O candidato ainda não foi aprovado pelo dono._

### 2026-12-11 — Playtest reproduced: causes and Low-reasoning plan (claude)

High-reasoning phase for the owner's playtest ([ADR 0012](../../../adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md)). The eleven inherited files are committed unchanged as `a60c1af`. Every report was reproduced on `cand-dhalsim-ensaio-jbgz4l` with the native replay, and SVC was checked in MAME 0.289 (scratch tools and runs: `private/work/special-ops-specials/claude-02/`; new SVC trials `dfwalk`, `dfclose`, `dfmid` in `measure/dhalsim/pass.py`, runs `measure/runs/dh-dfwalk-*`).

**1. Multi-hit (back + C, down-forward + C).**
- SVC (VERIFIED RUNTIME, both sides): back + C hits twice (11 at +11, 5 at +27). Down-forward + C hits three times when the opponent is a little closer than round start (`dfwalk` 6, 12 and 18 frames: 10, 4, 2 at +20, +28, +33). From round-start distance it hits once (`dffar`), because the first hit pushes the opponent out of reach. The hits are SVC's attack slot switching on again after a gap (back + C frame 7) or a new attack box record on an active frame (down-forward + C frames 9 and 10). The build already turns both into a new KOF hit (`special_moves._step_action`).
- KOF 2003 (VERIFIED RUNTIME): the second window is loaded but misses. Every Dhalsim command attack uses box kind `$28` (stock Ash forward + A), and a `$28` hit sends the opponent to reaction `$0E2` (action `$182`, pushback 13.5 px per frame), which carries him out of reach before the next window. After patching only the two back + C boxes to kind `$20` (stock light hit), the reaction becomes `$0E0` (action `$180`, 7 px per frame) and the second hit lands (6 then 2 HP).
- Stock rule (VERIFIED STATIC, 828 stock actions with two or more attack windows in `$0A0`–`$1FF`): the box kind most used by the non-final hits is `$20` (296), the stock light-hit kind. The final hits and single hits keep their own kinds.
- Owner's hint (2026-12-11): compare with Clark's close C (KOF) and Terry's close C (SVC), which hit twice up close. SVC Terry `$062` (VERIFIED STATIC): two hits on consecutive frames 1 and 2 (kind 13, a new box record, no gap). KOF 2003 (VERIFIED STATIC): 13 stock close C actions hit twice, all with kind `$21` (heavy normal) on both hits and 1–2 frames between the windows, so the second hit lands before the pushback starts. With kind `$21` on Dhalsim's back + C the second hit still misses (reaction `$0E2`, VERIFIED RUNTIME): its gap is 3 frames, and SVC, unlike KOF, does not push the opponent before the second hit (opponent x unchanged until after it). So the heavy kind alone does not reproduce SVC here; the light kind for the non-final hits does.
- Down-forward + C has a second cause (VERIFIED RUNTIME): SVC marks frames 3–6, before the attack is active, with the single-hit bit (`flags[0]` bit 6), and `_step_action` copies it to KOF's single-hit mask bit (`$20`) on those steps. KOF then keeps the whole action single-hit (`+$0C` bit 2 stays set; only mask bit `$10` clears it, `$027ABE`). With the bit removed from those steps alone: 2 hits at 120 px apart, 1 at 140 px. With the bit removed and kind `$20` on the attack boxes: 3 hits (5, 2) at both 120 and 140 px apart, as in SVC. Patching attack table bytes did not change the pushback (three tables tried: `$706A2`, `$734E2`, `$74762`).

**2. Run + D knockdown.** SVC (VERIFIED RUNTIME, `dashfar`): the hit launches the opponent (`$11B` → `$11F` → `$135`/`$139` → lying `$148` → wake-up `$048`). The row has no knockdown, so it takes the stock non-knockdown command properties. Its SVC box kind is 17. Yoga Flame and Yoga Blast are kind 27 and also launch. The down-forward + D slide is kind 14 (sweep). Using the SVC kind as the generic knockdown signal stays a HYPOTHESIS: one fighter only, and Guile's approved rows would be affected.

**3. Burn.** KOF 2003 (VERIFIED STATIC): an attack step's flag byte `+$50` bits 3–5 choose the burn (`neutral_template` research): Kyo's (`$1E`) attack steps use only class 1 (red fire, 92 steps), Iori class 2, Ash class 3. Dhalsim's projectile and flame steps are built with class 0. On the SVC side no per-attack fire byte was found: the four tables SVC reads per attack index (`$0A712A`, `$0A832A`, `$0A952A`, `$0AA72A`) do not separate the fire moves. The fire therefore goes in the declaration, as the owner reported and the 2026-12-10 vanishing comment observed for Yoga Fire (VERIFIED RUNTIME).

**4. Air teleport fall.** KOF 2003 (VERIFIED RUNTIME): after the air Yoga Teleport the fighter falls in state `$00B` (the jump's own fall loop) but air C, air back + C and air down + D are refused. The difference from a real jump is `+$D6` (0 in a fresh jump's fall, `$24` after the teleport; its bit 2 is checked by the input scan at `$024B40` before a new attack). Clearing `+$D6` with a RAM poke during the fall makes air C (`$052`), air back + C (`$093`) and air down + D (`$096`) start. The stub `special_scripts.air_fall_stub` copies `$025E2C`'s flag setup, which does not touch these bits. The fix is one more instruction in the stub, which needs a rebuild because patching the ROM code does not change the recompiled player.

**Damage.** The owner's damage review stays in [ticket 04](04-convert-imported-damage-to-kof-2003-scale.md); nothing here changes the rule.

#### Low-reasoning plan

Seams: `special_moves.compile_specials` and `stock_specials` (unit, with the private programs), `special_scripts.air_fall_stub` (unit), `match.specials_replay` (native, red first).

1. *Red first (native).* In `match.specials_replay`, add observable checks from the declaration, failing on `cand-dhalsim-ensaio-jbgz4l`: (a) a strength with `svc_hits=N` must take N separate HP drops from a standing Kyo at a declared position (back + C: 2 at `CLOSE_MELEE_X`; down-forward + C: 3 at a new position about 12 walk frames closer than `LONG_MELEE_X`, found by replay); (b) a knockdown strength sends the opponent into a knockdown state (`$0FA`–`$117` or `$120`/`$121`); (c) a `burn` projectile hit leaves the opponent's `+$91` at the stock red-fire palette (`$0A5BAE[class-1]`, read from the program); (d) after each air teleport, air C, air back + C and air down + D enter their states during the fall (scenario: full jump, teleport, button at +66).
2. *Multi-hit (unit then build).* In `_step_action`, set `STEP_SINGLE_HIT` only on steps whose SVC frame has the attack slot active (`flags[0]` bit 0) as well as bit 6. Then `stock_specials` reads `multi_hit_kind` = the majority box kind of non-final hits across the stock multi-window actions (`$0A0`–`$1FF`; `$20` on the supplied program; if the scan is slow in tests, use the stock close A normal's kind and assert they match). `_step_action` counts the attack windows it emits; every window except the last uses `multi_hit_kind`, keeping the attack index. Unit test: back + C has kinds (`$20`, command kind), down-forward + C (`$20`, `$20`, command kind) and no single-hit bit, single-hit moves and Guile's actions unchanged. The same single-hit copy exists in `kof_compiler.compile_animation_to_step_script` for the normals (Basic Combat); leave it, and note it in the Resolution.
3. *Run + D.* `run-kick` strength gets `knockdown=True` (stock rising properties, as Somersault Kick). Record the SVC kinds 14/17/27 as a hypothesis in `dhalsim_round` comments; no generic derivation in this ticket.
4. *Burn.* `specials.Projectile` gains `burn: bool`; FIRE, FLAME and BLAST set it. `stock_specials` reads `fire_class` = the majority nonzero `+$50` bits 3–5 class over Kyo's (`$1E`) attack steps (1). `projectile_action` sets that class in every projectile step's `flags[0]` when `burn`. Unit test: Dhalsim's projectile steps carry class 1; Guile's Sonic Boom stays 0.
5. *Air teleport.* `air_fall_stub` adds `clr.b $D6(a4)` after the `andi.l` (stub grows from 48 to 52 bytes; update its docstring and any size test).
6. Rebuild the candidate from the worktree (as Codex did: two builds, 20 identical hashes), run the 58 scenarios plus the new ones on both sides, repoint `Jogar-Ensaio.cmd`, smoke test, then `/code-review` and commit. The owner then replays the five points in Rehearsal.

If the down-forward + C hit count differs with the light kind (for example the third hit misses at every distance), or the burn does not show on a projectile hit, stop and return to the high phase.

_PT-BR: **Teste do dono reproduzido: causas e plano de raciocínio baixo.** Os onze arquivos herdados foram commitados sem mudança (`a60c1af`). (1) **Vários acertos:** no SVC, trás + C acerta duas vezes e baixo-frente + C acerta três vezes um pouco mais perto que o início do round (de longe, uma só). No KOF todos os golpes de comando do Dhalsim usam a caixa de tipo `$28`, cuja reação empurra o oponente 13,5 px por quadro e o tira do alcance antes do segundo acerto. Trocando só a caixa para o tipo `$20` (golpe fraco), o empurrão cai para 7 px e o segundo acerto entra. É o tipo que a maioria dos acertos não finais dos golpes do KOF usa. Pela dica do dono, comparamos com o C de perto do Clark (KOF) e do Terry (SVC): no KOF os dois acertos usam o tipo forte `$21`, mas com 1 a 2 quadros de intervalo; no trás + C do Dhalsim o intervalo é de 3 quadros e o `$21` não resolve. O baixo-frente + C também herdava do SVC a marca de "acerta uma vez" nos quadros de preparação; sem ela e com o tipo `$20`, acerta três vezes, como no SVC. (2) **Corrida + D:** no SVC derruba (o oponente é lançado e levanta); a linha do Dhalsim não tinha derrubada. (3) **Queimadura:** no KOF ela vem dos bits 3–5 do byte `+$50` de cada passo de ataque (o Kyo usa a classe 1, fogo vermelho); os projéteis do Dhalsim saem com 0. No SVC não achamos um byte de fogo por golpe, então a declaração marca os golpes de fogo. (4) **Teleporte aéreo:** a queda usa o estado do pulo, mas um sinal de "ataque já iniciado" (`+$D6`) fica ligado; zerando esse byte durante a queda, o C aéreo, trás + C e baixo + D saem. O dano continua no ticket 04. **Plano:** cenários vermelhos (número de acertos, derrubada, cor de queimadura, golpes depois do teleporte); janelas não finais com o tipo `$20` lido do programa; `knockdown` no D da corrida; marca `burn` nos três projéteis de fogo com a classe lida do Kyo; uma instrução a mais no stub da queda; recompilar, rodar tudo nos dois lados, reapontar o atalho e revisar. Se o baixo-frente + C não acertar três vezes ou a queimadura não aparecer, volta para a fase alta._

### 2026-12-11 — Low-reasoning phase: partial result, three items back to the high phase (claude)

Built on `impl/special-ops-specials-02`, candidate `cand-dhalsim-playtest-fixes` (two builds, 20 of 20 ROM files identical). Native run, both sides: 65 of 82 pass (the 58 existing scenarios plus 24 air-attack-after-teleport cases; the old candidate failed every new check). Unit tests: `test_special_moves` 26, `test_specials_replay` and `test_special_rules` green. The full suite has 12 failures that fail the same way with this work stashed (path and environment tests), so they are not caused by it. Guile's compiled hashes are unchanged.

**Done and proven (both sides, native):**
- **Burn (VERIFIED RUNTIME).** `Projectile.burn` plus `stock_specials.fire_class` (read from Kyo's attack steps, class 1): Yoga Fire and Yoga Flame leave the opponent at the stock red-fire palette.
- **Run + D knockdown (VERIFIED RUNTIME).** `run-kick` has `knockdown=True`; the opponent ends in a knockdown state on both sides.
- **Air C after the air teleport (VERIFIED RUNTIME).** `air_fall_stub` clears `+$D6` (48 → 52 bytes); air C starts during the fall after every air teleport, both sides.
- **Down-forward + C, three hits (VERIFIED RUNTIME).** Three separate HP drops on both sides at gap 120 and 130, and the runner now uses gap 130 (it was 140, where P2 gets only two; at 150 both get two).
- **Deviation from the plan, on purpose:** `STEP_SINGLE_HIT` is set from the first step where the attack box is active, not only on steps where it is active. The plan's stricter rule would have dropped a harmless trailing bit on one action. Single-hit moves are unchanged.
- `multi_hit_kind` is the most common box kind (`$20`) among the attack records sent on the non-final windows of stock actions `$0A0`–`$1FF`; `shared_single_hit` in `kof_compiler.compile_animation_to_step_script` is untouched, so Basic Combat does not change.

**Not done (stays open):**
1. **Back + C second hit, P2 side (VERIFIED RUNTIME).** P1 lands two hits up to a start gap of 30; P2 lands one hit at every gap from 8 to 30. Both windows have the same box record and the opponent ends at the same distance from the attacker on both sides, so this looks like the light-hit push putting the opponent at the very edge of the second window's reach, with one pixel lost to rounding on P2. It needs a decision in the high phase (reach or push), not a patch here, because Dhalsim's boxes must stay as measured from SVC.
2. **Air back + C (`$093`) and air down + D (`$096`) after the air teleport.** Clearing `+$D6` only released air C. The two commands still fall back to air C. The cause is not found; it may be another flag in the fall state or the command record's height condition.
3. **The native checks for items 1 and 2 stay failing on purpose** (17 of 82: 16 air cases and back + C on P2), so they show the open work.

**Rehearsal.** `Jogar-Ensaio.cmd` now opens `cand-dhalsim-playtest-fixes` (no other active ticket held `rehearsal`); its `-Smoke` start passes. To test: play Dhalsim on both sides and check the burn colour, the run kick knockdown, down-forward + C, and air C after an air Yoga Teleport. Back + C should be expected to give two hits only from P1.

Damage review stays in ticket 04.

_PT-BR: **Fase de raciocínio baixo: resultado parcial, três itens voltam à fase alta.** Feito na branch `impl/special-ops-specials-02`, candidato `cand-dhalsim-playtest-fixes` (dois builds, 20 de 20 ROMs idênticas). Execução nativa nos dois lados: 65 de 82 passam (os 58 cenários existentes mais 24 casos de ataque aéreo depois do teleporte; o candidato antigo falhava em todas as verificações novas). Testes unitários verdes. A suíte completa tem 12 falhas que falham igual com este trabalho guardado (testes de caminho e ambiente), então não vêm dele. Os hashes compilados do Guile não mudaram.

**Pronto e provado (nos dois lados, nativo):** o fogo fica com a paleta vermelha de série; o chute correndo derruba; o golpe C aéreo sai depois do teleporte no ar; o frente+C dá três golpes nas distâncias 120 e 130, e o teste agora usa 130 (era 140, onde o P2 dá só dois). Desvio deliberado do plano: o bit de golpe único vale a partir do primeiro passo com a caixa de ataque ativa, e golpes de um acerto só ficam iguais. O tipo de caixa de vários golpes (`$20`) é o mais comum entre os golpes não finais das ações de série `$0A0`–`$1FF`. O Basic Combat não muda.

**Não feito (continua aberto):** (1) o 2º golpe do trás+C no lado P2: o P1 acerta duas vezes até a distância 30 e o P2 acerta uma vez em todas; as duas janelas têm a mesma caixa e o oponente termina à mesma distância nos dois lados, então parece o empurrão do golpe leve deixando o oponente no limite do alcance, com um pixel perdido no P2. Pede decisão na fase alta (alcance ou empurrão), não um remendo aqui, porque as caixas do Dhalsim têm de ficar como medidas no SVC. (2) O ataque aéreo trás+C (`$093`) e baixo+D (`$096`) depois do teleporte: limpar `+$D6` só liberou o C aéreo; a causa não foi achada. (3) As verificações nativas desses dois itens continuam falhando de propósito (17 de 82: 16 casos aéreos e o trás+C no P2). **Ensaio:** o `Jogar-Ensaio.cmd` agora abre o `cand-dhalsim-playtest-fixes` (nenhum outro ticket ativo segurava o `rehearsal`) e o teste de partida passa. Para testar: jogue de Dhalsim nos dois lados e confira a cor do fogo, a derrubada do chute correndo, o frente+C e o C aéreo depois do teleporte no ar; o trás+C só dá dois golpes vindo do P1._
