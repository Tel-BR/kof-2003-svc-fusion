---
title: "Standing and crouching defense, guarding KO and stage approval"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 10 Standing and crouching defense, guarding KO and stage approval

[Parent specification](../spec.md) · Delivery 5 of 5 and final stage approval

## What to build

Guile, Dhalsim and Chun-Li block standing and crouching. They enter guard, hold it through blocked attacks with the measured blockstun and pushback, and release it correctly. When life runs out while guarding, the KO follows the contract measured in ticket 09. The guard rows `$029`–`$02E` are still `UNVERIFIED`. Their SVC family is recorded in `SVC_ENGINE_GUARD_SITES`, with start, hold and end, and a second set when the opponent's `+$EE` is above 1 (handoff pattern P1). The stimuli are the verified normals.

As the last implementation ticket, it re-verifies the whole stage on one integrated candidate and collects the owner's final stage approval.

_PT-BR: Guile, Dhalsim e Chun-Li defendem em pé e agachados: entram na guarda, mantêm durante os golpes bloqueados com o atordoamento e o empurrão medidos e saem dela corretamente. Quando a vida acaba durante a defesa, o KO segue o contrato medido no ticket 09. As linhas de defesa `$029`–`$02E` seguem `UNVERIFIED`; a família do SVC está em `SVC_ENGINE_GUARD_SITES` (início, manutenção e fim, com um segundo conjunto quando o `+$EE` do adversário passa de 1; padrão P1). Os estímulos são os normais verificados. Como último ticket de implementação, ele reverifica a etapa inteira num candidato integrado e colhe o aceite final do dono._

## Blocked by

- [08 Knockdown, wake-up and dizzy](08-knockdown-wake-up-and-dizzy.md)
- [09 Measure KO while guarding in KOF 2003 and SVC](09-measure-ko-while-guarding-in-kof-2003-and-svc.md)

## Acceptance criteria

- [ ] Red first: new native replay scenarios cover standing and crouching guard against verified high and low normals, a blocked lethal hit with a teammate available, and one on the last fighter, for each fighter on both sides.
- [ ] Guard rows `$029`–`$02E` are promoted to `VERIFIED` with the SVC address that requests them. Guard entry, hold, blockstun, pushback and release are measured, and eligibility follows KOF 2003 rules.
- [ ] The guarding KO matches ticket 09's contract and then reaches the same team flow as tickets 01 and 02.
- [ ] The block sound plays through Route F if the fighter has its own. Otherwise the stock sound plays, and the ticket records which.
- [ ] Integrated re-verification: on the final candidate, every scenario of tickets 01–10 and the handoff's regression battery pass. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: in Rehearsal, guard entry, hold and release against verified attacks, and a KO while guarding.
- [ ] Owner's final approval of the Basic Combat stage on the integrated candidate is recorded.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Teste vermelho primeiro: novos cenários para guarda em pé e agachada contra normais altos e baixos verificados, golpe fatal bloqueado com parceiro e no último lutador, para cada lutador nos dois lados._
- _[ ] Linhas `$029`–`$02E` promovidas a `VERIFIED` com o endereço do SVC. Entrada, manutenção, atordoamento, empurrão e saída medidos; o que pode ser bloqueado segue as regras do KOF 2003._
- _[ ] O KO na defesa segue o contrato do ticket 09 e chega à mesma progressão de equipe dos tickets 01 e 02._
- _[ ] O som de bloqueio toca pela Rota F se o lutador tiver um próprio; senão toca o original, e o ticket registra qual._
- _[ ] Reverificação integrada: no candidato final passam todos os cenários dos tickets 01–10 e a bateria do handoff, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: no Ensaio, entrada, manutenção e saída da guarda com golpes verificados e um KO durante a defesa._
- _[ ] Aceite final do dono da etapa de Combate Básico no candidato integrado registrado._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-06 — Ticket 09 closed: guarding KO contract

[Ticket 09's Resolution](09-measure-ko-while-guarding-in-kof-2003-and-svc.md#resolution) holds the contract, measured on MAME 0.289 and 0.242. None of this ticket's criteria is met yet. Points for the design:

- In stock KOF 2003 a lethal blocked hit goes to **`$0DD`** on H+1, not `$0DA`/`$0DC`. The engine picks it because it wrote `+$D2` = `$1C` (standing) or `$1D` (crouching) when it resolved the block. So the guard rows `$029`–`$02E` must let the engine resolve blocks (stock handlers `$026644`/`$026732`/`$026956`).
- `$0DD` raises the team-change request on its first frame, and the incoming `$03F` starts at H+2.
- `tools/kof2003/import_slot/kof_compiler.py` maps `$0DD` ("KO Lie-Down Alt", action `$234`) to SVC `$148`. The measured SVC equivalent is the guarding KO collapse **`$111`**: 10 poses for Guile and Chun-Li, 9 for Dhalsim. The step timing is open (see the Resolution, item 3).
- Thresholds: guard state at H, `$0DD` at H+1, `$03F` at H+2, `$000` at H+22, input at H+23. Last fighter: parked at `$040040`, live flag 0 at H+2.
- Re-run: `python private\research-wt\09-guard-ko\run_mame289.py`, then `check.py`.

_PT-BR: O contrato do KO na defesa está na resolução do ticket 09. No KOF 2003 o golpe fatal bloqueado vai para `$0DD` em H+1, porque o motor grava `+$D2` = `$1C`/`$1D` ao resolver o bloqueio, e o parceiro entra em `$03F` em H+2. O `kof_compiler.py` mapeia hoje o `$0DD` para a `$148` do SVC, mas o equivalente medido é a `$111` (10 poses para Guile e Chun-Li, 9 para Dhalsim). Nenhum critério deste ticket foi cumprido ainda._

### 2026-12-06 — Hit-reaction baseline from ticket 07

Start from `private/work/basic-combat-hits/cand-hits` (`271-pd.bin` SHA-256 `a1e603014d60cb89...`, `route-f.bin` SHA-256 `4c0263f9e327239a...`). The defence bytes of the 24 attack rows now carry the uniform KOF 2003 standard (`SMALL_TABLES[0]` = `$11 $27 $01 $23`, `SMALL_TABLES[1]` = `$0C $01 $10 $05`), and hit reactions use KOF 2003's hitstun (11f light and air-normal, 19f heavy, 23f super-heavy, 33f stagger). The guard rows `$029`–`$02E` and the guarded-hit paths are untouched. `hit_reactions.py` holds the reaction layout; `HIT_REACTION_SPECS` and `test_route_f_hits_runtime.py` give the reaction regression to keep green when guard states are added. The final stage re-verification should include the ten-swing KO and team-wipe scripts (`build_ko_input_script`, `build_team_wipe_input_script`).

_PT-BR: Parta de `private/work/basic-combat-hits/cand-hits` (`271-pd.bin` `a1e603014d60cb89...`, `route-f.bin` `4c0263f9e327239a...`). Os bytes de defesa das 24 linhas de ataque levam o padrão uniforme do KOF 2003 (`SMALL_TABLES[0]` = `$11 $27 $01 $23`, `SMALL_TABLES[1]` = `$0C $01 $10 $05`), e as reações usam o atordoamento do KOF 2003 (11q leve e aéreo normal, 19q forte, 23q super forte, 33q cambaleio). As linhas de guarda `$029`–`$02E` e os caminhos de golpe bloqueado não foram tocados. `hit_reactions.py` guarda o layout das reações; `HIT_REACTION_SPECS` e `test_route_f_hits_runtime.py` são a regressão das reações a manter verde ao incluir os estados de guarda. A reverificação final da etapa deve incluir os scripts de KO de dez golpes e de eliminação de equipe (`build_ko_input_script`, `build_team_wipe_input_script`)._

### 2026-12-07 — Knockdown, wake-up, safe-fall and dizzy baseline from ticket 08

Start from `private/work/basic-combat-kd/cand-kd` (`271-pd.bin` SHA-256 `c241e8f558d8d394...`, `route-f.bin` SHA-256 `83a6c430b32d8d71...`, 20/20 ROM hashes identical across two builds, `trio_fault_replay` `750/750 PASS`). All 32 knockdown states (`$0FA`–`$117`, `$120`–`$121`), wake-up (`$0D6`/`$0D7`), Safe Fall (`$0D5`, SVC `$045` + Route F `sample_id 23/24` for Dhalsim/Chun-Li) and dizzy (`$0D8`/`$0D9`, SVC `$047` + stock `$C08B`) are installed and verified; guard states `$029`–`$02E` and guarding KO `$0DD` (`$234` → SVC `$111`) remain untouched for this ticket. Keep `KNOCKDOWN_SPECS`, `dizzy`/`dizzy-p2`, `ko-sweep-p1`/`ko-sweep-p2` and `test_route_f_hits_runtime.py` (`6/6`) green alongside the new guard scenarios during final stage re-verification.

_PT-BR: Parta de `private/work/basic-combat-kd/cand-kd` (`271-pd.bin` `c241e8f558d8d394...`, `route-f.bin` `83a6c430b32d8d71...`, 20/20 hashes iguais, `trio_fault_replay` `750/750 PASS`). Todos os 32 estados de queda (`$0FA`–`$117`, `$120`–`$121`), levantar (`$0D6`/`$0D7`), Safe Fall (`$0D5`, SVC `$045` + Rota F `sample_id 23/24` para Dhalsim/Chun-Li) e tontura (`$0D8`/`$0D9`, SVC `$047` + `$C08B` original) estão instalados e verificados; os estados de guarda `$029`–`$02E` e o KO defendendo `$0DD` (`$234` → SVC `$111`) permanecem intocados para este ticket. Mantenha `KNOCKDOWN_SPECS`, `dizzy`/`dizzy-p2`, `ko-sweep-p1`/`ko-sweep-p2` e `test_route_f_hits_runtime.py` (`6/6`) verdes junto aos novos cenários de guarda na reverificação final._
