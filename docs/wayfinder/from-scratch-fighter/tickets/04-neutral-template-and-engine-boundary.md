---
id: 04
title: "Define neutral template and isolate KOF 2003 generic engine routines"
label: wayfinder:research
mode: AFK
status: open
assignee: ""
blocked_by: ["01"]
---

# 04 Define neutral template and isolate KOF 2003 generic engine routines

## Question

How can an Imported Character bind to KOF 2003's universal engine routines (walking, jumping, guarding, knockdown, tagging) without inheriting character-specific quirks from a template fighter (such as Ash's green fire palettes, Sans-Culotte timers, or custom projectile logic)?

### Goals (under [ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md)):
1. Identify the exact KOF 2003 generic 68000 engine routines shared across all original fighters for universal states (`$00`–`$6F`) and the shared 68000 helper subroutines (such as action/step-script initialization and child-object spawning) that Native C Dispatch Hooks can tail-call.
2. Specify the sanitized per-fighter 721-entry state-handler table (`$704A2`) and command list layout that strips out all Template Fighter side effects (Ash's green flame palettes, Sans-Culotte timers, residual child objects) and binds character-specific states (`$70+`) — plus any overridden universal state (e.g. non-standard jump physics) — to synthetic hook addresses routed in `src/exec.c` and tracked under `src/`.
3. Map the KOF 2003 Work RAM (`$101080`, `$107D1C`) and PVC RAM fields needed by the tracked C struct accessors in `src/`.

_PT-BR: Como conectar um Personagem Importado às rotinas universais do motor do KOF 2003 (andar, pular, defender, cair, troca de tag) sem herdar comportamentos específicos de um molde (como chamas verdes do Ash, temporizadores do Sans-Culotte ou lógica de tiros), mapeando as sub-rotinas 68000 compartilhadas, a tabela de 721 estados sanitizada para os Ganchos Nativos de Despacho em C ([ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md)) e os campos de Work RAM para os cabeçalhos em `src/`?_
