---
label: wayfinder:map
title: "Map: KOF 2003 and SVC Chaos Versus fusion"
status: open
---

# Map: KOF 2003 and SVC Chaos Versus fusion

## Destination

Define the scope and acceptance criteria for a future local Versus mode. Every playable fighter and stage from both games is available under either ruleset. Both versions of each Shared Character can be selected in either mode. Before each fight, the players choose one Base Game whose original rules govern both sides. SVC uses 1v1 and KOF 2003 uses team play.

_PT-BR: definir o escopo e os critérios de aceitação de um futuro modo Versus local. Todos os lutadores jogáveis e cenários dos dois jogos ficam disponíveis sob qualquer um dos conjuntos de regras. As duas versões de cada personagem compartilhado podem ser selecionadas em qualquer modo. Antes de cada luta, os jogadores escolhem um jogo base cujas regras originais valem para os dois lados. O SVC usa 1x1 e o KOF 2003 usa equipes._

## Notes

- The owner confirmed the destination above. Local Versus is the first mode for the fusion. Use the [project glossary](../../../GLOSSARY.md).
- [Direction decision](../base-direction/tickets/11-direction-decision.md) chose KOF 2003 for the first import. Before expanding the roster, compare the measured work from that import with a small conversion in the reverse direction using a working SVC reference. In the future Versus mode, the Base Game is chosen for each fight.
- The [native KOF 2003 test](../base-direction/tickets/09-run-kof2003-port.md) passed. MAME is the working SVC reference for the conversion probe. The [SVC interpreter run in the port](../base-direction/tickets/10-svc-native-cost.md) had missing graphics, and native SVC support still needs verification.
- Use [Compare fighter import effort in both directions](tickets/04-compare-import-effort.md) to choose the fights, stages and checks in [Smallest proof of cross-game Versus](tickets/03-first-cross-game-match.md).
- Record the acceptance criteria here through the decision tickets. The implementation spec follows the map. Keep game data and experimental outputs under `private/`.

_PT-BR:_

- _O dono confirmou o destino acima. Versus local é o primeiro modo da fusão. Use o [glossário do projeto](../../../GLOSSARY.md)._
- _[Direction decision](../base-direction/tickets/11-direction-decision.md) definiu KOF 2003 para a primeira importação. Antes de ampliar o elenco, compare o trabalho medido nessa importação com um teste pequeno no sentido inverso, usando uma execução funcional do SVC como referência. No futuro Versus, o jogo base é escolhido para cada luta._
- _O [teste nativo do KOF 2003](../base-direction/tickets/09-run-kof2003-port.md) passou. O MAME é a referência funcional do SVC para a prova de conversão. A [execução do SVC no interpretador do port](../base-direction/tickets/10-svc-native-cost.md) teve gráficos ausentes, e o suporte nativo ao SVC ainda precisa ser verificado._
- _Use [Compare fighter import effort in both directions](tickets/04-compare-import-effort.md) para escolher lutas, cenários e verificações em [Smallest proof of cross-game Versus](tickets/03-first-cross-game-match.md)._
- _Registre os critérios de aceitação pelos tickets de decisão. A especificação de implementação vem depois do mapa. Mantenha os dados dos jogos e as saídas de experimentos em `private/`._

## Decisions so far

<!-- Add one linked entry per resolved ticket. The confirmed destination is recorded above. -->

- [Rules fidelity in local Versus](tickets/01-rules-fidelity.md): Native matchups require deterministic frame-by-frame MVS state equivalence in recorded KOF 2003 3v3 and SVC 1v1 reference matches; Imported Characters adopt the chosen Base Game's meter, round/team flow, full Exceed ↔ Leader Super conversion ([ADR 0007](../../adr/0007-imported-exceeds-become-leader-supers.md)), Super Cancel (+1 stock into Super or Leader Super in KOF 2003) and MAXIMUM Cancel Anywhere rules ([ADR 0003](../../adr/0003-imported-cancels-come-from-svc-data.md)), universal movement/throws/rolls/Front Step, full Multi-Shift with Change Attack, proportional health-fraction damage scaling, and both Shared Character versions usable across P1 and P2 (at most one version per 3-person team in KOF 2003). / _Lutas nativas exigem equivalência determinística quadro a quadro com o MVS em replays de referência 3x3 (KOF 2003) e 1x1 (SVC); Personagens Importados seguem barra, progressão, conversão integral Exceed ↔ Leader Super ([ADR 0007](../../adr/0007-imported-exceeds-become-leader-supers.md)), Super Cancel (+1 estoque em Super ou Leader Super no KOF 2003) e Cancel Anywhere do MAXIMUM ([ADR 0003](../../adr/0003-imported-cancels-come-from-svc-data.md)), movimentação/arremessos/esquivas/Front Step universais, Multi-Shift completo com Change Attack, dano proporcional à barra de vida e uso livre das duas versões de um Personagem Compartilhado entre P1 e P2 (no máximo uma versão por trio no KOF 2003)._
- [Complete fighter and stage inventory](tickets/02-fighter-and-stage-inventory.md): Complete Versus roster has 72 selectable fighter entries (36 KOF 2003 + 36 SVC): 60 visible slots covering 66 entries (all regular fighters, all 10 MVS code-unlocked mid-bosses directly visible without codes, and 6 Shared Character slots using normal press = Base Game native version and Start + confirm = Donor Game version with live visual feedback, blocking the other version on the same KOF 2003 3v3 team) plus 6 overpower final bosses (Adelheid, Mukai, Serious Mr. Karate, Shin Akuma, Princess Athena, Red Arremer) in an unmarked hidden cursor region with no secret code; stage inventory (future implementation phase) includes all regular and boss stages from both games (10 SVC + all KOF 2003 regular and boss stages), with each time-of-day variation getting its own separate entry. / _Elenco completo do Versus com 72 entradas jogáveis (36 KOF 2003 + 36 SVC): 60 slots visíveis cobrindo 66 entradas (todos os regulares, os 10 subchefes de código do MVS diretamente visíveis sem código e 6 slots de Personagens Compartilhados com clique normal = versão nativa do Jogo Base e Start + confirmar = versão do Doador com feedback visual, bloqueando a outra versão no mesmo trio 3x3 do KOF 2003) mais 6 chefes finais overpower (Adelheid, Mukai, Serious Mr. Karate, Shin Akuma, Princesa Athena, Red Arremer) em região oculta sem moldura nem código especial; inventário de cenários (fase futura de implantação) inclui todos os cenários normais e de chefe dos dois jogos (10 do SVC + todos os normais e chefes do KOF 2003), com cada variação de horário do dia em entrada própria._

- [Compare fighter import effort in both directions](tickets/04-compare-import-effort.md): MAME verified a single KOF 2003 damage conversion in a live SVC 1v1. The comparison records reusable work and the remaining gaps for independent fighter slots and native SVC. / _O MAME verificou a conversão de um valor de dano do KOF 2003 numa luta 1x1 do SVC. A comparação registra o trabalho reaproveitável e as lacunas para slots próprios e SVC nativo._

- [Smallest proof of cross-game Versus](tickets/03-first-cross-game-match.md): KOF 2003 3v3 rules only, in two milestones: Special Operations vs Kyo / Iori / Terry (KOF 2003) once the trio completes all 11 Import Stages, then Shoto Warriors vs the same native team and Shoto Warriors vs Special Operations; full movesets with every Leader Super where possible; the agent generates special inputs and the owner records only as a fallback; mostly agent-run proof plus the ticket 01 native regression; one fixed native stage. Shared Character versions, SVC stages, SVC as the Base Game and CPU control stay out. / _Só regras do KOF 2003 3x3, em dois marcos: Special Operations x Kyo / Iori / Terry (KOF 2003) quando o trio completar as 11 Etapas de Importação, depois Shoto Warriors x o mesmo time nativo e Shoto Warriors x Special Operations; repertório completo com cada Leader Super sempre que possível; o agente gera os comandos e o dono só grava quando ele não conseguir; prova feita em sua maior parte pelo agente, mais a regressão nativa do ticket 01; um cenário nativo fixo. Versões de Personagens Compartilhados, cenários do SVC, SVC como Jogo Base e CPU ficam de fora._

## Not yet specified

- Which adaptations can be shared across Imported Characters and which need to be defined per version or ruleset. The first cross-game fight will inform this.
- Which stage behaviors require adaptation in the other game. An SVC stage running in KOF 2003 is its own proof after Milestone 1 of [Smallest proof of cross-game Versus](tickets/03-first-cross-game-match.md); a KOF 2003 stage in SVC waits for a native SVC runtime.
- The Shoto Warriors import (Ryu, Ken, Dan) needs its own map, opened after Special Operations completes; Milestone 2 depends on it.
- Both Character Versions of a Shared Character in one match (Start-hold selection and the same-team block) need a later proof.
- SVC Chaos as the Base Game needs a verified native SVC runtime before any proof.

_PT-BR:_

- _Quais adaptações podem ser reaproveitadas entre personagens importados e quais precisam ser definidas por versão ou conjunto de regras. A primeira luta com conteúdo dos dois jogos vai ajudar a responder._
- _Quais comportamentos dos cenários exigem adaptação no outro jogo. Um cenário do SVC rodando no KOF 2003 vira uma prova própria depois do Marco 1 da [menor prova do Versus entre os jogos](tickets/03-first-cross-game-match.md); um cenário do KOF 2003 no SVC espera um runtime nativo do SVC._
- _A importação dos Shoto Warriors (Ryu, Ken, Dan) precisa de mapa próprio, aberto depois que o Special Operations terminar; o Marco 2 depende dele._
- _As duas Versões de um Personagem Compartilhado na mesma luta (seleção com Start e bloqueio no mesmo time) precisam de uma prova posterior._
- _O SVC Chaos como Jogo Base precisa de um runtime nativo do SVC verificado antes de qualquer prova._

## Out of scope

- Arcade progression and endings, online play, and implementation of the Versus mode. / _Progressão e finais do Arcade, jogo online e implementação do modo Versus._
