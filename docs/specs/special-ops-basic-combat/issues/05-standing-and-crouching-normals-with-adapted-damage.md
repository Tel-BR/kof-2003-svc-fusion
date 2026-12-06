---
title: "Standing and crouching normals with adapted damage"
triage: ready-for-agent
status: closed
assignee: claude
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 05 Standing and crouching normals with adapted damage

[Parent specification](../spec.md) · Delivery 3 of 5

## What to build

Guile, Dhalsim and Chun-Li use their standing and crouching normal attacks (A, B, C, D, including the close and far variants KOF 2003 distinguishes). Each attack has its measured reach, startup, active frames, recovery, hitbox and hurtbox. It hits a stock opponent for approximately the same fraction of a life bar as in SVC under comparable conditions, following KOF 2003 rules for the applied modifiers. The [Versus rules decision](../../../wayfinder/versus-fusion/tickets/01-rules-fidelity.md#resolution) is the precedent for proportional damage.

The victim in this ticket is a stock fighter, whose reactions are already stock. The imported fighters' own reactions belong to ticket 07. Before a normal reads any per-fighter-ID table, prove that the imported slots do not fall back to Ash's entry (handoff pattern P3, ADR 0005).

_PT-BR: Guile, Dhalsim e Chun-Li usam os normais em pé e agachados (A, B, C, D, com as variantes de perto e de longe que o KOF 2003 distingue). Cada golpe tem alcance, início, quadros ativos, recuperação, hitbox e hurtbox medidos. Ele tira de um adversário original aproximadamente a mesma fração da barra de vida que no SVC em condições comparáveis, com os modificadores do KOF 2003; a decisão de regras do Versus é a referência. A vítima aqui é um lutador original, com reações originais. As reações dos importados são do ticket 07. Antes de um normal ler qualquer tabela por ID de lutador, provar que os slots importados não caem na entrada do Ash (padrão P3, ADR 0005)._

## Blocked by

- [04 Air movement with collision boxes](04-air-movement-with-collision-boxes.md)

## Acceptance criteria

- [ ] Red first: the `normal-*` scenarios of the native fault replay change from the guard outcome to the measured attack, and every standing and crouching normal has a scenario, for each fighter on both sides.
- [ ] Each normal uses `VERIFIED` animations, measured `rows.bin` hit data and measured hitboxes and hurtboxes. Startup, active frames and recovery match the source within the recorded tolerance.
- [ ] A damage table for each fighter's normals shows `HP lost / maximum HP` in SVC and in the candidate, with the raw HP values, the test conditions and an explanation of any difference (rounding, KOF 2003 modifiers).
- [ ] No imported slot reads Ash's per-ID data. Command dispatch for the normals is proven native.
- [ ] Attack voices and swing and impact sounds play through Route F, verified one attack at a time.
- [ ] The handoff's regression battery stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] Owner proof: side-by-side clips with hitbox and hurtbox overlays showing startup, contact and recovery, plus the damage table. Clips are kept under `private/`.
- [ ] Stage counts (T/E/R/I) are recorded in the Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Teste vermelho primeiro: os cenários `normal-*` trocam o resultado da guarda pelo golpe medido, e cada normal em pé e agachado ganha um cenário, para cada lutador nos dois lados._
- _[ ] Cada normal usa animações `VERIFIED`, dados de golpe do `rows.bin` e caixas medidos. Início, quadros ativos e recuperação batem com a fonte dentro da tolerância registrada._
- _[ ] Tabela de dano dos normais de cada lutador com `vida perdida / vida máxima` no SVC e no candidato, valores de vida, condições do teste e explicação de diferenças (arredondamento, modificadores do KOF 2003)._
- _[ ] Nenhum slot importado lê dados do Ash por ID; o despacho de comandos dos normais é nativo e comprovado._
- _[ ] Vozes e sons de golpe e impacto pela Rota F, verificados um golpe por vez._
- _[ ] Bateria do handoff verde, 20 hashes iguais em duas montagens, atalho do Ensaio reapontado conforme o protocolo._
- _[ ] Prova do dono: clipes lado a lado com hitbox e hurtbox sobrepostas mostrando início, contato e recuperação, mais a tabela de dano. Clipes em `private/`._
- _[ ] Contagens T/E/R/I na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Resolution / Resolução

**Closed by the owner on 2026-12-06.** The standing and crouching normals are installed in `cand-normals` (two builds, 20 identical ROM hashes, `271-pd.bin` SHA-256 `41c10823f1878ab35c0b7c3855f231cd28c6227a47c090dd0eecf4bc8a666e52`), with the displacement and upright-pose fixes from the 2026-12-05 comment. The acceptance boxes above were not ticked one by one: closure is the owner's call.

**Known issue, deferred.** One bug remains with Chun-Li's C. It is very hard to reproduce, so it is not being chased now. It is handled only if it shows up again in play, and then it gets its own ticket. Not yet recorded here: the T/E/R/I stage counts and the damage table.

_**Encerrado pelo dono em 06/12/2026.** Os normais em pé e agachados estão instalados no `cand-normals` (duas montagens, 20 hashes iguais), com as correções de deslocamento e de poses desviradas do comentário de 05/12. Os critérios acima não foram marcados um a um: o encerramento é decisão do dono._

_**Problema conhecido, adiado.** Resta um bug no C da Chun-Li, muito difícil de reproduzir, que não será perseguido agora. Só será tratado se voltar a aparecer no jogo, e então ganha ticket próprio. Ainda sem registro aqui: as contagens T/E/R/I e a tabela de dano._

## Comments

### 2026-12-05 — Displacement during normals and Guile's vanishing close D

The owner reported that Guile's far D did not travel as in SVC and that his close D vanished when it hit an airborne opponent.

**Displacement.** SVC moves a fighter during an attack with `$FB` velocity opcodes; the compiler had dropped them. It now converts each one into a KOF velocity command (`$06`, 8.8 px per frame, forward positive) on the next frame step, spread over that step's duration with the remainder carried and rounded away from zero, and sends `$02` on the first still frame after the move. Measured travel in `cand-normals`: Guile far D 56 px, crouch D 56 px; Chun-Li far C 8 px, far D 17 px; Guile close C 0 px.

**Vanishing close D.** The handstand poses are SVC poses drawn upside down. KOF culls an object from its unflipped box, so once the camera rose the engine marked Guile culled (`+$0C` bit 7) on exactly the vanishing frames. By the owner's decision ([ADR 0009](../../../adr/0009-imported-frames-arrive-upright.md)) the converter stores those poses upright instead of hooking the engine. In the rebuilt `cand-normals` (`271-pd.bin` SHA-256 `41c10823f1878ab35c0b7c3855f231cd28c6227a47c090dd0eecf4bc8a666e52`, 20 identical ROM hashes across two builds), the replay of close D against a jumping Chun-Li keeps Guile drawn through every handstand frame with the camera raised, `+$0C` bit 7 stays clear, and the vertical offset is 130 px where the flipped frame was drawn at 129 px. The light table is `private/work/basic-combat-normals/upright-sheet.png`.

_PT-BR: O dono relatou que o D de longe do Guile não andava como no SVC e que o D de perto sumia ao acertar um oponente no ar._

_**Deslocamento.** O SVC move o lutador durante o golpe com o opcode de velocidade `$FB`, que o compilador descartava. Agora cada um vira um comando de velocidade do KOF (`$06`, 8.8 px por quadro, positivo para frente) no passo seguinte, distribuído pela duração do passo com o resto acumulado e arredondado para longe de zero, e `$02` no primeiro quadro parado depois do movimento. Medido no `cand-normals`: D de longe do Guile 56 px, D agachado 56 px; C de longe da Chun-Li 8 px, D de longe 17 px; C de perto do Guile 0 px._

_**D de perto sumindo.** As poses de bananeira são poses do SVC desenhadas de cabeça para baixo. O KOF descarta objetos pela caixa sem virar, e com a câmera subindo o motor marcava o Guile como descartado (`+$0C` bit 7) exatamente nos quadros em que ele sumia. Por decisão do dono ([ADR 0009](../../../adr/0009-imported-frames-arrive-upright.md)), o conversor grava essas poses já desviradas em vez de alterar o motor. No `cand-normals` recompilado (20 hashes iguais em duas montagens), o replay do D de perto contra a Chun-Li pulando mantém o Guile desenhado em todos os quadros de bananeira com a câmera alta, o bit 7 de `+$0C` fica apagado e o deslocamento vertical é 130 px, onde o quadro virado era desenhado em 129 px. A mesa de luz é `private/work/basic-combat-normals/upright-sheet.png`._
