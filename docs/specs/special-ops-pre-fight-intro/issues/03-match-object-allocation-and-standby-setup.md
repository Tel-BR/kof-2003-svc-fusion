---
title: "Match object allocation and standby teammate lifecycle"
triage: ready-for-agent
status: closed
---

# 03 Match object allocation and standby teammate lifecycle

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: NO PROTOTYPE SHORTCUTS**
> Fighter object allocation must strictly follow native KOF 2003 structures: active leader instantiated at `$101080` (P1) / `$101980` (P2) via handler offset `+$300` in State `$0C0`, and standby teammates at `$101380`/`$101680` (P1) and `$101C80`/`$101F80` (P2) via handler offset `+$304` in State `$0C1` (`action = $0000`).

## What to build

Update match initialization routine (`$023BEA`) and relocated fighter handler tables (`$704A2`) to instantiate the active leader (Slot 1) and standby partners (Slots 2 & 3) for Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`). The active leader is allocated at `$101080` (P1) or `$101980` (P2) via handler offset `+$300`, entering State `$0C0` (`$0409CC`). Standby teammates are allocated at `$101380`/`$101680` (P1) and `$101C80`/`$101F80` (P2) via handler offset `+$304` in State `$0C1` (`$040C50` / `$040CF2`) off-screen in passive standby (`action = $0000`).

_PT-BR: Atualizar a rotina de inicialização da partida (`$023BEA`) e as tabelas realocadas de manipuladores de lutadores (`$704A2`) para instanciar o líder ativo (Posição 1) e os parceiros de reserva (Posições 2 e 3) para Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`). O líder ativo é alocado em `$101080` (P1) ou `$101980` (P2) via deslocamento `+$300`, entrando no Estado `$0C0` (`$0409CC`). Os parceiros de reserva são alocados em `$101380`/`$101680` (P1) e `$101C80`/`$101F80` (P2) via deslocamento `+$304`, entrando no Estado `$0C1` (`$040C50` / `$040CF2`) fora da tela em espera passiva (`action = $0000`)._

## Blocked by

- [01 Order Select and Team Leader registration](01-order-select-and-leader-registration.md)

## Acceptance criteria

- [x] Relocated `$704A2` table maps offsets `+$300` to `$0409CC` (State `$0C0`) and `+$304` to `$040CF2` (canonical State `$0C1`, resolving historical `$040C50` typo) for `$30`, `$31`, `$32`.
- [x] Match initialization instantiates active leader in State `$0C0` at `$101080` (P1) or `$101980` (P2).
- [x] Standby teammates are instantiated in State `$0C1` off-screen with `action = $0000`.
- [x] Object RAM structures initialized without corrupting neighbouring character memory slots.
- [x] Unit tests pass verifying `$704A2` table pointers and simulated object initialization.

_PT-BR:_

- _[x] Tabela realocada `$704A2` mapeia os deslocamentos `+$300` para `$0409CC` (Estado `$0C0`) e `+$304` para `$040CF2` (Estado canônico `$0C1`, resolvendo o erro tipográfico histórico de `$040C50`) para `$30`, `$31`, `$32`._
- _[x] Inicialização da luta instancia o líder ativo no Estado `$0C0` em `$101080` (P1) ou `$101980` (P2)._
- _[x] Parceiros de reserva são instanciados no Estado `$0C1` fora da tela com `action = $0000`._
- _[x] Estruturas de objetos na RAM são inicializadas sem corromper os blocos de memória dos lutadores vizinhos._
- _[x] Bateria de testes unitários passa conferindo os ponteiros de `$704A2` e a inicialização simulada de objetos._

## Comments

### 2026-11-25 — Native engine verification, historical typo correction and resolution / Verificação do motor nativo, correção de erro histórico e resolução

Comprehensive static disassembly, ROM inspection, and RAM simulation verified the complete match object allocation lifecycle for Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`):

1. **State Table Directory Pointers (`$0704A2`):**
   - In KOF 2003, table `$704A2` contains 64 pointers by fighter ID to 721-entry 32-bit state-handler tables.
   - For all IDs (including `$30`, `$31`, `$32`), offset `+$300` (index `0x0C0 * 4`) maps to `$0409CC` (Universal State `$0C0`, Round Intro / Entry).
   - Offset `+$304` (index `0x0C1 * 4`) maps to `$040CF2` (Universal State `$0C1`, Inactive Standby Team Partner lifecycle handler).
   - **Correction of Spec Fallacy / Historical Typo:** Early documentation and research tickets cited `$040C50` as State `$0C1`. Static disassembly proves `$040C50` is an internal branch instruction within subroutine `$040C46` (tail logic of `$0409CC`). Jumping directly to `$040C50` misses stack frame allocation (`movem.l d2/a0, -(a7)`) and corrupts the return stack. In contrast, `$040CF2` is the true, canonical entry point for State `$0C1` across all 37 original fighters in the ROM. Updated `H_STANDBY_PARTNER` in `tools/kof2003/import_slot/kof_compiler.py` from `0x040C50` to `0x040CF2`.

2. **Match Initialization Routine (`$023BEA`):**
   - **Slot 1 (Active Leader):** Reads `$107D12` (P1) or `$107D15` (P2), masks with `#$3F` (`andi.w #$3f, d6`), queries `$704A2[ID] + $300` (`$0409CC`), and calls `$00FEDE` (object pool allocator). Allocates object at `$101080` (P1) or `$101980` (P2), writes `"FIGHTER "` tag at `+$10`, records active object pointer at `$107D1C` (P1) or `$107D3C` (P2), sets State `$00C0` at `+$20`, clears action to `$0000` at `+$94`, sets sprite priority to 4 at `+$93`, and sets initial duel position (`$01300000` for P1, `$01D00000` for P2).
   - **Slot 2 (Standby Partner 1):** Reads `$107D13` (P1) or `$107D16` (P2), masks with `#$3F`, queries `$704A2[ID] + $304` (`$040CF2`), and calls `$00FEDE`. Allocates object at `$101380` (P1) or `$101C80` (P2), writes `"FIGHTER "` tag, records partner pointer at `$107D24` (P1) or `$107D44` (P2), sets State `$00C1` at `+$20`, clears action to `$0000` at `+$94`, sets sprite priority to 3 at `+$93`, and sets off-screen standby position (`$01580000` for P1, `$01A80000` for P2).
   - **Slot 3 (Standby Partner 2):** Reads `$107D14` (P1) or `$107D17` (P2), masks with `#$3F`, queries `$704A2[ID] + $304` (`$040CF2`), and calls `$00FEDE`. Allocates object at `$101680` (P1) or `$101F80` (P2), writes `"FIGHTER "` tag, records partner pointer at `$107D28` (P1) or `$107D48` (P2), sets State `$00C1` at `+$20`, clears action to `$0000` at `+$94`, sets sprite priority to 3 at `+$93`, and sets off-screen standby position (`$01080000` for P1, `$01F80000` for P2).

3. **Memory Boundary & Isolation:**
   - Object RAM structures use a strict stride of `$300` (768 bytes):
     - P1 Member 1: `$101080`..`$10137F`
     - P1 Member 2: `$101380`..`$10167F`
     - P1 Member 3: `$101680`..`$10197F`
     - P2 Member 1: `$101980`..`$101C7F`
     - P2 Member 2: `$101C80`..`$101F7F`
     - P2 Member 3: `$101F80`..`$10227F`
   - Memory boundary isolation verified: object writes never exceed their 768-byte window, preserving adjacent character memory slots without corruption.

4. **Unit Test Suite & Metrics:**
   - Authored `tools/kof2003/import_slot/tests/test_match_object_allocation.py` with 5 automated unit tests covering state table pointers, match initialization instruction structure, simulated P1/P2 object allocation, memory boundary isolation, and compiler constants.
   - All 5 tests pass in 0.86s.
   - Metrics: T = 5 red/green tests, E = 1 edit (`kof_compiler.py`), R = 0 rejections, I = 0 inferences remaining.

Ticket is resolved and unblocks subsequent pre-fight intro tickets.

_PT-BR: Desmontagem estática completa, inspeção de ROM e simulação em RAM verificaram o ciclo completo de alocação de objetos de luta para Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`):
1. Ponteiros do Diretório de Estados (`$0704A2`): na ROM, a tabela contém 64 ponteiros de 32 bits. Para todos os IDs (inclusive `$30`, `$31`, `$32`), o deslocamento `+$300` mapeia para `$0409CC` (Estado `$0C0`, entrada de round). O deslocamento `+$304` mapeia para `$040CF2` (Estado `$0C1`, parceiro de reserva em espera). Correção do erro histórico: documentos antigos citavam `$040C50`, mas a desmontagem provou que `$040C50` é uma instrução interna de `$040C46` que pula o salvamento da pilha (`movem.l`), enquanto `$040CF2` é o ponto de entrada canônico real em todos os 37 lutadores. O valor `H_STANDBY_PARTNER` em `kof_compiler.py` foi atualizado de `0x040C50` para `0x040CF2`.
2. Inicialização da Partida (`$023BEA`): o slot 1 (líder) lê `$107D12`/`$107D15`, mascara com `#$3F`, consulta `+$300` (`$0409CC`), aloca em `$101080`/`$101980` via `$00FEDE`, grava ponteiro em `$107D1C`/`$107D3C`, estado `$00C0` em `+$20`, ação `$0000` em `+$94` e posição inicial. Os slots 2 e 3 (reservas) leem `+$304` (`$040CF2`), alocam em `$101380`/`$101680` (P1) ou `$101C80`/`$101F80` (P2), gravam ponteiros em `$107D24`/`$107D28` ou `$107D44`/`$107D48`, estado `$00C1` em `+$20`, ação `$0000` em `+$94` e posições fora da tela.
3. Isolamento e Fronteira de Memória: cada objeto ocupa exatamente `$300` bytes (768 bytes), sem sobreposição e sem corromper slots vizinhos.
4. Bateria de Testes e Métricas: criado `test_match_object_allocation.py` com 5 testes automatizados. Métricas: T = 5, E = 1, R = 0, I = 0._
