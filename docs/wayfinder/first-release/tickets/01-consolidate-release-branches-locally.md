---
id: "01"
title: "Consolidate the release branches locally"
label: wayfinder:task
mode: HITL
status: open
assignee:
blocked_by: []
research:
---

# 01 Consolidate the release branches locally

## Question

Bring the work onto one integration line, locally only. The [assessment](../../../release/first-release-assessment.md) says the working branch `codex/special-ops-pre-fight-intro` already contains `main` and three of the four other feature branches, and that only `impl/crop-adjuster-ux-02` has one extra commit (it is 11 commits behind). The task: merge that commit into the working branch, then fast-forward local `main` to it. **No push.**

- **Precondition, checked when claiming.** The uncommitted files of `special-ops-basic-combat` ticket 13 (another agent's work) must already be committed by that work. If they are still uncommitted, stop and report. Never commit or stash another agent's files.
- Run `python tools/roadmap/build_roadmap.py --agora` first and read `docs/agents/parallel-work.md`.
- Before moving `main`, show the owner the plan (which commit merges where, which branch pointers move) and wait for a yes. Moving `main` is local and reversible, but it is the line the release will be cut from.
- Record the resulting commit hashes, the branch state before and after, and the test run (if any) in the Resolution. Do not delete branches or worktrees: that is the non-blocking cleanup, out of scope.

Why it is a task, not a decision: the owner already chose the approach in the assessment's cleanup proposal; what is left is doing it safely once ticket 13's files are committed.

### Português (Brasil)

Levar o trabalho para uma única linha de integração, só localmente. A [avaliação](../../../release/first-release-assessment.md) diz que a branch de trabalho `codex/special-ops-pre-fight-intro` já contém a `main` e três das outras quatro branches de funcionalidade, e que só a `impl/crop-adjuster-ux-02` tem um commit a mais (está 11 commits atrás). A tarefa: juntar esse commit na branch de trabalho e depois avançar a `main` local até ela. **Sem push.**

- **Pré-condição, conferida ao fazer o claim.** Os arquivos sem commit do ticket 13 de `special-ops-basic-combat` (trabalho de outro agente) já precisam ter commit feito por esse trabalho. Se ainda estiverem sem commit, pare e relate. Nunca dê commit nem stash em arquivos de outro agente.
- Rode antes `python tools/roadmap/build_roadmap.py --agora` e leia `docs/agents/parallel-work.md`.
- Antes de mover a `main`, mostre o plano ao dono (qual commit entra onde, quais ponteiros de branch mudam) e espere um sim. Mover a `main` é local e reversível, mas é a linha de onde o release será cortado.
- Registre na Resolução os hashes dos commits resultantes, o estado das branches antes e depois e a execução de testes (se houver). Não apague branches nem worktrees: isso é a limpeza não bloqueante, fora do escopo.

Por que é tarefa e não decisão: o dono já escolheu o caminho na proposta de limpeza da avaliação; falta executá-lo com segurança depois que os arquivos do ticket 13 tiverem commit.
