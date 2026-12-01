---
title: "Migrate the trio intros and restore stock Base Game audio"
triage: ready-for-agent
status: open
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

- [ ] The trio's manifest and Fighter Declarations compile the `$0370` intros to `$E001` for Guile +10 once after display step 0, `$E002` for Dhalsim +8 once on display step 1 using all 71 pages from one sample, and `$E003` for Chun-Li +9 once at her existing intro timing. Dhalsim's former step-6 continuation is removed.
- [ ] Candidate preparation retires the Route B voice installer from the trio pipeline and generates its private `route-f.bin` from the verified Donor Game dumps. Repeated builds produce identical packs. The CLI proof verifies the stock SHA-256 digests of the Base Game V1, V2 and M1 and a byte-for-byte stock match for the 68000 sound table at `$016CC2`.
- [ ] Full native replays through the normal menu show each Route F ID firing once at its expected frame and for the active side during the `$0C0`/`$0370` intro and finishing cleanly. Every stock YM2610 key-on, including music, menu cues and `ROUND 1`, `READY`, `GO`, matches the unvoiced control frame for frame, with zero Route B key-ons. The mixed WAV shows a centered, non-silent Route F contribution without wraparound.
- [ ] Order Select leader assignment, HUD name plates, reserve standby and jump-out, and release from `$0C0` to `$000` on `GO` pass the existing Pre-fight & Intro checks.
- [ ] Update the Fighter Declarations, Pre-fight & Intro Stage Playbook and workspace skill for Route F and the trio's Route B retirement. Publish the candidate path internally and provide instructions to reach each intro. Repoint `Jogar-Ensaio.cmd` after the automated checks pass when the parallel-work protocol permits it, and smoke-test startup. If repointing is held by another ticket, record the condition and the working private candidate path for the handoff. Record T/E/R/I in the closing resolution and the stage-counts ledger.

_PT-BR_

- [ ] O manifesto e as Declarações de Lutador do trio compilam as intros `$0370` com `$E001` para Guile +10 uma vez após o passo de exibição 0, `$E002` para Dhalsim +8 uma vez no passo de exibição 1 com as 71 páginas em uma única amostra e `$E003` para Chun-Li +9 uma vez no momento já usado na intro dela. A antiga continuação do Dhalsim no passo 6 é removida.
- [ ] A preparação aposenta o instalador de vozes da Rota B no pipeline do trio e gera o `route-f.bin` privado a partir dos dumps verificados do Jogo doador. Compilações repetidas geram pacotes idênticos. A prova pela CLI confere os hashes SHA-256 originais de V1, V2 e M1 do Jogo base e a igualdade byte a byte da tabela de som do 68000 em `$016CC2` com a original.
- [ ] Replays completos no player nativo, pelo menu normal, mostram cada ID da Rota F disparando uma vez no quadro esperado e no lado ativo durante a intro `$0C0`/`$0370`, com fim normal. Todos os disparos originais do YM2610, incluindo música, sons de menu e `ROUND 1`, `READY`, `GO`, coincidem quadro a quadro com a versão de controle sem vozes importadas, com zero disparos da Rota B. O WAV mixado comprova contribuição centralizada e audível da Rota F, sem estouro numérico.
- [ ] A atribuição de líder na Seleção de Ordem, as placas de nome no HUD, a espera e a saída em salto dos reservas e a liberação de `$0C0` para `$000` no `GO` passam nas verificações existentes de Pré-luta e Intro.
- [ ] Atualizar as Declarações de Lutador, o Roteiro da etapa de Pré-luta e Intro e a skill da etapa para documentar a Rota F e a aposentadoria da Rota B no trio. Registrar o caminho do candidato e como chegar a cada intro. Reapontar `Jogar-Ensaio.cmd` após a aprovação nos testes automáticos, quando o protocolo de trabalho paralelo permitir, e verificar que o candidato abre. Se outro ticket estiver usando o recurso necessário para reapontar, registrar a condição e o caminho privado do candidato funcional para a passagem ao dono. Registrar T/E/R/I na resolução de fechamento e no registro de contagens da etapa.
