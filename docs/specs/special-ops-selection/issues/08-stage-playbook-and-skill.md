---
title: "Stage Playbook, Stage Skill and Stage Counts"
triage: ready-for-agent
status: closed
assignee: codex
---

# 08 Stage Playbook, Stage Skill and Stage Counts

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CANONICAL STANDARDS ONLY**
> The Playbook (`docs/playbooks/selection.md`) and Stage Skill (`.agents/skills/import-stage-selection/SKILL.md`) must document exclusively the clean ADR 0005 pattern. All superseded prototype methods (`presentation_assets.py`, letter-splicing, template borrowing) must be recorded as banned anti-patterns. See [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md).

## What to build

Produce the canonical Stage Playbook documenting the repeatable selection pattern at `docs/playbooks/selection.md` (6 canonical sections), author the lean Stage Skill at `.agents/skills/import-stage-selection/SKILL.md` (3 sections, progressive disclosure), and initialize the central stage count tracking table at `docs/playbooks/stage-counts.md`, recording the metrics (tests written, edits after first green, owner rejections, facts inferred) across the three fighters of Round 1.

_PT-BR: Produzir o Roteiro da etapa canônico documentando o padrão repetível de seleção em `docs/playbooks/selection.md` (6 seções canônicas), criar a Skill da etapa em `.agents/skills/import-stage-selection/SKILL.md` (3 seções, revelação progressiva) e inicializar a tabela central de contagens em `docs/playbooks/stage-counts.md`, anotando as métricas (testes escritos, edições após primeiro verde, reprovações, inferências) para os três lutadores da 1ª rodada._

## Blocked by

- [07 Automated visual proof battery, candidate build and Rehearsal shortcut](07-visual-proof-and-candidate.md)

## Acceptance criteria

- [x] Stage Playbook authored at `docs/playbooks/selection.md` with all 6 sections (Stage Overview & Done Criteria, Stage Tools, Red/Green Test Battery, Step-by-Step Procedure, Owner Proof, Fighter Declaration Schema).
- [x] Stage Skill authored at `.agents/skills/import-stage-selection/SKILL.md` with progressive disclosure and clickable `file://` links.
- [x] Central stage counts table initialized at `docs/playbooks/stage-counts.md` with metrics for Guile, Dhalsim, and Chun-Li.
- [x] Special Operations trio map (`docs/wayfinder/special-ops-trio/map.md`) updated marking the selection stage complete.

_PT-BR:_

- _[x] Roteiro da etapa escrito em `docs/playbooks/selection.md` com as 6 seções canônicas._
- _[x] Skill da etapa criada em `.agents/skills/import-stage-selection/SKILL.md` com revelação progressiva e links clicáveis `file://`._
- _[x] Tabela central de contagens inicializada em `docs/playbooks/stage-counts.md` com as métricas de Guile, Dhalsim e Chun-Li._
- _[x] Mapa do trio Operações Especiais (`docs/wayfinder/special-ops-trio/map.md`) atualizado marcando a etapa de seleção como concluída._

## Resolution (2026-11-24)

Claimed by `codex` before authoring. Delivered the [six-section playbook](../../../playbooks/selection.md),
the lean workspace skill (frontmatter, Operational Procedure, Context Pointers)
and the [sourced stage ledger](../../../playbooks/stage-counts.md). The playbook
uses exclusively the clean ADR 0005 pipeline and explicitly bans the archived
prototype methods. It documents current owner-tuned crops, themed frames,
CLI chaining, real-ROM tests/idempotence, native rebuild prerequisites, screenshot
limitations and smoke plus visible-window verification. No candidate or runtime
code changed in this documentation task.

Declarations now distinguish current profiles from historical extraction values;
the integration record identifies the current candidate instead of its old path.
The map marks selection complete and points to all stage deliverables, while
retaining owner review of the newly authored documentation before the next stage.

Counts: Guile T=5/E=?/R≥1/I=1; Dhalsim T=5/E=?/R≥2/I=1;
Chun-Li T=4/E=?/R≥1/I=1. Shared T=18 brings the focused battery to 32 cases;
E≥4 is a shared historical minimum; R≥2 counts distinct events once; I=3 retains
the all-picked-box coverage instances. Unknown is not zero. The central ledger
explains the historical 22 cases, later 10 additions and attribution. Closing
comments in tickets 04–06 point to the same consolidation.

Validation: 32 focused tests passed; skill quick validation passed. This is
documentation-only, so no behavior test or artificial red/green cycle was added.
Full active regression and independent standards/spec review are recorded below
after completion. All game data and builds remain private.

_PT-BR: Claim de `codex` antes da escrita. Entregues roteiro de seis seções,
skill enxuta e contagens com fontes. O padrão é exclusivamente o limpo da ADR
0005, com métodos arquivados explicitamente proibidos. O roteiro cobre perfis
atuais, tema, CLI encadeada, ROM real, idempotência, build nativo, limites das
capturas e verificação de smoke e janela. Nenhum candidato ou código de execução
mudou nesta tarefa documental._

_Declarações distinguem ajustes atuais da extração histórica, e o registro de
integração aponta o candidato atual. O mapa marca seleção concluída e deixa
explícita a revisão dos novos documentos pelo dono antes da próxima etapa._

_Contagens: Guile 5/?/≥1/1, Dhalsim 5/?/≥2/1, Chun-Li 4/?/≥1/1 em T/E/R/I;
18 testes compartilhados completam 32. A rodada conserva E≥4 compartilhado,
R≥2 eventos distintos e I=3 instâncias de cobertura das caixas. Desconhecido
não vira zero. A tabela explica os 22 casos históricos e os dez posteriores.
Os comentários de fechamento dos tickets 04–06 apontam a mesma consolidação._

_Passaram 32 testes focados e o validador da skill. Não se criou teste artificial
para documentação. Suíte ativa completa e revisões independentes ficam no registro
final abaixo; dados dos jogos e builds continuam privados._

## Final validation

- Focused battery: **32 passed**; full active suite: **345 passed, 5 skipped**.
  The six archived test modules were excluded before collection, as documented
  in the playbook. No typechecking applies to this Markdown-only change.
- Skill `quick_validate.py`: passed. Checked 39 local links, the six playbook
  sections, skill frontmatter plus two body sections, and UTF-8 decoding.
- Installer `--help` and runner `--verify-only`: passed. The latter validates
  existing PNG structure only; it is not a new visual approval or proof of every
  pictured state. No candidate build, ROM or launcher was changed.
- Staged files: documentation and the new workspace skill only; no game data,
  private files or third-party code.

_PT-BR: Bateria focada com 32 verdes; suíte ativa com 345 verdes e 5 pulados,
excluindo os seis módulos arquivados antes da coleta. Typechecking não se aplica
a alterações apenas em Markdown. Validador da skill, 39 links, estrutura e UTF-8
passaram. `--help` e `--verify-only` passaram; este último só confere estrutura
dos PNGs existentes, sem nova aprovação visual. Nenhum build, ROM ou lançador
foi alterado. O stage contém só documentação e a nova skill._

## Standards

Independent read-only review against task-start `90638b1`: **0 findings**.
Repository rules, bilingual documentation, private-data boundaries, approved
stage format and progressive disclosure conform. No actionable heuristic smells.

_PT-BR: Revisão independente de padrões contra o início da tarefa: zero achados.
Regras do repositório, bilinguismo, limites de dados privados, formato aprovado
e revelação progressiva conformes; nenhum smell acionável._

## Spec

Independent read-only review: **0 findings**. All ticket 08 deliverables and the
approved ticket 03 format are covered. Commands, profiles, native rebuild
dependencies and sourced counts match the current implementation. Historical
unknowns and coverage inferences remain explicit. Review used the staged diff
against task-start `90638b1`, with no implementation commits yet, adapting
`/code-review` to this uncommitted task.

_PT-BR: Revisão independente da spec: zero achados. Entregáveis, formato, comandos,
perfis, dependências do build e contagens conferem; lacunas históricas seguem
explícitas. Foi revisado o diff staged contra `90638b1`, ainda sem commits da
implementação, adaptando `/code-review` ao trabalho antes do commit._

Next: owner review of the stage documents, then `/wayfinder` on the trio map to
define pre-fight/intro before `/to-spec`. The repository carries the handoff;
start the next conversation with `/clear`.

_PT-BR: Próximo: revisão dos documentos pelo dono e depois `/wayfinder` no mapa
do trio para definir pré-luta/intro antes de `/to-spec`. O repositório carrega
o contexto; a próxima conversa pode começar com `/clear`._
