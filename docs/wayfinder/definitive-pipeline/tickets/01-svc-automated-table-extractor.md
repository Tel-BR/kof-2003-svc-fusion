---
id: "01"
title: "Automated SVC ROM table-tree extractor"
label: wayfinder:research
mode: AFK
status: closed
assignee: antigravity
blocked_by: []
research: research/01-svc-automated-table-extractor:docs/wayfinder/definitive-pipeline/research/01-svc-automated-table-extractor.md
---

# 01 Automated SVC ROM table-tree extractor

## Question

Can an automated tool (`tools/kof2003/import_slot/svc_extract.py`) parse decrypted SVC Chaos 68000 ROM binaries (`maincpu.bin`) directly across all fighter character tables (Table 0..36), traversing complete animation script trees, pose pointer sequences, multi-layer sprite flags, frame duration arrays, collision boxes (push, hurt, hit), and child object spawn metadata without relying on manual Lua screen recordings or trial-and-error hex offsets?

### Purpose:
Eliminate the primary bottleneck identified during Hugo and Guile prototyping: the error-prone, manual guesswork of animation IDs, timing lengths, and sprite offsets. An automated binary parser extracts ground truth directly from the game's ROM tables in seconds.

_PT-BR:_

## Pergunta

É possível criar uma ferramenta automatizada (`tools/kof2003/import_slot/svc_extract.py`) que percorra diretamente os binários 68000 descriptografados da ROM do SVC Chaos (`maincpu.bin`) através de todas as tabelas dos personagens (Tabelas 0..36), extraindo árvores completas de scripts de animação, sequências de ponteiros de poses, flags de camadas múltiplas de sprites, durações de quadros, caixas de colisão (push, hurt, hit) e metadados de criação de objetos filhos, sem depender de gravações visuais manuais em Lua ou adivinhação de offsets hexadecimais?

### Objetivo:
Eliminar o principal gargalo identificado durante a prototipagem do Hugo e do Guile: o trabalho manual e frágil de garimpar IDs de animação, tempos de quadros e posições de sprites. Um parser binário automatizado extrai a verdade bruta diretamente das tabelas da ROM em segundos.

## Context & Known Offsets

- In SVC Chaos, fighter tables are indexed per character. For instance:
  - Guile: Table 19 (`$240000` base)
  - Hugo: Table 26 (`$240000` base)
- An animation entry contains:
  1. Duration count (in ticks / 60 Hz frames)
  2. Pointer to display pose descriptor (hardware tiles, x/y offsets, multi-layer bit 13/15)
  3. Collision box references (vulnerability boxes, attack hitboxes, body pushbox)
  4. Script control opcode (loop, branch, end, spawn child object, trigger sound)
- Existing tools:
  - `tools/kof2003/import_slot/svc_solo_slice.py` extracts raw graphics blocks and palette entries.
  - `tools/kof2003/match/svc_capture.lua` records RAM states at runtime.
  - Missing link: Static binary tree walker that extracts complete movesets from ROM directly into structured JSON / Python data models.

## Expected Deliverables

1. Binary structure specification for SVC Chaos Tables 0..36 (entry format, opcodes, end tokens).
2. Prototype implementation of `tools/kof2003/import_slot/svc_extract.py`.
3. Validation test comparing extracted data for Guile (Table 19) and Hugo (Table 26) against known working actions.

## Resolution

**Yes, automated extraction is fully achievable and deterministic.** The automated tool `tools/kof2003/import_slot/svc_extract.py` was implemented and verified across all 37 fighter tables ($0 \dots 36$) in the decrypted SVC Chaos ROM (`maincpu.bin`).

1. **Binary Structure Specification:**
   - **Bank Architecture:** Bank $n=1$ ($\text{CPU} + \$100000$) holds pose tables; Bank $n=2$ ($\text{CPU} + \$200000$) holds animation scripts; Bank $n=3$ ($\text{CPU} + \$300000$) holds 6-byte pose record arrays.
   - **Root Pointers:** `$0A172C` (pose tables), `$0A17E4` (animation indices, 512 words per character), `$0A24D2` (script pointer tables), file `$500002` (6-byte record array base pointers).
   - **Script Steps (6 bytes each):** Display frames (`b0 < $80`, duration in 60 Hz ticks = $\text{b0} + 1$, word index into 6-byte records) and control opcodes (`$FD` = 6-byte collision box for slots 0..3; `$FE` = end/hold last frame; `$FA` = spawn child entity/projectile; `$FB` = signed X displacement; `$FC` = sound trigger code; `$FF`/`$F9` = loop restart).
   - **Multi-layer Flags:** Pose record word bit 13 (`0x2000`) marks chained multi-layer sprite frames; bits 14 (`0x4000`) and 15 (`0x8000`) encode vertical and horizontal sprite flips.
   - **Zero Undefined Opcodes:** Complete traversal across all 37 tables parsed **12,749 unique animation scripts** containing **104,410 steps** with zero unknown opcodes.

2. **Validation Against Known Benchmarks:**
   - **Guile (Table 19):** 1,688 records, 444 poses, 343 unique animations. Idle (`0x00`), Walk Forward (`0x01`), Walk Back (`0x02`), and normals match `guile_moveset.py` 100% on frame counts, durations, and record addresses (e.g. `$230CB4`, `$230CE4`, `$230D08`). Multi-layer chain flag verified on Sonic Boom pose record 565 (`$2319F2`).
   - **Hugo (Table 26):** 2,072 records, 583 poses, 350 unique animations. Idle (`0x00`, 20 frames / 93 ticks), Walk Forward (`0x01`, 14 frames / 43 ticks, base `$240002`), and Walk Back (`0x02`, 14 frames / 57 ticks, base `$240056`) match `hugo_moveset.py` with zero discrepancies.

3. **Deliverables Created:**
   - Tool: `tools/kof2003/import_slot/svc_extract.py`
   - Test suite: `tools/kof2003/import_slot/tests/test_svc_extract.py` (9 passed in 1.16s)
   - Research record: `research/01-svc-automated-table-extractor:docs/wayfinder/definitive-pipeline/research/01-svc-automated-table-extractor.md`

_PT-BR:_

## Resolução

**Sim, a extração automatizada é plenamente realizável e determinística.** A ferramenta automatizada `tools/kof2003/import_slot/svc_extract.py` foi implementada e validada em todas as 37 tabelas de lutadores ($0 \dots 36$) na ROM descriptografada do SVC Chaos (`maincpu.bin`).

1. **Especificação das Estruturas Binárias:**
   - **Arquitetura de Bancos:** Banco $n=1$ ($\text{CPU} + \$100000$) para tabelas de poses; Banco $n=2$ ($\text{CPU} + \$200000$) para scripts de animação; Banco $n=3$ ($\text{CPU} + \$300000$) para vetores de registros de 6 bytes.
   - **Ponteiros Raiz:** `$0A172C` (tabelas de poses), `$0A17E4` (índices de animação, 512 words por lutador), `$0A24D2` (tabelas de ponteiros de script), arquivo `$500002` (ponteiros de registros de 6 bytes).
   - **Passos de Script (6 bytes cada):** Quadros de exibição (`b0 < $80`, duração a 60 Hz = $\text{b0} + 1$, word index para os registros) e opcodes de controle (`$FD` = caixas de colisão de 6 bytes para vagas 0..3; `$FE` = fim/sustentação do último quadro; `$FA` = criação de objeto filho/projétil; `$FB` = deslocamento assinado em X; `$FC` = gatilho de som; `$FF`/`$F9` = reinício em laço).
   - **Marcas de Múltiplas Camadas:** O bit 13 (`0x2000`) da palavra de pose marca o encadeamento de camadas adicionais de sprite para o mesmo quadro; bits 14 (`0x4000`) e 15 (`0x8000`) representam espelhamentos V e H.
   - **Zero Opcodes Desconhecidos:** O processamento completo das 37 tabelas extraiu **12.749 scripts únicos** contendo **104.410 passos**, sem qualquer opcode desconhecido.

2. **Validação contra os Referenciais:**
   - **Guile (Tabela 19):** 1.688 registros, 444 poses, 343 animações únicas. Parado (`0x00`), Andar para frente (`0x01`), Andar para trás (`0x02`) e golpes normais conferem 100% com `guile_moveset.py` em durações, contagens de quadros e endereços de CPU (`$230CB4`, `$230CE4`, `$230D08`). Marca de camada múltipla verificada no Sonic Boom (registro 565, `$2319F2`).
   - **Hugo (Tabela 26):** 2.072 registros, 583 poses, 350 animações únicas. Parado (`0x00`, 20 quadros / 93 ticks), Andar para frente (`0x01`, 14 quadros / 43 ticks, base `$240002`) e Andar para trás (`0x02`, 14 quadros / 57 ticks, base `$240056`) conferem perfeitamente com `hugo_moveset.py`.

3. **Entregas Criadas:**
   - Ferramenta: `tools/kof2003/import_slot/svc_extract.py`
   - Suíte de testes: `tools/kof2003/import_slot/tests/test_svc_extract.py` (9 aprovados em 1,16s)
   - Registro de pesquisa: `research/01-svc-automated-table-extractor:docs/wayfinder/definitive-pipeline/research/01-svc-automated-table-extractor.md`
