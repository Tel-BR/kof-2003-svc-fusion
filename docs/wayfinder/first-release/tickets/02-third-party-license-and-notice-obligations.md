---
id: "02"
title: "Research license and notice obligations of every third-party piece"
label: wayfinder:research
mode: AFK
status: open
assignee:
blocked_by: []
research: research/02-third-party-license-and-notice-obligations:docs/wayfinder/first-release/research/02-third-party-license-and-notice-obligations.md
---

# 02 Research license and notice obligations of every third-party piece

## Question

For every third-party piece the Preparer zip will **contain** or **download onto the user's machine**, what license applies and what notice does it require? The pieces named in the [assessment](../../../release/first-release-assessment.md) and [ADR 0011](../../../adr/0011-first-release-is-a-local-preparer-for-windows.md):

- the embeddable Python the zip carries;
- Clang (LLVM), CMake and Ninja, the portable build tools;
- SDL2 (2.32.10);
- the KOF 2003 port (PolyForm Noncommercial 1.0.0, with its own Required Notice) and its `neogeorecomp/` toolkit (MIT);
- MAME's published decryption algorithms (BSD-3-Clause), which the project will reimplement with credit.

Also: what the PolyForm Noncommercial 1.0.0 text itself asks of the project when it shares its own code (the licensor line, the Required Notice, giving the license text or its URL to recipients).

Answer in a table: piece → license and version → **bundled in the zip** (redistributed) or **downloaded on the user's machine** (not redistributed) → what notice or license text must ship, and where → primary source (license file or official page, with the version). Use primary sources only. State plainly what is not established. This feeds [Write LICENSE and THIRD_PARTY_NOTICES](04-write-license-and-third-party-notices.md); it is not legal advice.

No game data anywhere in the findings.

### Português (Brasil)

Para cada peça de terceiros que o zip do preparador vai **conter** ou **baixar na máquina do usuário**, qual licença vale e que aviso ela exige? As peças citadas na [avaliação](../../../release/first-release-assessment.md) e na [ADR 0011](../../../adr/0011-first-release-is-a-local-preparer-for-windows.md):

- o Python embarcável que o zip leva;
- Clang (LLVM), CMake e Ninja, as ferramentas portáteis de build;
- SDL2 (2.32.10);
- o port de KOF 2003 (PolyForm Noncommercial 1.0.0, com Required Notice próprio) e o toolkit `neogeorecomp/` dele (MIT);
- os algoritmos de decifragem publicados pelo MAME (BSD-3-Clause), que o projeto vai reescrever com crédito.

Também: o que o próprio texto da PolyForm Noncommercial 1.0.0 pede ao projeto quando ele compartilha o código próprio (a linha do titular, o Required Notice, entregar o texto da licença ou a URL aos destinatários).

Responder numa tabela: peça → licença e versão → **dentro do zip** (redistribuída) ou **baixada na máquina do usuário** (não redistribuída) → que aviso ou texto de licença precisa acompanhar, e onde → fonte primária (arquivo de licença ou página oficial, com a versão). Só fontes primárias. Dizer com clareza o que não ficou estabelecido. Alimenta o [Write LICENSE and THIRD_PARTY_NOTICES](04-write-license-and-third-party-notices.md); não é aconselhamento jurídico.

Nenhum dado de jogo nos achados.
