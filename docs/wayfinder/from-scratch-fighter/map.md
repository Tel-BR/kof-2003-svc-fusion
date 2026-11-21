---
label: wayfinder:map
title: "Map: From-scratch fighter viability and MAME capture expansion"
status: open
---

# Map: From-scratch fighter viability and MAME capture expansion

## Destination

A working, playable prototype in the Rehearsal (`Jogar-Ensaio.cmd`) of an Imported Character running on its own action tables and physics parameters synthesized directly from broad SVC Chaos capture data (relying only on KOF 2003 generic engine routines, without inheriting move behavior, timings, residual objects or projectile bugs from a specific KOF 2003 Template Fighter), with the workflow, feasibility, and per-fighter maintenance cost measured on Guile and on a simpler Exclusive Character.

_PT-BR: Um protótipo funcional e jogável no Ensaio (`Jogar-Ensaio.cmd`) de um Personagem Importado rodando sobre tabelas de ação e parâmetros físicos próprios, sintetizados diretamente da captura ampla de dados do SVC Chaos (usando apenas as rotinas genéricas do motor do KOF 2003, sem herdar comportamento de golpes, tempos, objetos residuais ou anomalias de projéteis de um Lutador-molde específico do KOF 2003), com o fluxo, a viabilidade e o custo de manutenção por lutador medidos no Guile e em um Personagem Exclusivo mais simples._

## Notes

- **Plan and prototype:** The owner explicitly requested that this map carries execution through to a working prototype in the Rehearsal (testing two characters: Guile and a simpler Exclusive Character).
- **Hard rule:** No game data in git (no ROM bytes, no raw RAM dumps, no extracted art). Hashes, addresses, counts, and measurements are fine.
- **Language:** Bilingual docs (English first, Brazilian Portuguese second). Conversational exchange with the owner in Brazilian Portuguese.
- **MAME Capture:** Broad scope per owner request: capture hitboxes, velocities, displacements, child object spawn origins, hit-stun/reactions, input buffers, and cancel windows even if not all are immediately consumed.
- **Template independence:** The goal of "from-scratch" here is liberating the fighter from character-specific code (such as Ash's Sans-Culotte state, custom projectile routines, or green burn effects), while keeping KOF 2003's common engine framework (walking, jumping, guarding, knockdown, meter, and tagging).

## Decisions so far

<!-- the index: one line per closed ticket, enough to judge relevance -->

## Not yet specified

<!-- Fog of war: in-scope investigations that will sharpen as the frontier advances -->
- Scalability of the automated MAME extraction script across all 26 selectable SVC Exclusive Characters.
- Integration of custom 68k move state machines or native C dispatcher callbacks if KOF 2003 engine generic routines prove insufficient for complex special moves.
- Handling of unique special mechanics (e.g. command grabs, teleports, transformations) under the from-scratch pipeline.
- Sound trigger alignment: mapping sound requests directly from SVC move timestamps rather than inheriting the template's audio triggers.

## Out of scope

<!-- Ruled beyond the destination -->
- Creating totally original characters with non-SNK/Capcom art or made-up move sets.
- Porting all 26 Exclusive Characters in this map (this map establishes viability, the pipeline, and tests two benchmark fighters).
- Re-implementing KOF 2003 core system mechanics (Multi-Shift, team order, global physics).
