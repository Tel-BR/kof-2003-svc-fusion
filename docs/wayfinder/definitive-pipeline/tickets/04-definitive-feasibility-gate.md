---
id: "04"
title: "Definitive feasibility gate: full roster vs curated tier vs archival"
label: wayfinder:grilling
mode: HITL
status: open
assignee: ""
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
