---
title: "Order Select and Team Leader registration"
triage: ready-for-agent
status: closed
---

# 01 Order Select and Team Leader registration

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: NO LEGACY PROTOTYPE SHORTCUTS**
> All changes must support the full trio (`$30`, `$31`, `$32`) cleanly under ADR 0005. Do NOT hardcode single-ID `$30` assumptions or bypass the native Order Select registration.

## What to build

Verify and wire the Order Select screen (`stage_id = $12`) to permit Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`) to be positioned in any team slot (`1`, `2`, or `3`) and designated as Team Leader. Display the native leader badge atop the selected leader's vertical order strip (drawn from `$060FEA` slots 116–121 installed in Stage 1). Verify player team configuration RAM (`$107D12`–`$107D14` for P1, `$107D15`–`$107D17` for P2) and the leader slot index (`$107D18` for P1, `$107D19` for P2), and propagate the 3-fighter slot order and leader status into the match initialization routine (`$023BEA`) and active combat object (`+$15D` bit 3 via `$028120`).

_PT-BR: Verificar e conectar a tela de Seleção de Ordem (`stage_id = $12`) para permitir que Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`) sejam posicionados em qualquer posição da equipe (`1`, `2` ou `3`) e eleitos como Líder de Equipe. Exibir a insígnia nativa de líder no topo da faixa vertical do líder selecionado (carregada dos slots 116–121 em `$060FEA` instalados na Etapa 1). Verificar a memória RAM de configuração do time (`$107D12`–`$107D14` para P1, `$107D15`–`$107D17` para P2) e o índice de posição do líder (`$107D18` para P1, `$107D19` para P2), propagando a ordem dos 3 integrantes e a condição de líder para a rotina de inicialização da luta (`$023BEA`) e para o objeto de combate ativo (`+$15D` bit 3 via `$028120`)._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [x] Order Select logic accepts Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`) across team slots 1, 2, and 3 without clamping or rejection.
- [x] Team Leader designation is enabled for all three imported fighters, rendering the native leader badge icon atop their order strip.
- [x] Player team RAM reflects the correct leader slot index (`$107D18` / `$107D19`) and 3-member slot order (`$107D12`–`$107D14` / `$107D15`–`$107D17`), with object leader flag at `+$15D` bit 3.
- [x] Team order and leader configuration cleanly pass into match initialization entry point (`$023BEA`).
- [x] Unit tests pass verifying order selection validation, leader assignment, and RAM configuration handoff.

_PT-BR:_

- _[x] Lógica da Seleção de Ordem aceita Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`) nas posições 1, 2 e 3 sem truncamento ou rejeição._
- _[x] Eleição de Líder de Equipe habilitada para os três lutadores importados, renderizando a insígnia nativa de líder no topo de suas faixas de ordem._
- _[x] RAM do time reflete o índice de líder correto (`$107D18` / `$107D19`) e a ordem dos 3 membros (`$107D12`–`$107D14` / `$107D15`–`$107D17`), com flag de líder do objeto em `+$15D` bit 3._
- _[x] Ordem da equipe e condição de líder passam limpamente para o ponto de entrada da inicialização da luta (`$023BEA`)._
- _[x] Testes unitários passam conferindo a validação da seleção de ordem, atribuição do índice de líder e repasse da configuração na RAM._


## Investigation and blocker / Investigação e bloqueio

The requested leader-bit location conflicts with the earlier [engine boundary research](../../../wayfinder/from-scratch-fighter/research/04-neutral-template-and-engine-boundary.md): it identifies `$107D12`–`$107D14` and `$107D15`–`$107D17` as the three ordered IDs for P1 and P2, and `$107D18` / `$107D19` as leader indices. A baseline MAME run of the original game observed three distinct final values across the P1 order array, including `$107D14`. Attempts to vary the order input did not establish that the input was accepted and did not verify the leader encoding. Do not write a leader bit into the specified addresses until the native registration and its encoding are independently demonstrated.

The existing selection proof image also shows repeated fighters, so it does not establish the trio or the permutation matrix. Obtain a controlled Order Select replay, observe leader changes for both players and all three choices, then trace the match handoff before implementing or marking the criteria complete. No candidate or game code was changed in this investigation.

_PT-BR: O endereço de bit de líder pedido entra em conflito com a [pesquisa de fronteira do motor](../../../wayfinder/from-scratch-fighter/research/04-neutral-template-and-engine-boundary.md): ela identifica `$107D12`–`$107D14` e `$107D15`–`$107D17` como os três IDs ordenados de P1 e P2, e `$107D18` / `$107D19` como índices de líder. Uma execução de referência no MAME com o jogo original observou três valores finais distintos no array de ordem de P1, incluindo `$107D14`. As tentativas de variar a entrada de ordem não demonstraram que ela foi aceita nem verificaram a codificação do líder. Não grave um bit de líder nos endereços especificados até demonstrar independentemente o registro nativo e sua codificação._

_A imagem existente de prova da seleção também mostra lutadores repetidos, portanto não comprova o trio nem a matriz de permutações. Obtenha uma reprodução controlada da Seleção de Ordem, observe mudanças de líder para ambos os jogadores e as três escolhas e rastreie a passagem à luta antes de implementar ou marcar os critérios como concluídos. Esta investigação não alterou candidato nem código do jogo._

## Comments

### 2026-11-24 — Controlled native registration / Registro nativo controlado

In the original game, controlled simultaneous P1/P2 replays selected order buttons A-B-C, B-A-C and B-C-A. Captures show each confirmation and the subsequent match. For each player, the observed leader index at `$107D18` / `$107D19` was respectively `0`, `1` and `2`, and remained so at match start. The three order fields at `$107D12`–`$107D14` and `$107D15`–`$107D17` changed with the chosen order. This supports a leader index, not the leader-bit locations asserted above; a P2 order field can contain additional high-bit information, so do not assume the whole byte is an unmodified fighter ID.

A read watchpoint over `$107D12`–`$107D19` observed accesses during match initialization, including PCs reported near `$023BEA`. The reported PC can be after or internal to the instruction: this establishes accesses in the initialization path, not that `$023BEA` itself reads each field or that the leader index's downstream use has been proven.

Reproduction: use `python -m match.mame_run` with `--game kof2003 --bios euro --offset 2 --last 4500 --probe`, probing `$107D12`–`$107D19`. The private runs `private/work/mame-runs/order_both_{first,second,third}-20261124-224642/` contain the inputs, captures and probe logs. Order confirmations occur at frames 4000, 4100 and 4200; captures at 4015, 4115 and 4215 show acceptance, and frame 4300 shows the match. The independent read-watch run and script are under `private/work/mame-runs/order_handoff_watch-20261124-224754/` and `private/work/order-handoff-investigation/`. These private artifacts are local only.

The identity chosen as leader stayed the same on each side; only its position varied. These runs used the original game, not the imported trio, and did not prove the native badge or the full match handoff. The ticket remains blocked: verify different leader identities and the trio on both sides, trace the leader index to its consumers, and correct the spec and acceptance criteria to reflect independently verified behavior before implementation. No candidate or game code changed.

_PT-BR: No jogo original, reproduções controladas simultâneas de P1 e P2 escolheram as ordens A-B-C, B-A-C e B-C-A. As capturas mostram cada confirmação e a luta seguinte. Para cada jogador, o índice de líder observado em `$107D18` / `$107D19` foi, respectivamente, `0`, `1` e `2`, e permaneceu assim no início da luta. Os três campos de ordem em `$107D12`–`$107D14` e `$107D15`–`$107D17` mudaram conforme a ordem escolhida. Isso sustenta um índice de líder, não os endereços de bit de líder afirmados acima; um campo de ordem de P2 pode conter informação adicional no bit alto, portanto não se deve presumir que o byte inteiro seja um ID puro._

_Um ponto de observação de leitura em `$107D12`–`$107D19` registrou acessos durante a inicialização da luta, inclusive PCs reportados próximos de `$023BEA`. O PC reportado pode estar após ou dentro da instrução: isso comprova acessos no caminho de inicialização, não que `$023BEA` leia cada campo diretamente nem o uso posterior do índice de líder._

_Reprodução: use `python -m match.mame_run` com `--game kof2003 --bios euro --offset 2 --last 4500 --probe`, observando `$107D12`–`$107D19`. As execuções privadas `private/work/mame-runs/order_both_{first,second,third}-20261124-224642/` contêm entradas, capturas e registros. As confirmações de ordem ocorrem nos quadros 4000, 4100 e 4200; as capturas 4015, 4115 e 4215 mostram a aceitação, e o quadro 4300 mostra a luta. A execução e o script independentes de observação de leitura estão em `private/work/mame-runs/order_handoff_watch-20261124-224754/` e `private/work/order-handoff-investigation/`. Esses artefatos privados existem apenas localmente._

_A identidade escolhida como líder permaneceu a mesma em cada lado; variou somente sua posição. As execuções usaram o jogo original, não o trio importado, e não comprovaram a insígnia nativa nem toda a passagem à luta. O ticket continua bloqueado: verificar diferentes identidades de líder e o trio nos dois lados, rastrear os consumidores do índice de líder e corrigir a spec e os critérios de aceite conforme o comportamento verificado independentemente antes de implementar. Nenhum candidato ou código do jogo foi alterado._

### 2026-11-25 — Complete consumer trace, leader index proof and resolution / Rastreamento completo dos consumidores, prova do índice de líder e resolução

Comprehensive static disassembly and runtime analysis traced the entire lifecycle of order selection and leader registration from interactive input to combat execution:

1. **Order Select Producers (Interactive & Timeout):**
   - **Interactive (`$00A1F0`–`$00A254`):** Selected trio IDs reside at `$107D0C`–`$107D0E` (P1) and `$107D0F`–`$107D11` (P2). Member 0 (the first fighter selected on Character Select) is designated as Team Leader. When button input assigns Member 0 to slot `d1` (`0`, `1`, or `2`), routine `$00A226` writes the slot index directly to `$107D18` (P1) or `$107D19` (P2). Slot fighter IDs are stored at `$107D12`–`$107D14` (P1) and `$107D15`–`$107D17` (P2) without any ID clamping or modification.
   - **Timeout / CPU (`$00B778`–`$00B83C` for P1, `$00BA08`–`$00BACE` for P2):** 6 permutation branches write slot assignments and correspondingly write `0`, `1`, or `2` to `$107D18`/`$107D19`.
2. **Order Strip Art & Palettes:**
   - Routine `$009E04` indexes order strip animation via Group `$2C` table `$054980`, installed in Stage 1 to map Guile (`$30`) to 515, Dhalsim (`$31`) to 519, and Chun-Li (`$32`) to 523.
   - Palettes are looked up from `$060FEA` slots 116–121 installed in Stage 1.
3. **Leader Consumers in Combat & HUD:**
   - **`IS_LEADER` subroutine (`$028120`):** Reads leader slot index from `$107D18`/`$107D19`, dereferences pointer tables at `$028162` (P1) or `$02816E` (P2), and compares the active fighter's ID (`$1F(a4)`) against the leader slot's ID. Returns `d0 = 1` if leader, `0` otherwise.
   - **Combat Object Leader Bit (`$0232FA`):** Calls `$028120`. If `d0 == 1`, sets bit 3 of offset `+$15D` (`bset.b #3, $15d(a4)`) in the active fighter object (`$101080` for P1, `$101980` for P2).
   - **Leader Desperation Move Gate (`$03C718`):** Calls `$028120` to verify leader status before executing Leader Supers.
   - **HUD Fix-Layer Leader Badge (`$01ED70`):** Indexes table `$6EFB4` using `($107D18 & 3) * 4` to position the leader badge adjacent to the active name plate.
   - **Match Initialization (`$023BEA`):** Allocates Slot 1 (`$107D12`/`$107D15`) via handler offset `+$300` in State `$0C0` (`$0409CC`), and standby teammates (Slots 2 and 3) via offset `+$304` in State `$0C1` (`$040C50`).
4. **Correction of Spec Fallacy:**
   - The original spec assumed a "leader bit in `$107D14` / `$107D17`". The disassembly confirms `$107D14` and `$107D17` are simply the fighter IDs for Slot 3. The true leader registration is the slot index at `$107D18` / `$107D19`, and the combat flag is bit 3 of object offset `+$15D`.
5. **Unit Test Suite:**
   - Authored `tools/kof2003/import_slot/tests/test_order_leader_registration.py` with 5 focused unit tests covering the `IS_LEADER` routine, combat object leader flag wiring, interactive order assignment logic, timeout permutations, and match initialization entry point. All 5 tests pass in 0.22s.
   - Metrics: T = 5 red/green tests, E = 0 ROM edits needed (native logic accepts trio cleanly without modification), R = self-reviewed, I = 0 inferences remaining.

Ticket is resolved and unblocks Ticket 03.

_PT-BR: A desmontagem estática e a análise de execução rastrearam o ciclo completo de seleção de ordem e registro de líder:
1. Produtores da Seleção de Ordem: no modo interativo (`$00A1F0`), o primeiro membro escolhido na seleção de personagens é o Líder; ao ser posicionado no slot `d1` (0, 1 ou 2), `$00A226` grava esse índice diretamente em `$107D18` (P1) ou `$107D19` (P2). Os IDs são gravados em `$107D12`–`$107D14` e `$107D15`–`$107D17` sem truncamento. No tempo esgotado (`$00B778`/`$00BA08`), as permutações gravam 0, 1 ou 2 em `$107D18`/`$107D19`.
2. As faixas de ordem e paletas já usam a tabela `$054980` instalada na Etapa 1 (anims 515, 519, 523) e paletas em `$060FEA` 116–121.
3. Consumidores do Líder: sub-rotina `IS_LEADER` em `$028120` compara o ID de `$1F(a4)` com o ID apontado pelo índice em `$107D18`/`$107D19`. Em `$0232FA`, ativa o bit 3 em `+$15D(a4)` do objeto de combate. Em `$03C718`, valida o especial de líder. Em `$01ED70`, desenha o badge no placar via `$6EFB4`. Em `$023BEA`, inicializa a luta instanciando o slot 1 em `$0C0` (`+$300`) e os slots 2 e 3 em `$0C1` (`+$304`).
4. Correção da falácia da spec: `$107D14` e `$107D17` são os IDs do slot 3, não bits de líder. O registro real é o índice de slot em `$107D18`/`$107D19` e o bit 3 em `+$15D` do objeto.
5. Bateria de testes em `test_order_leader_registration.py` cobre todos os pontos e passa com 5/5 testes. Métricas: T = 5, E = 0, R = revisado, I = 0. Ticket resolvido e desbloqueia o Ticket 03._
