---
title: "Cancel into the test Leader Super"
triage: ready-for-agent
status: open
assignee:
touches: [program-rom, import-tools]
---

# 02 Cancel into the test Leader Super

[Parent specification](../spec.md)

## What to build

On the private candidate from ticket 01, a Team Leader can use an allowed Super Cancel to enter the original test Leader Super. The cancel costs three Power Stocks and uses the same action and presentation as direct activation. A refused request leaves the current action and stock intact.

_PT-BR: No candidato privado do ticket 01, o Líder pode cancelar uma ação permitida no Leader Super original de teste. O cancelamento custa três estoques e aciona o mesmo golpe, flash e pausa da entrada direta. A tentativa recusada preserva a ação atual e os estoques._

## Blocked by

- [01 Activate a test Leader Super directly](01-direct-leader-super-activation.md)

## Acceptance criteria

### High-reasoning phase

- [ ] Confirm which declared source action and state allow the test Super Cancel. Define native replay fixtures for permitted and denied transitions, including how to observe a refused request before any fallback.
- [ ] Write the `Low-reasoning plan` for reusing the direct activation path, proving the new replay fails on ticket 01's candidate and verifying the cumulative private candidate.

### Build phase

- [ ] The native replay for the allowed cancel fails on the ticket 01 candidate because the transition is unavailable. On the rebuilt candidate, the declared transition works on P1 and P2 through the same shared activation path.
- [ ] With three stocks, a leader's allowed cancel spends all three once. It starts the test action, shows one native Leader Super flash and one freeze, and returns control. The pause and resumption match the direct activation when measured without hitstop.
- [ ] In P1 and P2, an allowed transition with two stocks and a denied transition with three stocks both preserve the current action and stocks and trigger no flash or freeze. The refusal checks use the exclusive test command.
- [ ] Run the focused tier on the cumulative candidate, including ticket 01's direct replay matrix and the ordinary Super control. Record the results and private candidate, compare with the `chunli-v12` baseline and report the known intermittent Route F failure separately.

_PT-BR: Na fase alta, definir a transição permitida do golpe de teste, os casos de recusa e o plano de reuso. Na montagem, provar que o cancelamento ainda falha no candidato do ticket 01. Em P1 e P2, conferir gasto de três estoques, flash e pausa únicos e retorno do controle. Com dois estoques na transição permitida ou três na proibida, conferir que ação e barra seguem intactas e que não há flash nem pausa. Repetir os testes da entrada direta e do super comum no candidato cumulativo privado._
