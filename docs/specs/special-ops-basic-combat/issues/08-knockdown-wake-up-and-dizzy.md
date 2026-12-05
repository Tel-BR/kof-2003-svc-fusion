---
title: "Knockdown, wake-up and dizzy"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 08 Knockdown, wake-up and dizzy

[Parent specification](../spec.md) · Delivery 4 of 5

## What to build

Guile, Dhalsim and Chun-Li are knocked down by sweeps and air hits, lie on the ground for the measured time and wake up. They can also be dizzied and recover. Each step leads to its intended next state, so the fight continues. The stimuli are the verified normals and stock fighters' attacks. KOF 2003 rules govern when a knockdown or dizzy happens. SVC supplies the animations and their timing where the Shared Repertoire overlaps.

_PT-BR: Guile, Dhalsim e Chun-Li caem com rasteiras e golpes no ar, ficam no chão pelo tempo medido e levantam. Também ficam tontos e se recuperam. Cada passo leva ao estado seguinte esperado e a luta continua. Os estímulos são os normais verificados e os golpes dos lutadores originais. As regras do KOF 2003 decidem quando há queda ou tontura; o SVC fornece as animações e os tempos no Repertório Comum._

## Blocked by

- [07 Standing, crouching and air hit reactions](07-standing-crouching-and-air-hit-reactions.md)

## Acceptance criteria

- [ ] Red first: new native replay scenarios cover a knockdown with wake-up and a dizzy with recovery, for each fighter on both sides.
- [ ] Knockdown, ground time, wake-up and dizzy use `VERIFIED` animations and measured timing. Each ends in the same next state as stock KOF 2003.
- [ ] A lethal knockdown hit still leads to the KO path of tickets 01 and 02.
- [ ] Knockdown, wake-up and dizzy sounds and voices play through Route F, verified one at a time.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: side-by-side clips of each reaction and its recovery, plus play in Rehearsal. Clips are kept under `private/`.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Teste vermelho primeiro: novos cenários de replay para queda com levantada e tontura com recuperação, para cada lutador nos dois lados._
- _[ ] Queda, tempo no chão, levantada e tontura usam animações `VERIFIED` e tempos medidos, e cada uma termina no mesmo estado seguinte do KOF 2003 original._
- _[ ] Um golpe fatal que derruba continua levando ao KO dos tickets 01 e 02._
- _[ ] Sons e vozes de queda, levantada e tontura pela Rota F, verificados um por vez._
- _[ ] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: clipes lado a lado de cada reação e da recuperação, e jogar no Ensaio. Clipes em `private/`._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-05 — SVC fall-recovery measurement from ticket 04

After a sweep in SVC MAME 0.289, the three donors used `$45` at A+B on touchdown, via `$02DE18`. The animation occupied 7 frames on Guile, 16 on Chun-Li and 29 on Dhalsim. The corresponding no-input control continued through knockdown and wake-up. These captures are in `private/work/basic-combat-air/runs/svc-*-ukemi-*`. See [ticket 04](04-air-movement-with-collision-boxes.md#resolution--resolução) for the distinction between this recovery and KOF 2003 Emergency Evasion.

_PT-BR: Após uma rasteira no SVC em MAME 0.289, os três doadores entraram em `$45` com A+B no pouso, via `$02DE18`. A animação durou 7 quadros no Guile, 16 na Chun-Li e 29 no Dhalsim. O controle sem A+B seguiu para queda e levantar. As capturas ficam em `private/work/basic-combat-air/runs/svc-*-ukemi-*`. O [ticket 04](04-air-movement-with-collision-boxes.md#resolution--resolução) registra a relação entre essa recuperação e a esquiva livre do KOF 2003._
