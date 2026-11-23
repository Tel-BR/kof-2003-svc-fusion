---
id: "01"
title: "Automated SVC ROM table-tree extractor"
label: wayfinder:research
mode: AFK
status: open
assignee: ""
blocked_by: []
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
