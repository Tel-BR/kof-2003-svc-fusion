---
title: "Resolve a frame across declared graphics ranges"
triage: ready-for-agent
status: closed
assignee: Codex
---

# 02 Resolve a frame across declared graphics ranges

[Parent specification](../spec.md)

## What to build

Use the slot preparation command to register a synthetic fighter whose frame refers to tiles in two declared graphics ranges. The written frame must point to the corresponding destinations in Added Space. This proof uses invented graphics references for the kind of input that the single-range path currently rejects.

_PT-BR: Usar o comando de preparação de slot para registrar um lutador sintético com um quadro que referencia tiles em duas faixas gráficas declaradas. O quadro gravado deve apontar para os destinos correspondentes no Espaço Acrescentado. A prova usa referências gráficas inventadas para o tipo de entrada que o caminho de faixa única hoje rejeita._

## Blocked by

- [01 Register one match slot on top of Selection](01-register-one-match-slot-on-top-of-selection.md)

## Acceptance criteria

- [x] A successful CLI run prepares a slot with a frame containing references to both synthetic ranges. The resulting frame resolves each reference to the intended Added Space destination.
- [x] A slot with a single valid graphics range continues to produce the expected frame references.
- [x] Absent or ambiguous range mappings identify the affected reference and leave the input intact with no published output.

_PT-BR_

- [x] Uma execução bem-sucedida pela linha de comando prepara um slot com um quadro que referencia as duas faixas sintéticas. O quadro resultante aponta cada referência para o destino correspondente no Espaço Acrescentado.
- [x] Um slot com uma única faixa gráfica válida continua produzindo as referências de quadro esperadas.
- [x] Mapeamentos ausentes ou ambíguos identificam a referência afetada, preservam a entrada e impedem a publicação da saída.

## Comments

### 2026-11-26 — Resolution / Resolução

The slot CLI accepts a non-empty `resources.tiles` list of `{source_first, first, count}` objects. `source_first` starts the range of tile numbers used by the frames and `first` starts the corresponding destination range in Added Space. Each range covers `count` consecutive tiles. The existing `{first, count}` object keeps its metadata shape and declares tiles already at their destination. A single object can also specify `source_first` to remap its range. Output metadata records the normalized ranges in declaration order.

The installer resolves every drawn tile, including consecutive runs and masked records. It keeps the original encoding when the destinations fit. Otherwise it switches to a native format with explicit tile indices, updates the directory offsets and preserves shared frame entries. Missing or ambiguous source mappings identify the directory entry, tile ordinal and source tile number. Overlapping destination reservations identify both ranges. The CLI tests use invented programs and check the written bytes, diagnostics and preservation of the inputs. The existing CLI still registers one slot per run. [Batch composition](03-compose-and-verify-three-match-slots.md) builds on this contract.

_PT-BR: A CLI aceita uma lista não vazia em `resources.tiles`, com objetos `{source_first, first, count}`. `source_first` inicia a faixa de números de tile usados pelos quadros, `first` inicia a faixa correspondente no Espaço Acrescentado e `count` é o tamanho da faixa em tiles. O objeto `{first, count}` do ticket 01 mantém o formato nos metadados e declara tiles que já estão no destino. Um objeto único também pode incluir `source_first` para fazer o remapeamento. A saída registra as faixas normalizadas na ordem da declaração._

_O instalador resolve cada tile desenhado, inclusive sequências e registros com máscara. Mantém a codificação original quando ela comporta os destinos. Se precisar trocar para um formato nativo com índices explícitos, atualiza os deslocamentos do diretório e preserva as entradas que apontam para o mesmo quadro. Falhas no mapeamento identificam a entrada do diretório, a posição do tile e seu número na origem. Sobreposições nos destinos identificam as duas faixas. Os testes pela CLI usam imagens inventadas e conferem os bytes gravados, as mensagens e a preservação das entradas. A CLI continua registrando um slot por execução. A [montagem em lote](03-compose-and-verify-three-match-slots.md) parte desse contrato._
