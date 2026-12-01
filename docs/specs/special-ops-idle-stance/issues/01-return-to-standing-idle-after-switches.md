---
title: "Return to Standing Idle after unilateral and simultaneous normal switches"
triage: ready-for-agent
status: closed
assignee: claude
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

- [x] All six unilateral normal switches across the trio return each incoming fighter to the right facing and a stable, repeating Standing Idle (`$000`).
- [x] The recorded simultaneous normal switch sequence returns every incoming fighter on both P1 and P2 — including Chun-Li on P1 and Dhalsim on P2 after the second simultaneous switch — to a repeating Standing Idle without stalling in standing-turn action `$036`.
- [x] Automated native-replay tests verify incoming fighter identity, facing, return timing in game ticks, and repeating Standing Idle, and fail if a turn action persists until the next input.
- [x] Existing selection and round-entrance regressions remain green, and deterministic preparation produces identical hashes across repeated runs.
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] Todas as seis trocas normais unilaterais do trio levam o lutador que entra à orientação correta e a uma Postura Parada (`$000`) estável e repetitiva._
- _[x] A sequência gravada de trocas normais simultâneas leva todo lutador que entra no J1 e no J2 — incluindo Chun-Li no J1 e Dhalsim no J2 após a segunda troca simultânea — de volta a uma Postura Parada repetitiva, sem travar na ação de virar `$036`._
- _[x] Os testes automatizados em replay nativo conferem identidade do lutador que entra, orientação, tempo de retorno em ticks e ciclo contínuo de Postura Parada, falhando se a ação de virar persistir até o próximo comando._
- _[x] As regressões de seleção e entrada de round continuam verdes, e duas preparações repetidas geram os mesmos hashes._
- _[x] Nenhum dado dos jogos ou ativo derivado é versionado fora de `private/`._

## Resolution / Resolução

### English

**Root cause.** The incoming fighter keeps the horizontal speed of the tag-in leap when it lands: probes on the stalled objects showed `vel_x` still at `$00140000` after landing. The imported posture scripts never zeroed it. After the second simultaneous switch the fighter drifted past the opponent, the native idle handler (`$02580A`) turned it around (`$036`), the drift carried it back, and it turned again, every 20 ticks, until the next input (522 ticks for Chun-Li on P1, 546 for Dhalsim on P2). The turn itself finished normally each time; holding or looping its last step made no difference.

**Fix.** Every stationary action (`$000`, `$033`, `$034`, `$035`, `$036`, `$037`) and the landing (`$064`) now starts with step command `$02`, which zeroes velocity and acceleration (`kof_compiler.STATIONARY_ACTIONS`, used by `round_fighter.round_tables` and the universal compile). The approved tag choreography (`$060`–`$063`, `$382`, `$383`) is unchanged and a test pins that. Turn actions are also one-shot (they hold on the last step), and Crouch Idle's turn now uses its own donor animation.

**Proof.** `match/idle_proof.py` replays the recorded switch run natively on a private candidate, once with both players switching, once with each alone, probes every fighter object, and fails when an incoming fighter is not the expected one, does not reach Standing Idle within 60 ticks, does not repeat it for two cycles, faces away from the opponent, turns more than once or for more than 30 ticks, or is still turning when the segment ends. Without the fix it reports the 522- and 546-tick stalls; with it all 16 incoming fighters (4 per case, 4 cases) reach a repeating Standing Idle 21 ticks after becoming active, facing the opponent, with no turn. `trio_candidate.py` rebuilds the candidate from the working tree; the test prepares it twice and requires identical ROM hashes. The recorded inputs are `match/scripts/trio-switches.txt` (inputs only). Run it with `py -3 -m match.idle_proof PLAYER ROMS OUT`, or `python -m pytest tools/kof2003/match/tests/test_idle_proof.py`. Everything stays under `private/`. Full suite: 576 passed, 13 skipped.

Guile's idle cycle (4 poses, 20 ticks, against the donor's 8 poses, 40 ticks) is ticket 02; the proof reports each fighter's measured period so that ticket can tighten it.

### Português (Brasil)

**Causa.** O lutador que entra mantém a velocidade horizontal do salto de troca ao pousar: a sonda nos objetos travados mostrou `vel_x` ainda em `$00140000` depois do pouso, e os scripts importados de postura nunca a zeravam. Após a segunda troca simultânea o lutador atravessava o oponente, o handler nativo da postura parada (`$02580A`) o virava (`$036`), a velocidade o levava de volta e ele virava de novo, a cada 20 ticks, até o próximo comando (522 ticks para a Chun-Li no J1, 546 para o Dhalsim no J2). A virada em si terminava normalmente; segurar ou repetir o último passo não mudava nada.

**Correção.** Toda ação parada (`$000`, `$033`, `$034`, `$035`, `$036`, `$037`) e o pouso (`$064`) agora começa com o comando de passo `$02`, que zera velocidade e aceleração (`kof_compiler.STATIONARY_ACTIONS`, usado em `round_fighter.round_tables` e na compilação universal). A coreografia de troca aprovada (`$060`–`$063`, `$382`, `$383`) não muda, e um teste garante isso. As viradas também são de execução única (seguram no último passo) e a virada agachada passa a usar a própria animação do doador.

**Prova.** `match/idle_proof.py` repete a sequência gravada de trocas em replay nativo sobre um candidato privado, uma vez com os dois jogadores trocando e uma vez com cada um sozinho, sonda todos os objetos de lutador e falha quando o lutador que entra não é o esperado, não chega à Postura Parada em 60 ticks, não a repete por dois ciclos, fica de costas para o oponente, vira mais de uma vez ou por mais de 30 ticks, ou ainda está virando quando o trecho termina. Sem a correção ele reporta os travamentos de 522 e 546 ticks; com ela os 16 lutadores que entram (4 por caso, 4 casos) chegam a uma Postura Parada repetitiva 21 ticks depois de ficarem ativos, virados para o oponente e sem virada. O `trio_candidate.py` refaz o candidato a partir da árvore de trabalho; o teste o prepara duas vezes e exige hashes de ROM idênticos. As entradas gravadas ficam em `match/scripts/trio-switches.txt` (só comandos, sem dados dos jogos). Rode com `py -3 -m match.idle_proof PLAYER ROMS SAIDA` ou `python -m pytest tools/kof2003/match/tests/test_idle_proof.py`. Tudo fica em `private/`. Suíte completa: 576 passaram, 13 pulados.

O ciclo do Guile (4 poses, 20 ticks, contra as 8 poses e 40 ticks do doador) é o ticket 02; a prova reporta o período medido de cada lutador para esse ticket poder apertá-lo.
