---
title: "Aerial normals"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 06 Aerial normals

[Parent specification](../spec.md) · Delivery 3 of 5

## What to build

Guile, Dhalsim and Chun-Li attack in the air with A, B, C and D from every jump measured in ticket 04. Each aerial normal has its measured hitbox, hurtbox, active window and landing recovery. Its adapted damage follows the same comparison as ticket 05. The victim is a stock fighter.

_PT-BR: Guile, Dhalsim e Chun-Li atacam no ar com A, B, C e D a partir de cada pulo medido no ticket 04. Cada normal aéreo tem hitbox, hurtbox, janela ativa e recuperação na aterrissagem medidas, e dano adaptado comparado como no ticket 05. A vítima é um lutador original._

## Blocked by

- [05 Standing and crouching normals with adapted damage](05-standing-and-crouching-normals-with-adapted-damage.md)

## Acceptance criteria

- [ ] Red first: new native replay scenarios cover each aerial normal from the jumps of ticket 04, for each fighter on both sides.
- [ ] Each aerial normal uses `VERIFIED` animations, measured hit data and boxes, and the measured landing behaviour.
- [ ] The damage table of ticket 05 is extended with the aerial normals, with the same raw values, conditions and explanations.
- [ ] Aerial attack sounds and voices play through Route F, verified one attack at a time.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: side-by-side clips with hitbox and hurtbox overlays and the extended damage table. Clips are kept under `private/`.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Teste vermelho primeiro: novos cenários de replay para cada normal aéreo a partir dos pulos do ticket 04, para cada lutador nos dois lados._
- _[ ] Cada normal aéreo usa animações `VERIFIED`, dados de golpe e caixas medidos e a aterrissagem medida._
- _[ ] A tabela de dano do ticket 05 ganha os normais aéreos, com os mesmos valores, condições e explicações._
- _[ ] Sons e vozes dos golpes aéreos pela Rota F, verificados um por vez._
- _[ ] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: clipes lado a lado com caixas sobrepostas e a tabela de dano estendida. Clipes em `private/`._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-05 — Air movement baseline from ticket 04

Start from `private/work/basic-combat-air/cand-air-neutral-hop`. The [jump proof](04-air-movement-with-collision-boxes.md#resolution--resolução) covers all four jump variants in three directions, on both sides. Stock Ash's `B+C` and `C+D` inputs during an ordinary jump select aerial normals. The temporary input guard now keeps the jump intact when the requested attack is pending. When those states are installed, update the `up-bc` and `up-cd` regressions on both sides to require the measured attack and the resulting landing, and keep grounded Multi-Shift coverage in `idle_proof`.

_PT-BR: Parta de `private/work/basic-combat-air/cand-air-neutral-hop`. A [prova de pulo](04-air-movement-with-collision-boxes.md#resolution--resolução) cobre as quatro variantes, três direções e os dois lados. Com Ash original, `B+C` e `C+D` durante o pulo normal acionam normais aéreos. Enquanto esses estados estiverem pendentes, a guarda mantém o arco. Ao instalar os estados, atualize os replays `up-bc` e `up-cd` nos dois lados para exigir o ataque e o pouso medidos. O `idle_proof` confere a troca no chão._
