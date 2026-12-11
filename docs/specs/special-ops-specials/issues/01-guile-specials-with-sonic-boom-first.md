---
title: "Guile's specials, with Sonic Boom first and the shared specials patterns"
triage: ready-for-agent
status: closed
assignee: antigravity
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 01 Guile's specials, with Sonic Boom first and the shared specials patterns

[Parent specification](../spec.md) · Deliveries 1 and 2 of 4

## What to build

When the player enters one of Guile's special commands, Guile performs the SVC move: the Sonic Boom leaves his hand at SVC's spawn point and travels at SVC's speed, the Somersault Kick rises with SVC's boxes, and every other special in his SVC inventory, aerial ones included, works on both sides. Today pressing a special command in `cand-win` does nothing, because `COMMAND_GUARD` keeps Guile away from Ash's inherited command lists and nothing replaces it.

This ticket covers the spec's deliveries 1 and 2 in one ticket (owner, 2026-12-10, because Guile is already well mapped). It works in two steps:

1. **Sonic Boom end to end, as an internal checkpoint.** Build every generic mechanism of the stage on this one move: Guile's own command records in the per-ID command table (charge by Ash's rule), Guile's own special-move scripts in KOF 2003's script format, compiled from the Fighter Declaration and found by slot `$30` through its own script table (owner decision of 2026-12-10, see Comments; this replaces the first Native Dispatch Hooks, the hooked-address registry and the `parallel-work.md` note, which move to the first move that needs C), the KOF 2003 projectile object created by the stock script command `$02A820`, damage by SVC's fraction of maximum life, stock chip and gauge, Route F sound, anchor measurement, the declaration-driven specials runner and the clip tool. Hand the owner the Sonic Boom side-by-side clip and wait for approval before step 2.
2. **The rest of Guile.** Add his remaining specials, aerial ones included, as Fighter Declaration rows on top of those patterns. Hand over all clips at once as one clip sheet, then the Rehearsal.

Start from `cand-win` and the [Basic Combat playbook](../../../playbooks/basic-combat.md). Guile's existing research is a lead, not a source: [guile-adelheid ticket 28](../../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md) (what SVC reads by Guile's ID) and the [Guile SVC research](../../first-svc-character-import/research-guile-svc.md). Reconfirm every value in the one MAME 0.289 capture this ticket makes. The legacy Guile material (archived prototype hooks, the template-era moveset module, the compiler's old Guile special table that maps the Sonic Boom to Ash child objects) is not a source at all.

_PT-BR: Quando o jogador faz um comando de especial do Guile, ele executa o golpe do SVC: o Sonic Boom sai da mão no ponto do SVC e anda na velocidade do SVC, o Somersault Kick sobe com as caixas do SVC, e todos os outros especiais do inventário do SVC, inclusive aéreos, funcionam nos dois lados. Hoje, no `cand-win`, apertar um comando de especial não faz nada, porque o `COMMAND_GUARD` afasta o Guile das listas herdadas do Ash e nada as substituiu. Este ticket junta as entregas 1 e 2 da spec (dono, 10/12/2026, porque o Guile já está bem mapeado) em dois passos: (1) **Sonic Boom de ponta a ponta, como marco interno**: criar todos os mecanismos genéricos da etapa nesse golpe (registros de comando próprios na tabela por ID com a carga do Ash, primeiros Ganchos Nativos de Despacho com um módulo compartilhado e um do Guile entrando no player como a Rota F, registro de endereços que o `--verify` ignora, objeto de projétil do KOF 2003 pelos helpers originais, dano pela fração da vida do SVC, raspão e barra originais, som pela Rota F, medição de âncoras, executor de especiais gerado da declaração e ferramenta de clipe), entregar o clipe lado a lado do Sonic Boom e esperar a aprovação do dono antes do passo 2; (2) **o resto do Guile**: os demais especiais, inclusive aéreos, como linhas da Declaração do lutador, com todos os clipes numa folha só e depois o Ensaio. Partir do `cand-win` e do roteiro do Combate Básico. A pesquisa existente do Guile (ticket 28 do mapa guile-adelheid e a pesquisa do Guile no SVC) é pista, não fonte: reconfirmar cada valor na única captura do MAME 0.289 deste ticket. O material legado do Guile não é fonte de jeito nenhum._

## Blocked by

None (can start immediately).

## Acceptance criteria

- [x] **Baseline first.** The full battery runs once on `cand-win` before any Sonic Boom work (every native battery, every Route F runtime test, `idle_proof`, `intro_proof`, the rest of `trio_fault_replay`, full suite). Failures are fixed or recorded in this ticket. That run is the stage's baseline.
- [x] **One measurement pass.** A single MAME 0.289 capture of Guile, both sides, records his whole special inventory (command, strengths, state sequence, animations with their requesting SVC addresses, boxes, spawned objects, spawn point, speed, trajectory, sound cues, ADR 0003 cancel permissions) into one private record, with `VERIFIED RUNTIME` / `VERIFIED STATIC` / `HYPOTHESIS` labels. Supers, the Exceed and the charge-super input are noted only if the same capture shows them. Each difference from ticket 28 or the Guile research is explained.
- [x] **Red first:** the new specials runner (beside `guard_replay` and `last_fighter_replay`, sharing their session and input-script tools) has one scenario per special, strength and side, generated from the Fighter Declaration rows, plus stock clash controls with Kyo. They fail on `cand-win`.
- [x] Commands: KOF 2003's reader accepts each special with stock input windows, special-over-normal priority and Ash's charge rule (kept or lost as for a stock charge fighter). `COMMAND_GUARD` still blocks Ash's directories; Quick Shift and template supers stay unreachable. Any parameter taken from a stock fighter is named and read from the supplied program at build time (ADR 0005).
- [x] Each special is a state in Guile's own state table with `VERIFIED` matrix rows and the requesting SVC address recorded; it leaves the guard in the same change that installs it. The state runs a script in KOF 2003's own special-move format, compiled from the declaration, through the stock interpreter; slot `$30` finds its own script table, identified by slot ID only (owner decision 2026-12-10: no Native Dispatch Hook unless a move needs one, called out here with the reason).
- [x] Sonic Boom: both strengths, both sides. Spawn point and sprite anchors match SVC frame by frame (stored with their SVC source address); speed and trajectory match SVC; clash with a stock projectile, one projectile at a time, and the outcome when Guile is hit follow stock KOF 2003.
- [x] Damage keeps SVC's fraction of maximum life with KOF 2003 modifiers; chip, gauge and other attack properties match most stock fighters for a comparable special. Hits lead into the installed reactions and knockdowns. Cancels follow ADR 0003 only; no special-to-special cancel, no Super Cancel.
- [x] Each special's own voice and effects play through Route F, proven one cue at a time against a silent twin and an `--unvoiced` control. Projectile hit, block and clash sounds are the stock shared effects. Stock sound ROMs and the `$016CC2` table stay stock.
- [x] Every special leaves Guile controllable when it ends, is blocked or is interrupted, on both sides and with the CPU, and aerial specials land correctly.
- [x] **Sonic Boom checkpoint:** the owner approves the Sonic Boom side-by-side clip (lossless WebP, boxes drawn, aligned by telemetry, frame JSON beside it) before the remaining specials are built.
- [x] The remaining specials add declaration rows; any new mechanism is called out here with the reason.
- [x] **Ground command attacks** (direction + button), added by the owner on 2026-12-10: every one Guile has in SVC, measured in this ticket's capture, works on both sides with KOF 2003's reader and priority over the plain normal, SVC drawings, timing, boxes, movement and sound, `VERIFIED` matrix rows, a scenario and a clip each.
- [x] **Hand-off tier** green: this ticket's scenarios and matrix tests, one smoke scenario per earlier behavior per fighter on both sides, one Route F cue, two builds with 20 identical ROM hashes.
- [x] Owner proof: one clip sheet with every remaining special (one file per move, one run of the clip tool), then the owner plays Guile in Rehearsal. The shortcut is repointed as `parallel-work.md` step 5 allows.
- [x] ~~`docs/agents/parallel-work.md` describes the new hook modules under `program-rom`, in the same commit that adds them.~~ Moved by the owner (2026-12-10) to the first ticket that adds a hook module; this ticket adds none unless a move needs C.
- [x] Stage counts (T/E/R/I) recorded in the Resolution, split between the checkpoint and the rest of Guile.
- [x] No game data or derived assets are committed outside `private/`; no code from the failed Guile prototypes is reused.

_PT-BR:_

- _[x] **Linha de base primeiro.** A bateria completa roda uma vez no `cand-win` antes de qualquer trabalho no Sonic Boom; falhas são corrigidas ou registradas aqui._
- _[x] **Uma passada de medição.** Uma captura do Guile no MAME 0.289, nos dois lados, registra todo o inventário de especiais num registro privado, com os rótulos de verificação. Supers, Exceed e comando dos supers de carga só se a mesma captura mostrar. Cada diferença em relação ao ticket 28 ou à pesquisa do Guile é explicada._
- _[x] **Vermelho primeiro:** o executor de especiais tem um cenário por especial, força e lado, gerado das linhas da declaração, mais os controles de choque com o Kyo; falham no `cand-win`._
- _[x] Comandos pelo leitor do KOF 2003 (janelas, prioridade, carga do Ash); `COMMAND_GUARD` continua bloqueando as listas do Ash; parâmetros de originais lidos do programa na montagem (ADR 0005)._
- _[x] Cada especial é um estado da tabela própria do Guile, com linhas `VERIFIED` e endereço do SVC; sai da guarda na mesma mudança. O estado roda um script no formato original de golpes do KOF 2003, compilado da declaração e executado pelo interpretador original; a vaga `$30` acha a própria tabela de scripts, só pelo ID (decisão do dono, 10/12/2026: nenhum Gancho Nativo, salvo se um golpe precisar, justificado aqui)._
- _[x] Sonic Boom nas duas forças e nos dois lados: ponto de criação e âncoras iguais ao SVC quadro a quadro; velocidade e trajetória do SVC; choque, um por vez e anulação pelas regras do KOF 2003._
- _[x] Dano pela fração da vida do SVC; raspão, barra e propriedades como os originais; reações e quedas já instaladas; cancelamentos só pela ADR 0003._
- _[x] Sons próprios pela Rota F, um por vez; sons de choque/acerto/defesa originais; som original intocado._
- _[x] O Guile volta ao controle ao fim, na defesa ou na interrupção, nos dois lados e com a CPU; especiais aéreos aterrissam direito._
- _[x] **Marco do Sonic Boom:** o dono aprova o clipe lado a lado antes dos outros especiais._
- _[x] Os demais especiais entram como linhas da declaração; mecanismo novo é justificado aqui._
- _[x] **Golpes de comando no chão** (direção + botão), acrescentados pelo dono em 10/12/2026: todos os do Guile no SVC, nos dois lados, com leitura e prioridade do KOF 2003 e desenho, tempo, caixas, movimento e som do SVC, cada um com cenário e clipe._
- _[x] Nível *entrega* verde: cenários do ticket, fumaça de cada comportamento anterior por lutador nos dois lados, um som da Rota F, duas montagens com 20 hashes iguais._
- _[x] Prova do dono: folha de clipes única e depois o Ensaio com o Guile; atalho reapontado conforme o passo 5._
- _[x] ~~`parallel-work.md` descreve os módulos de gancho em `program-rom`, no mesmo commit.~~ O dono (10/12/2026) passou isso para o primeiro ticket que acrescentar um módulo de gancho._
- _[x] Contagens T/E/R/I na resolução, separando o marco e o resto do Guile._
- _[x] Nada dos jogos versionado fora de `private/`; nenhum código das tentativas fracassadas do Guile reaproveitado._

## Comments

### 2026-12-10 — Baseline on `cand-win` (claude)

Full battery once on `cand-win` (`private/work/basic-combat-win/cand-win`), tools from this ticket's worktree (commit `66a2efc`), logs in `private/work/special-ops-specials/baseline/`:

| Part | Result |
| --- | --- |
| `match.trio_fault_replay` (`--guile-mugen-run --chunli-mugen-run`) | 792/792 PASS |
| `match.guard_replay` / `--stock` | 48/48 and 16/16 PASS |
| `match.last_fighter_replay` | 42/42 PASS |
| `match.idle_native_replay` / `match.idle_proof` | 6/6 and 16/16 |
| `match.intro_proof --order-frame 4280` | 3/3; the three PNGs inspected (poses, HUD plates, Order Select) |
| Route F runtime (`trio`, `hits`, `normals`) against `cand-win/control` | 21/21 PASS |
| `pytest tools/kof2003 tools/roadmap` | 1,017 passed, 47 skipped, **11 failed, 1 error** |

The 11 failures match the count the Basic Combat closure recorded (11) and fall in the areas it named (Added Space hard link and private-path checks, Crop Adjuster, legacy intro-audio tests in `test_guile_round`/`test_dhalsim_round`, `test_idle_clips`, `test_ym_trace_hook`); [Basic Combat ticket 13](../../special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md) tracks them. The one error is a Crop Adjuster GUI test (`test_a_click_on_a_tab_opens_the_same_task_as_select_tab`). None is in code this stage touches; they are recorded, not fixed. This run is the stage's baseline.

### 2026-12-10 — Measurement pass (MAME 0.289), first part (claude)

One scripted MAME 0.289 run, a Guile-vs-Guile mirror match so both sides are in the same capture; record and tools in `private/work/special-ops-specials/measure/` (`guile-specials-record.md`, `runs/capture`). Addresses, counts and lengths only:

- **Inventory (VERIFIED STATIC).** Guile's command evaluators (ticket 28) select two specials, both standing and crouching: Sonic Boom `$04FA20` (A/C) and Somersault Kick `$04FD96` (B/D). **The air evaluator `$021A26` never matches: Guile has no aerial special in SVC.** This corrects ticket 28, which listed `$021A26` as "air specials". Supers `$0500EE`, `$04FF34`, `$0503E4` and the Exceed `$04FB2A` were only seen in the program, not run; nothing about the charge-super input.
- **Sonic Boom (VERIFIED RUNTIME, both sides, both strengths).** A: animation `$090`, 31 frames; C: `$091`, 36 frames; requested at `$04FA8E`. The projectile (object `$0313CC`, animation `$092`/`$093`) is first drawn on state frame 11, 50 px in front of the thrower and 65 px up, and moves in a straight line at 3.0 (A) or 7.0 (C) px per frame (the action's `$30000`/`$70000`). Hit 13–14 of 224 life, chip 1, thrower gauge +512. Sound requests: 2511 at frame 0, 2544 at frame 11, hit 106, block 130. Ticket 28 and the Guile research had no spawn point or speed; nothing contradicts them.
- **Somersault Kick (VERIFIED RUNTIME, whiffed).** B: `$0B0`→`$0B2`→`$0B4`→`$0B6`, 49 frames, +25 px, apex 59 px; D: `$0B1`…`$0B7`, 54 frames, +48 px, apex 85 px; first animation requested at `$04FE4C`; an effect child (`$0316B6`, `$0B8`/`$0B9`) rides the rise. Sounds 2512 and 2545 at frame 0, landing 172. Hit damage not measured yet (the kicks whiffed).
- **Cancels (ADR 0003).** VERIFIED RUNTIME: crouching A cancels into Sonic Boom on hit. The other normals are still open (the attempts produced command normals or lost the charge): HYPOTHESIS until the second part of the pass.

### 2026-12-10 — Red specials scenarios (claude)

`tools/kof2003/match/specials_replay.py` generates one native scenario per special, strength and side from the Fighter Declaration rows (`guile_round.SPECIALS`, row type in `import_slot/specials.py`). It enters each move with KOF 2003's reader (48 frames of charge, then the release and the button) against a standing stock Kyo and checks the state entered, the projectile in the thrower's projectile list (spawn frame, placement, speed), the life lost as SVC's fraction, and the return to Standing Idle. On `cand-win`: **Guile 0/8 (red as expected: the buttons give normals, `COMMAND_GUARD` blocks every special)**. `--stock` replays the same motions with stock Ash (Ventose/Nivose): **8/8 PASS**, which also verifies the projectile lists at `$107D2C` (P1) and `$107D4C` (P2). Logs in `private/work/special-ops-specials/red/`. The clash control with Kyo is not written yet (see the question below: it depends on which object Guile's projectile is).

### 2026-12-10 — Owner decision: how Guile's special states and projectile run (claude) — RESOLVED

Reading the KOF 2003 program to plan the Sonic Boom showed a fact the spec did not have (VERIFIED STATIC, with the stock Ash control above as runtime evidence):

- Stock KOF 2003 specials are **data, not per-fighter code**. Each special state is a three-instruction stub that names a "kind" and a variant and calls `$02A5B2`, which finds the fighter's own **special-move script** through the per-ID table `$07DC28`; a shared interpreter runs it (`$02A600` for moves, `$02B07E` for projectiles, `$02B1D2` for another kind).
- A script command (`$02A820`) spawns the projectile: it allocates a stock projectile object (`$02A0A2`), puts it in the thrower's projectile list and runs it with the same interpreter on its own script (its action, movement and hit). Stock Ash's Ventose works exactly like this: on state frame 11, placed 50 px in front.
- Command records are 12-byte rows; Ash's charge commands are patterns `$2B` (back held 40 frames, then forward) and `$19` (down held 40 frames, then up) in `$0790AE`. Guile's records can reuse those pattern numbers, read from Ash's list at build time (ADR 0005).

This bears on the spec's "Native Dispatch Hooks" and on [ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md), which assigns special-move state machines and projectile spawning to C hooks. Options:

1. **As specified (C hooks).** The Sonic Boom state and its projectile run in a shared C module and a Guile module, calling the stock helpers. Follows ADR 0004 and the spec literally. Cost: the hooks redo in C what the stock interpreter already does (state steps, spawn, the projectile's per-frame rules), so clash, one-at-a-time and cancellation must be re-checked against stock behaviour; more code to keep right for 26 fighters; `--verify` skips the hooked addresses.
2. **KOF 2003's own special scripts (data), hooks only when a move needs them.** Guile's Sonic Boom and Somersault Kick become script rows in the same format stock fighters use, generated from the declaration; the projectile is a stock projectile object run by the stock interpreter, so KOF's rules apply unchanged. Cost: amend ADR 0004 and this spec (the hook infrastructure, the `--verify` registry and the `parallel-work.md` note move to the first move that needs C, likely Dhalsim's Yoga Teleport in ticket 02); a small 68000 redirect so slot `$30` finds its own script table (like the other 64-row per-ID tables); a compiler for the script format, which still has to be fully read.
3. **Mixed.** Scripts for the state and the projectile now, C hooks only for SVC behaviour the scripts cannot express, decided move by move and called out in the ticket.

**Recommendation: option 2** (in practice it becomes 3 when a move needs C). It is the shortest way to "KOF 2003 decides the rules" because the rules are the stock interpreter's own; it keeps C out of moves that do not need it; and Guile's two moves are both expressible as stock Ash's equivalents show. The Sonic Boom work waits for this answer.

_PT-BR:_

_**Linha de base (10/12/2026).** Bateria completa uma vez no `cand-win`: `trio_fault_replay` 792/792, `guard_replay` 48/48 e controles 16/16, `last_fighter_replay` 42/42, `idle_native_replay` 6/6, `idle_proof` 16/16, `intro_proof` 3/3 (PNGs conferidos), Rota F 21/21. A suíte tem 1.017 aprovados e 11 falhas, o mesmo número registrado no fechamento do Combate Básico e nas mesmas áreas (acompanhadas no ticket 13), mais 1 erro num teste de interface do Crop Adjuster; nenhum no código desta etapa. Logs em `private/work/special-ops-specials/baseline/`._

_**Medição, primeira parte.** Uma passada no MAME 0.289, Guile contra Guile, os dois lados na mesma captura. O Guile tem dois especiais no SVC, em pé e agachado: Sonic Boom (`$04FA20`) e Somersault Kick (`$04FD96`); **o avaliador aéreo nunca aceita nada, então ele não tem especial aéreo** (corrige o ticket 28). Sonic Boom: A 31 quadros, C 36; o projétil aparece no quadro 11, 50 px à frente e 65 px acima, e anda em linha reta a 3 (A) ou 7 (C) px por quadro; acerto 13–14 de 224, raspão 1, barra +512; sons 2511, 2544, acerto 106, defesa 130. Somersault: B 49 quadros, D 54, com subida e efeito medidos; dano ainda não medido. Cancelamento: A agachado cancela no Sonic Boom; os outros normais ficam como hipótese. Supers e Exceed só vistos no programa._

_**Cenários vermelhos.** O `specials_replay.py` gera um cenário por especial, força e lado a partir das linhas da declaração (`guile_round.SPECIALS`). No `cand-win`: Guile 0/8 (vermelho, como esperado); controle com o Ash original 8/8, o que também confirma as listas de projéteis `$107D2C`/`$107D4C`. O controle de choque com o Kyo ainda não foi escrito: depende da decisão abaixo._

_**Decisão do dono: como rodam os estados especiais e o projétil.** Os especiais originais do KOF 2003 são dados, não código por lutador: cada estado chama um script do próprio lutador (tabela por ID `$07DC28`) que um interpretador comum executa, e um comando do script cria o projétil como objeto original, rodado pelo mesmo interpretador (o Ventose do Ash funciona assim). Opções: (1) **como está na spec**, ganchos em C para o estado e o projétil, seguindo a ADR 0004, refazendo em C o que o interpretador já faz; (2) **scripts do próprio KOF 2003**, com ganchos só quando um golpe precisar, o que exige emendar a ADR 0004 e a spec (a infraestrutura de ganchos passa para o primeiro golpe que precisar, provavelmente o Yoga Teleport do Dhalsim), um pequeno desvio em 68000 para a vaga `$30` achar sua tabela de scripts e um compilador do formato; (3) **misto**, decidido golpe a golpe. **Recomendação: opção 2**, porque as regras do KOF passam a vir do próprio interpretador original e o C só entra onde for necessário. O trabalho do Sonic Boom espera essa resposta._

**Resolved by the owner, 2026-12-10: option 2.** The Sonic Boom and the Somersault Kick become scripts in KOF 2003's own special-move format, generated from the Fighter Declaration; the projectile is a stock projectile object created by the script command `$02A820`. The C hooks, the `--verify` registry and the `parallel-work.md` note wait for the first move that really needs C. The claim stays with claude. [ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md) and the [spec](../spec.md) are amended in the same change, and the acceptance criteria above that assumed hooks are adjusted.

_PT-BR: **Resolvida pelo dono em 10/12/2026: opção 2.** Sonic Boom e Somersault Kick viram scripts no formato original de golpes do KOF 2003, gerados da Declaração do Lutador; o projétil é um objeto original criado pelo comando de script `$02A820`. Os ganchos em C, o registro do `--verify` e a nota no `parallel-work.md` esperam o primeiro golpe que precisar de C. O claim continua com o claude. A ADR 0004 e a spec foram emendadas na mesma mudança, e os critérios de aceite que pressupunham ganchos foram ajustados._

## Paused 2026-12-10 17:25 (owner's usage limit)

The agent was stopped mid-work to save the owner's usage; the next run switches to a cheaper model. State at the stop:

- Committed before this note: claim, declaration and red specials runner, baseline, first measurement, owner decision (KOF 2003 special scripts over C hooks) with ADR 0004 and spec amended (`d928edf`).
- Second measurement pass (Somersault damage on hit, cancel permissions of the other normals): MAME captures `capture2` and `capture3` ran at 17:14-17:15 under `private/work/special-ops-specials/measure/runs/`, with `cancels.py` and `make_inputs3.py`. Their results are **not yet written** into `guile-specials-record.md` (last updated 14:02). Read them before re-capturing.
- The WIP commit with this note holds **unfinished, untested** edits: `special_scripts.py` (start of the script compiler), `special_moves.py`, and changes to `guile_round`, `match_install`, `normal_attacks`, `prepare_route_f`, `round_fighter`, `specials`, `stage_guard` and `trio_route_f.json`. Review each one against the battery before relying on it.
- The agent was decoding Ash's Ventose script: body action `$A0` and projectile actions `$390` / `$397` / `$398`, to learn the script format the compiler must emit.

Next: record capture2/capture3 in the record; finish decoding the format enough for the Sonic Boom; compiler from the declaration; 68000 detour so slot `$30` finds its own script table; then the Sonic Boom checkpoint as the ticket describes. Stop at the clip.

## Sonic Boom checkpoint 2026-12-10 (claude) — approved by the owner

**State.** The Sonic Boom works on both sides and both strengths in `private/work/special-ops-specials/cand-front` (two builds, 20 identical ROM hashes; program SHA-256 `b4eb7a0aef8af07d567c2f54b719bf56a958b4b1c01ef39fce6f39df6a861bfc`, `route-f.bin` `c99be02b303619851ec7f90def17e734ec0da09c225eaf71afc209b7980352e1`; stock sound ROMs and `$016CC2` stock). Clip: `private/work/special-ops-specials/clipes/sonic-boom.webp` (slow) and `-velocidade-real.webp`, frame JSON beside them. **The owner approved the clip on 2026-12-10; step 2 is not built.** `Jogar-Ensaio.cmd` is not repointed.

**Built.** Own command lists, own script table found by slot `$30`, scripts compiled from the declaration, stock projectile object. Two fixes seen in the clip work: the spawn word keeps bit 15 clear (with Ash's bit the projectile was drawn behind the thrower, `$02A8B2`), and the spawn x is one step back because KOF moves the object on the frame that places it. Special states are not cancel targets yet (step 2).

**Checks.**

| Check | Result |
| --- | --- |
| `match.specials_replay --special sonic-boom` | 4/4 |
| `match.special_rules` (guard, one at a time, hit before and after launch, clash) | 16/16; 0/16 on `cand-win` (red) |
| Route F cues of the move | 2 passed |
| Route F regression (`trio`, `hits`, `normals`) | 20/21, see below |
| `pytest tools/kof2003 tools/roadmap` | 1,028 passed, 49 skipped, 11 failed (the baseline's 11), 2 errors: Crop Adjuster GUI tests that pass when run alone |

- Route F failure: `test_ko_down_does_not_play_ko_scream_and_preserves_stock_audio[guile]`. One YM write (port A, register 28) lands one frame later than in the `--unvoiced` control (5445 against 5444); all 10,066 writes are otherwise identical, and identical in frame to the silent twin of the same program. It is the program timing difference the test's own comment names. The test is unchanged.
- The clash check in this table used only Athena (`$18`), a mid-height projectile, and read only the life bars. It was too narrow: see the clash section below.
- Clip, SVC against Rehearsal: same launch frame (11), point (50 px ahead, 65 up) and speed (3 and 7 px per frame); sprite anchor within 1 px. Contact is 3 to 5 frames later (opponent is Kyo, not Guile). The state number returns to idle one frame earlier, with identical poses.
- A projectile hit slows the whole game for 6 game frames (`$107CAA`/`$107CAC`, `$042E42`). Stock behaviour, kept.
- The garbled text under the HUD names is older than this ticket. Earlier Basic Combat clips drew the SVC boxes 8 px to the left (320 px screenshots); measurements were not affected.

**Measurement, second part (correction).** The cancel recorded above as crouching A is **close A**. Close and far A cancel into Sonic Boom C; close and far C and D do not. Into Somersault Kick D: crouching A and C, close and far B do; crouching B and D do not. Close and far C into the Kick are open. Somersault Kick on hit: B 18, D 21 of 224.

**Damage question (owner, 2026-12-10; decided in the last section).** The owner finds the Sonic Boom weak. Measured, first hit on an idle opponent:

| KOF 2003 (of 112) | Damage | SVC (of 224) | Damage |
| --- | --- | --- | --- |
| Imported Sonic Boom A / C | 6 / 6 | Sonic Boom | 13–14 |
| Ash Ventose A / C | 9 / 7+5 | Yoga Fire | 12–14 |
| Iori Yami Barai A / C | 11 / 10 | Kikoken A (close) / C | 15 / 13 |
| King Venom Strike B / D | 11 / 10 | | |
| Close heavy punch: imported Guile, Chun-Li | 9, 7 | Close heavy punch: Guile, Chun-Li | 18, 14 |
| Close heavy punch: Ash, Iori, King, Kyo | 11, 11, 12, 11 | | |

Reading: the Sonic Boom is not reduced against SVC's other projectiles; SVC as a whole takes a smaller share of the life bar than KOF 2003, so imported normals are also below the stock ones. Options: keep SVC's fraction (the spec's rule today); raise imported projectiles only; or one factor per attack category read from the supplied program, applied to every import, keeping SVC's proportions (this also changes approved Basic Combat damage, so it needs its own ticket). Nothing changes in this ticket.

**Owner decision (2026-12-10): finish Guile first.** Making the measurement tool, clip tool, motions and projectile shapes generic moves to [ticket 02](02-dhalsim-specials-aerial-commands-and-yoga-teleport.md#comments).

_PT-BR: **Marco do Sonic Boom, aprovado pelo dono.** O golpe funciona nos dois lados e nas duas forças (`cand-front`, duas montagens iguais), o clipe está em `private/work/special-ops-specials/clipes/` e o dono aprovou em 2026-12-10; o passo 2 ainda não foi feito. Testes: especiais 4/4, regras de projétil 16/16 (0/16 no `cand-win`), sons do golpe aprovados, regressão da Rota F 20/21 (uma escrita de som cai um quadro depois que no controle sem vozes, sem diferença de conteúdo) e suíte com as mesmas 11 falhas da linha de base, mais 2 erros de interface do Crop Adjuster que passam sozinhos. Correção: o cancelamento anotado como A agachado é o **A de perto**. **Dano, em aberto:** o dono achou o Sonic Boom fraco; ele tira 6 de 112, contra 9 a 11 dos projéteis originais, mas no SVC ele é igual ao Yoga Fire e ao Kikoken (cerca de 6% da barra). O SVC inteiro tira uma fatia menor da barra que o KOF 2003, e os normais importados também ficam abaixo dos originais. Neste ticket nada muda; a decisão está na última seção. **Decisão do dono:** terminar o Guile primeiro; a generalização das ferramentas, comandos e formas de projétil vai para o ticket 02._

## Clash at every height and damage exchange rate, 2026-12-10 (claude)

**Clash was not covered.** The owner asked whether projectile against projectile had been measured. The 16/16 above met only Athena's ball. Against Iori's floor wave, King's kick shot (low) and King's punch shot (high, 79 to 111 px) the Sonic Boom (57 to 73 px) passed through and both fighters took damage. In SVC the boom does clash with Iori's floor wave, A and C (MAME 0.289).

**Owner decision (2026-12-10):** the Sonic Boom is a mid projectile and must clash with high and low ones.

**Done.** The declaration row now has `clash_height` (Guile: 33 to 97 px). Only the box that meets other projectiles is taller; the attack box is still SVC's, so what the boom hits is unchanged. `match.special_rules` now has four clash rules (`clash-floor`, `-low`, `-mid`, `-high`) that also require the opponent's projectile to appear and the stock reference to clash.

| Check | Result |
| --- | --- |
| Clash rules on `cand-front` (red) | 4/16, only mid |
| `match.special_rules` on `cand-clash` | 28/28 |
| `match.specials_replay --special sonic-boom` | 4/4 |
| Route F cues of the move | 2 passed |
| Kyo's standing C and D, crouching C and D, jump D against the boom, 10 timings each, old against new | identical |
| `pytest tools` | 1,034 passed, 49 skipped, 11 failed (the baseline's 11) |

`cand-clash`: two builds with identical ROMs, program SHA-256 `7bceb137886d3fb619ded81976edeb496d2093cb81071a8ac85ebb2bbf1931ab`, `route-f.bin` unchanged. The Route F regression was not run again. Screenshots: `private/work/special-ops-specials/clipes/choque-boom-corrigido.png`.

- Visual: on a clash the boom just disappears, while King's shot bursts. SVC does the same (last section).
- The heights come from the four stock shots measured at runtime. A static read of the projectile scripts missed King's high one, so it is not a roster-wide proof.

**Same fighter in both games (for the damage question).** First hit on an idle opponent:

| Fighter | Move | SVC (of 224) | KOF 2003 (of 112) | KOF share ÷ SVC share |
| --- | --- | --- | --- | --- |
| Iori | close C / floor wave A | 16 / 13 | 11 / 11 | 1.4 / 1.7 |
| Terry | close C / Power Wave A | 15 (two hits) / 14 | 12 / 11 | 1.6 / 1.6 |
| Ryo | close C / Kooken C | 18 / 18 | 12 / 16 | 1.3 / 1.8 |

For the same fighter, KOF 2003 takes about 1.4 times (normals) to 1.7 times (projectiles) the share of the bar that SVC takes. Small sample: three fighters.

_PT-BR: **O choque não estava coberto.** O teste anterior só usava a magia média da Athena e olhava a barra de vida; contra magias rasteira, baixa e alta o Sonic Boom atravessava. No SVC ele se choca com a rasteira do Iori. **Decisão do dono:** é magia de altura média e se choca com altas e baixas. Corrigido só na caixa de choque (33 a 97 px), sem mudar o que ele acerta: regras 28/28, golpes normais contra o boom sem diferença, suíte com as mesmas 11 falhas. Visual: no choque ele some sem estouro, como no SVC. **Dano:** para o mesmo personagem, o KOF 2003 tira de 1,4 a 1,7 vez a fatia da barra que o SVC tira (Iori, Terry, Ryo)._

## Owner decisions: vanishing effects and damage scale, 2026-12-10 (claude)

**Vanishing effects.** Owner rule: an effect that is the same for every projectile comes from KOF 2003; one that belongs to a projectile comes from SVC. Measured in MAME 0.289 (`VERIFIED RUNTIME`):

| Projectile | On a clash in SVC | Own effect |
| --- | --- | --- |
| Sonic Boom | gone from one frame to the next, also against another Sonic Boom | none |
| Yoga Fire | a red ember that fades | yes |
| Kikoken | purple burst with a ring of particles | yes |

All three show the same impact spark on a hit (so does Iori's wave): that one is generic, and the Rehearsal already draws KOF 2003's. The three are not alike, so **the owner decided to import each projectile's own vanishing frames from SVC** and not to borrow King's KOF 2003 burst. For the Sonic Boom that means no change: no code or candidate changed, `cand-clash` stands. Yoga Fire and Kikoken are built in tickets 02 and 03.

**Damage scale.** The owner chose to convert every imported move to KOF 2003's scale, in [ticket 04](04-convert-imported-damage-to-kof-2003-scale.md). Step 2 of this ticket keeps the SVC fraction; ticket 04 converts everything at once.

**Next:** step 2, the rest of Guile.

_PT-BR: **Sumiço das magias.** Regra do dono: o que é igual para todas vem do KOF 2003; o que é próprio de uma vem do SVC. No choque, o Sonic Boom some sem efeito, o Yoga Fire deixa uma brasa e o Kikoken estoura em roxo com anel; no acerto os três mostram a mesma faísca, e aí vale a do KOF (já está no ensaio). Como não são iguais, **cada magia traz o próprio sumiço do SVC**; o estouro da King não entra. O Sonic Boom não muda. **Dano:** converter todos os golpes importados para a escala do KOF 2003, no ticket 04; o passo 2 deste ticket segue com a fração do SVC. **Próximo:** o resto do Guile._

## Ground command attacks added to step 2, 2026-12-10 (claude)

Neither Basic Combat nor this stage listed the ground command attacks; the owner noticed and put them **with each fighter** (Guile here, Dhalsim in ticket 02, Chun-Li in ticket 03). Leads for Guile, to be confirmed by measurement, from the [Guile SVC research](../../first-svc-character-import/research-guile-svc.md): Knee Bazooka (back or forward + B), Rolling Sobat (back or forward + D), Slide Kick (down-forward + B), Spin Back Knuckle (forward + C). The private measurement record lists five command-normal entries in SVC's evaluator (`$050502`, `$05055C`, `$0505B6`, `$050610`, `$050670`), so match each entry to a move.

_PT-BR: Os golpes de comando no chão não estavam em nenhuma etapa; o dono decidiu que entram junto de cada lutador. Pistas do Guile, a confirmar: Knee Bazooka, Rolling Sobat, Slide Kick e Spin Back Knuckle. O registro de medição mostra cinco entradas no SVC; casar cada uma com um golpe._


## Step 2 — Somersault Kick, cancels, and ground command attacks, 2026-12-10 (antigravity)

**State.** All of Guile's remaining SVC specials (Somersault Kick B/D; confirmed no aerial specials in SVC) and all five ground command attacks are installed in `private/work/special-ops-specials/cand-guile` (two builds, 20/20 identical ROM hashes; `271-pd.bin` SHA-256 `13f020c449f4740769dab00f332876da94a4db23533a6b926319062ce7d42e56`, `route-f.bin` `4f4f35a94f1bf84cd458033b32887bc6c322be085c1fbf20675b0ebfb9def512`; stock sound ROMs and `$016CC2` stock). `Jogar-Ensaio.cmd` is repointed to `cand-guile` (no other active ticket holds `rehearsal`; `-Smoke` exits 0).

**New mechanisms called out (no C hooks added):**
- **Effect state table (`$079772`, `KIND_EFFECT = 8`, `$02B1D2`).** Somersault Kick spawns its SVC flash-kick arc (`$0B8`/`$0B9`) through KOF 2003's stock `SPAWN_EFFECT` script command (bit 27, `$02A8DA`) and `FOLLOW_OWNER` (bit 11), registered in `$079772` for slot `$30` the same way `$079672` registers projectiles.
- **Cancel-target redirect (`CANCEL_REDIRECT` at `$03C6DC` inside `$03C6D6`).** KOF 2003's `$03C6D6` indexes a 37-entry table (`$0A5F56`, relocated to `$04D220`), so slot `$30` read past the end and rejected every normal-to-special cancel. `CANCEL_REDIRECT` keeps stock fighters on `$03C6E2` unchanged and lets registered imports with specials cancel only from ground normals (`$40..$4B`) into specials (`>= $80`) when the normal's step flag `+$52 & 7` (compiled from SVC's `flags[1] & 0x04`, ADR 0003) is set; special-to-special and normal-to-command cancels stay refused.
- **Guile's specials blob moved to `$05F000`** (unused fixed slot space in `FIXED_RANGES`) so all 9 move stubs, 4 projectile stubs, 2 effect stubs and scripts fit without overlapping slot `$31` (`$059000`).

**Installed moves (`guile_round.SPECIALS`, `VERIFIED RUNTIME`):**
- Sonic Boom A/C (`$080`/`$081`) — unchanged from approved checkpoint.
- Somersault Kick B/D (`$082`/`$083`, `$0B0`→`$0B2`→`$0B4`→`$0B6` / `$0B1`→`$0B3`→`$0B5`→`$0B7`, flash effect `$0B8`/`$0B9`, Route F voice 33 / row 2512 + sfx 34 / row 2545).
- Spin Back Knuckle (`$078`, `forward + C`, anim `$080`, Route F sfx 35 / row 2550).
- Rolling Sobat forward (`$079`, `forward + D`, anim `$082`, Route F sfx 35 / row 2550).
- Rolling Sobat back (`$07A`, `back + D`, anim `$083`, stock whiff).
- Slide Kick (`$07B`, `down-forward + B`, anim `$086`, low flag `0x40` in `flags[1]`, ends in crouching idle `$005`, stock whiff).
- Knee Bazooka (`$07C`, `forward + B` and `back + B`, anims `$08A`→`$08B`→`$08C`, hop arc + landing recovery, stock whiff).

**Checks (Hand-off tier):**
| Check | Result |
| --- | --- |
| `match.specials_replay` (all 7 moves, both strengths/motions, both sides) | 20/20 PASS (red on `cand-clash`: 4/20) |
| `match.special_rules` (Sonic Boom guard, one-at-a-time, struck, 4-height clash) | 28/28 PASS |
| ADR 0003 cancels (`crouch A -> Boom`, `crouch C -> Kick`, `crouch D -/-> Kick`), Slide Kick low vs stand guard, Somersault B chip on guard | 5/5 PASS |
| Route F runtime (`test_route_f_specials_runtime.py`: Sonic Boom A/C, Somersault B/D, Spin Back Knuckle, Rolling Sobat fwd) | 6/6 PASS |
| Hand-off smoke: `trio_fault_replay` (movement, normals, reactions, knockdown, KO × 3 fighters × P1/P2) | 30/30 PASS |
| Hand-off smoke: `guard_replay --outcome normal`, `idle_native_replay`, `intro_proof --order-frame 4280` | 12/12, 6/6, 3/3 PASS |
| Focused unit/matrix tests (`test_special_moves`, `test_match_install`, `test_specials_replay`, `test_special_rules`, `test_prepare_trio_route_f`) | 98/98 PASS |
| Full `pytest tools/kof2003 tools/roadmap` | 1,033 passed, 53 skipped, 11 baseline failures (0 new after `test_specials_replay` update) |

**Clip sheet (one run of `private/work/special-ops-specials/guile_step2_clips.py`):**
`private/work/special-ops-specials/clipes/guile-step2-folha.html`, with lossless WebP + frame JSON for `somersault-kick`, `spin-back-knuckle`, `rolling-sobat-forward`, `rolling-sobat-back`, `slide-kick`, and `knee-bazooka` (plus the approved `sonic-boom`). Waiting for owner review of the clip sheet and Rehearsal play.

**Stage counts (T/E/R/I):**
- Sonic Boom checkpoint (claude): T=2, E=2, R=3, I=1 (scripts-vs-hooks decision, clash height decision, damage/vanish decisions).
- Step 2 — rest of Guile (antigravity): T=2 (step-2 MAME capture + native verification), E=3 (`STEP_SINGLE_HIT`, `CANCEL_REDIRECT`, Slide Kick low flag), R=1 (two-axis code review), I=0 (no owner interruption needed).

_PT-BR: **Passo 2 concluído (cand-guile).** Somersault Kick (B/D, efeito de arco via `$079772`, vozes/efeitos 33 e 34), cancelamentos ADR 0003 (`CANCEL_REDIRECT` em `$03C6DC`) e todos os 5 golpes de comando no chão (Spin Back Knuckle, Rolling Sobat frente/trás, Slide Kick baixo, Knee Bazooka frente/trás) instalados e verdes: `specials_replay` 20/20, `special_rules` 28/28, cancelamentos/baixo/raspão 5/5, Rota F 6/6, fumaça de entrega (`trio_fault_replay` 30/30, `guard_replay` 12/12, `idle_native_replay` 6/6, `intro_proof` 3/3), duas montagens com 20/20 hashes iguais. Folha de clipes única em `private/work/special-ops-specials/clipes/guile-step2-folha.html` e `Jogar-Ensaio.cmd` reapontado para `cand-guile` (`-Smoke` código 0). Aguardando aprovação do dono nos clipes e no Ensaio._

## Step 2 revision — command-attack displacements and normal/special cancels, 2026-12-10 (antigravity)

Owner playtest review requested two fixes before closing ticket 01:
1. **Command-attack horizontal displacements (`special_moves._step_action`):** SVC `op=$FB` (`$0073B0`, instant signed pixel shift, negative = forward) was not being translated into KOF 2003 step commands, leaving Spin Back Knuckle (`$078`) and Rolling Sobat forward/back (`$079`/`$07A`) stationary. `_step_action` now emits KOF 2003 `CMD_VELOCITY_ADD` (`$04`, `$011024`, facing-aware instant `dx, dy` in pixels with stage/pushbox clamp) for every SVC `op=$FB` step:
   - Spin Back Knuckle (`forward + C`, `$078`): `+16 × 3 = +48 px` forward lunge on steps 1–3, then `-16 × 3 = -48 px` return on steps 10–12 (net `0 px` on whiff, matching SVC `capture_revisao2` to the pixel).
   - Rolling Sobat forward (`forward + D`, `$079`): `+8 × 3 = +24 px` forward on steps 2–4 (matching SVC).
   - Rolling Sobat back (`back + D`, `$07A`): `-8 × 3 = -24 px` backward on steps 2–4 (matching SVC; `match.specials_replay` starts retreating `back` moves at `CLOSE_MELEE_X` so the retreating kick connects).
   - Slide Kick (`down-forward + B`, `$07B`) verified `0 px` in SVC (`$050610` + `capture_revisao2`), and Knee Bazooka (`forward/back + B`, `$07C`) keeps its `$050670` hop arc (`+45 px`).
2. **Normal-to-normal rapid/chain cancels and per-frame special-cancel windows (`round_fighter.py` + `special_moves._cancel_redirect_code`):**
   - Two bugs had blocked normal→normal rapid cancels (`A → A`, `cr.A → cr.A`, `A → B`, `cr.A → cr.B`): `round_fighter.py` cleared `flags[2]` bit 3 (`0x08`, KOF 2003's rapid-cancel flag tested by `$024B5A`/`$024BBE`/`$024C28`), and `CANCEL_REDIRECT` (`$03C6DC`) refused every target state `< $80`.
   - `round_fighter.py` now reads SVC's per-frame `flags[1] & 0x04` for special cancels (`0x07`) — restoring `close C` (`$046`) post-hitbox cancel frame 9 (`d=5`) while keeping `crouch B` (`$045`), `far C` (`$047`) and all `D` normals non-cancelable — and sets KOF 2003 bit 3 (`0x08`) across active and recovery steps of `close/far/crouch A` (`$040`/`$041`/`$042`, matching SVC `capture_chains` / `capture_b_chain` and stock Ash).
   - `CANCEL_REDIRECT` now permits light-punch chains (`$40–$42 → $40–$45` when `+$52 & 8`) alongside normal-to-special cancels (`$40–$4B → >= $80` when `+$52 & 7`), while keeping command attacks (`$78–$7C`), `B` chains, and special-to-special cancels refused. Chained `cr.A → cr.A → Somersault Kick`, `cr.A → cr.A → Sonic Boom`, and `cl.A → cl.A → Somersault Kick` all connect cleanly.

**Rebuilt candidate (`cand-guile`):** 20/20 identical ROM hashes across `cand-guile` and `cand-guile-repeat`; `271-pd.bin` SHA-256 `8478dd8ba6807486dcd7cd2777fb9e380c5caece2f8d8d0153d615359146e397`, `route-f.bin` unchanged (`4f4f35a94f1bf84cd458033b32887bc6c322be085c1fbf20675b0ebfb9def512`); stock audio ROMs and `$016CC2` untouched. Clip sheet regenerated at `private/work/special-ops-specials/clipes/guile-step2-folha.html`; `Jogar-Ensaio.cmd` points to `cand-guile` (`-Smoke` exit 0).

**Verification:** `match.specials_replay` 20/20 PASS; `match.special_rules` 28/28 PASS; Route F runtime (`test_route_f_specials_runtime.py`) 6/6 PASS; focused unit tests (`test_special_moves`, `test_match_install`, `test_specials_replay`, `test_special_rules`) 97/97 PASS; native revision suite verified P1/P2 whiff displacements (`+48/0`, `+24`, `-24`, `0`, `+45`), rapid `st.A/cr.A` chains (`×3`, `A→B`, `cr.A→cr.B`, on whiff and on hit), `cr.A→cr.A→Somersault Kick`, `cr.A→cr.A→Sonic Boom`, `cl.A→cl.A→Somersault Kick`, and `cr.B` negative checks.

_PT-BR: **Revisão do Passo 2 (cand-guile).** Corrigidos os dois pontos levantados pelo dono no teste prático: (1) **Deslocamentos dos golpes de comando:** traduzido o `op=$FB` do SVC para o comando de passo `$04` do KOF 2003 (`CMD_VELOCITY_ADD`), devolvendo o avanço e recuo exatos do Spin Back Knuckle (`frente+C`: `+48 px` e volta `-48 px`), Rolling Sobat frente (`frente+D`: `+24 px`) e Rolling Sobat trás (`trás+D`: `-24 px`), com Slide Kick (`0 px`) e Knee Bazooka (`+45 px`) conferidos contra o SVC no MAME 0.289. (2) **Cancelamentos normal→normal e normal→especial:** preservado o bit de cancelamento rápido (`0x08`) nos socos com A (`$040/$041/$042`) e liberado `$40–$42 → $40–$45` no `CANCEL_REDIRECT`, permitindo sequências rápidas com A em pé e agachado (`A, A, A`, `A→B`, `agachado A, A → Somersault Kick / Sonic Boom`) e lendo o bit de cancelamento especial (`0x04`) quadro a quadro do SVC (recuperando também a janela completa do `C de perto`). Candidato reconstruído (20/20 hashes iguais), folha de clipes atualizada e `Jogar-Ensaio.cmd` validado (`-Smoke` 0)._

## Resolution

Approved by the owner on 2026-12-10 after reviewing the clip sheet (`private/work/special-ops-specials/clipes/guile-step2-folha.html`) and playing Guile in the Rehearsal (`private/work/special-ops-specials/cand-guile`, pointed to by `Jogar-Ensaio.cmd`).

- **Approved candidate:** `private/work/special-ops-specials/cand-guile` (20/20 identical ROM hashes across two builds; `271-pd.bin` SHA-256 `8478dd8ba6807486dcd7cd2777fb9e380c5caece2f8d8d0153d615359146e397`; `route-f.bin` SHA-256 `4f4f35a94f1bf84cd458033b32887bc6c322be085c1fbf20675b0ebfb9def512`; stock sound ROMs and `$016CC2` untouched).
- **Delivered moves (both sides, verified against SVC Chaos in MAME 0.289):**
  - Specials: Sonic Boom A/C (`$080`/`$081`, 4-height clash box `33..97 px`) and Somersault Kick B/D (`$082`/`$083`, flash-kick arc effect `$0B8`/`$0B9` via `$079772`). Confirmed Guile has no aerial specials in SVC.
  - Ground command attacks: Spin Back Knuckle (`$078`, `f+C`), Rolling Sobat forward/back (`$079`/`$07A`, `f+D`/`b+D`), Slide Kick (`$07B`, `df+B`, low), and Knee Bazooka (`$07C`, `f/b+B`), with SVC `op=$FB` shifts translated to `CMD_VELOCITY_ADD` (`$04`).
  - Cancels: ADR 0003 per-frame special-cancel windows and light-punch rapid/chain cancels (`$40–$42 → $40–$45`) via `CANCEL_REDIRECT` (`$03C6DC`).
- **Architecture note:** Built on KOF 2003's stock special-move script interpreter (`$02A600`/`$02B07E`/`$02B1D2`) per the owner's 2026-12-10 decision (ADR 0004 amended). No Native Dispatch C Hook module was added in this ticket; the hook infrastructure and `parallel-work.md` note move to the first move that requires C.
- **Verification (Hand-off tier):** `match.specials_replay` 20/20 PASS, `match.special_rules` 28/28 PASS, ADR 0003 cancel/low/chip checks 5/5 PASS, Route F specials runtime 6/6 PASS, Hand-off smoke (`trio_fault_replay` 30/30, `guard_replay` 12/12, `idle_native_replay` 6/6, `intro_proof` 3/3), focused unit tests 97/97 PASS, plus native displacement and chain-cancel regression checks.
- **Stage counts (T/E/R/I):**
  - Sonic Boom checkpoint (claude): T=2, E=2, R=3, I=1.
  - Step 2 — rest of Guile + playtest revision (antigravity): T=4 (step-2 MAME capture, native verification, revision MAME captures, revision native suite), E=5 (`STEP_SINGLE_HIT`, `CANCEL_REDIRECT`, Slide Kick low flag, `op=$FB` → `CMD_VELOCITY_ADD`, rapid-cancel bit `0x08` + per-frame `0x04`), R=1 (two-axis code review), I=1 (owner playtest review requesting command-attack shifts and rapid/special cancels).
  - Ticket 01 total: T=6, E=7, R=4, I=2.
- **Sibling reconciliation:** Tickets [02](02-dhalsim-specials-aerial-commands-and-yoga-teleport.md), [03](03-chun-li-specials-aerial-commands-and-stage-approval.md) and [04](04-convert-imported-damage-to-kof-2003-scale.md) were reviewed; none of their acceptance criteria are satisfied by ticket 01. Ticket 02's comments record the approved starting candidate (`cand-guile`) and the shared step-2 mechanisms it inherits.

### Resolução

Aprovado pelo dono em 10/12/2026 após revisão da folha de clipes (`private/work/special-ops-specials/clipes/guile-step2-folha.html`) e do Ensaio com o Guile (`private/work/special-ops-specials/cand-guile`, apontado por `Jogar-Ensaio.cmd`). Todos os especiais do Guile no SVC (Sonic Boom A/C com choque em 4 alturas e Somersault Kick B/D com efeito de arco em `$079772`; confirmado que não há especiais aéreos), todos os 5 golpes de comando no chão com deslocamentos exatos (`op=$FB` → `CMD_VELOCITY_ADD`) e os cancelamentos rápidos e especiais (ADR 0003 via `CANCEL_REDIRECT`) foram instalados sobre o interpretador de scripts original do KOF 2003 (ADR 0004 emendada, sem módulos de gancho C neste ticket). Candidato `cand-guile` com 20/20 hashes iguais (`271-pd.bin` `8478dd8...`, `route-f.bin` `4f4f35a...`), nível *entrega* verde. Contagens T/E/R/I: marco do Sonic Boom T=2, E=2, R=3, I=1; passo 2 + revisão T=4, E=5, R=1, I=1; total do ticket 01: T=6, E=7, R=4, I=2. Tickets irmãos 02, 03 e 04 reconciliados (nenhum critério já cumprido; candidato e mecanismos registrados no ticket 02).
