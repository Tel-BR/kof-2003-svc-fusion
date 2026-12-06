---
title: "Standing, crouching and air hit reactions"
triage: ready-for-agent
status: open
assignee:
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

- [ ] Red first: the `hit` scenario changes from the guard outcome to the measured reaction, and new scenarios cover crouching and air hits, for each fighter on both sides.
- [ ] Each reaction state, including `$0F0`/`$0FE` where research 16 saw them, uses `VERIFIED` animations and measured hitstun and pushback. It ends in the same next state as stock KOF 2003, with hitstop and lock flags cleared.
- [ ] A lethal hit still leads to the KO path of tickets 01 and 02.
- [ ] Hit voices play through Route F, verified one reaction at a time.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: side-by-side clips of standing, crouching and air reactions and their recovery, plus play in Rehearsal. Clips are kept under `private/`.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Teste vermelho primeiro: o cenário `hit` troca o resultado da guarda pela reação medida, e novos cenários cobrem golpes recebidos agachado e no ar, para cada lutador nos dois lados._
- _[ ] Cada estado de reação, inclusive `$0F0`/`$0FE`, usa animações `VERIFIED` e atordoamento e empurrão medidos, e termina no mesmo estado seguinte do KOF 2003 original, com hitstop e travas limpos._
- _[ ] O golpe fatal continua levando ao KO dos tickets 01 e 02._
- _[ ] Vozes de apanhar pela Rota F, verificadas uma reação por vez._
- _[ ] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: clipes lado a lado das reações em pé, agachado e no ar com a recuperação, e jogar no Ensaio. Clipes em `private/`._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-03 — Owner decision & KOF 2003 DOWN/hit-voice routing (from ticket 01)

- **Owner decision (2026-12-03):** During Rehearsal proof of ticket 01, the owner observed that stock KOF 2003 fighters do **not** emit a KO scream on `DOWN` (teammate still alive). MAME 0.289 + `$018B32`/`$018B7A`/`$019402`/`$0194E8` confirmed that on both normal hits and `DOWN`, `$0416AE` dispatches `$3005`/`$3006` → `$3103`/`$3104` (short hit/damage voice via `$018E6E`, whose stock table stops at ID `$24`), while the KO scream (`$3106`) only fires on a round-ending final K.O.
- **Responsibility assigned to ticket 07:** By owner direction, ticket 01 removed the KO scream from `$19E` and relocated the 16-row `$3100..$310F` universal voice table (`match_install.VOICE_TABLE_DEST = $0BA300`, `sound.universal_voices`), wiring `$3106`/`$310F` for final `K.O.`. **Ticket 07 owns extracting the trio's short SVC hit-reaction voices through Route F and declaring rows `2`/`3`/`4` (`$3102`–`$3104`) in `sound.universal_voices`**, which will cover both regular hit reactions and the short damage grunt heard on `DOWN`.

_PT-BR: **Decisão do dono (03/12/2026):** na prova do Ensaio do ticket 01, o dono notou que os lutadores originais do KOF 2003 não dão o grito de KO ao sofrer `DOWN` (com parceiro vivo), apenas no `K.O.` final. O ticket 01 removeu o som de `$19E` e já realocou a tabela universal de 16 vozes `$3100..$310F` em `match_install.py` (`$0BA300`, campo `sound.universal_voices`), ligando `$3106`/`$310F` para o `K.O.` final. Por decisão do dono, **o ticket 07 assume a responsabilidade de extrair as vozes/grunhidos curtos de apanhar do SVC na Rota F e preencher as linhas `2`/`3`/`4` (`$3102`–`$3104`) em `sound.universal_voices`**, cobrindo tanto as reações de golpe quanto o som curto de `DOWN`._

### 2026-12-06 — Aerial normals baseline from ticket 06

Start from `private/work/basic-combat-aerial/cand-aerial` (`271-pd.bin` SHA-256 `7f6cd6c67a11e697ef7729ae72a69581eda70c01f91ba47b0c9b8212eab7922d`, `route-f.bin` SHA-256 `fa3cb048ac58923665c8b2a80f18e92ccf6eac4d741cfbf8df51b1988fa76eeb`, 20/20 ROM hashes identical across two builds, `trio_fault_replay` `675/675 PASS`, `pytest` `922 passed`). All 12 ground normals (`$040..$04B`) and all 12 aerial normals (`$04C..$057`, 72 actions per fighter) are now verified and available as stimuli; `normal_attacks.slot_rows()` populates all 24 attack indices (`0..23`) and leaves the defence bytes zeroed for ticket 07 to populate when reactions are adapted. None of ticket 07's acceptance criteria is met yet.

_PT-BR: Parta de `private/work/basic-combat-aerial/cand-aerial` (20/20 hashes iguais, `trio_fault_replay` `675/675 PASS`, `pytest` `922 aprovados`). Todos os 12 normais de chão (`$040..$04B`) e os 12 normais aéreos (`$04C..$057`, 72 ações por lutador) estão verificados e disponíveis como estímulos; `normal_attacks.slot_rows()` preenche os 24 índices de ataque (`0..23`) e deixa os bytes de defesa zerados para o ticket 07 preencher ao adaptar as reações. Nenhum critério do ticket 07 foi cumprido ainda._
