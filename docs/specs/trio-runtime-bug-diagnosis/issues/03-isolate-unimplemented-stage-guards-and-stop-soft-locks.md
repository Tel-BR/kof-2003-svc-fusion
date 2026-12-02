---
title: "Isolate unimplemented-stage safety guards from official physics and stop all soft-locks"
triage: ready-for-agent
status: closed
assignee: antigravity
touches: [import-tools, program-rom]
---

# 03 Isolate unimplemented-stage safety guards from official physics and stop all soft-locks

[Parent specification](../spec.md)

## What to build

Using the red-capable harness from ticket 01 and Phases 3–6 of `/diagnosing-bugs`, diagnose why Imported Characters soft-lock when entering any state whose Import Stage has not yet been implemented — specifically:

1. Taking a hit from the opponent (damage/hitstun/knockdown states).
2. Pressing unimplemented combat inputs (`A+B` evasive roll, normal attack buttons).
3. Triggering Quick Shift (which currently consumes 1 power stock before freezing the fighter).
4. Half-wired locomotion states (`$001`/`$002` walk handlers active while movement physics in `rows.bin` are all zeros, playing walk-in-place with `Δx = 0`).

Design and implement a **clean, explicitly isolated pre-stage safety guard layer** (strictly separated from officially measured physics and animations) so that:

- Every unimplemented state either cleanly refuses entry (without spending power stocks) or safely recovers back to Standing Idle (`$000`) with cleared lock/hitstun flags — zero soft-locks across the trio and every future Imported Character.
- Half-wired locomotion states do **not** run with fabricated or zeroed walk/jump physics: either guard walk `$001`/`$002` cleanly as unimplemented until the Basic Combat stage installs measured speeds, or explicitly mark the boundary in code so zero fake physics pollute `rows.bin` or the Stage Playbook.
- When the upcoming Basic Combat stage adds measured movement, defense, hit reactions, normals and boxes, each real state replaces its guard entry cleanly in one place.

_PT-BR: Usando o harness do ticket 01 e as Fases 3–6 do `/diagnosing-bugs`, diagnosticar por que os Personagens Importados travam ao entrar em qualquer estado cuja Etapa de Importação ainda não foi implantada — em especial:_

1. _Ser atingido pelo oponente (estados de dano/hitstun/queda)._
2. _Acionar comandos de combate não implantados (esquiva `A+B`, botões de golpe normal)._
3. _Executar Quick Shift (hoje consome 1 barra de poder e congela o lutador)._
4. _Estados de locomoção meio-ligados (handlers de andar `$001`/`$002` ativos com `rows.bin` todo zerado, rodando animação no lugar com `Δx = 0`)._

_Projetar e implantar uma **camada explícita e isolada de guarda de etapas não implantadas** (estritamente separada de físicas e animações medidas oficialmente) para que:_

- _Todo estado ainda não implantado recuse a entrada de forma limpa (sem gastar barra de poder) ou retorne com segurança à Postura Parada (`$000`) limpando flags de travamento — zero soft-locks no trio e em qualquer futuro Personagem Importado._
- _Nenhuma velocidade de andar ou pular seja inventada ou deixada meio-ligada com `rows.bin` zerado: a separação entre guarda provisória e física oficial medida deve ficar cristalina no código e nos testes._
- _Quando a futura etapa de Combate Básico trouxer movimentação, defesa, apanhar, normais e caixas medidos contra o SVC, cada estado oficial substitua sua guarda num único ponto limpo._

## Blocked by

- [01 Reproducible native fault harness for the 5 trio failure patterns](01-reproducible-native-fault-harness.md)

## Acceptance criteria

- [x] Ranked falsifiable hypotheses and confirmed root causes for hit soft-lock, button/roll soft-lock, Quick Shift stock-drain lock, and zeroed-physics walk-in-place are documented in the resolution.
- [x] Pre-stage safety guards live in an explicitly named, isolated boundary clearly separated from measured fighter declarations and `rows.bin` physics (zero fabricated walk/jump velocities).
- [x] On Guile, Dhalsim and Chun-Li, taking a hit, pressing `A+B` or normal buttons, or inputting Quick Shift never soft-locks the fighter and never drains power stock into a frozen state; the fighter remains responsive and returns to Standing Idle (`$000`).
- [x] Locomotion states not yet measured (`$001`/`$002` walk, jump) follow the explicit guard policy cleanly (no walk-in-place bug with zero displacement).
- [x] Regression tests (unit + ticket 01 native fault harness) verify the guards fail when removed and pass across all three fighters without breaking selection, HUD, intro, Route F, Standing Idle or normal switches.

_PT-BR:_

- _[x] Hipóteses ranqueadas e causas raiz confirmadas (travamento ao apanhar, botões/`A+B`, Quick Shift gastando barra e andar no lugar com física zerada) ficam registradas na resolução._
- _[x] As guardas de etapas não implantadas vivem numa camada nomeada e isolada, claramente separada das declarações medidas e da física de `rows.bin` (zero velocidades de andar/pular inventadas)._
- _[x] Em Guile, Dhalsim e Chun-Li, apanhar, apertar `A+B`/botões ou acionar Quick Shift nunca trava o lutador nem gasta barra num estado morto; o lutador continua responsivo na Postura Parada (`$000`)._
- _[x] Estados de locomoção ainda não medidos seguem a política explícita de guarda de forma limpa (sem o bug de andar no lugar com `Δx = 0`)._
- _[x] Testes de regressão (unitários + harness nativo do ticket 01) passam nos três lutadores sem regressão na seleção, HUD, intro, Rota F, Postura Parada ou trocas normais._

## Resolution

### Hypotheses (Phase 3) and confirmed root causes (Phase 4)

Starting from the deterministic red baseline on `cand-crouch-fix` (30 FAIL across `forward`, `back`, `up`, `quick-shift`, `roll`, `normal-a..d` and `hit`; 3 PASS on `crouch`), five ranked falsifiable hypotheses were tested against KOF 2003's 68000 engine routines and the native probe traces:

1. **`H_IDLE` (`$02580A`) catch-all trap (Confirmed).** `round_fighter.py` initialised every unimplemented slot of the 721-entry state table to `H_IDLE`. When `COMMIT_STATE` (`$026A3C`) or the hit dispatcher (`$03CA38`) commits an unimplemented state (`$008`, `$030`, `$041..$04A`, `$061`, `$0E8`, `$122`), the engine writes `+$20 = state`, latches state/hitstop/hitstun lock bits (`+$0C` bit 0, `+$D5` bit 4, `+$D6` bits 0/2, `+$D8` bit 3, `+$DB` bit 0, `+$15D`) and clears `+$DE` bit 2. `H_IDLE` loops action `$000` without resetting `+$20` or calling `COMMIT_STATE(0)` / hit cleanup, so `INPUT_SCAN` (`$025056` masking `+$D4 & $7B0578` and `+$D8 & $08000008`, and `$029436` checking `+$DB` bit 0) permanently ignores all subsequent input.
2. **Pre-commit stock consumption on Quick Shift (`$061`) via inherited Ash Crimson command lists (Confirmed).** Slots `$30`–`$32` still carried the stock default offsets in `$79872` / `$798F2`, pointing directly to Ash Crimson's (`$00`) command lists (`$079972` / `$07B416`). Record 4 (`$0799B2`) matches Quick Shift (`$061`) and calls `SPEND_STOCKS` (`$028506`) at `$02975C` *before* `COMMIT_STATE` runs — while also exposing Ash's specials and supers.
3. **Walk-in-place caused by zeroed `rows.bin` (Falsified on storage location; true cause confirmed).** Inspecting stock fighters (`$00`, `$1E`) showed `rows.bin` carries attack/hit properties (`+$E0..+$E6`), not walk speed. KOF 2003 encodes walk speed in step 0 of actions `$001`/`$002` via `CMD_VELOCITY_SET` (`0x06`). Because `round_fighter.py` installed `H_WALK_FWD`/`H_WALK_BACK` while compiling `$001`/`$002` with `velocity_override=None` (`CMD_NONE`), holding forward or back played the walk poses with `Δx = 0`.
4. **Unfiltered universal `INPUT_SCAN` transitions (`$024280`) entering unimplemented states (Confirmed).** `INPUT_SCAN` dispatches walk (`$001`/`$002`), prejump (`$008..$00A`), roll (`$030`/`$031`), normals (`$040..$050`), dash/backstep (`$023`/`$024`), taunt (`$003`) and guard (`$029`/`$02C`) directly to `$024340` (`COMMIT_STATE`), mutating scratch direction/jump/posture flags (`$025252`, `$025276`, `$024AB4`) before commit.
5. **Hit-reaction state leaves persistent hitstop/hitstun flags not cleared by `COMMIT_STATE(0)` alone (Confirmed).** `$03CA38` sets `+$D8` bit 3 and `+$15D`, and `$026C0C` sets `+$DB` bit 0; `COMMIT_STATE(0)` (`$026A9E` + `$026D1C`) does **not** clear `+$D8` bit 3. Authentic hit handlers clear hitstop (`bclr #3, $d8(a4)`, `bclr #1, $0e(a4)`, `clr.b $15d(a4)`) and invoke the engine's hit-exit cleanup helper `$04055E` (clearing `+$DB` bit 0, `+$0C` bit 0, command buffer flags, burn/tint, and `pos_y`).

### Isolated pre-stage safety guard architecture

All temporary pre-stage safety guards are isolated in [stage_guard.py](../../../../tools/kof2003/import_slot/stage_guard.py) (fixed ROM `$0BA140`–`$0BA29F`, immediately after `round_intro.INPUT_GUARD`), with zero fabricated velocities and zero edits to `rows.bin`:

- **`FALLBACK_HANDLER` (`$0BA140`)**: replaces the `H_IDLE` catch-all in every unimplemented slot of `state.bin`. Any forced entry (including opponent hits `$0E8`/`$122` or direct `COMMIT_STATE` calls) clears hitstop/freeze flags (`+$D8` bit 3, `+$0E` bit 1, `+$CE`, `+$15D`, `+$15A`), calls `$04055E`, zeroes velocities/accelerations, commits Standing Idle (`$000`), and resumes `H_IDLE`.
- **`COMMAND_GUARD` (`$0BA1A0`, hooked at `$029462`)**: runs after KOF 2003's built-in lock/hitstun checks (`$029436`–`$02945E`, preserving round-intro Z80/YM2610 timing and hitstun buffer clearing) and blocks Ash's inherited `$79872`/`$798F2` lists for fighters registered in `match_install.REGISTRY`. Quick Shift spends zero stock and falls through cleanly to the approved Multi-Shift tag switch (`$039`/`$038`).
- **`PRE_COMMIT_GUARD` (`$0BA1E0`, hooked at `$024340`)**: before `INPUT_SCAN` commits any player-initiated state (`< $0D0`) for a registered import, checks whether `state.bin[wanted]` still points to `FALLBACK_HANDLER`. If so, it refuses entry without disturbing Standing Idle or Neutral Crouch and restores scanner scratch flags (`+$D4`, `+$D7`, `+$DE` bit 2, `+$DF`). Forced reactions (`>= $0D0`) commit into `FALLBACK_HANDLER`.
- **Unmeasured locomotion boundary (`UNIMPLEMENTED_LOCOMOTION_STATES = {0x001, 0x002}`)**: `round_fighter.py` removes `$001`/`$002` from `POSTURE_AND_TAG_STATES` and refuses to install them while unmeasured; walk states route to `FALLBACK_HANDLER` and are refused cleanly by `PRE_COMMIT_GUARD`.
- **One-place Basic Combat replacement & single-slot safety**: when Basic Combat installs measured walk, jump, guard, roll, normals or hit reactions, replacing a state's entry in `state.bin` automatically bypasses `PRE_COMMIT_GUARD` and `FALLBACK_HANDLER` for that state. `match_install.py` installs `stage_guard` in both `prepare_round_intros` and single-slot `register_slot` whenever `state.bin` references `FALLBACK_HANDLER`.

### Verification and native proof

Built deterministic Route F candidate `private/work/trio-runtime-faults/cand-safety-guards` (two repeated ROM builds hash identically across all 20 files; `271-pd.bin` SHA-256 `7c2b94922a03a4a50c1c28545d90afa013360f45acbb97a4884c9ac985ee6cf0`; stock sound ROMs and `$016CC2` table byte-identical):

- **Ticket 01 native fault harness (`match.trio_fault_replay`)**: **33/33 green** (30 `PASS`, 3 `OBS` on future jump with control retained, 0 `FAIL`, exit 0) across Guile, Dhalsim and Chun-Li; zero stock spent on Quick Shift; hit damage registers (`112→98/99/99`) with clean recovery to `$000`.
- **Post-incident responsiveness stress checks**: **24/24 passed** (`up`, `up+a`, `a+b`, normal `c`, `hit`, `down+a`, `down+up+a`, and Ash QCF×2+A super input followed by 11-frame neutral crouch across all three fighters; stock stays 3 and neutral crouch `$004/$005/$006` completes cleanly).
- **Prior stage regressions**: `match.idle_native_replay` **6/6**, `match.intro_proof --order-frame 4280` **3/3**, `match.idle_proof` **16/16** (21-tick switch return, 0 turn ticks), `test_route_f_trio_runtime.py` **3/3** (bit-exact and Z80-clock-exact against a fresh `--unvoiced` control).
- **Unit & tracked pytest suite**: 11 new tests in `tools/kof2003/import_slot/tests/test_stage_guard.py` (including Capstone 68000 disassembly verification, idempotence, occupied/corrupt-site refusal, unmeasured locomotion refusal, one-place replacement, and single-slot/trio wiring); full suite `python -m pytest tools/kof2003 tools/roadmap` **684 passed, 29 skipped, 0 failed**.
- **Rehearsal shortcut**: `Jogar-Ensaio.cmd` repointed to `private/work/trio-runtime-faults/cand-safety-guards/Jogar-Ensaio.ps1` (verified `-Smoke` exit 0).
- **Owner approval (2026-12-02):** the owner played `cand-safety-guards` via `Jogar-Ensaio.cmd` and approved the behaviour: walk-in-place is gone, neutral crouch works, and pressing buttons no longer locks the fighter. **Playtest finding to prioritise:** when HP is fully depleted (`DOWN` / KO), `FALLBACK_HANDLER` returns the KO'd fighter to `$000` instead of completing a KO lie-down and exiting the match/calling the next teammate (`$03F`), leaving the round stalled on `DOWN`. Per owner direction, KO animations and the KO exit / next-teammate lifecycle must be brought forward in the upcoming Basic Combat stage (handed off via ticket 04).

### Resolução em português

**Hipóteses (Fase 3) e causas raiz confirmadas (Fase 4).** Partindo da linha de base vermelha no `cand-crouch-fix` (30 falhas no harness nativo e 3 `PASS` no agachar), cinco hipóteses falseáveis foram verificadas contra o motor 68000 do KOF 2003 e as sondas nativas:

1. **Armadilha do catch-all `H_IDLE` (`$02580A`) — confirmada:** `round_fighter.py` preenchia todo estado não implantado com `H_IDLE`. Quando `COMMIT_STATE` (`$026A3C`) ou o disparo de golpe (`$03CA38`) entra em `$008`, `$030`, `$041..$04A`, `$061`, `$0E8` ou `$122`, flags de travamento/hitstop/hitstun são marcadas (`+$0C` bit 0, `+$D5` bit 4, `+$D6` bits 0/2, `+$D8` bit 3, `+$DB` bit 0, `+$15D`) e `+$DE` bit 2 é zerado. `H_IDLE` apenas anima `$000` sem resetar `+$20` nem limpar essas flags, travando `INPUT_SCAN` permanentemente.
2. **Gasto de barra no Quick Shift (`$061`) por listas herdadas do Ash Crimson — confirmada:** nos slots `$30`–`$32`, `$79872`/`$798F2` apontavam para as listas de comando do Ash (`$00`), onde o registro 4 (`$0799B2`) casa Quick Shift (`$061`) e chama `SPEND_STOCKS` (`$028506`) em `$02975C` antes mesmo do `COMMIT_STATE` (expondo também especiais e supers do Ash).
3. **Andar no lugar por `rows.bin` zerado — falseada quanto ao local; causa real confirmada:** `rows.bin` guarda propriedades de ataque/dano, não velocidade de andar. O KOF 2003 codifica a velocidade no passo 0 dos *step scripts* `$001`/`$002` via `CMD_VELOCITY_SET` (`0x06`). Como `round_fighter.py` instalava `H_WALK_FWD`/`H_WALK_BACK` sem velocidade medida (`CMD_NONE`), os lutadores animavam a caminhada com `Δx = 0`.
4. **Transições universais sem filtro no `INPUT_SCAN` (`$024280`) — confirmada:** walk, prejump, roll, normais, dash, taunt e guard iam direto a `$024340` (`COMMIT_STATE`) já alterando flags temporárias (`$025252`, `$025276`, `$024AB4`).
5. **Flags persistentes de hitstop/hitstun não limpas só por `COMMIT_STATE(0)` — confirmada:** `COMMIT_STATE(0)` não limpa `+$D8` bit 3; a recuperação real exige limpar hitstop (`+$D8` bit 3, `+$0E` bit 1, `+$CE`, `+$15D`, `+$15A`) e chamar o auxiliar nativo `$04055E`.

**Arquitetura isolada de guardas (`stage_guard.py`).** Instalada em ROM fixa `$0BA140`–`$0BA29F` sem inventar nenhuma velocidade nem alterar `rows.bin`: `FALLBACK_HANDLER` (`$0BA140`) substitui o catch-all `H_IDLE` e recupera qualquer entrada forçada (como levar golpe `$0E8`/`$122`) para `$000`; `COMMAND_GUARD` (`$0BA1A0`, gancho em `$029462` após as checagens de bloqueio/hitstun do motor) bloqueia as listas herdadas do Ash preservando o tempo exato da intro/Rota F e deixando `B+C` seguir para a troca normal sem gastar barra; `PRE_COMMIT_GUARD` (`$0BA1E0`, gancho em `$024340`) recusa entradas do jogador (`< $0D0`) que ainda apontam para `FALLBACK_HANDLER` sem interromper a Postura Parada nem o agachar neutro; e `UNIMPLEMENTED_LOCOMOTION_STATES` impede reinstalar `$001`/`$002` antes do Combate Básico.

**Provas nativas e regressões.** No candidato determinístico `cand-safety-guards` (`271-pd.bin` SHA-256 `7c2b94922a03a4a50c1c28545d90afa013360f45acbb97a4884c9ac985ee6cf0`): harness de falhas **33/33 verde** (30 `PASS`, 3 `OBS` no salto futuro com controle mantido, 0 `FAIL`), 24/24 testes de estresse pós-incidente, `idle_native_replay` **6/6**, `intro_proof` **3/3**, `idle_proof` **16/16**, `test_route_f_trio_runtime` **3/3** (idêntico em relógio Z80 ao controle sem voz), suíte completa `pytest` **684 passed, 29 skipped, 0 failed**, e `Jogar-Ensaio.cmd` apontado para `cand-safety-guards` com `-Smoke` encerrando em código 0.

**Aprovação do dono (02/12/2026):** o dono testou `cand-safety-guards` pelo `Jogar-Ensaio.cmd` e aprovou — o personagem não anda mais no lugar, apenas agacha neutro e não trava ao apertar botões. **Achado do teste manual para antecipar:** quando a vida chega a zero (`DOWN` / KO), `FALLBACK_HANDLER` devolve o lutador nocauteado para `$000` em vez de concluir a queda de KO e sair da partida/chamar o próximo parceiro (`$03F`), travando o encerramento da rodada. Por decisão do dono, o ticket de animações de KO e ciclo de saída/próximo parceiro no `DOWN` deve ser antecipado na etapa de Combate Básico (repassado pelo ticket 04).
