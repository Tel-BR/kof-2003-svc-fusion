---
title: "Chun-Li ($32) authentic round intro animation and safe VROM voice"
triage: ready-for-agent
---

# 06 Chun-Li ($32) authentic round intro animation and safe VROM voice

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CLEAN PER-ID ADDED SPACE DATA**
> Chun-Li's intro animation step scripts and sprite frames must reside in Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 expansions). Voice sample must be allocated strictly within the 131 pages reserved for the trio in safe Route B VROM space.

## What to build

Implement Chun-Li's (`$32`) authentic SVC round entrance sequence (`action D0 = $0370`, SVC animation 352: martial arts palm/fist salute, stepping into fighting stance). Install step scripts and sprite frames into Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 table expansions). Map rival scanner tables (`$052C00` and `$052D00`) to generic intro `action $0370`. Allocate safe VROM Route B pages for Chun-Li's intro voice line (+9) and trigger it via animation step script opcode `0xFC` (`0x00737A`) at the authentic animation frame. Update `docs/fighters/chunli.md`.

_PT-BR: Implementar a sequência autêntica de entrada de round da Chun-Li (`$32`) (`action D0 = $0370`, animação 352 do SVC: saudação marcial de punho e palma aberta, entrando em postura de luta). Instalar os scripts de passos e quadros de sprite no Espaço Acrescentado (`$80000+` no Conjunto Gráfico, expansões de tabelas dos Bancos 1 e 2). Mapear as tabelas de varredura de rivais (`$052C00` e `$052D00`) para a intro genérica `action $0370`. Alocar páginas seguras da Rota B na VROM para a fala de introdução da Chun-Li (+9) e dispará-la pelo opcode de script de animação `0xFC` (`0x00737A`) no quadro de animação autêntico. Atualizar `docs/fighters/chunli.md`._

## Blocked by

- [03 Match object allocation and standby teammate lifecycle](03-match-object-allocation-and-standby-setup.md)

## Acceptance criteria

- [ ] Chun-Li `action $0370` step script and sprite frame descriptors installed in Added Space without colliding with existing entries.
- [ ] Round 1 rival scanning tables (`$052C00`/`$052D00`) dispatch Chun-Li to `action $0370` across all opponent pairings.
- [ ] Chun-Li intro voice sample (+9) installed strictly within the allocated Route B safe VROM pages.
- [ ] M1 sound descriptors and 68000 sound command words configured and triggered via opcode `0xFC` in the step script.
- [ ] `docs/fighters/chunli.md` updated with pre-fight and intro technical declarations.
- [ ] Static ROM and animation script unit tests pass with zero regressions.

_PT-BR:_

- _[ ] Script de passos de `action $0370` e descritores de quadros de sprite da Chun-Li instalados no Espaço Acrescentado sem colidir com dados existentes._
- _[ ] Tabelas de varredura de rivais da 1ª rodada (`$052C00`/`$052D00`) despacham Chun-Li para `action $0370` em todas as combinações de adversários._
- _[ ] Amostra de voz de introdução da Chun-Li (+9) instalada estritamente nas páginas seguras alocadas da Rota B na VROM._
- _[ ] Descritores de som no M1 e palavras de comando de som no 68000 configurados e acionados via opcode `0xFC` no script de passos._
- _[ ] `docs/fighters/chunli.md` atualizado com as declarações técnicas de pré-luta e intro._
- _[ ] Testes unitários estáticos de ROM e scripts de animação passam com zero regressões._
