---
title: "Compose and verify three match slots in one image"
triage: ready-for-agent
status: closed
assignee: Codex
---

# 03 Compose and verify three match slots in one image

[Parent specification](../spec.md)

## What to build

Prepare a single image for three distinct synthetic Fighter Declarations in slots `$30`, `$31` and `$32`, including a frame with two graphics ranges. The command validates the full plan, sets up shared structures once, registers each slot and publishes one reproducible result. The existing Pre-fight & Intro tickets own playable proof.

_PT-BR: Preparar uma única imagem para três Declarações do Lutador sintéticas e distintas nos slots `$30`, `$31` e `$32`, incluindo um quadro que usa duas faixas gráficas. O comando valida o plano completo, prepara as estruturas compartilhadas uma vez, registra cada slot e publica uma saída reproduzível. A prova jogável fica nos tickets de Pré-luta e Intro._

## Blocked by

- [02 Resolve a frame across declared graphics ranges](02-resolve-a-frame-across-declared-graphics-ranges.md)

## Acceptance criteria

- [x] A single CLI run from an input with the expected Selection setup registers all three slots. Inspection through the output lookups finds distinct frame banks, palettes, slot entries and prepared round registrations, including the frame that uses two ranges.
- [x] The finished image preserves the Selection and Order Select entries, native announcer configuration and expected original fighter lookups.
- [x] The full plan checks fixed program space, readable bank windows, Added Space tile ranges, palettes and table entries. A duplicate ID, out-of-range allocation or overlap aborts with a diagnostic that identifies the affected slot and resource and both owners of a conflicting reservation.
- [x] A failure in the last declaration preserves the inputs and publishes no partial image. Correcting the declaration allows a successful retry.
- [x] Two runs with identical inputs and declarations produce identical image hashes. The build records input and output identities, slot IDs, ranges and counts without including game data.

_PT-BR_

- [x] Uma execução pela linha de comando, sobre uma entrada com a Seleção esperada, registra os três slots. As consultas à saída encontram bancos de quadros, paletas, entradas e registros de intro próprios de cada slot, incluindo o quadro que usa duas faixas.
- [x] A imagem final preserva as entradas de Seleção e Escolha de Ordem, a configuração nativa do narrador e as consultas esperadas dos lutadores originais.
- [x] O plano completo confere as áreas fixas do programa, as janelas de banco legíveis, as faixas de tiles do Espaço Acrescentado, as paletas e as entradas de tabelas. Um ID duplicado, uma alocação fora dos limites ou uma sobreposição interrompe o comando e indica o slot e o recurso afetados, além dos dois responsáveis pela reserva em conflito.
- [x] Uma falha na última declaração preserva as entradas e impede a publicação de imagem parcial. Corrigir a declaração permite refazer a montagem com sucesso.
- [x] Duas execuções com as mesmas entradas e declarações produzem imagens com hashes idênticos. A montagem registra as identidades das entradas e saídas, os IDs, as faixas e as contagens sem incluir dados dos jogos.

## Playable follow-through

Use the existing [round replay](../../special-ops-pre-fight-intro/issues/07-announcer-sync-and-neutral-transition.md) once the [playable proof ticket](../../special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md) has a prepared candidate.

_PT-BR: Usar o replay de round quando o ticket de prova jogável tiver um candidato preparado._

## Comments

- 2026-11-26 — Ticket [01](01-register-one-match-slot-on-top-of-selection.md) delivered `match_install.py`, which installs the shared setup once and registers one slot per run. Its synthetic fixture places slot banks at `$600000`, `$800000` and `$300000`. In the real control image only the first 64 KiB of `$300000` and `$800000` are empty, so `$600000` cannot be used for a real build. Cross-slot conflicts currently surface as "not empty" without naming the other slot. The resolution in ticket 01 lists the open command, sound and `round_intro` points.

_PT-BR: O ticket [01](01-register-one-match-slot-on-top-of-selection.md) entregou o `match_install.py`, que instala a preparação compartilhada uma vez e registra um slot por execução. O teste sintético põe os bancos dos slots em `$600000`, `$800000` e `$300000`. Na imagem real de controle só os primeiros 64 KiB de `$300000` e `$800000` estão vazios, então `$600000` não serve para um build real. Conflitos entre slots aparecem hoje como "ocupado", sem nomear o outro slot. As pendências de comandos, som e `round_intro` estão na resolução do 01._

### 2026-11-26 — Resolution / Resolução

From the repository root, repeat `--declaration` for slots `$30`, `$31` and `$32`. The input must have the verified Selection setup and the destination must be a new directory under `private/`.

_PT-BR: Na raiz do repositório, repita `--declaration` para os slots `$30`, `$31` e `$32`. A entrada precisa ter a Seleção verificada e o destino deve ser um diretório novo em `private/`._

```powershell
python tools/kof2003/import_slot/match_install.py --program private/selection/program.bin --declaration private/slot-30/declaration.json --declaration private/slot-31/declaration.json --declaration private/slot-32/declaration.json --output private/trio-match
```

The command validates program bytes, Added Space reservations and generated lookup entries across all three declarations before applying the slot writes. It then registers the three prepared `$0370` intros together using the Match frame-bank table. Each slot supplies its own held intro pose and the idle, intro and standby handlers expected by the shared lifecycle. The output directory is published with both `program.bin` and `metadata.json`. The metadata records SHA-256 identities for the program input and output, each declaration and its resource files, along with slot IDs, ranges and counts. The one-declaration CLI is still available and keeps its single-slot metadata format.

Each slot reserves its own readable bank window. Before writing, the command checks that native state, step and palette entries match the unused `$3F` reference and that relocated action entries still match their sources. Intro steps must reference frames in the owning slot's bank. A state table that matches an original fighter outside the three required lifecycle handlers is rejected. Establish provenance for other differences through the independent preparation of each declaration.

The [synthetic CLI tests](../../../../tools/kof2003/import_slot/tests/test_match_install.py) inspect the three registrations and the two-range frame, verify the original lookups and preserved Selection, Order Select and announcer bytes, exercise collisions and late failures, and compare repeated outputs. The fixture banks do not establish a placement for a real candidate. The native command and sound integration and the playable proof follow the [Pre-fight & Intro candidate ticket](../../special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md).

_PT-BR: O comando valida as áreas do programa, as reservas do Espaço Acrescentado e as entradas de consulta geradas para as três declarações antes de gravar os slots. Em seguida, registra juntas as três intros `$0370` preparadas, usando a tabela de bancos da luta. Cada slot fornece sua pose final de intro e os handlers de neutro, intro e espera exigidos pelo ciclo compartilhado. O diretório de saída é publicado com `program.bin` e `metadata.json`. Os metadados registram os hashes SHA-256 do programa de entrada e de saída, de cada declaração e de seus arquivos de recursos, além dos IDs, das faixas e das contagens. A opção com uma declaração continua disponível e mantém o formato de metadados de um slot._

_Cada slot reserva sua própria janela legível de banco. Antes de gravar, o comando confere se as entradas nativas de estados, passos e paletas correspondem à referência sem uso `$3F` e se as entradas de ação realocadas correspondem às suas origens. Os passos da intro precisam apontar para quadros do banco do próprio slot. O comando rejeita tabelas de estados que coincidam com as de um lutador original fora dos três handlers exigidos pelo ciclo de round. A procedência das demais diferenças deve ser demonstrada na preparação independente de cada declaração._

_Os testes sintéticos pela CLI conferem os três registros e o quadro que usa duas faixas, verificam as consultas originais e os bytes de Seleção, Escolha de Ordem e narrador, exercitam conflitos e falhas tardias e comparam saídas de execuções repetidas. Os bancos da prova sintética não definem a alocação de um candidato real. A integração nativa de comandos e som e a prova jogável seguem no ticket do candidato de Pré-luta e Intro._
