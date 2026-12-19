---
title: "Chun-Li's specials, aerial command attacks and stage approval"
triage: ready-for-agent
status: open
assignee:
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

### 2026-12-12 — High-reasoning phase 2 and Low-reasoning plan v2 (claude, ADR 0012)

This replaces the earlier `Low-reasoning plan` (qwen). Do not reopen the facts below; every one is in
`private/work/special-ops-specials/measure/chunli/chunli-specials-record.md` (sections "Low-reasoning phase" and
"High-reasoning phase 2") with its label and script. No owner decision is open. Owner decisions that stand: Kikoken
clashes mid 32-96; each projectile brings its own SVC vanish; SVC damage fraction until ticket 04; shared SVC sound
effects stay out of Route F (guile-adelheid ticket 27 rule 2).

**Facts this plan rests on (new in phase 2).**

- **Attack indices** (`svc_attack_index`, VS + VR read tap): Kikoken A `$20` C `$21`; hop kick B `$27` D `$28`;
  Spinning Bird B `$23` D `$24`; Tenshokyaku B `$25` D `$26`; f+B `$1A`; f+D `$1E`; df+B `$1B`; df+D `$1F`; Yousou
  Kyaku `$1C`; Youshi Ken and its chained stomp `$1D`. Damage must be read from the **normalised** SVC program
  (`svc_extract.load_svc_rom`), as the build already does.
- **Hits (VR):** Tenshokyaku B one hit 17 (its startup `$091` carries the attack box), D **three** hits (16, 8, 3);
  Spinning Bird B 2, D 6; Youshi Ken 8 on a standing opponent (the 16 in the record was on a jumping one).
- **Knockdown (VR):** Tenshokyaku B and D, df+D. Not: hop kick, Spinning Bird, Kikoken, f+B, f+D, df+B.
- **Arcs** (`Arc(vx, vy, gravity)`, 16.16, VS, heights match VR): hop kick `(0xA0000, 0x18000, 0x8000)`;
  Tenshokyaku B `(0x18000, 0x60000, 0x5000, stop_vx_at_apex=True)`, D `(0x28000, 0x88000, 0x6000, True)`;
  df+D `(0x30000, 0x78000, 0x8000)`; stomp bounce `(0, 0xA0000, 0x9000)`. Spinning Bird spins at vx `0x28000`.
- **Tenshokyaku** switches rise -> fall at the apex: 19 frames (B), 22 (D); `$093` is 21 ticks, `$094` 45.
- **No contact holds exist:** the longer hit lengths of the hop kick and Youshi Ken are the hit freeze, which KOF
  2003 applies by itself. Drop the plan-v1 "contact hold" items.
- **Stomp bounce** (`$09D`, VS `$04F3B0`): A/B/D play the **forward-jump fall** normals (`$055`/`$05E`/`$070`, same
  attack indices 3/9/21 as the forward-jump normals Basic Combat installed), C enters Youshi Ken, down+B enters
  Yousou Kyaku again. Blocked or whiffed stomp: no bounce, landing `$006`.
- **Youshi Ken chain:** the second C is accepted from frame 2 of `$081` (the event frame) until landing, and plays
  `$082` with index `$1D`. Youshi Ken itself needs a diagonal jump (SVC anims `$8/$9/$C/$D/$66/$68`): in KOF 2003
  that is the forward/back air states `$00C $00D $00F $010 $012 $013 $015 $016`, never `$00B $00E $011 $014`.
- **KOF 2003 script facts (VS, stock program):** a move script's `ON_HIT` (bit 20) sets the fighter's **state** on a
  hit, not a command index (`$02AB24` -> `$02732A` -> `$026A3C`). `CANCEL_INDEX` (bit 0) is how stock moves open a
  per-move cancel list (e.g. stock `$01` move 8); the dispatch tries the cancel list before the main list, and the
  index is reset when a move script starts (`$02A656`) and on the return to neutral (`$026C4A`).
- **`CANCEL_REDIRECT` only allows normal->special and command->special cancels into states >= `$80`.** Chun-Li's
  specials were declared at `$070`-`$077`: renumber them (below).
- **HCB+A/C is a command grab** (`$04EE64`): throws stage, not built. The bounce's grab check (`$04F31C`) is an air
  throw: throws stage.
- **Kikoken vanish** is table `$25` anim `$0A2`: records 1124-1134, palette byte `$18`, 299 tiles in `$6641C`-`$66933`
  of graphics pair 3 (`269-c7r.c7`/`269-c8r.c8`). Only the C Kikoken has it; the A Kikoken is deleted on hit and
  clash with no burst (`$04E512`/`$04E51E`). The extractor caps tables >= 36 at 1000 records, so read those records
  directly. Palette byte `$18` is the fighter's first SVC effect palette, which `round_palettes` already installs at
  slot 8 (`svc_solo_slice.EFFECT_SLOT`).
- **Stock "special hit" properties** for non-knockdown ground specials: the most common first-box kind of stock
  special states `$080`-`$0BF`, excluding the rising kind (`$36`) and the projectile kind (`$33`), is `$34` (27
  states; attack class `$706A2` = 6, like the rising special). Each property table takes its mode over those states
  (`measure/chunli/rush.py`).
- **Free program space (VS, approved candidate):** `$0BB388`-`$0F8000` is all `$FF`; Guile's and Dhalsim's specials
  sit at `$05F000`/`$05F400`, so Chun-Li's goes at `specials_at=0x0BC000`.

**Declaration rows (`chunli_round.SPECIALS`), exactly:**

| Row | Strengths (button, state, SVC anim, frames, index, hit loss) | Shape |
|---|---|---|
| `kikoken` HCF | A `$080` `$08C` 39 `$20` `(0, 0)`; C `$081` `$08D` 55 `$21` `(13, 14)` | projectile; A: `projectile_animation=$09C`, speed 0, spawn `(11, 0, 0)`; C: `$0A2`, 5 px/f, spawn `(19, 40, 68)`; `KIKOKEN` gets `vanish_animation=0x0A2, vanish_table=0x25` |
| `hop-kick` HCB | B `$082` `$096` 51 `$27` `(21, 22)`; D `$083` `$097` 53 `$28` `(22, 22)` | startup + `rise_animation` `$098`/`$099` with the hop arc + `land_animation=$09A`; no hold/recovery fields |
| `spinning-bird-kick` charge down-up | B `$084` `$08E` 58 `$23` `(10, 10)` 2 hits; D `$085` `$08E` 118 `$24` `(10, 10)` 6 hits | new `spin=(0x28000, cycles)` with `hold_animation=$08F`, `recovery_animation=$090` |
| `tenshokyaku` DP | B `$086` `$091` 55 `$25` `(17, 17)`; D `$087` `$092` 84 `$26` `(16, 16)` 3 hits | rise `$093`/`$094` + fall `$095` + land `$0A3`, arcs above, `knockdown=True` |
| `forward-command` | B `$078` `$086` 35 `$1A` `(11, 11)`; D `$079` `$087` 40 `$1E` `(11, 11)` | as declared |
| `down-forward-low-command` | B `$07A` `$085` 35 `$1B` `(12, 12)` | `low=True` |
| `down-forward-hop-command` | D `$07B` `$083` 47 `$1F` `(11, 12)` | add the df+D arc and `knockdown=True` |
| `yousou-kyaku` air down | B `$07C` `$080` 71 `$1C` `(11, 12)` | `land_animation=$006`; new `bounce=Bounce(state=0x07E, animation=0x09D, arc=Arc(0, 0xA0000, 0x9000), jump_state=0x00C)` |
| `youshi-ken` air button | C `$07D` `$081` 32 `$1D` `(8, 8)` | `aerial_jump='up-forward'`; new `cancel_from_frame=2`; start sound 2417 only (drop row 206) |
| `youshi-ken-stomp` (new) air button | C `$088` `$082` 22 `$1D` `(8, 8)` | aerial command attack; `svc_action=0x04F580`, `svc_request=0x04F59E`; new `chain_from='youshi-ken'` (its record lives only in that row's cancel list); no own sound |

Sounds: start rows 2435 (Kikoken), 2452 (hop kick), 2437 (Spinning Bird), 2438 (Tenshokyaku), 2416 (f+B/f+D),
2417 (df+B, df+D, Yousou, Youshi); spawn/rise rows 2464, 2467, 2465, 2468. Shared rows (103, 106, 109, 127, 161, 206,
2421, 2450) are not routed.

**Order of build.**

1. Declaration rows and `specials.py` fields (`Projectile.vanish_table`, `Strength.spin`, `Strength.cancel_from_frame`,
   `Special.bounce` with a `Bounce` tuple, `Special.chain_from`) with `validate` rules and unit tests. Re-run the red
   battery on ticket 02's candidate (states changed) and keep the log as `red-chunli-v2.log`.
2. Compiler (`special_moves.py`), each with a unit test, all reached through existing seams:
   a. projectile rows: one attack index per strength; per-strength spawn (x, y) for the spawn command and for
      `_tall_box`'s origin; speed 0 compiles once (no loop, no velocity) and its script ends with the action, any
      contact deleting it (no vanish).
   b. multi-phase rows: the startup gets the move's attack kind and index (Tenshokyaku's startup hits); the rise's
      first step plays `spawn_sound_row`; when a row has `fall_animation` and no `effect_animation`, trim the rise
      action to `floor(vy / gravity)` ticks and wait `(WAIT_STEP, 0)` before the fall (Guile's rows have effects and
      must compile byte-identical: check his hashes).
   c. `spin`: startup, then the spin action (velocity set on step 0, `stop_motion=False`) issued `cycles` times, the
      spawn sound on cycles 1, 3, 5 (SVC plays it every second cycle), then the recovery.
   d. `StockSpecials.special_hit`: kind `$34` and property modes as in `rush.py`; used for non-knockdown,
      non-command, non-aerial, non-projectile rows (hop kick, Spinning Bird). Test that the stock program yields `$34`.
   e. `special_records.air_button_record(forms, buttons, state, air_height)`: the `run_record` trick on the air form
      (`+4 = $F0`, direction 0); refuse if `forms.air_command[0] & 0x30 != 0x10`. `_generated_records` uses it for
      motion `button` on aerial command rows that have no `chain_from`.
   f. Youshi gate: the special-move root grows from 9 to 10 longs; root `+$24` (word) = the row with `aerial_jump`'s
      state (0 = none). In `_cancel_redirect_code`, for a registered import, when `d0` equals that word, allow only
      the forward/back air states listed above, else refuse. Only `d2`, `d3`, `a0`, `a1` may be clobbered (`d0` is
      the target); recompute `d3 = 4 * slot` before the run gate. Keep the code under 256 bytes (154 today).
   g. cancel lists: `command_directory` writes `+2` (cancel subtable) and `+4` (count) when a row has `chain_from`;
      list 0 holds the chained records. The parent's move command carries `CANCEL_INDEX` 0
      (`extra_bits=1 << ss.CANCEL_INDEX`, `extra_params={ss.CANCEL_INDEX: (0,)}`), and its steps from
      `cancel_from_frame` on carry `flags[2] |= 7`.
   h. bounce: the Yousou body command gets `on_hit=bounce.state`; register a stub at that state that is
      `air_fall_stub` with the jump state as a parameter (`$00C`, so the landing is `$018` and Youshi Ken passes the
      gate); its action is `$09D` with the bounce arc on step 0, `hold_end`, air hurt kinds.
3. Route F: add Chun-Li's special samples to `trio_route_f.json` (rows above; voices `special-*`, effects
   `special-*-sfx`) by the procedure of `docs/playbooks/pre-fight-intro.md` step 2 with
   `private/work/special-ops-trio/audio-trace`. If rows 2416/2417 play the same V ranges as her attack-light/heavy
   samples (11/12), reuse them as `dhalsim_round.special_sounds` does. Update `test_prepare_trio_route_f`'s counts.
4. Install: `chunli_round.prepare(..., stock_specials=None, specials_at=0x0BC000)` and `special_sounds()` like
   `dhalsim_round`; `INSTALLED_SPECIALS` = every row; `prepare_trio_route_f` passes `stock_specials` to Chun-Li.
   Build `cand-chunli-specials`; focused tier; Guile and Dhalsim smoke.
5. Kikoken vanish (last; the other rows do not depend on it): new module `import_slot/borrowed_animation.py` reads the
   table's records directly, its pose records and tiles; `prepare_round` takes `borrowed_pairs={3: (c7, c8)}`,
   copies the 299 tiles packed after the donor and MUGEN tiles (one more `resources['tiles']` entry), remaps each
   frame with `relocate_frames.remap_frame`, appends them with `mugen_run.extend_frames` at `first_free_frame`;
   `compile_specials` compiles the vanish from a fighter view (`dataclasses.replace`, synthetic `PoseRecord`s whose
   `pose_num` is the new frame) and the C strength's projectile script uses it on hit, guard and clash.
6. Scenarios (`specials_replay`): projectile hit loss reads `strength.svc_hit_loss` first (Kikoken A expects 0 at
   round-start distance); new cases: Youshi chain (C then C 12 frames later -> `$088`); bounce follow-ups after a
   stomp hit (B -> forward-jump B `$050`, C -> `$07D`, down+B -> `$07C`); stomp blocked and whiffed -> landing and
   idle, no bounce; neutral-jump C stays a normal (not `$07D`); a diagonal-jump C after a finished Youshi Ken enters
   `$07D`, not `$088`. Keep the Kyo clash controls; for the A Kikoken let Kyo throw first so his fireball meets her
   stationary ball (adjust timing, not the move).
7. Clips: one sheet, every move, both sides, SVC beside the candidate, boxes drawn, plus the Kikoken burst on hit and
   clash. **Then stop and hand over to the owner** (clip review, then Rehearsal), repointing `Jogar-Ensaio.cmd` only
   as `parallel-work.md` step 5 allows. Show him these known differences, each his to accept or reject: the bounce
   lands with the forward-jump landing instead of `$006`; while rising, the bounce's normals use the forward-jump
   rise variant where SVC draws the fall one; no wall push on the bounce; Spinning Bird stays on the ground (SVC
   lifts her 1 px).
8. After his approval: full tier (every native battery, every Route F runtime test, `idle_proof`, `intro_proof`, full
   suite, two builds with 20 identical hashes, the six Yoga Fire rule failures compared, the 7 pre-existing suite
   failures fixed or recorded), then the records: three Fighter Declarations (`docs/fighters/*.md`), Specials Stage
   Playbook (corrected facts: P2 entry traps, the Guile-evaluator misattribution, the Kikoken vanish being table
   `$25` not `$092`, contact holds being hit freeze, raw vs normalised program for damage, the extractor's
   1000-record cap, HCB+P being a grab), stage skill, T/E/R/I ledger, trio map.

**Open points (HYPOTHESIS), settled by the named scenario; stop (back to high reasoning) if one fails:**
the cancel index reader writes `+$0A` only when `$150(a4) > 3` (chain scenario); the index is clear after a finished
Youshi Ken (the "after a finished Youshi Ken" scenario); each spin cycle registers a new hit (Spinning Bird hit
counts); the burst's colours match SVC (clip). One is not a stop: if a bounce B enters neutral-jump B (`$04F`) instead
of `$050`, record it and add it to the known differences.

**Checks and tiers.** Focused while iterating; hand-off tier at step 7; full only at step 8. `/code-review` before
each commit of the low-reasoning phase.

**Session counts (add to the qwen counts).** T 0; E 2 (plan v1's vanish misattribution; damage read from the raw
program); R 0; I 6 (hit freeze, not contact holds; vanish from another table; `ON_HIT` takes a state; `CANCEL_INDEX`
cancel lists; bounce normals are the forward-jump fall normals; HCB+P is a grab).

_PT-BR: Fase de raciocínio alto 2 concluída; este plano substitui o anterior e não há decisão do dono em aberto.
Fatos novos: índices de ataque e golpes que derrubam (Tenshokyaku e df+D); Tenshokyaku D acerta três vezes; arcos
do SVC; as "seguradas no contato" são só a pausa de impacto; o quique da pisada usa os normais da queda do pulo para
frente e aceita C (Youshi Ken) e baixo+B; o 2º C do Youshi Ken vale do quadro 2 até o pouso; o Youshi Ken só sai de
pulo diagonal; meia-lua para trás + soco é agarrada de comando (etapa de arremessos); o sumiço do Kikoken vem da
tabela `$25` (299 tiles no par 3 da C ROM) e só o Kikoken forte o tem. Os especiais mudam para os estados `$080`
em diante, porque o KOF só deixa cancelar normal em especial a partir de `$80`. Ordem: linhas da declaração,
mecanismos no compilador (cada um com teste), Rota F, instalação, sumiço do Kikoken por último, cenários, clipes e
**parada para o dono** revisar os clipes e jogar; depois o nível completo e os registros. Diferenças conhecidas para
o dono aceitar ou não: pouso do quique, variante de subida dos normais no quique, sem empurrão na parede, Spinning
Bird no chão._

### 2026-12-13 — Owner's first Rehearsal and high-reasoning phase 3 (claude, ADR 0012)

Owner played `cand-chunli-v2` (Rehearsal). Each finding was settled in SVC (MAME 0.289, both sides; probes
`private/work/special-ops-specials/measure/chunli/hr3/probe.py`, runs `../runs/cl-hr3-*`) and on the candidate
(`hr3_native.py`). Fixed in `8aae432`, candidate `chunli-v7` (Chun-Li 38/40, Guile 20/20, Dhalsim 104/104 replays;
focused unit tests green except the 4 known voice/jump-sound failures). `Jogar-Ensaio.cmd` opens `chunli-v7`.

**Corrected facts (VERIFIED STATIC + RUNTIME).**
- `special_scripts.ON_HIT`/`ON_GUARD` were swapped. `+$D9` bits 2/3 mean "the defender did not guard"
  (`$02364C` -> `$03D096`), so bit 21 (`$02AB56`, needs bits 0 and 2) is the hit branch and bit 20 the guard
  branch. The stomp's `on_hit` never fired: no bounce, no follow-up. No other row used `on_hit` alone.
- Air heights (`+7` of an air record, compared with `+$28` by `$02986E`) are in KOF 2003's scale: her jump peaks at
  ~50 there and at 99 px in SVC. SVC's `$20`/`$30` gates halve to `$10` (stomp) and `$18` (Youshi Ken); the
  chained stomp has no gate in SVC (accepted until landing), so `$01`.
- A chained record must not carry a command-attack class (`+3` bits 0-2): `$029782` refuses class 2-5 while the
  matching `+$DC` bit is set, and a special state sets `+$DC = $3D`. Cleared for cancel-list records.
- The Youshi gate's `divu.w #3,d2` divided a dirty long (high word left over): neutral-jump C entered Youshi Ken.
  `ext.l d2` first. Neutral-jump C is now the normal `$052`.
- SVC (`cl-hr3-*`): Hazanshu (HCB+B/D) is an **overhead** (crouch guard takes the hit, stand guard blocks); now
  step flags[1] bit 5 (`$03D096`, stock jump attacks). Close C chains into f+B, f+D, df+B, df+D, Kikoken and
  Hyakuretsu on hit; close B into f+B; close D into f+D; f+B does not cancel into f+D. Built as a per-fighter
  `CHAIN_MASK_WORD` (root `+$26`) read by `CANCEL_REDIRECT` under the same step flag as special cancels.
- Weak Kikoken hit twice up close: its body re-sent the same attack box. Deduplicated and single-hit from the
  first carried attack: one hit.
- Spinning Bird D: the repeated turns kept an end mark inside, so the action stopped after one turn. Only the
  last turn ends now: 6 hits as SVC (SVC: the opponent stays put, she passes through him).
- A stomp/Youshi Ken that hits a jumping opponent is an air hit he lands from in SVC (no knockdown): the aerial
  rows now use Kyo's forward-jump D properties (`air_normal_hit`). On hit the stomp starts a new forward jump in
  which the stomp (and the other air moves) can be entered again; verified twice in one jump.
- Tenshin Enbu (HCB+A/C) is a command grab: owner (2026-12-13) keeps it for the throws stage.

**Still open (HYPOTHESIS, next session).**
1. Tenshokyaku D: 1 of 3 hits. SVC launches the opponent high and slow (`cl-dpclose-d`: launch `$11E`, juggled
   twice); KOF's Knockdown Front (`$0FA`, Ash's rising property) throws him low and fast, out of reach. The reaction
   comes from the attack property tables (`$028C2E`); which byte picks a higher arc is not settled.
2. Hyakuretsu Kyaku (`$04E60C`, anims `$088`-`$08B`): in SVC it comes from a hitting B/D press followed by more
   presses (mash counter `$D4`, window `$D6`), not from a standalone mash at range. A new mechanism.
3. df+D: owner reports drawing, movement and hit very different from SVC; to be re-measured frame by frame.
4. Projectile clash against an opponent's fireball in Rehearsal (the CPU never threw one); the native Kyo-clash
   controls pass.

_PT-BR: O dono jogou o Ensaio e cada ponto foi conferido no SVC. Corrigido em `8aae432` (candidato `chunli-v7`):
os ramos "acertou"/"defendeu" do script estavam trocados (a pisada nunca quicava); as alturas mínimas no ar
estavam na escala do SVC (o pulo do KOF tem metade da altura); o registro do 2º C não pode ter classe de golpe de
comando; a trava do Youshi Ken dividia um registrador sujo; Hazanshu é overhead; C de perto encadeia em →B, →D,
↘B, ↘D; Kikoken fraco acerta uma vez; Spinning Bird D dá os 6 acertos; pisada e Youshi Ken em oponente no ar não
derrubam, e a pisada que acerta dá um novo pulo. Tenshin Enbu fica para a etapa de arremessos. Em aberto:
Tenshokyaku D (só 1 de 3 acertos, o lançamento do KOF é baixo demais), Hyakuretsu Kyaku (mecanismo novo),
↘D (remedir) e o choque de magias no Ensaio._

### 2026-12-13 — Owner's second Rehearsal (`chunli-v7`) and fixes (claude)

Owner: Youshi Ken chain, Hazanshu, close-C chains, weak Kikoken and Spinning Bird D count are good. Settled and fixed
(candidate `chunli-v12`: Chun-Li 38/40, Guile 20/20, Dhalsim 104/104; `Jogar-Ensaio.cmd` opens it):

- **Stomp bounce direction (VERIFIED STATIC `$04F2C2` + RUNTIME `cl-hr3-fjstomp`):** SVC keeps the jump's vx and adds
  one pixel forward (3.3 -> 4.3 px/f); a neutral jump's bounce is vertical. The bounce now uses CMD_JUMP_ARC (`$16`,
  vy and gravity only, `$01135A`) and its stub adds 1.0 to a nonzero vx (`Bounce.carry_vx`).
- **df+D (VERIFIED STATIC `$04F168`-`$04F244`):** airborne from the first frame; `$083` while rising, `$084` from the
  apex, `$09B` on landing; x moves only while |vy| <= 4.5. It was compiled as a grounded `$083` startup followed by a
  full `$084` jump. Now `rise_animation == svc_animation` (no startup), `Arc.vx_window`, the rise held to the apex,
  the hit in the fall. CMD `$14` sets vx and ax only (VERIFIED RUNTIME). Known difference: after a hit she keeps
  drifting ~20 px forward until landing (SVC ~6): the closing command is lost in the hit freeze (HYPOTHESIS).
- **Spinning Bird (VERIFIED RUNTIME `cl-hr3-cbird-d`):** the opponent is never pushed and the last hit neither knocks
  down nor pushes more; he recovers 2 frames after her. Every turn's hits are now the light kind. Damage: SVC 10, 5,
  2, 1, 1, 1 of 224; per-hit indices were tried, but KOF's own multi-hit scaling dominates: now 5, 1, 1, 2, 2, 2 of
  112 (13; SVC 10). Open.
- **Command attacks into specials:** f+B and df+B cancel into Tenshokyaku in SVC and in the candidate (VERIFIED
  RUNTIME); the cancel comes out after the hit freeze in both. From a distance the opponent is already pushed out of
  the Tenshokyaku startup in KOF. Kikoken could not be chained from df+B in SVC at +24.
- **Youshi Ken push (VERIFIED RUNTIME):** after the hit SVC pushes 28 px, the candidate 30 px; the extra push the owner
  saw is her body landing on the opponent before the hit (pushbox), spacing-dependent.
- Still open: Tenshokyaku D juggle (1 of 3 hits; the knockdown reaction is not chosen by `$73E22`), Hyakuretsu Kyaku.

_PT-BR: Segundo Ensaio do dono e correções (candidato `chunli-v12`): o quique da pisada mantém a direção do pulo
(+1 px/quadro como no SVC, vertical no pulo neutro); o ↘D sai do chão já no primeiro quadro, troca de sprite no
ápice e só anda na horizontal perto do topo, como no SVC; no Spinning Bird nenhum acerto empurra a mais e o último
não derruba (dano ainda acima do SVC: 13 contra 10 em 112); →B e ↘B cancelam em Tenshokyaku no SVC e no candidato;
o empurrão do Youshi Ken depois do acerto foi de 28 px no SVC e 30 px no candidato. Em aberto: Tenshokyaku D e Hyakuretsu._

### 2026-12-13 — Owner's SVC recording (codex, high-reasoning phase 3)

`VERIFIED RUNTIME`, MAME 0.289, recorded Chun-Li vs Ryu, `private/work/svc-guile/session-203448/inp/chunli.inp`.
Frame numbers below use the recording's zero-based labels. The measurement record is
`private/work/special-ops-specials/measure/chunli/chunli-specials-record.md`, with the frame analysis under `hr3/owner-203448/`.

- **Youshi Ken, C then C:** both attacks connect before Ryu recovers from the first air hit. Damage frames are 3039/3055 and 6179/6195. In the first pair a new C press at 3047 is held through the end of hit freeze and the follow-up starts at 3050. The second press in the other pair starts the follow-up at 6190. First C into down+B also starts after a hit in the recording, with no second contact in those examples.
- **Yousou Kyaku, down+B twice:** five airborne first hits and one grounded first hit let the second stomp start from the bounce. None of the six follow-ups connects. In the five air cases the box capture marks no vulnerable Ryu box during the second stomp's active frames. The owner raised Counter as a possible condition. Input-only variations with Ryu interrupted in the startup of an aerial attack still yield one contact. Active-attack trades interrupt Chun-Li's follow-up. A clean Counter that allows a second stomp is unverified.
- **Yousou Kyaku, corner recoil:** the owner pointed out that Chun-Li rebounds away from the wall when she hits Ryu in the corner. At frame 4333 she is moving right into the right corner; after hit freeze her bounce is left at 3.5 px/frame (4344). At frame 6480 she is moving left into the left corner and rebounds right at the same speed (6491). The grounded hit at 6831 also rebounds right (6842). Mid-screen contacts in the same recording keep the direction of the jump. Verify both corner directions alongside the mid-screen bounce in the candidate.
- **Tenshokyaku D, both corners:** three contacts on the right (3495/3516/3539, first contact on a grounded Ryu) and three on the left in the next round (7040/7061/7107, first contact on a low airborne Ryu). On the left the second contact causes the KO; the third still raises the combo count to three. A high airborne Ryu in the right corner takes two (3678/3701, first contact on the rising kick at height 89). Keep both corner examples and the two-hit control for candidate verification. Count contacts even when HP has stopped changing. The recording supplies no confirmed Tenshokyaku Counter comparison or Hyakuretsu Kyaku execution.

_PT-BR: A gravação do dono no SVC confirma que os dois C do Youshi Ken acertam no mesmo combo aéreo. O primeiro C também permite sair em baixo+B depois de acertar, sem segundo contato nesses exemplos. A segunda pisada saiu do quique em seis tentativas e errou nas seis. Interromper o início de um ataque aéreo do Ryu também deu só um contato. Um Counter limpo que permita acertar a segunda pisada segue em aberto. O Tenshokyaku D deu três acertos nos dois cantos. No direito, o Ryu estava no chão (3495/3516/3539). No esquerdo, no round seguinte, ele estava baixo no ar (7040/7061/7107). O segundo golpe nocauteou e o terceiro ainda contou. No canto direito, quando a primeira batida pegou o Ryu mais alto, saíram dois acertos (3678/3701). Esses são os casos de referência para validar o Ensaio. A gravação também não traz um Counter confirmado de Tenshokyaku nem uma execução de Hyakuretsu Kyaku._

_PT-BR: Quando a pisada acerta o Ryu encostado na parede, a Chun-Li rebate para o centro a 3,5 px por quadro. No canto direito, ela quica para a esquerda (4333/4344). No esquerdo, quica para a direita, tanto com Ryu no ar (6480/6491) quanto no chão (6831/6842). No meio da tela, o quique mantém o sentido do salto. Conferir os dois cantos e o meio da tela no Ensaio._

### 2026-12-13 — Rehearsal comparison and Hugo report (codex, high-reasoning phase 3)

**OWNER REPORT.** The owner repeated the second-stomp attempts against Hugo in SVC and got no second contact. Keep the legal second input after a bounce and leave its Counter hypothesis open.

**VERIFIED RUNTIME.** `chunli-v12` native replays used stock Kyo. Each corner control walked both fighters to the stage wall before spacing the opener. The recording above uses Ryu in SVC. Inputs, measurements and checks are under `private/work/special-ops-specials/measure/chunli/hr3/owner-203448/`, with `verify_v12.py` checking the preserved baseline.

- **Stomp recoil:** a forward jumping stomp against jumping Kyo carries Chun-Li forward in the centre and at both walls at 4.3125 px/frame before wall clamping. SVC's corner bounce reverses toward centre at 3.5 px/frame. Use a mid-screen control and a mirrored wall pair. The second down+B starts from the bounce at both walls and takes no further HP.
- **Youshi Ken.** C after the first hit starts the second action on either side, at mid-screen and in both corners, with one contact total in the tested setups. Kyo rises while Chun-Li descends. At mid-screen they are over 50 px apart vertically four frames into the second action in the mirrored controls. Test the second contact and the action entry. A fresh down+B before the end of hit freeze and a press held across its end both leave Chun-Li in the first action until landing. Her cancel list currently carries the second C. Test whether C into down+B starts the stomp after a hit.
- **Tenshokyaku D:** one contact per replay in both corners with Kyo grounded, at intermediate jump height, or near the top of his jump. The grounded launches peak at about 49 px in the candidate before falling. Preserve both SVC three-contact reference cases and the two-contact high-air case when investigating the reaction, including the left-corner contact that the SVC combo counter registers after KO.

_PT-BR: O dono relatou que a segunda pisada também ficou sem acertar no Hugo. No `chunli-v12`, com o Kyo, a Chun-Li quicou para a parede nos dois cantos. No SVC, o quique vai para o centro. A segunda pisada saiu do quique nos dois lados e ficou sem acerto. O segundo C do Youshi Ken saiu e o golpe ficou com um acerto no meio e nos dois cantos. Baixo+B após o primeiro C não saiu. O Tenshokyaku D acertou uma só vez nos dois cantos com o Kyo no chão, em altura intermediária ou perto do topo do pulo. Os testes do Ensaio precisam verificar a saída do comando e o contato, preservando os casos distintos de dois e três acertos do SVC._

### 2026-12-13 — Tenshokyaku D missing contacts diagnosed (codex, high reasoning)

**VERIFIED RUNTIME.** The D version opens with Ash Nivose's stock hit property and sends Kyo into Knockdown Front (`$0FA`, air action `$19E`). Two parts of that reaction prevent the follow-up hits.

1. The unmodified right-corner replay records its only HP loss at +206. Chun-Li's two rising attack windows open at +224–226 and +236–238 (action `$0B6`). The reaction has no active hurtbox during either window. Kyo peaks at 49 px and is already descending at the second window, where he is at 36.8–28.8 px. Corner pushback also moves Chun-Li away before she rises, from a gap of about 32 px at the opening to about 52 px at +224.
2. Changing only Kyo's height in private replay memory still gave one hit. Restoring an overlapping hurtbox at the raised height with the stock non-jugglable reel kind also gave one. At the same raised height, with the same geometry and a jugglable hurtbox kind, the earlier rising window dealt damage at +228. In a separate replay, the equivalent intervention during the later rising window dealt damage at +240. These independent 2-hit probes establish that both rising windows can connect through the existing collision path when the defender has matching geometry and is eligible for an airborne follow-up.

**VERIFIED STATIC + RUNTIME.** The loaded D startup and rise both use the launching attack kind. The move's two airborne contacts in the SVC references both occur in the rising animation `$094`. The candidate also emits two windows in its rise. Its subsequent fall action `$0B7` carries no offensive box, so the earlier compiler comment about a third hit on the fall describes the wrong phase. In the donor recording Ryu remains vulnerable during both follow-ups. A separate height-only setup before the candidate opener moved the first contact to the first rising kick at +222. Kyo still lost his hurtbox before the second rising window and took one hit total. That setup uses a RAM poke to reach a higher starting height.

**Reproduction.** Run `python private/work/special-ops-specials/measure/chunli/hr3/owner-203448/tensho_loop.py ground mirror low high` against the saved `chunli-v12`. It returns exit 1 with 1/3, 1/3, 1/3 and 1/2. The `high` case without a poke hits on startup and is a high-target proxy. The true rising-opener probe, the corner box logs, and the one-variable controls are in the same directory under `tensho_probe.py` and `tensho-v12-*.txt`. The recorded SVC cases are checked by `verify.py`, which counts contacts after KO as well.

**Next diagnostic work.** Find a native KOF 2003 reaction or a move-local way to supply the timed juggle eligibility and trajectory, and verify the choice in an uninterrupted replay. Preserve the three-hit grounded and low-air references, a high-air case whose first contact occurs during the rise, and the post-KO third contact using the combo counter. Use Tenshokyaku B and stock Ash's Nivose as controls for changes to shared hit rules. The private probes have demonstrated each follow-up in isolation. A full natural combo and the final damage, hitstop and spacing are still open.

_PT-BR: No `chunli-v12`, a versão D usa a propriedade de acerto do Nivose do Ash e manda o Kyo para a queda frontal `$0FA`. O Kyo já está sem caixa vulnerável nas duas janelas da subida. Ele sobe até 49 px, começa a cair antes da última janela e, no canto, o primeiro acerto também afasta a Chun-Li da parede. Elevar o Kyo ou colocar de volta a caixa de queda que rejeita combos aéreos manteve o golpe em um acerto. Com a altura ajustada e uma caixa que aceita acertos no ar, cada janela conseguiu acertar em seu próprio replay. Os dois acertos extras do SVC acontecem na subida. O caso nativo `high` comum ainda pega no chute inicial; uma sonda que elevou o Kyo antes do golpe fez o primeiro contato acontecer na subida, seguido da mesma perda de vulnerabilidade._

_PT-BR: Próximo passo: encontrar uma reação nativa ou um ajuste restrito ao Tenshokyaku D que mantenha o alvo vulnerável e na trajetória certa nas duas janelas. Validar três contatos nos casos de chão e ar baixo, dois quando o primeiro chute pega na subida, e o terceiro após KO pelo contador. Conferir a versão B e o Nivose do Ash como controles. A sequência completa em jogo, com o dano, a pausa de impacto e o espaçamento finais, ainda precisa ser demonstrada._

### 2026-12-19 — Stage approval in progress, handoff (claude)

The owner approved the stage **with open items** on 2026-12-19 ("Aprovar o 03 com pendências"); the open items moved to [Basic Combat ticket 12](../../special-ops-basic-combat/issues/12-aerial-commands-and-throws.md) (comment of 2026-12-19). The supers stage was decided in [trio ticket 19](../../../wayfinder/special-ops-trio/tickets/19-supers-and-leader-super-stage.md) (closed; next `/to-spec`). Session paused at the owner's usage limit; the next agent finishes from here.

**Done, uncommitted (commit only these, on Windows via PowerShell):** `docs/fighters/{guile,dhalsim,chunli}.md` (Specials stage sections), `docs/playbooks/specials.md` (new), `.agents/skills/import-stage-specials/SKILL.md` (new), `docs/playbooks/stage-counts.md` (row 06 + Specials closing ledger), `docs/wayfinder/special-ops-trio/map.md`, `docs/wayfinder/special-ops-trio/tickets/19-supers-and-leader-super-stage.md` (new), `docs/specs/special-ops-basic-combat/issues/12-aerial-commands-and-throws.md` (comment), `tools/kof2003/import_slot/chunli_round.py` (stomp status label `VERIFIED RUNTIME` only), this ticket (assignee). **Not ours, do not commit:** `throw_victim*`, `build_throw_victim_layout.py`, `test_throw_victims.py`, `trio_fault_replay.py` and its test (another agent's received-Quick-Shift work, `qs-hit` cases), `.qwen/`.

**Full-tier battery on `chunli-v12`** (`private/work/special-ops-specials/approval/battery.ps1`, logs beside it, `battery.txt` has exit codes; 20/20 identical ROM hashes in `chunli-v12-rom-hashes.json`, `271-pd.bin` `2b15fa3c…ef2d`, `route-f.bin` `120118e9…7e85c`):

- `trio_fault_replay` 768 pass, 30 fail: 24 Chun-Li air-C cases expect `$053`/`$054` but get Youshi Ken `$07D` (by design, logged in ticket 12); 6 `qs-hit` cases belong to the other agent's uncommitted work.
- `guard_replay` (+`--stock`), `last_fighter_replay`, `idle_native_replay`, `idle_proof`, `intro_proof`: exit 0.
- `specials_replay`: Guile 20/20, Dhalsim 104/104, Chun-Li 38/40 (Tenshokyaku D both sides, known).
- Route F runtime: 24 pass, 3 fail (baseline 21/21): (a) `test_route_f_normals_runtime` aerial [chun-li] `air-f-c: state $053 never ran` — same Youshi Ken design change; (b) ground normals [chun-li]: a native run **exited non-zero** (crash?) — not yet identified; reproduce with `approval/probe_normals.py <chunli-v12> <out>` (PYTHONPATH=tools/kof2003, run from tools/kof2003) which prints the failing case; (c) `test_route_f_trio_runtime` KO-DOWN [guile]: stock-audio trace off by one frame (5445 vs 5444) at index 8819 — check if flaky by rerunning alone.
- Full suite (`approval/suite.log`): was still running at the pause; compare with baseline 11 failed + 1 error and the 4 known voice/jump-sound failures.

**To finish:** diagnose (b) and (c) — (b) is a blocker if it is a real crash; run `match.special_rules` for sonic-boom (0x30), yoga-fire (0x31), kikoken (0x32) on `chunli-v12`; write this ticket's `## Resolution` (approval 2026-12-19 with the open items list from `docs/fighters/chunli.md`, verification above, counts T=32, E≥12, R≥2, I≥3 as in the ledger, sibling reconciliation: ticket 04 stays open), set `status: closed`; `/code-review`; commit the files listed above; then `/to-spec` from trio ticket 19.

See the [verified Route F blocker](#2026-12-19--route-f-approval-blocker-codex) before resuming closure.

_PT-BR: Aprovação da etapa em andamento, pausada pelo limite de uso do dono. Feito e não versionado: declarações, roteiro, skill, livro de contagens, mapa, ticket 19 (supers decidido) e comentário no ticket 12. Bateria completa: falhas esperadas (Youshi Ken no lugar do C aéreo, Tenshokyaku D, `qs-hit` de outro agente) e duas a investigar na Rota F — uma execução nativa dos normais da Chun-Li saiu com erro (possível travamento, bloqueante se confirmado) e um desvio de 1 quadro no áudio do DOWN do Guile. Falta: diagnosticar essas duas, rodar `special_rules`, escrever a Resolução, revisar, versionar e seguir para `/to-spec` do ticket 19._

### 2026-12-19 — Route F approval blocker (codex)

The owner's approval with the recorded gameplay differences stands. The technical closure remains open because the original battery recorded a native crash. This finding returns the ticket to high reasoning under [ADR 0012](../../../adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md).

- **Chun-Li ground normals, verified runtime.** In `approval/route-f.log`, `KOF 2003.exe` exited with Windows access violation `0xC0000005` (3221225477) on `far-d-mixed`, the standing far D with Route F audio and WAV capture. On `chunli-v12`, three isolated `far-d-mixed` runs passed. The complete ground-normal test passed four times, including two runs from the original `tools/kof2003` working directory. Each complete run covers 24 native processes with and without the audio pack. The original crash is confirmed by the exit status. Its cause remains unknown and the reproduction attempts have been clean. The Windows Application log had no matching event for the original failure window.
- **Guile DOWN, verified runtime.** Three isolated reruns reproduced the same stock-audio assertion as the battery and [ticket 01](01-guile-specials-with-sonic-boom-first.md). A separate comparison of the `guile-ko-traces/` captures matched all 10,066 writes, including clocks and frames, with and without the Route F pack on the same program. Against the separately built `--unvoiced` control, write 8819 has the same payload and occurs at frame 5445 instead of 5444. This is the previously recorded difference between the programs.
- **Full suite.** `approval/suite.log` finished with 1,133 passed, 6 failed and 53 skipped. All six failing tests appear in the baseline's 11 failures and one error. Two cover the Crop Adjuster interface and four cover voice/jump sounds in the Dhalsim and Guile round tests.
- **Projectile rules.** `match.special_rules` on `chunli-v12` gave Sonic Boom 28/28 and Yoga Fire 22/28. The six Yoga Fire failures match `codex-flame-blast-yoga-fire-baseline.log` by case and assertion. Two weak projectiles survive when the thrower is hit in flight, and four mid-height clashes fail to exercise the rule on the stock control. The standard Kikoken command stopped at `stock_reference()` before executing any cases because it has no half-circle-forward control. An in-process diagnostic supplied the existing `STOCK_QUARTER_CIRCLE` reference while keeping the Kikoken motion and all scenario logic intact. It gave 14/28 in `kikoken-qcf-probe.log`. The weak version dealt zero damage in two guard cases and the thrower lost life in eight clash cases. Two strong startup cases lacked an opponent hit and two strong mid-height cases lacked a clash in the stock control. This result is exploratory pending a suitable Kikoken control and scenario timing. All four Kikoken-vs-Kyo clash cases passed separately in `match.specials_replay` (`approval/specials-0x32.log`).

Original logs are under `private/work/special-ops-specials/approval/` and rerun evidence is under its `diag-8aa5e4f6/` subdirectory. Run the checked harness from the repository root to preserve all native logs, including a failing process's `native/player.log`. It runs the full ground-normal test at its usual concurrency and from the original working directory.

```powershell
$stage = (Resolve-Path 'private/work/special-ops-specials').Path
$env:PYTHONPATH = (Resolve-Path 'tools/kof2003').Path
$env:KOF_ROUTE_F_TRIO_CANDIDATE = Join-Path $stage 'chunli-v12'
$env:KOF_ROUTE_F_TRIO_CONTROL = Join-Path $stage 'chunli-v12/control'
Set-Location 'tools/kof2003'
python (Join-Path $stage 'approval/diag-8aa5e4f6/rerun_ground.py') $env:KOF_ROUTE_F_TRIO_CANDIDATE
python -m pytest -q 'match/tests/test_route_f_trio_runtime.py::test_ko_down_does_not_play_ko_scream_and_preserves_stock_audio[guile]'
```

Capture the Windows fault context if the crash recurs. Resolve the crash before the stage's `Resolution` and the supers specification. Ticket 04 remains open for damage scaling.

_PT-BR: O aceite do dono para as diferenças de jogo continua registrado. O ticket volta à fase de raciocínio alto pela ADR 0012. A bateria original registrou uma violação de acesso do executável (`0xC0000005`) no chute forte de longe da Chun-Li. Três execuções isoladas e quatro rodadas completas passaram no mesmo candidato. A causa do travamento segue em aberto e bloqueia o fechamento técnico. No DOWN do Guile, o desvio de um quadro se repetiu e já constava no ticket 01. Com o mesmo programa, as 10.066 escritas de áudio bateram com e sem o pacote. A suíte terminou com 1.133 aprovados, 6 falhas preexistentes e 53 pulados. Sonic Boom passou em 28/28 e Yoga Fire em 22/28, com as mesmas seis falhas da referência anterior. A bateria padrão do Kikoken parou antes dos casos por falta de um controle de meia-lua. Uma execução exploratória com o controle de quarto de círculo deu 14/28. Os quatro choques contra o Kyo passaram na bateria de especiais. O comando acima guarda os logs nativos do teste que travou._

### 2026-12-19 — Route F crash replay and fault capture (codex)

**VERIFIED RUNTIME.** The full Chun-Li ground-normal test passed three times on `chunli-v12`, with 24 native processes each time. The preserved-log harness passed once without the debugger and once with only `far-d-mixed` under the debugger. The original pytest entry point passed directly in 51.45 seconds. The focused stress loop used the original far-D inputs, Route F pack, WAV capture, probe and trace settings, and eight workers. It passed 96/96 without the debugger in 159.1 seconds, with zero access violations and zero other failures. Two initial focused replays under the debugger also passed. The player SHA-256 for these runs was `bece676ed7c74c181980b27e3acec0cd8173c0abece654959abd6d3b0e79a18e`.

From the same `tools/kof2003` working directory and with `$stage` and `PYTHONPATH` set as above:

```powershell
$diag = Join-Path $stage 'approval/diag-8aa5e4f6'
$candidate = Join-Path $stage 'chunli-v12'
python (Join-Path $diag 'stress_far_d.py') $candidate --runs 96 --jobs 8
python (Join-Path $diag 'rerun_ground.py') $candidate --capture
```

The first command reports `0xC0000005` separately from other failures and keeps failing replays. The second preserves the normal test's output and writes `far-d-mixed/native/fault.json` and `fault.dmp` in its printed private directory if that process raises an unhandled access violation. A harmless synthetic Windows exception verified both the report and the minidump. The debugger changes process timing, so retain the undebugged replay as a control.

The original crash remains confirmed. The new runs did not reproduce it, and there is no fault context for that run. The diagnosis remains at reproduction, with no root cause or fix established. Resume from a real failing replay or a fault capture. The technical closure stays open.

_PT-BR: O teste completo dos normais da Chun-Li passou em mais três rodadas de 24 processos nativos, uma delas com o depurador só no `far-d-mixed`. O chute isolado passou 96/96 vezes em 159,1 segundos, com oito processos em paralelo e sem depurador. Duas repetições iniciais sob o depurador também passaram. O primeiro comando guarda os replays que falharem. O segundo pode guardar o endereço da exceção e um minidump se a violação de acesso voltar. Uma falha sintética do Windows validou a captura. O travamento original está confirmado, mas a reprodução e a causa seguem em aberto. O fechamento técnico continua pendente._
