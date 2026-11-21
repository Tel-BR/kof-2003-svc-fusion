---
id: 04
title: "MAME capture of child objects and spawn reference points"
label: wayfinder:research
mode: AFK
status: open
assignee: ""
blocked_by: []
---

# 04 MAME capture of child objects and spawn reference points

## Question

How does SVC Chaos manage child objects (projectiles, trails, hit sparks, visual effects) in RAM, and how can MAME capture their exact spawn origin offsets relative to the parent fighter's position?

This directly addresses the bug identified during Guile's playtest where projectiles travelled along the floor because the child object's reference point in SVC differed from the KOF 2003 template's reference point.

_PT-BR: Como o SVC Chaos gerencia objetos filhos (projéteis, rastros, centelhas de impacto, efeitos visuais) na RAM, e como o MAME pode capturar suas coordenadas exatas de origem relativas à posição do lutador pai?_
