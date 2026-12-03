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
