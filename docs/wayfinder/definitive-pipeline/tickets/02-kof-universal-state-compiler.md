---
id: "02"
title: "KOF 2003 universal state & step script compiler"
label: wayfinder:research
mode: AFK
status: closed
assignee: antigravity
blocked_by: ["01"]
---

# 02 KOF 2003 universal state & step script compiler

## Question

How can the raw extracted animation, timing, and collision data from SVC Chaos (produced by Ticket 01) be systematically compiled into native KOF 2003 Step Scripts and relocated ROM data tables, providing full, authentic coverage for KOF 2003's universal engine handlers (~120 states for idle, crouch, runs, jumps, short-hops, guards, hit reactions, and knockdowns) without inheriting Template Fighter quirks or colliding with KOF-specific sub-routines (such as `$025BDC` short-hop flag handling)?

### Purpose:
Resolve the architectural impedance mismatch between SVC Chaos and KOF 2003. When a fighter is imported, KOF's common fight engine expects valid Step Scripts and frame descriptors for every standard state. Missing or misaligned scripts cause animation swaps (e.g. crouch attacks executing during short hops), sprite sinking, or engine crashes.

_PT-BR:_

## Pergunta

Como os dados brutos de animação, temporização e colisão extraídos do SVC Chaos (gerados pelo Ticket 01) podem ser sistematicamente compilados em Step Scripts nativos e tabelas de ROM relocadas compatíveis com o KOF 2003, fornecendo cobertura autêntica e completa para os manipuladores universais do motor do KOF 2003 (~120 estados para parado, agachado, corridas, pulos, pulos curtos, defesas, reações a golpes e quedas) sem herdar anomalias de Lutadores-molde ou colidir com sub-rotinas específicas do KOF (como o tratamento de flag de short-hop em `$025BDC`)?

### Objetivo:
Resolver a incompatibilidade arquitetural entre o SVC Chaos e o KOF 2003. Quando um lutador é importado, o motor comum de luta do KOF espera Step Scripts e descritores de quadros válidos para cada estado padrão. Scripts ausentes ou desalinhados causam trocas de animação (ex.: golpes agachados saindo em pulos curtos), afundamento do sprite no chão ou travamentos do motor.

## Key Technical Problems to Solve

1. **The Ground Reference Problem:**
   - KOF 2003 and SVC calculate ground-level Y-offsets differently (`y = -95` vs ground base). The compiler must normalize root displacement vectors automatically.
2. **The Short-Hop & Crouching Normal Separation:**
   - KOF 2003 subroutine `$025BDC` checks bit 3 of `+$D7` (short hop) to determine whether to execute jumping or crouching variants. The compiler must ensure that crouching actions and hop actions are bound to distinct, unambiguous script indices.
3. **Universal State Machine Coverage (~120 states):**
   - In KOF 2003, states `$00` through `$6F` govern universal mechanics (standing, turning, walking, crouching, guarding, light/heavy hit stuns, air hits, sweeps, wall bounces, tech rolls). The compiler must map corresponding SVC animation chains to each universal slot, guaranteeing zero unhandled fallback states.
4. **Collision Box Translation:**
   - Convert SVC 4-box formats (head hurt, body hurt, feet hurt, attack hit) into KOF 2003 collision tables with correct active frame timings.

## Expected Deliverables

1. Formal specification of the Universal Action & State Mapping Matrix (SVC Anim ID -> KOF 2003 State ID / Action ID).
2. Automated Step Script generator module (`tools/kof2003/import_slot/kof_compiler.py`).
3. Automated test validating that all 120 universal states for an imported fighter produce valid, crash-free Step Scripts.

## Resolution

**Yes, automated compilation of native KOF 2003 Step Scripts and universal states from raw SVC extracted data is fully deterministic, robust, and verified.** The compiler module `tools/kof2003/import_slot/kof_compiler.py` was implemented and validated against both benchmark characters (Guile, Table 19; Hugo, Table 26).

1. **Ground Reference Problem Resolved:**
   - In SVC Chaos, 6-byte pose records store top-anchored signed Y offsets (`y = -111` for standing idle, `y = -95` for crouching idle in Guile). In KOF 2003, step scripts express layer coordinates in 2-pixel units with positive Y pointing upward.
   - `kof_compiler.normalize_displacement(raw_x, raw_y)` converts coordinates deterministically: `kof_x = round(raw_x / 2.0)`, `kof_y = round(-raw_y / 2.0)`, clamped to signed 8-bit range `[-128, 127]`.
   - Guile standing converts to `y = +56`, crouching converts to `y = +48`; Hugo standing converts to `y = +95`, crouching to `y = +76`. Feet touch ground at `pos_y = 0` across all stances without sinking or visual clipping.

2. **Short-Hop & Crouching Normal Separation:**
   - KOF 2003 subroutine `$025BDC` branches based on `+$D7` bit 3 (short hop). At `D1 = 0`, reading shared tables caused crouching actions to execute mid-air during hops if assigned to `0x72, 0x7B, 0x84, 0x8D`.
   - `kof_compiler.py` establishes strict separation:
     - Ground Crouching Normals: Dedicated Action IDs `0x074` (A), `0x075` (B), `0x076` (C), `0x077` (D), mapped from SVC animations `0x58, 0x61, 0x62, 0x63` and dispatched via Native C hooks.
     - Airborne Hop Normals: Action IDs `0x072` (A), `0x07B` (B), `0x084` (C), `0x08D` (D), mapped from SVC animations `0x66, 0x6A, 0x6B, 0x6C`.
     - Directional Jump Normals: Actions `0x150`..`0x17F` (neutral, forward, backward rises and falls).
   - In the compiled 1,024-word step directory, crouching actions and hop actions occupy non-overlapping word offsets, preventing collision or misfires.

3. **Universal State Machine Coverage (121 States):**
   - Built the complete `UNIVERSAL_STATE_MATRIX` mapping 121 universal states:
     - All 112 states in `$000`–`$06F` (idle, turns, walking, crouching transitions, 4 jump arcs, landings, run, backstep, guards, rolls, GC rolls, tag entries/exits, blowback CD, normals).
     - Key lifecycle and reaction states in `$0C0`–`$2C4` (intro round entry `$0C0`, standby partner `$0C1`, guard crush `$0D4`, tech roll `$0D5`, dizzy launch `$0D8`, standing dizzy loop `$0D9`, knockdown ground bounce `$0E0`, lying face-down `$0E2`, wakeup recovery `$0E4`).
   - Each state includes multi-tier fallback chains: primary SVC animation -> fallback animation -> guaranteed idle `0x00`.
   - Result: **0 unhandled fallback states** across all 121 universal states.

4. **Collision Box Translation & Action $3FF:**
   - `translate_collision_box` converts SVC 4-box format (slot 0 push, slot 1 hurt high, slot 2 hurt low, slot 3 attack) into KOF 2003 6-byte records `[kind, attack_index, x_offset, y_offset, half_w, half_h]` with proper active frame timings.
   - `build_action_3ff_pushbox_set` compiles the 4-pushbox posture table (stand, crouch, jump, knockdown) required by KOF 2003 fighter creation routine `$023CE6`.

5. **Empirical Benchmark Verification:**
   - **Guile (Table 19):** 134 universal actions compiled, 787 steps encoded, 22,102 bytes total blob. All 121 states covered (0 unhandled). Round-trip decode test verified 8 frames for idle (Action 0), 6 frames for walk (Action 1).
   - **Hugo (Table 26):** 134 universal actions compiled, 998 steps encoded, 27,628 bytes total blob. All 121 states covered (0 unhandled). Round-trip decode test verified 20 frames for idle (Action 0), 3 frames for crouch (Action 0x35).
   - **Test Suite:** 9/9 tests passing in `tools/kof2003/import_slot/tests/test_kof_compiler.py` in 0.42s; 144/144 tests passing across full import_slot suite.

_PT-BR:_

## Resolução

**Sim, a compilação automatizada de Step Scripts nativos e estados universais do KOF 2003 a partir dos dados extraídos do SVC é totalmente determinística, robusta e verificada.** O módulo compilador `tools/kof2003/import_slot/kof_compiler.py` foi implementado e validado contra ambos os personagens de referência (Guile, Tabela 19; Hugo, Tabela 26).

1. **Problema da Referência de Chão Resolvido:**
   - No SVC Chaos, os registros de pose de 6 bytes armazenam deslocamentos Y com sinal ancorados no topo (`y = -111` na espera em pé, `y = -95` na espera agachada no Guile). No KOF 2003, os step scripts expressam coordenadas de camadas em unidades de 2 pixels com o Y positivo apontando para cima.
   - A função `kof_compiler.normalize_displacement(raw_x, raw_y)` realiza a conversão determinística: `kof_x = round(raw_x / 2.0)`, `kof_y = round(-raw_y / 2.0)`, limitada ao intervalo de 8 bits com sinal `[-128, 127]`.
   - O Guile em pé é convertido para `y = +56`, e agachado para `y = +48`; o Hugo em pé é convertido para `y = +95`, e agachado para `y = +76`. Os pés tocam o solo na linha base `pos_y = 0` em todas as posturas, eliminando afundamentos e falhas visuais.

2. **Separação de Pulo Curto (Short-Hop) e Normais Agachados:**
   - A sub-rotina `$025BDC` do KOF 2003 desvia com base no bit 3 de `+$D7` (short hop). Em `D1 = 0`, a leitura de tabelas compartilhadas fazia ataques agachados saírem no meio do ar caso atribuídos a `0x72, 0x7B, 0x84, 0x8D`.
   - O `kof_compiler.py` estabelece uma separação rígida:
     - Normais Agachados de Chão: Ações dedicadas `0x074` (A), `0x075` (B), `0x076` (C), `0x077` (D), mapeadas das animações SVC `0x58, 0x61, 0x62, 0x63` e despachadas via ganchos em C nativo.
     - Normais de Pulo Curto Aéreo: Ações `0x072` (A), `0x07B` (B), `0x084` (C), `0x08D` (D), mapeadas das animações SVC `0x66, 0x6A, 0x6B, 0x6C`.
     - Normais de Pulo Direcional: Ações `0x150`..`0x17F` (subidas e descidas neutro, frente e trás).
   - No diretório de passos de 1.024 palavras compilado, ações agachadas e ações de pulo ocupam posições sem sobreposição, impedindo colisões e disparos indevidos.

3. **Cobertura da Máquina de Estados Universal (121 Estados):**
   - Construída a `UNIVERSAL_STATE_MATRIX` cobrindo 121 estados universais:
     - Todos os 112 estados em `$000`–`$06F` (espera, giros, caminhada, transições de agachamento, 4 arcos de pulo, aterrissagens, corrida, backstep, defesas, esquivas, esquivas de Guard Cancel, entradas/saídas de troca, CD blowback, normais).
     - Estados-chave de ciclo de vida e reação em `$0C0`–`$2C4` (entrada de round `$0C0`, parceiro de espera `$0C1`, guard crush `$0D4`, rolamento de recuperação segura `$0D5`, lançamento por tontura `$0D8`, laço de tontura em pé `$0D9`, quique de queda `$0E0`, deitado de bruços `$0E2`, recuperação ao levantar `$0E4`).
   - Cada estado traz cadeias de fallback multicamadas: animação principal do SVC -> animação de contingência -> espera canônica `0x00`.
   - Resultado: **0 estados não tratados** em todos os 121 estados universais.

4. **Tradução de Caixas de Colisão e Ação $3FF:**
   - A função `translate_collision_box` converte o formato de 4 caixas do SVC (vaga 0 empurrão, 1 vulnerabilidade alta, 2 vulnerabilidade baixa, 3 ataque) em registros de 6 bytes do KOF 2003 `[kind, attack_index, x_offset, y_offset, half_w, half_h]` com temporizações corretas de quadros ativos.
   - A função `build_action_3ff_pushbox_set` compila o conjunto de 4 caixas de empurrão por postura (em pé, agachado, pulando, caído) exigido pela rotina `$023CE6` de criação de personagens do KOF 2003.

5. **Validação Empírica nos Referenciais:**
   - **Guile (Tabela 19):** 134 ações universais compiladas, 787 passos codificados, 22.102 bytes de blob total. Todos os 121 estados cobertos (0 não tratados). Teste de decodificação confirmou 8 quadros na espera (Ação 0) e 6 quadros no andar (Ação 1).
   - **Hugo (Tabela 26):** 134 ações universais compiladas, 998 passos codificados, 27.628 bytes de blob total. Todos os 121 estados cobertos (0 não tratados). Teste de decodificação confirmou 20 quadros na espera (Ação 0) e 3 quadros no agachado (Ação 0x35).
   - **Suíte de Testes:** 9 de 9 testes aprovados em `tools/kof2003/import_slot/tests/test_kof_compiler.py` em 0,42s; 144 de 144 testes aprovados em toda a suíte do import_slot.
