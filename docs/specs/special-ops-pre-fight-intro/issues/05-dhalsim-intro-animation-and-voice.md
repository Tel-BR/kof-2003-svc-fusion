---
title: "Dhalsim ($31) authentic round intro animation and safe VROM voice"
triage: ready-for-agent
---

# 05 Dhalsim ($31) authentic round intro animation and safe VROM voice

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CLEAN PER-ID ADDED SPACE DATA**
> Dhalsim's intro animation step scripts and sprite frames must reside in Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 expansions). Voice sample must be allocated strictly within the 131 pages reserved for the trio in safe Route B VROM space.

## What to build

Implement Dhalsim's (`$31`) authentic SVC round entrance sequence (`action D0 = $0370`: levitating down in lotus posture, touching ground, and rising into fighting guard). Install step scripts and sprite frames into Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 table expansions). Map rival scanner tables (`$052C00` and `$052D00`) to generic intro `action $0370`. Allocate safe VROM Route B pages for Dhalsim's intro voice line (+8) and trigger it via animation step script opcode `0xFC` (`0x00737A`) at the authentic animation frame. Update `docs/fighters/dhalsim.md`.

_PT-BR: Implementar a sequência autêntica de entrada de round do Dhalsim (`$31`) (`action D0 = $0370`: levitando em postura de lótus, descendo suavemente ao chão e erguendo-se na postura de guarda). Instalar os scripts de passos e quadros de sprite no Espaço Acrescentado (`$80000+` no Conjunto Gráfico, expansões de tabelas dos Bancos 1 e 2). Mapear as tabelas de varredura de rivais (`$052C00` e `$052D00`) para a intro genérica `action $0370`. Alocar páginas seguras da Rota B na VROM para a fala de introdução do Dhalsim (+8) e dispará-la pelo opcode de script de animação `0xFC` (`0x00737A`) no quadro de animação autêntico. Atualizar `docs/fighters/dhalsim.md`._

## Blocked by

- [03 Match object allocation and standby teammate lifecycle](03-match-object-allocation-and-standby-setup.md)

## Acceptance criteria

- [ ] Dhalsim `action $0370` step script and sprite frame descriptors installed in Added Space without colliding with existing entries.
- [ ] Round 1 rival scanning tables (`$052C00`/`$052D00`) dispatch Dhalsim to `action $0370` across all opponent pairings.
- [ ] Dhalsim intro voice sample (+8) installed strictly within the allocated Route B safe VROM pages.
- [ ] M1 sound descriptors and 68000 sound command words configured and triggered via opcode `0xFC` in the step script.
- [ ] `docs/fighters/dhalsim.md` updated with pre-fight and intro technical declarations.
- [ ] Static ROM and animation script unit tests pass with zero regressions.

_PT-BR:_

- _[ ] Script de passos de `action $0370` e descritores de quadros de sprite do Dhalsim instalados no Espaço Acrescentado sem colidir com dados existentes._
- _[ ] Tabelas de varredura de rivais da 1ª rodada (`$052C00`/`$052D00`) despacham Dhalsim para `action $0370` em todas as combinações de adversários._
- _[ ] Amostra de voz de introdução do Dhalsim (+8) instalada estritamente nas páginas seguras alocadas da Rota B na VROM._
- _[ ] Descritores de som no M1 e palavras de comando de som no 68000 configurados e acionados via opcode `0xFC` no script de passos._
- _[ ] `docs/fighters/dhalsim.md` atualizado com as declarações técnicas de pré-luta e intro._
- _[ ] Testes unitários estáticos de ROM e scripts de animação passam com zero regressões._
