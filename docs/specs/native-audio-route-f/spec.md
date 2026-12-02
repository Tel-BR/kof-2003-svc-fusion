---
title: "Native Audio Route (Route F) and Trio Round-Intro Migration"
triage: ready-for-agent
status: closed
---

# Native Audio Route (Route F) and Trio Round-Intro Migration / Rota de Áudio Nativa (Rota F) e Migração das Intros do Trio

_Specification for the Native Audio Route (Route F) in the native PC player and the migration of the Special Operations trio's round-intro voices off Route B, restoring the Base Game's sound memory and sound driver to 100% stock before the Standing Idle Import Stage. English first, Brazilian Portuguese second._

---

## Resolution / Resolução

The owner approved all three Route F intros in `cand-route-f` on 2026-12-01.
It is the approved audio baseline for Standing Idle. [Ear test](issues/04-approve-trio-route-f-intros-by-ear.md#resolution--resolução)

_PT-BR: O dono aprovou as três intros pela Rota F no `cand-route-f` em
01/12/2026. O candidato é a base de áudio aprovada para Postura Parada._

---

## Problem Statement

Every Imported Character brought from SVC Chaos (the Donor Game) into KOF 2003 (the Base Game) needs its own authentic character voices and character-specific sound effects across every Import Stage, without corrupting or sacrificing any of the Base Game's original music, announcer calls, UI sounds, or combat audio.

The earlier Route B plan assumed 6,441 unreferenced pages in the Base Game's sample memory were free. Verification proved that a tenth sample table in the Base Game's sound driver actively plays 6,172 of those pages; only 269 pages across 7 non-contiguous runs remain outside all enabled descriptors, and even those 269 pages rely on an unproven assumption (Condition S) that no sound sequence ever triggers disabled ADPCM-B filler rows. Because the largest safe run holds only 58 pages, Dhalsim's 71-page round-intro chant already had to be split across two non-contiguous runs and two animation display steps in the Pre-fight & Intro candidate. Meanwhile, the Special Operations trio alone requires 97 own sample ranges (2,360 pages) and 97 of the 111 free sound-driver rows, leaving only 14 rows for the second Import Round (Shotos, which needs 118 ranges) and keeping Z80 NMI argument-byte restrictions (`$00`, `$01`, `$03`) as a recurring hazard.

Leaving Imported Characters on the Base Game's hardware sound path would either force severe voice cuts (Pending Voices), mutilate original Base Game sounds, or require brittle multi-layer chip/driver modifications without lifting the 111-row descriptor ceiling. Before advancing to the Standing Idle Import Stage, the project needs a permanent, zero-compromise audio path for Imported Characters and must retire the temporary Route B patches from the cumulative Rehearsal candidate.

---

## Solution

Build the **Native Audio Route (Route F)** directly in the native PC player (per ADR 0004, ADR 0005, and ADR 0008) and migrate the Special Operations trio's three approved round-intro voices onto it right now:

1. **Unused Sound-Word Dispatch via Native Dispatch Hook:** Reserve the unused 16-bit sound-word range `$E000`–`$EFFE` for Route F. Intercept the Base Game's central 68000 sound request routine (`$016A70`) with a Native Dispatch Hook: stock Base Game requests pass through untouched to the original Z80/YM2610 queue, while Route F words resolve the owning fighter side (P1, P2, or global) and trigger playback directly in C, alongside a direct C API for future native combat state machines.
2. **Self-Contained Private ADPCM-A Pack & Tracked Metadata Manifest:** Keep only a declarative metadata manifest in git (Route F ID, fighter slot, role, `voice`/`sfx` category, Donor Game sample offset, byte length, SHA-256 digest, Donor Game descriptor address, and optional gain trim). At candidate preparation time, a deterministic tool verifies the owner's private Donor Game dumps and emits a self-contained binary pack inside the candidate's private ROM folder containing verified raw YM2610 ADPCM-A frames and attenuation metadata.
3. **Clock-Locked Native Decoding, Clamped Mixing, and Channel Rules:** Decode ADPCM-A on the fly in C at the native 18,518.5 Hz rate (exact 1:3 sample hold to the player's 55,555.5 Hz YM2610 output stream) using the Donor Game's original descriptor attenuation centered in stereo, summing into the stereo output buffer with `int16_t` saturation clamping. Enforce 1 voice channel per fighter (where a new voice or hurt/KO cut-off immediately stops that fighter's prior voice) plus separate concurrent `sfx` channels, with full P1/P2 independence and exact lockstep on pause, frame-advance, and reset.
4. **Trio Round-Intro Migration & 100% Stock Sound Restoration:** Migrate Guile (`$30`, `+10`, 29 pages → `$E001`), Dhalsim (`$31`, `+8`, **restored as a single unsplit 71-page sample** on display step 1 → `$E002`), and Chun-Li (`$32`, `+9`, 31 pages → `$E003`) off Route B, retire Route B from the trio build pipeline, restore the Base Game's sample memory and sound driver images to 100% stock SHA-256 hashes, update the Pre-fight & Intro documentation/declarations, and verify the new cumulative Rehearsal candidate automatically and by the owner's ear.

---

## User Stories

1. As a player, I want Guile's authentic Donor Game round-intro voice line to play clearly during his entrance pose, so that his opening presentation feels faithful to SVC Chaos.
2. As a player, I want Dhalsim's entire 71-page round-intro voice line to play from a single uninterrupted trigger as he levitates down, so that his chant never relies on a multi-part split across separate animation steps.
3. As a player, I want Chun-Li's authentic Donor Game round-intro voice line to play during her martial salute, so that her classic entrance retains its full personality.
4. As a player, I want all three Imported Characters' voices to sound natural in timbre and volume alongside the Base Game's stage music and announcer calls such as `READY` and `GO`, so that imported and stock audio blend seamlessly.
5. As a player, I want every original Base Game fighter, stage track, menu cue, announcer call, and shared combat sound effect to remain 100% intact, so that adding Imported Characters never degrades the Base Game's audio.
6. As a player in a match, I want a new voice line or a hit/KO reaction on my Imported Character to immediately cut off any earlier voice line still playing from that same fighter, so that a character never speaks over themselves.
7. As a player, I want an Imported Character's own special sound effects (such as projectile or aura cues in upcoming Import Stages) to play simultaneously with that fighter's voice line without cutting the voice off, so that attacks sound complete.
8. As a player in a P1 vs. P2 match (including mirror matches with the same Imported Character on both sides), I want P1's voice and sound-effect channels to operate independently from P2's, so that one player's actions never silence the other player's audio.
9. As a player, I want loud overlapping sounds between the Base Game's synthesizer and the Native Audio Route to be cleanly clamped rather than wrapping around, so that simultaneous voices, music, and impacts never produce harsh digital crackle or clipping distortion.
10. As a player, I want pausing, unpausing, advancing frame by frame, or resetting the native PC player to pause, advance, or silence Native Audio Route sounds in exact lockstep with the Base Game's music and effects, so that audio never drifts or keeps playing while the game is paused.
11. As a project owner, I want zero bytes of copyrighted audio or ROM data committed to git, with only declarative metadata (IDs, offsets, sizes, descriptor addresses, and SHA-256 hashes) tracked in the repository, so that the repository strictly obeys the project's clean-room and bring-your-own-ROM rule.
12. As a project owner, I want each prepared candidate to carry a self-contained private audio pack inside its own private ROM directory, so that launching a candidate never depends on external dump paths at runtime.
13. As a project owner, I want the Base Game's sample ROMs and Z80 sound driver in the trio's Rehearsal candidate to match their 100% stock SHA-256 hashes byte for byte, so that Condition S exposure and hardware sound-table limits are permanently eliminated.
14. As a project owner, I want an optional per-entry gain trim in the declarative sound manifest while defaulting to the Donor Game's exact hardware attenuation byte, so that any sample that sounds slightly too loud or quiet in ear testing can be tuned declaratively without code changes.
15. As a project owner, I want automated replay checks to prove that stock YM2610 sample key-ons are unchanged, that Route F triggers fire at the exact expected frames and IDs, and that rendered mixed audio is non-silent and unclipped, before I open the Rehearsal shortcut to approve by ear.
16. As a project owner, I want the Rehearsal shortcut at the repository root to open the migrated cumulative candidate once verified (respecting active parallel-work locks), so that I can listen to Guile, Dhalsim, and Chun-Li in a real match with one double-click.
17. As a future implementer working on upcoming Import Stages (movement, normals, reactions, throws, specials, supers, KOF systems, victory) and future Import Rounds (starting with the Shotos), I want up to 4,094 addressable sample IDs (`$E001`–`$EFFE`) triggerable both from 68000 animation/situation sound words and directly from native C hooks, so that 100% of every Imported Character's own sounds fit with zero hardware row or page ceilings.
18. As a future implementer, I want the Pre-fight & Intro Stage Playbook, stage skill, Fighter Declarations, and stage-counts ledger updated to reflect Route F and the retirement of Route B, so that the second Import Round follows the clean audio procedure from day one.

---

## Implementation Decisions

### 1. Sound-Word Namespace & Native Dispatch Hook
- All Base Game step-script sound commands (opcode `0xFC` / bit 7 of `control_b` via `$00737A`) and situation-table sound lookups (`$018E6E`) converge at the central 68000 sound-request entry point `$016A70`, passing a 16-bit sound word in `D0.w`.
- Stock Base Game sound words occupy upper nibbles `0..7` (`$0000`–`$7FFF`, dispatched through `$016B02`), while `$FFFF` serves as the end-of-list sentinel.
- The Native Audio Route reserves the unused prefix **`$E000`–`$EFFE`**:
  - `$E000` is reserved as a no-op / null Route F word.
  - `$E001`–`$EFFE` provides **4,094 1-based sample IDs** (`sample_id = sound_word & 0x0FFF`).
- A **Native Dispatch Hook** registered at `$016A70` inspects `D0.w` before any 68000 instructions run:
  - If `(D0.w & 0xF000) != 0xE000` or `D0.w == 0xEFFF`, execution falls through untouched to the original `$016A70` routine, guaranteeing zero interference with the Base Game's `$320000` Z80/YM2610 command queue.
  - If `D0.w` is in `$E000`–`$EFFE`, the hook resolves the owning side from address register `A4` (`$101080`–`$10197F` → P1 team object range; `$101980`–`$10227F` → P2 team object range; any other address → global/unowned), invokes the native C playback entry point for `(sample_id, owner)` when `sample_id != 0`, and executes an immediate 68000 `RTS` without writing to the Z80 port.
- Native C state machines and future combat hooks call the same C interface directly (`play(sample_id, owner)` and `cut_voice(owner)`) without going through 68000 memory or step scripts when C owns the state.

### 2. Declarative Sound Manifest & Self-Contained Private Pack
- Git tracks **only** declarative metadata for Imported Character sounds — never raw ADPCM bytes, decoded PCM, or ROM slices:
  - `sample_id` (`1`–`4094`, corresponding to sound word `$E000 | sample_id`),
  - `slot` (Imported Character ID, e.g., `$30`, `$31`, `$32`),
  - `fighter` and semantic `role` (e.g., `intro`),
  - `category` (`voice` or `sfx`),
  - Donor Game sample source offset and byte length (256-byte page-aligned in the Donor Game's V1 sample space),
  - expected `sha256` digest of the raw Donor Game sample slice,
  - Donor Game M1 6-byte descriptor address (cross-checked so its start/end page fields match the declared sample offset and size, and its byte `row[5]` supplies hardware level/attenuation),
  - optional `gain_trim_db` (default `0.0`, applied at prepare or mix time only when ear testing calls for fine adjustment).
- A deterministic preparation tool validates that all input dump paths and output candidate paths reside strictly inside `private/`, verifies the Donor Game files and every sample's SHA-256 and M1 descriptor consistency, and writes a **self-contained binary pack** inside the candidate's private `roms/` directory.
- Pack binary contract (versioned, deterministic, little-endian):
  - Fixed header carrying magic identifier, format version, entry count, and payload directory offset,
  - Fixed-size entry table indexed or sorted by `sample_id`, storing `sample_id`, `slot`, `category` (`voice` vs. `sfx`), hardware attenuation byte (`row[5]`), precomputed linear gain multiplier (incorporating `row[5]` and optional `gain_trim_db`), byte offset, and byte length,
  - Concatenated raw YM2610 ADPCM-A byte payloads copied verbatim from the verified Donor Game dump.
- Running the preparation tool twice on the same inputs produces byte-identical pack files. At runtime, the native player loads the pack from the candidate's own ROM directory alongside the Base Game's ROMs; if no pack is present (such as on a pure stock Base Game build with no Imported Characters), Route F stays cleanly inert.

### 3. ADPCM-A On-the-Fly Decoding, Clock-Locked Mixing, and Channel Rules
- **Authentic YM2610 ADPCM-A Decoder:** Each active Route F channel decodes its raw 4-bit ADPCM-A nibbles (high nibble first, low nibble second) on the fly using the standard YM2610 ADPCM-A 49-step size table, 12-bit signed accumulator with hardware wrapping/clamping behavior, and step-index adaptation, starting from reset state (`acc = 0`, `step_index = 0`).
- **Exact Sample-Rate Lock:** YM2610 ADPCM-A runs natively at `55,555.5 Hz / 3 ≈ 18,518.5 Hz`. Because the native PC player generates YM2610 audio at the exact chip sample rate (`55,555 Hz` inside its audio generation loop), each decoded ADPCM-A sample is held for **exactly 3 YM2610 output samples** (`1:3` integer ratio), preserving authentic Neo Geo pitch and aliasing timbre without fractional resampling blur.
- **Volume, Pan, and Anti-Clipping Clamping:** Each channel scales its decoded sample using the Donor Game's M1 attenuation byte (`row[5]`, matching the YM2610 ADPCM-A attenuation curve relative to the chip's output scale) combined with any declared `gain_trim_db`, placed **centered in stereo (equal L and R)** just like stock Neo Geo fighter voices/SFX. Route F output sums additively into the stereo `int16_t` sample stream right after YM2610 synthesis, clamping L and R independently to `[-32768, +32767]`.
- **Lifecycle Lockstep:** Because Route F advances only inside the YM2610 sample-generation function, pausing the game, stepping one frame at a time, fast-forwarding headless replays, or calling audio reset automatically pauses, advances, or clears all active Route F channels in exact sample-accurate lockstep with the Base Game's audio.
- **Voice & SFX Channel Topology:**
  - **Per-side voice channel (`P1_voice`, `P2_voice`, plus 1 `Global_voice` fallback):** Each side holds at most **1 active `voice`**. Triggering a new `voice` for P1 immediately replaces P1's currently playing `voice` from sample offset 0 without touching P2's voice or any `sfx` channel (and vice versa for P2). Calling `cut_voice(owner)` (for hurt, knockdown, KO, or round reset in combat stages) immediately silences that side's active `voice`.
  - **Concurrent SFX pool:** Fighter-specific `sfx` entries play in a dedicated multi-slot polyphonic SFX pool (at least 4 simultaneous channels per side / 8 total, stealing the oldest active slot on the same side only if all slots are full) so projectiles, limb/aura effects, and impacts never cut off a fighter's voice and voices never cut off `sfx`.
  - **Shared vs. Own Boundary (ADR 0008):** Shared Base Game sounds (menus, announcer, stage music, footsteps, jumps, blocks, generic hit/swing effects) stay untouched on the Base Game's stock YM2610 path; 100% of Imported Characters' own voices and character-specific effects use Route F.

### 4. Trio Round-Intro Migration & Route B Retirement
- Assign the first three Route F IDs in the declarative manifest:
  - **`$E001` (`sample_id = 1`) — Guile (`$30`) round-intro voice (`+10`):** Donor Game word `$09CA`, M1 descriptor `$5BCE`, V1 offset `$52C900`, `7,424` bytes (29 pages), `category = voice`, SHA-256 `0f4ac786ea212f9d737aebb91c49e34ab798192634ab8249bd15dcb9f09c8b8f`, triggered once on Guile's intro animation (`$0370`, after display step 0 so it preserves authentic frame timing).
  - **`$E002` (`sample_id = 2`) — Dhalsim (`$31`) round-intro voice (`+8`, unsplit):** Donor Game word `$0A18`, M1 descriptor `$5C6A`, V1 offset `$110700`, `18,176` bytes (**all 71 pages as one contiguous unsplit sample**), `category = voice`, SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`, triggered once on display step 1 of Dhalsim's intro animation (`$0370`), **removing** the former Route B 15+56 page split and removing the step-6 continuation sound word.
  - **`$E003` (`sample_id = 3`) — Chun-Li (`$32`) round-intro voice (`+9`):** Donor Game word `$0979`, M1 descriptor `$5B1A`, V1 offset `$51BB00`, `7,936` bytes (31 pages), `category = voice`, SHA-256 `12d0222de765753ca9bf893c7b30b075483ee4c5e95eb724b9ea63c5499311ac`, triggered once on Chun-Li's intro animation (`$0370`).
- Update the trio's round-intro declaration builders so their compiled `$0370` step scripts emit `$E001`, `$E002` (single trigger), and `$E003` instead of the former `$404F`–`$4052` stock sound-table words, and leave the Base Game's 68000 sound table at `$016CC2` untouched.
- Retire the Route B voice installer from the trio candidate assembly pipeline. In the migrated cumulative Rehearsal candidate, `271-v1c.v1`, `271-v2c.v2`, and `271-m1.m1` (or `271-m1c.m1` as named in the control set) must match the **100% stock Base Game SHA-256 hashes** with zero modified bytes.
- Add optional runtime diagnostic hooks (enabled by environment variables or build options in traced/test runs) to log every Route F event (`frame`, `sample_id`, `owner`, `category`, `event = play | cut | end`) and optionally write the mixed stereo PCM output to a private `.wav` file during headless replays for deterministic verification.
- Update the Fighter Declarations (Guile, Dhalsim, Chun-Li), the Pre-fight & Intro Stage Playbook, the Pre-fight & Intro workspace skill, and the stage-counts ledger so all stage artifacts document Route F and record the T/E/R/I counts for this work.

---

## Testing Decisions

### What Makes a Good Test
- Tests assert **external, observable contracts** — binary pack determinism, stock ROM hash preservation, trace logs (`frame`, `sample_id`, `owner`), stock YM2610 key-on invariance, and rendered mixed audio signal properties — rather than coupling to internal C struct layouts or private helper functions.
- Per owner decision, **verification is concentrated at two high-level seams only**, avoiding a separate standalone C unit-test harness:
  1. **Preparation CLI & Candidate Image Seam (Python CLI):** Fast, deterministic tests exercising manifest validation, private pack generation on synthetic ADPCM-A inputs (running anywhere with zero game data) and on the owner's private dumps, refusal of invalid hashes or paths outside `private/`, and byte-exact stock SHA-256 verification of the Base Game's V1, V2, and M1 ROM files in the assembled candidate.
  2. **Full Native Player Replay Seam (End-to-End Runtime):** All C dispatch hook behavior (`$016A70` pass-through vs. `$E000`–`$EFFE` interception), on-the-fly ADPCM-A decoding, `55,555 Hz` 1:3 sample hold, attenuation/trim scaling, `int16_t` anti-clipping saturation, per-fighter 1-voice self-cut-off, concurrent `sfx` playback, P1/P2 independence, and reset/pause lockstep are verified end-to-end by running scripted replays through the compiled native PC player and inspecting its YM2610 trace, Route F trace, and rendered mixed `.wav` output.

### Behaviours Verified Across Those Two Seams
1. **Pack Preparation & Privacy Guardrails (Seam 1):**
   - Synthetic manifest and fake ADPCM-A inputs produce a deterministic, byte-identical pack across repeated runs; corrupting a sample byte, mismatching an M1 descriptor page range, or passing a path outside `private/` fails cleanly with a diagnostic and writes nothing.
   - Building the migrated trio candidate produces `route-f.bin` inside the candidate's private `roms/` directory while keeping the Base Game's V1, V2, and M1 files 100% identical to the unpatched stock SHA-256 hashes and leaving the 68000 sound table (`$016CC2`) untouched.
2. **Trio Round-Intro Migration & Stock Audio Invariance (Seam 2):**
   - Replaying normal-menu matches for Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`) through the native player confirms via the YM2610 key-on trace that **every single stock Base Game sound key-on** (including stage music, UI cues, `READY` and `GO`) matches the unvoiced stock baseline frame-for-frame, with zero Route B key-ons and zero cut stock sounds.
   - Simultaneously, the Route F trace confirms `$E001` (Guile), `$E002` (Dhalsim — **exactly one unsplit 71-page trigger** during the intro, with no step-6 continuation), and `$E003` (Chun-Li) fire once on the active side within the `$0C0`/`$0370` intro window and finish cleanly.
   - Rendered mixed `.wav` output from the native player replay confirms non-silent Route F audio energy during the intro window above the stock-only baseline, proper stereo centering, and zero `int16_t` wrap-around anomalies.
3. **Channel Cut-Off, Concurrent SFX, and P1/P2 Independence (Seam 2):**
   - A scripted native player replay (including P1 vs. P2 imported pairings / mirror intros or controlled `$E000`–`$EFFE` triggers) proves that P1 and P2 play voices independently without cutting each other off, that re-triggering or cutting a fighter's `voice` stops only that fighter's prior voice while leaving concurrent `sfx` channels playing, and that audio reset silences active Route F channels immediately.
4. **Pre-fight Lifecycle Regressions & Owner Ear Proof:**
   - Existing Pre-fight & Intro visual/lifecycle checks (Order Select leader assignment, HUD name plates, reserve standby/jump-out, and release from `$0C0` to `$000` on `GO`) continue to pass without regression.
   - Once automated checks are green and no parallel ticket holds `rehearsal`, repoint `Jogar-Ensaio.cmd` to the migrated candidate so the owner approves Guile, unsplit Dhalsim, and Chun-Li by ear alongside stock music and announcer.

### Prior Art
- Reuses the native replay runner (`run_native`), memory probe (`KOF2003_NATIVE_PROBE`), and YM2610 register-write key-on tracer (`KOF2003_YM_TRACE`) established during the Pre-fight & Intro Import Stage.
- Follows the hash-verified, `private/`-only runtime preparation pattern established by the existing monitor and YM trace hook installers.

---

## Out of Scope

1. **Importing Combat-Stage Voices and SFX Now:** Research 06 inventoried all 97 sample ranges for the trio across every Import Stage, and Route F provides full capacity for all of them (`$E001`–`$EFFE`), but each stage's own voices and effects (hit/KO/dizzy reactions, normals, throws, specials/projectiles, supers/Leader Supers, Multi-Shift, victory) enter inside its respective Import Stage rather than ahead of time.
2. **Standing Idle Parity Fixes (Import Stage 3):** Fixing Guile's standing-idle pose count and post-switch idle continuity belongs to the Standing Idle specification (donor standing scripts have no character-specific sounds).
3. **Custom Rival Intros & Dialogue Balloons:** Character-pair rival intros remain out of scope, just as in Pre-fight & Intro.
4. **Audio Route E (Hardware V-ROM Window Banking) & Z80 Driver Rewrites:** Permanently superseded by ADR 0008.
5. **Guile's Legacy V-Tail Voices (`$FFC000`–`$FFCF00`):** Already retired as historical artifacts of the superseded first prototype; not carried in the clean trio candidate.

---

## Further Notes

- **Architectural Authority:** Governed by [ADR 0004](../../adr/0004-hybrid-rom-data-and-native-c-hooks.md), [ADR 0005](../../adr/0005-curated-tier-and-template-free-architecture.md), and [ADR 0008](../../adr/0008-native-audio-route-for-imported-fighters.md), and synthesized from Wayfinder tickets [09](../../wayfinder/special-ops-trio/tickets/09-trio-sound-route.md) and [15](../../wayfinder/special-ops-trio/tickets/15-native-audio-route-f.md) of the [Special Operations trio map](../../wayfinder/special-ops-trio/map.md).
- **Shared Resources (`touches:`):** Implementation tickets generated by `/to-tickets` will declare fine-grained `touches:` (`import-tools`, `program-rom`, `sound-rom`, `rehearsal`, `docs`) per `docs/agents/parallel-work.md` so non-overlapping work can coordinate safely across worktrees.
- **Stage Counts:** Every implementation ticket must record its four metrics (`T / E / R / I`: tests written, edits after first green, owner rejections, facts left inferred) in its closing resolution and in `docs/playbooks/stage-counts.md`.

---

## Português (Brasil)

### Declaração do Problema

Todo Personagem Importado trazido do SVC Chaos (Jogo doador) para o KOF 2003 (Jogo base) precisa tocar suas vozes próprias e efeitos sonoros exclusivos em cada Etapa de importação, sem corromper nem sacrificar nenhuma música, fala do narrador, som de menu ou efeito de combate original do Jogo base.

O plano anterior da Rota B partia da premissa de que 6.441 páginas sem referência na memória de amostras do Jogo base estavam livres. A verificação provou que uma décima tabela no driver de som do Jogo base toca ativamente 6.172 dessas páginas; sobram apenas 269 páginas espalhadas em 7 trechos descontínuos fora dos descritores habilitados, e mesmo essas 269 páginas dependem de uma hipótese não provada (Condição S: nenhuma sequência acionar linhas desabilitadas de preenchimento ADPCM-B). Como o maior trecho seguro tem apenas 58 páginas, o cântico de intro de 71 páginas do Dhalsim já precisou ser partido em dois trechos descontínuos e dois passos de animação no candidato de Pré-luta e Intro. Ao mesmo tempo, só o trio Operações Especiais exige 97 faixas próprias (2.360 páginas) e 97 das 111 linhas livres do driver de som, deixando apenas 14 linhas para a segunda Rodada de importação (Shotos, que precisa de 118 faixas) e mantendo as restrições de bytes de argumento da NMI do Z80 (`$00`, `$01`, `$03`) como armadilha recorrente.

Manter os Personagens Importados no caminho de som original de hardware obrigaria a cortar vozes (Vozes pendentes), mutilar sons originais do Jogo base ou fazer alterações frágeis em várias camadas do chip/driver sem eliminar o teto de 111 linhas. Antes de avançar para a Etapa de importação de Postura Parada, o projeto precisa de um caminho definitivo e sem concessões para o áudio dos importados e deve aposentar os remendos provisórios da Rota B no candidato cumulativo do Ensaio.

---

### Solução

Construir a **Rota de áudio nativa (Rota F)** diretamente no player nativo de PC (conforme as ADRs 0004, 0005 e 0008) e migrar agora mesmo para ela as três vozes de intro aprovadas do trio Operações Especiais:

1. **Despacho por Faixa Livre de Palavras de Som via Gancho Nativo de Despacho:** Reservar a faixa livre de 16 bits `$E000`–`$EFFE` para a Rota F. Interceptar a rotina central de pedidos de som do 68000 no Jogo base (`$016A70`) com um Gancho nativo de despacho: palavras originais do Jogo base seguem intactas para a fila original do Z80/YM2610, enquanto palavras da Rota F identificam o lado dono (P1, P2 ou global) e disparam a reprodução diretamente em C, ao lado de uma API direta em C para futuras máquinas de estado de combate.
2. **Pacote Privado Autocontido em ADPCM-A e Manifesto Declarativo no Git:** Versionar no git apenas um manifesto declarativo de metadados (ID da Rota F, slot do lutador, papel, categoria `voice`/`sfx`, deslocamento no Jogo doador, tamanho em bytes, hash SHA-256, endereço do descritor M1 do Jogo doador e ajuste opcional de ganho). Na preparação do candidato, uma ferramenta determinística valida os dumps privados do dono e grava um pacote binário autocontido dentro da pasta `roms/` privada do candidato com os bytes ADPCM-A originais verificados e metadados de atenuação.
3. **Decodificação Nativa Sincronizada no Relógio, Mixagem Protegida e Regras de Canais:** Decodificar o ADPCM-A em tempo real em C na taxa nativa de 18.518,5 Hz (repetição inteira exata `1:3` para o fluxo de 55.555,5 Hz do YM2610), usando o byte de atenuação original do descritor do Jogo doador centralizado no estéreo e somando no buffer estéreo com saturação em `int16_t` contra estouro/clipping. Aplicar 1 canal de voz por lutador (nova voz ou corte por golpe recebido/nocaute interrompe imediatamente a voz anterior daquele mesmo lutador) mais canais concorrentes separados de `sfx`, com independência total entre P1 e P2 e sincronia exata em pausa, avanço quadro a quadro e reset.
4. **Migração das Intros do Trio e Restauração 100% Original do Som do Jogo Base:** Migrar Guile (`$30`, `+10`, 29 páginas → `$E001`), Dhalsim (`$31`, `+8`, **restaurada como uma única amostra inteira de 71 páginas** no passo de exibição 1 → `$E002`) e Chun-Li (`$32`, `+9`, 31 páginas → `$E003`) para fora da Rota B, aposentar a Rota B no pipeline do trio, devolver as imagens de memória de amostras e driver de som do Jogo base aos hashes SHA-256 100% originais, atualizar a documentação/declarações de Pré-luta e Intro e verificar o novo candidato cumulativo do Ensaio por testes automáticos e pelo ouvido do dono.

---

### Histórias de Usuário

1. Como jogador, quero ouvir com clareza a voz autêntica de entrada de round do Guile do Jogo doador durante sua pose inicial, para que sua apresentação seja fiel ao SVC Chaos.
2. Como jogador, quero ouvir a voz completa de 71 páginas do Dhalsim a partir de um único disparo contínuo enquanto ele levita até o chão, para que seu cântico não dependa de divisão em duas partes entre passos da animação.
3. Como jogador, quero ouvir a voz autêntica de entrada de round da Chun-Li durante sua saudação marcial, para que sua abertura clássica mantenha toda a personalidade.
4. Como jogador, quero que as vozes dos três Personagens Importados soem naturais em timbre e volume junto à música do cenário e às chamadas do locutor como `READY` e `GO` do Jogo base, para que o som importado e o original formem um conjunto integrado.
5. Como jogador, quero que todos os lutadores originais, músicas de cenário, sons de menu, falas do narrador e efeitos compartilhados de combate do Jogo base continuem 100% intactos, para que incluir Personagens Importados jamais degrade o áudio original.
6. Como jogador em partida, quero que uma nova fala ou reação de dor/nocaute do meu Personagem Importado corte imediatamente qualquer fala anterior ainda tocando daquele mesmo lutador, para que ele nunca fale por cima de si mesmo.
7. Como jogador, quero que os efeitos sonoros exclusivos de um Personagem Importado (como sons de projéteis ou aura nas próximas Etapas de importação) toquem ao mesmo tempo que a voz dele sem cortá-la, para que os golpes soem completos.
8. Como jogador numa luta P1 vs. P2 (inclusive lutas espelho com o mesmo Personagem Importado dos dois lados), quero que os canais de voz e de efeitos de P1 funcionem de forma independente dos de P2, para que as ações de um jogador nunca silenciem o áudio do outro.
9. Como jogador, quero que picos de volume somando o sintetizador do Jogo base e a Rota de áudio nativa sofram limitação limpa (clamping) em vez de estourar o sinal, para que vozes, música e impactos simultâneos nunca gerem chiado ou distorção digital.
10. Como jogador, quero que pausar, despausar, avançar quadro a quadro ou reiniciar o player nativo no PC pause, avance ou silencie a Rota de áudio nativa no exato mesmo compasso da música e dos efeitos do Jogo base, para que o áudio nunca atrase nem continue tocando com o jogo pausado.
11. Como dono do projeto, quero zero bytes de áudio ou dados de ROM dos jogos salvos no git, mantendo no repositório apenas metadados declarativos (IDs, deslocamentos, tamanhos, endereços de descritor e hashes SHA-256), para cumprir rigorosamente a regra de repositório limpo.
12. Como dono do projeto, quero que cada candidato preparado carregue um pacote privado de áudio autocontido dentro de sua própria pasta privada de ROMs, para que abrir um candidato não dependa de caminhos externos de dumps na hora de jogar.
13. Como dono do projeto, quero que as ROMs de amostras e o driver de som Z80 do Jogo base no candidato do Ensaio batam byte a byte com os hashes SHA-256 100% originais, eliminando de vez a exposição à Condição S e os limites das tabelas de hardware.
14. Como dono do projeto, quero um campo opcional de ajuste fino de ganho por amostra no manifesto declarativo, mantendo por padrão o byte exato de atenuação do Jogo doador, para poder retocar declarativamente qualquer som que pareça alto ou baixo demais no teste de ouvido sem alterar código.
15. Como dono do projeto, quero que replays automatizados comprovem que os disparos do YM2610 original não mudaram, que os gatilhos da Rota F disparam nos quadros e IDs exatos e que o áudio mixado renderizado não é mudo nem estoura, antes de eu abrir o atalho do Ensaio para aprovar de ouvido.
16. Como dono do projeto, quero que o atalho do Ensaio na raiz do repositório abra o candidato cumulativo migrado após a verificação (respeitando eventuais travas de trabalho paralelo), para eu ouvir Guile, Dhalsim e Chun-Li em partida real com dois cliques.
17. Como futuro implementador das próximas Etapas de importação (movimentação, normais, reações, arremessos, especiais, supers, sistemas KOF, vitória) e das próximas Rodadas de importação (a começar pelos Shotos), quero até 4.094 IDs endereçáveis (`$E001`–`$EFFE`) acionáveis tanto por palavras de som do 68000 quanto diretamente por ganchos nativos em C, para que 100% dos sons próprios de cada Personagem Importado caibam sem teto de linhas ou páginas.
18. Como futuro implementador, quero o Roteiro da etapa de Pré-luta e Intro, a skill da etapa, as Declarações dos lutadores e o registro de contagens atualizados com a Rota F e a aposentadoria da Rota B, para que a segunda Rodada de importação já siga o procedimento limpo desde o início.

---

### Decisões de Implementação

1. **Faixa de Palavras de Som e Gancho Nativo de Despacho:**
   - Todos os comandos de som de scripts de passos do Jogo base (opcode `0xFC` / bit 7 de `control_b` via `$00737A`) e buscas em tabelas de situação (`$018E6E`) convergem em `$016A70` com a palavra de 16 bits em `D0.w`. Palavras originais ocupam `$0000`–`$7FFF` (via `$016B02`), e `$FFFF` é o sentinela de fim de lista.
   - A Rota F reserva a faixa livre **`$E000`–`$EFFE`** (`$E000` como no-op; `$E001`–`$EFFE` = 4.094 IDs de amostras, `sample_id = sound_word & 0x0FFF`).
   - Um Gancho nativo de despacho em `$016A70` inspeciona `D0.w`: qualquer palavra fora de `$E000`–`$EFFE` segue intacta para a `$016A70` original (zero interferência na fila `$320000` do Z80/YM2610); palavras em `$E000`–`$EFFE` identificam o lado dono pelo registrador `A4` (`$101080`–`$10197F` → P1; `$101980`–`$10227F` → P2; demais endereços → global), acionam `play(sample_id, owner)` em C quando `sample_id != 0` e retornam imediatamente com `RTS`. Máquinas de estado futuras em C chamam a mesma API diretamente (`play` / `cut_voice`).
2. **Manifesto Declarativo e Pacote Privado Autocontido:**
   - O git versiona apenas metadados declarativos (`sample_id`, `slot`, `fighter`, `role`, `category` `voice`/`sfx`, deslocamento e tamanho em bytes alinhados a páginas de 256 B na V1 do Jogo doador, `sha256`, endereço do descritor de 6 bytes na M1 do Jogo doador e `gain_trim_db` opcional com padrão `0.0`).
   - Na preparação, uma ferramenta determinística exige que entradas e saídas estejam dentro de `private/`, confere os hashes SHA-256 e a coerência dos descritores M1 do Jogo doador e grava o pacote binário autocontido dentro da pasta `roms/` privada do candidato, contendo cabeçalho versionado, tabela de entradas e os bytes ADPCM-A brutos verificados. Duas execuções geram arquivos idênticos byte a byte; se o pacote não existir num build 100% original sem importados, a Rota F permanece inerte.
3. **Decodificação ADPCM-A em Tempo Real, Mixagem Sincronizada e Regras de Canais:**
   - Decodificação ADPCM-A fiel ao YM2610 em C a `18.518,5 Hz` (cada amostra decodificada repetida por **exatas 3 amostras** do fluxo de `55.555 Hz` do YM2610), partindo do estado inicial (`acc = 0`, `step_index = 0`).
   - Volume fiel ao byte de atenuação `row[5]` do descritor M1 do Jogo doador (mais `gain_trim_db` opcional), centralizado em estéreo (`L = R`), somado ao buffer estéreo logo após a síntese do YM2610 com saturação independente em `[-32768, +32767]`. Pausa, avanço por quadro e reset de áudio acompanham o YM2610 amostra por amostra.
   - **1 canal de voz por lado (`P1_voice`, `P2_voice`, mais 1 `Global_voice`)** com corte imediato ao iniciar nova voz do mesmo lado ou chamar `cut_voice(owner)`, **mais pool concorrente de `sfx`** (mínimo de 4 canais por lado / 8 no total) para que efeitos próprios toquem junto com a voz, mantendo P1 e P2 totalmente independentes.
4. **Migração das 3 Intros do Trio e Aposentadoria da Rota B:**
   - Declarar `$E001` para Guile (`$30`, `+10`, 29 páginas, 7.424 B), `$E002` para Dhalsim (`$31`, `+8`, **71 páginas inteiras sem divisão**, 18.176 B, disparo único no passo 1 removendo a divisão 15+56 e a continuação no passo 6) e `$E003` para Chun-Li (`$32`, `+9`, 31 páginas, 7.936 B).
   - Atualizar as declarações de intro do trio para emitir `$E001`–`$E003`, remover o instalador da Rota B do pipeline do trio e confirmar que `271-v1c.v1`, `271-v2c.v2`, `271-m1.m1` e a tabela `$016CC2` voltam ao estado 100% original do Jogo base.
   - Incluir rastro opcional de eventos da Rota F e gravação opcional de `.wav` privado em replays sem janela para verificação automática, além de atualizar as Declarações dos lutadores, o Roteiro da etapa de Pré-luta e Intro, a skill da etapa e o livro-caixa de contagens.

---

### Decisões de Testes

- Conforme escolha do dono, **os testes concentram-se exclusivamente nas duas costuras externas mais altas** (sem arnês separado de testes unitários para a biblioteca C):
  1. **Costura de Preparação e Imagem do Candidato (CLI Python):** Testes rápidos e determinísticos com amostras ADPCM-A sintéticas (sem dados dos jogos) e com os dumps privados do dono, validando reprodutibilidade byte a byte do pacote, recusa de hashes inválidos ou caminhos fora de `private/`, tabela `$016CC2` intocada e hashes SHA-256 100% originais nas ROMs V1, V2 e M1 do Jogo base no candidato montado.
  2. **Costura de Replay Completo no Player Nativo (Execução Ponta a Ponta):** Todo o comportamento em C (gancho em `$016A70`, passagem intacta de sons originais, decodificação ADPCM-A, razão `1:3` a `55.555 Hz`, atenuação/ganho, proteção contra estouro `int16_t`, corte de voz do próprio lutador, convivência com `sfx`, independência P1/P2 e reset) é provado rodando replays roteirizados no próprio player nativo compilado e conferindo o rastro do YM2610 (100% idêntico à base sem vozes, com as chamadas `READY` e `GO` nos mesmos quadros), o rastro da Rota F (incluindo o disparo único de 71 páginas do Dhalsim) e métricas do `.wav` mixado (energia não-muda na janela da intro, centro estéreo e zero estouro), seguidos pelas regressões visuais/ciclo de vida da Pré-luta e pelo aceite de ouvido do dono via `Jogar-Ensaio.cmd`.

---

### Fora do Escopo

1. **Importação imediata das vozes e efeitos das etapas de combate:** A Rota F já deixa capacidade para todas as 97 faixas do trio, mas cada som de combate entra dentro da sua respectiva Etapa de importação.
2. **Ajustes de paridade da Postura Parada (Etapa de importação 3):** Pertencem à especificação própria da Postura Parada (que não tem sons próprios no Jogo doador).
3. **Intros especiais de rivais e balões de diálogo.**
4. **Rota de áudio E (troca de janelas de V-ROM) e alterações no driver Z80:** Superadas em definitivo pela ADR 0008.
5. **Duas vozes legadas do Guile na cauda da V (`$FFC000`–`$FFCF00`):** Já arquivadas como histórico do primeiro protótipo superado.

---

### Notas Adicionais

- Governada pelas [ADR 0004](../../adr/0004-hybrid-rom-data-and-native-c-hooks.md), [ADR 0005](../../adr/0005-curated-tier-and-template-free-architecture.md) e [ADR 0008](../../adr/0008-native-audio-route-for-imported-fighters.md), a partir dos tickets [09](../../wayfinder/special-ops-trio/tickets/09-trio-sound-route.md) e [15](../../wayfinder/special-ops-trio/tickets/15-native-audio-route-f.md) do [mapa do trio Operações Especiais](../../wayfinder/special-ops-trio/map.md).
- Os tickets de implementação gerados no `/to-tickets` declararão `touches:` granulares (`import-tools`, `program-rom`, `sound-rom`, `rehearsal`, `docs`) e registrarão as quatro contagens (`T / E / R / I`) no fechamento e em `docs/playbooks/stage-counts.md`.
