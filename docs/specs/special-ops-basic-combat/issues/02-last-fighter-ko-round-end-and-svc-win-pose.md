---
title: "Last-fighter KO, round end and SVC win pose"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 02 Last-fighter KO, round end and SVC win pose

[Parent specification](../spec.md) · Delivery 1 of 5

## What to build

The round ends correctly when the last fighter of a team falls, whichever side has the imported fighters.

- **Imported fighter is the last to fall:** the body lies down and stays visible, with no team-change request and no `$03F`. The round ends, and the stock winner enters `$0C3`.
- **Imported fighter wins:** after the opponent's last fighter falls, the imported fighter plays its own SVC win pose in `$0C3`.

The match then continues into the next round or ends as in stock KOF 2003.

**Owner decision (2026-12-03):** the imported winner shows its SVC win pose. This brings the win pose into Basic Combat. Victory screens stay out of scope. Measure in SVC which win animation each fighter plays (research 16 saw `$150`/`$151`) and how SVC picks it. Map it to the actions stock `$0C3` plays (`$360`/`$361`). The win voice comes through Route F.

_PT-BR: O round termina direito quando cai o último lutador de uma equipe, seja qual for o lado dos importados. Se o importado é o último a cair, o corpo fica deitado e visível, sem pedido de troca nem `$03F`. O round termina e o vencedor original entra em `$0C3`. Se o importado vence, depois que cai o último adversário ele faz a própria pose de vitória do SVC em `$0C3`. A partida segue para o próximo round ou termina como no KOF 2003 original. **Decisão do dono (03/12/2026):** o vencedor importado mostra a pose de vitória do SVC. Com isso a pose de vitória entra no Combate Básico; as telas de vitória seguem fora do escopo. Medir no SVC qual animação de vitória cada lutador toca (a pesquisa 16 viu `$150`/`$151`) e como o SVC a escolhe. Mapeá-la nas ações que o `$0C3` original toca (`$360`/`$361`). A voz de vitória vem pela Rota F._

## Blocked by

- [01 KO fall, lie-down and next-teammate entry](01-ko-fall-lie-down-and-next-teammate-entry.md)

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
- **KO plumbing already installed & final-KO scream routing (`$3106`):** `$0DA–$0DD` (all 36 KO scripts) are live in `cand-ko`, and the three verified SVC KO voice samples (`$E004` Guile, `$E005` Dhalsim, `$E006` Chun-Li) are already packed in `trio_route_f.json` / `route-f.bin` and declared in `sound.bin`. MAME 0.289 + `$019402`/`$0194E8`/`$019528` confirmed that stock KOF 2003 never puts the KO scream in `$19E` (silent on `DOWN`); instead, only on a round-ending final K.O. does `$0194E8` spawn the `"SOUND   "` task (`$019528`) that calls `$016A70($3106)` (or `$310F` in `$0DD`) with `+$1E(a4)` holding the defeated fighter ID (stock `$018E6E` caps IDs at `$24`). Ticket 02 wires `$E004`–`$E006` into that final-KO `$3106` path alongside `$0C3` win poses and win voices.

_PT-BR: Os limiares de KO do último lutador (P1 e P2) já foram reconfirmados no MAME 0.289 no [ticket 01](01-ko-fall-lie-down-and-next-teammate-entry.md#mame-0289-ko-reconfirmation--reconfirmação-no-mame-0289), e o ciclo `$0DA–$0DD` já está instalado no `cand-ko`. Na captura da Chun-Li no SVC (`timer=562D`), o P2 escolheu o par de vitória mais curto `$152`/`$153` em vez de `$150`/`$151`. Além disso, confirmamos no MAME 0.289 e em `$019402`/`$0194E8`/`$019528` que no KOF 2003 original o grito de KO só dispara no K.O. final via `$3106` (`$018E6E`, hoje limitado ao ID `$24`), nunca no `$19E` do `DOWN`: as 3 vozes de KO do trio (`$E004`–`$E006`) já estão verificadas e empacotadas em `trio_route_f.json`/`route-f.bin` para o ticket 02 ligá-las no caminho real do K.O. final junto com a pose e voz de vitória em `$0C3`._
