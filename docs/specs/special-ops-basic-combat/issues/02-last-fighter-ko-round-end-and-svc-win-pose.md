---
title: "Last-fighter KO, round end and SVC win pose"
triage: ready-for-agent
status: closed
assignee: claude
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 02 Last-fighter KO, round end and SVC win pose

[Parent specification](../spec.md) · Delivery 1 of 5, moved to the end of the stage: runs after ticket 10, before ticket 11 (owner decision 2026-12-03)

## What to build

The round ends correctly when the last fighter of a team falls, whichever side has the imported fighters.

- **Imported fighter is the last to fall:** the body lies down and stays visible, with no team-change request and no `$03F`. The round ends, and the stock winner enters `$0C3`.
- **Imported fighter wins:** after the opponent's last fighter falls, the imported fighter plays its own SVC win pose in `$0C3`.

- **Time over and draw game (owner decision 2026-12-09):** when the clock runs out, an imported loser, or both fighters of a draw, show the fighter's own SVC time-over pose in stock `$0C4`, and an imported time-over winner shows its SVC win pose in `$0C3`.

The match then continues into the next round or ends as in stock KOF 2003.

**Owner decision (2026-12-03):** the imported winner shows its SVC win pose. This brings the win pose into Basic Combat. Victory screens stay out of scope. Measure in SVC which win animation each fighter plays (research 16 saw `$150`/`$151`) and how SVC picks it. Map it to the actions stock `$0C3` plays (`$360`/`$361`). The win voice comes through Route F.

_PT-BR: O round termina direito quando cai o último lutador de uma equipe, seja qual for o lado dos importados. **Fim de tempo e empate (decisão do dono, 09/12/2026):** quando o tempo acaba, o importado que perde, ou os dois lutadores de um empate, fazem a própria pose de fim de tempo do SVC no `$0C4` original, e o importado que vence no tempo faz a pose de vitória do SVC no `$0C3`. Se o importado é o último a cair, o corpo fica deitado e visível, sem pedido de troca nem `$03F`. O round termina e o vencedor original entra em `$0C3`. Se o importado vence, depois que cai o último adversário ele faz a própria pose de vitória do SVC em `$0C3`. A partida segue para o próximo round ou termina como no KOF 2003 original. **Decisão do dono (03/12/2026):** o vencedor importado mostra a pose de vitória do SVC. Com isso a pose de vitória entra no Combate Básico; as telas de vitória seguem fora do escopo. Medir no SVC qual animação de vitória cada lutador toca (a pesquisa 16 viu `$150`/`$151`) e como o SVC a escolhe. Mapeá-la nas ações que o `$0C3` original toca (`$360`/`$361`). A voz de vitória vem pela Rota F._

## Blocked by

- [01 KO fall, lie-down and next-teammate entry](01-ko-fall-lie-down-and-next-teammate-entry.md)
- [10 Standing and crouching defense, guarding KO and stage approval](10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md)

## Acceptance criteria

- [x] Red first: the native fault replay gains last-fighter scenarios for each fighter on both sides, one with the imported fighter as loser and one as winner. They fail on ticket 01's candidate.
- [x] Imported loser: `$0DC` parks the body with no team-change request and no `$03F`. The round-live flag is cleared and the stock winner reaches `$0C3`, within the frame counts reconfirmed in ticket 01.
- [x] Imported winner: the fighter enters `$0C3` and plays its SVC win pose, mapped through `VERIFIED` rows with the SVC address that requests them. The win voice plays through Route F, verified one fighter at a time.
- [x] The next round starts and the match ends normally after a team wipe, on both sides.
- [x] Time over and draw (owner decision 2026-12-09): the imported time-over loser and both fighters of a draw enter `$0C4` and play the SVC time-over pose through `VERIFIED` rows; an imported time-over winner enters `$0C3` with its win pose. Each case on both sides, with the stock opponent in the matching stock state.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [x] Owner proof: in Rehearsal, the owner plays a KO on the last fighter, with the imported fighter both losing and winning, and confirms the round ends.
- [x] Stage counts (T/E/R/I) are recorded in the Resolution.
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Teste vermelho primeiro: cenários de último lutador para cada lutador nos dois lados, com o importado perdendo e vencendo. Falham no candidato do ticket 01._
- _[x] Importado perdendo: `$0DC` deixa o corpo deitado sem pedido de troca nem `$03F`. O indicador de round ativo apaga e o vencedor original chega a `$0C3`, dentro das contagens reconfirmadas no ticket 01._
- _[x] Importado vencendo: entra em `$0C3` e faz a pose de vitória do SVC, por linhas `VERIFIED` com o endereço do SVC. A voz de vitória toca pela Rota F, verificada um lutador por vez._
- _[x] O próximo round começa e a partida termina normalmente após a derrota da equipe inteira, nos dois lados._
- _[x] Fim de tempo e empate (decisão do dono, 09/12/2026): o importado que perde no tempo e os dois lutadores do empate entram em `$0C4` e fazem a pose de fim de tempo do SVC por linhas `VERIFIED`; o importado que vence no tempo entra em `$0C3` com a pose de vitória. Cada caso nos dois lados, com o adversário original no estado original correspondente._
- _[ ] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[x] Prova do dono: no Ensaio, KO no último lutador com o importado perdendo e vencendo; o round termina._
- _[x] Contagens T/E/R/I na resolução._
- _[x] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-03 — Verified pointers from ticket 01 (MAME 0.289 reconfirmation)

- **Stock KOF 2003 last-fighter KO thresholds already reconfirmed in MAME 0.289** (recorded in [ticket 01](01-ko-fall-lie-down-and-next-teammate-entry.md#mame-0289-ko-reconfirmation--reconfirmação-no-mame-0289)):
  - P1 last fighter (KO 3): lethal hit `6415` → `$0DA` (`98` frames) → `live=0` at `6417` (`H+2`) → `$0DC` parked immediately at `$040040` (`6514`) → winner `$0C3` at `6544` (`$360` at `6622`, `$361` at `6724`), cleared at `6735`.
  - P2 last fighter (KO 3, VS mode): lethal hit `5793` → `$0DA` (`96` frames) → `live=0` at `5795` (`H+2`) → P1 winner `$0C3` at `5862` (`$360` at `6069`, `$361` at `6141`) → P2 `$0DC` parked at `$040040` (`5890`), cleared at `6152`.
- **SVC win-pose hint observed in MAME 0.289:** in `svc-chunli-ko` (`timer=562D`), P2 selected the shorter win animation pair `$152`/`$153` instead of `$150`/`$151`; check SVC's win-pose selector routine when measuring `$150`/`$151` vs `$152`/`$153` for the trio.
- **KO plumbing & final-KO scream (`$3106`/`$310F`) already installed and verified:** `$0DA–$0DD` (all 36 KO scripts) and the relocated 16-row `$3100..$310F` universal voice table (`$0BA300`, cap `$018E96` raised to `$3F` in `match_install.py`) are live in `cand-ko`, with `$E004`–`$E006` wired into `$3106`/`$310F` and proven in `test_route_f_trio_runtime.py` (silent on `DOWN`, 1 Route F scream on final `K.O.`). Ticket 02 focuses on last-fighter parking/round-end assertions, `$0C3` SVC win poses, and Route F win voices.

_PT-BR: Os limiares de KO do último lutador (P1 e P2) já foram reconfirmados no MAME 0.289 no [ticket 01](01-ko-fall-lie-down-and-next-teammate-entry.md#mame-0289-ko-reconfirmation--reconfirmação-no-mame-0289). O ciclo `$0DA–$0DD` e o grito de K.O. final (`$E004`–`$E006` via tabela universal `$3100..$310F` realocada em `$0BA300` no `match_install.py`, slots `$3106`/`$310F`, mudo no `DOWN` e ativo no `K.O.` final) já estão instalados e provados no `cand-ko`. Na captura da Chun-Li no SVC (`timer=562D`), o P2 escolheu o par de vitória mais curto `$152`/`$153` em vez de `$150`/`$151` — conferir a rotina de escolha de pose de vitória do SVC ao implementar `$0C3` e as vozes de vitória._

### 2026-12-03 — Moved to the end of the stage (owner decision)

The imported-winner half of this ticket needs Guile, Dhalsim or Chun-Li to KO the opponent's last fighter. Until normals exist (ticket 05 onward) the imported fighters cannot deal damage, so neither the native fault replay nor the owner in Rehearsal can produce a real imported win. The owner judged the ticket infeasible now and moved it to the end of the stage: it is blocked by ticket 10, ticket 11 is blocked by it, and ticket 03 now depends on ticket 01 only. No code was changed for this ticket. By then the imported fighters can win by a real KO, so no test-only memory poke or time-over shortcut is needed.

_PT-BR: A metade "importado vence" deste ticket exige que Guile, Dhalsim ou Chun-Li nocauteiem o último adversário. Enquanto não houver normais (ticket 05 em diante), os importados não causam dano, então nem o replay de falhas nem o dono no Ensaio conseguem produzir uma vitória real do importado. O dono considerou o ticket inviável agora e o levou para o fim da etapa: ele passa a depender do ticket 10, o ticket 11 passa a depender dele e o ticket 03 passa a depender só do ticket 01. Nenhum código foi alterado para este ticket. Até lá os importados poderão vencer por KO real, sem poke de memória nem atalho de time over._

### 2026-12-06 — Win-pose variants seen in ticket 09

Seen in [ticket 09](09-measure-ko-while-guarding-in-kof-2003-and-svc.md#resolution)'s runs: stock `$0C3` also plays actions **`$362`/`$363`**, not only `$360`/`$361` (KOF 2003 winner Maxima, `runs/stand2`). The SVC winner (ID `$10`) played `$150` in some runs and `$152`/`$153` in others, with the same inputs on MAME 0.242 and 0.289. The choice seems to follow the round timer phase (HYPOTHESIS; ticket 01 saw the same). The mapping should cover every variant `$0C3` can pick. This ticket's criteria are unchanged.

_PT-BR: O `$0C3` original também toca `$362`/`$363`, e o vencedor no SVC alterna entre `$150` e `$152`/`$153`, aparentemente conforme a fase do relógio (hipótese). O mapeamento deve cobrir todas as variantes._

### 2026-12-06 — Hit-reaction baseline and team-wipe script from ticket 07

Start from `private/work/basic-combat-hits/cand-hits`. The lethal hit still reaches the KO path of ticket 01 (`$0DA`); on the final K.O. the KO scream `$3106` replaces the last fighter's lethal hit voice, and every earlier hit of the sequence (including non-final lethal hits that go DOWN) plays the heavy hit voice `$3103`. `trio_fault_replay.build_team_wipe_input_script` drives a full three-fighter wipe with ten standing-C swings per fighter, pauses that let the stun gauge drain (the dizzy state belongs to ticket 08) and 150-frame replacement gaps; `test_final_ko` in `test_route_f_trio_runtime.py` already uses it for the lead, second and third fighter on both sides. Reuse it for the win-pose and round-end proofs.

_PT-BR: Parta de `private/work/basic-combat-hits/cand-hits`. O golpe fatal ainda chega ao caminho de KO do ticket 01 (`$0DA`); no K.O. final o grito `$3106` substitui a voz de golpe fatal do último lutador, e os golpes anteriores da sequência (inclusive os fatais não finais que levam a DOWN) tocam a voz forte `$3103`. `trio_fault_replay.build_team_wipe_input_script` conduz a eliminação dos três lutadores com dez golpes C em pé por lutador, pausas para a barra de tontura esvaziar (o estado tonto é do ticket 08) e intervalos de 150 quadros entre trocas; o `test_final_ko` de `test_route_f_trio_runtime.py` já o usa para o primeiro, segundo e terceiro lutador nos dois lados. Reaproveite-o nas provas de pose de vitória e fim de round._

### 2026-12-09 — Approved guarding KO baseline from ticket 10

Start from the approved `private/work/basic-combat-kd/cand-guard` (program SHA-256 starts `03c89a32`). [Ticket 10](10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md#resolution--resolução) established that a last-fighter guarding KO parks at `$040040` and the stock winner reaches `$0C3` on the frame after neutral, for all three imports losing on either side. Preserve the 48-case `match.guard_replay` battery alongside the 792 established combat replays. Use the regular-hit KO path (`$0DA` to `$0DC`) to verify this ticket's imported loser criterion and collect final Basic Combat acceptance after the imported winner and match continuation proofs.

_PT-BR: Parta do `private/work/basic-combat-kd/cand-guard` aprovado (SHA-256 do programa começa com `03c89a32`). O ticket 10 mostrou que, no KO defendendo do último lutador, o corpo para em `$040040` e o vencedor original entra em `$0C3` no quadro seguinte à volta à postura neutra. Isso foi medido com os três importados perdendo nos dois lados. Preserve os 48 casos de `match.guard_replay` junto aos 792 replays de combate existentes. Use o caminho de KO por golpe normal (`$0DA` até `$0DC`) para comprovar o critério do importado derrotado neste ticket. Colha o aceite final do Combate Básico após as provas de vitória do importado e de continuação da partida._

### 2026-12-09 — Time over and draw added to this ticket (owner decision)

The owner asked to include the time-over loss and the draw game in this ticket. Measured before implementing: in stock KOF 2003 the time-over loser, and both fighters of a draw, enter `$0C4` (handler `$0408A6`, 37/37 fighters), which always plays `$368` and holds `$369`; the time-over winner enters `$0C3`. In SVC (MAME 0.289, Guile, Dhalsim and Chun-Li on P1, with the opponent's or the fighter's life capped by the research 16 harness) the time-over loser and both fighters of a draw play `$158` (requested at `$01B8A4`) and hold `$159`; the time-over winner goes through the win picker and played `$152` → `$153`. None of these animations carries a sound row.

_PT-BR: O dono pediu para incluir a derrota no tempo e o empate neste ticket. No KOF 2003 original, quem perde no tempo e os dois lutadores do empate entram em `$0C4` (handler `$0408A6`, 37/37 lutadores), que sempre toca `$368` e fica em `$369`; quem vence no tempo entra em `$0C3`. No SVC (MAME 0.289, Guile, Dhalsim e Chun-Li no P1, com a vida limitada pelo harness da pesquisa 16), quem perde no tempo e os dois do empate fazem `$158` (pedido em `$01B8A4`) e ficam em `$159`; quem vence no tempo passa pelo seletor de vitória e fez `$152` → `$153`. Nenhuma dessas animações tem som._

## Resolution / Resolução

Implemented on branch `impl/special-ops-basic-combat-02` (worktree `private/worktrees/special-ops-basic-combat-02`). Candidate `private/work/basic-combat-win/cand-win`. **Owner proof (2026-12-10):** the owner played several fights in Rehearsal on `cand-win` and approved the win poses and the time-over loss. Ticket closed.

- **What SVC and KOF do.** SVC's win picker `$01B012` chooses `$150` (button B held), `$152` (C held) or, with neither, a bit of a frame counter (the "timer phase" seen in tickets 01 and 09); `$01B04E` requests it and `$01B0C2` steps to the hold `$151`/`$153`. Each trio fighter has exactly these two pairs; the rival pose `$15D` is an empty 1–2 frame placeholder for all three. Stock `$0C3` (`$04072C`) idles, waits for the round end, picks a pose index from the fighter's 4-byte row of the relocated win table (`$A5DB6` → `$052C00`: `$D0+n` random pool, `$F0+` condition, an ID for a rival), by RNG or by the button held (`$A5DA6`), plays `$360`/`$362`/`$364`/`$366` until it ends and holds the next action. 29 of the 37 stock fighters use exactly two random poses; none uses four.
- **Why the trio could not win before.** The trio's rows in the relocated win table were `$FFFFFFFF`, an empty random pool: the stock picker would divide by zero. On `cand-guard`, `$0C3` fell into the guard and an imported winner never let the fight scene close.
- **Mapping (KOF rule picks, SVC draws).** `$0C3` is a `VERIFIED` row: `$360`/`$361` ← SVC `$150`/`$151`, `$362`/`$363` ← `$152`/`$153`. `$0C4` is `VERIFIED`: `$368`/`$369` ← `$158`/`$159`. Each Fighter Declaration states `win_poses` (2 for the trio, from `kof_compiler.WIN_POSE_COUNT`) and the match stage writes `$D0 $D1 $FF $FF` into the slot's win row; a missing count keeps the terminators, an out-of-range one is refused. Holding A or C after the final K.O. picks the first pose and B or D the second (stock `$A5DA6` for two poses); with no button the stock picker chooses.
- **Win sounds through Route F.** The trio's win animations play six SVC sound rows used by no other animation: Guile `$9CC` (`$150`) and `$9CB` (`$152`), Dhalsim `$A19` (both), Chun-Li `$980` (`$150`), `$999` twice and `$99A` (`$152`). They are Route F samples 25–30 (`trio_route_f.json`, each with its `svc_row`), routed per cue like the attack effects; the unvoiced control keeps them silent. Guile's two match the two round-win voices of guile-adelheid-slot ticket 33.
- **Red first.** The new native replay `match.last_fighter_replay` has 42 cases: for each fighter on each side, the imported last fighter losing, the imported fighter winning (no button, A held, B held), the time-over loss, the time-over win and the draw. Every KO is a real standing-C KO; no life or KO flag is written. On `cand-guard` the 6 loser cases already passed (tickets 01 and 10 had installed the lie-down and parking) and all 36 win, time-over and draw cases failed.
- **Green.** `cand-win`: 42/42 PASS. Loser: `$0DA` (96 f) → `$0DC` parked at `$040040`, no team-change request, no `$03F`, round-live flag off on the frame after the KO bit, stock winner in `$0C3` 68–70 frames after the KO (the frame after it is back in Standing Idle). Winner: `$0C3` 65–88 frames after the final KO, the SVC pose for its SVC length and poses (Guile 38/45 f, Dhalsim 130/127 f, Chun-Li 24/136 f), then the hold; its Route F sounds inside it (Chun-Li `$152`: three). Time over: `$0C4` or `$0C3` on the time-over frame, the stock opponent in the matching state until the scene closes; `$368` lasts 27/5/20 f. In every case the fight scene closes and the next fight goes live (after a draw, about 5,500 frames later, as in a stock-only control). In this VS setup a team wipe ends the match; there is no second round to start.
- **Determinism and sound.** Two builds give 20 identical ROM hashes (`271-pd.bin` SHA-256 starts `4dc3e8e8`, `route-f.bin` `297a30b7`); `271-v1c.v1`, `271-v2c.v2`, `271-m1c.m1` and the `$016CC2` table match stock.
- **Regression battery (stopped by the owner).** After approving the Rehearsal, the owner chose on 2026-12-10 to stop the battery and close. By then on `cand-win`: `trio_fault_replay` had run 464 of its 792 cases, all PASS; `match.guard_replay` passed 48/48 imported cases and its stock controls; `idle_native_replay` passed. `idle_proof`, `intro_proof` and the Route F runtime tests were not run on this candidate, so that criterion stays unchecked. The repository suite (`pytest tools/kof2003 tools/roadmap`, 1,026 passed) fails the same 11 tests on this branch as on the starting commit `5913789` in the same worktree, none of them in the code this ticket changed.
- **Rehearsal.** `Jogar-Ensaio.cmd` opens `cand-win` (`-Smoke` exit 0, 100% native). `-Demo Ultimo`, `-Demo VitoriaA`, `-Demo VitoriaB`, `-Demo Tempo` and `-Demo Empate` replay the test inputs.
- **Stage counts.** T = 24 new pytest cases and 42 native replay cases. E = 3 (replay pacing and per-KO pauses for the imported attacker, scene and round-flag boundaries, code-review fixes). R = 0 (the owner's time-over and draw request is a scope addition, not a defect). I = 1 (Chun-Li's two `$152` rows are classed as voices from their M1 priority byte `$20`, shared with Guile's confirmed win voices; not confirmed by ear).
- **Known limits.** Victory screens stay out of scope. The universal matrix rows apply to every compiled SVC fighter, but only the trio was measured.

_PT-BR:_

- _**Prova do dono (10/12/2026):** o dono jogou várias lutas no Ensaio com o `cand-win` e aprovou as poses de vitória e a derrota no tempo. Ticket fechado._
- _**SVC e KOF.** O seletor do SVC (`$01B012`) escolhe `$150` (B segurado), `$152` (C segurado) ou, sem botão, um bit de um contador de quadros (a "fase do relógio" vista nos tickets 01 e 09); `$01B04E` pede a pose e `$01B0C2` passa à pose parada `$151`/`$153`. Cada lutador do trio tem exatamente esses dois pares; a pose de rival `$15D` é um quadro vazio nos três. O `$0C3` original (`$04072C`) escolhe um índice na linha de 4 bytes do lutador na tabela de vitória realocada (`$A5DB6` → `$052C00`), por sorteio ou pelo botão segurado (`$A5DA6`), toca `$360`/`$362`/`$364`/`$366` até o fim e fica na ação seguinte. 29 dos 37 originais usam exatamente duas poses sorteadas; nenhum usa quatro._
- _**Por que o trio não podia vencer.** As linhas do trio na tabela de vitória eram `$FFFFFFFF`, um sorteio vazio que faria o jogo dividir por zero. No `cand-guard`, o `$0C3` caía na guarda e o importado vencedor nunca deixava a luta terminar._
- _**Mapeamento (o KOF escolhe, o SVC desenha).** `$0C3` e `$0C4` são linhas `VERIFIED`: `$360`/`$361` ← `$150`/`$151`, `$362`/`$363` ← `$152`/`$153`, `$368`/`$369` ← `$158`/`$159`. A Declaração do Lutador informa `win_poses` (2 no trio) e o estágio de partida escreve `$D0 $D1 $FF $FF` na linha do slot. Segurar A ou C depois do K.O. final escolhe a primeira pose e B ou D a segunda; sem botão, o jogo sorteia._
- _**Sons pela Rota F.** Seis linhas de som do SVC, exclusivas das poses de vitória (Guile `$9CC`/`$9CB`, Dhalsim `$A19`, Chun-Li `$980`, `$999` e `$99A`), viraram as amostras 25–30 da Rota F; o controle sem voz fica mudo._
- _**Vermelho e verde.** O replay nativo `match.last_fighter_replay` tem 42 casos, todos com KOs reais. No `cand-guard` os 6 casos de derrota do importado já passavam (tickets 01 e 10) e os 36 de vitória, tempo e empate falharam. No `cand-win`, 42/42 passam: corpo deitado e parado sem pedido de troca, vencedor original em `$0C3`, pose do SVC com a duração e os desenhos do SVC e os sons da Rota F, `$0C4` no fim do tempo, e a luta segue para a próxima como no original (após o empate, uns 5.500 quadros depois, igual ao controle original). Nesta configuração de VS a derrota da equipe encerra a partida; não existe segundo round._
- _**Determinismo, bateria e Ensaio.** Duas montagens com 20 hashes iguais; som original intacto. A bateria foi interrompida pelo dono após o aceite (10/12/2026): `trio_fault_replay` 464 de 792 casos, todos PASS; `guard_replay` 48/48 e os controles originais; `idle_native_replay` passou; `idle_proof`, `intro_proof` e os testes de Rota F não rodaram neste candidato, por isso o critério da bateria fica desmarcado. A suíte do repositório falha nos mesmos 11 testes nesta branch e no commit de partida `5913789`, nenhum no código alterado por este ticket. O `Jogar-Ensaio.cmd` abre o `cand-win`, com as demos `-Demo Ultimo`, `VitoriaA`, `VitoriaB`, `Tempo` e `Empate`._
- _**Contagens.** T = 24 casos de pytest e 42 casos nativos; E = 3; R = 0; I = 1 (as duas linhas da Chun-Li em `$152` classificadas como voz pelo byte de prioridade do M1)._
- _**Limites conhecidos.** As telas de vitória seguem fora do escopo. As linhas da matriz valem para qualquer lutador do SVC compilado, mas só o trio foi medido._
