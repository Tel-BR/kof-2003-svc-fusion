---
id: 04
title: "Compare fighter import effort in both directions"
label: wayfinder:task
mode: AFK
status: open
assignee:
blocked_by: []
research:
---

## Question

Gather the evidence needed to decide the scope of the first cross-game Versus proof. Specify and run a small KOF 2003 → SVC fighter conversion using a working SVC reference, as called for by [ADR 0001](../../../adr/0001-kof-2003-base-for-first-import.md). Compare that test with the measured SVC → KOF 2003 import work. Record what ran, what was reusable, what required manual work for the fighter, and what could carry over to a second fighter. Record the remaining feasibility gaps for the next decision.

_PT-BR: reunir a evidência necessária para decidir o escopo da primeira prova do Versus entre os dois jogos. Especificar e executar um teste pequeno de conversão de um lutador de KOF 2003 → SVC com uma referência funcional do SVC, como prevê a [ADR 0001](../../../adr/0001-kof-2003-base-for-first-import.md). Comparar o teste com o trabalho medido de importação de SVC → KOF 2003. Registrar o que rodou, o que foi reaproveitável, o que exigiu trabalho manual para o lutador e o que serviria para um segundo lutador. Registrar as dúvidas de viabilidade que restarem para a próxima decisão._

## Notes

Use `/to-spec` before running the conversion. The current [SVC runtime test](../../base-direction/tickets/10-svc-native-cost.md) reached an interpreted round with incomplete rendering. The conversion comparison and verification of a native SVC runtime answer different feasibility questions. Record the execution environment and its limits with the test results. Keep game data and experimental outputs under `private/`.

_PT-BR: usar `/to-spec` antes de executar a conversão. O [teste atual do SVC no runtime](../../base-direction/tickets/10-svc-native-cost.md) chegou a um round interpretado com renderização incompleta. A comparação das conversões e a verificação de um runtime nativo para o SVC respondem a perguntas de viabilidade diferentes. Registrar o ambiente de execução e seus limites junto aos resultados. Manter os dados dos jogos e as saídas de experimentos em `private/`._
