---
title: "Return to Standing Idle after unilateral and simultaneous normal switches"
triage: ready-for-agent
status: open
touches: [import-tools]
---

# 01 Return to Standing Idle after unilateral and simultaneous normal switches

[Parent specification](../spec.md)

## What to build

Starting from the approved `cand-intro` baseline, ensure that every incoming Imported Character (Guile `$30`, Dhalsim `$31`, Chun-Li `$32`) finishes its entry and facing transition and settles into a stable, repeating Standing Idle (`$000`) after a normal team switch — both when one side switches at a time and when both players switch simultaneously. Resolve the stalled standing-turn action (`$036`) that currently holds incoming fighters (Chun-Li on P1 and Dhalsim on P2) until the next switch input after the second simultaneous switch.

Deliver automated native-replay verification covering all unilateral normal switches and the recorded simultaneous switch sequence. Anchor each check to the incoming fighter, allow its entry and facing transition to complete, assert the active fighter's identity, facing, and return to a repeating Standing Idle, track return timing in game ticks, and fail whenever a turn action persists until the next input. Keep all ROMs, captures, and derived data under `private/` and stay template-free (ADR 0005).

_PT-BR: Partindo do `cand-intro` aprovado, garantir que todo Personagem Importado que entra (Guile `$30`, Dhalsim `$31`, Chun-Li `$32`) conclua a entrada e a virada para o oponente e retome uma Postura Parada (`$000`) estável e repetitiva após uma troca normal — tanto nas trocas de um lado por vez quanto na troca simultânea. Corrigir o travamento na ação de virar em pé (`$036`) que hoje segura os lutadores que entram (Chun-Li no J1 e Dhalsim no J2) até o próximo comando de troca após a segunda troca simultânea._

_Entregar a verificação automatizada em replay nativo cobrindo todas as trocas normais unilaterais e a sequência gravada de trocas simultâneas. Ancorar cada checagem no lutador que entra, permitir que a entrada e a virada terminem, validar identidade, orientação e retorno a uma Postura Parada em ciclo contínuo, registrar o tempo de retorno em ticks do jogo e falhar sempre que a ação de virar persistir até a próxima entrada. Manter ROMs, capturas e dados derivados sob `private/` e sem Lutador-molde (ADR 0005)._

## Blocked by

None (can start immediately).

## Acceptance criteria

- [ ] All six unilateral normal switches across the trio return each incoming fighter to the right facing and a stable, repeating Standing Idle (`$000`).
- [ ] The recorded simultaneous normal switch sequence returns every incoming fighter on both P1 and P2 — including Chun-Li on P1 and Dhalsim on P2 after the second simultaneous switch — to a repeating Standing Idle without stalling in standing-turn action `$036`.
- [ ] Automated native-replay tests verify incoming fighter identity, facing, return timing in game ticks, and repeating Standing Idle, and fail if a turn action persists until the next input.
- [ ] Existing selection and round-entrance regressions remain green, and deterministic preparation produces identical hashes across repeated runs.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Todas as seis trocas normais unilaterais do trio levam o lutador que entra à orientação correta e a uma Postura Parada (`$000`) estável e repetitiva._
- _[ ] A sequência gravada de trocas normais simultâneas leva todo lutador que entra no J1 e no J2 — incluindo Chun-Li no J1 e Dhalsim no J2 após a segunda troca simultânea — de volta a uma Postura Parada repetitiva, sem travar na ação de virar `$036`._
- _[ ] Os testes automatizados em replay nativo conferem identidade do lutador que entra, orientação, tempo de retorno em ticks e ciclo contínuo de Postura Parada, falhando se a ação de virar persistir até o próximo comando._
- _[ ] As regressões de seleção e entrada de round continuam verdes, e duas preparações repetidas geram os mesmos hashes._
- _[ ] Nenhum dado dos jogos ou ativo derivado é versionado fora de `private/`._
