---
id: "11"
title: "Inventory the tests by what input they need"
label: wayfinder:task
mode: AFK
status: open
assignee:
blocked_by: []
research:
---

# 11 Inventory the tests by what input they need

## Question

On the owner's Windows PC the suites gave 965 passed, 6 failed and 54 skipped ([assessment](../../../release/first-release-assessment.md)). On a clean machine many tests skip themselves because the SVC donor files are missing, and others need `KOF_ROUTE_F_TRIO_CANDIDATE` pointing to a private build. Sort every test file, and where it matters every test, into groups by what it needs:

1. **Synthetic only:** needs nothing from the user's files.
2. **Needs the user's SVC donor files** (what the Preparer's decryption will produce).
3. **Needs a private candidate build** (`KOF_ROUTE_F_TRIO_CANDIDATE` or similar).
4. **Needs the native player or Windows** to run at all.
5. **Editors** (Crop Adjuster, Color Edit): out of the first release, with their test group.

Use `pytest --collect-only` and the skip markers rather than guessing; say how the counts were obtained and whether the totals match the owner's 965 / 6 / 54. List the skip reasons with their counts. Link the table as a file next to the map (`docs/wayfinder/first-release/assets/tests-by-input.md`) from the Resolution. Names, paths and counts only; do not run anything that writes outside a scratch folder.

### Português (Brasil)

No PC Windows do dono as suítes deram 965 aprovados, 6 reprovados e 54 pulados ([avaliação](../../../release/first-release-assessment.md)). Numa máquina limpa muitos testes se pulam porque faltam os arquivos doadores do SVC, e outros exigem `KOF_ROUTE_F_TRIO_CANDIDATE` apontando para um build privado. Separar cada arquivo de teste, e onde importar cada teste, em grupos conforme o que ele precisa:

1. **Só sintético:** não precisa de nada dos arquivos do usuário.
2. **Precisa dos arquivos doadores do SVC do usuário** (o que a decifragem do preparador vai produzir).
3. **Precisa de um build candidato privado** (`KOF_ROUTE_F_TRIO_CANDIDATE` ou parecido).
4. **Precisa do player nativo ou do Windows** para rodar.
5. **Editores** (Crop Adjuster, Color Edit): fora do primeiro release, com o grupo de testes deles.

Usar `pytest --collect-only` e os marcadores de skip em vez de adivinhar; dizer como as contagens foram obtidas e se os totais batem com os 965 / 6 / 54 do dono. Listar os motivos dos skips com as contagens. Ligar a tabela como arquivo ao lado do mapa (`docs/wayfinder/first-release/assets/tests-by-input.md`) a partir da Resolução. Só nomes, caminhos e contagens; não rodar nada que escreva fora de uma pasta de rascunho.
