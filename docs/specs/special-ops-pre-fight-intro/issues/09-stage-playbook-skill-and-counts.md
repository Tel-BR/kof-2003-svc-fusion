---
title: "Stage Playbook, Stage Skill and Stage Counts"
triage: ready-for-agent
status: closed
assignee: claude
touches: [docs]
---

# 09 Stage Playbook, Stage Skill and Stage Counts

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CANONICAL STANDARDS ONLY**
> The Playbook (`docs/playbooks/pre-fight-intro.md`) and Stage Skill (`.agents/skills/import-stage-pre-fight-intro/SKILL.md`) must document exclusively the clean ADR 0005 pattern. All metrics must be accurately recorded in both this ticket and the central ledger.

## What to build

Produce the canonical Stage Playbook documenting the repeatable pre-fight and intro import pattern at `docs/playbooks/pre-fight-intro.md` (6 canonical sections). Author the lean Stage Skill at `.agents/skills/import-stage-pre-fight-intro/SKILL.md` (3 sections, progressive disclosure). Update the central stage count tracking table at `docs/playbooks/stage-counts.md`, recording the metrics (tests written, edits after first green, owner rejections, facts inferred) across the three fighters for Stage 2. Update the Special Operations trio map (`docs/wayfinder/special-ops-trio/map.md`) marking Stage 2 complete.

_PT-BR: Produzir o Roteiro da etapa canônico documentando o padrão repetível de pré-luta e intro em `docs/playbooks/pre-fight-intro.md` (6 seções canônicas). Criar a Skill da etapa em `.agents/skills/import-stage-pre-fight-intro/SKILL.md` (3 seções com revelação progressiva). Atualizar a tabela central de contagens em `docs/playbooks/stage-counts.md`, registrando as métricas (testes escritos, edições após primeiro verde, reprovações, inferências) para os três lutadores na Etapa 2. Atualizar o mapa do trio Operações Especiais (`docs/wayfinder/special-ops-trio/map.md`) marcando a Etapa 2 como concluída._

## Blocked by

- [08 Automated visual proof battery, candidate build and Rehearsal shortcut](08-visual-proof-candidate-and-rehearsal.md)

## Acceptance criteria

- [x] Stage Playbook authored at `docs/playbooks/pre-fight-intro.md` with all 6 sections (Stage Overview & Done Criteria, Stage Tools, Red/Green Test Battery, Step-by-Step Procedure, Owner Proof, Fighter Declaration Schema).
- [x] Stage Skill authored at `.agents/skills/import-stage-pre-fight-intro/SKILL.md` with progressive disclosure and clickable `file://` links.
- [x] Central stage counts table updated at `docs/playbooks/stage-counts.md` with Stage 2 metrics for Guile, Dhalsim, and Chun-Li.
- [x] Special Operations trio map (`docs/wayfinder/special-ops-trio/map.md`) updated marking pre-fight & intro stage complete.

_PT-BR:_

- _[x] Roteiro da etapa escrito em `docs/playbooks/pre-fight-intro.md` com as 6 seções canônicas._
- _[x] Skill da etapa criada em `.agents/skills/import-stage-pre-fight-intro/SKILL.md` com revelação progressiva e links clicáveis `file://`._
- _[x] Tabela central de contagens atualizada em `docs/playbooks/stage-counts.md` com as métricas da Etapa 2 para Guile, Dhalsim e Chun-Li._
- _[x] Mapa do trio Operações Especiais (`docs/wayfinder/special-ops-trio/map.md`) atualizado marcando a etapa de pré-luta e intro como concluída._

## Resolution / Resolução

Claimed by `claude` after `--agora` reported `LIVRE`. Delivered:
- the [six-section playbook](../../../playbooks/pre-fight-intro.md);
- the [stage skill](../../../../.agents/skills/import-stage-pre-fight-intro/SKILL.md), with frontmatter, Operational Procedure and Context Pointers using clickable `file://` links;
- the [closing ledger](../../../playbooks/stage-counts.md#pre-fight--intro-closing-ledger-2026-11-30--registro-de-fechamento-da-pré-luta-e-intro), with an updated matrix;
- the map entry.

The playbook documents only the clean path, which is per-fighter declarations, the HUD on the approved Selection, `match_install.py --round-intro` and `intro_voice.py`. It lists the corrected facts from tickets 01–14 and bans the legacy chain, M1 rows `$00/$01/$03`, step-0 voice triggers and forced-swap evidence. No tool, ROM or candidate changed.

**Counts (Stage 2, T/E/R/I):**
- Guile ≥21 / ≥1 / ≥1 / ≥0;
- Dhalsim 14 / 3 / 2 / 0;
- Chun-Li 3 / 0 / 0 / 0;
- round ≥73 / ≥18 / ≥3 / ≥1, with shared work counted once.

Tickets 12, 14, the frame-bank extension, the composition spec and the final ticket 08 slice recorded no counts, so the totals are lower bounds. Chun-Li's counts, previously only in the ledger, are now mirrored in ticket 06. This closure counts one inference: the proof runner no longer checks the leader combat flag (`+$15D` bit 3) at runtime.

**Finding at closure:** inspecting the published proofs of `cand-intro` showed that `match-hud-plates.png` has no HUD in any panel. The `cand-recovered` capture after `GO` does show the HUD. The owner confirmed on 2026-11-30, through the interactive question, that the plates appear when playing the current `Jogar-Ensaio.cmd`. The defect therefore lies in the capture frame. It is tracked, together with the dropped leader-flag check, in [ticket 15](15-capture-hud-proof-after-the-hud-appears.md). Order Select and the intro panels show the trio as expected. The intro panel is 38 frames into `$0C0`, with the reserves still standing beside the leader.

**Validation:** relative and `file://` links and anchors resolve. The playbook has six sections and the skill has its three parts. The tool `--help` output matches the documented arguments. The focused battery collects 142 cases. On this Linux check host it passed except the HUD draw case, which needs the Windows clang toolchain. The runtime replays need the native Windows player and were not run here.

_PT-BR:_

_Claim de `claude` depois de o `--agora` indicar `LIVRE`. Entregues:_
- _roteiro de seis seções;_
- _skill da etapa com links `file://`;_
- _registro de fechamento com a matriz atualizada;_
- _entrada no mapa._

_O roteiro documenta só o caminho limpo, lista os fatos corrigidos nos tickets 01–14 e proíbe a cadeia legada, as linhas `$00/$01/$03` da M1, o disparo de voz no passo 0 e as trocas forçadas como prova. Nenhuma ferramenta, ROM ou candidato foi alterado._

_**Contagens (T/E/R/I):**_
- _Guile ≥21/≥1/≥1/≥0;_
- _Dhalsim 14/3/2/0;_
- _Chun-Li 3/0/0/0;_
- _rodada ≥73/≥18/≥3/≥1, com o trabalho compartilhado contado uma vez._

_Os tickets sem contagens registradas tornam os totais valores mínimos. As contagens da Chun-Li, antes só no livro-caixa, foram espelhadas no ticket 06. O fechamento conta uma inferência: o executor de provas não confere mais a flag de líder em execução._

_**Achado no fechamento:** o `match-hud-plates.png` do `cand-intro` não mostra o placar em nenhum painel. No `cand-recovered`, o placar aparece depois do `GO`. O dono confirmou em 30/11/2026 que as placas aparecem jogando o Ensaio atual, então o defeito está no quadro capturado. A correção, junto com a verificação da flag de líder, fica no ticket 15._

_**Validação:** links e âncoras conferidos, seis seções no roteiro e três partes na skill, argumentos de `--help` conferidos. A bateria focada reúne 142 casos; neste host Linux só falhou o caso de desenho do HUD, que exige o clang do Windows. Os replays nativos exigem o player do Windows e não rodaram aqui._

**Review (`/code-review`, two axes):**
- **Standards:** no hard violations. The Portuguese text now carries the omitted Rehearsal rule, the slot-1 wording, the two player builds, the placements and the reasons for each ban. Ledger rows are bilingual, and `n/a` replaces the overloaded dash. The map line follows the tracker format.
- **Spec:** ledger sources are corrected. Guile's animation row and ticket 07 now cite the dated ledger sections that carry them, and the ticket 02 partial R and the final ticket 08 slice are `?`. The playbook no longer claims a 58-page free run. It marks the leader flag as statically verified only.
- **Accepted:** the CLI chain stays labelled as unexecuted. Ticket 15 is kept by owner decision. The map records the stage as implemented with its open items (ticket 15, the in-game check of Dhalsim's voice and the teammates' jump-out, Guile's declaration refresh) instead of claiming every Done item.

_PT-BR: A revisão em dois eixos não achou violações graves de padrão. O português recebeu o que faltava, as linhas do livro-caixa ficaram bilíngues e `n/a` substituiu o travessão. No eixo da spec, as fontes das contagens foram corrigidas e o roteiro deixou de afirmar um trecho livre de 58 páginas e marca a flag de líder como só verificada estaticamente. Ficam aceitos a cadeia da CLI marcada como não executada e o ticket 15. O mapa registra a etapa como implementada, com as pendências listadas._
