---
id: "08"
title: "Inventory every private/ and fixed-path coupling in tools and tests"
label: wayfinder:task
mode: AFK
status: open
assignee:
blocked_by: []
research:
---

# 08 Inventory every private/ and fixed-path coupling in tools and tests

## Question

The [assessment](../../../release/first-release-assessment.md) counts about 70 references to `private/work/...` and 28 to `private/` in the tools and tests, plus a toolchain path fixed to the owner's machine and SDL2 expected under `private/work/`. Before deciding how the Preparer replaces them, list them all.

- Verify the counts (`git grep` over `tools` and the tests), then classify each reference: **user input** (the user's dumps), **pipeline output** (a file the Preparer produces), **owner-only data** (his candidates, captures, saved palettes), **toolchain or third-party path**, or **editor data** (Crop Adjuster and Color Edit, out of the first release).
- For each class, say which references the Preparer pipeline needs and which the Preparer never touches.
- Mark where a test reads a private file and skips itself when it is missing, and where a test needs `KOF_ROUTE_F_TRIO_CANDIDATE` ([assessment](../../../release/first-release-assessment.md), blocker 6).
- Link the table as a file next to the map (`docs/wayfinder/first-release/assets/private-couplings.md`) from the Resolution; do not paste it. Paths, counts and classes only, no file contents.

### Português (Brasil)

A [avaliação](../../../release/first-release-assessment.md) conta cerca de 70 referências a `private/work/...` e 28 a `private/` nas ferramentas e nos testes, mais um caminho de toolchain fixo na máquina do dono e o SDL2 esperado em `private/work/`. Antes de decidir como o preparador os substitui, listar todos.

- Conferir as contagens (`git grep` em `tools` e nos testes) e classificar cada referência: **entrada do usuário** (os dumps dele), **saída do pipeline** (arquivo que o preparador produz), **dado só do dono** (candidatos, capturas, paletas salvas), **caminho de toolchain ou de terceiros** ou **dado dos editores** (Crop Adjuster e Color Edit, fora do primeiro release).
- Para cada classe, dizer quais referências o pipeline do preparador precisa e quais ele nunca toca.
- Marcar onde um teste lê um arquivo privado e se pula quando ele falta, e onde um teste exige `KOF_ROUTE_F_TRIO_CANDIDATE` ([avaliação](../../../release/first-release-assessment.md), obstáculo 6).
- Ligar a tabela como arquivo ao lado do mapa (`docs/wayfinder/first-release/assets/private-couplings.md`) a partir da Resolução; não colar. Só caminhos, contagens e classes, nenhum conteúdo de arquivo.
