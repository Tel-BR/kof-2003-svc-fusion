---
title: "Standing, crouching and air hit reactions"
triage: ready-for-agent
status: closed
assignee: antigravity
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 07 Standing, crouching and air hit reactions

[Parent specification](../spec.md) · Delivery 4 of 5

## What to build

Guile, Dhalsim and Chun-Li react to being hit standing, crouching and in the air. Each reaction plays its measured flinch, hitstun and pushback, then returns the fighter to its next state the way stock KOF 2003 handlers do. Today the guard returns every hit to Standing Idle (`hit` scenario).

The stimuli are the normals verified in tickets 05 and 06 and stock fighters' normals. Hits that knock down or dizzy belong to ticket 08. Reaction handlers exit through `$04055E` and clear hitstop like stock handlers (handoff pattern P6).

_PT-BR: Guile, Dhalsim e Chun-Li reagem a golpes recebidos em pé, agachados e no ar. Cada reação toca o recuo, o tempo de atordoamento e o empurrão medidos, e devolve o lutador ao estado seguinte como os handlers originais do KOF 2003. Hoje a guarda devolve todo golpe à Postura Parada (cenário `hit`). Os estímulos são os normais verificados nos tickets 05 e 06 e os normais dos lutadores originais. Golpes que derrubam ou deixam tonto são do ticket 08. As reações saem por `$04055E` e limpam o hitstop como as originais (padrão P6)._

## Blocked by

- [06 Aerial normals](06-aerial-normals.md)

## Acceptance criteria

- [x] Red first: the `hit` scenario changes from the guard outcome to the measured reaction, and new scenarios cover crouching and air hits, for each fighter on both sides.
- [x] Each reaction state, including `$0F0` (and `$0FE`, which the owner deferred to ticket 08 on 2026-12-06), uses `VERIFIED` animations and measured hitstun and pushback. It ends in the same next state as stock KOF 2003, with hitstop and lock flags cleared.
- [x] A lethal hit still leads to the KO path of tickets 01 and 02.
- [x] Hit voices play through Route F, verified one reaction at a time.
- [x] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [x] Owner proof: side-by-side clips of standing, crouching and air reactions and their recovery, plus play in Rehearsal. Clips are kept under `private/`.
- [x] Stage counts (T/E/R/I) are recorded in the Resolution.
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Teste vermelho primeiro: o cenário `hit` troca o resultado da guarda pela reação medida, e novos cenários cobrem golpes recebidos agachado e no ar, para cada lutador nos dois lados._
- _[x] Cada estado de reação, inclusive `$0F0` (e `$0FE`, que o dono adiou para o ticket 08 em 06/12/2026), usa animações `VERIFIED` e atordoamento e empurrão medidos, e termina no mesmo estado seguinte do KOF 2003 original, com hitstop e travas limpos._
- _[x] O golpe fatal continua levando ao KO dos tickets 01 e 02._
- _[x] Vozes de apanhar pela Rota F, verificadas uma reação por vez._
- _[x] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[x] Prova do dono: clipes lado a lado das reações em pé, agachado e no ar com a recuperação, e jogar no Ensaio. Clipes em `private/`._
- _[x] Contagens T/E/R/I na resolução._
- _[x] Nada dos jogos versionado fora de `private/`._

## Resolution / Resolução

- **Candidate & determinism.** Built `private/work/basic-combat-hits/cand-hits`. Two independent builds (`cand-hits`, `cand-hits-repeat`) gave **20/20 identical ROM hashes** (`cand-hits-rom-hashes.json`):
  - `271-pd.bin` SHA-256: `a1e603014d60cb89a661a9940f7971412f3774b7c1e768a7fcabef3b3fbf2322`
  - `route-f.bin` SHA-256: `4c0263f9e327239af0184b831b29fb52be1150d9844467d27cc182ad16b6f70c`
  - Stock sound ROMs untouched (`271-v1c.v1` `d62cfd0b...`, `271-v2c.v2` `e10f0698...`, `271-m1c.m1` `13e6ed39...`).
- **Red first.** On the previous candidate (`cand-aerial`) the new hit-reaction scenarios failed `42/42` (every hit returned to Standing Idle). On `cand-hits` all 42 pass: 7 bases (`hit`, `hit-light`, `hit-from-air`, `hit-crouch`, `hit-crouch-light`, `hit-air`, `hit-hop-air`) × both sides × Guile, Dhalsim, Chun-Li.
- **Installation.** `hit_reactions.py` installs the ground reactions (`$0E0`..`$0F5`, standing/crouching, front/back) and the air reactions (`$122`..`$125`, launch → flip → boxless landing) from SVC animations through `$0A1C8A` reaction selection (`$03D776`). Hitstun follows KOF 2003's unanimous values (11f light and air-normal, 19f heavy, 23f super-heavy, 33f stagger); the defence rows use the uniform KOF 2003 standard. Reactions exit through `$04055E` with hitstop and lock flags cleared (checked on the exit frame of every scenario). `hit-hop-air` reaches `$123` with a one-frame up tap, A on the first airborne frame and crouching C on the tap frame; a button during the prejump would make it a full jump (`$122`). `$0FE` knockdown stays guarded for ticket 08 (see its Comments).
- **Lethal hit.** `ko-p1`/`ko-p2` still run `$0DA` → `$0DC` → `$03F` → control for all fighters. The KO scripts now use ten standing-C swings with stun-gauge pauses (`ko_swing_lines`), and `build_team_wipe_input_script` drives a full three-fighter wipe. Finding for ticket 08: after about 7 rapid hits the stun gauge fills and the imported fighters stop reacting.
- **Route F audio (one reaction at a time).** Nine hit voices (`sample_id` 14..22, `$3102` light, `$3103` heavy, `$3104` hard) are declared in `trio_route_f.json` and `sound.universal_voices`. `test_route_f_hits_runtime.py` `3/3 PASS` (each reaction replayed against a `silent-roms` twin: exact YM2610 clock parity, voice within +0..+2 frames of the reaction, hop-air attack voice cut before the hit voice, centered WAV windows). `test_route_f_trio_runtime.py` `9/9 PASS` (hit voices on the ten-swing KO and the team wipe) and `test_route_f_normals_runtime.py` `6/6 PASS`. The hard voice `$3104` is installed but only played by knockdowns (ticket 08).
- **Regression battery & Rehearsal shortcut.**
  - `idle_native_replay` `6/6`, `idle_proof` `16/16`, `intro_proof --order-frame 4280` `3/3` (the three PNG sheets `match-hud-plates.png`, `order-select-leader.png` and `round-intro-poses.png` were inspected by eye).
  - `trio_fault_replay` (`--guile-mugen-run --chunli-mugen-run`): **`714/714 PASS`** (675 of ticket 06 plus the hit-reaction, KO and hop scenarios).
  - `python -m pytest tools/kof2003 tools/roadmap`: `953 passed, 26 skipped, 1 failed`. The one failure is `test_crop_adjuster.py::test_color_edit_loads_c_and_d_from_the_library_and_reopens`, a Tk/Tcl error (`tcl_findLibrary`) that appears only when the file runs after the other Tk tests; it passes alone and the file is untouched by this ticket.
  - `--agora` showed no other active ticket holding `rehearsal`, so `Jogar-Ensaio.cmd` now opens `private/work/basic-combat-hits/Jogar-Ensaio-Reacoes.ps1` (`cand-hits`); `cmd /c Jogar-Ensaio.cmd -Smoke` exits `0`.
- **Owner proof (under `private/work/basic-combat-hits/clipes/`).** Side-by-side WebP clips, SVC MAME 0.289 beside `cand-hits`, with green hurtboxes, red attack boxes and yellow pushboxes: `guile-reacoes.webp`, `dhalsim-reacoes.webp`, `chunli-reacoes.webp` (standing light, standing heavy, crouching heavy and air hit with recovery) plus `*-reacoes.json` telemetry. Reaction frames after contact (SVC / Ensaio plus the contact frame): standing light `17 / 16+1`, standing and crouching heavy `29 / 28+1`. Pushback: standing light `29 / 32 px`, standing heavy `63 / 66 px`, crouching heavy `60..63 / 65 px`. The air reaction is shorter in KOF 2003 (Guile `50f / 43+1f`, `122 / 100 px`; Dhalsim `46f / 41+1f`; Chun-Li `51f / 43+1f`). Key frames were checked by eye. The owner approved the reactions on 2026-12-06 after the clips and the Rehearsal candidate.
- **Code review (two axes).** Fixed: a stale compiler comment, a bare `0x0E` (now `BOX_KIND_HURT_REEL`), and two end-control assertions now require exactly `END_RESTART`. Known limits, left for ticket 10's final re-verification: replays drive 9 of the 26 installed reaction states (the back, super-heavy, stagger and crouch-by-air variants are verified by the compiler tests only); pushback is checked as a floor (10/20/25 px) and hitstun length on the compiled script rather than at runtime.
- **Stage counts.** `T = 31` net new passing pytest cases (`922` → `953`) and `39` net new native replay scenarios (`675` → `714`). `E = 4` iterations after the first green (`hit-hop-air` input timing; KO stun-gauge pauses; team-wipe script and hit-voice expectations; code-review fixes). `R = 0` owner rejections. `I = 0` pending inferences.

_PT-BR:_

- _**Candidato e determinismo.** Montado `private/work/basic-combat-hits/cand-hits`; duas montagens independentes deram **20/20 hashes de ROM idênticos** (`271-pd.bin` `a1e60301...`, `route-f.bin` `4c0263f9...`), com as ROMs de som originais._
- _**Teste vermelho primeiro.** No candidato anterior (`cand-aerial`) os novos cenários de reação falharam `42/42` (todo golpe voltava à Postura Parada). No `cand-hits` os 42 passam: 7 bases × os dois lados × Guile, Dhalsim e Chun-Li._
- _**Instalação.** `hit_reactions.py` instala as reações de chão (`$0E0`..`$0F5`) e do ar (`$122`..`$125`: lançamento → salto mortal → pouso sem caixas) a partir das animações do SVC. O atordoamento segue os valores unânimes do KOF 2003 (11q, 19q, 23q, 33q) e as linhas de defesa usam o padrão uniforme do KOF 2003. As reações saem por `$04055E` com hitstop e travas limpos. O `hit-hop-air` chega ao `$123` com toque de 1 quadro para cima, A no primeiro quadro no ar e C agachado no quadro do toque. A derrubada `$0FE` fica guardada para o ticket 08._
- _**Golpe fatal.** `ko-p1`/`ko-p2` seguem `$0DA` → `$0DC` → `$03F` → controle para todos. Os scripts de KO usam dez golpes C em pé com pausas para a barra de tontura, e há um script de eliminação dos três lutadores. Achado para o ticket 08: após cerca de 7 golpes seguidos a barra enche e os importados deixam de reagir._
- _**Áudio pela Rota F.** Nove vozes de apanhar (`sample_id` 14..22: `$3102` leve, `$3103` forte, `$3104` duro) declaradas em `trio_route_f.json`. `test_route_f_hits_runtime.py` `3/3`, `test_route_f_trio_runtime.py` `9/9` e `test_route_f_normals_runtime.py` `6/6`. A voz dura `$3104` está instalada, mas só toca em derrubadas (ticket 08)._
- _**Bateria e atalho.** `idle_native_replay` `6/6`, `idle_proof` `16/16`, `intro_proof` `3/3` (três PNGs inspecionados), `trio_fault_replay` **`714/714`** e `pytest` `953 aprovados, 26 pulados, 1 falha` (erro de Tk/Tcl no `test_crop_adjuster.py`, só quando roda depois dos outros testes de Tk; passa sozinho e o arquivo não foi tocado). Sem outro ticket com `rehearsal`, `Jogar-Ensaio.cmd` agora abre o `cand-hits` e o `-Smoke` sai com `0`._
- _**Prova do dono (`private/work/basic-combat-hits/clipes/`).** Clipes WebP lado a lado, SVC no MAME 0.289 e `cand-hits`, com caixas e telemetria JSON (em pé leve e forte, agachado forte e no ar, com recuperação). Quadros de reação após o contato (SVC / Ensaio mais o quadro do contato): leve `17 / 16+1`, forte `29 / 28+1`. A reação aérea do KOF 2003 é mais curta (Guile `50q / 43+1q`). O dono aprovou as reações em 06/12/2026 após os clipes e o candidato do Ensaio._
- _**Revisão de código.** Corrigidos: comentário velho do compilador, `0x0E` solto (agora `BOX_KIND_HURT_REEL`) e duas verificações de controle final mais rígidas. Limites conhecidos, para a reverificação final do ticket 10: os replays cobrem 9 dos 26 estados de reação instalados (variantes de costas, super forte, cambaleio e agachado-por-ar só passam pelos testes do compilador); o empurrão é conferido como piso e a duração do atordoamento no script compilado, não em execução._
- _**Contagens.** `T = 31` casos de `pytest` novos (`922` → `953`) e `39` cenários de replay nativo novos (`675` → `714`); `E = 4` iterações após o primeiro verde; `R = 0`; `I = 0`._

## Comments

### 2026-12-03 — Owner decision & KOF 2003 DOWN/hit-voice routing (from ticket 01)

- **Owner decision (2026-12-03):** During Rehearsal proof of ticket 01, the owner observed that stock KOF 2003 fighters do **not** emit a KO scream on `DOWN` (teammate still alive). MAME 0.289 + `$018B32`/`$018B7A`/`$019402`/`$0194E8` confirmed that on both normal hits and `DOWN`, `$0416AE` dispatches `$3005`/`$3006` → `$3103`/`$3104` (short hit/damage voice via `$018E6E`, whose stock table stops at ID `$24`), while the KO scream (`$3106`) only fires on a round-ending final K.O.
- **Responsibility assigned to ticket 07:** By owner direction, ticket 01 removed the KO scream from `$19E` and relocated the 16-row `$3100..$310F` universal voice table (`match_install.VOICE_TABLE_DEST = $0BA300`, `sound.universal_voices`), wiring `$3106`/`$310F` for final `K.O.`. **Ticket 07 owns extracting the trio's short SVC hit-reaction voices through Route F and declaring rows `2`/`3`/`4` (`$3102`–`$3104`) in `sound.universal_voices`**, which will cover both regular hit reactions and the short damage grunt heard on `DOWN`.

_PT-BR: **Decisão do dono (03/12/2026):** na prova do Ensaio do ticket 01, o dono notou que os lutadores originais do KOF 2003 não dão o grito de KO ao sofrer `DOWN` (com parceiro vivo), apenas no `K.O.` final. O ticket 01 removeu o som de `$19E` e já realocou a tabela universal de 16 vozes `$3100..$310F` em `match_install.py` (`$0BA300`, campo `sound.universal_voices`), ligando `$3106`/`$310F` para o `K.O.` final. Por decisão do dono, **o ticket 07 assume a responsabilidade de extrair as vozes/grunhidos curtos de apanhar do SVC na Rota F e preencher as linhas `2`/`3`/`4` (`$3102`–`$3104`) em `sound.universal_voices`**, cobrindo tanto as reações de golpe quanto o som curto de `DOWN`._

### 2026-12-06 — Aerial normals baseline from ticket 06

Start from `private/work/basic-combat-aerial/cand-aerial` (`271-pd.bin` SHA-256 `7f6cd6c67a11e697ef7729ae72a69581eda70c01f91ba47b0c9b8212eab7922d`, `route-f.bin` SHA-256 `fa3cb048ac58923665c8b2a80f18e92ccf6eac4d741cfbf8df51b1988fa76eeb`, 20/20 ROM hashes identical across two builds, `trio_fault_replay` `675/675 PASS`, `pytest` `922 passed`). All 12 ground normals (`$040..$04B`) and all 12 aerial normals (`$04C..$057`, 72 actions per fighter) are now verified and available as stimuli; `normal_attacks.slot_rows()` populates all 24 attack indices (`0..23`) and leaves the defence bytes zeroed for ticket 07 to populate when reactions are adapted. None of ticket 07's acceptance criteria is met yet.

_PT-BR: Parta de `private/work/basic-combat-aerial/cand-aerial` (20/20 hashes iguais, `trio_fault_replay` `675/675 PASS`, `pytest` `922 aprovados`). Todos os 12 normais de chão (`$040..$04B`) e os 12 normais aéreos (`$04C..$057`, 72 ações por lutador) estão verificados e disponíveis como estímulos; `normal_attacks.slot_rows()` preenche os 24 índices de ataque (`0..23`) e deixa os bytes de defesa zerados para o ticket 07 preencher ao adaptar as reações. Nenhum critério do ticket 07 foi cumprido ainda._
