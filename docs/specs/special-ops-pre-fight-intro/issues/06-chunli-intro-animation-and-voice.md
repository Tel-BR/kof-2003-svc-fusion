---
title: "Chun-Li ($32) authentic round intro animation and safe VROM voice"
triage: ready-for-agent
status: closed
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 06 Chun-Li ($32) authentic round intro animation and safe VROM voice

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CLEAN PER-ID ADDED SPACE DATA**
> Chun-Li's intro animation step scripts and sprite frames must reside in Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 expansions). Voice sample must be allocated strictly within the 131 pages reserved for the trio in safe Route B VROM space.

## What to build

Implement Chun-Li's (`$32`) authentic SVC round entrance sequence (`action D0 = $0370`, SVC animation 352: martial arts palm/fist salute, stepping into fighting stance). Install step scripts and sprite frames into Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 table expansions). Map rival scanner tables (`$052C00` and `$052D00`) to generic intro `action $0370`. Allocate safe VROM Route B pages for Chun-Li's intro voice line (+9) and trigger it via animation step script opcode `0xFC` (`0x00737A`) at the authentic animation frame. Update `docs/fighters/chunli.md`.

_PT-BR: Implementar a sequência autêntica de entrada de round da Chun-Li (`$32`) (`action D0 = $0370`, animação 352 do SVC: saudação marcial de punho e palma aberta, entrando em postura de luta). Instalar os scripts de passos e quadros de sprite no Espaço Acrescentado (`$80000+` no Conjunto Gráfico, expansões de tabelas dos Bancos 1 e 2). Mapear as tabelas de varredura de rivais (`$052C00` e `$052D00`) para a intro genérica `action $0370`. Alocar páginas seguras da Rota B na VROM para a fala de introdução da Chun-Li (+9) e dispará-la pelo opcode de script de animação `0xFC` (`0x00737A`) no quadro de animação autêntico. Atualizar `docs/fighters/chunli.md`._

## Blocked by

- [03 Match object allocation and standby teammate lifecycle](03-match-object-allocation-and-standby-setup.md)

## Acceptance criteria

- [x] Chun-Li `action $0370` step script and sprite frame descriptors installed in Added Space without colliding with existing entries.
- [x] Round 1 rival scanning tables (`$052C00`/`$052D00`) dispatch Chun-Li to `action $0370` across all opponent pairings.
- [x] Chun-Li intro voice sample (+9) installed strictly within the allocated Route B safe VROM pages.
- [x] M1 sound descriptors and 68000 sound command words configured and triggered via opcode `0xFC` in the step script.
- [x] `docs/fighters/chunli.md` updated with pre-fight and intro technical declarations.
- [x] Static ROM and animation script unit tests pass with zero regressions.

_PT-BR:_

- _[x] Script de passos de `action $0370` e descritores de quadros de sprite da Chun-Li instalados no Espaço Acrescentado sem colidir com dados existentes._
- _[x] Tabelas de varredura de rivais da 1ª rodada (`$052C00`/`$052D00`) despacham Chun-Li para `action $0370` em todas as combinações de adversários._
- _[x] Amostra de voz de introdução da Chun-Li (+9) instalada estritamente nas páginas seguras alocadas da Rota B na VROM._
- _[x] Descritores de som no M1 e palavras de comando de som no 68000 configurados e acionados via opcode `0xFC` no script de passos._
- _[x] `docs/fighters/chunli.md` atualizado com as declarações técnicas de pré-luta e intro._
- _[x] Testes unitários estáticos de ROM e scripts de animação passam com zero regressões._

## Comments

- 2026-11-26 — The frame relocation command can now add slot `$32` to an image with banks for slots `$30` and `$31`. It verifies the shared readers before extending the table and rejects an occupied slot or overlapping bank window. The CLI tests use synthetic frame data and compare the full image after the third installation to verify the first two banks are preserved. Chun-Li's animation, voice and playable integration remain pending.

_PT-BR: O comando de realocação de quadros agora consegue acrescentar o slot `$32` a uma imagem com bancos dos slots `$30` e `$31`. Ele confere os leitores compartilhados antes de estender a tabela e recusa slots ocupados ou janelas de banco sobrepostas. Os testes da linha de comando usam quadros sintéticos e comparam a imagem inteira após a terceira instalação para verificar que os dois primeiros bancos foram preservados. A animação, a voz e a integração jogável da Chun-Li seguem pendentes._

The next shared-table step is [`wire_slot_lookups.py`](../../../../tools/kof2003/import_slot/wire_slot_lookups.py). Its current command still expects the relocated rival tables to be empty and the imported slots to share the default entry. A second pass for a new slot needs to reuse the installed tables and preserve entries already assigned to other slots.

_PT-BR: A próxima etapa nas tabelas compartilhadas é `wire_slot_lookups.py`. O comando ainda exige tabelas de rivais realocadas vazias e entradas padrão nos slots de importação. Uma segunda execução para um novo slot precisa reaproveitar as tabelas instaladas e preservar as entradas já atribuídas._

- 2026-11-29 — **Intro voice confirmed by ear** (was INFERRED): the owner listened to WAVs decoded from SVC V1 (Guile +10 `0x52C900`, Dhalsim +8 `0x110700`, Chun-Li +9 `0x51BB00`) and confirmed all three are the right intro lines. When installing it, use `intro_voice.py` and avoid rows 0, 1 and 3 of the group ([ticket 04](04-guile-intro-animation-and-voice.md)).

_PT-BR: **Voz de intro confirmada de ouvido** (era INFERIDA): o dono ouviu os WAVs decodificados da V1 do SVC (Guile +10, Dhalsim +8, Chun-Li +9) e confirmou que as três são as falas de intro certas. Ao instalá-la, use o `intro_voice.py` e evite as linhas 0, 1 e 3 do grupo._

## Resolution / Resolução

The unified candidate `cand-chunli-intro` builds on the approved Selection, Guile voice and silent Dhalsim intro. The generic Match composer now relocates both rival tables and their four readers, preserving the original fighters. Chun-Li's declaration covers both SVC graphics pairs, the salute, standing stance and the +9 voice. The legacy template lookup command mentioned above is outside this build path. [Fighter declaration and build instructions](../../../fighters/chunli.md)

Two clean preparations produced the same 19 ROM hashes. In the normal-menu replay, P1 Chun-Li ran the salute on frames 4502–4664 and entered neutral on 4665. Eight distinct standing poses followed. The YM2610 played her sample once on frame 4532. Compared with the same trio with her trigger silenced, every other sample start and interruption matched. The three fighters passed the round-release replays. The grid, Order Select and leader-tag checks passed. The private receipt is `private/work/special-ops-trio/cand-chunli-intro/metadata.json`. The owner can check the result through `Jogar-Ensaio.cmd` by putting Chun-Li first in Order Select.

_O candidato integrado `cand-chunli-intro` reúne a Seleção aprovada, a voz do Guile, a intro silenciosa do Dhalsim e a saudação, postura de luta e voz +9 da Chun-Li. A montagem usa as duas tabelas de rivais realocadas, com os quatro leitores e as entradas dos lutadores originais preservados. Os gráficos da Chun-Li vêm de dois pares de chips do SVC._

_Duas montagens produziram os mesmos 19 hashes. Pelo menu normal, a Chun-Li fez a saudação nos quadros 4502–4664, entrou em neutro no 4665 e percorreu oito poses em pé. A fala tocou uma vez, no quadro 4532. Na comparação com a mesma montagem com o disparo dela silenciado, todos os demais inícios e interrupções de amostra coincidiram. Os três replays passaram pela liberação do round. Também passaram as conferências da grade, da ordem e das trocas de líder. Para conferir jogando, abra `Jogar-Ensaio.cmd` e confirme Chun-Li primeiro na ordem._

- [x] Owner playtest of the salute, voice and stance / Conferência do dono jogando da saudação, voz e postura.

- 2026-11-29 — **Closed: owner approved salute, voice and stance.** The owner played `cand-chunli-intro` through `Jogar-Ensaio.cmd` and confirmed that her intro animation, audio, and stance are perfect.

_PT-BR: **Fechado: saudação, voz e postura aprovadas pelo dono.** O dono jogou o `cand-chunli-intro` pelo `Jogar-Ensaio.cmd` e confirmou que a intro da Chun-Li está perfeita com áudio e stance._

- 2026-11-30 — **Counts mirrored from the stage ledger** ([ticket 09](09-stage-playbook-skill-and-counts.md)): T=3 (`test_chunli_round.py` 2, `test_intro_voice_runtime.py` 1), E=0, R=0, I=0. [Closing ledger](../../../playbooks/stage-counts.md#pre-fight--intro-closing-ledger-2026-11-30--registro-de-fechamento-da-pré-luta-e-intro) / _Contagens espelhadas do livro-caixa da etapa: T=3, E=0, R=0, I=0._
