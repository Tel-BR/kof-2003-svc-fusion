---
title: "Order Select and Team Leader registration"
triage: needs-info
assignee: codex-order-select
status: blocked
---

# 01 Order Select and Team Leader registration

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: NO LEGACY PROTOTYPE SHORTCUTS**
> All changes must support the full trio (`$30`, `$31`, `$32`) cleanly under ADR 0005. Do NOT hardcode single-ID `$30` assumptions or bypass the native Order Select registration.

## What to build

Verify and wire the Order Select screen (`stage_id = $12`) to permit Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`) to be positioned in any team slot (`1`, `2`, or `3`) and designated as Team Leader. Display the native leader badge atop the selected leader's vertical order strip (drawn from `$060FEA` slots 116–121 installed in Stage 1). Set the player leader bit in player team configuration RAM (`$107D14` for P1, `$107D17` for P2), and propagate the 3-fighter slot order and leader status into the match initialization routine (`$023BEA`).

_PT-BR: Verificar e conectar a tela de Seleção de Ordem (`stage_id = $12`) para permitir que Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`) sejam posicionados em qualquer posição da equipe (`1`, `2` ou `3`) e eleitos como Líder de Equipe. Exibir a insígnia nativa de líder no topo da faixa vertical do líder selecionado (carregada dos slots 116–121 em `$060FEA` instalados na Etapa 1). Gravar o bit de líder na memória RAM de configuração do time (`$107D14` para P1, `$107D17` para P2) e propagar a ordem dos 3 integrantes e a condição de líder para a rotina de inicialização da luta (`$023BEA`)._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [ ] Order Select logic accepts Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`) across team slots 1, 2, and 3 without clamping or rejection.
- [ ] Team Leader designation is enabled for all three imported fighters, rendering the native leader badge icon atop their order strip.
- [ ] Player team RAM reflects the correct leader bit (`$107D14` / `$107D17`) and 3-member slot order.
- [ ] Team order and leader configuration cleanly pass into match initialization entry point (`$023BEA`).
- [ ] Unit tests pass verifying order selection validation, leader bit assignment, and RAM configuration handoff.

_PT-BR:_

- _[ ] Lógica da Seleção de Ordem aceita Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`) nas posições 1, 2 e 3 sem truncamento ou rejeição._
- _[ ] Eleição de Líder de Equipe habilitada para os três lutadores importados, renderizando a insígnia nativa de líder no topo de suas faixas de ordem._
- _[ ] RAM do time reflete o bit de líder correto (`$107D14` / `$107D17`) e a ordem dos 3 membros._
- _[ ] Ordem da equipe e condição de líder passam limpamente para o ponto de entrada da inicialização da luta (`$023BEA`)._
- _[ ] Testes unitários passam conferindo a validação da seleção de ordem, atribuição do bit de líder e repasse da configuração na RAM._


## Investigation and blocker / Investigação e bloqueio

The requested leader-bit location conflicts with the earlier [engine boundary research](../../../wayfinder/from-scratch-fighter/research/04-neutral-template-and-engine-boundary.md): it identifies `$107D12`–`$107D14` and `$107D15`–`$107D17` as the three ordered IDs for P1 and P2, and `$107D18` / `$107D19` as leader indices. A baseline MAME run of the original game observed three distinct final values across the P1 order array, including `$107D14`. Attempts to vary the order input did not establish that the input was accepted and did not verify the leader encoding. Do not write a leader bit into the specified addresses until the native registration and its encoding are independently demonstrated.

The existing selection proof image also shows repeated fighters, so it does not establish the trio or the permutation matrix. Obtain a controlled Order Select replay, observe leader changes for both players and all three choices, then trace the match handoff before implementing or marking the criteria complete. No candidate or game code was changed in this investigation.

_PT-BR: O endereço de bit de líder pedido entra em conflito com a [pesquisa de fronteira do motor](../../../wayfinder/from-scratch-fighter/research/04-neutral-template-and-engine-boundary.md): ela identifica `$107D12`–`$107D14` e `$107D15`–`$107D17` como os três IDs ordenados de P1 e P2, e `$107D18` / `$107D19` como índices de líder. Uma execução de referência no MAME com o jogo original observou três valores finais distintos no array de ordem de P1, incluindo `$107D14`. As tentativas de variar a entrada de ordem não demonstraram que ela foi aceita nem verificaram a codificação do líder. Não grave um bit de líder nos endereços especificados até demonstrar independentemente o registro nativo e sua codificação._

_A imagem existente de prova da seleção também mostra lutadores repetidos, portanto não comprova o trio nem a matriz de permutações. Obtenha uma reprodução controlada da Seleção de Ordem, observe mudanças de líder para ambos os jogadores e as três escolhas e rastreie a passagem à luta antes de implementar ou marcar os critérios como concluídos. Esta investigação não alterou candidato nem código do jogo._
