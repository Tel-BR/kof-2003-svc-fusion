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

### Goals:
1. Identify which routines in KOF 2003 are safe/generic across all 32 original fighters.
2. Establish a "sanitized/neutral template" or a clean C stub binding that strips out all character-unique side effects before any new move logic is attached.

_PT-BR: Como conectar um Personagem Importado às rotinas universais do motor do KOF 2003 (andar, pular, defender, cair, troca de tag) sem herdar comportamentos específicos de um molde (como chamas verdes do Ash, temporizadores do Sans-Culotte ou lógica de tiros)?_
