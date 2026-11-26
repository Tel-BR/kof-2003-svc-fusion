---
title: "Guile ($30) authentic round intro animation and safe VROM voice"
triage: ready-for-agent
status: open
---

# 04 Guile ($30) authentic round intro animation and safe VROM voice

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CLEAN PER-ID ADDED SPACE DATA**
> Guile's intro animation step scripts and sprite frames must reside in Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 expansions). Voice sample must be allocated strictly within the 131 pages reserved for the trio in safe Route B VROM space.

## What to build

Implement Guile's (`$30`) authentic SVC round entrance sequence (`action D0 = $0370`, SVC animation 348: adjusts sunglasses, draws comb, combs hair, pockets comb). Install step scripts and sprite frames into Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 table expansions). Map rival scanner tables (`$052C00` and `$052D00`) to generic intro `action $0370`. Allocate safe VROM Route B pages for Guile's round-start voice line (+10) and trigger it via animation step script opcode `0xFC` (`0x00737A`) at the authentic animation frame. Update `docs/fighters/guile.md`.

_PT-BR: Implementar a sequência autêntica de entrada de round do Guile (`$30`) (`action D0 = $0370`, animação 348 do SVC: ajeita óculos escuros, saca o pente, penteia o cabelo e guarda o pente). Instalar os scripts de passos e quadros de sprite no Espaço Acrescentado (`$80000+` no Conjunto Gráfico, expansões de tabelas dos Bancos 1 e 2). Mapear as tabelas de varredura de rivais (`$052C00` e `$052D00`) para a intro genérica `action $0370`. Alocar páginas seguras da Rota B na VROM para a fala de início de round do Guile (+10) e dispará-la pelo opcode de script de animação `0xFC` (`0x00737A`) no quadro de animação autêntico. Atualizar `docs/fighters/guile.md`._

## Blocked by

- [03 Match object allocation and standby teammate lifecycle](03-match-object-allocation-and-standby-setup.md)

## Acceptance criteria

- [x] Guile `action $0370` step script and sprite frame descriptors installed in Added Space without colliding with existing entries.
- [x] Round 1 rival scanning tables (`$052C00`/`$052D00`) dispatch Guile to `action $0370` across all opponent pairings.
- [x] Guile round-start voice sample (+10) installed strictly within the allocated Route B safe VROM pages.
- [x] M1 sound descriptors and 68000 sound command words configured and triggered via opcode `0xFC` in the step script.
- [x] `docs/fighters/guile.md` updated with pre-fight and intro technical declarations.
- [x] Static ROM and animation script unit tests pass with zero regressions.

- [ ] Playable runtime verification of Guile round intro animation and voice in unified candidate.

_PT-BR:_

- _[x] Script de passos de `action $0370` e descritores de quadros de sprite do Guile instalados no Espaço Acrescentado sem colidir com dados existentes._
- _[x] Tabelas de varredura de rivais da 1ª rodada (`$052C00`/`$052D00`) despacham Guile para `action $0370` em todas as combinações de adversários._
- _[x] Amostra de voz de início de round do Guile (+10) instalada estritamente nas páginas seguras alocadas da Rota B na VROM._
- _[x] Descritores de som no M1 e palavras de comando de som no 68000 configurados e acionados via opcode `0xFC` no script de passos._
- _[x] `docs/fighters/guile.md` atualizado com as declarações técnicas de pré-luta e intro._
- _[x] Testes unitários estáticos de ROM e scripts de animação passam com zero regressões._
- _[ ] Verificação jogável em execução da animação e voz de intro do Guile em candidato unificado._

## Comments

- 2026-11-26 — **Reopened by owner instruction.** The ticket was closed prematurely based solely on static unit tests (`test_guile_intro_animation_voice.py`). Guile was never installed in a unified playable ROM candidate; playtesting `Jogar-Ensaio.cmd` ran `cand-selection`, where Guile was unmapped in combat (resulting in black silhouette and Ash fallback voice). The ticket remains open until Guile's intro animation and voice are verified in runtime within a unified candidate.

_PT-BR: **Reaberto por instrução do dono.** O ticket foi fechado prematuramente com base apenas em testes unitários estáticos (`test_guile_intro_animation_voice.py`). O Guile nunca foi instalado em uma ROM candidata jogável unificada; o teste prático de `Jogar-Ensaio.cmd` abria o `cand-selection`, onde o Guile não estava mapeado na luta (gerando vulto preto e voz padrão do Ash). O ticket permanece aberto até a animação e voz de intro do Guile serem verificadas em execução dentro de um candidato unificado._

- 2026-11-26 — **Existing candidate audit.** The round director's preflight reports a missing frame bank for slot `$30` in `cand-selection`, `cand-intro`, and `cand-intro-t07`. The M1 and V2 files in both intro candidates match the selection candidate's files. The root Rehearsal shortcut points to `cand-intro-t07`. Three Guile tests using constants or synthetic inputs and six round director unit tests passed. The four runtime replay cases were skipped because no replay candidate was configured. Playable verification of Guile's animation and voice remains open.

_PT-BR: **Conferência dos candidatos existentes.** A checagem do controlador de round aponta ausência de banco de quadros para o slot `$30` em `cand-selection`, `cand-intro` e `cand-intro-t07`. Os arquivos M1 e V2 dos dois candidatos de intro são idênticos aos do candidato de seleção. O atalho do Ensaio na raiz aponta para `cand-intro-t07`. Passaram três testes do Guile com constantes ou dados sintéticos e seis testes unitários do controlador de round. Os quatro casos de replay foram pulados porque nenhum candidato foi configurado para o replay. A verificação jogável da animação e da voz do Guile segue aberta._

- 2026-11-26 — **Guile-only proof candidate `cand-guile`.** Built under `private/work/special-ops-trio/cand-guile/` with the `cand-intro` recipe for ID `$30` (SVC table 19, frame bank at file `$700000`). Then it registers `$30` with the round director (ticket 07) and installs the three Guile voices with `patch_voice_sample.py`. The compiler placed 444 poses (18,778 bytes) and 158 actions (1,062 steps, 28,454 bytes) and mapped the rival scanner tables to action `$0370`. The final held pose check passed. The single-fighter runtime replay (`KOF_ROUND_INTRO_FIGHTER=0x30`, force `-1:0x30@300`) passed. `Jogar-Ensaio.cmd` now opens `cand-guile` and passed `-Smoke`. The trio is not on the selection grid in this candidate. The first fighter picked is swapped for Guile in the match. Pending: owner check of the intro animation and voice.

_PT-BR: **Candidato de prova só do Guile, `cand-guile`.** Montado em `private/work/special-ops-trio/cand-guile/` com a receita do `cand-intro` para o ID `$30` (tabela 19 do SVC, banco de quadros no arquivo em `$700000`). Depois ele registra o `$30` no controlador de round (ticket 07) e instala as três vozes do Guile com `patch_voice_sample.py`. O compilador colocou 444 poses (18.778 bytes) e 158 ações (1.062 passos, 28.454 bytes) e mapeou as tabelas de varredura de rivais para a ação `$0370`. A verificação da pose final sustentada passou. O replay em execução de um lutador (`KOF_ROUND_INTRO_FIGHTER=0x30`, troca `-1:0x30@300`) passou. O `Jogar-Ensaio.cmd` agora abre o `cand-guile` e passou no `-Smoke`. O trio não aparece na grade de seleção deste candidato. O primeiro lutador escolhido é trocado pelo Guile na luta. Pendente: conferência do dono da animação e da voz da intro._
