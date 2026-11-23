---
id: "01"
title: "What the import tools need to fill IDs $31 and $32"
label: wayfinder:research
mode: AFK
status: closed
assignee: claude-research
blocked_by: []
research: research/01-slots-31-32-tools:docs/wayfinder/special-ops-trio/research/01-slots-31-32-tools.md
---

# 01 What the import tools need to fill IDs $31 and $32

## Question

Today every import tool hard-codes ID `$30` (one imported fighter). The trio needs three IDs, `$30`-`$32`, in import order (guile-adelheid ticket 06). What has to change so the tools fill `$31` and `$32` as cleanly as `$30`?

- Which relocated tables, guards, lookups and selection cells already reach `$31`-`$3E` after the stage-1 relocation, and which only `$30`.
- Whether the selection art offsets (name label ID+`$1B`, portrait ID+`$49`, team icon ID+`$6E`, order strip ID+`$100`, palettes 28+2·ID and 20+2·ID, guile-adelheid ticket 02) land on free, non-colliding entries for `$31` and `$32`.
- Which fixed-ROM regions the slot-`$30` work occupies (state, bullet, effect and hook tables) and where a second and third slot can live.
- A list of every tool and constant that must take the ID as a parameter.

Facts only: addresses, sizes and counts, no game data.

_PT-BR:_

## Pergunta

Hoje todas as ferramentas de importação fixam o ID `$30` (um lutador importado). O trio precisa de três IDs, `$30`-`$32`, na ordem de importação (ticket 06 do mapa guile-adelheid). O que precisa mudar para as ferramentas preencherem `$31` e `$32` tão limpo quanto `$30`? Quais tabelas movidas, verificações, consultas e células de seleção já alcançam `$31`-`$3E` e quais só `$30`; se os deslocamentos da arte de seleção caem em entradas livres para `$31` e `$32`; onde ficam as tabelas fixas de um segundo e terceiro slot; e a lista de ferramentas e constantes que precisam receber o ID como parâmetro. Só fatos: endereços, tamanhos e contagens.

## Resolution

Findings: `git show research/01-slots-31-32-tools:docs/wayfinder/special-ops-trio/research/01-slots-31-32-tools.md` (commit `bf8952d`).

- **Structures already reach `$31`-`$3F`.** Stage 1 widened every structure to 64 entries: the 19 relocated tables, the 64×64 pair matrix, both intro tables, the guards, the presentation map (`$53100`), opponent proxy (`$532C0`) and frame-bank table (`$53340`); the routine-pointer tables at `$2B336`/`$2B45A` stop at `$3E`. VERIFIED.
- **Content and tools reach only `$30`.** Entries `$31`/`$32` hold leftover bytes of the next table in all 19 tables, the matrix and both intro tables, so nothing there is a safe default. Every tool writes `$30` from a constant; most refuse a second run, and `wire_slot_lookups.py`, `map_fighter_handlers.py` and `map_hitbox_kinds.py` refuse once another imported entry is non-default. Fix: split each tool into "install shared machinery once" and "fill one ID" with an `--id` parameter. 24 constants in 16 tools, 4 sites in `src/kof2003_hooks.*` and 18 test files, all listed with file:line.
- **Selection art offsets collide for all three IDs.** Group `$2C` has 512 animations; name labels `$4B`-`$4D` are portraits of `$02`-`$04`, portraits `$79`-`$7B` are team icons of `$0B`-`$0D`, icons `$9E`-`$A0` and strips `$131`/`$132` are other animations (`$130` is a shared placeholder). `presentation_assets.install` writes nothing, so even `$30` shows its source fighter's art. Proposed: four 64-entry art tables (name, portrait, icon, strip) at the seven lookup sites. Selection palettes (portraits 124-129, strips 116-121) do not collide.
- **Fixed ROM.** Slot `$30` uses `$54600`-`$555F7` (about 4 KiB). Free: `$555F8`-`$5FFFF` (43,528 bytes; proposed `$31` at `$55600`, `$32` at `$56600`) and `$B9E78`-`$F7FFF` (254,344 bytes; the only home for all 15 IDs). Banked `$716FB8`-`$8FFFFF` (about 2 MB) is free for frames and steps.
- **Graphics trap.** Chun-Li's tiles span SVC graphics pairs 1 and 2, which `svc_solo_slice.py:453` refuses; Guile and Dhalsim sit in pair 2.
- **Unverified:** which routine loads portrait/strip palettes and whether team icons use palette 102+ID (would clash with the trio's portrait palettes); what animations `$9E`-`$A0`, `$131`/`$132` are; three tables no tool fills even for `$30` (`$6C97E`, `$794A8`, `$48C8`); runtime behaviour of an unfilled `$31`.

_PT-BR: As estruturas já alcançam `$31`-`$3F` desde a etapa 1; o que só alcança `$30` é o conteúdo e as ferramentas (24 constantes em 16 ferramentas, 4 pontos em `src/`, 18 testes), que precisam ser divididas em "instalar uma vez" e "preencher um ID" com `--id`. Os deslocamentos da arte de seleção colidem com outras animações para os três IDs; as paletas de seleção não colidem. Há espaço fixo para `$31` e `$32` logo depois do bloco do `$30`. Os tiles da Chun-Li cruzam dois pares gráficos do SVC, o que `svc_solo_slice.py` recusa hoje._
