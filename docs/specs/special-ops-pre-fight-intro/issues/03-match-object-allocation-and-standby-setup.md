---
title: "Match object allocation and standby teammate lifecycle"
triage: ready-for-agent
---

# 03 Match object allocation and standby teammate lifecycle

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: NO PROTOTYPE SHORTCUTS**
> Fighter object allocation must strictly follow native KOF 2003 structures: active leader instantiated at `$101080` (P1) / `$101980` (P2) via handler offset `+$300` in State `$0C0`, and standby teammates at `$101380`/`$101680` (P1) and `$101C80`/`$101F80` (P2) via handler offset `+$304` in State `$0C1` (`action = $0000`).

## What to build

Update match initialization routine (`$023BEA`) and relocated fighter handler tables (`$704A2`) to instantiate the active leader (Slot 1) and standby partners (Slots 2 & 3) for Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`). The active leader is allocated at `$101080` (P1) or `$101980` (P2) via handler offset `+$300`, entering State `$0C0` (`$0409CC`). Standby teammates are allocated at `$101380`/`$101680` (P1) and `$101C80`/`$101F80` (P2) via handler offset `+$304`, entering State `$0C1` (`$040C50`) off-screen in passive standby (`action = $0000`).

_PT-BR: Atualizar a rotina de inicialização da partida (`$023BEA`) e as tabelas realocadas de manipuladores de lutadores (`$704A2`) para instanciar o líder ativo (Posição 1) e os parceiros de reserva (Posições 2 e 3) para Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`). O líder ativo é alocado em `$101080` (P1) ou `$101980` (P2) via deslocamento `+$300`, entrando no Estado `$0C0` (`$0409CC`). Os parceiros de reserva são alocados em `$101380`/`$101680` (P1) e `$101C80`/`$101F80` (P2) via deslocamento `+$304`, entrando no Estado `$0C1` (`$040C50`) fora da tela em espera passiva (`action = $0000`)._

## Blocked by

- [01 Order Select and Team Leader registration](01-order-select-and-leader-registration.md)

## Acceptance criteria

- [ ] Relocated `$704A2` table maps offsets `+$300` to `$0409CC` (State `$0C0`) and `+$304` to `$040C50` (State `$0C1`) for `$30`, `$31`, `$32`.
- [ ] Match initialization instantiates active leader in State `$0C0` at `$101080` (P1) or `$101980` (P2).
- [ ] Standby teammates are instantiated in State `$0C1` off-screen with `action = $0000`.
- [ ] Object RAM structures initialized without corrupting neighbouring character memory slots.
- [ ] Unit tests pass verifying `$704A2` table pointers and simulated object initialization.

_PT-BR:_

- _[ ] Tabela realocada `$704A2` mapeia os deslocamentos `+$300` para `$0409CC` (Estado `$0C0`) e `+$304` para `$040C50` (Estado `$0C1`) para `$30`, `$31`, `$32`._
- _[ ] Inicialização da luta instancia o líder ativo no Estado `$0C0` em `$101080` (P1) ou `$101980` (P2)._
- _[ ] Parceiros de reserva são instanciados no Estado `$0C1` fora da tela com `action = $0000`._
- _[ ] Estruturas de objetos na RAM são inicializadas sem corromper os blocos de memória dos lutadores vizinhos._
- _[ ] Bateria de testes unitários passa conferindo os ponteiros de `$704A2` e a inicialização simulada de objetos._
