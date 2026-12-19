---
title: "Dhalsim's Yoga Legend with B and D openings"
triage: ready-for-agent
status: open
assignee:
touches: [program-rom, graphics-rom, sound-rom, import-tools]
---

# 02 Dhalsim's Yoga Legend with B and D openings

[Parent specification](../spec.md)

## What to build

On the private candidate with *Sonic Hurricane*, the player performs *Yoga Legend* using Dhalsim's SVC motion. B starts the headbutt and D starts the Drill Kick, using the same Leader Super activation path. Both openings play correctly in a match and appear in the move's side-by-side clip. The resulting private candidate is the base for Chun-Li's delivery.

_PT-BR: No candidato privado com Sonic Hurricane, o movimento do SVC ativa Yoga Legend do Dhalsim. B abre com cabeçada e D com Drill Kick, usando o mesmo caminho de Leader Super. As duas aberturas funcionam em luta e aparecem no clipe lado a lado. O candidato privado segue como base para a Chun-Li._

## Blocked by

- [01 Guile's Sonic Hurricane and the shared Leader Super path](01-guile-sonic-hurricane.md)

## Acceptance criteria

### High-reasoning phase

- [ ] Measure Dhalsim's super and Exceed inventory in one MAME 0.289 pass. Identify the SVC command and each opening's button window, transitions, timing, contact, recovery and own audio. Check the Donor Game data for eligible Super Cancels.
- [ ] Record where both openings reuse the shared path and any additional behavior the measured sequence requires. Write the `Low-reasoning plan`.

### Build phase

- [ ] Prove both native opening scenarios fail on the incoming candidate before installation. On the rebuilt candidate, exercise both openings on P1 and P2, including hit, guard, whiff, return to control, measured damage and playback through Route F.
- [ ] Both openings use the same KOF 2003 Leader Super eligibility, two-stock cost and native flash and freeze. Replay the permitted three-stock Super Cancel cases established by measurement and controls for denied paths and insufficient stock. Preserve the Guile proof.
- [ ] Record the verified Fighter Declaration evidence, run the focused tier, produce one side-by-side clip showing B and D and hand the private candidate forward to ticket 03.

_PT-BR: Na fase alta, medir o inventário, o comando, as janelas de B e D, a sequência e os sons no MAME. Conferir os Super Cancels pelos dados do SVC e registrar o plano. Na montagem, usar testes vermelhos primeiro e comprovar as duas aberturas nos dois lados, com acerto, defesa, erro, recuperação, custo, flash, pausa e áudio. Entregar o clipe com B e D e o candidato privado para o ticket da Chun-Li._
