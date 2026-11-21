---
id: 03
title: "Build unified MAME capture tool using community hitbox offsets"
label: wayfinder:task
mode: AFK
status: open
assignee: ""
blocked_by: []
---

# 03 Build unified MAME capture tool using community hitbox offsets

## Question

How can we consolidate the existing RAM offsets from `peon2/fbneo-training-mode` (`svc-hitboxes.lua`) into our MAME automation toolchain (`tools/kof2003/match/`) to dump a complete per-frame dataset (sprites, boxes, positions, and child objects) into a single structured format (JSON/TSV)?

### Starting Assets (from Research 00):
- Fighter base `0x10A100` / `0x10A380` (stride `0x280`).
- 16 generic child objects at `0x101000 + n*0x280`.
- Active collision mask at `+0x261`, 4 boxes at `+0x262..+0x274`, pushbox at `+0x27A`.
- Objective: Export frame-by-frame data automatically so manual hex inspection is never needed for animation and collision extraction.

_PT-BR: Como consolidar os endereços já descobertos da comunidade (`svc-hitboxes.lua`) no nosso conjunto de ferramentas MAME para exportar quadro a quadro os dados de colisão, posições e objetos filhos em um formato estruturado único (JSON/TSV)?_
