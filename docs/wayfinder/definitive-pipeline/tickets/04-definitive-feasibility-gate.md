---
id: "04"
title: "Definitive feasibility gate: full roster vs curated tier vs archival"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: antigravity
blocked_by: ["03"]
---

# 04 Definitive feasibility gate: full roster vs curated tier vs archival

## Question

Based on the empirical evidence, pipeline automation degree, and engineering turnaround measured during the Ticket 03 prototypes, what is the definitive strategic decision for the repository:

1. **Option A — Proceed with Full 26-Fighter Roster:**
   - The automated pipeline extracts and compiles fighters with minimal per-character manual tuning (< 4 hours per fighter).
   - Proceed to feature specs (`docs/specs/`) and systematically import all 26 SVC Exclusive Characters.
2. **Option B — Pivot to a Curated Tier (4–8 High-Impact Fighters):**
   - Certain complex mechanics (unique transformations, complex summon entities like Zero/Cyber Woo/Red Arremer) carry high manual overhead, but iconic fighters (e.g. Guile, Ken, Chun-Li, Sagat, Boxer, Hugo) work cleanly.
   - Deliver a polished, balanced fusion game featuring a curated tier rather than the full roster.
3. **Option C — Gracefully Archive the Project:**
   - If the architectural impedance mismatch between KOF 2003 and SVC Chaos remains stubbornly high even with automated tooling, formally archive the project.
   - Publish all reverse-engineering documentation, table formats, and research findings as an open gift to the Neo Geo and fighting game decompilation communities.

### Purpose:
Give the owner absolute transparency and a firm decision point. No more endless exploratory maps: this gate concludes the planning phase with a decisive commitment.

_PT-BR:_

## Pergunta

Com base nas evidências empíricas, no grau de automação das ferramentas e no tempo de desenvolvimento medido durante os protótipos do Ticket 03, qual é a decisão estratégica definitiva para o repositório:

1. **Opção A — Prosseguir com o Elenco Completo de 26 Lutadores:**
   - O pipeline automatizado extrai e compila lutadores com ajuste manual mínimo por personagem (< 4 horas por lutador).
   - Avançar para as especificações de funcionalidade (`docs/specs/`) e importar sistematicamente todos os 26 personagens exclusivos do SVC.
2. **Opção B — Pivotar para um Elenco Curado (4 a 8 Lutadores de Alto Impacto):**
   - Certas mecânicas complexas (transformações exclusivas, entidades convocadas como Zero/Cyber Woo/Red Arremer) demandam esforço manual excessivo, mas lutadores icônicos (ex.: Guile, Ken, Chun-Li, Sagat, Boxer, Hugo) funcionam perfeitamente.
   - Entregar um jogo de fusão polido e equilibrado com um elenco selecionado em vez do elenco integral.
3. **Opção C — Arquivar o Projeto com Elegância:**
   - Se a incompatibilidade arquitetural entre o KOF 2003 e o SVC Chaos permanecer inviavelmente alta mesmo com ferramentas automatizadas, arquivar formalmente o projeto.
   - Publicar toda a documentação de engenharia reversa, formatos de tabelas e descobertas da pesquisa como contribuição aberta para as comunidades de Neo Geo e decompilação de jogos de luta.

## Decision Criteria

| Metric | Option A (Full Roster) | Option B (Curated Tier) | Option C (Archive) |
|---|---|---|---|
| **Pipeline Automation** | > 95% automatic from ROM | > 80% automatic | < 70% automatic |
| **Effort per Fighter** | < 4 hours | 1–2 days | > 1 week per fighter |
| **Combat Fidelity** | Flawless Neo Geo feel | Flawless on selected tier | Persistent engine glitches |
| **Maintenance Burden** | Sustainable | Manageable | Exhausting / Unsustainable |

## Resolution

**Approved: Option B — Curated Tier (High-Impact Fighters), executed "the right way" without shortcuts or scaffolding.**

The owner reviewed the technical findings from the Ticket 03 prototype in the Rehearsal and decisively selected Option B, rejecting template hacks and shortcuts. The automated template pipeline (`neutral_template.py`, based on Ash Crimson Slot `$00`, composite letter splicing in SROM, and partial sound sample patching) proved that trying to force a fighter into an existing template creates an uncanny, compromised hybrid rather than an authentic arcade experience.

### Core Architectural Mandate for the Curated Tier:

1. **Abolish Template Fighters (`Lutador-molde`):**
   - No imported fighter shall inherit or borrow another fighter's state dispatch, command tables, or audio routing. Slot `$30` (and subsequent imported slots) must be configured from scratch with dedicated entry points.
2. **Dedicated Native C State Engines:**
   - Write clean, maintainable C state machines (e.g. `src/fighters/guile_state.c`) that evaluate genuine player input (charge directions, motions), manage action transitions, and interface with KOF 2003's shared engine subsystems cleanly.
3. **Pure Binary Extraction as Ground Truth:**
   - Keep `svc_extract.py` as the deterministic extraction tool for animations, poses, sprite layers, collision boxes, and frame durations directly from the SVC Chaos ROM, eliminating artisanal Python dictionary hacks.
4. **Authentic VROM Sound Banks:**
   - Import the complete voice profile of each curated fighter (light/heavy grunts, jump cries, special shouts, win quotes, round start dialogue) into KOF 2003's VROM and map them to dedicated character audio dispatch tables, eliminating any sound bleeding from base game fighters.
5. **Authentic SROM Art & UI:**
   - Draw genuine tile fonts and character select portraits directly into the SROM tables, discarding stitched nameplate workarounds.
6. **Curated Roster Scope:**
   - Concentrate engineering on a focused, high-impact roster (beginning with Guile and Hugo, followed by iconic picks such as Ken, Chun-Li, Sagat, and Boxer) where full artisanal polish delivers authentic Neo Geo arcade quality.

Recorded in [ADR 0005: Curated Tier and Template-Free Native Fighter Architecture](../../../adr/0005-curated-tier-and-template-free-architecture.md).

_PT-BR:_

## Resolução

**Aprovado: Opção B — Elenco Curado (Lutadores de Alto Impacto), executado "do jeito certo", sem atalhos nem andaimes.**

O dono do repositório avaliou os resultados técnicos do protótipo do Ticket 03 no Ensaio e escolheu decisivamente a Opção B, rejeitando gambiarras e atalhos de moldes. O pipeline de molde automatizado (`neutral_template.py`, baseado no Ash Crimson Slot `$00`, montagem de letras recortadas na SROM e injeção parcial de áudio) provou que forçar um lutador sobre a carcaça de outro gera um híbrido bizarro e desajeitado em vez de uma experiência autêntica de arcade.

### Mandato Arquitetural Obrigatório para o Elenco Curado:

1. **Abolir os Lutadores-molde:**
   - Nenhum personagem importado herdará ou tomará emprestado o despacho de estados, tabelas de comando ou roteamento de áudio de outro lutador. O Slot `$30` (e futuros slots importados) deve ser estruturado do zero com pontos de entrada dedicados.
2. **Máquinas de Estado Nativas em C Dedicadas:**
   - Escrever máquinas de estado limpas e sustentáveis em C (ex.: `src/fighters/guile_state.c`) que leiam os inputs reais do jogador (cargas de direção, movimentos), gerenciem transições de ação e conversem de forma limpa com os subsistemas compartilhados do KOF 2003.
3. **Extração Binária Pura como Fonte da Verdade:**
   - Manter o `svc_extract.py` como ferramenta determinística de extração para animações, poses, camadas de sprites, caixas de colisão e durações de quadros diretamente da ROM do SVC Chaos, eliminando de vez dicionários manuais em Python.
4. **Bancos de Som Autênticos na VROM:**
   - Importar o perfil sonoro completo de cada lutador curado (gritos de dor leve/pesado, pulos, gritos de golpes especiais, frases de vitória e diálogos de abertura) para a VROM do KOF 2003, associados a tabelas de áudio próprias, eliminando qualquer vazamento de áudio do jogo base.
5. **Arte e Interface Autênticas na SROM:**
   - Inserir fontes de tiles reais e portraits de seleção autênticos diretamente nas tabelas da SROM, descartando montagens de letras recortadas de outros nomes.
6. **Escopo do Elenco Curado:**
   - Concentrar o esforço de engenharia em um elenco selecionado e de alto impacto (começando por Guile e Hugo, seguidos por ícones como Ken, Chun-Li, Sagat e Boxer), onde o acabamento artesanal garanta qualidade genuína de arcade Neo Geo.

Registrado em [ADR 0005: Elenco Curado e Arquitetura de Lutadores Nativos Sem Molde](../../../adr/0005-curated-tier-and-template-free-architecture.md).
