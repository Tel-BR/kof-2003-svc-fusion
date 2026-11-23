---
id: "01"
title: "What the import tools need to fill IDs $31 and $32"
label: wayfinder:research
mode: AFK
status: open
assignee: claude-research
blocked_by: []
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
