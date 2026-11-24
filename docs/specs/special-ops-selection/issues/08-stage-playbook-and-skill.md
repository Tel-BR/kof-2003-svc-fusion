---
title: "Stage Playbook, Stage Skill and Stage Counts"
triage: ready-for-agent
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

- [ ] Stage Playbook authored at `docs/playbooks/selection.md` with all 6 sections (Stage Overview & Done Criteria, Stage Tools, Red/Green Test Battery, Step-by-Step Procedure, Owner Proof, Fighter Declaration Schema).
- [ ] Stage Skill authored at `.agents/skills/import-stage-selection/SKILL.md` with progressive disclosure and clickable `file://` links.
- [ ] Central stage counts table initialized at `docs/playbooks/stage-counts.md` with metrics for Guile, Dhalsim, and Chun-Li.
- [ ] Special Operations trio map (`docs/wayfinder/special-ops-trio/map.md`) updated marking the selection stage complete.

_PT-BR:_

- _[ ] Roteiro da etapa escrito em `docs/playbooks/selection.md` com as 6 seções canônicas._
- _[ ] Skill da etapa criada em `.agents/skills/import-stage-selection/SKILL.md` com revelação progressiva e links clicáveis `file://`._
- _[ ] Tabela central de contagens inicializada em `docs/playbooks/stage-counts.md` com as métricas de Guile, Dhalsim e Chun-Li._
- _[ ] Mapa do trio Operações Especiais (`docs/wayfinder/special-ops-trio/map.md`) atualizado marcando a etapa de seleção como concluída._
