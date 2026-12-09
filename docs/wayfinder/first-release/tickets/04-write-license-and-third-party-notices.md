---
id: "04"
title: "Write LICENSE and THIRD_PARTY_NOTICES"
label: wayfinder:task
mode: HITL
status: open
assignee:
blocked_by: ["02", "03", "07"]
touches: [docs]
research:
---

# 04 Write LICENSE and THIRD_PARTY_NOTICES

## Question

Write the two files at the repository root, from what the earlier tickets established, and show them to the owner before committing.

- **`LICENSE`:** the verbatim PolyForm Noncommercial 1.0.0 text from the official source, plus the Required Notice line naming the licensor Tel Santana Leite (Tel-BR) ([ADR 0010](../../../adr/0010-source-available-noncommercial-not-open-source.md)). The legal text stays English-only, because a translation is not the license; the README carries the Portuguese explanation.
- **`THIRD_PARTY_NOTICES`:** one entry per piece in the table of [Research license and notice obligations](02-third-party-license-and-notice-obligations.md) (MAME BSD-3, neogeorecomp MIT, SDL2 zlib, the portable tools, Python), bilingual headings, each with the notice text its license requires. The MUGEN authors (Guile: Thedge and SailorMaRs1030; Chun-Li: RYO2005) are listed, because the owner decided the poses ship ([MUGEN poses and the no-game-data rule](07-mugen-poses-and-the-no-game-data-rule.md)).
- If [Audit tracked files for code copied from the PolyForm port](03-audit-copies-from-the-polyform-port.md) found copies, apply what the owner decided about them.
- Commit locally, no push. Do not write the poses' own credits file: it is created with the poses install, after `/to-spec`.

### Português (Brasil)

Escrever os dois arquivos na raiz do repositório, a partir do que os tickets anteriores estabeleceram, e mostrá-los ao dono antes de dar commit.

- **`LICENSE`:** o texto integral da PolyForm Noncommercial 1.0.0 vindo da fonte oficial, mais a linha de Required Notice com o titular Tel Santana Leite (Tel-BR) ([ADR 0010](../../../adr/0010-source-available-noncommercial-not-open-source.md)). O texto legal fica só em inglês, porque tradução não é a licença; o README traz a explicação em português.
- **`THIRD_PARTY_NOTICES`:** uma entrada por peça da tabela de [Research license and notice obligations](02-third-party-license-and-notice-obligations.md) (MAME BSD-3, neogeorecomp MIT, SDL2 zlib, as ferramentas portáteis, Python), com títulos bilíngues, cada uma com o aviso que a licença exige. Os autores MUGEN (Guile: Thedge e SailorMaRs1030; Chun-Li: RYO2005) entram, porque o dono decidiu que os poses entram ([MUGEN poses and the no-game-data rule](07-mugen-poses-and-the-no-game-data-rule.md)).
- Se a [auditoria de cópias do port PolyForm](03-audit-copies-from-the-polyform-port.md) achou cópias, aplicar o que o dono decidiu sobre elas.
- Commit local, sem push. Não escrever o arquivo de créditos dos poses: ele nasce com a instalação dos poses, depois do `/to-spec`.
