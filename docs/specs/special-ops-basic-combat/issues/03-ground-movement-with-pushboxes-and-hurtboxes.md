---
title: "Ground movement with pushboxes and hurtboxes"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 03 Ground movement with pushboxes and hurtboxes

[Parent specification](../spec.md) · Delivery 2 of 5

## What to build

Guile, Dhalsim and Chun-Li move on the ground with their real speeds and collision boxes. That covers walking forward and back, plus the KOF 2003 ground movement the stage keeps, such as run and backstep. Each motion uses its measured SVC velocity and the pushboxes and hurtboxes active during it. Players can then read spacing and push each other. Today walking is refused by `UNIMPLEMENTED_LOCOMOTION_STATES` (handoff pattern P4).

KOF-only movement with no SVC counterpart is proven against stock KOF 2003. Rolls stay out of scope (spec).

_PT-BR: Guile, Dhalsim e Chun-Li se movem no chão com as velocidades e caixas de colisão reais. Isso inclui andar para frente e para trás e a movimentação de chão do KOF 2003 mantida na etapa, como corrida e recuo. Cada movimento usa a velocidade medida no SVC e as caixas de empurrão e de vulnerabilidade ativas nele, para que a distância fique legível e os lutadores se empurrem. Hoje o andar é recusado por `UNIMPLEMENTED_LOCOMOTION_STATES` (padrão P4 do handoff). Movimentos exclusivos do KOF sem equivalente no SVC são validados contra o KOF 2003 original. Esquivas seguem fora do escopo._

## Blocked by

- [01 KO fall, lie-down and next-teammate entry](01-ko-fall-lie-down-and-next-teammate-entry.md) (ticket 02 moved to the end of the stage by owner decision, 2026-12-03)

## Acceptance criteria

- [ ] Red first: the `forward` and `back` scenarios of the native fault replay change from the guard outcome to the measured displacement per frame, for each fighter on both sides.
- [ ] Each installed ground motion has a `VERIFIED` animation and a velocity measured against SVC, or against stock KOF 2003 for KOF-only motion. Each state leaves `UNIMPLEMENTED_LOCOMOTION_STATES` in the same change that adds its velocity.
- [ ] Pushboxes and hurtboxes during movement match the measured source, frame by frame. Two fighters walking into each other push as in the source.
- [ ] Any fighter-specific movement sound plays through Route F, verified one at a time. If a motion has none in SVC, the ticket records that.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: side-by-side clips, one per fighter, showing displacement and the relevant boxes over each motion. Comparable phases are confirmed by telemetry, and the clips are kept under `private/`.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Teste vermelho primeiro: os cenários `forward` e `back` trocam o resultado da guarda pelo deslocamento medido por quadro, para cada lutador nos dois lados._
- _[ ] Cada movimento de chão instalado tem animação `VERIFIED` e velocidade medida no SVC, ou no KOF 2003 original para movimentos exclusivos do KOF. Cada estado sai de `UNIMPLEMENTED_LOCOMOTION_STATES` na mesma mudança que traz a velocidade._
- _[ ] As caixas de empurrão e de vulnerabilidade em movimento batem com a fonte medida, quadro a quadro, e dois lutadores que andam um contra o outro se empurram como na fonte._
- _[ ] Sons próprios de movimento tocam pela Rota F, verificados um por vez. Se não houver som no SVC, o ticket registra._
- _[ ] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: clipes lado a lado, um por lutador, com deslocamento e caixas sobre cada movimento. As fases comparáveis são confirmadas por telemetria e os clipes ficam em `private/`._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-03 — Verified SVC walk animation sites mapped during ticket 01

- **SVC engine request sites (`move.w #imm,$72(a4)`):**
  - Walk forward `$01`: `$02934E` (entry `$02933E`, paired with facing check at `$028D60`/`$028D76`, 8-way direction table at `$02AD28`).
  - Walk backward `$02`: `$0293E8` (entry `$0293D8`, paired with `$028D60`/`$028D76`).
- **Trio animation counts confirmed in `maincpu.bin`:** Guile `$01` = 6 frames (`30`f) / `$02` = 6 frames (`36`f); Dhalsim `$01` = 12 frames (`36`f) / `$02` = 14 frames (`42`f); Chun-Li `$01` = 12 frames (`36`f) / `$02` = 12 frames (`48`f).
- **Still needed in ticket 03 (rule P4):** measure per-fighter walk velocities, run/backstep behavior, pushboxes/hurtboxes, and any movement audio before removing `$001`/`$002` from `UNIMPLEMENTED_LOCOMOTION_STATES`.

_PT-BR: Endereços do motor do SVC já localizados para andar: frente `$01` em `$02934E` (entrada `$02933E`) e trás `$02` em `$0293E8` (entrada `$0293D8`), pareados pela checagem de direção em `$028D60`/`$028D76` (tabela de 8 direções em `$02AD28`). Ainda falta neste ticket (regra P4) medir velocidades por lutador, corrida/recuo, caixas e eventuais sons antes de retirar `$001`/`$002` de `UNIMPLEMENTED_LOCOMOTION_STATES`._
