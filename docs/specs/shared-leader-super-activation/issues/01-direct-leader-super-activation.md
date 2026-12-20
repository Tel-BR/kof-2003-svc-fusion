---
title: "Activate a test Leader Super directly"
triage: ready-for-agent
status: open
assignee:
touches: [program-rom, import-tools]
---

# 01 Activate a test Leader Super directly

[Parent specification](../spec.md)

## What to build

On a private candidate based on `chunli-v12`, a Team Leader on either side can perform an original test action using the normal command path. An accepted request spends two Power Stocks and shows the native Leader Super flash and freeze before returning to neutral. The resulting candidate provides the shared activation path for the Super Cancel delivery.

_PT-BR: Num candidato privado baseado no `chunli-v12`, o Líder de qualquer lado executa um golpe original de teste pelo caminho normal de comandos. A ativação aceita gasta dois estoques, aciona o flash e a pausa nativos de Leader Super e volta ao neutro. O candidato servirá de base para a entrega de Super Cancel._

## Blocked by

None. Private implementation can start immediately.

## Acceptance criteria

### High-reasoning phase

- [ ] Identify the shared action entry point and the current leadership, stock and presentation state it uses. Define an exclusive command for the original test action with observable entry and return to neutral on P1 and P2.
- [ ] Write the `Low-reasoning plan` with the red replay, the direct-entry and rejection fixtures, the focused test tier and the private handoff. Cite the existing `chunli-v12` baseline and 12 native Iori controls. [Baseline and controls](../../special-ops-leader-supers/issues/01-guile-sonic-hurricane.md#comments)

### Build phase

- [ ] Show that the new positive native replay fails on the incoming candidate because the shared activation does not start the test action. After implementation, the same replay exercises the normal command path.
- [ ] On P1 and P2, a leader above half life activates with either two or three stocks and spends exactly two. Each accepted activation starts the action and produces one native Leader Super flash and one freeze. The no-hitstop replay checks the 28-frame freeze against the Iori control and confirms that match updates resume and the fighter returns to neutral.
- [ ] Holding the command during the action causes one spend and one presentation. A second request after a controlled stock refill in the same match succeeds and spends two again.
- [ ] On each side, a leader with one stock, a non-leader with two and a no-input control preserve stock and produce no test-action entry, flash or freeze. The action's exclusive command keeps ordinary Super fallback out of the rejection checks. The recorded ordinary Super control distinguishes its presentation from the Leader Super flash.
- [ ] Run the focused tier, report differences against the incoming baseline and list the known intermittent Route F failure separately. Record the replay results and the private candidate for ticket 02.

_PT-BR: Na fase alta, localizar o ponto de entrada compartilhado, definir o comando exclusivo e registrar o plano com o cenário vermelho, os controles e a entrega privada. Na montagem, provar a falha inicial e depois conferir em P1 e P2 o gasto de dois estoques, o flash único, a pausa de 28 quadros sem pausa de impacto e o retorno ao neutro. Cobrir comando mantido, segundo uso após reposição de estoque, falta de estoque, lutador fora da liderança e ausência de comando. Usar o controle de super comum para distinguir a apresentação. Rodar o nível focado, registrar a falha conhecida da Rota F à parte e entregar o candidato privado ao ticket 02._
