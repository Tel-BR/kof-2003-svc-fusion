---
title: "Reproducible native fault harness for the 5 trio failure patterns"
triage: ready-for-agent
status: open
touches: [import-tools]
---

# 01 Reproducible native fault harness for the 5 trio failure patterns

[Parent specification](../spec.md)

## What to build

Execute Phases 1 and 2 of `/diagnosing-bugs` against the integrated Route F candidate (`cand-idle-integrated`) across all three Imported Characters (Guile `$30`, Dhalsim `$31`, Chun-Li `$32`). Deliver a fast, deterministic, agent-runnable native replay fault harness under `tools/kof2003/match/` (with all probe logs and artifacts strictly under `private/`) that reproduces and asserts against every owner-reported symptom:

1. Forward/back walk input producing animation with zero horizontal displacement (`Δx = 0`).
2. Down input playing crouch-guard animation instead of neutral crouch.
3. Up input producing no jump transition (captured cleanly as an unimplemented-stage observation, distinct from a soft-lock).
4. Quick Shift input consuming a power stock and leaving the fighter soft-locked.
5. Taking an opponent hit or pressing unimplemented inputs (`A+B` roll, normal buttons) leaving the fighter soft-locked (never returning to neutral Standing Idle `$000`).

Minimise each reproduction to the smallest deterministic input script that still fails, confirm every failure repeats across Guile, Dhalsim and Chun-Li, and record the exact state, action, flags, power stock and `pos_x` telemetry signature for each failure pattern in the ticket resolution so tickets 02 and 03 can diagnose and fix them from hard evidence.

_PT-BR: Executar as Fases 1 e 2 do `/diagnosing-bugs` sobre o candidato integrado com Rota F (`cand-idle-integrated`) nos três Personagens Importados (Guile `$30`, Dhalsim `$31`, Chun-Li `$32`). Entregar um harness nativo rápido, determinístico e executável por agente em `tools/kof2003/match/` (com logs e saídas estritamente em `private/`) que reproduz e mede os cinco sintomas relatados pelo dono:_

1. _Frente/trás animando andar com deslocamento horizontal zero (`Δx = 0`)._
2. _Baixo exibindo animação de defesa agachada em vez de agachar neutro._
3. _Cima não iniciando transição de pulo (registrado como etapa futura ainda não implantada, separado de travamento)._
4. _Quick Shift consumindo barra e travando o lutador._
5. _Levar golpe do oponente ou apertar comandos não implantados (`A+B`, botões normais) travando o lutador sem retorno à Postura Parada (`$000`)._

_Minimizar cada reprodução ao menor roteiro determinístico que continua falhando, confirmar o padrão nos três lutadores e registrar na resolução a assinatura exata da sonda (estado, ação, flags, estoque de barra e `pos_x`) para alimentar os tickets 02 e 03._

## Blocked by

None (can start immediately).

## Acceptance criteria

- [ ] One deterministic native-replay command reproduces the reported failure patterns on Guile, Dhalsim and Chun-Li in seconds, with all logs kept under `private/`.
- [ ] Each failure scenario is minimised to its smallest load-bearing input sequence and asserts the exact user-reported symptom (goes red on the current candidate, ready to turn green once fixed).
- [ ] Telemetry signatures (state, action, step/pose, flags, power stock, `pos_x`) are recorded in the resolution, clearly distinguishing defects in installed code from unimplemented future stages.
- [ ] Unit tests cover the harness's fault-detection logic on synthetic logs (catching zero displacement, wrong crouch action/pose, stock drain + lock, and post-hit/button soft-locks).
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Um único comando de replay nativo determinístico reproduz os padrões de falha em Guile, Dhalsim e Chun-Li em segundos, mantendo todos os logs em `private/`._
- _[ ] Cada cenário é minimizado à menor sequência de comandos necessária e verifica exatamente o sintoma relatado (fica vermelho no candidato atual e pronto para ficar verde após a correção)._
- _[ ] As assinaturas da sonda (estado, ação, passo/pose, flags, estoque de barra, `pos_x`) ficam registradas na resolução, separando defeitos do que já está implantado de etapas futuras._
- _[ ] Testes unitários cobrem a lógica de detecção do harness em logs sintéticos._
- _[ ] Nenhum dado dos jogos ou ativo derivado é versionado fora de `private/`._
