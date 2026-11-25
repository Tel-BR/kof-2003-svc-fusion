---
title: "Guile ($30) authentic round intro animation and safe VROM voice"
triage: ready-for-human
status: closed
---

# 04 Guile ($30) authentic round intro animation and safe VROM voice

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CLEAN PER-ID ADDED SPACE DATA**
> Guile's intro animation step scripts and sprite frames must reside in Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 expansions). Voice sample must be allocated strictly within the 131 pages reserved for the trio in safe Route B VROM space.

## What to build

Implement Guile's (`$30`) authentic SVC round entrance sequence (`action D0 = $0370`, SVC animation 348: adjusts sunglasses, draws comb, combs hair, pockets comb). Install step scripts and sprite frames into Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 table expansions). Map rival scanner tables (`$052C00` and `$052D00`) to generic intro `action $0370`. Allocate safe VROM Route B pages for Guile's round-start voice line (+10) and trigger it via animation step script opcode `0xFC` (`0x00737A`) at the authentic animation frame. Update `docs/fighters/guile.md`.

_PT-BR: Implementar a sequência autêntica de entrada de round do Guile (`$30`) (`action D0 = $0370`, animação 348 do SVC: ajeita óculos escuros, saca o pente, penteia o cabelo e guarda o pente). Instalar os scripts de passos e quadros de sprite no Espaço Acrescentado (`$80000+` no Conjunto Gráfico, expansões de tabelas dos Bancos 1 e 2). Mapear as tabelas de varredura de rivais (`$052C00` e `$052D00`) para a intro genérica `action $0370`. Alocar páginas seguras da Rota B na VROM para a fala de início de round do Guile (+10) e dispará-la pelo opcode de script de animação `0xFC` (`0x00737A`) no quadro de animação autêntico. Atualizar `docs/fighters/guile.md`._

## Blocked by

- [03 Match object allocation and standby teammate lifecycle](03-match-object-allocation-and-standby-setup.md)

## Acceptance criteria

- [x] Guile `action $0370` step script and sprite frame descriptors installed in Added Space without colliding with existing entries.
- [x] Round 1 rival scanning tables (`$052C00`/`$052D00`) dispatch Guile to `action $0370` across all opponent pairings.
- [x] Guile round-start voice sample (+10) installed strictly within the allocated Route B safe VROM pages.
- [x] M1 sound descriptors and 68000 sound command words configured and triggered via opcode `0xFC` in the step script.
- [x] `docs/fighters/guile.md` updated with pre-fight and intro technical declarations.
- [x] Static ROM and animation script unit tests pass with zero regressions.

_PT-BR:_

- _[x] Script de passos de `action $0370` e descritores de quadros de sprite do Guile instalados no Espaço Acrescentado sem colidir com dados existentes._
- _[x] Tabelas de varredura de rivais da 1ª rodada (`$052C00`/`$052D00`) despacham Guile para `action $0370` em todas as combinações de adversários._
- _[x] Amostra de voz de início de round do Guile (+10) instalada estritamente nas páginas seguras alocadas da Rota B na VROM._
- _[x] Descritores de som no M1 e palavras de comando de som no 68000 configurados e acionados via opcode `0xFC` no script de passos._
- _[x] `docs/fighters/guile.md` atualizado com as declarações técnicas de pré-luta e intro._
- _[x] Testes unitários estáticos de ROM e scripts de animação passam com zero regressões._
