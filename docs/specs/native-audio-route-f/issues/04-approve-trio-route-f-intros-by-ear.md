---
title: "Approve the trio’s Route F intros by ear"
triage: ready-for-human
status: closed
touches: [rehearsal, docs]
---

# 04 Approve the trio’s Route F intros by ear

[Parent specification](../spec.md)

## What to build

Listen to all three migrated voices in the verified cumulative Rehearsal reached through `Jogar-Ensaio.cmd`. Record the owner's decision before using this candidate as the starting point for the Standing Idle Import Stage.

_PT-BR: Ouvir as três vozes migradas no Ensaio cumulativo verificado, aberto por `Jogar-Ensaio.cmd`. Registrar a decisão do dono antes de usar esse candidato como ponto de partida para a Etapa de Importação de Postura Parada._

For the verified normal-menu replays, listen for the stage music and the
stock `READY` and `GO` calls. The sound tagged `ROUND 1` in an older proof
came from the unregistered Chun-Li fallback intro and is absent from both
the current candidate and its unvoiced control. [Ticket 03's trace](03-migrate-trio-intros-and-restore-stock-audio.md#resolution--resolução)

_PT-BR: Nos replays verificados pelo menu normal, confira a música do
cenário e as chamadas originais `READY` e `GO`. O som rotulado como
`ROUND 1` numa prova antiga vinha da intro provisória da Chun-Li antes do
registro. Ele não aparece no candidato atual nem no controle sem vozes.
Veja a prova do ticket 03 indicada acima._

## Blocked by

- [03 Migrate the trio intros and restore stock Base Game audio](03-migrate-trio-intros-and-restore-stock-audio.md)

## Acceptance criteria

- [x] The shortcut opens the exact candidate with green automated proofs. If repointing was deferred, update it when the parallel-work protocol permits and verify startup before the ear test.
- [x] In normal-menu matches, the owner hears Guile's voice during his entrance, Dhalsim's whole chant in one continuous playback and Chun-Li's voice during her salute. The owner confirms timing, timbre and relative volume against the stage music and the announcer calls produced by the stock match flow.
- [x] Record the candidate identifier and the owner's decision for all three fighters. If sound requires adjustment, record what the owner heard, rerun the affected automated proofs after any tuning and obtain a fresh ear check. Close only after all three are approved. Record T/E/R/I in the closing resolution and the stage-counts ledger.

_PT-BR_

- [x] O atalho abre o mesmo candidato aprovado nas verificações automáticas. Se a troca de destino foi adiada, reapontar quando o protocolo de trabalho paralelo permitir e verificar a abertura antes do teste de ouvido.
- [x] Em partidas iniciadas pelo menu normal, o dono ouve a voz do Guile durante sua entrada, o cântico inteiro do Dhalsim em uma única reprodução contínua e a voz da Chun-Li durante a saudação. O dono confirma o momento, o timbre e o volume relativo à música do cenário e às chamadas do locutor que saem no fluxo original da partida.
- [x] Registrar o identificador do candidato e a decisão do dono para os três lutadores. Se o som precisar de ajuste, registrar o que o dono ouviu, repetir as verificações automáticas afetadas após o ajuste e obter novo teste de ouvido. Fechar após a aprovação dos três. Registrar T/E/R/I na resolução de fechamento e no registro de contagens da etapa.

## Resolution / Resolução

On 2026-12-01 the owner approved the Route F intros for Guile, Dhalsim
and Chun-Li as a group in `cand-route-f`. The owner described the result
as perfect and said the alternate path was imperceptible. No audio tuning
was requested. `Jogar-Ensaio.cmd -Smoke` returned 0 for the candidate
from [ticket 03](03-migrate-trio-intros-and-restore-stock-audio.md#resolution--resolução).
Its pack SHA-256 still matches
`9076871beac3547a4274ead1db884e119908ec5eddd86dc765ab37f8d3f5ef6d`.
This is the approved audio baseline for the Standing Idle stage.

**T=0, E=0, R=0, I=0.** The ear test accepted the existing candidate
and reused the verified build and automated evidence from ticket 03.

_PT-BR_

Em 01/12/2026, o dono aprovou em conjunto as intros pela Rota F de Guile,
Dhalsim e Chun-Li no `cand-route-f`. Nas palavras dele, “está perfeito, nem parece que é
uma rota alternativa”. A aprovação veio sem pedido de ajuste. O
`Jogar-Ensaio.cmd -Smoke` retornou 0 para o candidato comprovado no ticket 03. O hash do pacote corresponde ao registrado acima. O candidato
é a base de áudio aprovada para a etapa de Postura Parada.

**T=0, E=0, R=0, I=0.** O teste de ouvido aprovou o candidato existente
e reaproveitou o build e as provas automáticas do ticket 03.
