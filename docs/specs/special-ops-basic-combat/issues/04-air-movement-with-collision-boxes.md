---
title: "Air movement with collision boxes"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 04 Air movement with collision boxes

[Parent specification](../spec.md) · Delivery 2 of 5

## What to build

Guile, Dhalsim and Chun-Li jump with their real trajectories and collision boxes. That covers the neutral, forward and back jumps and landing, plus KOF 2003's hop, hyper jump and hyper hop. The jumps follow SVC's arcs. The KOF-only variants are proven against stock KOF 2003. Today `up` is only an observation (`OBS`) in the fault replay.

_PT-BR: Guile, Dhalsim e Chun-Li pulam com as trajetórias e caixas de colisão reais: pulo neutro, para frente e para trás, aterrissagem, e os pulos curto, hiper e hiper curto do KOF 2003. Os pulos seguem os arcos do SVC; as variantes exclusivas do KOF são validadas contra o KOF 2003 original. Hoje o `up` é só uma observação (`OBS`) no replay de falhas._

## Blocked by

- [03 Ground movement with pushboxes and hurtboxes](03-ground-movement-with-pushboxes-and-hurtboxes.md)

## Acceptance criteria

- [ ] Red first: the `up` scenario changes from `OBS` to the measured trajectory, and new scenarios cover forward and back jumps and the KOF hop variants, for each fighter on both sides.
- [ ] Each jump state has `VERIFIED` animations and a takeoff, arc and landing measured against SVC, or against stock KOF 2003 for the KOF-only variants. No physics is written in the guard layer or in a Fighter Declaration.
- [ ] Pushboxes and hurtboxes in the air and on landing match the measured source. Jumping over and into the opponent behaves as in the source.
- [ ] Jump and landing sounds or voices play through Route F, verified one at a time. If a motion has none, the ticket records that.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: side-by-side clips, one per fighter, showing the trajectory and boxes of each jump, with telemetry-confirmed phases, kept under `private/`.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Teste vermelho primeiro: o `up` troca `OBS` pela trajetória medida, e novos cenários cobrem pulo para frente, para trás e as variantes do KOF, para cada lutador nos dois lados._
- _[ ] Cada estado de pulo tem animações `VERIFIED` e decolagem, arco e aterrissagem medidos no SVC, ou no KOF 2003 original para as variantes exclusivas. Nenhuma física é escrita na guarda nem na Declaração do Lutador._
- _[ ] Caixas no ar e na aterrissagem batem com a fonte medida; pular sobre o adversário e contra ele funciona como na fonte._
- _[ ] Sons e vozes de pulo e aterrissagem pela Rota F, verificados um por vez; se não houver, o ticket registra._
- _[ ] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: clipes lado a lado, um por lutador, com trajetória e caixas de cada pulo, fases confirmadas por telemetria, em `private/`._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-04 — Ground movement baseline

Start from `private/work/basic-combat-move/cand-ground-final`. [Ticket 03](03-ground-movement-with-pushboxes-and-hurtboxes.md#resolution--resolução) verified the stock `$3FF` pushboxes and the SVC hurtbox kind and coordinate translation in native RAM, including the airborne and landing phases of `$024`. It also verified the stock movement effects with the original sound path. The `up` cases are still `OBS`. The capture approach in `private/work/basic-combat-move/ground_clips.py` uses the active KOF step mask to omit stale box records and aligns phases against SVC telemetry.

_PT-BR: Parta de `private/work/basic-combat-move/cand-ground-final`. O ticket 03 verificou o `$3FF` original e a tradução de tipo e coordenadas das caixas do SVC na RAM do player nativo, incluindo a parte aérea e a aterrissagem do `$024`. Também verificou os efeitos comuns pelo som original. Os cenários `up` continuam como `OBS`. A captura em `private/work/basic-combat-move/ground_clips.py` usa a máscara do passo do KOF para omitir registros antigos de caixas e alinha as fases pela telemetria do SVC._

### 2026-12-03 — Verified SVC jump animation map mapped during ticket 01

While verifying `$03F` (`$384`/`$385`) in ticket 01, all three SVC jump animation blocks were located in `maincpu.bin` (`move.w #imm,$72(a4)`) and confirmed against the direction dispatcher (`$028D38`/`$028D4E`, paired with walk forward/back at `$028D60`/`$028D76` from the direction table at `$02AD28`):

- **Neutral jump (`$03`–`$06`, handler `$028E70`):**
  - `$03` pre-jump / takeoff: `$028E7A`, `$028EA8`
  - `$04` rising: `$028EEA`
  - `$05` falling (upright): `$028F48` — **already in `kof_compiler.SVC_ENGINE_ANIMATION_SITES` (ticket 01)**
  - `$06` landing (3 frames across all three fighters): `$028FAC` — **already in `kof_compiler.SVC_ENGINE_ANIMATION_SITES` (ticket 01)**
- **Forward jump (`$07`–`$0A`, handler `$0290B0`, sets `+$1B1(a4) = 1`):**
  - `$07` pre-jump / takeoff: `$0290B6`, `$0290E6` (same poses as `$03`)
  - `$08` rising: `$029128`
  - `$09` falling / somersault: `$029176`
  - `$0A` landing: `$0291CA` (same 3-frame landing poses as `$06`)
- **Backward jump (`$0B`–`$0E`, handler `$0291DE`, sets `+$1B1(a4) = 2`):**
  - `$0B` pre-jump / takeoff: `$0291E4`, `$029214` (same poses as `$03`)
  - `$0C` rising: `$029256`
  - `$0D` falling / somersault: `$0292BC` (reverse spin relative to `$08`/`$09`, visible in Dhalsim's pose order)
  - `$0E` landing: `$029328` (same 3-frame landing poses as `$06` and `$0A`)
- **Physics pointer hint:** both directional jump setups load fighter jump parameters from `a3` (`+$4(a3)` and `+$8(a3)` at `$0290DA`/`$0290E0` and `$029208`/`$02920E`). Keep all jump states out of `state.bin` until ticket 04 measures per-fighter arcs, KOF hop/hyper variants, collision boxes, and jump/landing audio (handoff rules P1 and P4).

_PT-BR: Durante a verificação do `$03F` (`$384`/`$385`) no ticket 01, os três blocos de animação de pulo do SVC foram mapeados no `maincpu.bin` (`move.w #imm,$72(a4)`) e confirmados pelo despachante de direção (`$028D38`/`$028D4E`, com o mesmo teste de frente/trás do andar em `$028D60`/`$028D76`): **pulo neutro** `$03–$06` (`$028E7A`, `$028EEA`, `$028F48`, `$028FAC`, com `$05`/`$06` já em `SVC_ENGINE_ANIMATION_SITES`), **pulo para frente** `$07–$0A` (`$0290B6`, `$029128`, `$029176`, `$0291CA`, marcando `+$1B1=1`) e **pulo para trás** `$0B–$0E` (`$0291E4`, `$029256`, `$0292BC`, `$029328`, marcando `+$1B1=2`). As poses de saída (`$03`/`$07`/`$0B`) e pouso de 3 quadros (`$06`/`$0A`/`$0E`) se repetem nos três lutadores, como observado pelo dono em `svc_jump_ko_poses.png`. Nenhum estado de pulo foi ativado agora (regras P1/P4 do handoff): o ticket 04 já parte desse mapa verificado para medir arcos, variantes do KOF, caixas e áudio._
