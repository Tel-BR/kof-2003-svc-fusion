---
title: "Chun-Li's specials, aerial command attacks and stage approval"
triage: ready-for-agent
status: open
assignee: qwen
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 03 Chun-Li's specials, aerial command attacks and stage approval

[Parent specification](../spec.md) · Delivery 4 of 4, closes the stage

## What to build

When the player enters one of Chun-Li's special commands, Chun-Li performs the SVC move: Kikoken, her charge specials by Ash's rule and every other special in her SVC inventory, aerial ones included, on both sides. In the air, Youshi Ken (diagonal jump C,C) and Yousou Kyaku (down+B stomp) work as in SVC, including first C into the stomp and the follow-ups after the stomp hits, is blocked or misses (ADR 0003). Then the whole Specials and Projectiles stage is approved with the full battery and its records for the next Import Round.

Start from ticket 02's approved candidate. Moves are Fighter Declaration rows on top of the existing patterns. The aerial command attacks come here from [Basic Combat ticket 12](../../special-ops-basic-combat/issues/12-aerial-commands-and-throws.md); her neutral-hop adjustment and wall jump stay there.

_PT-BR: Quando o jogador faz um comando de especial da Chun-Li, ela executa o golpe do SVC: Kikoken, especiais de carga pela regra do Ash e todos os outros especiais do inventário, inclusive aéreos, nos dois lados. No ar, Youshi Ken (C,C no pulo diagonal) e Yousou Kyaku (pisada com baixo+B) funcionam como no SVC, inclusive a passagem do primeiro C para a pisada e as continuações quando a pisada acerta, é defendida ou erra (ADR 0003). Depois, a etapa inteira de especiais e projéteis é aprovada com a bateria completa e os registros para a próxima rodada de importação. Partir do candidato aprovado do ticket 02. Os ataques aéreos de comando vêm do ticket 12; o ajuste do hop neutro e o salto na parede ficam lá._

## Blocked by

- [02 Dhalsim's specials, aerial command attacks and Yoga Teleport](02-dhalsim-specials-aerial-commands-and-yoga-teleport.md)

## Acceptance criteria

- [ ] **One measurement pass.** A single MAME 0.289 capture of Chun-Li, both sides, records her whole special and aerial-command inventory and every value the build needs into one private record with verification labels. Supers and the Exceed are noted only if the same capture shows them.
- [ ] **Red first:** the specials runner gains one scenario per special, strength, aerial command attack and side, generated from the declaration rows, plus Kikoken clash controls with Kyo. They fail on ticket 02's candidate.
- [ ] Each special: KOF 2003 command reading, priority and charge (Ash's rule), SVC drawings, timing, boxes and trajectory, `VERIFIED` matrix rows with requesting SVC addresses. Kikoken spawn point and anchors match SVC frame by frame on both sides, and its interaction follows stock KOF 2003.
- [ ] Youshi Ken and Yousou Kyaku: input windows, jump eligibility and priority over ordinary aerial normals; first C into the stomp; follow-ups after hit, block and whiff, all as SVC data allows (ADR 0003).
- [ ] Damage by SVC's fraction; chip, gauge and properties as stock comparable specials; Route F cues one at a time; Chun-Li always returns to a controllable state, also with the CPU.
- [ ] Owner proof: one clip sheet with every move, then the owner plays Chun-Li in Rehearsal.
- [ ] **Full tier at stage approval:** every native battery, every Route F runtime test, `idle_proof`, `intro_proof` and the full suite green; two builds with 20 identical ROM hashes. The shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] The three Fighter Declarations record the verified specials, measurements, Route F sounds and their evidence.
- [ ] A Specials Stage Playbook with the canonical sections, including corrected facts and banned shortcuts found in tickets 01–03, and a stage skill with progressive disclosure and clickable `file://` links.
- [ ] The central stage counts ledger records this stage's T/E/R/I per fighter and for shared work, summed from the tickets' Resolutions, sourced for the Shotos round.
- [ ] The Special Operations trio map records the stage as complete and links the playbook, the skill and the ledger.
- [ ] **Ground command attacks** (direction + button), added by the owner on 2026-12-10: every one Chun-Li has in SVC, measured in this ticket's capture, with KOF 2003's reader and priority and SVC drawings, timing, boxes, movement and sound, a scenario and a clip each, built as in ticket 01.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] **Uma passada de medição** da Chun-Li nos dois lados, num registro privado com rótulos de verificação._
- _[ ] **Vermelho primeiro:** um cenário por especial, força, ataque aéreo de comando e lado, mais controles de choque com o Kyo; falham no candidato do ticket 02._
- _[ ] Cada especial com leitura, prioridade e carga do KOF 2003 e golpe do SVC; Kikoken com ponto de criação e âncoras do SVC e interação pelas regras do KOF 2003._
- _[ ] Youshi Ken e Yousou Kyaku com janelas, pulos permitidos, prioridade, passagem do C para a pisada e continuações conforme a ADR 0003._
- _[ ] Dano pela fração do SVC, raspão e barra como os originais, sons pela Rota F, volta ao controle também com a CPU._
- _[ ] Prova do dono: folha de clipes e depois o Ensaio com a Chun-Li._
- _[ ] **Nível completo no aceite da etapa:** todas as baterias, testes da Rota F, `idle_proof`, `intro_proof` e suíte completa verdes; 20 hashes iguais em duas montagens; atalho reapontado conforme o passo 5._
- _[ ] As três Declarações do lutador registram os especiais, medidas, sons e evidências._
- _[ ] Roteiro da etapa de especiais e skill da etapa (com links `file://` clicáveis)._
- _[ ] Livro central de contagens com o T/E/R/I da etapa por lutador e compartilhado._
- _[ ] Mapa do trio com a etapa concluída e links para roteiro, skill e livro._
- _[ ] **Golpes de comando no chão**, acrescentados pelo dono em 10/12/2026: todos os que Chun-Li tem no SVC, feitos como no ticket 01, cada um com cenário e clipe._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-10 — Early SVC measurement from ticket 01 (claude)

MAME 0.289, against an idle Guile: Kikoken is **half-circle back to forward** + A/C (not a charge move; the charge input gives normals), animations `$08C`/`$08D`. Damage 15 of 224 (A at 49 px) and 13 (C). Kikoken A did not reach an opponent 248 px away while C did: `HYPOTHESIS` that the weak version has a short range, a projectile shape the base does not have yet. Close heavy punch: 14 of 224.

_PT-BR: Medição antecipada no SVC: o Kikoken é meia-lua de trás para frente + A/C (não é de carga), animações `$08C`/`$08D`, dano 15 (A, de perto) e 13 (C) em 224. O fraco não alcançou o adversário a 248 px: hipótese de alcance curto, uma forma de projétil que a base ainda não tem._

### 2026-12-10 — Kikoken's vanishing effect and range (claude)

Owner (2026-12-10): each imported projectile brings its own vanishing frames from SVC; the shared impact spark stays KOF 2003's. Kikoken has its own (MAME 0.289, `VERIFIED RUNTIME`): a purple burst with a ring of particles, about 15 frames, on a hit and on a clash. It looks much like King's burst in KOF 2003; that is only a fallback if importing SVC's fails, and needs the owner's word. The short range noted above is confirmed: Kikoken A from the starting distance thins into a trail and ends short of the opponent. Capture: `private/work/special-ops-specials/measure/vanish_chunli.py`.

_PT-BR: O Kikoken tem o próprio sumiço (estouro roxo com anel, no acerto e no choque), a importar do SVC; o da King é só reserva, e depende do dono. Confirmado que o Kikoken fraco tem alcance curto: se desfaz antes de chegar ao adversário._

### 2026-12-10 — Ground command attacks in scope (claude)

Owner (2026-12-10): Chun-Li's ground command attacks belong to this ticket, besides the aerial ones. Inventory them in the same SVC capture.

_PT-BR: Os golpes de comando no chão também são deste ticket; levantar na mesma captura._

### 2026-12-11 — Two phases (ADR 0012) (claude)

This ticket runs in the two phases of [ADR 0012](../../../adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md). **High-reasoning phase:** the measurement pass, the inventory and every owner decision (Kikoken clash height, the Youshi Ken and Yousou Kyaku follow-ups), ending with a `Low-reasoning plan` comment here. Ticket 02's measurement tools (`private/work/special-ops-specials/measure/dhalsim/`) and its KOF 2003 reader facts are the starting point. **Low-reasoning phase:** declaration rows, red scenarios, installation, sounds, clips, the full tier, the playbook, skill and counts ledger from that plan.

_PT-BR: Este ticket roda nas duas fases da ADR 0012. **Raciocínio alto:** medição, inventário e todas as decisões do dono (altura de choque do Kikoken, continuações do Youshi Ken e do Yousou Kyaku), terminando com um comentário `Low-reasoning plan` aqui; as ferramentas de medição e os fatos do leitor do KOF do ticket 02 são o ponto de partida. **Raciocínio baixo:** linhas da declaração, cenários vermelhos, instalação, sons, clipes, nível completo, roteiro, skill e contagens, pelo plano._

### 2026-12-12 — Approved Dhalsim baseline from ticket 02 (codex)

Start from the owner-approved `private/work/special-ops-specials/cand-dhalsim-codex-flame-blast` on `impl/special-ops-specials-02` (implementation `a12d1b5`). Program SHA-256 `42f084f4120a289823b92fd3720f319340a9d0fe90ca51e10360825bd184c178`, Route F SHA-256 `0d7f57d2b8cb75b7821f7b76508859ba5896427fc67c2458d6ec6b72f42727d4`, 20/20 ROM hashes matched across two builds. The [ticket 02 resolution](02-dhalsim-specials-aerial-commands-and-yoga-teleport.md#resolution) records 104 passing Dhalsim replays, 20 passing Guile replays, and six pre-existing Yoga Fire rule failures with identical results on the prior build. Use these to distinguish regressions when running this ticket's full-stage tier. The native wait for an attached projectile's contact is already available in the compiler and runtime. This delivery did not complete any Chun-Li acceptance criteria.

_PT-BR: A base aprovada pelo dono para a Chun-Li é `cand-dhalsim-codex-flame-blast` na branch `impl/special-ops-specials-02` (implementação `a12d1b5`). A resolução do ticket 02 traz os hashes, os replays verdes e as seis falhas anteriores do Yoga Fire a comparar na bateria completa. A espera nativa pelo contato de um projétil preso ao lutador já está disponível._

### 2026-12-12 — High-reasoning phase opened: selection path and static inventory (qwen)

Owner merged `impl/special-ops-specials-02` into the current branch first (merge `d1fbfa4`), so the approved Dhalsim code is the starting point here. Claim: qwen.

- **P2 selection and entry (VERIFIED RUNTIME, owner's knowledge + HUD probes).** P2's default cursor is Ryu; one `down` selects Chun-Li, and one `left` from Guile also reaches her (owner). The mirror is proven by the round HUD: `cl-identify3-early` reads CHUN-LI vs CHUN-LI, both CHALLENGER, both idle. Working entry: `coin2` 1350, `start2` 1380, first P2 direction at **1560** (`p2down`), confirm `p2c` 1646 (`measure/chunli/pass.py`, `P2_CHUNLI`). Two traps cost probes: with the first P2 direction at 1600 the join is missed and the CPU takes the slot (`cl-identify` shows Iori CPU); and a select screen with a **single** portrait and name plate is P1's confirmed pick while the game waits for P2 — not a P2 hover (`cl-confirm-*`, CREDIT stays 01). The earlier claim in this comment that the old `P2_GUILE` path selects Chun-Li is **withdrawn**: `cl-identify2` HUD reads CHUN-LI vs GUILE, both CHALLENGER, so ticket 01/02's "against an idle Guile" stands. Grid facts: Guile = outer right column row 2, Chun-Li = inner right row 2, Terry = inner left row 2 (one more left crosses the centre).
- **Static inventory (VERIFIED STATIC, `measure/chunli/standing-eval.txt`, `helpers.txt`, `helpers2.txt`).** Evaluators: standing `$02148C`, crouching `$02169A`, jumping `$021796` (returns nothing; air cases under standing `+$E0` bit 1), throws `$021406`/`$021452`. A second evaluator `$021836` carries another set (Kikoken candidate `$04FA20`, gated by `+$E1` bit 5 while a projectile is out); which evaluator fires per command is for the runtime pass to settle. Special exits: `$04E3BE` (P), `$04EE2A` (P) / `$04E6FE` (K) sharing one motion byte, `$04E60C` (K), `$04E94E` (K), `$04E806` (K), plus `$04FA20` (P) and `$04FD96` (K) in `$021836`. Supers `$04EA56`/`$04EBA0` (and `$04FF34`/`$0500EE`/`$0503E4`), Exceed `$04EC94` (B+D) / `$04FB2A` (A+C): noted only. Ground command helpers: forward+B `$04F036`, forward+C `$050502`, forward+D `$04F09A`/`$05055C`, down-forward+B `$04F0FE`/`$050610`, down-forward+D `$04F168`, back+D `$0505B6`, and a no-flip direction+B helper `$1DDE8` → `$050670`. Aerial: down+B `$04F254` (height ≥ `$20`, Yousou Kyaku) and C-only `$04F4AA` (height ≥ `$30`, jump animations `$8/$9/$C/$D/$66/$68`, Youshi Ken).
- **Measurement pass running:** `measure/chunli/pass.py` (mirror, P2 = one `down`), 35 trials × both sides: every candidate motion (QCF/QCB/HCF/HCB/DP/RDP), both charges, B/D mash, ground commands, aerials and the Youshi Ken second-C / first-C-into-stomp windows. Analysis: `measure/chunli/analyze.py` → `report.txt`. Batch 2 adds the kick buttons on every motion, HCB+B/D, run commands and the aerial follow-up windows.
- **Owner decision (2026-12-12):** Kikoken clashes as a **mid** projectile, `clash_height` 32–96, like the approved Yoga Fire and Sonic Boom; the attack box stays SVC's.
- **Batch 1 facts (VR both sides).** Kikoken HCF+A/C: action handler `$04E448`, anims `$08C` 39f / `$08D` 55f; C projectile spawns +19 at dx+40 y68, 5 px/f, anim `$0A2`, hit 14/224 at +40; sounds 2435 (start), 2464 (spawn), 106+2450 (hit). Weak A: object at the spawn point, anim `$09C`, no travel in the logical x (HYPOTHESIS: drawn travel lives in the animation; settle with a frame-by-frame shot probe). Vanish (ticket 01 captures re-read): hit deletes the projectile and a burst object (`$019242`) plays `$002` ~13f; clash turns the projectile to `$092`; range end turns it to `$09C`. Charge down-up+B/D: handler `$04E9CA`, anims `$08E` 18 → `$08F` 29/89 → `$090` 11, travels +124/+204 px, 2 hits (10+5) / 6 hits (10,5,2,1,1,1), sounds 2437/2465/109/2450/161. Ground commands: f+B `$04F07E` `$086` 35f dx+32 hit 11; f+D `$04F0E2` `$087` 40f dx+32 hit 11; df+B `$04F14C` `$085` 35f hit 12 low; df+D `$04F1CA` `$083`15→`$084`22→`$09B`10, dx+88 hop y60, hit 11, landing 161. Aerials: Yousou Kyaku (neutral jump down+B) `$04F292` `$080` 21f + `$006` 4f, box 6–15; Youshi Ken (diagonal jump C) `$04F532` `$081` until landing, box 6–10, sounds 2417+206; C in a neutral jump and B in a diagonal jump are ordinary air normals (eligibility). HCB+A/C enters `$04EE64` `$09F` 25f with no box and no sound (the kick half of that motion is batch 2). No charge-back-forward special, no mash special: those inputs give normals.

_PT-BR: O dono mergeou a branch do ticket 02 antes (merge `d1fbfa4`); claim qwen. Entrada e seleção do P2 verificadas pelo HUD com a ajuda do dono: coin2+start2, primeira direção em 1560 (`down` a partir do Ryu = Chun-Li), confirmação `p2c` em 1646; espelho CHUN-LI vs CHUN-LI. Duas armadilhas: primeira direção em 1600 perde a entrada (CPU assume); retrato único na seleção é o P1 confirmado esperando o P2, não um hover do P2. A afirmação anterior de que o "P2 Guile" antigo selecionava a Chun-Li foi **retirada** (o HUD prova Guile). Inventário estático lido dos avaliadores `$02148C`/`$021836` (arquivos em `measure/chunli/`). Passada de medição: 35 trials nos dois lados, com todas as motions candidatas, cargas, mash, comandos de chão e aéreos._

### 2026-12-12 — Red first: 32/32 fail on ticket 02's candidate (qwen)

`chunli_round.SPECIALS` now carries 9 rows / 14 strengths generated from the measurement record; the runner
(`match.specials_replay --fighter 0x32`) gains one scenario per special, strength and side (28) plus four Kikoken
clash controls with stock Kyo (cross-motion: KOF 2003 has no half-circle projectile, so the control meets Kyo's
quarter-circle fireball). All 32 fail on `cand-dhalsim-codex-flame-blast`: the 28 with "no $0xx within 6 frames of
the button" (the states are not installed; the inputs produce jumps/normals instead), the 4 clashes with "one of the
two projectiles never appeared". Evidence: `private/work/special-ops-specials/red-chunli-final.log` (first attempt
`red-chunli.log` had two Youshi Ken cases crashing on a literal `up+forward` input key; fixed in `motion_lines`,
re-run clean in `red-chunli-youshi`, then the whole battery in `red-chunli-final`). Runner additions: `aerial_jump`
(diagonal jump for Youshi Ken), the `button` motion, per-strength `projectile_spawn`, and `assess_kyo_clash`.
Unit tests of the touched modules: 61 passed (`test_specials_replay`, `test_special_records`, `test_special_moves`).

_PT-BR: 32/32 vermelhos no candidato do ticket 02: 28 cenários (um por especial, força e lado) falham pela ausência do estado declarado; 4 controles de choque do Kikoken com o Kyo falham porque o projétil importado não existe. Evidência em `red-chunli-final.log`; 61 testes de unidade verdes nos módulos tocados._

### 2026-12-12 — Low-reasoning plan (qwen, high-reasoning phase exit, ADR 0012)

Build from the record `private/work/special-ops-specials/measure/chunli/chunli-specials-record.md` (VR/VS/H labels,
runs `../runs/cl-*`, summaries `report.txt`). Do not reopen settled facts or the owner decisions below.

**Settled facts and decisions.** Inventory and every measured value: the record (Kikoken HCF+A/C `$04E3BE`; hop kick
HCB+B/D `$04E6FE`; spinning bird charge-down-up+B/D `$04E94E`; tenshokyaku DP+B/D `$04E806`; commands f+B/f+D/df+B/df+D
`$04F036/$04F09A/$04F0FE/$04F168`; Yousou Kyaku air down+B `$04F254`; Youshi Ken diagonal-jump C `$04F4AA` with the
second-C chain into the `$082` stomp; the silent HCB+P pose and the supers/Exceed are noted only). Owner: Kikoken
clashes mid 32-96; each imported projectile brings its own SVC vanish (ticket 01); damage keeps the SVC fraction
until ticket 04. Selection entry pattern and its two traps: record header. `$021836` is Guile's evaluator, not a
second Chun-Li set.

**Open points (H) and how to settle each, before installing the move it affects.**
1. Weak Kikoken drawn travel and anchors: logical x stays at the spawn (`cl-hcf-a-*`); run `pass.py hcf:a` with
   shots every 2 frames from +8 to +30 on both sides and read the drawn ball; the box frames 12-17 are already VR.
2. Tenshokyaku B damage: `dpclose:b` whiffed at a 70-frame walk-in; sweep the walk (40/55/70) like Dhalsim's `dfwalk`.
3. Stomp bounce follow-ups: `stomphit:b@8` then a second press (C, down+B) at +30/+40/+50 during `$09D`; record which
   commands the bounce accepts and where it returns to control.
4. Requesting SVC address of each first animation: `../dhalsim/evals.py dis <handler>` and find the `move.w #anim,
   $72(a4)`; write it into the matrix row and the declaration's `svc_request`.

**Order of build.** (1) Settle H1-H4. (2) Matrix rows to `VERIFIED` with requesting addresses; per-frame boxes and
cancel flags (`flags[1] & 0x04`) read by the compiler as for Guile/Dhalsim. (3) Install: `INSTALLED_SPECIALS` = all
nine names, `prepare(..., stock_specials=...)` as `dhalsim_round`; Route F cues one at a time (her rows 2435, 2437,
2438, 2452, 2416, 2417, 206 and spawn rows 2464, 2465, 2467, 2468; shared hit/landing cues stay stock), proven with
the Route F runtime tests. (4) New mechanisms, each called out here because the patterns cannot express them:
zero-speed dissipating projectile (weak Kikoken, trail `$09C`); per-outcome vanish (hit deletes the projectile and
spawns the `$019242` burst anim `$002` ~13f, clash turns it to `$092`, range end to `$09C`); contact hold on the hop
kick's active anim (6→13/11f on hit, reuse the flame hold mechanism); stomp hit bounce `$09D` 40-42f with a second
landing cue and its follow-up cancels; Youshi Ken hit hold (21→32f) and the second-C chain into the stomp (a
per-frame redirect gated on state `$07D`, like `CANCEL_REDIRECT`); diagonal-jump eligibility for the air C record
(gate on the jump state, as `run_record` gates on Run). (5) Scenarios: turn the 32 reds green; add the chain, the
bounce follow-ups and one cancel scenario per stomp outcome (hit/block/whiff); keep the Kyo clash controls and the
stock Ash/Kyo references. (6) Clips: one sheet with every move, both sides, boxes drawn, SVC beside the candidate;
then the owner plays Chun-Li in Rehearsal; repoint `Jogar-Ensaio.cmd` only as `parallel-work.md` step 5 allows.
(7) Full tier at stage approval: every native battery, every Route F runtime test, `idle_proof`, `intro_proof`, full
suite; two builds with 20 identical ROM hashes; compare the six pre-existing Yoga Fire rule failures (ticket 02
Resolution) with identical metrics to tell regressions apart. The full pytest suite on the merged branch already
carries **7 pre-existing failures** (comment below): fix or record each before approval, as the spec did for the
`cand-win` baseline. (8) Records: the three Fighter Declarations, the
Specials Stage Playbook (canonical sections plus corrected facts: the P2 entry traps, the Guile-evaluator
misattribution, the weak Kikoken's true range), the stage skill with progressive disclosure and `file://` links, the
central T/E/R/I ledger summed from the three Resolutions, and the trio map marking the stage complete.

**Checks and tiers.** Focused while iterating (the move's scenarios + matrix tests, one build); hand-off at the
owner proof (focused + one smoke per earlier behavior per fighter both sides + one Route F cue per stage + two
builds/20 hashes); full only at stage approval. `/code-review` runs in the low-reasoning phase before its commit.

**Session counts so far (lower bounds for the ledger).** T: 0 new pytest cases yet (the 32 reds are native runner
cases; 61 existing unit tests re-run green). E: 3 rework groups (P2 entry/selection harness, the `up+forward` input
key, the analyzer read race). R: 3 owner rounds (cursor path, P2 confirm, Kikoken clash height). I: 4 insights (P2
join window at 1560, single-portrait select screen, Guile-evaluator misattribution, weak Kikoken stationary).

_PT-BR: Plano da fase de raciocínio baixo: resolver os quatro pontos abertos com as sondagens nomeadas; matriz VERIFIED com endereços requerentes; instalar as nove linhas com sons pela Rota F um a um; construir os mecanismos novos nomeados (projétil parado que se desfaz, sumiço por resultado, segurar no acerto do hop kick, quique da pisada com continuações, segurar e encadeamento do Youshi Ken, elegibilidade do pulo diagonal); verdes nos 32 + cenários de cadeia/continuação/cancelamento; folha de clipes e Ensaio com o dono; nível completo no aceite da etapa com as seis falhas anteriores do Yoga Fire como comparação; declarações, roteiro, skill, livro-caixa e mapa. Contagens mínimas desta sessão: T0/E3/R3/I4._

### 2026-12-12 — Full suite: 7 pre-existing failures on the merged branch, not from this ticket (qwen)

`python -m pytest tools -q`: **7 failed, 1100 passed, 53 skipped** (`private/work/special-ops-specials/suite-high-phase.log`).
Attribution proven by stashing only this ticket's four tracked files and re-running the four failing test files:
the same 7 fail without this ticket's changes (`7 failed, 43 passed`). They are: `test_crop_adjuster` (victory
backdrop corner alpha; shift-click range keep), `test_dhalsim_round` and `test_guile_round` (normals now carry the
move-specific stretch/voice sounds tickets 01/02 added, while these tests still expect stock-only effects), and
`test_prepare_trio_route_f` (pack header expects 35 cues / 712 bytes, the merged manifest builds 44 / 892). The
stage-approval full tier must fix or record each of them, like the spec's `cand-win` baseline rule. This ticket's
own modules stay green: 61 passed in `test_specials_replay`, `test_special_records`, `test_special_moves`.

_PT-BR: Suíte completa: 7 falhas preexistentes na branch mergeada (crop adjuster, sons de movimento do Guile/Dhalsim, cabeçalho do pacote Rota F), provadas por stash apenas dos quatro arquivos deste ticket: as mesmas 7 falham sem ele. O nível completo do aceite deve corrigir ou registrar cada uma. Os módulos deste ticket seguem verdes (61)._

### 2026-12-12 — Low-reasoning phase stopped: back to high reasoning (claude)

**Why (ADR 0012): a fact contradicts the plan, and it needs a mechanism the plan did not foresee.** The Kikoken's
vanish is animation `$0A2` of SVC table `$25` (`$04E5C2`: `+$70` = `$25`, `+$72` = `$0A2`, `VERIFIED STATIC`), the
same purple burst on a hit and on a clash (shot sheets of ticket 01's captures, `VERIFIED RUNTIME`). The plan's
`$092` on a clash is the **Sonic Boom's** own vanish, seen on Guile's projectile in the same capture; `$002` of
`$019242` is not the Kikoken's burst (`HYPOTHESIS`: it is the hit spark). So there is no per-outcome vanish to
build, but the compiler only reads a fighter's own table (18): importing a table `$25` animation (11 frames, its
own records, tiles and probably palette) is new machinery. The owner's decision (SVC's own burst; King's only with
his word) stands.

**Settled in this phase** (record, section "Low-reasoning phase"; scripts `measure/chunli/probe_h*.py`, `table25.py`):

- Weak Kikoken (`VERIFIED RUNTIME`): the object never moves; the ball is drawn by `$09C` itself. Zero speed, play once.
- Tenshokyaku B: one hit of 17/224. In the declaration.
- Stomp bounce `$09D` (`VERIFIED RUNTIME`): B, C, D and down+B are accepted on the press frame: air normals `$05E`
  (B) and `$070` (D), Youshi Ken `$081` (C), Yousou Kyaku `$080` again (down+B); each lands and returns to idle.
- Requesting addresses of every first animation: in the declaration's `svc_request`.

**For the high-reasoning phase**, besides the vanish:

- How the bounce hands over to air normals and air commands from inside a special state (the plan names the
  follow-up cancels but not how KOF 2003 reads an air normal there).
- Values the existing patterns need and the plan does not list: `svc_attack_index` (`+$EF`) of every strength, and
  the arcs of tenshokyaku, hop kick and down-forward+D. Seen in the handlers, to be verified (`HYPOTHESIS`, params
  `+$50`/`+$58`/`+$5C`, 16.16): tenshokyaku B `$18000`/`$60000`/`$5000`, D `$28000`/`$88000`/`$6000`; hop kick
  `$A0000`/`$18000`/`$8000` (roles differ: `$A0000` is likely a slide speed); down-forward+D `$30000`/`$78000`/`$8000`.

Nothing was installed; the 32 scenarios stay red. The `assignee: qwen` of the high-reasoning phase is left as it was.

_PT-BR: A fase de raciocínio baixo parou (ADR 0012): o sumiço do Kikoken é a animação `$0A2` da tabela SVC `$25`
(estouro roxo, igual no acerto e no choque), e não o `$092` do plano, que é o sumiço do Sonic Boom. Importar uma
animação de outra tabela é um mecanismo novo. Os quatro pontos abertos foram resolvidos (Kikoken fraco parado;
Tenshokyaku B 17/224; o quique da pisada aceita B, D, C e baixo+B; endereços requerentes na declaração). Faltam
também na fase alta: como o quique entrega o controle aos golpes aéreos, os índices de ataque `+$EF` e os arcos.
Nada foi instalado; os 32 cenários seguem vermelhos; o `assignee: qwen` foi mantido._
