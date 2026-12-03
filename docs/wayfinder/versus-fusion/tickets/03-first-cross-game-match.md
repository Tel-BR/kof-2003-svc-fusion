---
id: 03
title: "Smallest proof of cross-game Versus"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: claude
blocked_by: [01, 02, 04]
research:
---

## Question

Once the feasibility comparison is available, which fighters, stages and match situations give the smallest credible proof before expanding to the complete selection? Use the findings to decide whether one Exclusive Character in each direction, both versions of a Shared Character and one stage from each game belong in that first proof. Choose which cases need to exercise fighter selection, a signature move, team handoff, and stage camera, boundaries, animation and music.

_PT-BR: com a comparação de viabilidade em mãos, quais lutadores, cenários e situações de luta dão a menor prova convincente antes de ampliar para a seleção completa? Usar os resultados para decidir se a primeira prova deve incluir um Personagem Exclusivo em cada sentido, as duas versões de um Personagem Compartilhado e um cenário de cada jogo. Escolher quais casos precisam testar seleção de lutador, especial de assinatura, troca em equipe e câmera, limites, animação e música do cenário._

## Notes

The owner deferred this decision until the small KOF 2003 → SVC test can be compared with the measured SVC → KOF 2003 work. Choose the matchups, stages and mandatory checks after reviewing that evidence. [Compare fighter import effort in both directions](04-compare-import-effort.md)

_PT-BR: o dono adiou esta decisão até que o teste pequeno de KOF 2003 → SVC possa ser comparado com o trabalho medido de SVC → KOF 2003. Escolher as lutas, os cenários e as verificações obrigatórias depois de revisar esses resultados._ [Compare fighter import effort in both directions](04-compare-import-effort.md)

## Resolution

### English

The owner settled the smallest credible proof on 2026-12-03, after reviewing [Compare fighter import effort in both directions](04-compare-import-effort.md). It runs under KOF 2003 rules only and is delivered in two milestones.

- **Base Game.** KOF 2003 3v3 only, on the native port. A proof with SVC Chaos as the Base Game waits for a verified native SVC runtime; the reverse direction so far covers one damage value in MAME.
- **Milestone 1.** Once the Special Operations trio completes all 11 Import Stages: one fixed 3v3 match, Guile / Dhalsim / Chun-Li vs the KOF 2003 Character Versions of Kyo / Iori / Terry.
- **Milestone 2.** Once the Shoto Warriors trio (Ryu, Ken, Dan) is imported, in a map not yet opened: two fixed matches, Ryu / Ken / Dan vs Kyo / Iori / Terry (KOF 2003), and Shoto Warriors vs Special Operations. The second puts six Imported Characters on screen at once and stresses graphics, palettes and Route F sound for P1 and P2.
- **Depth.** Every Imported Character carries its full moveset under the Imported Character rules of [Rules fidelity in local Versus](01-rules-fidelity.md): supers, Leader Super ([ADR 0007](../../../adr/0007-imported-exceeds-become-leader-supers.md)), cancels, KOF systems and Multi-Shift with Change Attack. Each Imported Character's Leader Super is proven as Team Leader where possible, in a fixed match or a dedicated replay.
- **Special inputs.** The agent always tries first to generate and execute each special command itself (charge, motion, repeated presses, Leader Super) and proves that the fighter enters the intended move. Only when that fails does the owner record the input; the agent then reuses the recording, changing only the final button or mirroring the side as each fighter needs.
- **Proof.** Mostly agent-run: automated tests and the fixed replays with the existing tools, plus the native regression from ticket 01 (with the Imported Characters installed, a native-only 3v3 still matches the MVS frame by frame). The owner checks what is visual or about feel, and anything too complex to decide automatically.
- **Stage.** One fixed native KOF 2003 stage. An SVC stage running in KOF 2003 becomes a separate proof.
- **Outside this proof.** Both Character Versions of a Shared Character in one match: Kyo was considered and dropped, and the owner changed the map to test the Shoto Warriors instead. CPU control of Imported Characters: local Versus is player vs player, and Arcade stays out of scope.
- **Import order.** Special Operations first, then Shoto Warriors. Further fighters and trios depend on the Shoto Warriors result.

### Português (Brasil)

O dono definiu a menor prova convincente em 03/12/2026, depois de revisar a [comparação do esforço de importação nos dois sentidos](04-compare-import-effort.md). A prova usa só as regras do KOF 2003 e sai em dois marcos.

- **Jogo Base.** Só KOF 2003 3x3, no port nativo. Uma prova com o SVC Chaos como Jogo Base espera um runtime nativo do SVC verificado; o sentido inverso, até agora, cobre um valor de dano no MAME.
- **Marco 1.** Quando o trio Special Operations completar as 11 Etapas de Importação: uma luta fixa 3x3, Guile / Dhalsim / Chun-Li contra as Versões do KOF 2003 de Kyo / Iori / Terry.
- **Marco 2.** Quando o trio Shoto Warriors (Ryu, Ken, Dan) for importado, num mapa ainda não aberto: duas lutas fixas, Ryu / Ken / Dan contra Kyo / Iori / Terry (KOF 2003) e Shoto Warriors contra Special Operations. A segunda põe seis Personagens Importados na tela ao mesmo tempo e força gráficos, paletas e som da Rota F para J1 e J2.
- **Profundidade.** Todo Personagem Importado leva o repertório completo, pelas regras de Personagem Importado de [Fidelidade às regras no Versus local](01-rules-fidelity.md): supers, Leader Super ([ADR 0007](../../../adr/0007-imported-exceeds-become-leader-supers.md)), cancels, sistemas do KOF e Multi-Shift com Change Attack. O Leader Super de cada Personagem Importado é provado com ele como Líder do time, sempre que possível, numa luta fixa ou num replay próprio.
- **Comandos de especiais.** O agente sempre tenta primeiro gerar e executar cada comando sozinho (carga, meia-lua, botão repetido, Leader Super) e prova que o lutador entra no golpe certo. Só quando isso falha o dono grava o comando; o agente reaproveita a gravação, trocando apenas o botão final ou espelhando o lado conforme o lutador.
- **Prova.** Em sua maior parte feita pelo agente: testes automáticos e os replays fixos com as ferramentas existentes, mais a regressão nativa do ticket 01 (com os Personagens Importados instalados, um 3x3 só de nativos continua igual ao MVS quadro a quadro). O dono confere o que é visual ou de sensação e o que for complexo demais para decidir de forma automática.
- **Cenário.** Um cenário nativo fixo do KOF 2003. Um cenário do SVC rodando no KOF 2003 vira uma prova separada.
- **Fora desta prova.** As duas Versões de um Personagem Compartilhado na mesma luta: o Kyo foi considerado e retirado, e o dono mudou o mapa para testar os Shoto Warriors no lugar. Personagens Importados controlados pela CPU: o Versus local é jogador contra jogador, e o Arcade segue fora do escopo.
- **Ordem de importação.** Primeiro Special Operations, depois Shoto Warriors. Outros lutadores e trios dependem do resultado dos Shoto Warriors.
