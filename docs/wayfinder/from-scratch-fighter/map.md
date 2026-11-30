---
label: wayfinder:map
title: "Map: From-scratch fighter viability and MAME capture expansion"
status: closed
---

# Map: From-scratch fighter viability and MAME capture expansion

## Destination

A working, playable prototype in the Rehearsal (`Jogar-Ensaio.cmd`) of an Imported Character running on clean, synthesized data and neutral engine routines (without inheriting move behavior, timings, residual objects or projectile bugs from a specific KOF 2003 Template Fighter), with the workflow, feasibility, and per-fighter maintenance cost measured on Guile and on a simpler Exclusive Character to reach a definitive verdict on porting the full 26-fighter SVC roster.

_PT-BR: Um protótipo funcional e jogável no Ensaio (`Jogar-Ensaio.cmd`) de um Personagem Importado rodando sobre dados sintetizados limpos e rotinas neutras do motor (sem herdar comportamento de golpes, tempos, objetos residuais ou anomalias de projéteis de um Lutador-molde específico do KOF 2003), com o fluxo, a viabilidade e o custo de manutenção por lutador medidos no Guile e em um Personagem Exclusivo mais simples para alcançar um veredito definitivo sobre a viabilidade de portar os 26 personagens exclusivos do SVC._

## Notes

- **Streamlined Scope:** Following community research (Research 00 & 01), we do not need 5 separate speculative MAME research tickets. We leverage known community offsets (`peon2/fbneo-training-mode`) and evaluate native C dispatch hooks (`src/exec.c`) to minimize 68k assembly friction.
- **Plan and prototype:** The map carries execution through two concrete prototypes (a simple striker and Guile) to establish real empirical cost before deciding on the remaining 24 fighters.
- **Hard rule:** No game data in git.
- **Language:** Bilingual docs (English first, Brazilian Portuguese second). Conversational exchange with the owner in Brazilian Portuguese.

## Decisions so far

<!-- the index: one line per closed ticket, enough to judge relevance -->
- [Prototype Hugo in the Rehearsal](tickets/05-prototype-simpler-fighter-in-rehearsal.md): Hugo template prototype abandoned per ADR 0005; template fighter method banned and archived in docs/legacy/guile-hugo-prototypes-archival.md. / _protótipo de molde do Hugo abandonado conforme ADR 0005; método de lutador-molde banido e arquivado em docs/legacy/guile-hugo-prototypes-archival.md._
- [Prototype Guile with corrected projectile spawn and clean state](tickets/06-prototype-guile-with-clean-projectiles.md): superseded by formal Special Operations trio pipeline (special-ops-selection, special-ops-pre-fight-intro) per ADR 0005. / _superado pelo pipeline formal do trio Operações Especiais conforme ADR 0005._
- [Project viability verdict and 26-fighter roadmap decision](tickets/07-project-viability-verdict-and-roadmap.md): formally decided by ADR 0005; 26-fighter automated bulk import abandoned in favor of Curated Tier (4–8 fighters) with template-free native C state machines. / _decidido formalmente pela ADR 0005; importação automatizada de 26 lutadores abandonada em favor do Elenco Curado (4 a 8 lutadores) sem moldes._
- [Core Architecture: 68k binary ROM tables vs Native C dispatch hooks](tickets/01-architecture-68k-vs-c-hooks.md): hybrid model ([ADR 0004](../../adr/0004-hybrid-rom-data-and-native-c-hooks.md)): frames, step scripts, boxes and palettes stay in relocated ROM data tables consumed by KOF 2003's engine; character-specific moves, projectiles and state machines execute as Native C Dispatch Hooks (`src/exec.c`) with typed Work RAM accessors, optional tail-calls to generic 68k helpers, per-fighter C override of universal states (`$00`–`$6F`) when physics diverge (e.g. Dhalsim's jump), a surgical `--verify` whitelist, and our authored C code tracked openly under `src/` in git. / _modelo híbrido ([ADR 0004](../../adr/0004-hybrid-rom-data-and-native-c-hooks.md)): quadros, step scripts, caixas e paletas continuam em tabelas de dados na ROM consumidas pelo motor do KOF 2003; golpes próprios, projéteis e máquinas de estado rodam como Ganchos Nativos de Despacho em C (`src/exec.c`) com acessores tipados da RAM, chamadas opcionais a sub-rotinas 68k genéricas, sobrescrita sob demanda de estados universais (`$00`–`$6F`) quando a física divergir (ex.: pulo do Dhalsim), whitelist cirúrgica no `--verify` e nosso código C autoral aberto em `src/` no git._
- [Select a simpler SVC Exclusive Character as benchmark](tickets/02-select-simpler-exclusive.md): Hugo chosen as the benchmark alongside Guile; isolates physical strikes, command grabs, large collision envelopes and zero projectiles from projectile lifecycle pools, complementing Guile's charge-and-projectile profile. / _Hugo escolhido como benchmark ao lado de Guile; isola golpes físicos, agarrões de comando, caixas de colisão de grande porte e zero projéteis sem gerenciamento de pools de tiros, complementando o perfil de cargas e projéteis do Guile._
- [Build unified MAME capture tool using community hitbox offsets](tickets/03-unified-mame-capture-tool.md): consolidated community RAM offsets (P1/P2 base, 16 child objects, positions, velocities, boxes, pushboxes, vitals) into automated MAME capture script (`svc_capture.lua`) emitting JSON Lines, and Python parser/analysis tool (`svc_capture.py`) for animation durations, displacements and projectile lifecycles without manual hex inspection. / _endereços de RAM da comunidade (base P1/P2, 16 objetos filhos, posições, velocidades, caixas, pushboxes, vitais) consolidados em script MAME (`svc_capture.lua`) gerando JSON Lines e ferramenta Python (`svc_capture.py`) para extrair durações de animação, deslocamentos e ciclos de vida de projéteis sem inspeção hexadecimal manual._
- [Define neutral template and isolate KOF 2003 generic engine routines](tickets/04-neutral-template-and-engine-boundary.md): verified all 627 universal KOF 2003 engine handlers (`$000`–`$06F` and `$0C0`–`$2C4`) and shared 68000 helper register contracts (`$02732A`/`$026A3C`, `$0272FC`, `$0106D8`, `$026F50`, `$02712E`, `$02A0A2`/`$02A1AE`, `$016A70`); traced Ash's green fire (`+$50` bits 3–5 = `3` -> `$7D` palette and odd step commands -> `$010FBC`), Sans-Culotte black blink (`RT1[0]` -> `+$DD = $09`, tint `$0E`, sub-list `1`), and floor-level Sonic Boom (`D3 = 0` ground origin vs `+56` chest altitude); specified the sanitized Neutral Template block in free fixed ROM (`$054600`–`$0553FF`, with 256 synthetic `RTS` hook slots at `$055200`–`$0553FE` routed in `src/exec.c`), and mapped Work RAM (`$101080`, `$107D1C`, `$107D7A`, `$107D8A`) and NEO-PVC RAM (`$2FE800`–`$2FEF26`) for tracked C headers (`src/kof2003_ram.h`, `src/kof2003_hooks.h`). / _verificados os 627 handlers universais do motor do KOF 2003 (`$000`–`$06F` e `$0C0`–`$2C4`) e os contratos das sub-rotinas auxiliares 68000; rastreadas as causas das chamas verdes do Ash (`+$50` bits 3–5 = `3` -> paleta `$7D` e comandos ímpares -> `$010FBC`), do piscar preto e perda de carga no Sans-Culotte (`RT1[0]` -> `+$DD = $09`, tinte `$0E`, sub-lista `1`) e do Sonic Boom no chão (`D3 = 0` vs `+56`); especificado o Molde Neutro sanitizado em ROM fixa livre (`$054600`–`$0553FF`, com 256 vagas sintéticas `RTS` em `$055200`–`$0553FE` roteadas em `src/exec.c`) e mapeadas a Work RAM e a NEO-PVC RAM para cabeçalhos C rastreados (`src/kof2003_ram.h`, `src/kof2003_hooks.h`)._

## Not yet specified

<!-- Fog of war: in-scope investigations that will sharpen as the frontier advances -->
- Automation level of MAME Lua batch extraction across multiple character profiles.
- AI state scripts and CPU combat behavior for imported fighters in single-player modes.
- Win quotes, victory art, and specific character dialogue sequences for the broader roster.

## Out of scope

<!-- Ruled beyond the destination -->
- Template Fighter (Lutador-molde) approach, manual animation dictionaries, and 26-fighter bulk import (deprecated, banned and archived in [Archival Record](../../legacy/guile-hugo-prototypes-archival.md)). / _Abordagem de Lutador-molde, dicionários manuais de animação e importação em massa de 26 lutadores (descontinuados, banidos e arquivados em [Registro de Arquivamento](../../legacy/guile-hugo-prototypes-archival.md))._
- Creating completely original characters with non-SNK/Capcom art.
- Porting all 26 Exclusive Characters within this single map (this map establishes the pipeline, tests the two benchmarks, and delivers the viability verdict).
- Rewriting core KOF 2003 engine mechanics (tag system, multi-shift, rendering pipeline).
