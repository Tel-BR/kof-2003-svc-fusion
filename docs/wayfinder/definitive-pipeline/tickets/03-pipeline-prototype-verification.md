---
id: "03"
title: "End-to-end pipeline prototype verification on Guile and Hugo"
label: wayfinder:prototype
mode: HITL
status: open
assignee: ""
blocked_by: ["01", "02"]
---

# 03 End-to-end pipeline prototype verification on Guile and Hugo

## Question

Does the combined automated pipeline (`svc_extract.py` -> `kof_compiler.py` -> `build_candidate.py` -> Native C dispatch hooks) produce a playable, high-fidelity candidate in the Rehearsal (`Jogar-Ensaio.cmd`) for both benchmark characters (Hugo for strikes/command grabs, Guile for charge/projectiles) without manual dictionary edits, delivering:
1. Authentic ground alignment and locomotion (no sprite sinking below the screen).
2. Proper isolation between crouching attacks, standing attacks, and short-hop attacks.
3. Correct close vs far normal detection.
4. Clean special move execution and accurate projectile spawn origins.
5. Functional guard, block stun, and universal hit reactions?

### Purpose:
Validate that the automated pipeline genuinely works in-game on the two most divergent character archetypes, establishing an empirical, repeatable turnaround time (minutes instead of weeks).

_PT-BR:_

## Pergunta

O pipeline automatizado integrado (`svc_extract.py` -> `kof_compiler.py` -> `build_candidate.py` -> Hooks em C nativos) produz um candidato jogável e de alta fidelidade no Ensaio (`Jogar-Ensaio.cmd`) para os dois personagens de referência (Hugo para golpes físicos/agarrões, Guile para cargas/projéteis) sem edições manuais em dicionários, entregando:
1. Alinhamento de chão e locomoção autênticos (sem afundar o sprite abaixo da tela).
2. Separação correta entre golpes agachados, golpes em pé e golpes de pulo curto.
3. Detecção precisa de normais de perto versus de longe.
4. Execução limpa de golpes especiais e origem correta de projéteis.
5. Defesa funcional, recuo de bloqueio e reações universais a golpes?

### Objetivo:
Validar que o pipeline automatizado realmente funciona na prática dentro do jogo para os dois arquétipos mais divergentes, estabelecendo um tempo de processamento empírico e repetível (minutos em vez de semanas).

## Testing Protocol

1. Run automated extractor on raw ROM:
   - `python tools/kof2003/import_slot/svc_extract.py --fighter guile`
   - `python tools/kof2003/import_slot/svc_extract.py --fighter hugo`
2. Compile Step Scripts and relocated ROM tables automatically:
   - `python tools/kof2003/import_slot/kof_compiler.py --fighter guile`
   - `python tools/kof2003/import_slot/kof_compiler.py --fighter hugo`
3. Build Rehearsal candidate:
   - `python tools/kof2003/import_slot/build_candidate.py --fighter guile`
4. Owner plays candidate via `Jogar-Ensaio.cmd` and evaluates combat fidelity against the checklist.

## Acceptance Criteria

- Zero hardcoded animation ID tables required in Python.
- Ground crouching and jumping attacks completely decoupled.
- Projectiles spawn at chest height, not floor level.
- Owner signs off that combat feel matches original Neo Geo arcade experience.
