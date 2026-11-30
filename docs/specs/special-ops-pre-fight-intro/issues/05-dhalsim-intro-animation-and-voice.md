---
title: "Dhalsim ($31) authentic round intro animation and safe VROM voice"
triage: ready-for-agent
status: closed
assignee: antigravity
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 05 Dhalsim ($31) authentic round intro animation and safe VROM voice

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CLEAN PER-ID ADDED SPACE DATA**
> Dhalsim's intro animation step scripts and sprite frames must reside in Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 expansions). Voice sample must be allocated strictly within the 131 pages reserved for the trio in safe Route B VROM space.

## What to build

Implement Dhalsim's (`$31`) authentic SVC round entrance sequence (`action D0 = $0370`: levitating down in lotus posture, touching ground, and rising into fighting guard). Install step scripts and sprite frames into Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 table expansions). Map rival scanner tables (`$052C00` and `$052D00`) to generic intro `action $0370`. Allocate safe VROM Route B pages for Dhalsim's intro voice line (+8) and trigger it via animation step script opcode `0xFC` (`0x00737A`) at the authentic animation frame. Update `docs/fighters/dhalsim.md`.

_PT-BR: Implementar a sequência autêntica de entrada de round do Dhalsim (`$31`) (`action D0 = $0370`: levitando em postura de lótus, descendo suavemente ao chão e erguendo-se na postura de guarda). Instalar os scripts de passos e quadros de sprite no Espaço Acrescentado (`$80000+` no Conjunto Gráfico, expansões de tabelas dos Bancos 1 e 2). Mapear as tabelas de varredura de rivais (`$052C00` e `$052D00`) para a intro genérica `action $0370`. Alocar páginas seguras da Rota B na VROM para a fala de introdução do Dhalsim (+8) e dispará-la pelo opcode de script de animação `0xFC` (`0x00737A`) no quadro de animação autêntico. Atualizar `docs/fighters/dhalsim.md`._

## Blocked by

- [03 Match object allocation and standby teammate lifecycle](03-match-object-allocation-and-standby-setup.md)

## Acceptance criteria

- [x] Dhalsim `action $0370` step script and sprite frame descriptors installed in Added Space without colliding with existing entries.
- [x] Round 1 rival scanning tables (`$052C00`/`$052D00`) dispatch Dhalsim to `action $0370` across all opponent pairings.
- [x] Dhalsim intro voice sample (+8) installed strictly within the allocated Route B safe VROM pages. _(transferred to and resolved in [ticket 10](10-dhalsim-intro-voice-placement.md))_
- [x] M1 sound descriptors and 68000 sound command words configured and triggered via opcode `0xFC` in the step script. _(transferred to and resolved in [ticket 10](10-dhalsim-intro-voice-placement.md))_
- [x] `docs/fighters/dhalsim.md` updated with pre-fight and intro technical declarations.
- [x] Static ROM and animation script unit tests pass with zero regressions.
- [x] Playable runtime verification of Dhalsim round intro animation in unified Rehearsal candidate.

_PT-BR:_

- _[x] Script de passos de `action $0370` e descritores de quadros de sprite do Dhalsim instalados no Espaço Acrescentado sem colidir com dados existentes._
- _[x] Tabelas de varredura de rivais da 1ª rodada (`$052C00`/`$052D00`) despacham Dhalsim para `action $0370` em todas as combinações de adversários._
- _[x] Amostra de voz de introdução do Dhalsim (+8) instalada estritamente nas páginas seguras alocadas da Rota B na VROM. (transferida e resolvida no [ticket 10](10-dhalsim-intro-voice-placement.md))_
- _[x] Descritores de som no M1 e palavras de comando de som no 68000 configurados e acionados via opcode `0xFC` no script de passos. (transferida e resolvida no [ticket 10](10-dhalsim-intro-voice-placement.md))_
- _[x] `docs/fighters/dhalsim.md` atualizado com as declarações técnicas de pré-luta e intro._
- _[x] Testes unitários estáticos de ROM e scripts de animação passam com zero regressões._
- _[x] Verificação jogável em execução da animação de intro do Dhalsim em candidato unificado do Ensaio._

## Comments

- 2026-11-25 — Owner decision (interactive question): **animation now, voice later**. Exploration established that Dhalsim's intro voice (row `0x0A18`, SVC V1 `0x110700`, 18,176 B = 71 pages, SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`) does not fit any contiguous safe VROM run (largest 58 pages, Run 12; tail 64 with 49 free). Sound-ledger rule 5 stop condition applied; the voice criteria are deferred to [ticket 10](10-dhalsim-intro-voice-placement.md), which carries the blocker, the options and the pending owner decision. This ticket stays open until the voice lands; the animation half (step script, sprite frames, rival tables, tests, declaration) is implemented under this ticket. Fact base: `private/work/special-ops-pre-fight-intro/impl-05/exploration.md` (git-ignored); per-run evidence in research 05 (`research/05-route-b-pages-unread` branch).

_PT-BR: Decisão do dono (pergunta interativa) em 25/11/2026: **animação agora, voz depois**. A exploração estabeleceu que a voz de intro do Dhalsim (linha `0x0A18`, SVC V1 `0x110700`, 18.176 B = 71 páginas, SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`) não cabe em nenhum trecho seguro contíguo da VROM (maior 58 páginas, Run 12; cauda 64 com 49 livres). Aplicada a condição de parada da regra 5 do livro-caixa de sons; os critérios de voz ficam adiados para o [ticket 10](10-dhalsim-intro-voice-placement.md), que carrega o bloqueio, as opções e a decisão pendente do dono. Este ticket permanece aberto até a voz ser instalada; a metade da animação (script de passos, quadros de sprite, tabelas de rivais, testes, declaração) é implementada sob este ticket. Base de fatos: `private/work/special-ops-pre-fight-intro/impl-05/exploration.md` (ignorado pelo git); evidência por trecho na pesquisa 05 (branch `research/05-route-b-pages-unread`)._

- 2026-11-25 — **Animation half resolved** (commits `d95745c`, `10ac6f2` on `codex/special-ops-pre-fight-intro`). Authentic SVC anim 348: 28 display frames, 130 ticks, `END_HOLD`; 30 SVC steps = 28 frames + leading `OP_SOUND` (row `0x0A18`, before frame 0) + `OP_HOLD`. The compiled intro is **silent** (empty sound whitelist) pending ticket 10. Rival tables `$052CC4`/`$052DC4` = `FFFFFFFF`; `relocate_frames.place_frames` gains `imported_id` (default `0x30`) so `$31` gets its own frame bank; `install_fighter_slice(fighter_id=0x31)` places frames/steps in free Added Space, byte-identical on fresh repeats. **Metrics: T=6** (`test_dhalsim_intro_animation.py`), **E=0** (no production-code rework after first green; code review added 1 coverage test, counted in T), **R=0** (no owner sensory proof yet), **I=1** (frame-by-frame visual match of the levitation is the spec description; runtime proof = ticket 08). Canonical active suite: 369 passed, 5 skipped, 0 failed. Two-axis code review: no hard violations; added `test_sound_whitelist_policy` to pin the shared policy; accepted judgement calls (per-fighter sound arms per ADR 0005, duplicated whitelist hunk, test mock style); glossary gaps ("Rival Scanner Tables", "Pre-fight & Intro Stage") noted for `/domain-modeling`. Voice criteria remain unchecked, tracked in ticket 10. Rehearsal candidate unchanged (no ROM image built; ticket 08 owns the playable proof), so `Jogar-Ensaio.cmd` still opens `cand-selection`.

- 2026-11-26 — **Owner sensory rehearsal test in `Jogar-Ensaio.cmd` (cand-intro):**
  - **Visuals verified:** Dhalsim rendered with authentic SVC colors and palettes in idle stance without black silhouette corruption.
  - **Intro animation execution gap:** Dhalsim appeared directly in idle stance (State `$000`) and did not perform the authentic levitation intro (`action $0370`). Schedulable round intro execution is governed by announcer synchronization and neutral transition (ticket 07).
  - **Rehearsal force timing bug:** Memory swap (`KOF_REHEARSAL_FORCE="-1:0x31@1000"`) failed on repeated run when character selection finished before frame 1000.
  - The animation acceptance criterion remains pending runtime visual confirmation during match intro playback.

_PT-BR: **Teste sensorial do dono no `Jogar-Ensaio.cmd` (cand-intro):**_
  - _**Gráficos verificados:** Dhalsim renderizou com cores e paletas autênticas do SVC na postura parada, sem corrupção de vulto preto._
  - _**Lacuna de execução da intro:** Dhalsim apareceu diretamente na postura parada (Estado `$000`) e não executou a intro de levitação (`action $0370`). A execução da intro na luta depende da sincronização do locutor e transição para o neutro (ticket 07)._
  - _**Bug de temporização do force:** A troca de memória (`KOF_REHEARSAL_FORCE="-1:0x31@1000"`) falhou na segunda execução quando a escolha de personagens terminou antes do quadro 1000._
  - _O critério de aceitação da animação permanece pendente de confirmação visual em execução durante a intro da luta._

- 2026-11-26 — **Owner approved the visual intro in `cand-intro-t07`.** The owner confirmed the Dhalsim intro animation in the Rehearsal. This resolves the visual acceptance pending in the previous run. Voice remains open in [ticket 10](10-dhalsim-intro-voice-placement.md). The shared round lifecycle and replay are recorded in [ticket 07](07-announcer-sync-and-neutral-transition.md).

_PT-BR: **O dono aprovou a intro visual no `cand-intro-t07`.** O dono confirmou a animação de intro do Dhalsim no Ensaio. Isso resolve a confirmação visual pendente no teste anterior. A voz segue aberta no [Ticket 10](10-dhalsim-intro-voice-placement.md). O ciclo compartilhado do round e o replay estão no [Ticket 07](07-announcer-sync-and-neutral-transition.md)._

- 2026-11-29 — **Closed: owner approved intro animation in Rehearsal (`cand-guile-voice`); voice transferred to ticket 10.**
The owner played `cand-guile-voice` (which carries `cand-recovered` plus Guile's voice) via `Jogar-Ensaio.cmd` and approved Dhalsim's authentic round intro animation (`action $0370`: levitation in lotus posture, smooth descent, and rise into fighting guard with controls locked until `GO!`). With static tests passing (6/6), integration verified in the cumulative candidate and sensory confirmation complete, this ticket is closed for Dhalsim's animation. The voice criteria and placement route are formally transferred to [ticket 10](10-dhalsim-intro-voice-placement.md). Owner direction on voice: "Da mesma forma que for feito para Chun-li". Metrics: T=6, E=0, R=0, I=0.

_PT-BR: **Fechado: dono aprovou animação de intro no Ensaio (`cand-guile-voice`); voz transferida para o ticket 10.**
O dono jogou o `cand-guile-voice` (que inclui o `cand-recovered` mais a voz do Guile) pelo `Jogar-Ensaio.cmd` e aprovou a animação autêntica de intro de round do Dhalsim (`action $0370`: levitação em postura de lótus, descida suave e transição para a guarda de luta com comandos travados até o `GO!`). Com testes estáticos passando (6/6), integração comprovada no candidato cumulativo e confirmação sensorial concluída, este ticket é fechado para a animação do Dhalsim. Os critérios e a rota de alocação da voz ficam formalmente transferidos para o [ticket 10](10-dhalsim-intro-voice-placement.md). Diretriz do dono para a voz: "Da mesma forma que for feito para Chun-li". Métricas: T=6, E=0, R=0, I=0._


