---
title: "Resolve a frame across declared graphics ranges"
triage: ready-for-agent
status: open
---

# 02 Resolve a frame across declared graphics ranges

[Parent specification](../spec.md)

## What to build

Use the slot preparation command to register a synthetic fighter whose frame refers to tiles in two declared graphics ranges. The written frame must point to the corresponding destinations in Added Space. This proof uses invented graphics references for the kind of input that the single-range path currently rejects.

_PT-BR: Usar o comando de preparação de slot para registrar um lutador sintético com um quadro que referencia tiles em duas faixas gráficas declaradas. O quadro gravado deve apontar para os destinos correspondentes no Espaço Acrescentado. A prova usa referências gráficas inventadas para o tipo de entrada que o caminho de faixa única hoje rejeita._

## Blocked by

- [01 Register one match slot on top of Selection](01-register-one-match-slot-on-top-of-selection.md)

## Acceptance criteria

- [ ] A successful CLI run prepares a slot with a frame containing references to both synthetic ranges. The resulting frame resolves each reference to the intended Added Space destination.
- [ ] A slot with a single valid graphics range continues to produce the expected frame references.
- [ ] Absent or ambiguous range mappings identify the affected reference and leave the input intact with no published output.

_PT-BR_

- [ ] Uma execução bem-sucedida pela linha de comando prepara um slot com um quadro que referencia as duas faixas sintéticas. O quadro resultante aponta cada referência para o destino correspondente no Espaço Acrescentado.
- [ ] Um slot com uma única faixa gráfica válida continua produzindo as referências de quadro esperadas.
- [ ] Mapeamentos ausentes ou ambíguos identificam a referência afetada, preservam a entrada e impedem a publicação da saída.
