---
title: "Isolate unimplemented-stage safety guards from official physics and stop all soft-locks"
triage: ready-for-agent
status: open
touches: [import-tools, program-rom]
---

# 03 Isolate unimplemented-stage safety guards from official physics and stop all soft-locks

[Parent specification](../spec.md)

## What to build

Using the red-capable harness from ticket 01 and Phases 3–6 of `/diagnosing-bugs`, diagnose why Imported Characters soft-lock when entering any state whose Import Stage has not yet been implemented — specifically:

1. Taking a hit from the opponent (damage/hitstun/knockdown states).
2. Pressing unimplemented combat inputs (`A+B` evasive roll, normal attack buttons).
3. Triggering Quick Shift (which currently consumes 1 power stock before freezing the fighter).
4. Half-wired locomotion states (`$001`/`$002` walk handlers active while movement physics in `rows.bin` are all zeros, playing walk-in-place with `Δx = 0`).

Design and implement a **clean, explicitly isolated pre-stage safety guard layer** (strictly separated from officially measured physics and animations) so that:

- Every unimplemented state either cleanly refuses entry (without spending power stocks) or safely recovers back to Standing Idle (`$000`) with cleared lock/hitstun flags — zero soft-locks across the trio and every future Imported Character.
- Half-wired locomotion states do **not** run with fabricated or zeroed walk/jump physics: either guard walk `$001`/`$002` cleanly as unimplemented until the Basic Combat stage installs measured speeds, or explicitly mark the boundary in code so zero fake physics pollute `rows.bin` or the Stage Playbook.
- When the upcoming Basic Combat stage adds measured movement, defense, hit reactions, normals and boxes, each real state replaces its guard entry cleanly in one place.

_PT-BR: Usando o harness do ticket 01 e as Fases 3–6 do `/diagnosing-bugs`, diagnosticar por que os Personagens Importados travam ao entrar em qualquer estado cuja Etapa de Importação ainda não foi implantada — em especial:_

1. _Ser atingido pelo oponente (estados de dano/hitstun/queda)._
2. _Acionar comandos de combate não implantados (esquiva `A+B`, botões de golpe normal)._
3. _Executar Quick Shift (hoje consome 1 barra de poder e congela o lutador)._
4. _Estados de locomoção meio-ligados (handlers de andar `$001`/`$002` ativos com `rows.bin` todo zerado, rodando animação no lugar com `Δx = 0`)._

_Projetar e implantar uma **camada explícita e isolada de guarda de etapas não implantadas** (estritamente separada de físicas e animações medidas oficialmente) para que:_

- _Todo estado ainda não implantado recuse a entrada de forma limpa (sem gastar barra de poder) ou retorne com segurança à Postura Parada (`$000`) limpando flags de travamento — zero soft-locks no trio e em qualquer futuro Personagem Importado._
- _Nenhuma velocidade de andar ou pular seja inventada ou deixada meio-ligada com `rows.bin` zerado: a separação entre guarda provisória e física oficial medida deve ficar cristalina no código e nos testes._
- _Quando a futura etapa de Combate Básico trouxer movimentação, defesa, apanhar, normais e caixas medidos contra o SVC, cada estado oficial substitua sua guarda num único ponto limpo._

## Blocked by

- [01 Reproducible native fault harness for the 5 trio failure patterns](01-reproducible-native-fault-harness.md)

## Acceptance criteria

- [ ] Ranked falsifiable hypotheses and confirmed root causes for hit soft-lock, button/roll soft-lock, Quick Shift stock-drain lock, and zeroed-physics walk-in-place are documented in the resolution.
- [ ] Pre-stage safety guards live in an explicitly named, isolated boundary clearly separated from measured fighter declarations and `rows.bin` physics (zero fabricated walk/jump velocities).
- [ ] On Guile, Dhalsim and Chun-Li, taking a hit, pressing `A+B` or normal buttons, or inputting Quick Shift never soft-locks the fighter and never drains power stock into a frozen state; the fighter remains responsive and returns to Standing Idle (`$000`).
- [ ] Locomotion states not yet measured (`$001`/`$002` walk, jump) follow the explicit guard policy cleanly (no walk-in-place bug with zero displacement).
- [ ] Regression tests (unit + ticket 01 native fault harness) verify the guards fail when removed and pass across all three fighters without breaking selection, HUD, intro, Route F, Standing Idle or normal switches.

_PT-BR:_

- _[ ] Hipóteses ranqueadas e causas raiz confirmadas (travamento ao apanhar, botões/`A+B`, Quick Shift gastando barra e andar no lugar com física zerada) ficam registradas na resolução._
- _[ ] As guardas de etapas não implantadas vivem numa camada nomeada e isolada, claramente separada das declarações medidas e da física de `rows.bin` (zero velocidades de andar/pular inventadas)._
- _[ ] Em Guile, Dhalsim e Chun-Li, apanhar, apertar `A+B`/botões ou acionar Quick Shift nunca trava o lutador nem gasta barra num estado morto; o lutador continua responsivo na Postura Parada (`$000`)._
- _[ ] Estados de locomoção ainda não medidos seguem a política explícita de guarda de forma limpa (sem o bug de andar no lugar com `Δx = 0`)._
- _[ ] Testes de regressão (unitários + harness nativo do ticket 01) passam nos três lutadores sem regressão na seleção, HUD, intro, Rota F, Postura Parada ou trocas normais._
