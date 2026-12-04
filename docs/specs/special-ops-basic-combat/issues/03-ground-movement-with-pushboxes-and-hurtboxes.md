---
title: "Ground movement with pushboxes and hurtboxes"
triage: ready-for-agent
status: open
assignee: codex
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

- [x] Red first: the `forward` and `back` scenarios of the native fault replay change from the guard outcome to the measured displacement per frame, for each fighter on both sides.
- [ ] Each installed ground motion has a `VERIFIED` animation and a velocity measured against SVC, or against stock KOF 2003 for KOF-only motion. Each state leaves `UNIMPLEMENTED_LOCOMOTION_STATES` in the same change that adds its velocity.
- [ ] Pushboxes and hurtboxes during movement match the measured source, frame by frame. Two fighters walking into each other push as in the source.
- [ ] Any fighter-specific movement sound plays through Route F, verified one at a time. If a motion has none in SVC, the ticket records that.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: side-by-side clips, one per fighter, showing displacement and the relevant boxes over each motion. Comparable phases are confirmed by telemetry, and the clips are kept under `private/`.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Teste vermelho primeiro: os cenários `forward` e `back` trocam o resultado da guarda pelo deslocamento medido por quadro, para cada lutador nos dois lados._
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

### 2026-12-03 — Walk installed with the donor's measured speed (part 1 of 3)

- **Source of the speed:** SVC copies each fighter's walk speed from the longword table at `$0A695E` (indexed by the object id at `+$70`, copier `$017CC0`; walk entries `$02933E` / `$0293D8`). `svc_extract` now reads it as `FighterData.walk_speed`: Guile `$31500`, Dhalsim `$20000`, Chun-Li `$35000` (16.16 px/frame), matching MAME 0.289 telemetry. `kof_compiler.walk_velocity` converts it to the 8.8 operand of `CMD_VELOCITY_SET` (stock Ash walks at `$0315`, the same 3.082 px/frame as Guile) and refuses a missing or unrepresentable value. No hand-typed speed remains: the legacy `compile_fighter_universal_states` lost its fabricated `$0200` / `-$0180`.
- **P4:** `$001`/`$002` left `UNIMPLEMENTED_LOCOMOTION_STATES` (now empty) in the same change, and now run the native `H_WALK_FWD` / `H_WALK_BACK` on their own scripts.
- **Red → green (live native replay):** the fault replay gained `forward-p2` / `back-p2` and checks every walk frame for exactly the donor speed, the direction relative to facing, a still tail after release and a return to Standing Idle. Red on `cand-ko`: 12/12 `FAIL` (walk state held for 0 frames). Green on `cand-walk`: 12/12 `PASS` (Guile ±3.0820, Dhalsim ±2.0000, Chun-Li ±3.3125 px/frame for 24 frames, P1 and P2).
- **Engine limit found:** the fighters never stand more than 256 px apart (160 px at round start), so Chun-Li's back walk is clamped on frame 29. The scenarios hold for 24 frames so every measured frame is free walk. The same run fixed a replay bug: the `hit` scenario counted P2's buttons against P1's held input.
- **Battery on `cand-walk`:** 20/20 identical ROM hashes in two builds (`271-pd.bin` `6be41424…8510`, `route-f.bin` `28fe0191…545e`), stock `271-v1c.v1` / `271-v2c.v2` / `271-m1c.m1` and `$016CC2` table; `trio_fault_replay` 45/45 (42 `PASS`, 3 `OBS` on `up`); `idle_native_replay` 6/6; `idle_proof` 16/16; `intro_proof --order-frame 4280` 3/3 (PNGs inspected); `test_route_f_trio_runtime.py` 9/9; full `pytest tools/kof2003 tools/roadmap` green. Rehearsal shortcut repointed to `cand-walk`, `-Smoke` 100.00% native.
- **Sound:** the SVC animation scripts `$00`/`$01`/`$02`/`$2D`–`$32` carry no sound opcode.
- **Still open in this ticket:** run (`$023`, owner decision: KOF run handler with SVC poses `$2D`/`$2E`/`$2F` at stock KOF run speed), backstep (`$024`, SVC `$30`/`$31`/`$32`), the pushbox source (these SVC animations have no slot-0 box, so `$3FF` still falls back to default geometry), frame-by-frame box checks, push under the KOF 2003 rule (owner decision) and the owner clips.

_PT-BR: **Andar instalado com a velocidade medida do doador (parte 1 de 3).** A velocidade sai da tabela do SVC em `$0A695E` (por id do objeto em `+$70`, copiada em `$017CC0`): Guile `$31500`, Dhalsim `$20000`, Chun-Li `$35000` (16.16 px/quadro), igual à telemetria do MAME 0.289. `kof_compiler.walk_velocity` converte para o 8.8 do `CMD_VELOCITY_SET` e recusa valor ausente ou não representável; o compilador antigo perdeu as velocidades inventadas `$0200`/`-$0180`. `$001`/`$002` saíram de `UNIMPLEMENTED_LOCOMOTION_STATES` (agora vazio) na mesma mudança. Replay nativo: vermelho 12/12 `FAIL` no `cand-ko`, verde 12/12 `PASS` no `cand-walk` (velocidade exata em cada quadro, nos dois lados). O motor limita a distância entre os lutadores a 256 px, então o recuo da Chun-Li trava no quadro 29; os cenários seguram 24 quadros. Corrigido também um erro do replay no cenário `hit`. Bateria verde (hashes 20/20, sons originais, replay 45/45, idle 6/6 e 16/16, intro 3/3, Rota F 9/9, pytest completo) e atalho do Ensaio no `cand-walk`. Os scripts de animação do SVC usados não têm som. Falta: corrida, recuo, origem da caixa de empurrão, caixas quadro a quadro, empurrão pela regra do KOF 2003 e clipes do dono._

### 2026-12-03 — Box findings before part 2 (pushboxes and hurtboxes)

- **SVC push extent is fixed, not taken from animation boxes.** In MAME 0.289, each trio fighter walked into the same stock opponent and stopped with their centres 31.2–32.3 px apart. Guile's body hurtbox is 24 px wide and Dhalsim's and Chun-Li's are 20 px, so the contact distance does not follow the body box. The stock KOF 2003 `$3FF` pushbox set is the same for every stock fighter checked (3/3). Its standing half-width of 16 px gives the same 32 px contact. Today `build_action_3ff_pushbox_set` invents a set whenever the animation has no slot-0 box, and the trio never has one. The invented set uses kind `$01` where stock uses `$00` and different widths. **Fix for part 2:** take the stock universal `$3FF` set from the stock program at build time, then prove the 32 px contact and push under the KOF 2003 rule (owner decision) live.
- **SVC box slots mean something different from what the translator assumes.** Across the trio, SVC slot 0 holds only attack kinds (12 and above, 49–158 boxes per fighter) and slots 1–3 hold hurt kinds (mostly 1 = head and 2 = body). `translate_collision_box` decides by slot instead: slot 0 becomes a pushbox and slot 3 becomes kind `$05` with attack index 0. Concrete defect: Chun-Li's standing idle carries its body hurtbox in slot 3, so `cand-walk` compiles it as that attack-flavoured box. Stock KOF 2003 uses kind `$05` only as a defensive box; its attacks are kinds 32 and above with an attack index. **Fix for part 2:** for slots 1–3, map by the SVC kind (1 → 1, 2 → 2, the same meaning as stock idle and walk). Slot-0 attack boxes stay out of scope until normals.
- **The box x sign is probably mirrored (to confirm).** Stock Ash's forward-run head box sits forward (+x), but SVC Chun-Li's forward-dash head sits at −27 and Guile's back-walk head at +8. The idle heads are mirror images (Ash +4, Guile −4). If this is confirmed, every translated box is flipped front-to-back. Confirm it from SVC's collision code or a live overlay before changing it.

_PT-BR: **Achados sobre as caixas antes da parte 2.** (1) No SVC o empurrão usa uma largura fixa, não as caixas da animação. Os três lutadores param a 31,2–32,3 px de centro a centro do mesmo oponente original, embora as caixas de corpo tenham larguras diferentes (24 e 20 px). O `$3FF` original do KOF 2003 é igual em todos os lutadores originais conferidos (3/3) e também dá 32 px de contato. Hoje `build_action_3ff_pushbox_set` inventa um conjunto (tipo `$01` em vez de `$00` e larguras diferentes) porque o trio não tem caixa no slot 0. Correção: usar o `$3FF` original lido do programa original na montagem e provar ao vivo os 32 px e o empurrão pela regra do KOF 2003. (2) No SVC o slot 0 só tem caixas de ataque, e os slots 1–3 têm caixas de vulnerabilidade (tipo 1 = cabeça, 2 = corpo). O tradutor decide pelo slot. Por isso a caixa de corpo da Chun-Li parada, que está no slot 3, vira no `cand-walk` uma caixa com cara de ataque. Correção: nos slots 1–3, mapear pelo tipo do SVC. (3) O sinal de x das caixas provavelmente está espelhado, mas é preciso confirmar no código de colisão do SVC ou com sobreposição ao vivo antes de mudar._

### 2026-12-04 — Owner decision and measured motion

- **Run `$023`.** The SVC dash starts at the same 10 px/frame for all three fighters. Of 34 KOF 2003 fighters with an explicit run-loop speed, 31 range from 5.422 to 6.582 px/frame. Use Ash's measured 6.2070 px/frame for all three. Keep the KOF hold-and-release handler with SVC phases `$2D–$2F` from table `$0AF2A0`.
- **Backstep `$024`.** Use Ash's 12-frame KOF 2003 hop with SVC phases `$30–$32` from table `$0AF2AC`. SVC gives Chun-Li a launch 20% faster than Guile and Dhalsim. The first moving frame in KOF is 9.375 px for Guile and Dhalsim and 11.250 px for Chun-Li. Total travel is 80.8572 and 97.0287 px, respectively. The KOF engine applies its own horizontal damping, arc and landing transition.
- `private/claude/t03/stock_move.py` reran both Ash references in MAME 0.289. The 12 new live scenarios failed on `cand-boxes` before installation. The four walking scenarios, run and backstep all check both sides. SVC animations `$01`, `$02` and `$2D–$32` contain no movement sound opcodes.

_PT-BR: O dono aprovou usar a mesma base de 6,2070 px/quadro do Ash na corrida `$023` para os três. O SVC inicia a arrancada de todos a 10 px/quadro, e 31 dos 34 lutadores do KOF 2003 com velocidade explícita ficam entre 5,422 e 6,582 px/quadro. A corrida usa as fases `$2D–$2F` do SVC e a lógica de segurar e soltar do KOF. No recuo `$024`, mantivemos as fases `$30–$32` do SVC, o arco de 12 quadros do Ash e a diferença de 20% da Chun-Li. No primeiro quadro em movimento, Guile e Dhalsim recuam 9,375 px e Chun-Li recua 11,250 px. As distâncias totais são 80,8572 e 97,0287 px, respectivamente. As duas referências do Ash foram refeitas com `stock_move.py` no MAME 0.289. Os 12 cenários novos ficaram vermelhos no `cand-boxes` antes da instalação. As animações de movimento do SVC usadas aqui não contêm comandos de som._
