---
id: 03
title: "Build unified MAME capture tool using community hitbox offsets"
label: wayfinder:task
mode: AFK
status: closed
assignee: antigravity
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

## Resolution

Built and verified the unified MAME capture toolchain consolidating `peon2/fbneo-training-mode` offsets into `tools/kof2003/match/`:

1. **Integrated RAM Mapping (`svc_capture.lua`):**
   - **Fighter Objects:** Player 1 at `0x10A100`, Player 2 at `0x10A380` (stride `0x280`).
   - **Child Objects (16 generic slots):** `0x101000 + n * 0x280` (`n = 0..15`, stride `0x280`).
   - **World Coordinates & Orientation:** World X at `+0x18` (16-bit signed), World Y at `+0x20` (16-bit signed), Facing direction at `+0x31` (0 = right, 1 = left).
   - **Animation & Vitals:** Animation frame pointer at `+0x28` (32-bit dword), HP at `+0x139`, Meter at `+0xE8`, Stun at `+0x13E`, Guard at `+0x146`, Hit-stun detection at `0x10A2B0` (P1) / `0x10A530` (P2).
   - **Collision Boxes & Pushbox:** Active box bitmask at `+0x261` (bits 0–3 activate boxes 0–3). 4 box slots at `+0x262`, `+0x268`, `+0x26E`, `+0x274` (6 bytes each: box ID at `+0`, signed relative X scaled by 2 or -2 at `+1`, signed relative Y scaled by 2 at `+2`, half-width at `+3`, half-height at `+4`). Pushbox at `+0x27A` (unscaled relative X, relative Y, half-width, half-height).
   - **Camera & Draw Gate:** Camera X at `0x10B4CE` (+8), Camera Y at `0x10B4D6`, Draw Gate at `0x10B4B7`.
2. **Structured Output Format (JSON Lines):**
   - Captures each frame as a self-contained, compact JSON object written to `CAPTURE_LOG` (`.jsonl`).
   - Eliminates fixed column bloat, cleanly handles variable numbers of active child objects (0 to 16) and active collision boxes per frame.
3. **Python Processing & Analysis Tool (`svc_capture.py`):**
   - Parses the JSON Lines capture stream into typed dataclasses (`FrameCapture`, `EntityState`, `CollisionBox`, `PushBox`, `ChildEntity`).
   - `summarize_animations()` groups consecutive frames by animation pointer to deduce exact frame durations, physical displacements ($\Delta x, \Delta y$), and active box classifications ("hurt", "attack", "guard", "proj").
   - `detect_projectiles()` tracks spawned child objects across frames, recording their spawn frame, despawn frame, total lifetime, and relative spawn offset from P1.
   - `export_tsv()` exports per-frame structured metrics for regression testing or spreadsheet inspection.
4. **Validation:**
   - Live end-to-end execution verified against MAME 0.289 on SVC Chaos.
   - Unit tests in `tools/kof2003/match/tests/test_svc_capture.py` (100% pass) and `test_svc_capture_lua.py`.
   - Manual hex inspection is completely superseded by this pipeline.

---

### Resolução (PT-BR)

Construída e verificada a ferramenta unificada de captura no MAME consolidando os endereços do `peon2/fbneo-training-mode` em `tools/kof2003/match/`:

1. **Mapeamento de RAM Integrado (`svc_capture.lua`):**
   - **Objetos dos Lutadores:** Jogador 1 em `0x10A100`, Jogador 2 em `0x10A380` (passo `0x280`).
   - **Objetos Filhos (16 vagas genéricas):** `0x101000 + n * 0x280` (`n = 0..15`, passo `0x280`).
   - **Coordenadas de Mundo e Orientação:** X de mundo em `+0x18` (16-bit com sinal), Y de mundo em `+0x20` (16-bit com sinal), Direção em `+0x31` (0 = direita, 1 = esquerda).
   - **Animação e Estado:** Ponteiro de quadro de animação em `+0x28` (32-bit dword), Vida em `+0x139`, Barra de Especial em `+0xE8`, Stun em `+0x13E`, Defesa em `+0x146`, Detecção de Hit-stun em `0x10A2B0` (P1) / `0x10A530` (P2).
   - **Caixas de Colisão e Pushbox:** Máscara de ativação em `+0x261` (bits 0–3 ativam as caixas 0–3). 4 caixas em `+0x262`, `+0x268`, `+0x26E`, `+0x274` (6 bytes cada: ID em `+0`, X relativo com sinal multiplicado por 2 ou -2 em `+1`, Y relativo com sinal multiplicado por 2 em `+2`, meia-largura em `+3`, meia-altura em `+4`). Pushbox em `+0x27A` (X e Y relativos sem multiplicação, meia-largura, meia-altura).
   - **Câmera e Gate de Desenho:** Câmera X em `0x10B4CE` (+8), Câmera Y em `0x10B4D6`, Gate de Desenho em `0x10B4B7`.
2. **Formato Estruturado (JSON Lines):**
   - Grava cada quadro como um objeto JSON compacto em `CAPTURE_LOG` (`.jsonl`).
   - Elimina inchaço de colunas fixas e suporta nativamente quantidades variáveis de objetos filhos ativos (0 a 16) e caixas de colisão ativas por quadro.
3. **Processamento e Análise em Python (`svc_capture.py`):**
   - Lê e converte o fluxo JSON Lines em dataclasses tipadas (`FrameCapture`, `EntityState`, `CollisionBox`, `PushBox`, `ChildEntity`).
   - `summarize_animations()` agrupa quadros sequenciais pelo ponteiro de animação para deduzir tempos de permanência exatos, deslocamentos físicos ($\Delta x, \Delta y$) e classificações de caixas ("hurt", "attack", "guard", "proj").
   - `detect_projectiles()` rastreia objetos filhos criados ao longo dos quadros, registrando quadro de criação, destruição, duração e deslocamento inicial em relação ao P1.
   - `export_tsv()` exporta métricas tabulares quadro a quadro para conferência ou planilhas.
4. **Validação:**
   - Execução ponta a ponta validada no MAME 0.289 com SVC Chaos.
   - Suíte de testes automatizados em `tools/kof2003/match/tests/test_svc_capture.py` (100% de sucesso) e `test_svc_capture_lua.py`.
   - A inspeção manual em hexadecimal fica totalmente dispensada com este pipeline.
