---
id: "04"
title: "Prototype the owner's side-by-side SVC and KOF 2003 comparison clip"
label: wayfinder:prototype
mode: HITL
status: closed
assignee: "antigravity"
blocked_by: []
---

# 04 Prototype the owner's side-by-side SVC and KOF 2003 comparison clip

## Question

Some stages can only be judged by watching SVC and KOF 2003 side by side. The owner asked for a dedicated tool so these clips cost no tokens. What should the clip look like (layout, frame sync, labels, speed, length, file format) and which existing capture pieces (MAME capture, native probe, playback screenshots, capture comparison) does it build on? Needed before the idle-stance stage.

_PT-BR:_

## Pergunta

Algumas etapas só podem ser julgadas vendo SVC e KOF 2003 lado a lado. O dono pediu uma ferramenta própria para esses clipes não gastarem tokens. Como deve ser o clipe (disposição, sincronia de quadros, legendas, velocidade, duração, formato) e sobre quais peças de captura existentes ele se apoia (captura no MAME, sonda nativa, prints de playback, comparação de capturas)? Necessário antes da etapa de postura parada.

## Resolution

Prototyped in `prototype/04-comparison-clip-tool:tools/kof2003/match/prototype_comparison_clip.py` (throwaway primary-source branch, zero game data; private outputs generated under `private/work/special-ops-trio/prototype-04-clip/`) against real captures of Guile (`$30`) in SVC Chaos and in the approved KOF 2003 Rehearsal candidate (`cand-intro-group-2c`).

### 1. Deliverable formats
- Every comparison run writes **two paired files** under `private/` (zero token cost, no external media tools such as FFmpeg required):
  1. **Self-contained interactive `.html` viewer**: single double-clickable file with crisp integer nearest-neighbour scaling (`image-rendering: pixelated`), pause, single-frame stepping (`,` / `.`), speed switching, tab switching, and toggleable technical overlays.
  2. **Lossless 24-bit animated `.webp` clip** alongside it (via Pillow `lossless=True`): preserves exact Neo Geo RGB pixel art without the YUV420 chroma blurring observed in OpenCV `mp4v` `.mp4` exports (and without requiring `openh264`).

### 2. Visual layout and technical telemetry
- **Unified tabbed HTML layout** combining all three prototyped views:
  - **Tab 1 (default) — Side-by-side `2×` screens + Pose Segment Timeline**: full `320×224` Donor Game (`SVC Chaos`, left) and Base Game (`KOF 2003`, right) screens above two stacked horizontal pose-segment tracks showing each pose code and its exact hold duration in game ticks (`Nq`), plus a clickable per-frame scrub strip.
  - **Tab 2 (one click) — `3×` Foot-Origin Light Table**: `144×160` px crop locked to P1's ground foot coordinate `(x, y)` in three columns (`SVC Chaos` | central `50/50` onion-skin or `|SVC - KOF|` RGB difference | `KOF 2003`), isolating posture and alignment from stage backgrounds and HUDs.
- **Technical elements (shown/toggleable whenever applicable to the Import Stage)**:
  - **Hitboxes, hurtboxes, guard/throw boxes and pushboxes** rendered on **both** sides (SVC from `$10A361..$10A37E`; KOF 2003 from fighter object `+$0A0..+$0BD` 6-byte records `[kind, attack_index, x_offset, y_offset, half_w, half_h]` and active child/projectile objects), colour-coded by role (`hurt` green, `attack`/`proj` red, `guard` blue, `push`/foot-axis yellow).
  - **Displacement (`Δx, Δy` per frame and cumulative `ΣΔx, ΣΔy` from `t = 0`)** plus world/screen foot coordinates `(x, y)`.
  - **Frame and pose counters**: synchronized relative tick `t = +00`, raw game frame (`q.NNNN`), active state/action, pose identifier and step tick/duration.

### 3. Playback speed and labels
- **Default speed**: opens in **¼× slow motion (`15 fps`)** so 2–5-tick transitions are visible to the naked eye, with instant toggles to **`60 fps` (real-time `1×`)** and `6 fps`, plus frame-by-frame stepping. Standalone `.webp` clips render at `15 fps` by default (with `60 fps` optional).
- **Labels**: placed strictly in header/footer bars **outside** the `320×224` game canvas so zero game pixels are obscured.

### 4. Frame sync (`t = 0`), clip length and capture architecture
- **Automatic `t = 0` anchor**: aligned automatically from per-frame state telemetry on both sides (never manual frame hunting) — e.g. first neutral frame after round release (`$107D60 != 0` and state `$000`) for Idle Stance, or first frame of state/input entry for movement, normals, reactions, throws, specials, supers and victory on the Shared Repertoire.
- **Action-sized length**: covers one complete animation loop plus margin for cyclic stances, or entry through recovery back to neutral plus margin for discrete actions.
- **Existing pieces reused and private runtime extension**:
  - **Donor Game (SVC Chaos)**: builds directly on `tools/kof2003/match/mame_run.py`, `replay.lua` / `playback_shots.lua`, and `svc_capture.lua` + `svc_capture.py` (single headless MAME pass producing unlimited `320×224` PNGs + per-frame JSONL with `x, y`, `cam`, `anim`, `boxes`, `push`, `children`).
  - **Base Game (KOF 2003)**: must run on the **native player (`KOF 2003.exe`)** because Imported Characters execute C **Native Dispatch Hooks** (`src/kof2003_hooks.c`, ADRs 0004/0005). Builds on `run.py` (`run_native`), the `probe_hook.py` / `native_probe.c` pattern, and `compare_captures.py` (used to verify deterministic KOF repeat captures by SHA-256).
  - **Unlocking continuous `>64`-frame captures**: because stock `neogeorecomp` caps `--screenshot` at `MAX_SHOTS = 64` (~1.06 s) and `native_probe.c` at `PROBE_MAX = 16` scalar addresses, the production tool adds an optional CMake/env-gated capture hook in the private runtime copy (following `probe_hook.py` and `ym_trace_hook.py`, off by default so `--verify` is unchanged) that writes arbitrary frame-range PNGs and per-frame KOF fighter/box JSONL in a single pass.

### 5. Prototype verification on real Guile captures
- Tested on two probe-anchored windows in `cand-intro-group-2c` vs SVC Chaos (`session-150700`):
  - **Round Entrance (`60` frames, `SVC q.1136` ↔ `KOF q.4519`)**: confirmed step-by-step parity on Guile's 3-tick hair-combing sequence.
  - **Standing Idle after `FIGHT!`/`GO!` (`48` frames, `SVC q.1256` ↔ `KOF q.4666`, foot origin `[80, 204]` on both sides)**: immediately exposed in the Pose Segment Timeline and Light Table that SVC runs an 8-pose × 5-tick (`40`-frame) breathing cycle whereas `cand-intro-group-2c`'s pre-Stage-3 placeholder wraps after 4 poses × 5 ticks (`20` frames), validating the tool ahead of [Define the trio's Idle Stance Import Stage, ready for /to-spec](14-idle-stance-stage.md).

_PT-BR:_

## Resolução

Prototipado em `prototype/04-comparison-clip-tool:tools/kof2003/match/prototype_comparison_clip.py` (branch descartável como fonte primária, sem nenhum dado de jogo; saídas privadas geradas em `private/work/special-ops-trio/prototype-04-clip/`) sobre capturas reais do Guile (`$30`) no SVC Chaos e no candidato aprovado do Ensaio do KOF 2003 (`cand-intro-group-2c`).

### 1. Formatos de entrega
- Cada execução gera **dois arquivos pareados** em `private/` (custo zero de tokens, sem depender de FFmpeg externo):
  1. **Visor `.html` interativo autocontido**: arquivo único de duplo clique com escala inteira nítida (`image-rendering: pixelated`), pausa, avanço quadro a quadro (`,` / `.`), troca de velocidade, abas de visualização e camadas técnicas ligáveis/desligáveis.
  2. **Clipe `.webp` animado sem perdas (24 bits)** ao lado (via Pillow `lossless=True`): preserva a pixel art RGB exata do Neo Geo sem o borrado de cor YUV420 observado no `.mp4` (`mp4v` do OpenCV) e sem exigir `openh264`.

### 2. Disposição visual e elementos técnicos
- **Layout HTML unificado por abas**, combinando as três visões prototipadas:
  - **Aba 1 (padrão) — Telas lado a lado `2×` + Fita de Segmentos de Pose**: telas inteiras `320×224` do Jogo doador (`SVC Chaos`, esquerda) e do Jogo base (`KOF 2003`, direita) acima de duas trilhas empilhadas mostrando cada código de pose e sua duração exata em ticks (`Nq`), além de barra clicável quadro a quadro.
  - **Aba 2 (1 clique) — Mesa de Luz `3×` no Eixo dos Pés**: recorte `144×160` px travado na coordenada `(x, y)` dos pés do P1 em três colunas (`SVC Chaos` | sobreposição central `50/50` Papel Vegetal ou diferença RGB `|SVC - KOF|` | `KOF 2003`), isolando postura e alinhamento do cenário e do placar.
- **Elementos técnicos (exibidos/alternáveis conforme aplicável à Etapa de importação)**:
  - **Hitbox, hurtbox, caixas de defesa/arremesso e pushbox** desenhadas nos **dois** jogos (SVC de `$10A361..$10A37E`; KOF 2003 dos 5 registros de 6 bytes em `+$0A0..+$0BD` do objeto do lutador e objetos filhos/projéteis ativos), coloridas por função (`hurt` verde, `attack`/`proj` vermelho, `guard` azul, `push`/eixo amarelo).
  - **Deslocamento (`Δx, Δy` por quadro e acumulado `ΣΔx, ΣΔy` desde `t = 0`)** e posição `(x, y)` dos pés.
  - **Contadores de quadros e poses**: quadro relativo sincronizado `t = +00`, quadro real de cada jogo (`q.NNNN`), estado/ação, pose atual e tick/duração do passo.

### 3. Velocidade e legendas
- **Velocidade inicial**: abre em **câmera lenta ¼× (`15 fps`)** para tornar visíveis poses de 2–5 quadros, com troca imediata para **`60 fps` (tempo real `1×`)** e `6 fps`, além de avanço passo a passo. O `.webp` ao lado sai a `15 fps` por padrão (`60 fps` opcional).
- **Legendas**: posicionadas exclusivamente em faixas fora da imagem `320×224`, sem cobrir nenhum pixel do jogo.

### 4. Sincronia (`t = 0`), duração e peças de captura
- **Âncora `t = 0` automática**: calculada automaticamente pelas sondas dos dois lados (sem caça manual de quadros) — ex.: 1º quadro neutro após a liberação do round (`$107D60 != 0` e estado `$000`) na Postura Parada, ou 1º quadro de entrada do estado/comando em movimentação, normais, reações, arremessos, especiais, supers e vitória no Repertório Comum.
- **Duração**: dimensionada à ação inteira (um ciclo completo + folga em posturas contínuas; da entrada até o retorno ao neutro + folga em golpes/intros/vitórias).
- **Peças reutilizadas e extensão na cópia privada do runtime**:
  - **Jogo doador (SVC Chaos)**: apoia-se em `tools/kof2003/match/mame_run.py`, `replay.lua` / `playback_shots.lua` e `svc_capture.lua` + `svc_capture.py`.
  - **Jogo base (KOF 2003)**: roda obrigatoriamente no **player nativo (`KOF 2003.exe`)** para executar os **Ganchos nativos de despacho** em C (`src/kof2003_hooks.c`, ADRs 0004/0005), reutilizando `run.py` (`run_native`), o padrão `probe_hook.py` / `native_probe.c` e `compare_captures.py` (repetibilidade determinística por SHA-256).
  - **Captura contínua acima de 64 quadros**: acrescenta gancho opcional por opção CMake + variável de ambiente na cópia privada do runtime (mesmo molde de `probe_hook.py` e `ym_trace_hook.py`, desligado por padrão para não afetar `--verify`), destravando o teto `MAX_SHOTS = 64` e gravando PNGs em faixa + JSONL estruturado do KOF (cinemática, 5 caixas e filhos) num único passe.

### 5. Comprovação no protótipo com dados reais do Guile
- Validado em duas janelas ancoradas pela sonda no `cand-intro-group-2c` contra o SVC Chaos (`session-150700`):
  - **Entrada do Round (`60` quadros, `SVC q.1136` ↔ `KOF q.4519`)**: paridade passo a passo confirmada nos passos de 3 ticks do pente no cabelo.
  - **Postura Parada após `FIGHT!`/`GO!` (`48` quadros, `SVC q.1256` ↔ `KOF q.4666`, eixo dos pés `[80, 204]` nos dois lados)**: expôs imediatamente na Fita de Poses e na Mesa de Luz que o SVC executa 8 poses × 5 ticks (`40` quadros) enquanto o placeholder pré-Etapa 3 no `cand-intro-group-2c` reinicia após 4 poses × 5 ticks (`20` quadros), destravando [Define the trio's Idle Stance Import Stage, ready for /to-spec](14-idle-stance-stage.md).
