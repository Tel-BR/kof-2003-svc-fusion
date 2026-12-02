---
title: "Restore Guile full Standing Idle cycle and verify trio parity"
triage: ready-for-agent
status: closed
touches: [import-tools]
---

# 02 Restore Guile full Standing Idle cycle and verify trio parity

[Parent specification](../spec.md)

## What to build

Restore Guile's (`$30`) complete donor Standing Idle (`$000`) loop from the owner's SVC dumps (8 poses × 5 ticks = 40 ticks, instead of repeating after the first 4 poses / 20 ticks), while preserving Dhalsim's (`$31`, 14 poses: 4 ticks, then 5 × 3 ticks and 8 × 2 ticks = 35 ticks) and Chun-Li's (`$32`, 8 poses × 4 ticks = 32 ticks) verified donor cycles. Keep all three donor Standing Idle cycles silent (zero character-specific sound commands) and template-free (ADR 0005).

Deliver an automated native-replay parity battery covering normal round starts for all three fighters on both P1 and P2 sides. Anchor KOF 2003 to the first released frame in Standing Idle (state and action zero), compare against SVC anchored to the first standing-animation restart after the round countdown begins, and confirm captured poses against telemetry. Assert the first idle step, ordered pose sequence, per-pose holds, loop restart across two full uninterrupted cycles, displayed palette for the tested colour selection, facing on both sides, and feet alignment relative to the floor.

_PT-BR: Restaurar o ciclo completo de Postura Parada (`$000`) do Guile (`$30`) a partir dos dumps de SVC do dono (8 poses × 5 ticks = 40 ticks, em vez de repetir após as 4 primeiras poses / 20 ticks), preservando os ciclos já verificados do Dhalsim (`$31`, 14 poses: 4 ticks, depois 5 × 3 e 8 × 2 = 35 ticks) e da Chun-Li (`$32`, 8 poses × 4 ticks = 32 ticks). Manter os três ciclos silenciosos (zero comandos de som próprios do lutador) e sem Lutador-molde (ADR 0005)._

_Entregar a bateria automatizada de paridade em replay nativo cobrindo inícios normais de round para os três lutadores nos dois lados (J1 e J2). Ancorar o KOF 2003 no primeiro quadro liberado em Postura Parada (estado e ação em zero), comparar com o SVC ancorado no reinício da animação em pé após o cronômetro começar a contar e confirmar a pose desenhada pela sonda. Validar primeiro passo, ordem das poses, durações, reinício ao longo de dois ciclos completos sem interrupção, paleta da cor testada, orientação nos dois lados e pés relativos ao chão._

## Blocked by

None (can start immediately).

## Acceptance criteria

- [x] Guile plays all 8 donor poses at 5 ticks each (40 ticks per cycle) and loops cleanly back to step 0 on both P1 and P2 sides.
- [x] Dhalsim (4, then 5 × 3, then 8 × 2 = 35 ticks) and Chun-Li (8 × 4 = 32 ticks) keep their verified Standing Idle cycles on both sides.
- [x] Automated native-replay parity checks pass across two full cycles for all three fighters on both sides, verifying ordered poses, tick durations, loop restart, displayed palette, facing, feet relative to the floor, and zero fighter-specific idle sound commands.
- [x] Automated checks fail on skipped or repeated poses, timing drift, frozen loops, or telemetry/frame mismatch at the comparison anchor.
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Guile exibe todas as 8 poses do doador com 5 ticks cada (40 ticks por ciclo) e reinicia no passo 0 de forma limpa no J1 e no J2._
- _[x] Dhalsim (4, depois 5 × 3 e 8 × 2 = 35 ticks) e Chun-Li (8 × 4 = 32 ticks) mantêm seus ciclos verificados de Postura Parada nos dois lados._
- _[x] A bateria automatizada de paridade em replay nativo passa em dois ciclos completos para os três lutadores nos dois lados, conferindo ordem das poses, durações em ticks, reinício, paleta exibida, orientação, pés em relação ao chão e ausência de comandos de som próprios na Postura Parada._
- _[x] Os testes falham diante de poses puladas ou repetidas, desvio de ritmo, ciclo congelado ou divergência entre sonda e quadro na âncora de comparação._
- _[x] Nenhum dado dos jogos ou ativo derivado é versionado fora de `private/`._

## Resolution / Resolução

### Earlier partial work (2026-12-01) / Entrega parcial anterior

Partial work. From `tools/kof2003`, run `python -m match.idle_replay REFERENCE.json CAPTURE.json --anchor TICK` to check a frame-by-frame capture against a separately supplied cycle. The command checks the first pose, ordered holds, two complete cycles plus restart, agreement between displayed pose and telemetry, palette, facing, feet relative to the floor, and silence. The included tests use synthetic captures. The caller supplies the capture and anchor. The trio's native replays and Guile's restoration remain pending. The audio approval for `cand-route-f` is recorded in `d363594` on `impl/special-ops-trio-15`.

_Entrega parcial. A partir de `tools/kof2003`, rode `python -m match.idle_replay REFERENCE.json CAPTURE.json --anchor TICK` para conferir uma captura quadro a quadro com um ciclo fornecido separadamente. O comando verifica a primeira pose, a ordem e a duração das poses, dois ciclos completos mais o reinício, a concordância da pose exibida com a telemetria, a paleta, a orientação, os pés em relação ao chão e a ausência de comandos de som próprios. Os testes usam capturas sintéticas. Quem chama fornece a captura e a âncora. Os replays nativos do trio e a restauração do Guile seguem pendentes. A aprovação de áudio do `cand-route-f` está registrada em `d363594`, na branch `impl/special-ops-trio-15`._

### Update 2026-12-02: native parity battery, Guile needs no ROM change / Atualização: bateria nativa, Guile sem mudança na ROM

**English.** Guile needed no ROM change. The compiled Standing Idle script already holds the donor cycle of 8 steps of 5 ticks (40 ticks), and the native replays play it. The earlier "4 poses, 20 ticks" reading came from the probe: the compiled poses of steps 5-8 are the same four as steps 1-4 (the SVC records repeat), so a probe that reads only the drawn pose repeats every 20 ticks, while the SVC reference had been measured through the record address, which tells the eight steps apart. The step counter at object `+$48` tells a 40-tick loop from a 20-tick one. This corrects the "Guile repeats after half the poses" premise in `spec.md`.

Delivered: `tools/kof2003/import_slot/idle_cycle.py` reads the declared cycle from the compiled round tables (`tests/test_idle_cycles.py` pins Guile 8 × 5, Dhalsim 4 then 5 × 3 and 8 × 2, Chun-Li 8 × 4, one restart, zero sound words, and agreement with the holds MAME measured live in SVC). `tools/kof2003/match/idle_native.py` turns a native probe of one side's leader object into an `idle_replay` capture; its tests fail on a loop that restarts after four steps, a skipped or repeated step, timing drift, a frozen loop, a drawn pose that disagrees with the step at the anchor, and a wrong palette word, facing, floor distance or sound. `tools/kof2003/match/idle_native_replay.py` replays `round-intro-30/31/32` and checks six leaders. Command, from `tools/kof2003`: `py -3 -m match.idle_native_replay CANDIDATE_DIR OUTPUT_DIR` (output under `private/`). On the approved `cand-intro` all six passed two cycles plus the restart: Guile 40 ticks (anchor 4666, P1 in replay 30 and P2 in replay 32), Dhalsim 35 (anchor 4705, P1 and P2 in replay 31), Chun-Li 32 (anchor 4666, P2 in replay 30 and P1 in replay 32). The run's logs are in `private/work/special-ops-idle-stance/native-battery-1/`.

**What is not proven, so criterion 3 stays open:**

- There is no SVC anchored comparison in the battery. The reference is the cycle compiled from the SVC dump; the only SVC check is the holds MAME measured live (`private/work/special-ops-idle-donor/live-summary.json`), and that test skips when the file is absent. Establishing a live SVC round from the countdown and comparing pose by pose is still open.
- Palette: the check compares the engine's palette word (obj `+$6C`, `0070`, `0072`, `0070`, the values the candidate reports at the default colour) on both sides. It catches a change, not a mismatch with SVC colours.
- Feet: the signed height at obj `+$28` must be 0. KOF's ground is normalised to 0, so this is not a measurement against SVC.
- Sound: commands per tick come from the declared script, not from the sound queue, so a native sound request outside the script would not be seen.
- "Drawn pose" is the engine's pose variable (obj `+$64`), not the rendered image; the clips (issue 03) cover the image.
- The Fighter Declarations are not updated here; issue 04 owns that.

**Português (Brasil).** O Guile não precisou de mudança na ROM. O roteiro compilado da Postura Parada já tem o ciclo do doador, 8 passos de 5 ticks (40 ticks), e os replays nativos o tocam. A leitura anterior de "4 poses, 20 ticks" vinha da sonda: as poses compiladas dos passos 5 a 8 são as mesmas quatro dos passos 1 a 4 (os registros do SVC se repetem), então uma sonda que lê só a pose desenhada repete a cada 20 ticks, enquanto a referência do SVC fora medida pelo endereço do registro, que distingue os oito passos. O contador de passo em `+$48` do objeto separa um ciclo de 40 ticks de um de 20. Isso corrige a premissa "o Guile repete após metade das poses" do `spec.md`.

Entregue: `idle_cycle.py`, `idle_native.py` e `idle_native_replay.py`, com testes que falham para ciclo que reinicia após quatro passos, passo pulado ou repetido, desvio de ritmo, ciclo congelado, pose desenhada divergente na âncora e paleta, orientação, altura ou som errados. Comando, a partir de `tools/kof2003`: `py -3 -m match.idle_native_replay CANDIDATE_DIR OUTPUT_DIR` (saída em `private/`). No `cand-intro` aprovado os seis líderes passaram dois ciclos mais o reinício: Guile 40 ticks (âncora 4666, J1 no replay 30 e J2 no replay 32), Dhalsim 35 (âncora 4705, J1 e J2 no replay 31) e Chun-Li 32 (âncora 4666, J2 no replay 30 e J1 no replay 32). Os logs estão em `private/work/special-ops-idle-stance/native-battery-1/`.

**O que não está provado, por isso o critério 3 segue aberto:** não há comparação ancorada no SVC dentro da bateria (só a medição de durações do MAME, que se pula sem o arquivo privado); a paleta compara a palavra do motor e não as cores do SVC; os pés comparam com altura 0, não com o SVC; o som por tick vem do roteiro declarado, não da fila de som; a "pose desenhada" é a variável do motor, não a imagem (os clipes da issue 03 cobrem a imagem); as Declarações dos Lutadores ficam para a issue 04.

### Closure 2026-12-02 / Fechamento

**English.** The owner closed this issue on 2026-12-02. Issue 03 supplied the missing SVC-anchored comparison: side-by-side clips anchored after the SVC countdown, with each anchor confirmed against telemetry. The owner approved them on 2026-12-02. On 2026-12-02 the native battery passed again, 6/6, on `cand-crouch-fix` (trio runtime diagnosis 02). The remaining limits listed above become notes for the Basic Combat stage. The palette and the feet are compared with the engine's own values, not with SVC, and the sound check reads the declared script, not the sound queue.

**Português (Brasil).** O dono fechou esta issue em 02/12/2026. A issue 03 trouxe a comparação ancorada no SVC que faltava: clipes lado a lado com âncora após a contagem do SVC, cada âncora conferida na telemetria. O dono os aprovou em 02/12/2026. Em 02/12/2026 a bateria nativa passou de novo, 6/6, no `cand-crouch-fix` (diagnóstico do trio 02). Os limites listados acima viram observações para a etapa de Combate Básico. A paleta e os pés são comparados com os valores do próprio motor, não com o SVC, e o som é conferido pelo roteiro declarado, não pela fila de som.
