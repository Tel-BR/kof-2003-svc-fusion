---
title: "Measure KO while guarding in KOF 2003 and SVC"
triage: ready-for-agent
status: open
assignee:
touches: [docs]
---

# 09 Measure KO while guarding in KOF 2003 and SVC

[Parent specification](../spec.md) · Measurement for delivery 5

## What to build

Establish what happens when a fighter's life runs out while it is blocking. The owner observed that this KO differs slightly from the KO after a hit reaction. [Research 16](../../../wayfinder/special-ops-trio/tickets/16-ko-and-team-replacement-research.md#resolution) only measured the hit-reaction path (`$0F0`/`$0FE` → `$0DA`).

In stock KOF 2003, measure the states, actions and timing from the blocked lethal hit to `$0DC`, including the `$0DD` branch and the no-commit `$0DA` path research 16 left open, if they apply. Do this with a teammate available and on the last fighter. In stock SVC, observe the same case for Guile, Dhalsim and Chun-Li. Record versions, scenarios and how to reproduce, and separate verified facts from hypotheses. This ticket changes no ROM, tool or candidate. It can run now, alongside the implementation tickets.

_PT-BR: Estabelecer o que acontece quando a vida acaba com o lutador defendendo. O dono observou que esse KO é um pouco diferente do KO após uma reação a golpe. A pesquisa 16 só mediu o caminho da reação (`$0F0`/`$0FE` → `$0DA`). No KOF 2003 original, medir estados, ações e tempos do golpe fatal bloqueado até `$0DC`, incluindo o ramo `$0DD` e o caminho de `$0DA` sem commit que a pesquisa 16 deixou em aberto, se se aplicarem, com parceiro disponível e no último lutador. No SVC original, observar o mesmo caso para Guile, Dhalsim e Chun-Li. Registrar versões, cenários e reprodução, separando fatos verificados de hipóteses. O ticket não altera ROM, ferramenta nem candidato e pode rodar desde já, junto com a implementação._

## Blocked by

None (can start immediately).

## Acceptance criteria

- [ ] Runs use MAME 0.289 or the native player, with versions and ROM hashes recorded. If either is unavailable, the ticket records why and which runtime was used instead.
- [ ] Stock KOF 2003: the guarding-KO states, actions, frame counts and the routine that picks them are measured, with a teammate available and on the last fighter, and compared with the hit-reaction KO of research 16.
- [ ] Stock SVC: the guarding KO of Guile, Dhalsim and Chun-Li is observed, with animation identifiers and timing through round end.
- [ ] The Resolution states the fix contract for ticket 10: which states and actions the trio needs and what differs from tickets 01 and 02.
- [ ] Raw captures and traces stay under `private/`. Only hashes, addresses, sizes and counts reach the ticket.

_PT-BR:_

- _[ ] Medições no MAME 0.289 ou no player nativo, com versões e hashes. Se nenhum estiver disponível, registrar o motivo e o runtime usado._
- _[ ] KOF 2003 original: estados, ações, contagens de quadros e a rotina que os escolhe no KO durante a defesa, com parceiro disponível e no último lutador, comparados ao KO após reação da pesquisa 16._
- _[ ] SVC original: KO durante a defesa de Guile, Dhalsim e Chun-Li observado, com identificadores de animação e tempos até o fim do round._
- _[ ] A resolução traz o contrato de correção para o ticket 10: estados e ações que o trio precisa e o que difere dos tickets 01 e 02._
- _[ ] Capturas e traces brutos em `private/`; no ticket só hashes, endereços, tamanhos e contagens._
