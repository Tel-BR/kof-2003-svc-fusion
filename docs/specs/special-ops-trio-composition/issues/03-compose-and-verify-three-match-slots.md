---
title: "Compose and verify three match slots in one image"
triage: ready-for-agent
status: open
---

# 03 Compose and verify three match slots in one image

[Parent specification](../spec.md)

## What to build

Prepare a single image for three distinct synthetic Fighter Declarations in slots `$30`, `$31` and `$32`, including a frame with two graphics ranges. The command validates the full plan, sets up shared structures once, registers each slot and publishes one reproducible result. The existing Pre-fight & Intro tickets own playable proof.

_PT-BR: Preparar uma única imagem para três Declarações do Lutador sintéticas e distintas nos slots `$30`, `$31` e `$32`, incluindo um quadro que usa duas faixas gráficas. O comando valida o plano completo, prepara as estruturas compartilhadas uma vez, registra cada slot e publica uma saída reproduzível. A prova jogável fica nos tickets de Pré-luta e Intro._

## Blocked by

- [02 Resolve a frame across declared graphics ranges](02-resolve-a-frame-across-declared-graphics-ranges.md)

## Acceptance criteria

- [ ] A single CLI run from an input with the expected Selection setup registers all three slots. Inspection through the output lookups finds distinct frame banks, palettes, slot entries and prepared round registrations, including the frame that uses two ranges.
- [ ] The finished image preserves the Selection and Order Select entries, native announcer configuration and expected original fighter lookups.
- [ ] The full plan checks fixed program space, readable bank windows, Added Space tile ranges, palettes and table entries. A duplicate ID, out-of-range allocation or overlap aborts with a diagnostic that identifies the affected slot and resource and both owners of a conflicting reservation.
- [ ] A failure in the last declaration preserves the inputs and publishes no partial image. Correcting the declaration allows a successful retry.
- [ ] Two runs with identical inputs and declarations produce identical image hashes. The build records input and output identities, slot IDs, ranges and counts without including game data.

_PT-BR_

- [ ] Uma execução pela linha de comando, sobre uma entrada com a Seleção esperada, registra os três slots. As consultas à saída encontram bancos de quadros, paletas, entradas e registros de intro próprios de cada slot, incluindo o quadro que usa duas faixas.
- [ ] A imagem final preserva as entradas de Seleção e Escolha de Ordem, a configuração nativa do narrador e as consultas esperadas dos lutadores originais.
- [ ] O plano completo confere as áreas fixas do programa, as janelas de banco legíveis, as faixas de tiles do Espaço Acrescentado, as paletas e as entradas de tabelas. Um ID duplicado, uma alocação fora dos limites ou uma sobreposição interrompe o comando e indica o slot e o recurso afetados, além dos dois responsáveis pela reserva em conflito.
- [ ] Uma falha na última declaração preserva as entradas e impede a publicação de imagem parcial. Corrigir a declaração permite refazer a montagem com sucesso.
- [ ] Duas execuções com as mesmas entradas e declarações produzem imagens com hashes idênticos. A montagem registra as identidades das entradas e saídas, os IDs, as faixas e as contagens sem incluir dados dos jogos.

## Playable follow-through

Use the existing [round replay](../../special-ops-pre-fight-intro/issues/07-announcer-sync-and-neutral-transition.md) once the [playable proof ticket](../../special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md) has a prepared candidate.

_PT-BR: Usar o replay de round quando o ticket de prova jogável tiver um candidato preparado._

## Comments

- 2026-11-26 — Ticket [01](01-register-one-match-slot-on-top-of-selection.md) delivered `match_install.py`, which installs the shared setup once and registers one slot per run. Its synthetic fixture places slot banks at `$600000`, `$800000` and `$300000`. In the real control image only the first 64 KiB of `$300000` and `$800000` are empty, so `$600000` cannot be used for a real build. Cross-slot conflicts currently surface as "not empty" without naming the other slot. The resolution in ticket 01 lists the open command, sound and `round_intro` points.

_PT-BR: O ticket [01](01-register-one-match-slot-on-top-of-selection.md) entregou o `match_install.py`, que instala a preparação compartilhada uma vez e registra um slot por execução. O teste sintético põe os bancos dos slots em `$600000`, `$800000` e `$300000`. Na imagem real de controle só os primeiros 64 KiB de `$300000` e `$800000` estão vazios, então `$600000` não serve para um build real. Conflitos entre slots aparecem hoje como "ocupado", sem nomear o outro slot. As pendências de comandos, som e `round_intro` estão na resolução do 01._
