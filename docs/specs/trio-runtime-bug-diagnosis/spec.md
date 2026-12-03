---
title: "Special Operations trio runtime bug diagnosis and pre-stage safety guards"
status: closed
triage: ready-for-agent
---

# Special Operations trio runtime bug diagnosis and pre-stage safety guards

## Problem statement

Manual playtesting of the approved Standing Idle Rehearsal candidate (`cand-idle-integrated`) across Guile (`$30`), Dhalsim (`$31`) and Chun-Li (`$32`) confirmed that intro voices (Route F) and Standing Idle loops work cleanly, while exposing five recurring runtime failures shared by the entire trio:

1. Holding forward or back plays the walk animation in place with zero horizontal displacement.
2. Holding down crouches using the crouch-guard animation instead of neutral crouching.
3. Pressing up does nothing.
4. Triggering Quick Shift consumes one power stock, performs no switch, and soft-locks the fighter.
5. Taking a hit or pressing any unimplemented action (such as `A+B` roll or attack buttons) soft-locks the fighter.

Because every symptom repeats across all three fighters, they point to shared pipeline defects rather than fighter-specific quirks. Fixing the root patterns now prevents future Imported Characters (Round 2 Shotos and beyond) from inheriting them.

## Architectural boundary (hard rule)

Keep a **strict, explicit boundary** in both code and procedure between:

- **Officially measured and implemented behaviour:** animation indices, movement physics (walk speeds, jump arcs and velocities), collision boxes, normals, defense, hit reactions and Route F sounds that have been measured against SVC and approved in their own Import Stage.
- **Unimplemented-stage safety guards (fallbacks):** an explicitly isolated safety layer that prevents unimplemented states from soft-locking a fighter, consuming power stocks into a dead state, or running half-wired mechanics before their Import Stage arrives.

Do **not** invent unmeasured walk or jump speeds inside this diagnosis work. Measured ground/air physics, hitboxes/hurtboxes, defense, hit reactions, basic buttons and their sounds belong to the upcoming unified **Basic Combat** stage, to be opened only after Standing Idle ticket 04 closes.

## Solution and discipline

Follow the `/diagnosing-bugs` six-phase loop across four vertical slices:

1. Build a fast, deterministic, red-capable native fault harness reproducing all five failure patterns across Guile, Dhalsim and Chun-Li (Phases 1–2).
2. Fix the genuine mapping bug already present in the shared compiler (crouch animation indices `$004`–`$006`) and audit the universal SVC animation index table so verified and unverified mappings are clearly separated (Phases 3–6).
3. Diagnose why unimplemented states (hits, rolls, buttons, Quick Shift) soft-lock and why half-wired states (`$001`/`$002` walk with zeroed parameter rows) misbehave; replace the unsafe `handlers = [IDLE]` catch-all with an explicitly isolated, removable pre-stage safety guard that scales to every Imported Character without polluting future physics code (Phases 3–6).
4. Rebuild the integrated Route F Rehearsal candidate, prove all fault-harness checks and prior stage regressions pass, repoint `Jogar-Ensaio.cmd`, and record the discovered patterns to feed the upcoming Basic Combat stage.

## Handoff

The patterns found here and the guard-versus-measured contract for the Basic Combat stage are in [basic-combat-handoff.md](basic-combat-handoff.md). / _Os padrões encontrados e o contrato entre guarda e mecânica medida para o Combate Básico estão em [basic-combat-handoff.md](basic-combat-handoff.md)._

## Out of scope

- Measuring and implementing real walk speeds, run/backstep physics, jump arcs/velocities, pushboxes/hurtboxes/hitboxes, defense, hit reactions, normals, Quick Shift gameplay, or combat SFX/voices. Those belong to the future unified **Basic Combat** Import Stage (opened after Standing Idle ticket 04 closes).
- Per-fighter ad-hoc workarounds or Template Fighter borrowing (ADR 0005).

---

## Português (Brasil)

### Problema

O teste manual do candidato integrado aprovado da Postura Parada (`cand-idle-integrated`) com Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`) confirmou som de intro (Rota F) e Postura Parada perfeitos, mas expôs cinco falhas recorrentes em todo o trio:

1. Segurar frente ou trás roda a animação de andar no lugar, sem deslocamento horizontal.
2. Segurar baixo agacha exibindo a animação de defesa agachada em vez de agachar neutro.
3. Colocar para cima ainda não faz nada.
4. Acionar Quick Shift consome uma barra, não troca e trava o lutador.
5. Ser atingido ou acionar qualquer ação ainda não implantada (esquiva `A+B` ou botões) trava o lutador.

Como os sintomas se repetem nos três personagens, tratam-se de padrões de erro no pipeline compartilhado — resolvê-los agora impede que novos Personagens Importados do SVC herdem esses defeitos.

### Fronteira arquitetural (regra rígida)

Manter uma **separação explícita e limpa** no código e no procedimento entre:

- **O que é medido e implantado oficialmente:** índices de animação conferidos, físicas de andar e pular medidas contra o SVC, caixas hitbox/hurtbox/pushbox, defesa, apanhar, botões básicos e sons na Rota F, entregues na sua própria Etapa de Importação.
- **Guardas de segurança de etapas ainda não implantadas (fallback):** uma camada isolada e claramente identificada que impede o lutador de travar, gastar barra à toa ou rodar estados meio-ligados antes da etapa oficial chegar — fácil de substituir quando cada mecânica real entrar.

**Não** improvisar velocidades de andar ou pular não medidas dentro deste diagnóstico. Físicas medidas, defesa, apanhar, botões básicos, caixas e sons entram na futura spec unificada de **Combate Básico**, que só será aberta depois do fechamento do ticket 04 da Postura Parada.

### Solução e disciplina (`/diagnosing-bugs`)

1. Criar um harness nativo determinístico e reproduzível que deixe no vermelho cada uma das 5 falhas nos três lutadores (Fases 1–2).
2. Corrigir o erro real de mapeamento de agachar (`$004`–`$006`) no compilador compartilhado e auditar a tabela universal de índices SVC (Fases 3–6).
3. Isolar a camada de guarda para estados não implantados, eliminando travamentos (apanhar, `A+B`, botões, Quick Shift) e o comportamento meio-ligado de caminhada sem sujar a camada futura de física medida (Fases 3–6).
4. Recompilar o candidato integrado com Rota F, confirmar o harness verde + todas as regressões anteriores, reapontar `Jogar-Ensaio.cmd` e registrar os padrões encontrados para orientar a etapa de Combate Básico.
