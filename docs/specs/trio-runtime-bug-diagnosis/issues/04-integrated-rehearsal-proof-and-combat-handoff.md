---
title: "Integrated Rehearsal verification and pattern handoff to Basic Combat stage"
triage: ready-for-agent
status: open
touches: [rehearsal, import-tools]
---

# 04 Integrated Rehearsal verification and pattern handoff to Basic Combat stage

[Parent specification](../spec.md)

## What to build

Rebuild the deterministic integrated Route F Rehearsal candidate incorporating the verified crouch-mapping fix from ticket 02 and the isolated pre-stage safety guards from ticket 03. Run the entire automated verification stack on the rebuilt candidate:

- The full ticket 01 native fault harness across Guile, Dhalsim and Chun-Li (every previously red failure pattern now green).
- All Standing Idle parity checks (`idle_native_replay`), unilateral and simultaneous switch-return proofs (`idle_proof`), selection/Order Select/HUD/intro regressions (`intro_proof`), and Route F audio + stock YM2610 regressions (`test_route_f_trio_runtime`).
- Full tracked pytest suite (`python -m pytest tools/kof2003 tools/roadmap`).

Repoint `Jogar-Ensaio.cmd` to the verified hardened candidate (respecting `docs/agents/parallel-work.md`), confirm `-Smoke` launches cleanly, and document the systemic bug patterns and the clean *guard vs. measured implementation* boundary so they feed directly into the future unified **Basic Combat** stage (movement, defense, hit reactions, basic buttons, hitboxes/hurtboxes and Route F sounds — to be opened only after Standing Idle ticket 04 closes). Include the owner's 2026-12-02 playtest finding from ticket 03 in the handoff: when HP reaches zero (`DOWN` / KO), `FALLBACK_HANDLER` returns the KO'd fighter to `$000` instead of completing a KO lie-down and leaving the match / summoning the next teammate (`$03F`), so the KO animations and KO exit lifecycle ticket must be prioritised early in Basic Combat.

_PT-BR: Recompilar de forma determinística o candidato integrado com Rota F reunindo a correção do mapeamento de agachar (ticket 02) e as guardas isoladas de etapas não implantadas (ticket 03). Rodar toda a pilha de verificação automatizada nesse candidato:_

- _Harness completo de falhas do ticket 01 em Guile, Dhalsim e Chun-Li (todos os cenários antes vermelhos agora verdes)._
- _Paridade da Postura Parada (`idle_native_replay`), trocas unilaterais e simultâneas (`idle_proof`), seleção/Order Select/HUD/intro (`intro_proof`) e áudio Rota F + YM2610 original (`test_route_f_trio_runtime`)._
- _Suíte completa rastreada (`python -m pytest tools/kof2003 tools/roadmap`)._

_Reapontar o `Jogar-Ensaio.cmd` para o candidato blindado (respeitando `docs/agents/parallel-work.md`), confirmar a abertura com `-Smoke` e registrar os padrões de erro descobertos e a fronteira limpa entre guarda e mecânica medida para alimentar a futura etapa unificada de **Combate Básico** (movimentação, defesa, apanhar, botões básicos, caixas hitbox/hurtbox e sons na Rota F — a ser aberta só após fechar o ticket 04 da Postura Parada). Incluir no handoff o achado do teste manual do dono em 02/12/2026 no ticket 03: ao zerar a vida (`DOWN` / KO), `FALLBACK_HANDLER` retorna o lutador nocauteado para `$000` sem concluir a queda de KO nem encerrar a rodada/chamar o próximo parceiro (`$03F`), portanto o ticket de animações de KO e saída de nocaute deve ser antecipado no início do Combate Básico._

## Blocked by

- [02 Fix systemic crouch animation mapping and audit SVC universal animation indices](02-fix-crouch-mapping-and-audit-svc-indices.md)
- [03 Isolate unimplemented-stage safety guards from official physics and stop all soft-locks](03-isolate-unimplemented-stage-guards-and-stop-soft-locks.md)

## Acceptance criteria

- [ ] Integrated Route F candidate rebuilds deterministically (matching SHA-256 across repeated builds, stock audio ROMs and `$016CC2` sound table untouched).
- [ ] Ticket 01 fault harness and all prior stage regressions (selection, HUD, intro, Route F, Standing Idle, switches) pass on the rebuilt candidate.
- [ ] `Jogar-Ensaio.cmd` is repointed to the hardened candidate (when no other active ticket holds `rehearsal`), confirmed to start via `-Smoke`, and tested manually by the owner confirming zero soft-locks and clean crouch animation across all three fighters.
- [ ] Systemic error patterns and the *pre-stage guard vs. measured combat* contract are documented for the upcoming Basic Combat stage without leaving debug instrumentation behind (Phase 6 of `/diagnosing-bugs`).

_PT-BR:_

- _[ ] O candidato integrado com Rota F é remontado de forma determinística (hashes SHA-256 idênticos em duas montagens, ROMs de som originais e tabela `$016CC2` intactas)._
- _[ ] O harness do ticket 01 e todas as regressões anteriores (seleção, HUD, intro, Rota F, Postura Parada, trocas) passam no candidato recompilado._
- _[ ] O `Jogar-Ensaio.cmd` é reapontado para o candidato blindado (sem conflito em `rehearsal`), validado com `-Smoke` e conferido jogando pelo dono (zero travamentos e agachar neutro nos três lutadores)._
- _[ ] Os padrões sistêmicos e o contrato entre guarda provisória e mecânica medida ficam documentados para a futura etapa de Combate Básico, sem restos de instrumentação de debug (Fase 6 do `/diagnosing-bugs`)._
