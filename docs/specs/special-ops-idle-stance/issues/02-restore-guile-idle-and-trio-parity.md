---
title: "Restore Guile full Standing Idle cycle and verify trio parity"
triage: ready-for-agent
status: open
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

- [ ] Guile plays all 8 donor poses at 5 ticks each (40 ticks per cycle) and loops cleanly back to step 0 on both P1 and P2 sides.
- [ ] Dhalsim (4, then 5 × 3, then 8 × 2 = 35 ticks) and Chun-Li (8 × 4 = 32 ticks) keep their verified Standing Idle cycles on both sides.
- [ ] Automated native-replay parity checks pass across two full cycles for all three fighters on both sides, verifying ordered poses, tick durations, loop restart, displayed palette, facing, feet relative to the floor, and zero fighter-specific idle sound commands.
- [ ] Automated checks fail on skipped or repeated poses, timing drift, frozen loops, or telemetry/frame mismatch at the comparison anchor.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Guile exibe todas as 8 poses do doador com 5 ticks cada (40 ticks por ciclo) e reinicia no passo 0 de forma limpa no J1 e no J2._
- _[ ] Dhalsim (4, depois 5 × 3 e 8 × 2 = 35 ticks) e Chun-Li (8 × 4 = 32 ticks) mantêm seus ciclos verificados de Postura Parada nos dois lados._
- _[ ] A bateria automatizada de paridade em replay nativo passa em dois ciclos completos para os três lutadores nos dois lados, conferindo ordem das poses, durações em ticks, reinício, paleta exibida, orientação, pés em relação ao chão e ausência de comandos de som próprios na Postura Parada._
- _[ ] Os testes falham diante de poses puladas ou repetidas, desvio de ritmo, ciclo congelado ou divergência entre sonda e quadro na âncora de comparação._
- _[ ] Nenhum dado dos jogos ou ativo derivado é versionado fora de `private/`._
