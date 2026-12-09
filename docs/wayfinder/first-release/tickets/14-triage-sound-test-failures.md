---
id: "14"
title: "Triage the four failing sound tests"
label: wayfinder:task
mode: AFK
status: open
assignee:
blocked_by: []
research:
---

# 14 Triage the four failing sound tests

## Question

Four tests in `test_guile_round.py` and `test_dhalsim_round.py`, about which sounds each action requests, failed on the owner's Windows PC with the uncommitted files of `special-ops-basic-combat` ticket 13 in the working tree ([assessment](../../../release/first-release-assessment.md)). The open fact: **do they come from committed work or from ticket 13's uncommitted files?** Find the cause of each; do not fix anything.

- Run the four tests against the last commit in a clean worktree (not the shared working tree, and without touching ticket 13's files), and against the working tree, and compare. If they need Windows or the owner's private files and cannot run here, hand the owner the exact commands instead of guessing.
- For each failure, name the cause: a stale test expectation, a code regression, or a side effect of ticket 13. Use `git log -S` and `git blame` to find the commit that changed the expectation or the behavior.
- Propose a disposition per failure (fix the test, fix the code, or list as a known limit), for [Decide the release test gate](12-release-test-gate.md) to take. The decision is not taken here.
- Do not stash, reset or commit the other agent's files. Report commands, test names, commit hashes and the cause; no game data.

### Português (Brasil)

Quatro testes em `test_guile_round.py` e `test_dhalsim_round.py`, sobre quais sons cada ação pede, falharam no PC Windows do dono com os arquivos sem commit do ticket 13 de `special-ops-basic-combat` na árvore de trabalho ([avaliação](../../../release/first-release-assessment.md)). O fato em aberto: **elas vêm de trabalho commitado ou dos arquivos sem commit do ticket 13?** Achar a causa de cada uma; não corrigir nada.

- Rodar os quatro testes no último commit, numa worktree limpa (não na árvore de trabalho compartilhada, e sem tocar nos arquivos do ticket 13), e na árvore de trabalho, e comparar. Se precisarem de Windows ou dos arquivos privados do dono e não rodarem aqui, entregar ao dono os comandos exatos em vez de adivinhar.
- Para cada falha, nomear a causa: expectativa antiga do teste, regressão no código ou efeito colateral do ticket 13. Usar `git log -S` e `git blame` para achar o commit que mudou a expectativa ou o comportamento.
- Propor uma destinação por falha (corrigir o teste, corrigir o código ou listar como limite conhecido), para o [Decide the release test gate](12-release-test-gate.md) tomar. A decisão não é tomada aqui.
- Não dar stash, reset nem commit nos arquivos do outro agente. Relatar comandos, nomes de testes, hashes de commits e a causa; nenhum dado de jogo.
