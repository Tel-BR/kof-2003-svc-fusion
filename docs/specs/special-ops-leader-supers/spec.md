---
title: "Special Operations trio Leader Supers"
status: open
triage: ready-for-agent
---

# Special Operations trio Leader Supers

## Problem Statement

The first delivery decided in ticket 19 of the [Special Operations trio map](../../wayfinder/special-ops-trio/map.md) gives each Imported Character a reason to lead a team. On the `chunli-v12` reference, the player still needs a Leader Super for Guile, Dhalsim and Chun-Li that uses the KOF 2003 rules and preserves the recognizable behavior of the corresponding SVC Chaos Exceed.

## Solution

Add *Sonic Hurricane*, *Yoga Legend* with both openings, and *Hazan Tenshou Kyaku*. Build a shared activation path that checks Team Leader eligibility, spends Power Stocks and triggers the Base Game's Leader Super flash and freeze. Each Fighter Declaration supplies its own input and measured move behavior. The owner sees a side-by-side clip for each move, including both *Yoga Legend* openings, then plays all three in Rehearsal.

| Fighter | Leader Super | Input contract |
| --- | --- | --- |
| Guile | *Sonic Hurricane* | `[←] → ← →` + A+C with SVC charge and execution buffers. |
| Dhalsim | *Yoga Legend* | SVC motion with B for the headbutt opening or D for the Drill Kick opening. Confirm the motion and variant windows during measurement. |
| Chun-Li | *Hazan Tenshou Kyaku* | `↓↙← ↓↙←` + B+D. The owner chose two quarter-circles back in place of the charge command in ticket 19. |

Directions are relative to the fighter's facing. Brackets mark the held charge direction.

## User Stories

1. As a Guile player, I want to perform *Sonic Hurricane* with its SVC charge command, so that my execution carries over.
2. As a Dhalsim player, I want B to open *Yoga Legend* with a headbutt, so that I can choose that opening on purpose.
3. As a Dhalsim player, I want D to open *Yoga Legend* with a Drill Kick, so that I can choose the other opening on purpose.
4. As a Chun-Li player, I want to perform *Hazan Tenshou Kyaku* with two quarter-circles back and B+D, so that I can use it without charging first.
5. As a player switching sides, I want each command to mirror with facing, so that the same relative motion works on P1 and P2.
6. As a player holding charge, I want early, late and incomplete attempts to follow the measured input windows, so that the timing is predictable.
7. As a Team Leader with two stocks, I want a successful input to spend exactly two stocks, so that I can plan the rest of the round.
8. As a teammate or a leader short of stocks, I want a rejected attempt to preserve my stocks and skip the Leader Super flash, so that an unavailable move costs me nothing.
9. As a leader above half life, I want the move available, so that I can spend my stocks whenever the KOF 2003 rules allow.
10. As a leader who earns more stocks, I want a second activation in the same match, so that earning meter restores the option.
11. As a player, I want the native Leader Super flash and freeze, so that I can recognize the same system cue across the roster.
12. As a player judging spacing, I want the measured opening, movement, boxes, hit sequence and recovery, so that I can use each move deliberately.
13. As a defender, I want a hit, guard or whiff to resolve and return the fighters to valid states, so that the match can continue.
14. As a player using a permitted Super Cancel, I want it to cost three stocks, so that the KOF 2003 surcharge applies consistently.
15. As a Guile player, I want commands during specials to respect Guile's SVC cancel rules, so that they preserve his intended openings.
16. As a player listening for a move, I want the fighter's own cues through Route F, so that the move sounds right alongside the shared KOF 2003 effects.
17. As the owner, I want native traces for eligibility and paired clips for the moves, so that I can evaluate the two games' contributions before I play in Rehearsal.
18. As a maintainer, I want measured behavior and baseline failures recorded with their evidence, so that I can identify a new regression and reuse the activation path for later imports.

## Implementation Decisions

- KOF 2003 governs the activation: designated Team Leader, two Power Stocks on direct activation, the native Leader Super flash and freeze, availability at any health and repeat use while eligible. Successful activation spends once. Failed eligibility leaves the spend and presentation untouched. See [ADR 0007](../../adr/0007-imported-exceeds-become-leader-supers.md).
- Use the input contracts above. Guile uses SVC charge and execution buffers. If those buffers prove impractical to reproduce, resolve the temporary simpler input with the owner in the high-reasoning phase and document it as a known difference. Dhalsim keeps his SVC motion and both button openings under one Leader Super. For Chun-Li, read the approved motion and simultaneous B+D with no prior charge. Keep her original Exceed input in the private SVC measurement so the move can be captured there. The Donor Game supplies the measured animation timing, movement, boxes, voices and internal effects of all three moves.
- Super Cancels require a transition allowed by SVC data, Team Leader eligibility and three stocks total. Guile has no special-to-super cancel. Establish the eligible transitions for Dhalsim and Chun-Li from SVC evidence. Preserve SVC's fraction of maximum life for damage until the shared scale conversion. [ADR 0003](../../adr/0003-imported-cancels-come-from-svc-data.md) · [Specials ticket 04](../special-ops-specials/issues/04-convert-imported-damage-to-kof-2003-scale.md)
- Prefer the existing native match and install seams from the Specials work. Keep the shared activation and presentation in the Base Game path and the move-specific behavior in Fighter Declarations. Reuse the existing native/script support where it expresses the measured behavior. Establish the need for any new mechanism in the ticket's high-reasoning phase. Legacy prototype bindings are historical leads.
- Fighter-specific voices and effects use the Native Audio Route (Route F), while shared sounds use KOF 2003's stock audio path. Keep measurements, captures, game data and generated candidates in `private/` and track the supporting metadata and verification outcomes. [ADR 0008](../../adr/0008-native-audio-route-for-imported-fighters.md)

## Testing Decisions

- Measure before installing. Use one MAME 0.289 pass per fighter, covering both sides and recording the supers and Exceed inventory in one private record for reuse. Capture the Leader Super commands, charge boundaries and execution windows where applicable, both Dhalsim openings, relevant super and Exceed exits, move and voice records, timing, boxes, movement, contact, recovery, damage and cue timing. Chun-Li's recorded exits provide starting points: `$04EA56` (A/C), `$04EBA0` (B/D), `$04EC94` (Exceed B+D). Mark observations `VERIFIED RUNTIME`, `VERIFIED STATIC` or `HYPOTHESIS` as appropriate.
- Use the existing declaration-driven native match replay as the main behavioral seam, following the specials replay and its stock controls. First prove each new scenario fails for the intended reason on its incoming candidate. Replay both sides for every opening, with hit, guard, whiff and recovery. Include valid inputs and measured boundary inputs, exactly two and insufficient stocks, leader and non-leader controls, above-half-life use, repeat activation in the same match, and permitted or denied Super Cancels. Verify activation, stock delta and timing against a stock Leader Super on the KOF 2003 trace. Compare the move itself against the SVC measurement. Leader Super activation is outside the Shared Repertoire.
- Verify each own audio cue through the existing Route F runtime tests, using the silent twin and unvoiced controls. Check for new native failures relative to `chunli-v12` and carry the documented Route F incident separately in the results.
- Apply the [Specials delivery tiers](../special-ops-specials/spec.md#delivery-speed). Run the full baseline at the start of the supers stage on `chunli-v12`, retain its known failures and record any changes if a corrected cumulative base is needed. Use the focused tier during iteration and the hand-off tier for a published candidate, including earlier behavior and Route F smoke coverage and 20 identical ROM hashes across two builds. Run the full acceptance battery at the end of the supers stage.
- Provide one side-by-side clip per move, with the B and D openings visible for Dhalsim. Align the comparison at the start of the move so the KOF 2003 system pause is accounted for separately. The cumulative owner proof is all three moves in Rehearsal. Follow the [shared-resource protocol](../../agents/parallel-work.md#5-rehearsal-shortcut) for the shortcut and smoke the published candidate.

## Out of Scope

- Implementing the one-stock ground and air supers and approving the overall Supers Import Stage. Those belong to the second delivery.
- Closing the Specials stage, diagnosing its recorded Route F crash, fixing the other carried gameplay issues, and changing the imported damage scale. [Specials ticket 03](../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md#2026-12-19--route-f-crash-replay-and-fault-capture-codex) · [Basic Combat ticket 12](../special-ops-basic-combat/issues/12-aerial-commands-and-throws.md) · [Specials ticket 04](../special-ops-specials/issues/04-convert-imported-damage-to-kof-2003-scale.md)

## Further Notes

`chunli-v12` remains the reference for the gameplay the owner accepted with recorded open items. Specials ticket 03 remains **open** for technical closure. The initial Route F battery confirmed a Windows access violation on Chun-Li's far standing D with mixed audio and WAV capture. Later attempts passed and the cause remains unknown. The owner authorized private implementation while the incident is open. Publishing the cumulative candidate in Rehearsal waits for Specials ticket 03 to close. Carry its approved correction into the release candidate when needed and verify the combined build. [Incident and evidence](../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md#2026-12-19--route-f-crash-replay-and-fault-capture-codex)

Each implementation ticket follows [ADR 0012](../../adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md). In its high-reasoning phase, record the measurements, native controls, any decisions requiring the owner and the `Low-reasoning plan` before building.

## Português (Brasil)

### Problema e solução

A primeira entrega decidida no ticket 19 do [mapa do trio](../../wayfinder/special-ops-trio/map.md) dá a cada Personagem Importado seu Leader Super. A referência é o `chunli-v12`. A entrega inclui *Sonic Hurricane* do Guile (`[←] → ← →` + A+C), *Yoga Legend* do Dhalsim (movimento do SVC com B para a cabeçada ou D para o Drill Kick) e *Hazan Tenshou Kyaku* da Chun-Li (`↓↙← ↓↙←` + B+D). O dono escolheu dois quartos de círculo para trás no lugar da carga prevista para a Chun-Li no ticket 19. Os colchetes no comando do Guile indicam a direção mantida para carregar. As direções acompanham o lado para o qual o lutador está virado.

### Histórias de usuário

1. Como jogador do Guile, quero fazer o comando de carga com as janelas do SVC, para aproveitar a execução que já conheço.
2. Como jogador do Dhalsim, quero escolher a cabeçada com B ou o Drill Kick com D, para usar a abertura que a situação pede.
3. Como jogador dos dois lados, quero que os comandos acompanhem a direção do lutador, para poder executá-los em P1 e P2.
4. Como líder, quero gastar dois estoques uma vez por ativação, poder usar o golpe acima de meia vida e repeti-lo na luta se recuperar estoque, para planejar quando gastar barra.
5. Como jogador sem estoque suficiente ou fora da liderança, quero que a tentativa preserve a barra e não dispare o flash, para continuar jogando normalmente.
6. Como jogador, quero o flash e a pausa do KOF 2003 e o movimento, as caixas e os acertos medidos no SVC, para reconhecer tanto o sistema quanto o golpe.
7. Como defensor, quero que acerto, defesa ou erro de distância terminem em estados válidos, para que a luta continue.
8. Como jogador usando um Super Cancel permitido, quero pagar três estoques e respeitar as transições do SVC, para saber em que situação o cancelamento cabe.
9. Como jogador, quero ouvir os sons próprios pela Rota F junto dos efeitos compartilhados do KOF 2003, para reconhecer cada golpe pelo som.
10. Como dono do projeto, quero conferir os clipes e depois jogar no Ensaio, para aprovar os três golpes com o contexto da luta.
11. Como jogador da Chun-Li, quero fazer dois quartos de círculo para trás e apertar B+D para executar o *Hazan Tenshou Kyaku* sem carregar.

### Decisões de implementação

- O KOF 2003 governa a ativação, o gasto e a apresentação. A liderança e dois estoques liberam o golpe, com flash e pausa nativos, em qualquer faixa de vida e quantas vezes houver estoque. O caminho comum atende os três lutadores. [ADR 0007](../../adr/0007-imported-exceeds-become-leader-supers.md)
- Cada Declaração do Lutador descreve o comando, as variantes, as animações, as caixas, o movimento, as vozes e os efeitos próprios. Guile usa os buffers de carga e execução do SVC. Se for preciso recorrer a um comando mais simples para ele, voltar ao dono na fase de raciocínio alto e registrar a diferença temporária. Dhalsim mantém o movimento e as duas aberturas do SVC no mesmo Leader Super. Chun-Li usa o movimento aprovado e B+D simultâneos, sem carga prévia. Registrar o comando original dela na medição privada para capturar o Exceed no SVC.
- Super Cancel só nas transições permitidas pelos dados do SVC, com Líder e três estoques no total. Guile não cancela especial em super. Confirmar as transições de Dhalsim e Chun-Li na medição. O dano segue a fração da vida máxima do SVC até a conversão geral. [ADR 0003](../../adr/0003-imported-cancels-come-from-svc-data.md) · [Ticket 04 dos Especiais](../special-ops-specials/issues/04-convert-imported-damage-to-kof-2003-scale.md)
- Reaproveitar o caminho nativo e os scripts que já servem aos Especiais quando eles expressarem o comportamento medido. Os sons próprios usam a Rota F e os compartilhados usam o áudio original do KOF 2003. Capturas, dados do jogo, builds e clipes ficam em `private/`. [ADR 0008](../../adr/0008-native-audio-route-for-imported-fighters.md)

### Decisões de teste

- Fazer uma passada de MAME 0.289 por lutador nos dois lados. Registrar o inventário dos supers e do Exceed, os comandos e as janelas, as aberturas, as saídas, os registros de golpe e voz e o comportamento medido. Usar os endereços já registrados da Chun-Li como ponto de partida e deixar as hipóteses identificadas.
- Reaproveitar o replay nativo dos Especiais. Rodar os cenários novos primeiro no candidato de entrada, confirmando o motivo da falha. Verificar cada abertura em P1 e P2, com acerto, defesa, erro, recuperação e limites dos comandos. Conferir liderança, estoque, vida acima da metade, repetição, cancelamento, flash e pausa em rastros do KOF 2003 com um Leader Super original como controle. Comparar com o SVC o comportamento do golpe. A ativação fica fora do Repertório Comum.
- Conferir cada som próprio com os controles de áudio existentes da Rota F. Rodar a bateria completa de referência no início da etapa, o nível focado na iteração, o nível de entrega ao dono com verificações rápidas das etapas anteriores e duas montagens com 20 hashes idênticos, e a bateria completa no aceite da etapa de supers. [Níveis de teste](../special-ops-specials/spec.md#delivery-speed)
- Entregar um clipe lado a lado por golpe, com B e D visíveis no do Dhalsim. Alinhar pelo início do golpe e contabilizar à parte a pausa do KOF 2003. Depois dos clipes, o dono testa os três no Ensaio. Conferir a abertura do candidato publicado e seguir o protocolo de recursos compartilhados para reapontar o atalho. [Protocolo do Ensaio](../../agents/parallel-work.md#5-rehearsal-shortcut)

### Fora do escopo

- Supers de um estoque no chão e no ar e aceite da etapa inteira, reservados à segunda entrega.
- Fechamento dos Especiais, investigação do travamento da Rota F, pendências de combate já encaminhadas e conversão geral do dano. [Ticket 03 dos Especiais](../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md) · [Ticket 12 de Combate Básico](../special-ops-basic-combat/issues/12-aerial-commands-and-throws.md)

### Observações

O `chunli-v12` é a referência do comportamento aceito pelo dono com pendências. O ticket 03 dos Especiais **segue aberto** pelo travamento intermitente registrado na bateria da Rota F. A primeira execução confirmou uma violação de acesso no chute forte de longe da Chun-Li com áudio mixado e captura WAV. As repetições passaram e a causa segue em aberto. O dono autorizou a implementação privada enquanto o ticket estiver aberto. Publicar o candidato cumulativo no Ensaio depende do fechamento do 03 dos Especiais. Incorporar a correção aprovada ao candidato de entrega quando necessário e conferir a montagem combinada. [Registro da falha](../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md#2026-12-19--route-f-crash-replay-and-fault-capture-codex)

Cada ticket de implementação segue as duas fases da [ADR 0012](../../adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md). A primeira registra medições, controles, decisões do dono e o `Low-reasoning plan` antes da montagem.
