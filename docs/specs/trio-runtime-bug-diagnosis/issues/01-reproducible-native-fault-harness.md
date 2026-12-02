---
title: "Reproducible native fault harness for the 5 trio failure patterns"
triage: ready-for-agent
status: closed
assignee: codex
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

- [x] One deterministic native-replay command reproduces the reported failure patterns on Guile, Dhalsim and Chun-Li in seconds, with all logs kept under `private/`.
- [x] Each failure scenario is minimised to its smallest load-bearing input sequence and asserts the exact user-reported symptom (goes red on the current candidate, ready to turn green once fixed).
- [x] Telemetry signatures (state, action, step/pose, flags, power stock, `pos_x`) are recorded in the resolution, clearly distinguishing defects in installed code from unimplemented future stages.
- [x] Unit tests cover the harness's fault-detection logic on synthetic logs (catching zero displacement, wrong crouch action/pose, stock drain + lock, and post-hit/button soft-locks).
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Um único comando de replay nativo determinístico reproduz os padrões de falha em Guile, Dhalsim e Chun-Li em segundos, mantendo todos os logs em `private/`._
- _[x] Cada cenário é minimizado à menor sequência de comandos necessária e verifica exatamente o sintoma relatado (fica vermelho no candidato atual e pronto para ficar verde após a correção)._
- _[x] As assinaturas da sonda (estado, ação, passo/pose, flags, estoque de barra, `pos_x`) ficam registradas na resolução, separando defeitos do que já está implantado de etapas futuras._
- _[x] Testes unitários cobrem a lógica de detecção do harness em logs sintéticos._
- _[x] Nenhum dado dos jogos ou ativo derivado é versionado fora de `private/`._

## Resolution

From `tools/kof2003`, run the [native fault replay](../../../../tools/kof2003/match/trio_fault_replay.py):

```powershell
python -m match.trio_fault_replay ../../private/work/special-ops-trio/cand-idle-integrated ../../private/work/trio-runtime-faults
```

The probe-enabled Route F player produced exit 1 in 43 seconds with 33 reproduced cases (11 inputs × 3 fighters). Two runs yielded identical frame probes in all 33 cases. Exit 0 means no reproduced defect and exit 2 means the replay or its preconditions failed. Each invocation gets a fresh `replay-*` directory with its input scripts, probe and player logs, and `summary.json` under the specified private output. Use `--scenario crouch` for ticket 02 or another scenario name for a focused run. `--svc-program` can point to a different private copy of the decrypted donor.

Every scenario starts from Standing Idle at frame 4719 and observes 120 frames after release. The existing selection replay supplies an imported P1 and the default P2 roster supplies an actual opponent hit. A one-frame-shorter walk never advances past its first pose. Down needs 11 frames to reach the erroneous held crouch and still exercise the release. Ten frames end before Crouch Idle. Removing any Quick Shift input removes the stock loss. The shortest tested approaches that land the stock opponent's one-frame C are 19, 20 and 18 frames respectively. One frame shorter misses in each case. The remaining triggers use one frame each. Quick Shift corresponds to the [Change Attack in SNK's system description](https://www.snk-corp.co.jp/official/kof2003/english/system/index.html).

Neutral down in live SVC MAME resolves to donor animations `$015/$017/$016` for entry, hold and release, verified against the donor record addresses for all three fighters. A separate down-back test against a real hit reaches the crouching guard family. The KOF candidate uses neutral engine states/actions with guard-family poses. The harness reads neutral pose IDs independently from the private SVC program. Jump flight is a future stage. The additional failure is that a one-frame up input changes the state to `$008` with zero altitude and leaves it there. In the longer replay, a subsequent down input was read but produced no crouch. A safe refusal that leaves the fighter in Standing Idle is an observation and can pass before jump flight is installed.

### Resolução em português

Na pasta `tools/kof2003`, rode o comando acima. O player nativo com Rota F reproduziu 33 casos (11 comandos × 3 lutadores), com saída 1 em 43 segundos. As sondas dos 33 casos foram idênticas em duas execuções. Saída 0 indica ausência dos defeitos medidos. Saída 2 indica falha no replay ou na preparação. Cada execução guarda os roteiros, as sondas, os logs do player e `summary.json` em um novo diretório `replay-*` dentro da saída em `private/`. Use `--scenario crouch` para repetir apenas o agachamento no ticket 02. `--svc-program` permite informar outra cópia privada do programa descriptografado do SVC.

Cada cenário parte da Postura Parada no quadro 4719 e observa 120 quadros após soltar o comando. A seleção existente coloca o importado no J1 e o elenco original no J2, que acerta um golpe real. Um quadro a menos ao andar mantém a pose inicial. Baixo precisa de 11 quadros para alcançar o agachamento sustentado errado e depois passar pela saída. Dez quadros terminam antes do agachamento sustentado. Retirar qualquer entrada do Quick Shift elimina o gasto. As aproximações de 19, 20 e 18 quadros, seguidas de um quadro de C, acertam Guile, Dhalsim e Chun-Li. Um quadro a menos de aproximação faz o golpe errar em cada caso. Os demais comandos usam um quadro cada.

No SVC em execução no MAME, o agachamento neutro usa as animações `$015/$017/$016` na entrada, sustentação e saída. Um teste separado com baixo-trás e um golpe real alcançou a família de guarda agachada. O candidato usa os estados e ações de agachamento neutro com poses da família de guarda. O teste lê a referência neutra diretamente do programa privado do SVC. O salto físico pertence a uma etapa futura. A falha adicional é que um quadro de cima deixa o lutador no estado `$008`, no chão. Em um replay mais longo, o motor reconheceu um comando posterior para baixo, mas o lutador seguiu sem agachar. Uma recusa segura que preserva a Postura Parada pode passar antes de o salto ser implantado.

### Native probe signatures / Assinaturas da sonda nativa

The entries show state/action, step/pose and selected flags at the transition. Pose IDs are ordered Guile, Dhalsim, Chun-Li. The baseline is `$000/$000`, stock 3, HP 112 and `pos_x` 304 px (exact 16.16 position). Values stay at baseline where the table gives no change. The table lists set bit indices for object flag offsets `+$0C/+$0E/+$D4/+$D5/+$D6/+$D7/+$D8/+$DB/+$DC`. At `+$DE` only bit 2 is set, and it clears for up and hit.

_As linhas mostram estado/ação, passo/pose e flags na transição. Os índices de pose seguem a ordem Guile, Dhalsim, Chun-Li. A referência inicial é `$000/$000`, estoque 3, vida 112 e `pos_x` 304 px (posição exata em 16.16). Os valores seguem iguais onde a tabela não indica mudança. A tabela lista os índices dos bits ativos nos endereços relativos `+$0C/+$0E/+$D4/+$D5/+$D6/+$D7/+$D8/+$DB/+$DC`. Em `+$DE`, só o bit 2 fica ativo e ele zera nos casos de cima e golpe._

| Input / Comando | State/action / Estado/ação | Step and poses / Passo e poses | Flags, stock and HP / Flags, estoque e vida |
| --- | --- | --- | --- |
| Forward / Frente (6/4/4 frames) | `$001/$001` | 0→1, `$004→$005 / $00E→$00F / $008→$009` | `+$D4` bit 6, Δx=0 |
| Back / Trás (7/4/5 frames) | `$002/$002` | 0→1, `$00A→$00B / $01A→$01B / $014→$015` | `+$D4` bit 7, Δx=0 |
| Down / Baixo (11 frames) | `$004/$033 → $005/$035 → $006/$034` | step 0 on each entry, `$02E→$02F→$02E / $05E→$060→$061 / $053→$054→$054` | `+$D7` bit 1→0→2, then `$000/$000` |
| Up / Cima (1 frame) | `$008/$000` through 4840 | `0/$000` on entry for all, at deadline `0/$000 / 4/$004 / 6/$006` | `+$D6` bit 0, Δy=0, airborne clear |
| Quick Shift (↓, ↘, →+B+C) | `$061/$000` at 4723 through 4842 | `0/$000` on entry for all, at deadline `7/$003 / 4/$004 / 5/$005` | `+$D4` bit 6, `+$D6` bits 2 and 6, stock 3→2, active pointer unchanged |
| Roll / Esquiva (A+B) | `$030/$000` at 4721 through 4840 | `0/$000` on entry for all, at deadline `7/$003 / 4/$004 / 5/$005` | `+$0C` bit 0, `+$D5` bit 4 |
| Normals / Normais (A, B, C, D) | `$041/$000, $044/$000, $047/$000, $04A/$000` respectively at 4721 through 4840 | `0/$000` on entry for all, at deadline `7/$003 / 4/$004 / 5/$005` | `+$D6` bit 2 |
| Opponent C / C do oponente | `$0E8/$000, $0E8/$000, $122/$000` | `0/$000` at damage for all, at deadline `5/$001 / 0/$000 / 2/$002` | `+$D8` bit 3, `+$DB` bit 0, HP 112→98/99/99 |

At the deadline bits 0, 2, 3, 4 and 5 of `+$DC` are set for Quick Shift, roll and normals. Quick Shift, up, roll, normal buttons and the hit each stay outside state `$000` after entry, even while the Standing Idle animation keeps cycling. Full addresses and samples are available through the script and private output. Ticket 02 owns the installed crouch mapping. Ticket 03 owns walk-in-place and recovery from unfinished states, including the newly measured up lock. Measured walk and jump physics stay in Basic Combat.

_Ao fim da janela, os bits 0, 2, 3, 4 e 5 de `+$DC` estão ativos para Quick Shift, esquiva e normais. Quick Shift, cima, esquiva, botões normais e golpe permanecem fora do estado `$000` depois da entrada, mesmo com a animação de Postura Parada rodando. O roteiro e a saída privada guardam os endereços e as amostras completas. O ticket 02 cuida do mapeamento implantado de agachamento. O ticket 03 cuida da caminhada no lugar e do retorno dos estados incompletos, inclusive o travamento com cima. A física medida de caminhada e salto segue no Combate Básico._
