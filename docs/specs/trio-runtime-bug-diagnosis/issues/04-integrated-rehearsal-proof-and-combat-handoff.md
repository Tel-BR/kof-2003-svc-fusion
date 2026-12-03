---
title: "Integrated Rehearsal verification and pattern handoff to Basic Combat stage"
triage: ready-for-agent
status: closed
assignee: claude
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

- [x] Integrated Route F candidate rebuilds deterministically (matching SHA-256 across repeated builds, stock audio ROMs and `$016CC2` sound table untouched).
- [x] Ticket 01 fault harness and all prior stage regressions (selection, HUD, intro, Route F, Standing Idle, switches) pass on the rebuilt candidate.
- [x] `Jogar-Ensaio.cmd` is repointed to the hardened candidate (when no other active ticket holds `rehearsal`), confirmed to start via `-Smoke`, and tested manually by the owner confirming zero soft-locks and clean crouch animation across all three fighters.
- [x] Systemic error patterns and the *pre-stage guard vs. measured combat* contract are documented for the upcoming Basic Combat stage without leaving debug instrumentation behind (Phase 6 of `/diagnosing-bugs`).

_PT-BR:_

- _[x] O candidato integrado com Rota F é remontado de forma determinística (hashes SHA-256 idênticos em duas montagens, ROMs de som originais e tabela `$016CC2` intactas)._
- _[x] O harness do ticket 01 e todas as regressões anteriores (seleção, HUD, intro, Rota F, Postura Parada, trocas) passam no candidato recompilado._
- _[x] O `Jogar-Ensaio.cmd` é reapontado para o candidato blindado (sem conflito em `rehearsal`), validado com `-Smoke` e conferido jogando pelo dono (zero travamentos e agachar neutro nos três lutadores)._
- _[x] Os padrões sistêmicos e o contrato entre guarda provisória e mecânica medida ficam documentados para a futura etapa de Combate Básico, sem restos de instrumentação de debug (Fase 6 do `/diagnosing-bugs`)._

## Resolution

**Candidate.** `private/work/trio-runtime-faults/cand-hardened/` was rebuilt from commit `12bb35f` (tickets 02 and 03 integrated) with `prepare_trio_route_f.py` from the approved Selection, then again as `cand-hardened-repeat`, plus the unvoiced control `cand-hardened/control`. All 20 ROM files hash identically across both builds and are byte-identical to the owner-approved `cand-safety-guards`, so the code reviewed and played in ticket 03 is exactly what ships. `271-pd.bin` SHA-256 `7c2b94922a03a4a50c1c28545d90afa013360f45acbb97a4884c9ac985ee6cf0`, `route-f.bin` `9076871beac3547a4274ead1db884e119908ec5eddd86dc765ab37f8d3f5ef6d`; `271-v1c.v1`, `271-v2c.v2`, `271-m1c.m1` match their stock hashes and the `$016CC2` table matches stock (`5c2278f9386921b640aa4e49363e5ff31b82dca5d957217d4a72bacc642913f9`). A fresh native player (probe + YM trace) was compiled for it; its generated C is identical to `cand-safety-guards`'.

**Verification on `cand-hardened`:**

- `python -m match.trio_fault_replay` (ticket 01 harness): 33/33, 30 `PASS` and 3 `OBS` (`up`: no jump yet, control retained), 0 `FAIL`, across Guile, Dhalsim and Chun-Li. Every case that was red on `cand-idle-integrated` is green.
- `match.idle_native_replay` 6/6; `match.idle_proof` 16/16 (21-tick return, 0 turn ticks); `match.intro_proof --order-frame 4280` 3/3, with the three PNGs inspected (Order Select leaders, HUD plates, round entrances; `round-intro-poses.png` byte-identical to `cand-safety-guards`'); `test_route_f_trio_runtime.py` 3/3 against the fresh `--unvoiced` control.
- `python -m pytest tools/kof2003 tools/roadmap`: 684 passed, 29 skipped, 0 failed.
- `Jogar-Ensaio.cmd` now opens `cand-hardened` (`--agora` showed no other `rehearsal` holder); `Jogar-Ensaio.cmd -Smoke` exits 0 and the log reports 100% native execution with 0 uncovered entry points.

**Handoff.** [basic-combat-handoff.md](../basic-combat-handoff.md) records the owner's KO/DOWN priority, seven systemic patterns (placeholder animation index, catch-all handler trap, inherited Template Fighter data, half-wired state, scanner side effects, hit flags surviving `COMMIT_STATE(0)`, over-recovery of lifecycle states), the guard-versus-measured contract and how each Basic Combat ticket must move a harness scenario from its guard expectation to its measured one.

**Phase 6 cleanup.** No debug instrumentation was left in tracked code: the native probe and YM trace are build options (`KOF2003_NATIVE_PROBE`, `KOF2003_YM_TRACE`) that stay inert without their environment variables. The only code change is a corrected address range in the `stage_guard.py` docstring (`$0BA29F`, matching `AREA_END`).

**Owner approval (2026-12-02).** `cand-hardened` is byte-identical to `cand-safety-guards` (all 20 ROM files and the generated C), which the owner played and approved in ticket 03: no walk in place, neutral crouch on all three fighters, buttons and Quick Shift no longer lock the fighter. On that evidence the owner approved closing this ticket without a second playtest. The KO/DOWN stall remains and is deferred to the start of Basic Combat by the owner's direction ([handoff](../basic-combat-handoff.md), section 1).

### Resolução em português

**Candidato.** `private/work/trio-runtime-faults/cand-hardened/` foi remontado do commit `12bb35f` (tickets 02 e 03 integrados) com `prepare_trio_route_f.py` a partir da Seleção aprovada, depois de novo como `cand-hardened-repeat`, mais o controle sem voz `cand-hardened/control`. Os 20 arquivos têm hashes idênticos nas duas montagens e são idênticos byte a byte ao `cand-safety-guards` aprovado pelo dono, ou seja, é exatamente o código jogado no ticket 03. ROMs de som e tabela `$016CC2` originais. Um player nativo novo (sonda + YM trace) foi compilado, com C gerado idêntico ao do `cand-safety-guards`.

**Verificação no `cand-hardened`:** harness do ticket 01 33/33 (30 `PASS`, 3 `OBS` no pulo futuro com controle mantido, 0 `FAIL`) nos três lutadores; `idle_native_replay` 6/6; `idle_proof` 16/16; `intro_proof` 3/3 com os três PNGs conferidos; `test_route_f_trio_runtime.py` 3/3 contra controle `--unvoiced` novo; suíte `pytest` 684 passed, 29 skipped, 0 falhas. O `Jogar-Ensaio.cmd` abre o `cand-hardened` e o `-Smoke` sai com código 0 (execução 100% nativa).

**Passagem de bastão.** O [basic-combat-handoff.md](../basic-combat-handoff.md) registra a prioridade do KO/DOWN definida pelo dono, os sete padrões sistêmicos, o contrato entre guarda provisória e mecânica medida e como cada ticket do Combate Básico troca a expectativa de guarda de um cenário do harness pela expectativa medida.

**Fase 6.** Nenhuma instrumentação de debug ficou no código rastreado; sonda e YM trace são opções de build inertes sem as variáveis de ambiente. A única mudança de código corrige o intervalo de endereços no docstring do `stage_guard.py`.

**Aprovação do dono (02/12/2026).** O `cand-hardened` é idêntico byte a byte ao `cand-safety-guards` (os 20 arquivos de ROM e o C gerado), que o dono jogou e aprovou no ticket 03: sem andar no lugar, agachar neutro nos três lutadores, botões e Quick Shift sem travar. Com essa evidência, o dono aprovou fechar este ticket sem novo teste manual. O travamento no KO/DOWN continua e fica para o começo do Combate Básico, por decisão do dono ([passagem de bastão](../basic-combat-handoff.md), seção 1).
