---
title: "Aerial normals"
triage: ready-for-agent
status: closed
assignee: antigravity
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 06 Aerial normals

[Parent specification](../spec.md) · Delivery 3 of 5

## What to build

Guile, Dhalsim and Chun-Li attack in the air with A, B, C and D from every jump measured in ticket 04. Each aerial normal has its measured hitbox, hurtbox, active window and landing recovery. Its adapted damage follows the same comparison as ticket 05. The victim is a stock fighter.

_PT-BR: Guile, Dhalsim e Chun-Li atacam no ar com A, B, C e D a partir de cada pulo medido no ticket 04. Cada normal aéreo tem hitbox, hurtbox, janela ativa e recuperação na aterrissagem medidas, e dano adaptado comparado como no ticket 05. A vítima é um lutador original._

## Blocked by

- [05 Standing and crouching normals with adapted damage](05-standing-and-crouching-normals-with-adapted-damage.md)

## Acceptance criteria

- [x] Red first: new native replay scenarios cover each aerial normal from the jumps of ticket 04, for each fighter on both sides.
- [x] Each aerial normal uses `VERIFIED` animations, measured hit data and boxes, and the measured landing behaviour.
- [x] The damage table of ticket 05 is extended with the aerial normals, with the same raw values, conditions and explanations.
- [x] Aerial attack sounds and voices play through Route F, verified one attack at a time.
- [x] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [x] Owner proof: side-by-side clips with hitbox and hurtbox overlays and the extended damage table. Clips are kept under `private/`.
- [x] Stage counts (T/E/R/I) are recorded in the Resolution.
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Teste vermelho primeiro: novos cenários de replay para cada normal aéreo a partir dos pulos do ticket 04, para cada lutador nos dois lados._
- _[x] Cada normal aéreo usa animações `VERIFIED`, dados de golpe e caixas medidos e a aterrissagem medida._
- _[x] A tabela de dano do ticket 05 ganha os normais aéreos, com os mesmos valores, condições e explicações._
- _[x] Sons e vozes dos golpes aéreos pela Rota F, verificados um por vez._
- _[x] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[x] Prova do dono: clipes lado a lado com caixas sobrepostas e a tabela de dano estendida. Clipes em `private/`._
- _[x] Contagens T/E/R/I na resolução._
- _[x] Nada dos jogos versionado fora de `private/`._

## Resolution / Resolução

- **Candidate & determinism.** Built `private/work/basic-combat-aerial/cand-aerial` (preserving the saved Color Edit C/D palettes `7c8941e6...` and the Guile/Chun-Li MUGEN runs). Two independent builds produced **20/20 identical ROM hashes** (recorded in `private/work/basic-combat-aerial/cand-aerial-rom-hashes.json`):
  - `271-pd.bin` SHA-256: `7f6cd6c67a11e697ef7729ae72a69581eda70c01f91ba47b0c9b8212eab7922d`
  - `route-f.bin` SHA-256: `fa3cb048ac58923665c8b2a80f18e92ccf6eac4d741cfbf8df51b1988fa76eeb`
  - Stock sound ROMs untouched (`271-v1c.v1` `d62cfd0b...`, `271-v2c.v2` `e10f0698...`, `271-m1c.m1` `13e6ed39...`) and `$016CC2` table untouched (`5c2278f9...`).
- **Red first.** Before installing `$04C..$057`, unit tests failed (`8` failures) and the new native replay scenarios failed `18/18` on the previous candidate (`private/work/basic-combat-aerial/red/replay-il8shvsw`: never entered `$04C..$053`), while `hop-b-repress-direction` stayed `3/3 PASS`.
- **Measured engine & SVC installation.**
  - All 12 aerial normal states `$04C..$057` (`A/B/C/D × Neutral/Forward/Backward`) are promoted to `VERIFIED` in `kof_compiler.py` (`AERIAL_NORMAL_LAYOUT`, `H_CROUCH_JUMP_NOR = $025BDC`), referencing SVC tables `$0AF2D0`/`$0AF2E0`/`$0AF2F0` via `$02A4FE` (24 SVC animations `$52..$57`, `$5B..$60`, `$64..$69`, `$6D..$72`; zero `$FB` displacement opcodes and zero `v_flip` poses across all 72 animations).
  - All 72 KOF actions per fighter (`6` per state: `jump_rise`/`jump_fall`, `hop_rise`/`hop_fall`, `hhop`, `sjump`) carry their jump variant's `CMD_JUMP_ARC`/`CMD_JUMP_ARC_X` on step 0 (`jump_motion.fighter_jump_kinematics` + `arc_command`), matching stock KOF 2003 (`$025C7A` skips step-0 motion while already airborne and executes it on prejump instant-air entry when `+$DF` bit 3 is set). Touchdown cancels cleanly via `$025C9A` into `$017/$006` (3 stock landing frames + stock landing sound).
  - Short-hop aerial normals (`$168..$17F`) emit `BOX_KIND_HURT_HOP = $07` on `first`/`startup`/`active` (measured across all 36 stock fighters: 96.9% / 96.5% / 94.8% `$07`) and revert to `BOX_KIND_HURT_AIR = $05` on recovery (96.9% stock).
  - `normal_attacks.slot_rows()` now populates all 24 normal attack indices (`0..23`: 12 ground + 12 aerial), with adapted KOF damage and stock hit properties.
- **Early & late jump-button timing.** Verified and compared against both SVC MAME 0.289 (`svc-{guile,dhalsim,chunli}-early-late`) and stock Ash in KOF 2003 (`private/work/basic-combat-aerial/early-late-comparison.md`), and encoded as 36 permanent native replay scenarios (`air-early-n-b`, `air-early-f-c`, `air-early-hop-f-a`, `air-late-n-b`, `air-late-f-c`, `air-late-hop-b-a`, both sides):
  - Prejump instant-air launches via step-0 `CMD_JUMP_ARC`/`CMD_JUMP_ARC_X`, completes all steps, holds the final pose until touchdown (matching SVC `0xFE`), and ignores a second airborne button press (matching stock Ash).
  - Early-rise short hops follow stock KOF 2003's pure parabola without apex reset; late-fall presses select the `$025D36` fall actions (`$07C`/`$087`/`$16D`) and cancel cleanly on touchdown into `$017/$006` (3f).
- **Route F audio (one attack at a time).** `test_route_f_normals_runtime.py` passed `6/6` (36 ground + 36 aerial normals, each replayed individually against a `silent-roms` twin): exact YM2610 clock parity, Route F light/heavy voices on every attack, plus Dhalsim's Route F `stretch` SFX (`sample_id=13`, SVC cue `2636`) on all `$04C..$057`.
- **Handoff regression battery & Rehearsal shortcut.**
  - `idle_native_replay`: `6/6 PASS`. `idle_proof`: `16/16 PASS`. `intro_proof --order-frame 4280`: `3/3 PASS` with all three PNG sheets (`match-hud-plates.png`, `order-select-leader.png`, `round-intro-poses.png`) visually inspected.
  - `test_route_f_trio_runtime.py`: `9/9 PASS`. `test_route_f_normals_runtime.py`: `6/6 PASS`.
  - `trio_fault_replay` (`--guile-mugen-run --chunli-mugen-run`, `replay-final.log`): **`675/675 PASS`** (including all `288` `air-{kind}-{dir}-{btn}`, `72` `air-hit-{dir}-{btn}`, `36` `air-{early,late}-*`, `48` updated `up-bc`/`up-cd`/`*-repress-{a,b,c,d}` regressions, and `6` unchanged `hop-b-repress-direction` arcs).
  - Full unit test suite (`python -m pytest tools/kof2003 tools/roadmap`): **`922 passed, 41 skipped, 0 failed`**.
  - Rehearsal shortcut `Jogar-Ensaio.cmd` repointed to `private/work/basic-combat-aerial/Jogar-Ensaio-Aereos.ps1` (`cand-aerial`) after confirming zero parallel-work conflicts (`--agora`), and smoke-tested (`cmd /c Jogar-Ensaio.cmd -Smoke`, exit `0`).
- **Owner proof (under `private/work/basic-combat-aerial/`).**
  - Side-by-side WebP clips with green hurtboxes, red attack boxes and yellow pushboxes: `clipes/guile-aereos.webp` (344f), `clipes/dhalsim-aereos.webp` (552f), `clipes/chunli-aereos.webp` (336f) + JSON telemetry confirming `36/36` exact `active_from` frame matches with SVC MAME 0.289 (spot-checked visually).
  - Extended 72-row damage table (36 ground + 36 aerial, raw SVC/KOF values, conditions, explanations): `damage-table-extended.md` and `damage-table-extended.txt`.
  - Early vs late jump-button comparison report: `early-late-comparison.md`.
- **Stage counts.** `T = 9` new pytest test cases (`4` in `test_normal_attacks.py`, `2` in `test_trio_fault_replay.py`, `3` parametrized runtime cases in `test_route_f_normals_runtime.py`, plus `4` extended unit tests) and `396` new native replay runs (`+48` updated regressions). `E = 3` iterations after first green (Dhalsim `air-hit-f-b-p2` spacing across `$1E`/`$1F`; code-review refactor + early/late timing scenarios & SVC/Ash comparison; `aerial_clips.py` 5-slot box probe + header fix). `R = 0` owner rejections. `I = 0` pending inferences.

_PT-BR:_

- _**Candidato e determinismo.** Montado `private/work/basic-combat-aerial/cand-aerial` (preservando as paletas salvas C/D do Color Edit e as corridas MUGEN de Guile e Chun-Li). Duas montagens deram **20/20 hashes de ROM idênticos** (`271-pd.bin` `7f6cd6c6...`, `route-f.bin` `fa3cb048...`), com as três ROMs de som e a tabela `$016CC2` 100% originais._
- _**Teste vermelho primeiro.** Antes da instalação de `$04C..$057`, 8 testes unitários falharam e o replay nativo falhou em `18/18` cenários novos sobre o candidato anterior (`private/work/basic-combat-aerial/red/replay-il8shvsw`), mantendo `hop-b-repress-direction` verde (`3/3`)._
- _**Instalação medida.** Os 12 estados `$04C..$057` (`A/B/C/D × Neutro/Frente/Trás`, 72 ações por lutador e 24 animações `VERIFIED` do SVC via `$0AF2D0`/`$0AF2E0`/`$0AF2F0` e `$02A4FE`) usam o handler autêntico `H_CROUCH_JUMP_NOR` (`$025BDC`), comandos `CMD_JUMP_ARC`/`CMD_JUMP_ARC_X` no passo 0, hurtbox `$07` nos hops curtos (`$168..$17F`, voltando a `$05` na recuperação), pouso `$017/$006` de 3 quadros e todos os 24 índices de ataque (`0..23`) preenchidos em `rows.bin`._
- _**Acionamento precoce e tardio.** Medido e comparado com o SVC no MAME 0.289 e com o Ash original do KOF 2003 (`early-late-comparison.md`), e fixado em 36 cenários permanentes (`air-early-*` e `air-late-*` nos dois lados): o acionamento no preparo do pulo lança o arco pelo passo 0 e segura a última pose até o pouso (igual ao `0xFE` do SVC), o hop precoce segue a parábola pura do KOF original e o acionamento tardio entra nas ações de queda (`$025D36`) e corta limpo no pouso `$017/$006`._
- _**Rota F e bateria.** `test_route_f_normals_runtime.py` `6/6` (todos os 12 normais aéreos por lutador verificados um por vez, com paridade exata de clock no YM2610 e efeito `stretch` `sample_id=13` do Dhalsim em `$04C..$057`), `test_route_f_trio_runtime.py` `9/9`, `idle_native_replay` `6/6`, `idle_proof` `16/16`, `intro_proof` `3/3` (três PNGs inspecionados), `trio_fault_replay` **`675/675 PASS`** e suíte `pytest` **`922 aprovados, 41 pulados, 0 falhas`**. `Jogar-Ensaio.cmd` reapontado para `cand-aerial` com `-Smoke` verde._
- _**Prova do dono (`private/work/basic-combat-aerial/`).** Clipes WebP lado a lado com caixas (`clipes/{guile,dhalsim,chunli}-aereos.webp`, `36/36` inícios ativos idênticos ao SVC), tabela estendida de 72 golpes (`damage-table-extended.md` / `.txt`) e comparativo precoce/tardio (`early-late-comparison.md`)._
- _**Contagens.** `T = 9` novos casos de `pytest` (`+4` testes estendidos) e `396` novos replays nativos (`+48` regressões atualizadas); `E = 3` iterações após o primeiro verde; `R = 0` reprovações; `I = 0` inferências pendentes._

## Comments

### 2026-12-05 — Air movement baseline from ticket 04

Start from `private/work/basic-combat-air/cand-air-no-rejump`. The [jump proof](04-air-movement-with-collision-boxes.md#resolution--resolução) covers all four jump variants in three directions, on both sides. Stock Ash's `B+C` and `C+D` inputs during an ordinary jump select aerial normals. The temporary input guard now keeps the jump intact when the requested attack is pending, and preserves the four airborne flags at `+$D7` bits 3–6 (jump, hop, hyper hop, hyper jump). When those states are installed, update the `up-bc` and `up-cd` regressions on both sides to require the measured attack and the resulting landing, and keep grounded Multi-Shift coverage in `idle_proof`. Update the `*-b-repress-{a,b,c,d}` regressions the same way: they re-press up+back with an attack during a hop, hyper hop or hyper jump and currently require the unchanged arc. The `hop-b-repress-direction` cases keep requiring the unchanged arc.

_PT-BR: Parta de `private/work/basic-combat-air/cand-air-no-rejump`. A [prova de pulo](04-air-movement-with-collision-boxes.md#resolution--resolução) cobre as quatro variantes, três direções e os dois lados. Com Ash original, `B+C` e `C+D` durante o pulo normal acionam normais aéreos. Enquanto esses estados estiverem pendentes, a guarda mantém o arco e preserva os quatro indicadores aéreos, bits 3–6 de `+$D7` (pulo, hop, super hop e super pulo). Ao instalar os estados, atualize os replays `up-bc` e `up-cd` nos dois lados para exigir o ataque e o pouso medidos. O `idle_proof` confere a troca no chão. Atualize da mesma forma os replays `*-b-repress-{a,b,c,d}`, que repetem cima+trás com um botão durante hop, super hop ou super pulo e hoje exigem o arco intacto. Os casos `hop-b-repress-direction` continuam exigindo o arco intacto._
