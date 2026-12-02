---
title: "Fix systemic crouch animation mapping and audit SVC universal animation indices"
triage: ready-for-agent
status: open
touches: [import-tools]
---

# 02 Fix systemic crouch animation mapping and audit SVC universal animation indices

[Parent specification](../spec.md)

## What to build

Using the red-capable harness from ticket 01 and Phases 3–6 of `/diagnosing-bugs`, diagnose and fix the shared animation-index mapping error in the universal compiler (`kof_compiler.py`) that causes all three Imported Characters (Guile, Dhalsim, Chun-Li) to display crouch-guard artwork when holding down (`$004` Stand to Crouch, `$005` Crouch Idle, `$006` Crouch to Stand).

Form ranked falsifiable hypotheses first, verify the genuine SVC Chaos animation indices for neutral crouch entry, idle, exit and crouch turn across all three donor tables (checking whether the index is uniform across SVC fighters or needs a Fighter Declaration field), and audit the rest of the universal state matrix in `kof_compiler.py` so verified mappings and unverified placeholder indices are clearly separated. Add regression tests proving that the shared mapping compiles genuine neutral crouch animations for the whole trio without per-fighter hacks, and confirm the crouch check in the ticket 01 harness turns green.

_PT-BR: Usando o harness do ticket 01 e as Fases 3–6 do `/diagnosing-bugs`, diagnosticar e corrigir o erro compartilhado de mapeamento de índices de animação no compilador universal (`kof_compiler.py`) que faz os três Personagens Importados (Guile, Dhalsim, Chun-Li) exibirem defesa agachada ao segurar para baixo (`$004`, `$005`, `$006`)._

_Listar hipóteses falseáveis ranqueadas, confirmar nos dumps do SVC do dono os índices reais de agachar neutro (entrada, parado, saída e virada agachada) nos três lutadores (verificando se o índice é uniforme no SVC ou se pede campo na Declaração do Lutador) e auditar os demais índices da matriz universal em `kof_compiler.py`, separando claramente o que já foi verificado do que ainda é placeholder não verificado. Adicionar testes de regressão sem gambiarras por lutador e confirmar que a checagem de agachar no harness do ticket 01 fica verde._

## Blocked by

- [01 Reproducible native fault harness for the 5 trio failure patterns](01-reproducible-native-fault-harness.md)

## Acceptance criteria

- [ ] Ranked falsifiable hypotheses and the confirmed root cause are recorded in the resolution (Phases 3–4 of `/diagnosing-bugs`).
- [ ] Holding down on Guile, Dhalsim and Chun-Li plays genuine neutral crouch (stand-to-crouch, crouch idle, crouch-to-stand) verified against the donor SVC tables, never crouch-guard.
- [ ] The universal SVC animation index table in the compiler clearly distinguishes verified indices from unverified future-stage entries so future fighters cannot silently inherit wrong animations.
- [ ] Automated regression tests fail on the old crouch-guard indices and pass for all three fighters (plus the ticket 01 crouch harness check turns green).
- [ ] Existing selection, HUD, intro, Route F, Standing Idle and switch-return tests remain green; no game data leaves `private/`.

_PT-BR:_

- _[ ] Hipóteses ranqueadas e causa raiz confirmada ficam registradas na resolução (Fases 3–4 do `/diagnosing-bugs`)._
- _[ ] Segurar para baixo em Guile, Dhalsim e Chun-Li exibe o agachar neutro autêntico conferido nas tabelas do SVC, nunca defesa agachada._
- _[ ] A tabela universal de índices SVC no compilador separa claramente índices verificados de entradas futuras ainda não verificadas, evitando herança silenciosa de animações erradas em novos lutadores._
- _[ ] Testes automatizados de regressão falham nos índices antigos e passam no trio inteiro (junto com a checagem de agachar do harness do ticket 01)._
- _[ ] Todas as regressões existentes permanecem verdes e nenhum dado dos jogos sai de `private/`._
