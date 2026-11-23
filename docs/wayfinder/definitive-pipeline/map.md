---
label: wayfinder:map
title: "Map: Definitive Automated Pipeline & Feasibility Gate / Mapa: Pipeline Automatizado Definitivo e Marco de Viabilidade"
status: closed
---

# Map: Definitive Automated Pipeline & Feasibility Gate

_Mapa: Pipeline Automatizado Definitivo e Marco de Viabilidade. Cada seção traz o inglês primeiro e o português do Brasil logo depois._

Tickets live in [`tickets/`](./tickets/), one file per ticket. See "Wayfinding operations" in `docs/agents/issue-tracker.md` for how to query the frontier, claim, and resolve.

## Destination

Establish whether an automated, deterministic extraction-and-compilation pipeline can translate raw SVC Chaos binary ROM structures (animation trees, frame layers, durations, collision boxes, audio triggers, and child object lifecycles) into native KOF 2003 data tables, step scripts, and C state dispatchers with authentic fidelity and sustainable maintenance; and deliver an uncompromising, evidence-based Go / No-Go decision on completing the 26 SVC Exclusive Characters versus gracefully archiving the project.

_PT-BR: Estabelecer se um pipeline de extração e compilação automatizado e determinístico é capaz de traduzir as estruturas binárias da ROM do SVC Chaos (árvores de animação, camadas de quadros, durações, caixas de colisão, gatilhos de áudio e ciclos de objetos filhos) em tabelas de dados, step scripts e despachantes em C nativos do KOF 2003 com fidelidade autêntica e manutenção sustentável; e fornecer uma decisão de Go / No-Go intransigente e baseada em evidências sobre concluir os 26 personagens exclusivos do SVC versus arquivar o projeto com elegância._

## Notes

- **The Core Problem:** The artisanal, manual approach of hunting animation IDs and hardcoding per-fighter dictionaries (`hugo_moveset.py`, `guile_moveset.py`) proved fragile, slow, and non-generalizable. Each fighter revealed subtle discrepancies in crouching heights, short-hop flag collisions (`$025BDC`), projectile origins, and missing universal reaction scripts (~120 states).
- **The Pipeline Thesis:** Both KOF 2003 and SVC Chaos are Neo Geo MVS titles built on Motorola 68000 and shared SNK engine ancestry. Their data structures are deterministic. Rather than guessing offsets in Python scripts or relying on screen recording, an automated tool (`svc_extract.py`) can walk the raw binary trees of SVC (Tables 0..36), map them against a Universal Action Matrix, and generate clean KOF 2003 Step Scripts and relocated ROM data automatically.
- **Why SVC Recompilation is Not a Drop-in Fix:** SVC's Work RAM layout, object structures, and interrupt model collide directly with KOF 2003. A native recomp of SVC does not solve how two distinct games share one screen, one physics loop, and one tag system. The pipeline must act as the bridge.
- **Single Ticket Per Session:** Each session addresses exactly one ticket, claiming it prior to work and documenting the resolution and evidence clearly.
- **Hard Rule:** Never commit game data (ROM binaries, extracted sprites, disassembly listings, save states) to git. All private assets remain in `private/`.
- **Language Convention:** Human-facing documentation is bilingual (English first, Brazilian Portuguese second). Conversational exchange with the owner is in Brazilian Portuguese.

_PT-BR:_
- _**O Problema Central:** A abordagem artesanal e manual de garimpar IDs de animação e preencher dicionários específicos por lutador (`hugo_moveset.py`, `guile_moveset.py`) provou-se frágil, lenta e não generalizável. Cada personagem revelou discrepâncias sutis em alturas de agachamento, conflitos de flags de pulo curto (`$025BDC`), origens de projéteis e ausência de scripts universais de reação (~120 estados)._
- _**A Tese do Pipeline:** Tanto o KOF 2003 quanto o SVC Chaos são títulos de Neo Geo MVS desenvolvidos sobre o Motorola 68000 com ancestralidade de motor SNK compartilhada. Suas estruturas de dados são determinísticas. Em vez de adivinhar deslocamentos em scripts Python ou depender de gravações visuais, uma ferramenta automatizada (`svc_extract.py`) pode percorrer as árvores binárias puras do SVC (Tabelas 0..36), confrontá-las contra uma Matriz Universal de Ações e gerar Step Scripts limpos e tabelas relocadas para o KOF 2003 de forma automática._
- _**Por que o Recomp do SVC não é uma solução pronta:** O layout de Work RAM, as estruturas de objetos e o modelo de interrupção do SVC colidem diretamente com o KOF 2003. Um recomp nativo do SVC não resolve como dois jogos distintos compartilham a mesma tela, o mesmo loop de física e o mesmo sistema de TAG. O pipeline precisa atuar como essa ponte de tradução._
- _**Um Ticket por Sessão:** Cada sessão resolve exatamente um ticket, realizando o claim antes de iniciar e documentando a resolução e as evidências com clareza._
- _**Regra Obrigatória:** Nunca versione dados do jogo (ROMs, sprites extraídos, listagens de disassembly, save states) no git. Todos os arquivos privados permanecem em `private/`._
- _**Convenção de Idioma:** Documentação para humanos é bilíngue (inglês primeiro, português do Brasil depois). A conversa com o dono é em português do Brasil._

## Decisions so far

<!-- the index: one line per closed ticket, enough to judge relevance -->
- [Automated SVC ROM table-tree extractor](tickets/01-svc-automated-table-extractor.md): Deterministic 68000 binary extractor (svc_extract.py) parses all 37 character tables, 12,749 scripts and 104,410 steps without unknown opcodes, verified on Guile and Hugo.
- [KOF 2003 universal state & step script compiler](tickets/02-kof-universal-state-compiler.md): Automated compiler (kof_compiler.py) maps all 121 universal engine states, normalizes ground displacements, isolates short hops from crouching normals, and builds valid step directories, verified on Guile and Hugo.
- [End-to-end pipeline prototype verification on Guile and Hugo](tickets/03-pipeline-prototype-verification.md): Automated pipeline validates both Guile and Hugo in the Rehearsal without manual dictionary edits in under 60 seconds at 100.00% native execution.
- [Definitive feasibility gate: full roster vs curated tier vs archival](tickets/04-definitive-feasibility-gate.md): Owner selected Option B (Curated Tier of 4–8 high-impact fighters) executed cleanly without Template Fighters, using dedicated C state engines, authentic VROM audio, and native SROM art (ADR 0005).

## Not yet specified

<!-- Fog of war: in-scope investigations that will sharpen as the frontier advances -->
- None remaining. All map objectives completed and strategic direction established.

## Out of scope

<!-- Ruled beyond the destination -->
- Continuing manual, ad-hoc hex inspection and dictionary guessing without automated binary extraction.
- Porting remaining SVC characters prior to validating the automated pipeline on the reference benchmarks (Guile & Hugo).
- Rewriting core KOF 2003 native engine systems (rendering pipeline, tag mechanics, sound driver).
