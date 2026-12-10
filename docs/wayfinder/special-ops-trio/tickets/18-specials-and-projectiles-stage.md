---
id: "18"
title: "Define the trio's Specials and Projectiles Import Stage, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: open
assignee: claude
blocked_by: ["17"]
---

# 18 Define the trio's Specials and Projectiles Import Stage, ready for /to-spec

## Question

How should the special moves and projectiles of Guile, Dhalsim and Chun-Li be cut and approved? The stage starts from the approved Basic Combat candidate `cand-win` and the [Basic Combat playbook](../../../playbooks/basic-combat.md). On 2026-12-10 the owner moved this stage ahead of throws (see the stage order in the map's Notes).

- Decide which special moves of each fighter are in scope, from an inventory measured in the SVC data, including Dhalsim's Yoga Teleport, which has no KOF 2003 counterpart.
- Decide how imported commands are read: KOF 2003's command reader or SVC timing for motion and charge inputs, and how the charge state of Guile's and Chun-Li's moves is kept ([ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md), [ADR 0005](../../../adr/0005-curated-tier-and-template-free-architecture.md)). No Native Dispatch Hook for a fighter exists yet in `src/`.
- Decide how projectiles behave against KOF 2003 rules: spawning, trajectory, collision with stock projectiles, limits on screen, and adapted damage, applying [ADR 0003](../../../adr/0003-imported-cancels-come-from-svc-data.md) for cancels.
- Decide the internal deliveries and their order (by mechanism or by fighter), and the owner proof for each: screenshot, side-by-side comparison clip or play in Rehearsal.
- Decide whether Basic Combat tickets 12 (aerial commands and throws) and 13 (received grabs) close before this stage, run alongside it, or move to the throws stage.

### Português (Brasil)

Como recortar e aprovar os golpes especiais e projéteis de Guile, Dhalsim e Chun-Li? A etapa parte do candidato aprovado do Combate Básico, `cand-win`, e do [roteiro do Combate Básico](../../../playbooks/basic-combat.md). Em 10/12/2026 o dono adiantou esta etapa para antes dos arremessos (veja a ordem das etapas nas notas do mapa).

- Decidir quais especiais de cada lutador entram, a partir de um inventário medido nos dados do SVC, incluindo o Yoga Teleport do Dhalsim, que não tem equivalente no KOF 2003.
- Decidir como os comandos importados são lidos: leitor de comandos do KOF 2003 ou tempos do SVC para meia-lua e carga, e como fica o estado de carga dos golpes do Guile e da Chun-Li ([ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md), [ADR 0005](../../../adr/0005-curated-tier-and-template-free-architecture.md)). Ainda não existe nenhum Gancho Nativo de Despacho de lutador em `src/`.
- Decidir como os projéteis se comportam pelas regras do KOF 2003: criação, trajetória, choque com projéteis originais, limite na tela e dano adaptado, aplicando o [ADR 0003](../../../adr/0003-imported-cancels-come-from-svc-data.md) aos cancelamentos.
- Decidir as entregas internas e a ordem delas (por mecânica ou por lutador) e a prova do dono de cada uma: print, clipe comparativo lado a lado ou jogar no Ensaio.
- Decidir se os tickets 12 (ataques aéreos de comando e arremessos aéreos) e 13 (agarrões sofridos) do Combate Básico fecham antes desta etapa, correm junto ou vão para a etapa de arremessos.
