---
id: 04
title: "Compare fighter import effort in both directions"
label: wayfinder:task
mode: AFK
status: closed
assignee: codex
blocked_by: []
research:
---

## Question

Gather the evidence needed to decide the scope of the first cross-game Versus proof. Specify and run a small KOF 2003 → SVC fighter conversion using a working SVC reference, as called for by [ADR 0001](../../../adr/0001-kof-2003-base-for-first-import.md). Compare that test with the measured SVC → KOF 2003 import work. Record what ran, what was reusable, what required manual work for the fighter, and what could carry over to a second fighter. Record the remaining feasibility gaps for the next decision.

_PT-BR: reunir a evidência necessária para decidir o escopo da primeira prova do Versus entre os dois jogos. Especificar e executar um teste pequeno de conversão de um lutador de KOF 2003 → SVC com uma referência funcional do SVC, como prevê a [ADR 0001](../../../adr/0001-kof-2003-base-for-first-import.md). Comparar o teste com o trabalho medido de importação de SVC → KOF 2003. Registrar o que rodou, o que foi reaproveitável, o que exigiu trabalho manual para o lutador e o que serviria para um segundo lutador. Registrar as dúvidas de viabilidade que restarem para a próxima decisão._

## Notes

Use `/to-spec` before running the conversion. The current [SVC runtime test](../../base-direction/tickets/10-svc-native-cost.md) reached an interpreted round with incomplete rendering. The conversion comparison and verification of a native SVC runtime answer different feasibility questions. Record the execution environment and its limits with the test results. Keep game data and experimental outputs under `private/`.

_PT-BR: usar `/to-spec` antes de executar a conversão. O [teste atual do SVC no runtime](../../base-direction/tickets/10-svc-native-cost.md) chegou a um round interpretado com renderização incompleta. A comparação das conversões e a verificação de um runtime nativo para o SVC respondem a perguntas de viabilidade diferentes. Registrar o ambiente de execução e seus limites junto aos resultados. Manter os dados dos jogos e as saídas de experimentos em `private/`._

## Resolution

### English

**KOF 2003 → SVC Chaos.** The [probe spec](../../../specs/reverse-fighter-conversion-probe/spec.md) scoped the conversion to one damage value from the KOF 2003 Character Version of Kyo. MAME 0.289 on Windows, with the owner's original dumps and Europe MVS v2 BIOS, ran both games from normal selection with scripted controls and fresh NVRAM. The rendered reference showed a Kyo mirror in KOF 2003 3v3 and Kyo vs. Ryu in SVC 1v1. Snapshots were inspected privately. The runs used muted audio.

| Replay | Measured result |
| --- | --- |
| Stock KOF 2003 donor | Kyo's close standing C took **12 of 112** life at frame 5,851. |
| Stock SVC, debugger off | The corresponding close standing C took **20 of 224** life at frame 2,879. |
| SVC matched control, passive breakpoint | The same input took **19 of 224** life at frame 2,879. Both runs with the debugger used the same stage. The run without the debugger drew a different stage and is a separate stock reference. |
| SVC matched conversion | The SVC combat engine applied **24 of 224** life at the same frame and through the same health-writing instruction as the passive control. A later standing A took 4 life in both debugger runs. |
| SVC standing guard, passive and converted | The adapter matched the contact in both runs and the SVC resolved it as a guard with **0** life lost. Both runs finished with Ryu at 224. |

The conversion scaled the measured donor fraction to SVC units, `12 × 224 / 112 = 24`. The adapter matches the P1 attacker, Kyo's ID and the close-C contact animation step. It passes the scaled value in the damage register at the entry to the SVC guard handler (`$01A1DC`). The SVC keeps its collision detection, guard decision, hit reaction and health write. The host adapter never writes life. The two passive replays matched each other, and the two converted replays matched each other, in the logged fields and all three captures per pair. Both guard captures also matched across the passive and converted runs. This sample covers one defender per game and one hit from full life. [MAME Lua debugger interface](https://docs.mamedev.org/luascript/ref-debugger.html)

**Effort by direction.**

| Direction | Work demonstrated and reusable | Manual work and what a second fighter could reuse |
| --- | --- | --- |
| SVC → KOF 2003 | Guile, Dhalsim and Chun-Li reached Selection and Pre-fight & Intro in native KOF 2003 candidates. Common work includes the selection installer, name alphabet, proof runner, slot and frame-bank composition, leader/HUD support and voice tooling. The detailed stage ledgers record **32 Selection cases and at least 4 shared corrections**, then **at least 76 Pre-fight & Intro cases and 18 edits**. In the latter stage, 38 cases and 14 edits were attributed to common work. [Stage counts](../../../playbooks/stage-counts.md) · [Three-slot composition](../../../specs/special-ops-trio-composition/issues/03-compose-and-verify-three-match-slots.md) · [Owner handoff](../../special-ops-trio/tickets/13-confirm-pre-fight-intro-handoff.md) | A second fighter can use the same installers and replay workflow. The fighter still needs its own asset identification, crops, palettes, frames and positioning, state registration, and voice identification and placement. Each fighter needs its own game checks. The clean ledger ends at round entrance. Full movesets, combat systems and Multi-Shift with Change Attack remain outside this measured evidence. [Selection playbook](../../../playbooks/selection.md) · [Pre-fight & Intro playbook](../../../playbooks/pre-fight-intro.md) · [Archived prototype scope](../../../specs/first-svc-character-import/issues/06-validate-multi-shift-and-effort.md) |
| KOF 2003 → SVC | Reused the MVS loader and scripted replay. Located **one** SVC damage entry point and tested **one** KOF move binding with a stock reference and matched hit and guard cases. The same replay harness, fractional scaling and guard check can serve a second normal that follows this damage path. | Manual work covered finding the engine call path, lining up both games' close-C contacts, measuring full life and damage, identifying the action step and arranging the unguarded and guarded replays. For a second fighter, repeat the per-move binding and matchup verification. The damage entry point is a reuse hypothesis for additional moves and roles, especially throws, projectiles, supers and P2. |

The forward counts cover two integration stages. The reverse counts cover a single combat parameter in a native SVC action running in MAME. They give the next decision a breakdown of known work. Comparable person-hours for a whole fighter remain unmeasured in either direction.

**Inputs to the next decision.** The probe uses the existing SVC version of Kyo and its original assets in place. A proof that selects an independent Donor Game Character Version still needs slot registration and a way to supply its own command, timing, boxes, animations and sound. A proof with two native rulesets also needs a correctly rendered and verified native SVC runtime. The [previous SVC interpreter run](../../base-direction/tickets/10-svc-native-cost.md) reached a 1v1 round with incomplete rendering. Stage behavior, Leader Super → Exceed and Multi-Shift remain separate feasibility checks for [Smallest proof of cross-game Versus](03-first-cross-game-match.md).

### Português (Brasil)

**KOF 2003 → SVC Chaos.** A [especificação da prova](../../../specs/reverse-fighter-conversion-probe/spec.md) limitou a conversão ao dano de um normal do Kyo do KOF 2003. O MAME 0.289 no Windows usou os dumps do dono, a BIOS Europe MVS v2, entradas por roteiro e NVRAM nova em cada execução. A seleção normal levou a Kyo contra Kyo no 3x3 do KOF 2003 e Kyo contra Ryu no 1x1 do SVC. As capturas foram conferidas em privado. O teste rodou sem áudio.

| Replay | Resultado medido |
| --- | --- |
| KOF 2003 original | O C em pé de perto do Kyo tirou **12 de 112** pontos no quadro 5.851. |
| SVC original, sem depurador | O C de perto correspondente tirou **20 de 224** pontos no quadro 2.879. |
| Controle pareado do SVC, ponto de parada em modo de observação | A mesma entrada tirou **19 de 224** pontos no quadro 2.879. As duas execuções com depurador usaram o mesmo cenário. A execução sem depurador desenhou outro cenário e serve como referência original separada. |
| Conversão pareada no SVC | O motor do SVC aplicou **24 de 224** pontos no mesmo quadro e pela mesma instrução de escrita de vida do controle pareado. Um A em pé posterior tirou 4 pontos nas duas execuções com depurador. |
| Defesa em pé no SVC, controle e conversão | O adaptador reconheceu o contato nas duas execuções e o SVC resolveu a defesa com **0** de dano. Ryu terminou com 224 pontos nas duas. |

O cálculo foi `12 × 224 / 112 = 24`. O adaptador identifica o atacante do J1, o ID do Kyo e o passo de animação do contato do C de perto. Ele passa o valor convertido no registrador de dano, na entrada da rotina de defesa do SVC (`$01A1DC`). O SVC resolve contato, defesa, reação ao golpe e escrita de vida. O adaptador só altera o parâmetro de dano. Cada par de repetições do acerto, controle e conversão, coincidiu nos campos registrados e nas três capturas. As duas capturas da defesa também coincidiram entre controle e conversão. A amostra cobre um defensor em cada jogo e um acerto a partir de vida cheia. [Interface Lua do depurador do MAME](https://docs.mamedev.org/luascript/ref-debugger.html)

**Esforço por direção.**

| Direção | Trabalho demonstrado e reaproveitável | Trabalho manual e reaproveitamento num segundo lutador |
| --- | --- | --- |
| SVC → KOF 2003 | Guile, Dhalsim e Chun-Li chegaram à Seleção e à Pré-luta & Intro em candidatos nativos do KOF 2003. Instalador de seleção, alfabeto de nomes, executor de provas, composição de slots e bancos de quadros, liderança, HUD e ferramentas de voz são compartilhados. Os registros detalhados contabilizam **32 casos de Seleção e ao menos 4 correções comuns**, depois **ao menos 76 casos e 18 edições** na Pré-luta & Intro. Nessa etapa, 38 casos e 14 edições são de trabalho comum. [Contagens](../../../playbooks/stage-counts.md) · [Composição dos três slots](../../../specs/special-ops-trio-composition/issues/03-compose-and-verify-three-match-slots.md) · [Aceite do dono](../../special-ops-trio/tickets/13-confirm-pre-fight-intro-handoff.md) | O segundo lutador pode usar os mesmos instaladores e replays. Ainda precisa identificar seus recursos, preparar recortes, paletas, quadros e posições, registrar os estados, identificar e alocar vozes e conferir o resultado no jogo. O registro da arquitetura sem molde chega à entrada no round. Repertório completo, sistemas de combate e Multi-Shift com Change Attack ficam fora dessa medição. [Roteiro da Seleção](../../../playbooks/selection.md) · [Roteiro da Pré-luta & Intro](../../../playbooks/pre-fight-intro.md) · [Escopo do protótipo arquivado](../../../specs/first-svc-character-import/issues/06-validate-multi-shift-and-effort.md) |
| KOF 2003 → SVC | Reusou o carregamento MVS e os replays por roteiro. Localizou **um** ponto de entrada de dano no SVC e testou **um** vínculo de golpe do KOF com referência original e casos pareados de acerto e defesa. A mesma estrutura de replay, conversão proporcional e verificação de defesa serve para outro normal que passe pela mesma rotina. | Foi preciso achar o caminho no motor, alinhar o contato do C de perto dos dois jogos, medir vida cheia e dano, identificar o passo da ação e preparar os replays com e sem defesa. Num segundo lutador, é preciso refazer a identificação por golpe e verificar cada confronto. O reaproveitamento do ponto de entrada ainda precisa ser demonstrado para outros golpes e posições, em especial arremessos, projéteis, supers e J2. |

As contagens de ida cobrem duas etapas de integração. As de volta cobrem um parâmetro de combate em um golpe do SVC executado no MAME. A comparação mostra quais partes do trabalho já têm evidência. Horas de trabalho comparáveis para um lutador inteiro continuam sem medição nos dois sentidos.

**Para a próxima decisão.** A prova usa a versão existente do Kyo do SVC e os recursos que o próprio jogo já carrega. Uma prova com uma Versão do Personagem independente do Jogo Doador ainda precisa registrar a vaga e fornecer comando, tempos, caixas, animações e som próprios. Uma prova com os dois conjuntos de regras em execução nativa também precisa de um runtime nativo do SVC com renderização correta e verificada. [O teste anterior do interpretador do SVC](../../base-direction/tickets/10-svc-native-cost.md) chegou a um 1x1 com renderização incompleta. Comportamento de cenário, Leader Super → Exceed e Multi-Shift seguem como verificações de viabilidade para [Smallest proof of cross-game Versus](03-first-cross-game-match.md).

### Reproduction / Reprodução

Scripts, original inputs, frame logs, report and PNGs are under `private/work/reverse-fighter-conversion/`. Run from the repository root. / _Scripts, entradas, logs quadro a quadro, relatório e PNGs ficam em `private/work/reverse-fighter-conversion/`. Execute na raiz._

```powershell
python private/work/reverse-fighter-conversion/verify.py --prefix verification-04 --existing
python private/work/reverse-fighter-conversion/verify.py
```

The first command checks the eight saved runs. The second starts a fresh set. Both check the measured hit, guard, subsequent action, repeat logs and capture hashes. / _O primeiro comando confere as oito execuções salvas. O segundo roda uma bateria nova. Os dois conferem dano, defesa, golpe posterior, logs repetidos e hashes das capturas._
