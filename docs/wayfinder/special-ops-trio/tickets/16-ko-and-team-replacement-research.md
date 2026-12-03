---
id: "16"
title: "Measure KO and team replacement in KOF 2003 and SVC Chaos"
label: wayfinder:research
mode: AFK
status: open
assignee:
blocked_by: []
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
