---
id: "15"
title: "Define the Native Audio Route (Route F) and trio intro migration, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: "antigravity"
blocked_by: ["09"]
---

# 15 Define the Native Audio Route (Route F) and trio intro migration, ready for /to-spec

## Question

[ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md) and [ticket 09](09-trio-sound-route.md) adopted **Route F (Native Audio Route in C)** right now, before the [Idle Stance stage](14-idle-stance-stage.md), and decided to migrate the trio's three approved round-intro voices off Route B so KOF 2003's V ROM and M1 return to 100% stock. What concrete contract should `/to-spec` specify for Route F?

- **Trigger and dispatch seam:** How does 68000 / step-script sound playback (`0xFC` / `$00737A` and future combat sound requests) signal a Route F sample ID to the native C player without interfering with KOF 2003's stock YM2610/Z80 queue?
- **Sample storage and privacy:** How are donor samples read or packaged from the owner's local SVC V ROM dump under `private/` (on-the-fly ADPCM-A decode vs. private pre-decoded pack at prepare time), and how is each fighter's sound manifest declared without putting game data in git?
- **Mixing, channels and cut-off rules:** How does Route F mix with the YM2610 output (relative volume, stereo pan, pause/mute/reset behaviour), how many simultaneous channels per fighter or globally, and when does a new voice or hurt reaction cut off an earlier voice?
- **Trio intro migration:** How do Guile (+10), Dhalsim (+8 restored as one unsplit 71-page sample) and Chun-Li (+9) migrate from `intro_voice.py` / Route B to Route F in the cumulative Rehearsal candidate (`cand-intro` → next candidate), restoring stock `271-v1c.v1`, `271-v2c.v2` and `271-m1.m1` hashes?
- **Verification and owner proof:** What deterministic tests, native audio trace / WAV render checks, and in-game Rehearsal checks prove Route F works without regressions before moving on to Idle Stance?

Once these decisions are recorded and this ticket is closed, run `/to-spec` on it.

_PT-BR:_

## Pergunta

A [ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md) e o [ticket 09](09-trio-sound-route.md) adotaram a **Rota F (Caminho de Áudio Nativo em C)** agora mesmo, antes da [etapa de Postura Parada](14-idle-stance-stage.md), e decidiram migrar as três vozes de intro aprovadas do trio para fora da Rota B, devolvendo a V ROM e a M1 do KOF 2003 ao estado 100% original. Qual contrato concreto o `/to-spec` deve especificar para a Rota F?

- **Gatilho e costura de despacho:** Como os disparos de som do 68000 / scripts de animação (`0xFC` / `$00737A` e futuros pedidos de som de combate) sinalizam um ID de amostra da Rota F para o player nativo em C sem interferir na fila original do YM2610/Z80 do KOF 2003?
- **Armazenamento e privacidade:** Como as amostras do doador são lidas ou empacotadas a partir do dump local da V ROM do SVC em `private/` (decodificação ADPCM-A em tempo real vs. pacote privado pré-decodificado na preparação), e como o manifesto de sons de cada lutador é declarado sem colocar dados dos jogos no git?
- **Regras de mixagem, canais e corte:** Como a Rota F mixa com a saída do YM2610 (volume relativo, estéreo/pan, pausa/mudo/reset), quantos canais simultâneos por lutador ou globais, e quando uma nova voz ou reação de dor corta uma voz anterior?
- **Migração das intros do trio:** Como Guile (+10), Dhalsim (+8 restaurada como amostra única de 71 páginas sem divisão) e Chun-Li (+9) migram do `intro_voice.py` / Rota B para a Rota F no candidato cumulativo do Ensaio, restaurando os hashes originais de `271-v1c.v1`, `271-v2c.v2` e `271-m1.m1`?
- **Verificação e prova do dono:** Quais testes determinísticos, conferências de rastro de áudio / render WAV e testes jogando no Ensaio comprovam a Rota F sem regressões antes de avançar para a Postura Parada?

Depois de registrar essas decisões e fechar este ticket, rode `/to-spec` sobre ele.

## Resolution

Owner decisions and verified technical contract (2026-12-01), published in [spec](../../../specs/native-audio-route-f/spec.md) under [ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md):

- **Trigger and dispatch seam:**
  - All KOF 2003 step-script sounds (`0xFC` / bit 7 of `control_b`) and situation-table sounds (`$018E6E`) converge at 68000 sound request `$016A70` (`D0.w` = 16-bit sound word). Stock KOF 2003 uses upper nibbles `0..7` (`$0000`–`$7FFF`) via `$016B02`, and `$FFFF` is the end-of-list sentinel.
  - Route F reserves the unused prefix range **`$E000`–`$EFFE`** (4,095 IDs; 1-based `$E001`–`$EFFE` = 4,094 samples, `id = sound_word & 0x0FFF`).
  - A Native Dispatch Hook on `$016A70` inspects `D0.w`: non-Route-F words pass through untouched to stock `$016A70` (zero interference with the YM2610/Z80 queue at `$320000`); Route F words identify the owning fighter side from `A4` (`$101080`–`$101980` → P1/P2, or global when outside a fighter object), call the native C mixer (`kof_route_f_play(sample_id, owner)`), and return immediately (`RTS`).
  - Future native C combat hooks (`src/kof2003_hooks.c`) call the same C API directly (`kof_route_f_play` / `kof_route_f_cut_voice`).
- **Sample storage and privacy:**
  - **Self-contained private pack per candidate:** A deterministic preparation tool reads the owner's local SVC dump (`269-v1.v1` + `269-m1.m1` under `private/`), verifies each declared sample's SHA-256 and SVC M1 descriptor, and emits a self-contained private pack (e.g., `route-f.bin`) inside the candidate's `roms/` folder so the native player opens only the candidate's own files at runtime.
  - Storing verified raw YM2610 ADPCM-A bytes inside the private pack and decoding on-the-fly in C at native 18,518.5 Hz (exact 1:3 sample hold to the runtime's 55,555.5 Hz YM2610 clock) keeps the pack compact and faithful to Neo Geo timbre.
  - Git tracks only the declarative sound manifest (Route F ID, fighter slot, role, category `voice`/`sfx`, SVC V1 offset, byte size, SHA-256, SVC M1 descriptor address, optional gain trim) — zero game audio bytes in git (`AGENTS.md`).
- **Mixing, channels, stereo, and cut-off rules:**
  - **Clock-locked mix:** Route F renders and mixes additively into the YM2610 stereo buffer inside `audio.c` (`generate_to_now()` / `audio_take_samples()`) at `55,555 Hz` with `int16_t` saturation clamping (anti-clipping). Pause, frame-stepping, and `audio_reset()` pause or silence Route F in exact lockstep with the YM2610.
  - **Volume and stereo:** Faithful to stock Neo Geo — uses the original SVC M1 descriptor attenuation byte (`row[5]`) centered L+R, with an optional per-entry gain trim in the manifest if ear testing ever requires adjustment.
  - **Channels and cut-off:** Per-fighter **1 voice channel** (a new `voice` or hurt/KO cut-off immediately stops that fighter's previous voice, avoiding self-overlap) **plus separate `sfx` channels** (so fighter-specific effects like Sonic Boom or Yoga Fire play concurrently with voices). **P1 and P2 are independent** (mirror matches work naturally).
- **Trio intro migration and Route B retirement:**
  - Migrate Guile (`+10`, 29 pages), Dhalsim (`+8`, **restored as one unsplit 71-page sample** on display step 1, removing the Route B 15+56 split and step-6 continuation), and Chun-Li (`+9`, 31 pages) from `intro_voice.py` / Route B to Route F (`$E001`–`$E003`).
  - Restore `271-v1c.v1`, `271-v2c.v2`, and `271-m1c.m1` to **100% stock KOF 2003 SHA-256 hashes** (zero bytes modified, eliminating Condition S exposure).
  - Retire Route B from the trio build pipeline, build a new cumulative Rehearsal candidate, and repoint `Jogar-Ensaio.cmd` once verified (following `docs/agents/parallel-work.md` step 5).
- **Verification and owner proof:**
  - **Automated checks (two high-level seams, no separate C library unit-test harness):** preparation CLI & candidate image checks (manifest SHA-256 & reproducible pack build on synthetic and private inputs, plus 100% stock `271-v1c.v1` / `271-v2c.v2` / `271-m1.m1` hashes) and full native player replay checks (`KOF2003_YM_TRACE` stock invariance including unchanged `ROUND 1 / READY / GO` frames, `NG_ROUTE_F_TRACE` exact frame & ID for all three intros including Dhalsim's single 71-page trigger, P1/P2 independence and voice cut-off vs. SFX coexistence, and rendered mixed WAV/metrics proving non-silent playback and zero clipping).
  - **Owner proof:** open the migrated candidate via `Jogar-Ensaio.cmd` and approve by ear all three intros (Guile, Dhalsim unsplit, Chun-Li) alongside stock music and announcer before proceeding to Idle Stance.

_PT-BR:_

## Resolução

Decisões do dono e contrato técnico verificado (01/12/2026), publicados na [spec](../../../specs/native-audio-route-f/spec.md) sob a [ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md):

- **Gatilho e costura de despacho:**
  - Todos os sons de script de passos (`0xFC` / bit 7 de `control_b`) e das tabelas de situação (`$018E6E`) do KOF 2003 convergem na rotina `$016A70` do 68000 (`D0.w` = palavra de som de 16 bits). O KOF 2003 original usa os nibbles superiores `0..7` (`$0000`–`$7FFF`) via `$016B02`, e `$FFFF` é o sentinela de fim de lista.
  - A Rota F reserva a faixa livre **`$E000`–`$EFFE`** (4.095 IDs; `$E001`–`$EFFE` = 4.094 amostras, `id = sound_word & 0x0FFF`).
  - Um Gancho nativo de despacho em `$016A70` inspeciona `D0.w`: palavras fora da Rota F seguem intactas para a `$016A70` original (zero interferência na fila YM2610/Z80 em `$320000`); palavras da Rota F identificam o lado do lutador por `A4` (`$101080`–`$101980` → P1/P2, ou global fora de objeto de lutador), chamam o mixer nativo em C (`kof_route_f_play(sample_id, owner)`) e retornam imediatamente (`RTS`).
  - Ganchos nativos futuros de combate (`src/kof2003_hooks.c`) chamam a mesma API em C diretamente (`kof_route_f_play` / `kof_route_f_cut_voice`).
- **Armazenamento e privacidade:**
  - **Pacote privado autocontido por candidato:** uma ferramenta determinística de preparação lê o dump local do SVC do dono (`269-v1.v1` + `269-m1.m1` em `private/`), confere o SHA-256 de cada amostra declarada e o descritor M1 do SVC, e gera um pacote privado autocontido (ex.: `route-f.bin`) dentro da pasta `roms/` do candidato, para que o player nativo abra apenas arquivos do próprio candidato na hora de jogar.
  - Guardar os bytes ADPCM-A originais verificados no pacote privado e decodificar em tempo real em C na taxa nativa de 18.518,5 Hz (repetição exata 1:3 para o relógio de 55.555,5 Hz do YM2610) mantém o pacote compacto e fiel ao timbre do Neo Geo.
  - O git guarda apenas o manifesto declarativo de sons (ID Rota F, slot do lutador, papel, categoria `voice`/`sfx`, deslocamento na V1 do SVC, tamanho, SHA-256, endereço do descritor M1 do SVC e ajuste opcional de ganho) — zero bytes de áudio no git (`AGENTS.md`).
- **Mixagem, canais, estéreo e corte de voz:**
  - **Sincronizado no relógio do YM2610:** a Rota F renderiza e mixa por soma no buffer estéreo do YM2610 dentro de `audio.c` (`generate_to_now()` / `audio_take_samples()`) a `55.555 Hz` com proteção contra estouro/clipping (`int16_t`). Pausa, avanço quadro a quadro e `audio_reset()` pausam ou silenciam a Rota F em sincronia exata com o YM2610.
  - **Volume e estéreo:** fiel ao Neo Geo original — usa o byte de atenuação original do descritor M1 do SVC (`row[5]`) no centro do estéreo (L+R), com campo opcional de ajuste fino no manifesto se o teste de ouvido pedir retoque.
  - **Canais e corte:** por lutador, **1 canal de voz** (uma nova voz ou golpe recebido/nocaute corta imediatamente a voz anterior daquele lutador, evitando falar por cima de si mesmo) **mais canais separados de efeitos exclusivos (`sfx`)** (para efeitos como Sonic Boom ou Yoga Fire tocarem junto com a voz). **P1 e P2 são independentes** (lutas espelho funcionam normalmente).
- **Migração das 3 intros do trio e aposentadoria da Rota B:**
  - Migrar Guile (`+10`, 29 páginas), Dhalsim (`+8`, **restaurada como amostra única de 71 páginas sem divisão** no passo 1, removendo a divisão 15+56 e a continuação no passo 6) e Chun-Li (`+9`, 31 páginas) de `intro_voice.py` / Rota B para a Rota F (`$E001`–`$E003`).
  - Restaurar `271-v1c.v1`, `271-v2c.v2` e `271-m1c.m1` aos **hashes SHA-256 100% originais do KOF 2003** (zero bytes alterados, eliminando a exposição à Condição S).
  - Aposentar a Rota B no pipeline de build do trio, gerar o novo candidato cumulativo do Ensaio e atualizar `Jogar-Ensaio.cmd` após a verificação (respeitando o passo 5 de `docs/agents/parallel-work.md`).
- **Verificação e prova do dono:**
  - **Testes automáticos (duas costuras externas altas, sem arnês unitário separado para C):** costura da CLI de preparação e imagem do candidato (validação SHA-256 do manifesto, reprodutibilidade do pacote em entradas sintéticas e privadas, e hashes 100% originais de `271-v1c.v1` / `271-v2c.v2` / `271-m1.m1`) e costura de replay completo no player nativo (`KOF2003_YM_TRACE` intacto com `ROUND 1 / READY / GO` nos mesmos quadros, `NG_ROUTE_F_TRACE` com quadro e ID exatos nas 3 intros incluindo o disparo único de 71 páginas do Dhalsim, independência P1/P2 e corte de voz vs. convivência com SFX, e WAV/métricas provando áudio não-mudo e sem estouro).
  - **Prova do dono:** abrir o candidato migrado pelo `Jogar-Ensaio.cmd` e aprovar de ouvido as três intros (Guile, Dhalsim inteiro e Chun-Li) junto com a música e o narrador antes de seguir para a Postura Parada.
