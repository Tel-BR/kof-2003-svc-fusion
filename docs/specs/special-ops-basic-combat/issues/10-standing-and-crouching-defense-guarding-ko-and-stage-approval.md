---
title: "Standing and crouching defense, guarding KO and stage approval"
triage: ready-for-agent
status: closed
assignee: codex
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 10 Standing and crouching defense, guarding KO and stage approval

[Parent specification](../spec.md) · Delivery 5 of 5 and final stage approval

## What to build

Guile, Dhalsim and Chun-Li block standing and crouching. They enter guard, hold it through blocked attacks with the measured blockstun and pushback, and release it correctly. When life runs out while guarding, the KO follows the contract measured in ticket 09. The guard rows `$029`–`$02E` are still `UNVERIFIED`. Their SVC family is recorded in `SVC_ENGINE_GUARD_SITES`, with start, hold and end, and a second set when the opponent's `+$EE` is above 1 (handoff pattern P1). The stimuli are the verified normals.

This ticket re-verifies the completed combat deliveries on one integrated candidate. The owner's approval here covers guard and guarding KO. The owner moved the remaining round-end delivery in ticket 02 after this one.

_PT-BR: Guile, Dhalsim e Chun-Li defendem em pé e agachados. Entram na guarda, mantêm durante os golpes bloqueados com o atordoamento e o empurrão medidos e saem dela corretamente. Quando a vida acaba durante a defesa, o KO segue o contrato medido no ticket 09. A família SVC das linhas `$029`–`$02E` está em `SVC_ENGINE_GUARD_SITES`, com início, manutenção, saída e um segundo conjunto quando o `+$EE` do adversário passa de 1. O ticket reverifica as entregas de combate já concluídas num candidato integrado e colhe o aceite da guarda e do KO defendendo. Por decisão do dono, a entrega de fim de round do ticket 02 vem depois desta._

## Blocked by

- [08 Knockdown, wake-up and dizzy](08-knockdown-wake-up-and-dizzy.md)
- [09 Measure KO while guarding in KOF 2003 and SVC](09-measure-ko-while-guarding-in-kof-2003-and-svc.md)

## Acceptance criteria

- [x] Red first: new native replay scenarios cover standing and crouching guard against verified high and low normals, a blocked lethal hit with a teammate available, and one on the last fighter, for each fighter on both sides.
- [x] Guard rows `$029`–`$02E` are promoted to `VERIFIED` with the SVC address that requests them. Guard entry, hold, blockstun, pushback and release are measured, and eligibility follows KOF 2003 rules.
- [x] The guarding KO matches ticket 09's contract and then reaches the same team flow as tickets 01 and 02.
- [x] The block sound plays through Route F if the fighter has its own. Otherwise the stock sound plays, and the ticket records which.
- [x] Integrated re-verification (accepted by the owner on 2026-12-10, see the closing note): on the final candidate, every scenario of tickets 01–10 and the handoff's regression battery pass. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [x] Owner proof: in Rehearsal, guard entry, hold and release against verified attacks, and a KO while guarding.
- [x] Owner approval of the guard delivery on the integrated candidate is recorded.
- [x] Stage counts (T/E/R/I) are recorded in the Resolution.
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Teste vermelho primeiro: novos cenários para guarda em pé e agachada contra normais altos e baixos verificados, golpe fatal bloqueado com parceiro e no último lutador, para cada lutador nos dois lados._
- _[x] Linhas `$029`–`$02E` promovidas a `VERIFIED` com o endereço do SVC. Entrada, manutenção, atordoamento, empurrão e saída medidos; o que pode ser bloqueado segue as regras do KOF 2003._
- _[x] O KO na defesa segue o contrato do ticket 09 e chega à mesma progressão de equipe dos tickets 01 e 02._
- _[x] O som de bloqueio toca pela Rota F se o lutador tiver um próprio; senão toca o original, e o ticket registra qual._
- _[x] Reverificação integrada (aceita pelo dono em 10/12/2026, ver a nota de encerramento): no candidato final passam todos os cenários dos tickets 01–10 e a bateria do handoff, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[x] Prova do dono: no Ensaio, entrada, manutenção e saída da guarda com golpes verificados e um KO durante a defesa._
- _[x] Aceite do dono da entrega de guarda no candidato integrado registrado._
- _[x] Contagens T/E/R/I na resolução._
- _[x] Nada dos jogos versionado fora de `private/`._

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

### 2026-12-09 — Owner authorizes starting from received-grab work

Build on tested `cand-grab10`. The remaining received-grab, Quick Shift and voice issues continue under [ticket 13](13-received-grabs-from-every-kof-throw.md). The build uses the committed received-grab work and excludes the uncommitted Quick Shift experiment.

_PT-BR: O dono autorizou começar pela base testada `cand-grab10`. As pendências de agarrões, Quick Shift e vozes seguem no ticket 13. A montagem usa o trabalho de agarrões versionado e deixa de fora o experimento de Quick Shift ainda sem commit._

## Resolution / Resolução

- **Guard.** The six state rows use the original start, active and release handlers. The 12 actions use the SVC sites declared in `SVC_ENGINE_GUARD_SITES`, with KOF 2003 guard collision kinds and stock action totals. With the same Guile inputs against stock Kyo and the trio, standing C produced 27 frames from block contact to release and 45.34 px of pushback. Crouching B produced 17 frames and 23.61 px. Both measurements release the input during blockstun. Crouching B hits standing guard and falling jump C hits crouching guard in the original and the imported trio. The tests check the stock block sample on ADPCM-A, pages `$218B`–`$2190`, since these guard animations carry no donor sound cues.
- **Guarding KO.** Iori's back quarter-circle + A at zero HP triggers `$0DD` at H+1 on either side, standing or crouching. A queued teammate enters at H+2 and takes input at H+23. A last fighter parks at `$040040` and the stock winner goes to `$0C3`. `$234` keeps the stock collapse timing with 10 SVC `$111` poses for Guile and Chun-Li. Dhalsim holds the ninth pose through the final stock step. The installed `$130` wire knockdown continues to use this same shared action and its stock next-state handler.
- **Candidate.** `private/work/basic-combat-kd/cand-guard`. Two builds match on 20 ROM hashes. Program SHA-256 `03c89a32ad61913574779bfc65a8499d25434e23529ec3f98c096e7ae86b9454`. Route F and stock sound hashes match the baseline. `Jogar-Ensaio.cmd -Smoke` starts this build. The private `-GuardaKO` replay demonstrates a replacement. Add `-Agachado -Ultimo` to demonstrate the last fighter while crouching.
- **Replay and counts.** The guard scenarios failed on `cand-grab10` before installation. `match.guard_replay` now passes 48 imported cases and 16 stock controls. Run with `tools/kof2003` on `PYTHONPATH`, the candidate and a private output directory. Evidence is under `private/work/basic-combat-guard/`. T = 3 new pytest cases and 48 new native replay cases. E ≥ 4 for timing and sound calibration, stronger KO assertions, the shared-action audit and preservation of the legacy compiler's action directory. R = 0, I = 0 for the guard contract.
- **Integrated checks.** The established `trio_fault_replay` battery passed all 792 cases on `cand-guard`, including the committed received-grab cases. Standing Idle passed 6/6 native cycle checks and 16/16 unilateral and simultaneous switch cases. The three intro and HUD proof images were checked. All 15 Route F intro, KO, hit and knockdown runtime tests passed. The 69 final targeted pytest cases passed, including the legacy whole-moveset compiler checks.
- **General suite.** Seven failures reproduced on the starting commit `4a98624`: one Added Space hard-link test, two Crop Adjuster tests and four legacy intro-audio tests. The broad acceptance box stays unchecked because the repository suite still has these failures and ticket 02 has its own pending runtime criteria. The guard delivery closed with the owner's approval of `cand-guard`.
- **Owner proof.** On 2026-12-09 the owner approved `cand-guard` in the chat after the Rehearsal and guarding KO demonstration were presented. The owner directed that the missing Guard Crush victim reaction be tracked with Goro Daimon's grab bug in [ticket 13](13-received-grabs-from-every-kof-throw.md). The later [ticket 02](02-last-fighter-ko-round-end-and-svc-win-pose.md) owns the imported winner pose and voice and the round-end review.

_PT-BR:_

- **Guarda.** Os seis estados usam os handlers originais de entrada, guarda e saída. As 12 ações usam as poses dos endereços em `SVC_ENGINE_GUARD_SITES`, as classes de colisão de guarda do KOF 2003 e a duração total das ações originais. Com os mesmos comandos do Guile contra Kyo e o trio, o C em pé deu 27 quadros entre o bloqueio e a saída da guarda e empurrou 45,34 px. O B agachado deu 17 quadros e empurrou 23,61 px. Em ambos os casos, o replay soltou a direção antes de acabar o atordoamento. O B agachado acerta contra a guarda em pé, e o C na descida do pulo acerta contra a guarda agachada, tanto no original quanto no trio. Os testes conferem o som original de bloqueio no ADPCM-A, páginas `$218B`–`$2190`, pois as animações de guarda do trio são silenciosas no SVC.
- **KO defendendo.** O quarto de círculo para trás + A do Iori contra a guarda com vida em zero chega a `$0DD` em H+1, nos dois lados e nas duas posturas. O parceiro entra em H+2 e obedece ao comando em H+23. O último lutador para em `$040040`, e o vencedor original entra em `$0C3`. A ação `$234` mantém o tempo original do colapso com as 10 poses SVC `$111` de Guile e Chun-Li. Dhalsim mantém a nona pose durante o último passo original. A queda de parede `$130` continua usando a mesma ação compartilhada e seu handler original de progressão.
- **Candidato.** `private/work/basic-combat-kd/cand-guard`. Duas montagens deram 20 hashes de ROM iguais. O hash do programa começa com `03c89a32`. A Rota F e o som original têm os mesmos hashes da base. `Jogar-Ensaio.cmd -Smoke` inicia esse candidato. O replay privado `-GuardaKO` mostra a entrada do parceiro. Acrescente `-Agachado -Ultimo` para ver o último lutador agachado.
- **Replay e contagens.** Os cenários de guarda falharam no `cand-grab10` antes da instalação. `match.guard_replay` passa em 48 casos do trio e 16 controles originais. Rode com `tools/kof2003` no `PYTHONPATH`, passando o candidato e um diretório privado de saída. As evidências estão em `private/work/basic-combat-guard/`. T = 3 casos novos de pytest e 48 de replay nativo. E ≥ 4 pela calibração de tempo e som, as verificações adicionais de KO, a auditoria da ação compartilhada e a preservação do diretório de ações do compilador legado. R = 0, I = 0 para o contrato de guarda.
- **Verificações integradas.** A bateria `trio_fault_replay` passou nos 792 casos no `cand-guard`, incluindo os casos de agarrões já versionados. A Postura Parada passou em 6/6 verificações de ciclos nativos e 16/16 casos de troca unilateral e simultânea. As três imagens de prova de intro e HUD foram conferidas. Os 15 testes nativos de Rota F para intro, KO, reações a golpes e quedas passaram. Os 69 casos direcionados finais do pytest passaram, incluindo o compilador legado de repertório completo.
- **Suíte geral.** Sete falhas foram reproduzidas no commit de partida `4a98624`: um teste de hard link do Espaço Acrescentado, dois do Editor de Recorte e quatro do áudio legado de intro. O critério geral de reverificação fica em aberto por essas falhas e pelas provas próprias do ticket 02. A entrega da guarda foi encerrada com o aceite do dono no `cand-guard`.
- **Prova do dono.** Em 09/12/2026, o dono aprovou o `cand-guard` no chat após a apresentação do Ensaio e da demonstração de KO defendendo. O dono pediu que a reação ausente ao Guard Crush sofrido entre no [ticket 13](13-received-grabs-from-every-kof-throw.md), junto do bug dos agarrões do Goro Daimon. O [ticket 02](02-last-fighter-ko-round-end-and-svc-win-pose.md) cobre a pose e a voz de vitória dos importados e a continuação da partida.

### 2026-12-10 — Closing note / Nota de encerramento

The owner declared tickets 10 and [02](02-last-fighter-ko-round-end-and-svc-win-pose.md) concluded after approving `cand-win` in Rehearsal. Ticket 02's resolution records what the integrated battery reached on that candidate before the owner stopped it (`trio_fault_replay` 464/792 PASS, `guard_replay` 48/48 and its stock controls, `idle_native_replay`). The repository suite fails the same 11 tests on `5913789` as on ticket 02's branch.

_PT-BR: O dono deu os tickets 10 e [02](02-last-fighter-ko-round-end-and-svc-win-pose.md) por concluídos depois de aprovar o `cand-win` no Ensaio. A resolução do ticket 02 registra até onde a bateria integrada chegou nesse candidato antes de o dono interrompê-la (`trio_fault_replay` 464/792 PASS, `guard_replay` 48/48 e os controles originais, `idle_native_replay`). A suíte do repositório falha nos mesmos 11 testes em `5913789` e na branch do ticket 02._
