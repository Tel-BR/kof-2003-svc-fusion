---
title: "Fix systemic crouch animation mapping and audit SVC universal animation indices"
triage: ready-for-agent
status: closed
assignee: claude
touches: [import-tools]
---

# 02 Fix systemic crouch animation mapping and audit SVC universal animation indices

[Parent specification](../spec.md)

## What to build

Using the red-capable harness from ticket 01 and Phases 3–6 of `/diagnosing-bugs`, diagnose and fix the shared animation-index mapping error in the universal compiler (`kof_compiler.py`) that causes all three Imported Characters (Guile, Dhalsim, Chun-Li) to display crouch-guard artwork when holding down (`$004` Stand to Crouch, `$005` Crouch Idle, `$006` Crouch to Stand).

Form ranked falsifiable hypotheses first, verify the genuine SVC Chaos animation indices for neutral crouch entry, idle, exit and crouch turn across all three donor tables (checking whether the index is uniform across SVC fighters or needs a Fighter Declaration field), and audit the rest of the universal state matrix in `kof_compiler.py` so verified mappings and unverified placeholder indices are clearly separated. Add regression tests proving that the shared mapping compiles genuine neutral crouch animations for the whole trio without per-fighter hacks, and confirm the crouch check in the ticket 01 harness turns green.

_PT-BR: Usando o harness do ticket 01 e as Fases 3–6 do `/diagnosing-bugs`, diagnosticar e corrigir o erro compartilhado de mapeamento de índices de animação no compilador universal (`kof_compiler.py`) que faz os três Personagens Importados (Guile, Dhalsim, Chun-Li) exibirem defesa agachada ao segurar para baixo (`$004`, `$005`, `$006`)._

_Listar hipóteses falseáveis ranqueadas, confirmar nos dumps do SVC do dono os índices reais de agachar neutro (entrada, parado, saída e virada agachada) nos três lutadores (verificando se o índice é uniforme no SVC ou se pede campo na Declaração do Lutador) e auditar os demais índices da matriz universal em `kof_compiler.py`, separando claramente o que já foi verificado do que ainda é placeholder não verificado. Adicionar testes de regressão sem gambiarras por lutador e confirmar que a checagem de agachar no harness do ticket 01 fica verde._

## Blocked by

- [01 Reproducible native fault harness for the 5 trio failure patterns](01-reproducible-native-fault-harness.md)

## Acceptance criteria

- [x] Ranked falsifiable hypotheses and the confirmed root cause are recorded in the resolution (Phases 3–4 of `/diagnosing-bugs`).
- [x] Holding down on Guile, Dhalsim and Chun-Li plays genuine neutral crouch (stand-to-crouch, crouch idle, crouch-to-stand) verified against the donor SVC tables, never crouch-guard.
- [x] The universal SVC animation index table in the compiler clearly distinguishes verified indices from unverified future-stage entries so future fighters cannot silently inherit wrong animations.
- [x] Automated regression tests fail on the old crouch-guard indices and pass for all three fighters (plus the ticket 01 crouch harness check turns green).
- [x] Existing selection, HUD, intro, Route F, Standing Idle and switch-return tests remain green; no game data leaves `private/`.

_PT-BR:_

- _[x] Hipóteses ranqueadas e causa raiz confirmada ficam registradas na resolução (Fases 3–4 do `/diagnosing-bugs`)._
- _[x] Segurar para baixo em Guile, Dhalsim e Chun-Li exibe o agachar neutro autêntico conferido nas tabelas do SVC, nunca defesa agachada._
- _[x] A tabela universal de índices SVC no compilador separa claramente índices verificados de entradas futuras ainda não verificadas, evitando herança silenciosa de animações erradas em novos lutadores._
- _[x] Testes automatizados de regressão falham nos índices antigos e passam no trio inteiro (junto com a checagem de agachar do harness do ticket 01)._
- _[x] Todas as regressões existentes permanecem verdes e nenhum dado dos jogos sai de `private/`._

## Resolution

**Root cause.** The universal state matrix in `kof_compiler.py` mapped Stand to Crouch, Crouch Idle and Crouch to Stand (`$004`/`$005`/`$006`) to SVC animations `$20`/`$21`/`$22`, which are the start, hold and end of SVC's crouching guard. It also used `$23` for the crouching turn and `$1A` for the standing turn. `$23` is the other crouching guard start, and `$1A` starts the standing guard. The poses ticket 01 recorded are exactly those animations' poses for all three donors. Neutral crouch is `$15` (entry), `$17` (idle) and `$16` (exit), the crouching turn is `$19` and the standing turn is `$18`.

**Hypotheses (Phase 3), ranked, with their predictions:**

1. *The matrix points at the crouching guard family.* If so, the observed poses match donor `$20/$21/$22` one for one and switching to `$15/$17/$16` turns the harness green. **Confirmed.** Guile `$02E→$02F→$02E`, Dhalsim `$05E→$060→$061` and Chun-Li `$053→$054→$054` are `$20/$21/$22`. After the fix the harness passes.
2. *Right indices, but `round_tables` pairs actions with the wrong animation.* If so, the observed poses would belong to `$15–$17` in another order. **Falsified:** no observed pose belongs to `$15–$17`.
3. *The index differs per SVC fighter, so it needs a Fighter Declaration field.* If so, SVC would choose crouch animations by fighter ID. **Falsified:** SVC's shared fighter code requests the same number for every fighter. It writes the number to `+$72` before calling `$007146`, at `$02948A` (`$15`), `$028E1C` (`$17`), `$02962A` (`$16`), `$02955E` (`$19`, after the facing check `$017FC4` in the crouching loop) and `$028CB6` (`$18`, after the same check in Standing Idle). The only fighter-specific branch nearby changes a separate word at `+$208`, not the animation.
4. *KOF's native crouch handlers switch to guard (proximity).* **Falsified by ticket 01:** the actions were the neutral `$033/$035/$034`. Only their step scripts were wrong.
5. *Stale candidate.* **Falsified:** a rebuild from the current tree differs from `cand-idle-integrated` only in the three fighters' step-script blocks of `271-pd.bin`.

**Audit.** Every matrix row now carries a `MappingStatus`. `VERIFIED` rows are Standing Idle and its turn, walk forward and back (animation only, speed still unmeasured) and the three crouch states with their turn. `OWNER_APPROVED` rows are the tag choreography (`$038`, `$039`, `$0C1`, `$0C2`), which is not an SVC equivalent. All other rows are `UNVERIFIED` placeholders. `SVC_ENGINE_ANIMATION_SITES` and `SVC_ENGINE_GUARD_SITES` give the SVC program address behind each verified number. The guard family is `$1A–$1C`/`$1D–$1F` standing and `$20–$22`/`$23–$25` crouching, each start, hold and end picking the second set when the opponent's `+$EE` exceeds 1. It is recorded for Basic Combat. Guard rows `$029–$02E` stay unverified and still need remapping there. `round_fighter.round_tables` refuses to install any unverified state, so a future fighter cannot reach a candidate on a placeholder index. The standing turn moved from `$1A` to `$18` for the same reason. This changes the approved Standing Idle stage only in the turn action, which no current replay triggers.

**Regression tests.** `tools/kof2003/import_slot/tests/test_svc_posture_indices.py` (10 tests, 3 of them one per trio fighter) failed on the old indices and pass now. They pin the neutral indices, forbid guard animations in installed states, check each verified index against its SVC program address, and compile Guile, Dhalsim and Chun-Li to compare every posture action with the donor animation. The tests that need the private SVC program skip without it. `test_round_fighter.py`'s synthetic fighter now uses `$15–$19`.

**Native proof** on the new candidate `private/work/trio-runtime-faults/cand-crouch-fix/` (only `271-pd.bin` changes, and only in data; two builds hash identically):

- `python -m match.trio_fault_replay ../../private/work/trio-runtime-faults/cand-crouch-fix ../../private/work/trio-runtime-faults --scenario crouch` → PASS for all three (FAIL on `cand-idle-integrated`). Guile poses `$012,$011 → $025 → $011,$012`, Dhalsim `$028,$029,$043,$044 → $048 → $045–$047`, Chun-Li `$03E–$040 → $044 → $041–$043`, then Standing Idle at tick 4735. The full harness changes only crouch. The other 30 cases fail as before (ticket 03).
- `match.idle_native_replay` 6/6, `match.idle_proof` 16/16 (21-tick return, 0 turn ticks), `match.intro_proof --order-frame 4280` 3/3, `test_route_f_trio_runtime.py` 3/3 (against a fresh `--unvoiced` control).
- Full suite: `python -m pytest tools` green.
- `Jogar-Ensaio.cmd` now opens `cand-crouch-fix` (smoke exit 0). To test, pick the trio and hold down: each fighter should crouch neutrally, not guard, and return to Standing Idle on release.
- **Owner approval:** on 2026-12-02 the owner played `cand-crouch-fix` through `Jogar-Ensaio.cmd` and confirmed the trio's neutral crouch.

### Resolução em português

**Causa raiz.** A matriz universal do `kof_compiler.py` levava Ficar Agachado, Agachado Parado e Levantar (`$004`/`$005`/`$006`) às animações `$20`/`$21`/`$22` do SVC, que são início, sustentação e fim da defesa agachada. A virada agachada usava `$23`, o outro início de defesa agachada. A virada em pé usava `$1A`, o início da defesa em pé. Os poses do ticket 01 são exatamente os dessas animações nos três doadores. O agachar neutro é `$15` (entrada), `$17` (parado) e `$16` (saída). A virada agachada é `$19` e a virada em pé é `$18`.

**Hipóteses (Fase 3):** (1) matriz apontando para a família de guarda agachada: **confirmada** pelos poses e pelo harness verde após a correção; (2) desalinhamento ação↔animação no `round_tables`: **falseada**, nenhum pose observado pertence a `$15–$17`; (3) índice diferente por lutador: **falseada**, pois o código compartilhado do SVC pede o mesmo número para todos (`$02948A`, `$028E1C`, `$02962A`, `$02955E`, `$028CB6`), então não é preciso um campo na Declaração do Lutador; (4) handler nativo trocando para guarda: **falseada** no ticket 01, porque as ações eram as neutras; (5) candidato desatualizado: **falseada**, porque a recompilação só muda os blocos de step script dos três lutadores.

**Auditoria.** Cada linha da matriz tem um `MappingStatus`. Ficam `VERIFIED` a Postura Parada e sua virada, a caminhada (só a animação, sem velocidade medida) e os três estados de agachar com sua virada. A coreografia de troca aprovada pelo dono (`$038`, `$039`, `$0C1`, `$0C2`) fica `OWNER_APPROVED`, porque não é equivalente do SVC. Todo o resto fica `UNVERIFIED`. Os endereços no programa do SVC estão em `SVC_ENGINE_ANIMATION_SITES` e `SVC_ENGINE_GUARD_SITES`. A família de guarda fica registrada para o Combate Básico, e as linhas `$029–$02E` continuam não verificadas. O `round_tables` recusa estados não verificados, então um novo lutador não chega a um candidato com índice provisório. A virada em pé mudou de `$1A` para `$18` pela mesma causa. Isso altera a etapa aprovada da Postura Parada só na ação de virada, que nenhum replay atual aciona.

**Testes e prova nativa.** Os 10 testes de `test_svc_posture_indices.py` falhavam nos índices antigos e passam agora. No candidato `cand-crouch-fix`, o harness de agachar ficou verde nos três e só esse cenário mudou. Postura Parada 6/6, trocas 16/16, intro 3/3, Rota F 3/3 e suíte completa ficaram verdes. O `Jogar-Ensaio.cmd` abre o `cand-crouch-fix`. Escolha o trio e segure baixo: cada lutador deve agachar neutro, sem defesa, e voltar à Postura Parada ao soltar.

**Aprovação do dono:** em 02/12/2026 o dono jogou o `cand-crouch-fix` pelo `Jogar-Ensaio.cmd` e confirmou o agachar neutro do trio.
