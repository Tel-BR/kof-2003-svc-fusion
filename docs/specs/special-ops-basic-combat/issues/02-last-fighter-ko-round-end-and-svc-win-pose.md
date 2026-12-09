---
title: "Last-fighter KO, round end and SVC win pose"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 02 Last-fighter KO, round end and SVC win pose

[Parent specification](../spec.md) · Delivery 1 of 5, moved to the end of the stage: runs after ticket 10, before ticket 11 (owner decision 2026-12-03)

## What to build

The round ends correctly when the last fighter of a team falls, whichever side has the imported fighters.

- **Imported fighter is the last to fall:** the body lies down and stays visible, with no team-change request and no `$03F`. The round ends, and the stock winner enters `$0C3`.
- **Imported fighter wins:** after the opponent's last fighter falls, the imported fighter plays its own SVC win pose in `$0C3`.

The match then continues into the next round or ends as in stock KOF 2003.

**Owner decision (2026-12-03):** the imported winner shows its SVC win pose. This brings the win pose into Basic Combat. Victory screens stay out of scope. Measure in SVC which win animation each fighter plays (research 16 saw `$150`/`$151`) and how SVC picks it. Map it to the actions stock `$0C3` plays (`$360`/`$361`). The win voice comes through Route F.

_PT-BR: O round termina direito quando cai o último lutador de uma equipe, seja qual for o lado dos importados. Se o importado é o último a cair, o corpo fica deitado e visível, sem pedido de troca nem `$03F`. O round termina e o vencedor original entra em `$0C3`. Se o importado vence, depois que cai o último adversário ele faz a própria pose de vitória do SVC em `$0C3`. A partida segue para o próximo round ou termina como no KOF 2003 original. **Decisão do dono (03/12/2026):** o vencedor importado mostra a pose de vitória do SVC. Com isso a pose de vitória entra no Combate Básico; as telas de vitória seguem fora do escopo. Medir no SVC qual animação de vitória cada lutador toca (a pesquisa 16 viu `$150`/`$151`) e como o SVC a escolhe. Mapeá-la nas ações que o `$0C3` original toca (`$360`/`$361`). A voz de vitória vem pela Rota F._

## Blocked by

- [01 KO fall, lie-down and next-teammate entry](01-ko-fall-lie-down-and-next-teammate-entry.md)
- [10 Standing and crouching defense, guarding KO and stage approval](10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md)

## Acceptance criteria

- [ ] Red first: the native fault replay gains last-fighter scenarios for each fighter on both sides, one with the imported fighter as loser and one as winner. They fail on ticket 01's candidate.
- [ ] Imported loser: `$0DC` parks the body with no team-change request and no `$03F`. The round-live flag is cleared and the stock winner reaches `$0C3`, within the frame counts reconfirmed in ticket 01.
- [ ] Imported winner: the fighter enters `$0C3` and plays its SVC win pose, mapped through `VERIFIED` rows with the SVC address that requests them. The win voice plays through Route F, verified one fighter at a time.
- [ ] The next round starts and the match ends normally after a team wipe, on both sides.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: in Rehearsal, the owner plays a KO on the last fighter, with the imported fighter both losing and winning, and confirms the round ends.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Teste vermelho primeiro: cenários de último lutador para cada lutador nos dois lados, com o importado perdendo e vencendo. Falham no candidato do ticket 01._
- _[ ] Importado perdendo: `$0DC` deixa o corpo deitado sem pedido de troca nem `$03F`. O indicador de round ativo apaga e o vencedor original chega a `$0C3`, dentro das contagens reconfirmadas no ticket 01._
- _[ ] Importado vencendo: entra em `$0C3` e faz a pose de vitória do SVC, por linhas `VERIFIED` com o endereço do SVC. A voz de vitória toca pela Rota F, verificada um lutador por vez._
- _[ ] O próximo round começa e a partida termina normalmente após a derrota da equipe inteira, nos dois lados._
- _[ ] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: no Ensaio, KO no último lutador com o importado perdendo e vencendo; o round termina._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._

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
