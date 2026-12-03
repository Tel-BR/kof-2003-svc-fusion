---
id: "16"
title: "Measure KO and team replacement in KOF 2003 and SVC Chaos"
label: wayfinder:research
mode: AFK
status: closed
assignee: claude
blocked_by: []
research: research/16-ko-and-team-replacement-research:docs/wayfinder/special-ops-trio/research/16-ko-and-team-replacement-research.md
---

# 16 Measure KO and team replacement in KOF 2003 and SVC Chaos

## Question

What happens from zero HP through KO and lie-down in both games, and what advances KOF 2003 from the defeated fighter to the next teammate or ends the round? Start from the [Basic Combat handoff](../../../specs/trio-runtime-bug-diagnosis/basic-combat-handoff.md#1-owner-priority-ko-lie-down-and-ko-exit-first). In `cand-hardened`, the documented failure returns the defeated fighter to `$000` and stalls on `DOWN`.

- In stock KOF 2003, measure the KO and lie-down states, their transitions and timing, the routine that schedules or enters `$03F`, and when the incoming fighter regains control. Observe the outcomes both with a teammate available and on the last fighter. Distinguish KO replacement from a normal switch or Quick Shift.
- In stock SVC, observe KO and lie-down for Guile, Dhalsim and Chun-Li. Record the relevant state or animation identifiers and timing through round end. Compare equivalent KO phases and use KOF 2003 as the reference for the team transition.
- Record versions, scenarios and how to reproduce the observations. Separate verified facts from hypotheses, including the `$03F` lead in [earlier KOF 2003 research](../../from-scratch-fighter/research/04-neutral-template-and-engine-boundary.md). Keep raw captures and traces under `private/`. The findings inform the first Basic Combat implementation work.

### Português (Brasil)

O que acontece da vida zerada até o KO e a queda nos dois jogos, e o que faz o KOF 2003 passar do lutador derrotado ao próximo parceiro ou encerrar o round? Parta do [handoff de Combate Básico](../../../specs/trio-runtime-bug-diagnosis/basic-combat-handoff.md#1-owner-priority-ko-lie-down-and-ko-exit-first). No `cand-hardened`, a falha documentada devolve o lutador derrotado a `$000` e deixa o round parado em `DOWN`.

- No KOF 2003 original, meça os estados de KO e de queda, as transições e durações, a rotina que programa ou entra em `$03F` e o momento em que o lutador que entra recupera o controle. Observe o caso com parceiro disponível e o do último lutador. Identifique o que distingue a entrada por KO da troca normal e do Quick Shift.
- No SVC original, observe o KO e a queda de Guile, Dhalsim e Chun-Li. Registre os identificadores de estado ou animação e os tempos até o encerramento do round. Compare as fases equivalentes do KO e use o KOF 2003 como referência para a transição de equipe.
- Registre versões, cenários e como reproduzir as observações. Distinga fatos verificados de hipóteses, inclusive a pista de `$03F` na [pesquisa anterior sobre KOF 2003](../../from-scratch-fighter/research/04-neutral-template-and-engine-boundary.md). Mantenha capturas e traces brutos em `private/`. Os resultados orientam o primeiro trabalho de implementação do Combate Básico.

## Resolution

Findings: `git show research/16-ko-and-team-replacement-research:docs/wayfinder/special-ops-trio/research/16-ko-and-team-replacement-research.md` (commit `87c01f5`). Raw runs, harnesses and the private disassembly: `private/research-wt/16/` (`README.txt` has the commands).

- **KOF 2003 KO (verified in MAME runs).** The lethal hit holds the ordinary reaction (`$0F0`/`$0FE`) for 1 frame. The next frame sets the KO bit and commits `$0DA` (KO fall, 47 to 98 frames, depending on the hit's reaction script). `$0DA` ends in `$0DC` (lie-down, action `$197`, handler `$03FFBC`).
- **Teammate available.** `$0DC` calls `$027CE6`, which raises the team-change request (bit 3 of `+$DE`). One frame later the arbiter (`$02426C` → `$0244F8` → `$024536`) takes the KO branch `$02461A` and commits `$03F` on the incoming fighter at `$024666`. `$03F` lasts 20 frames (`$384` ×17, `$385` ×3), starts 320 px behind the defeated fighter's X and lands on it. The fighter is in `$000` on frame 21 and obeys input on frame 22. Lethal hit to `$03F`: 54 and 49 frames. The round timer keeps running.
- **Last fighter.** `$0DC` parks the body (`$040040`) with no request and no `$03F`. The round task (`$00C2C2`, team-wipe test `$00DC4E`) clears the live flag `$107D60` one frame after the KO bit. The winner enters `$0C3` 129 frames after the hit.
- **KO vs normal switch vs Quick Shift.** All three meet at `$024536`. The KO bit selects `$03F`. The normal switch (`$039` → `$038`) was measured at runtime. Quick Shift (bit 4 of `+$DE` → `$060`) is static reading only; five scripted attempts did not trigger it.
- **`$03F` lead from research 04: confirmed, with one correction.** It needs the `$0DC` request, not just the KO bit. Research 04's reading of `$0DC` as a guard-crush follow-up that returns to `$000` is refuted.
- **SVC (verified).** Guile, Dhalsim and Chun-Li share one KO sequence, frame for frame. The timer freezes at the hit (H), and the fighter is frozen to H+15. The sequence is `$11B` (30) → `$11F` (26) → `$135` (10) → `$139` (19) → `$148` (10). Round-end handlers start at H+111, the winner pose at H+162 and the next round at H+263. KOF 2003 governs the team transition.
- **Why `cand-hardened` stalls (static reading).** 700 of the 709 state slots of IDs `$30`–`$32` point to the fallback `$0BA140`, including `$0DA`, `$0DC`, `$03F`, `$0F0`, `$0FE` and `$0C3`. `$0DA` is turned into `$000`, `$0DC` never runs and no request is raised. The fix contract for the KO delivery: `$0DA` ends in `$0DC`; `$0DC` calls `$027CE6` and never commits `$000`; the incoming fighter has a real `$03F`; the winner has `$0C3`; each fighter has the actions those states play.
- **Limits.** Measured on MAME 0.242 in the Linux VM; the owner's MAME 0.289 was not reachable from it. The ROM hashes match earlier research. Repeat the runs on 0.289 or the native player before using these numbers as test thresholds. Not run: air or throw KOs, time-over, double KO, P2-side KOs, more than one SVC attack, and the candidate at runtime.

_PT-BR: No KOF 2003, o golpe fatal deixa o lutador 1 quadro na reação comum. No quadro seguinte o jogo entra em `$0DA`, a queda de KO, que dura de 47 a 98 quadros. Depois vem `$0DC`, o lutador deitado. Se ainda há parceiro, `$0DC` chama `$027CE6` e pede a troca. No quadro seguinte o árbitro (`$024536` → `$02461A`) põe o próximo lutador em `$03F` (`$024666`), um salto de entrada de 20 quadros. O lutador volta ao controle no 22º quadro. No último lutador não há `$03F`: o round acaba e o vencedor entra em `$0C3`. A pista de `$03F` da pesquisa 04 está confirmada, mas o gatilho é o pedido feito em `$0DC`, não o KO sozinho. No SVC, Guile, Dhalsim e Chun-Li têm a mesma sequência de KO, quadro a quadro. O `cand-hardened` volta a `$000` porque 700 dos 709 estados dos IDs `$30`–`$32` apontam para o handler de reserva `$0BA140`. Assim `$0DC` nunca roda e a troca nunca é pedida. As medidas vêm do MAME 0.242; confirme-as no 0.289 ou no player nativo antes de virarem limites de teste._
