---
title: "Migrate the trio intros and restore stock Base Game audio"
triage: ready-for-agent
status: closed
touches: [rehearsal, program-rom, sound-rom, import-tools, docs]
---

# 03 Migrate the trio intros and restore stock Base Game audio

[Parent specification](../spec.md)

## What to build

Prepare the cumulative Rehearsal candidate so Guile, Dhalsim and Chun-Li play their authentic round-intro voices through Route F in normal-menu matches. The candidate carries its own verified pack, and the Base Game audio matches the unvoiced control. Provide the checked candidate for the owner's ear test.

_PT-BR: Preparar o candidato cumulativo do Ensaio para que Guile, Dhalsim e Chun-Li toquem suas vozes autênticas de intro pela Rota F em partidas iniciadas pelo menu normal. O candidato leva seu próprio pacote verificado e o áudio do Jogo base coincide com o da versão de controle sem as vozes importadas. Disponibilizar o candidato verificado para o teste de ouvido do dono._

## Blocked by

- [02 Keep Route F voices and effects independent](02-keep-route-f-voices-and-effects-independent.md)

## Acceptance criteria

- [x] The trio's manifest and Fighter Declarations compile the `$0370` intros to `$E001` for Guile +10 once after display step 0, `$E002` for Dhalsim +8 once on display step 1 using all 71 pages from one sample, and `$E003` for Chun-Li +9 once at her existing intro timing. Dhalsim's former step-6 continuation is removed.
- [x] Candidate preparation retires the Route B voice installer from the trio pipeline and generates its private `route-f.bin` from the verified Donor Game dumps. Repeated builds produce identical packs. The CLI proof verifies the stock SHA-256 digests of the Base Game V1, V2 and M1 and a byte-for-byte stock match for the 68000 sound table at `$016CC2`.
- [x] Full native replays through the normal menu show each Route F ID firing once at its expected frame and for the active side during the `$0C0`/`$0370` intro and finishing cleanly. Every stock YM2610 key-on, including music, menu cues and `ROUND 1`, `READY`, `GO`, matches the unvoiced control frame for frame, with zero Route B key-ons. The mixed WAV shows a centered, non-silent Route F contribution without wraparound.
- [x] Order Select leader assignment, HUD name plates, reserve standby and jump-out, and release from `$0C0` to `$000` on `GO` pass the existing Pre-fight & Intro checks.
- [x] Update the Fighter Declarations, Pre-fight & Intro Stage Playbook and workspace skill for Route F and the trio's Route B retirement. Publish the candidate path internally and provide instructions to reach each intro. Repoint `Jogar-Ensaio.cmd` after the automated checks pass when the parallel-work protocol permits it, and smoke-test startup. If repointing is held by another ticket, record the condition and the working private candidate path for the handoff. Record T/E/R/I in the closing resolution and the stage-counts ledger.

_PT-BR_

- [x] O manifesto e as Declarações de Lutador do trio compilam as intros `$0370` com `$E001` para Guile +10 uma vez após o passo de exibição 0, `$E002` para Dhalsim +8 uma vez no passo de exibição 1 com as 71 páginas em uma única amostra e `$E003` para Chun-Li +9 uma vez no momento já usado na intro dela. A antiga continuação do Dhalsim no passo 6 é removida.
- [x] A preparação aposenta o instalador de vozes da Rota B no pipeline do trio e gera o `route-f.bin` privado a partir dos dumps verificados do Jogo doador. Compilações repetidas geram pacotes idênticos. A prova pela CLI confere os hashes SHA-256 originais de V1, V2 e M1 do Jogo base e a igualdade byte a byte da tabela de som do 68000 em `$016CC2` com a original.
- [x] Replays completos no player nativo, pelo menu normal, mostram cada ID da Rota F disparando uma vez no quadro esperado e no lado ativo durante a intro `$0C0`/`$0370`, com fim normal. Todos os disparos originais do YM2610, incluindo música, sons de menu e `ROUND 1`, `READY`, `GO`, coincidem quadro a quadro com a versão de controle sem vozes importadas, com zero disparos da Rota B. O WAV mixado comprova contribuição centralizada e audível da Rota F, sem estouro numérico.
- [x] A atribuição de líder na Seleção de Ordem, as placas de nome no HUD, a espera e a saída em salto dos reservas e a liberação de `$0C0` para `$000` no `GO` passam nas verificações existentes de Pré-luta e Intro.
- [x] Atualizar as Declarações de Lutador, o Roteiro da etapa de Pré-luta e Intro e a skill da etapa para documentar a Rota F e a aposentadoria da Rota B no trio. Registrar o caminho do candidato e como chegar a cada intro. Reapontar `Jogar-Ensaio.cmd` após a aprovação nos testes automáticos, quando o protocolo de trabalho paralelo permitir, e verificar que o candidato abre. Se outro ticket estiver usando o recurso necessário para reapontar, registrar a condição e o caminho privado do candidato funcional para a passagem ao dono. Registrar T/E/R/I na resolução de fechamento e no registro de contagens da etapa.

## Resolution / Resolução

The cumulative candidate is `cand-route-f` under
`private/worktrees/special-ops-trio-15/private/work/special-ops-trio/` from the
main checkout. Its `roms/route-f.bin` SHA-256 is
`9076871beac3547a4274ead1db884e119908ec5eddd86dc765ab37f8d3f5ef6d`.
Two fresh preparations matched the candidate's 20 hashes. The CLI verified
stock V1, V2 and M1 and compared all 3,535 words of the 68000 table at
`$016CC2`. The control was built with `--unvoiced`. Its program has silent
intro steps, and it has no Route F pack.

| Normal-menu replay / Replay pelo menu | P1 / P2 | Route F play → end / Início → fim | Stock key-ons / Disparos originais | Release / Liberação |
|---|---|---|---:|---:|
| `round-intro-30.txt` | Guile / Chun-Li | `$E001` 4516→4563, `$E003` 4529→4579 | 539 | 4666 |
| `round-intro-31.txt` | Dhalsim / Dhalsim | `$E002` 4514→4630 on each side / em cada lado | 540 | 4705 |
| `round-intro-32.txt` | Chun-Li / Guile | `$E003` 4529→4579, `$E001` 4516→4563 | 541 | 4666 |

The traced YM2610 writes were identical to the unvoiced control across all
5,500 frames of each replay. Menu confirmation, the stage-music onset,
`READY` and `GO` kept their frames, with zero Route B key-ons. The WAVs had a
centered, audible contribution without wraparound. The Chun-Li replay's WAV
may have one extra terminal sample from rounding at the frame boundary.
The common audio interval outside the voices was identical.

The older [Guile proof](../../special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md)
labeled the `$58EB–$591B` key-on at frame 4540 as `ROUND 1`. A replay of
`cand-recovered` traced it to request `$4BD9` at frame 4537 from P2's
unregistered Chun-Li fallback action `$0373`. The cumulative `cand-intro`
and `cand-intro-group-2c` already skip that fallback request with the
registered `$0370` action. This explains its absence in both compared
traces. The migration leaves the native sound path and the original sample
intact.

Order Select leader registration, all three name plates, leader highlights
and reserve standby and jump-out were verified. The reserves reached
`$0C1/$0382` before `$0C2/$0383`. Each replay reached `$000` on native
release and accepted crouch input on the next frame. Private captures and
audio are in `proof-intro-native/` and `audio-proof/` under the candidate.

The root `Jogar-Ensaio.cmd` was repointed after the parallel-work check
showed no other Rehearsal holder. `Jogar-Ensaio.cmd -Smoke` opened this
candidate and returned 0. The active suite finished with 503 passed and
56 skipped. All 13 Route F infrastructure replays also passed separately.

For the [ear test](04-approve-trio-route-f-intros-by-ear.md), open
`Jogar-Ensaio.cmd`, insert a credit with **5** and start with **1**.
Choose the fighter to test first from the last row of Character Select and
put that fighter first in Order Select. Let the entrance and announcer play.
Repeat with Guile, Dhalsim and Chun-Li.

**T=4, E≥4, R=0, I=0.** One CLI and three normal-menu cases were added.
The lower bound on rework includes the silent declaration, Windows
publication retry, tracing compatibility with the memory probe and the
review fixes for input paths and manifest ownership. The owner ear test
has its own ticket.

_PT-BR_

O candidato cumulativo é o `cand-route-f`, no caminho privado acima. Duas
preparações novas repetiram os 20 hashes do candidato, incluindo o pacote
`roms/route-f.bin`. A CLI verificou V1, V2, M1 e todas as 3.535 palavras da
tabela original do 68000 em `$016CC2`. O controle foi gerado com
`--unvoiced`. Ele tem os passos de intro silenciosos e fica sem pacote.

As vozes tocaram uma vez por lado ativo, nos quadros da tabela, e os 71
blocos de 256 bytes do Dhalsim tocaram em sequência numa única amostra. A
comparação de 5.500 quadros por replay confirmou todas as escritas do YM2610,
incluindo a confirmação de menu, a música do cenário, `READY` e `GO`, com
zero disparos da Rota B. O WAV confirmou a contribuição centralizada e
audível sem estouro. O replay da Chun-Li pode ter uma amostra a mais no fim
pelo arredondamento da fronteira do quadro. O intervalo comum fora das
vozes é idêntico.

A prova antiga do Guile rotulou como `ROUND 1` o disparo das páginas
`$58EB–$591B` no quadro 4540. A sonda no `cand-recovered` ligou esse
disparo ao pedido `$4BD9` no quadro 4537 da ação de fallback `$0373` da
Chun-Li em P2. Os cumulativos `cand-intro` e `cand-intro-group-2c` já
deixavam de fazer esse pedido ao registrar a intro `$0370` dela. Por isso
o disparo não aparece nos dois registros comparados. O caminho de som
nativo e a amostra original foram preservados.

A Seleção de Ordem, os destaques de líder, as placas e a espera e o salto
dos reservas passaram. A sonda observou `$0C1/$0382` e depois `$0C2/$0383`.
O trio entrou em `$000` na liberação nativa e aceitou agachamento no quadro
seguinte. As capturas e o áudio estão nas pastas privadas indicadas acima.

O `Jogar-Ensaio.cmd` da raiz foi reapontado após a checagem de trabalho
paralelo e abriu este candidato com código 0 em `-Smoke`. A suíte ativa
teve 503 testes aprovados e 56 pulados. Os 13 replays da infraestrutura
da Rota F também passaram numa execução separada.

Para o [teste de ouvido](04-approve-trio-route-f-intros-by-ear.md), abra
`Jogar-Ensaio.cmd`, coloque crédito com **5** e comece com **1**. Escolha
primeiro o lutador da vez na última linha da seleção e coloque-o também
em primeiro na Seleção de Ordem. Deixe a intro e o locutor tocar. Repita
com Guile, Dhalsim e Chun-Li.

**T=4, E≥4, R=0, I=0.** Foi adicionado um caso da CLI e três replays pelo
menu normal. O mínimo de retrabalho inclui a declaração silenciosa, a
repetição de publicação no Windows, a compatibilidade com a sonda e os
ajustes da revisão nos caminhos de entrada e no uso do manifesto.
O aceite de ouvido fica no ticket 04.
