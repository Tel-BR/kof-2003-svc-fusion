---
id: "02"
title: "Research license and notice obligations of every third-party piece"
label: wayfinder:research
mode: AFK
status: closed
assignee: claude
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

## Resolution

Resolved 2026-12-09 from the findings at `research/02-third-party-license-and-notice-obligations:docs/wayfinder/first-release/research/02-third-party-license-and-notice-obligations.md` (read with `git show`; the branch stays as the record). Primary sources only; not legal advice.

- **Only two third-party pieces ship inside the Preparer zip, and both carry a duty:**
  - **Embeddable Python** (PSF License v2): ship the PSF license text and the copyright line of the exact version bundled, in the zip next to Python and in `THIRD_PARTY_NOTICES`. Research 09 names the version: **3.11.9** (`python-3.11.9-embed-amd64.zip`). Which incorporated-software licenses (OpenSSL, expat, libffi, zlib, ...) are inside that zip is not established: list the zip before writing the entry.
  - **The project's reimplementation of MAME's decryption** (BSD-3-Clause, `prot_pvc.cpp`, `prot_cmc.cpp`, `prot_pcm2.cpp` at `mame0289`, holders S. Smith, David Haywood, Fabio Priuli): copyright, the three conditions and the disclaimer in the header of each file that implements the algorithm and in `THIRD_PARTY_NOTICES`. Take the notice from MAME's files, not from the port's notices. Do not use "MAME" in the project's or a tool's name (trademark).
- **Everything else is downloaded on the user's machine and not redistributed:** Clang/LLVM (Apache 2.0 with LLVM Exceptions), CMake (BSD-3), Ninja (Apache 2.0), SDL2 2.32.10 (zlib), the KOF 2003 port (PolyForm Noncommercial 1.0.0, own Required Notice) and the `neogeorecomp/` toolkit (MIT, with Musashi MIT, z80 MIT, ymfm BSD-3). No notice is required while they are only downloaded; a short "downloaded, not redistributed" entry for each in `THIRD_PARTY_NOTICES` is recommended. If the project ever mirrors, caches or ships one, its "if bundled" duty in the table applies.
- **Caution for the Preparer spec:** the toolkit's pinned commit is the Samurai Shodown port, whose root is PolyForm Noncommercial; only `neogeorecomp/` is MIT. Nothing outside `neogeorecomp/` may be copied into the project.
- **What PolyForm Noncommercial 1.0.0 asks of the project:** every recipient of any part of the code gets the terms or their URL (`https://polyformproject.org/licenses/noncommercial/1.0.0`) and every plain-text line beginning `Required Notice:`. The text has no licensor field and no standard header; the licensor is named only through the Required Notice line. No copyleft. Copy the text from the official source (the port's copy adds a byte-order mark).
- **For ticket 04:** `LICENSE` = official 1.0.0 text plus the owner's `Required Notice:` line; `THIRD_PARTY_NOTICES` = required entries for Python and the MAME-derived code, recommended entries for the downloaded pieces; in the zip, the PSF license beside Python and `LICENSE` and `THIRD_PARTY_NOTICES` at the root.
- **Not established:** the embeddable Python's incorporated licenses; which Clang distribution brings which runtime licenses (09 points at llvm-mingw); the port's release zip contents beyond its docs and the terms of its Visual C++ runtime DLLs; whether a clean reimplementation of MAME's algorithms is a derived work (the owner credits anyway); the status of material generated from the user's own dumps; whether anyone besides the owner holds copyright in the project's code.

_PT-BR: o zip do preparador só leva duas peças de terceiros com obrigação: o Python embarcável (texto da PSF e linha de copyright da versão exata, a 3.11.9) e a reescrita da decifragem do MAME (aviso BSD-3 com os três titulares no cabeçalho de cada arquivo e no `THIRD_PARTY_NOTICES`). Clang, CMake, Ninja, SDL2, o port e o toolkit são baixados na máquina do usuário e não redistribuídos: aviso recomendável, não obrigatório. A PolyForm só exige que quem recebe o código receba o texto ou a URL e a linha `Required Notice:`. Do repositório do toolkit, só a pasta `neogeorecomp/` é MIT; o resto é PolyForm e não pode ser copiado. Pendências na lista "Not established" acima; não é aconselhamento jurídico._
