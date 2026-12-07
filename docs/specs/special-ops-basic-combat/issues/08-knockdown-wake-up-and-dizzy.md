---
title: "Knockdown, wake-up and dizzy"
triage: ready-for-agent
status: open
assignee: antigravity
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 08 Knockdown, wake-up and dizzy

[Parent specification](../spec.md) · Delivery 4 of 5

## What to build

Guile, Dhalsim and Chun-Li are knocked down by sweeps and air hits, lie on the ground for the measured time and wake up. They can also be dizzied and recover. Each step leads to its intended next state, so the fight continues. The stimuli are the verified normals and stock fighters' attacks. KOF 2003 rules govern when a knockdown or dizzy happens. SVC supplies the animations and their timing where the Shared Repertoire overlaps.

_PT-BR: Guile, Dhalsim e Chun-Li caem com rasteiras e golpes no ar, ficam no chão pelo tempo medido e levantam. Também ficam tontos e se recuperam. Cada passo leva ao estado seguinte esperado e a luta continua. Os estímulos são os normais verificados e os golpes dos lutadores originais. As regras do KOF 2003 decidem quando há queda ou tontura; o SVC fornece as animações e os tempos no Repertório Comum._

## Blocked by

- [07 Standing, crouching and air hit reactions](07-standing-crouching-and-air-hit-reactions.md)

## Acceptance criteria

- [x] Red first: new native replay scenarios cover a knockdown with wake-up and a dizzy with recovery, for each fighter on both sides.
- [x] Knockdown, ground time, wake-up and dizzy use `VERIFIED` animations and measured timing. Each ends in the same next state as stock KOF 2003.
- [x] A lethal knockdown hit still leads to the KO path of tickets 01 and 02.
- [x] Knockdown, wake-up and dizzy sounds and voices play through Route F, verified one at a time.
- [x] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: side-by-side clips of each reaction and its recovery, plus play in Rehearsal. Clips are kept under `private/`.
- [x] Stage counts (T/E/R/I) are recorded in the Resolution.
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Teste vermelho primeiro: novos cenários de replay para queda com levantada e tontura com recuperação, para cada lutador nos dois lados._
- _[x] Queda, tempo no chão, levantada e tontura usam animações `VERIFIED` e tempos medidos, e cada uma termina no mesmo estado seguinte do KOF 2003 original._
- _[x] Um golpe fatal que derruba continua levando ao KO dos tickets 01 e 02._
- _[x] Sons e vozes de queda, levantada e tontura pela Rota F, verificados um por vez._
- _[x] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: clipes lado a lado de cada reação e da recuperação, e jogar no Ensaio. Clipes em `private/`._
- _[x] Contagens T/E/R/I na resolução._
- _[x] Nada dos jogos versionado fora de `private/`._

## Resolution

- **Candidate and determinism.** Built `private/work/basic-combat-kd/cand-kd` (plus unvoiced `cand-kd/control`). Two independent builds gave **20/20 identical ROM hashes**:
  - `271-pd.bin` SHA-256: `c241e8f558d8d394bb7a4d5b0fcf06e316b8b8524e243e520c3a6fa848ffc706`
  - `route-f.bin` SHA-256: `83a6c430b32d8d712a92f09012241392aaf7fe3e3dd4ce72198a61ee79082846`
  - Stock sound ROMs and 68000 sound table at `$016CC2` match stock byte for byte (`271-v1c.v1` `d62cfd0b...`, `271-v2c.v2` `e10f0698...`, `271-m1c.m1` `13e6ed39...`).
- **Red first.** On the previous candidate (`cand-hits`), all 30 new non-KO knockdown/safe-fall/dizzy scenarios failed (`28 FAIL` + `2 ERROR` where the 9th standing D KO'd Dhalsim/Chun-Li without `$0D8`), while `ko-sweep-p1`/`ko-sweep-p2` passed `6/6`. On `cand-kd`, all **`36/36`** pass: `kd-sweep`, `kd-air`, `kd-hard`, `kd-safe-fall`, `dizzy` and `ko-sweep` × both sides × Guile, Dhalsim, Chun-Li.
- **Installation.** `kof_compiler.py` and `hit_reactions.py` promote and install all 32 knockdown states (`$0FA`–`$117`, `$120`–`$121`; SVC reaction table `$0AF4C0` `rx $1A`–`$37`, `$40`–`$41`), wake-up (`$0D6` face-down `$05A` = SVC `$049` 18f/18f/17f; `$0D7` face-up `$059` = SVC `$048` 25f/16f/28f), Safe Fall (`$0D5` `$03DB30` → `$056` = SVC `$045` 6f/28f/15f, installed per owner decision 2026-12-07), and dizzy (`$0D8` `$03DBAE` → `$0D9` `$03DBC6/$03FEB0` wake-up + `$058` = SVC `$047` 36f/55f/36f with stock `$C08B` → `$000`). Launch/sweep/bounce physics and ground settle timing (9f face-up `$148`, 13f face-down `$14D`) match stock KOF 2003 (36/36 unanimous) and SVC Chaos bit for bit. Every recovery exits cleanly to `$000` with hitstop/lock flags cleared.
- **Lethal knockdown hit.** `ko-sweep-p1`/`ko-sweep-p2` (`6/6 PASS`) chip HP to `2..5` with 9 standing-C swings and finish with crouching D (`min_ko_tick` verified on the sweep frame), following `$0DA` (56f) → `$0DC` → `$03F` (20f) → `$000` → control (f21). `ko-p1`/`ko-p2` also pass `6/6`.
- **Route F audio (one reaction at a time).** Two break-fall voices (`sample_id 23` Dhalsim `$E017`, `sample_id 24` Chun-Li `$E018`; Guile stays silent, matching SVC `$0B0416[19]` shared SFX) are declared in `trio_route_f.json` (now 24 samples). `test_route_f_hits_runtime.py` **`6/6 PASS`** (standing/crouching/air hit voices plus `kd-sweep` `$3103`, `kd-hard` Kyo `623+C` dual `$3104` hard-hit voices, silent wake-up `$0D7`, `kd-safe-fall` `$E017`/`$E018` and Guile silent `$0D5`, and `dizzy` heavy voices with stock `$C08B` during `$0D9`, all against `silent-roms` twins with exact YM2610 clock parity and centered WAV windows). `test_route_f_trio_runtime.py` **`9/9 PASS`** (against fresh `cand-kd/control`) and `test_route_f_normals_runtime.py` **`6/6 PASS`**.
- **Regression battery & Rehearsal shortcut.**
  - `idle_native_replay` `6/6`, `idle_proof` `16/16`, `intro_proof --order-frame 4280` `3/3` (all three PNG sheets `match-hud-plates.png`, `order-select-leader.png` and `round-intro-poses.png` inspected by eye).
  - `trio_fault_replay --guile-mugen-run --chunli-mugen-run`: **`750/750 PASS`** (714 from ticket 07 + 36 new scenarios).
  - `python -m pytest -q -p no:cacheprovider tools/kof2003 tools/roadmap`: `973 passed, 47 skipped, 2 failed, 1 error` (the 2 failures and 1 Tcl/Tk setup error are exclusively in untouched `test_crop_adjuster.py`; all 199 targeted tests across `import_slot`, `match` and `roadmap` pass after the final review fixes).
  - `--agora` confirmed `rehearsal` is held only by ticket 08, so `Jogar-Ensaio.cmd` now launches `private/work/basic-combat-kd/Jogar-Ensaio-Quedas.ps1` (`cand-kd`); `cmd /c Jogar-Ensaio.cmd -Smoke` exits `0`.
- **Owner proof (under `private/work/basic-combat-kd/clipes/` — awaiting owner review & Rehearsal play).** Side-by-side lossless WebP clips with green hurtboxes, red attack boxes, yellow pushboxes, JSON telemetry and 2×2 sample PNG sheets (inspected by eye): `guile-quedas.webp` (457f), `dhalsim-quedas.webp` (470f), `chunli-quedas.webp` (483f). Each shows sweep knockdown + ground + wake-up (SVC `ukemi-base` vs `kd-sweep`), Safe Fall `A+B` (SVC `ukemi-ab` vs `kd-safe-fall`), air knockdown + wake-up (SVC `evade-air-dp` vs `kd-air`), and dizzy `$0D8→$0D9→$000` (stock KOF 2003 Iori `$1F` vs `dizzy`).
- **Emergency Evasion candidate evaluation (`$134` vs `$45`).** Rolls (`$030`–`$033`) remain out of scope of Basic Combat (`spec.md`). Comparing both SVC animations for future reference: SVC `$134` (air flip: Guile 6st/23f, Dhalsim 9st/22f, Chun-Li 7st/21f) has uniform full-rotation somersaults close to KOF 2003 roll timing (~22–28f), whereas SVC `$045` (break-fall, installed here on `$0D5`: Guile 2st/6f inverted slide, Chun-Li 7st/15f hands-to-floor flip, Dhalsim 10st/28f Yoga fade) varies widely in duration and silhouette.
- **Code review (two axes).** Standards: zero hard violations; cleaned up `trio_safe_fall_voice` via `trio_word(..., optional=True)`, removed 3 unused constant aliases in `hit_reactions.py`, extracted `_check_idle_exit` in `trio_fault_replay.py`, and replaced raw byte literals in `pushbox_fixture.py` with `struct.pack`. Spec: added `min_ko_tick` enforcement in `assess_ko` for `ko-sweep`, tightened `assess_dizzy` to require `$059`/`$05A` before `$058`, extended `test_route_f_hits_runtime.py` to `KNOCKDOWN_RECOVERY` verifying `$0D7` silence and Guile's `$0D5` entry, and updated stale 14-state comments to 32 states. Known limits (for ticket 10's final verification): face-down knockdown/wake-up (`$0D6`/`$05A`, 13f ground time) is covered by compiler and SVC ROM tests (stock Kyo/Ash ground stimuli only reach face-up `$0D7`/`$059`), and wake-up/safe-fall exact frame durations are asserted in compiler tests and logged per replay.
- **Stage counts.** `T = 8` net new passing pytest cases (`4` in `test_knockdown_dizzy.py`, `3` parametrized runtime audio tests in `test_route_f_hits_runtime.py`, `1` in `test_trio_fault_replay.py`) and `36` net new native replay scenarios (`714` → `750`). `E = 4` iterations after first green (expanding `KNOCKDOWN_LAYOUT` 14 → 32 states; calibrating P1 safe-fall wait, Kyo `623+C`/Ash `236236+C`, and P2 run-in `st.D` dizzy; fixing same-frame `cut`/`play` audio window scan; two-axis code-review fixes). `R = 0` owner rejections (awaiting owner review). `I = 0` pending inferences.

_PT-BR:_

- _**Candidato e determinismo.** Montado `private/work/basic-combat-kd/cand-kd` (mais `cand-kd/control` sem voz); duas montagens independentes deram **20/20 hashes de ROM idênticos** (`271-pd.bin` `c241e8f5...`, `route-f.bin` `83a6c430...`), com as ROMs de som originais e a tabela em `$016CC2` intactas._
- _**Teste vermelho primeiro.** No `cand-hits` anterior, todos os 30 cenários novos de queda/`safe-fall`/tontura falharam (`28 FAIL` + `2 ERROR` por KO sem `$0D8`), enquanto os 6 `ko-sweep` já passavam. No `cand-kd`, todos os **`36/36`** passam nos dois lados para Guile, Dhalsim e Chun-Li._
- _**Instalação.** Instalados os 32 estados de queda (`$0FA`–`$117`, `$120`–`$121`), levantar (`$0D6`/`$05A` e `$0D7`/`$059`), Safe Fall (`$0D5`/`$056` com SVC `$045`, por decisão do dono em 07/12/2026) e tontura (`$0D8` → `$0D9` levantar + `$058` com som original `$C08B` → `$000`), com física e tempos de chão (9q de costas, 13q de bruços) idênticos ao KOF 2003 e SVC._
- _**Golpe fatal que derruba.** `ko-sweep-p1`/`ko-sweep-p2` (`6/6 PASS`) garantem vida positiva antes da rasteira (`2..5 HP`) e KO na própria rasteira (`min_ko_tick`), seguindo `$0DA` (56q) → `$0DC` → `$03F` (20q) → `$000` → controle (f21)._
- _**Áudio pela Rota F.** Duas vozes de `safe-fall` (`sample_id 23` Dhalsim `$E017`, `sample_id 24` Chun-Li `$E018`; Guile mudo como no SVC) em `trio_route_f.json` (24 amostras). `test_route_f_hits_runtime.py` **`6/6`**, `test_route_f_trio_runtime.py` **`9/9`** e `test_route_f_normals_runtime.py` **`6/6`**, cobrindo `$3103` (rasteira), `$3104` (golpe duro `623+C`), `$0D7` silencioso, `$0D5` e tontura `$0D9` com `$C08B`, com paridade exata de clock no YM2610._
- _**Bateria e atalho.** `idle_native_replay` `6/6`, `idle_proof` `16/16`, `intro_proof --order-frame 4280` `3/3` (três PNGs inspecionados), `trio_fault_replay` **`750/750 PASS`** e `pytest` `973 aprovados, 47 pulados, 2 falhas, 1 erro` (as falhas/erro são apenas em `test_crop_adjuster.py`, intocado por este ticket). `Jogar-Ensaio.cmd` foi reapontado para `cand-kd` (`Jogar-Ensaio-Quedas.ps1`) e `-Smoke` sai com `0`._
- _**Prova do dono (`private/work/basic-combat-kd/clipes/` — aguardando revisão do dono e teste no Ensaio).** Clipes WebP lado a lado (`guile-quedas.webp`, `dhalsim-quedas.webp`, `chunli-quedas.webp`), telemetria JSON e folhas de amostra PNG (inspecionadas) cobrindo rasteira+levantar, Safe Fall (`A+B`), queda aérea+levantar (SVC MAME 0.289 vs Ensaio) e tontura `$0D8→$0D9→$000` (Iori original do KOF 2003 vs Ensaio)._
- _**Avaliação de Esquiva de Emergência (`$134` vs `$45`).** Rolamentos (`$030`–`$033`) seguem fora do escopo do Combate Básico (`spec.md`). O SVC `$134` (salto mortal aéreo, 21–23q nos três) aproxima-se melhor da duração e silhueta dos rolamentos do KOF 2003 (~22–28q), enquanto o SVC `$045` (instalado em `$0D5`, 6q/28q/15q) varia muito entre os três._
- _**Revisão de código (dois eixos).** Standards: zero violações duras; limpezas em `prepare_route_f.py`, `hit_reactions.py`, `trio_fault_replay.py` e `pushbox_fixture.py`. Spec: `min_ko_tick` no `ko-sweep`, validação de levantar antes de `$058` em `assess_dizzy`, janela de áudio cobrindo `$0D7` e `$0D5` do Guile, e comentários atualizados para 32 estados. Limites conhecidos (para o ticket 10): queda/levantar de bruços (`$0D6`/`$05A`, 13q no chão) coberta por testes de compilação/ROM._
- _**Contagens.** `T = 8` novos casos de `pytest` e `36` novos cenários de replay nativo (`714` → `750`); `E = 4` iterações após o primeiro verde; `R = 0` (aguardando revisão do dono); `I = 0`._

## Comments

### 2026-12-05 — SVC fall-recovery measurement from ticket 04

After a sweep in SVC MAME 0.289, the three donors used `$45` at A+B on touchdown, via `$02DE18`. The animation occupied 7 frames on Guile, 16 on Chun-Li and 29 on Dhalsim. The corresponding no-input control continued through knockdown and wake-up. These captures are in `private/work/basic-combat-air/runs/svc-*-ukemi-*`. See [ticket 04](04-air-movement-with-collision-boxes.md#resolution--resolução) for the distinction between this recovery and KOF 2003 Emergency Evasion.

_PT-BR: Após uma rasteira no SVC em MAME 0.289, os três doadores entraram em `$45` com A+B no pouso, via `$02DE18`. A animação durou 7 quadros no Guile, 16 na Chun-Li e 29 no Dhalsim. O controle sem A+B seguiu para queda e levantar. As capturas ficam em `private/work/basic-combat-air/runs/svc-*-ukemi-*`. O [ticket 04](04-air-movement-with-collision-boxes.md#resolution--resolução) registra a relação entre essa recuperação e a esquiva livre do KOF 2003._

### 2026-12-06 — Hit-reaction baseline and findings from ticket 07

Start from `private/work/basic-combat-hits/cand-hits` (`271-pd.bin` SHA-256 `a1e603014d60cb89...`, `route-f.bin` SHA-256 `4c0263f9e327239a...`). Standing, crouching and air flinches are installed with KOF 2003's unanimous hitstun (11f light and air-normal, 19f heavy, 23f super-heavy, 33f stagger) and the uniform KOF 2003 defence rows. Three findings belong to this ticket:

- **`$0FE` knockdown stays guarded.** Per the owner decision, ticket 07 does not install the knockdown state `$0FE`. Hits that knock down still need the measured fall, wake-up and the hard-hit voice (`$3104`, Route F "hard" slot) from this ticket.
- **Stun gauge / dizzy.** In the KO replay, about 7 rapid standing-C hits fill the stun gauge (`+$DC` bit `0x200000`, member flag `0x40`). After that the imported fighters stop reacting and fall back to `$000`. Ticket 07's KO scripts pause after the 3rd, 6th and 8th swing (100f) so the gauge drains. The dizzy state itself is this ticket's work.
- **Emergency Evasion candidate.** SVC air-flip animation `$134` (used by `$122..$125`) is a possible candidate for an adapted KOF 2003 Emergency Evasion (roll) animation. Evaluate it together with the SVC `$45` recovery recorded above.

_PT-BR: Parta de `private/work/basic-combat-hits/cand-hits` (`271-pd.bin` `a1e603014d60cb89...`, `route-f.bin` `4c0263f9e327239a...`). As reações em pé, agachado e no ar estão instaladas com o atordoamento unânime do KOF 2003 (11q leve e aéreo normal, 19q forte, 23q super forte, 33q cambaleio) e as linhas de defesa padrão do KOF 2003. Três achados são deste ticket:_

- _**`$0FE` (derrubada) continua guardado.** Por decisão do dono, o ticket 07 não instala o estado `$0FE`. Os golpes que derrubam ainda precisam da queda, do levantar e da voz de golpe duro (`$3104`, slot "hard" da Rota F) medidos aqui._
- _**Barra de tontura.** No replay de KO, cerca de 7 golpes C seguidos enchem a barra (`+$DC` bit `0x200000`, indicador `0x40`). Depois disso os lutadores importados deixam de reagir e voltam a `$000`. Os scripts de KO do ticket 07 fazem pausa de 100q após o 3º, 6º e 8º golpe para a barra esvaziar. O estado tonto em si é trabalho deste ticket._
- _**Candidata à Esquiva de Emergência.** A animação de salto mortal do SVC `$134` (usada em `$122..$125`) é candidata a uma Esquiva de Emergência (rolamento) adaptada do KOF 2003. Avaliar junto com a recuperação `$45` do SVC registrada acima._
