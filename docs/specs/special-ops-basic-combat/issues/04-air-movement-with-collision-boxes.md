---
title: "Air movement with collision boxes"
triage: ready-for-agent
status: closed
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 04 Air movement with collision boxes

[Parent specification](../spec.md) · Delivery 2 of 5

## What to build

Guile, Dhalsim and Chun-Li jump with their real trajectories and collision boxes. That covers the neutral, forward and back jumps and landing, plus KOF 2003's hop, hyper jump and hyper hop. The jumps follow SVC's arcs. The KOF-only variants are proven against stock KOF 2003. Today `up` is only an observation (`OBS`) in the fault replay.

_PT-BR: Guile, Dhalsim e Chun-Li pulam com as trajetórias e caixas de colisão reais: pulo neutro, para frente e para trás, aterrissagem, e os pulos curto, hiper e hiper curto do KOF 2003. Os pulos seguem os arcos do SVC; as variantes exclusivas do KOF são validadas contra o KOF 2003 original. Hoje o `up` é só uma observação (`OBS`) no replay de falhas._

## Blocked by

- [03 Ground movement with pushboxes and hurtboxes](03-ground-movement-with-pushboxes-and-hurtboxes.md)

## Acceptance criteria

- [x] Red first: the `up` scenario changes from `OBS` to the measured trajectory, and new scenarios cover forward and back jumps and the KOF hop variants, for each fighter on both sides.
- [x] Each jump state has `VERIFIED` animations and a takeoff, arc and landing measured against SVC, or against stock KOF 2003 for the KOF-only variants. No physics is written in the guard layer or in a Fighter Declaration.
- [x] Pushboxes and hurtboxes in the air and on landing match the measured source. Jumping over and into the opponent behaves as in the source.
- [x] Jump and landing sounds or voices play through Route F, verified one at a time. If a motion has none, the ticket records that.
- [x] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [x] Owner proof: side-by-side clips, one per fighter, showing the trajectory and boxes of each jump, with telemetry-confirmed phases, kept under `private/`.
- [x] Stage counts (T/E/R/I) are recorded in the Resolution.
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Teste vermelho primeiro: o `up` troca `OBS` pela trajetória medida, e novos cenários cobrem pulo para frente, para trás e as variantes do KOF, para cada lutador nos dois lados._
- _[x] Cada estado de pulo tem animações `VERIFIED` e decolagem, arco e aterrissagem medidos no SVC, ou no KOF 2003 original para as variantes exclusivas. Nenhuma física é escrita na guarda nem na Declaração do Lutador._
- _[x] Caixas no ar e na aterrissagem batem com a fonte medida; pular sobre o adversário e contra ele funciona como na fonte._
- _[x] Sons e vozes de pulo e aterrissagem pela Rota F, verificados um por vez; se não houver, o ticket registra._
- _[x] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[x] Prova do dono: clipes lado a lado, um por lutador, com trajetória e caixas de cada pulo, fases confirmadas por telemetria, em `private/`._
- _[x] Contagens T/E/R/I na resolução._
- _[x] Nada dos jogos versionado fora de `private/`._

## Resolution / Resolução

**Candidate.** `private/work/basic-combat-air/cand-air-kim`. `Jogar-Ensaio.cmd -Smoke` launched it with 100% native execution and zero uncovered entries.

- **Regression evidence.** Two builds match on all 20 ROM hashes (`271-pd.bin` SHA-256 `23b2ed99a38900bcba1b1ff92d8c988c35197c8ab6a0afd6e56bbaeb56369ff2`). The three sound ROMs and the `$016CC2` table are stock. Native replay 153/153, Standing Idle 6/6 and 16/16, intro 3/3 with all three sheets inspected, Route F 9/9, and the full suite 819 passed and 35 skipped. The private `sons-kim` run verified 24 jump inputs one at a time, with an effect queued on takeoff and touchdown and both reaching the YM2610.
- **Boxes and clips.** The final candidate matches SVC hurt and push boxes in 366/366 airborne comparisons (99 Guile, 165 Dhalsim, 102 Chun-Li) and 27/27 aligned landing samples. The three stock-timed landing samples align to the first three SVC samples on Guile and the last three on Dhalsim and Chun-Li. Jump-over and jump-into use stock KOF Ash's contact behavior as the reference, including the side change and grounded push. The three side-by-side WebPs and frame indices are in `private/work/basic-combat-air/clipes/`.
- **Stage counts.** `T = 47` new pytest cases recorded in the handoff plus 12 live switch regressions on both sides. `E ≥ 7` documented iterations after the initial green for sound resolution, sprite flips, active boxes, Route F controls, the airborne flag, Chun-Li's stock arc and legacy compatibility. `R = 0` owner rejections of a delivered candidate. `I = 0` outstanding inferences in the installed jump motion and boxes.

- **Motion.** The compiler installs the verified SVC jump animations and reproduces the donor trajectories with KOF 2003 step commands. The largest vertical error allowed by the replay is 1/16 px. Preparation and landing use the stock KOF timing. Hyper jump and hyper hop use 1.5× horizontal speed. Short hops compress the corresponding directional poses. Guile and Dhalsim use 3/4 of their jump launch speed with its gravity. Chun-Li's hop and hyper hop take their vertical launch and gravity from stock Kim (`$12`), read from the supplied KOF 2003 program. His hop follows the stock 3/4 rule. It peaks at 50.34 px with 25 frames at or above 1 px, the median duration in the 35 readable forward hops of the 36 stock slots examined. Their ranges were 21–29 frames and 34–79 px, with 31 of 35 peaks at or below 52 px. Chun-Li's previous hop peaked at 55.45 px and spent 24 frames at or above 1 px. In stock, 13 forward hops use poses exclusive to the neutral sequence and 11 use poses exclusive to the directional sequence. Nine share the same sequence in the two source jumps, and three have other or ambiguous matches. Both styles also occur in backward hops. The owner kept the directional poses.
- **Visual proof.** The Chun-Li light tables `svc-chunli-pulo-f.png` and `svc-chunli-pulo-b.png` in `private/work/basic-combat-air/clipes/` use the complete SVC poses selected by the MAME telemetry. Forward is `$07`–`$0A` (frames 2981–3022) and backward is `$0B`–`$0E` (3061–3102). The rotation reverses with direction. The adjacent `mesa-*` sheets show the runtime poses from SVC and the Ensaio side by side, with some sprites clipped by their original cameras.
- **Airborne switch input.** On stock KOF 2003, Ash treats the two switch chords during the jump as aerial attacks. Until the [aerial normals stage](06-aerial-normals.md), the import guard declines these states and preserves the airborne flag at `+$D7` bit 3. Before the fix, clearing it returned the fighter to Standing Idle and left the current height frozen. `up-bc`, `up-cd` and their P2 counterparts now check the entire jump and landing after each chord. The provisional template compiler keeps its prior mappings. The template-free round compiler owns the measured jump installation.
- **Route F.** In `cand-air5` the Dhalsim mirror intro drives the same stock YM writes in the same frames in a separate `--unvoiced` build. The first difference in sub-frame clock was +46 cycles at frame 4644, and later differences vary. When the same program is replayed with and without `route-f.bin`, every YM write matches at its exact clock and PCM matches byte for byte outside the voice window. The two controls now test their respective contracts, retaining exact comparison of frame, port, register and value against `--unvoiced`. The jump scripts request the original KOF takeoff and landing effects through the YM2610. The mapped SVC jump scripts have no fighter-specific sound or voice.
- **Somersault study.** Dhalsim's directional jump uses the common SVC jump slots, with its own pose sequence. The SVC manual lists Front Ground Step, Guard Cancel Front Step and Break Fall. In MAME, `A+B` at touchdown after a sweep sent all three donors to the shared recovery handler `$02DE18` and animation `$45`, lasting 7 frames for Guile, 16 for Chun-Li and 29 for Dhalsim. This establishes a donor animation family for tech recovery. A neutral KOF Emergency Evasion that uses those poses would be an adaptation whose timing and vulnerability need a separate design and proof. [SVC system manual](https://game.snk-corp.co.jp/official/svc/english/system/system_top.html) · [KOF 2003 system manual](https://game.snk-corp.co.jp/official/kof2003/english/system/index.html)

**Candidato.** `Jogar-Ensaio.cmd` abre `private/work/basic-combat-air/cand-air-kim`. O `-Smoke` registrou 100% de execução nativa e zero entradas descobertas.

- **Bateria.** As duas montagens deram 20 hashes iguais, com os três arquivos de som e a tabela `$016CC2` originais. Replay nativo 153/153, Postura Parada 6/6 e 16/16, intro 3/3 com as três folhas inspecionadas e Rota F 9/9. A suíte completa teve 819 testes aprovados e 35 pulados. A prova privada `sons-kim` testou 24 entradas de pulo individualmente e confirmou que os efeitos de decolagem e pouso entram na fila nos quadros correspondentes e chegam ao YM2610.
- **Caixas e clipes.** As caixas de empurrão e vulnerabilidade coincidem com o SVC em 366/366 quadros no ar (99 Guile, 165 Dhalsim, 102 Chun-Li) e em 27/27 amostras alinhadas de pouso. Os três quadros de pouso do KOF alinham com os três primeiros do SVC no Guile e os três últimos no Dhalsim e na Chun-Li. Pular por cima e cair contra o oponente seguem o comportamento de contato medido no KOF com Ash, incluindo a virada e o empurrão no chão. Os três WebPs lado a lado e os índices dos quadros ficam em `private/work/basic-combat-air/clipes/`.
- **Contagens.** `T = 47` casos novos de pytest registrados na passagem de bastão, mais 12 replays de troca nos dois lados. `E ≥ 7` iterações documentadas após o primeiro verde. `R = 0` reprovações pelo dono de candidato entregue. `I = 0` inferências pendentes na física e nas caixas dos pulos instalados.

- **Movimento.** As animações verificadas e as trajetórias do SVC rodam com comandos do KOF 2003, com tolerância vertical de 1/16 px no replay. Preparação e pouso usam os tempos do KOF original. O super pulo e o super hop têm velocidade horizontal de 1,5×. Os hops comprimem as poses da direção correspondente. Guile e Dhalsim usam 3/4 da velocidade vertical inicial do pulo com a mesma gravidade. O hop e o super hop da Chun-Li leem a velocidade vertical e a gravidade do hop do Kim (`$12`) no KOF original, que segue a regra de 3/4. O pico é 50,34 px, com 25 quadros a pelo menos 1 px do chão. Essa é a mediana entre os 35 hops para frente legíveis dos 36 lutadores examinados. A faixa foi de 21–29 quadros e 34–79 px, com 31 dos 35 até 52 px. O hop anterior da Chun-Li chegava a 55,45 px e ficava 24 quadros a pelo menos 1 px do chão. Entre os originais, 13 hops para frente usam poses exclusivas do pulo neutro, 11 usam poses exclusivas do direcional, 9 compartilham a mesma sequência nos dois pulos e 3 têm outra sequência ou correspondência ambígua. Os dois estilos também existem para trás. O dono manteve as poses direcionais.
- **Mesa de luz.** `svc-chunli-pulo-f.png` e `svc-chunli-pulo-b.png`, em `private/work/basic-combat-air/clipes/`, mostram as poses completas do SVC nos quadros identificados pelo MAME. Frente usa `$07`–`$0A` (2981–3022) e trás usa `$0B`–`$0E` (3061–3102). O sentido da rotação se inverte. As folhas `mesa-*` também mostram as capturas lado a lado, com cortes de algumas poses pela câmera original de cada jogo.
- **Troca durante o pulo.** Com Ash no KOF original, `B+C` e `C+D` durante o salto geram ataques aéreos. Até o [ticket de normais aéreos](06-aerial-normals.md), a guarda recusa os estados ainda pendentes e preserva o bit 3 de `+$D7`, o sinal de que o lutador está no ar. Antes, a recusa apagava esse bit, voltava à Postura Parada e congelava a altura. Os quatro replays `up-bc`, `up-cd` e suas versões de P2 conferem o arco e o pouso após o botão. A instalação medida pertence ao compilador de luta sem molde. O compilador antigo mantém seu mapeamento anterior.
- **Rota F.** No Dhalsim espelhado do `cand-air5`, o controle montado à parte com `--unvoiced` mantém os mesmos valores, registradores, portas e quadros das escritas no YM. A primeira diferença dentro do quadro foi de 46 ciclos no quadro 4644, com outros desvios depois. Com o mesmo programa e só a presença de `route-f.bin` variando, todos os ciclos coincidem e o PCM é idêntico fora da janela de voz. O teste passa a usar os dois controles. Os pulos usam os efeitos originais de decolagem e pouso pelo YM2610. Os scripts do SVC mapeados não têm som próprio ou voz de pulo.
- **Cambalhota.** O Dhalsim usa os mesmos índices direcionais do motor de pulo do SVC, com poses próprias. O manual do SVC lista o avanço, o cancelamento de guarda com avanço e a recuperação de queda. No MAME, `A+B` no pouso após uma rasteira acionou o handler `$02DE18` e a animação `$45` no trio, com 7 quadros no Guile, 16 na Chun-Li e 29 no Dhalsim. É uma família comum para recuperação de queda. Usar essas poses na esquiva livre do KOF seria uma adaptação que precisa definir e testar duração e vulnerabilidade. [Manual do SVC](https://game.snk-corp.co.jp/official/svc/english/system/system_top.html) · [Manual do KOF 2003](https://game.snk-corp.co.jp/official/kof2003/english/system/index.html)

## Comments

### 2026-12-05 — State handed to the next session

- **Implementation done, not committed.** Candidate `private/work/basic-combat-air/cand-air5`. Two builds gave identical ROM hashes. Native replay 141/141 `PASS`. Airborne boxes match SVC on every compared frame (Guile 99/99, Dhalsim 165/165, Chun-Li 102/102). Takeoff and landing effects are queued on the takeoff and touchdown frames for every jump. `idle_native_replay`, `idle_proof` and `intro_proof` are green. The full suite was still running (`private/work/basic-combat-air/pytest-full5.log`).
- **Defects fixed in this ticket.** Fighter-class sound words (`$310D`/`$310E`) now resolve per fighter through `$18EAA`, so the trio no longer jumps silently. The compiler had written SVC flips to frame-word bits 15/14. KOF draws them from bits 12 (H) and 13 (V) (`$0F8540`–`$0F857A`). That caused Dhalsim's upside-down somersault frames to draw on the ground. `kof_frame_word` now maps them, and the somersaults were checked on contact sheets. Box slots follow the active mask from SVC frame `flags[0]`.
- **Blocker.** `test_route_f_trio_runtime[dhalsim-mirror]` fails on `cand-air5` and passes on `cand-air4`. One stock YM write (port B, register 11, frame 4644, same value) lands 46 cycles later in the voiced build than in the control. The other 8 cases pass. Owner decision needed: find the cause, or give the comparison a cycle tolerance.
- **Before closing.** Repoint `Jogar-Ensaio.cmd` to `cand-air5` and run `-Smoke`. Write the bilingual Resolution (`T = 47` new tests) and record the owner decisions. Those decisions are the KOF timing rule, stock KOF effects, the hop at 3/4 launch speed with the jump's gravity, the hyper hop at hyper speed and proportional animation compression. Review the code, then commit without `custom_palettes.json` or `private/`.
- **Legacy note.** `svc_solo_slice._record_frame`, which is outside the trio build, still copies SVC flips into bits 15/14.
- **New owner requests (next session).** (1) Pressing the switch buttons mid-jump freezes the fighter in the air. (2) Bring Chun-Li's hop (25 air frames, 55 px peak) closer to the stock KOF range, with the range shown to the owner first. (3) Confirm on a light table that Chun-Li's SVC forward and back jumps use the imported animations `$07–$0A` and `$0B–$0E`. (4) Study Dhalsim's somersault, and whether SVC fighters share a standard somersault that could become the imports' official evade animation.

_PT-BR: **Estado entregue à próxima sessão.**_

- _**Implementação pronta e sem commit.** Candidato `cand-air5`. Duas montagens deram hashes iguais. Replay nativo 141/141. As caixas no ar batem com o SVC em todos os quadros comparados (99/99, 165/165, 102/102). Os efeitos de decolagem e pouso entram na fila no quadro da decolagem e do pouso, em todos os pulos. Postura Parada e intro estão verdes. A suíte completa ainda estava rodando (`pytest-full5.log`)._
- _**Defeitos corrigidos.** Os sons de classe (`$310D`/`$310E`) agora resolvem por lutador em `$18EAA`, e o trio deixou de pular em silêncio. O compilador gravava os flips do SVC nos bits 15/14, mas o KOF desenha pelos bits 12 (H) e 13 (V). Por isso as poses de cabeça para baixo do Dhalsim apareciam no chão. Agora `kof_frame_word` faz esse mapeamento, conferido em folhas de quadros. As caixas seguem a máscara ativa de `flags[0]`._
- _**Bloqueio.** No `cand-air5`, a Rota F falha só no caso Dhalsim espelhado: uma escrita do YM (porta B, reg 11, quadro 4644, mesmo valor) sai 46 ciclos atrasada na build com voz. No `cand-air4` o caso passava. Os outros 8 casos passam. Decisão do dono: investigar a causa ou dar tolerância de ciclos._
- _**Para fechar.** Reapontar o atalho para o `cand-air5` e rodar `-Smoke`. Escrever a Resolution (`T = 47`) com as decisões do dono. Revisar o código e fazer o commit sem `custom_palettes.json` nem `private/`._
- _**Caminho antigo.** `svc_solo_slice` (fora do trio) ainda copia os flips para 15/14._
- _**Pedidos novos.** (1) A troca durante o pulo deixa o lutador parado no ar. (2) Aproximar o hop da Chun-Li (25 quadros no ar, 55 px de altura) da faixa do KOF, mostrando a faixa antes. (3) Confirmar em mesa de luz que os pulos para frente e para trás da Chun-Li no SVC usam `$07–$0A` e `$0B–$0E`. (4) Estudar a cambalhota do Dhalsim e se há uma cambalhota padrão entre personagens do SVC para servir de esquiva oficial dos importados._

### 2026-12-04 — Ground movement baseline

Start from `private/work/basic-combat-move/cand-ground-final`. [Ticket 03](03-ground-movement-with-pushboxes-and-hurtboxes.md#resolution--resolução) verified the stock `$3FF` pushboxes and the SVC hurtbox kind and coordinate translation in native RAM, including the airborne and landing phases of `$024`. It also verified the stock movement effects with the original sound path. The `up` cases are still `OBS`. The capture approach in `private/work/basic-combat-move/ground_clips.py` uses the active KOF step mask to omit stale box records and aligns phases against SVC telemetry.

_PT-BR: Parta de `private/work/basic-combat-move/cand-ground-final`. O ticket 03 verificou o `$3FF` original e a tradução de tipo e coordenadas das caixas do SVC na RAM do player nativo, incluindo a parte aérea e a aterrissagem do `$024`. Também verificou os efeitos comuns pelo som original. Os cenários `up` continuam como `OBS`. A captura em `private/work/basic-combat-move/ground_clips.py` usa a máscara do passo do KOF para omitir registros antigos de caixas e alinha as fases pela telemetria do SVC._

### 2026-12-03 — Verified SVC jump animation map mapped during ticket 01

While verifying `$03F` (`$384`/`$385`) in ticket 01, all three SVC jump animation blocks were located in `maincpu.bin` (`move.w #imm,$72(a4)`) and confirmed against the direction dispatcher (`$028D38`/`$028D4E`, paired with walk forward/back at `$028D60`/`$028D76` from the direction table at `$02AD28`):

- **Neutral jump (`$03`–`$06`, handler `$028E70`):**
  - `$03` pre-jump / takeoff: `$028E7A`, `$028EA8`
  - `$04` rising: `$028EEA`
  - `$05` falling (upright): `$028F48` — **already in `kof_compiler.SVC_ENGINE_ANIMATION_SITES` (ticket 01)**
  - `$06` landing (3 frames across all three fighters): `$028FAC` — **already in `kof_compiler.SVC_ENGINE_ANIMATION_SITES` (ticket 01)**
- **Forward jump (`$07`–`$0A`, handler `$0290B0`, sets `+$1B1(a4) = 1`):**
  - `$07` pre-jump / takeoff: `$0290B6`, `$0290E6` (same poses as `$03`)
  - `$08` rising: `$029128`
  - `$09` falling / somersault: `$029176`
  - `$0A` landing: `$0291CA` (same 3-frame landing poses as `$06`)
- **Backward jump (`$0B`–`$0E`, handler `$0291DE`, sets `+$1B1(a4) = 2`):**
  - `$0B` pre-jump / takeoff: `$0291E4`, `$029214` (same poses as `$03`)
  - `$0C` rising: `$029256`
  - `$0D` falling / somersault: `$0292BC` (reverse spin relative to `$08`/`$09`, visible in Dhalsim's pose order)
  - `$0E` landing: `$029328` (same 3-frame landing poses as `$06` and `$0A`)
- **Physics pointer hint:** both directional jump setups load fighter jump parameters from `a3` (`+$4(a3)` and `+$8(a3)` at `$0290DA`/`$0290E0` and `$029208`/`$02920E`). Keep all jump states out of `state.bin` until ticket 04 measures per-fighter arcs, KOF hop/hyper variants, collision boxes, and jump/landing audio (handoff rules P1 and P4).

_PT-BR: Durante a verificação do `$03F` (`$384`/`$385`) no ticket 01, os três blocos de animação de pulo do SVC foram mapeados no `maincpu.bin` (`move.w #imm,$72(a4)`) e confirmados pelo despachante de direção (`$028D38`/`$028D4E`, com o mesmo teste de frente/trás do andar em `$028D60`/`$028D76`): **pulo neutro** `$03–$06` (`$028E7A`, `$028EEA`, `$028F48`, `$028FAC`, com `$05`/`$06` já em `SVC_ENGINE_ANIMATION_SITES`), **pulo para frente** `$07–$0A` (`$0290B6`, `$029128`, `$029176`, `$0291CA`, marcando `+$1B1=1`) e **pulo para trás** `$0B–$0E` (`$0291E4`, `$029256`, `$0292BC`, `$029328`, marcando `+$1B1=2`). As poses de saída (`$03`/`$07`/`$0B`) e pouso de 3 quadros (`$06`/`$0A`/`$0E`) se repetem nos três lutadores, como observado pelo dono em `svc_jump_ko_poses.png`. Nenhum estado de pulo foi ativado agora (regras P1/P4 do handoff): o ticket 04 já parte desse mapa verificado para medir arcos, variantes do KOF, caixas e áudio._
