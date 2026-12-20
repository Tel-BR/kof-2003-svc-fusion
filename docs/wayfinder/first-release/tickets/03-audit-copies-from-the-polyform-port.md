---
id: "03"
title: "Audit tracked files for code copied from the PolyForm port"
label: wayfinder:task
mode: AFK
status: closed
assignee:
blocked_by: []
research:
---

# 03 Audit tracked files for code copied from the PolyForm port

## Question

Does any tracked file of this repository contain code copied from the KOF 2003 port (PolyForm Noncommercial 1.0.0)? The [assessment](../../../release/first-release-assessment.md) says nothing from the port's `tools/decrypt.c` or from the Metal Slug 5 recomp is copied, but no audit backs that up, and the licensor line in the project's `LICENSE` depends on it.

- Get the pinned port checkout (port commit `196b3f8e…`, see `docs/specs/first-svc-character-import/native-mvs-windows.md`) **outside the repository or under `private/`**, never inside the tracked tree. Reading third-party code is fine; copying it into the repository is not (`AGENTS.md`).
- Compare the tracked `src/`, `tools/` and tests against it: long identical lines, identical function bodies, identical comments and identifiers that are not obvious names. Also check the files named in the assessment's blocker list.
- Record, per finding: the repository path, the port path, the size of the overlap in lines, and whether it looks like a copy, a shared standard idiom or a name that only looks alike. Do not paste the code into the finding.
- Verdict: clean, or the list of files that need a decision (a notice, a rewrite or an owner call). The decision is not taken here.

### Português (Brasil)

Algum arquivo versionado deste repositório contém código copiado do port de KOF 2003 (PolyForm Noncommercial 1.0.0)? A [avaliação](../../../release/first-release-assessment.md) diz que nada do `tools/decrypt.c` do port nem do Metal Slug 5 recomp foi copiado, mas nenhuma auditoria sustenta isso, e a linha do titular no `LICENSE` do projeto depende dela.

- Obter o checkout fixo do port (commit `196b3f8e…`, veja `docs/specs/first-svc-character-import/native-mvs-windows.md`) **fora do repositório ou dentro de `private/`**, nunca dentro da árvore versionada. Ler código de terceiros pode; copiar para o repositório não (`AGENTS.md`).
- Comparar `src/`, `tools/` e os testes versionados com ele: linhas longas idênticas, corpos de função idênticos, comentários e identificadores idênticos que não sejam nomes óbvios. Conferir também os arquivos citados na lista de obstáculos da avaliação.
- Registrar, por achado: o caminho no repositório, o caminho no port, o tamanho da coincidência em linhas e se parece cópia, idioma padrão compartilhado ou nome parecido por acaso. Não colar o código no achado.
- Veredito: limpo, ou a lista de arquivos que precisam de decisão (aviso, reescrita ou palavra do dono). A decisão não é tomada aqui.

## Findings

### English

Audit run 2026-12-20 against the port at commit `196b3f8ed2f25dfc34100c60835fee37ebcc69ad` (cloned outside the repository; nothing from it was copied here). About 540 tracked text files (`src/`, `tools/`, tests, docs, launchers) were compared with the port's 30 text files by four textual methods: identical normalized lines of 30 characters or more; shared runs of 10 consecutive tokens, ignoring whitespace and line breaks; the longest shared block per file pair; and names defined in the port that also appear in the repository. The files in the assessment's blocker list (`build_candidate.py`, `svc_extract.py`, `kof_compiler.py`, `crop_adjuster.py`, `mugen_run.py`) were included. No code is quoted here.

**Verdict: no file copies port code in any substantial amount. Two small items need an owner call. Neither blocks the `LICENSE`.**

Needs a decision:

| Repository path | Port path | Overlap | Reading |
| --- | --- | --- | --- |
| `tools/kof2003/loader/test_grown_loader.c` | `tools/decrypt.c` | about 6 to 8 lines, the helper `write_file` | Standard C idiom, but the function name, the first three parameter names, the 1024-byte path buffer and the `snprintf` then `fopen("wb")` sequence all match. Error handling differs. It may have been adapted from the port. Cheapest fix: rename and restructure the helper. |
| `tools/kof2003/growth/tests/test_graphics_size.py` | `src/game.c` | 2 lines | The test embeds two descriptor fields (program and sprite sizes), including the port's trailing comments word for word. The sizes are cartridge facts the test needs. The comments are the port's text. Cheapest fix: drop the comments. |

Not copies:

- **Interface needed to plug in** (5 files): `#include` lines of the toolkit's headers, and `ng_internal.h` in `src/kof_route_f.c`.
- **Standard idioms:** the usual `#include` block, the `main(argc, argv)` signature, the Python `__main__` guard, one PowerShell line (`$here = Split-Path ...`) in `build_candidate.py`.
- **Facts and output formats:** ROM file names, sizes, CRC32 and SHA-1 values in docs and tickets; two result lines of the verification report in `tools/kof2003/match/tests/test_verify_report.py`.
- **Prose:** no run of prose of 20 or more tokens is shared. The only long matches were dash lines and Markdown table separators.
- **Names:** of 18 names defined in the port, only `write_file` appears in the repository.
- **Filenames:** no tracked file has the name of a port file with code (`decrypt.c`, `tables.h`, `prot_pvc.cpp`, `prot_cmc.cpp`, `game.c`).
- **Toolkit:** no tracked path contains `neogeorecomp`, Musashi, z80 or ymfm.

Limits: the method is textual. It would not catch a rewrite that follows the port's structure line by line with different words. Only the port at the pinned commit was compared, not the Samurai Shodown repository root, the neogeorecomp toolkit, the Metal Slug 5 recomp or MAME. Binary files were not scanned. `AGENTS.md` still says the `LICENSE` file is to be added; the file exists since the commit that added it.

### Português (Brasil)

Auditoria feita em 20/12/2026 contra o port no commit `196b3f8ed2f25dfc34100c60835fee37ebcc69ad` (clonado fora do repositório; nada dele foi copiado para cá). Cerca de 540 arquivos de texto versionados (`src/`, `tools/`, testes, docs, lançadores) foram comparados com os 30 arquivos de texto do port por quatro métodos textuais: linhas normalizadas idênticas de 30 caracteres ou mais; sequências de 10 símbolos seguidos em comum, ignorando espaços e quebras de linha; o maior bloco em comum por par de arquivos; e nomes definidos no port que também aparecem no repositório. Os arquivos da lista de obstáculos da avaliação (`build_candidate.py`, `svc_extract.py`, `kof_compiler.py`, `crop_adjuster.py`, `mugen_run.py`) entraram. Nenhum código é citado aqui.

**Veredito: nenhum arquivo copia código do port em quantidade relevante. Dois itens pequenos pedem palavra do dono. Nenhum bloqueia o `LICENSE`.**

Precisam de decisão:

| Caminho no repositório | Caminho no port | Coincidência | Leitura |
| --- | --- | --- | --- |
| `tools/kof2003/loader/test_grown_loader.c` | `tools/decrypt.c` | cerca de 6 a 8 linhas, a função auxiliar `write_file` | Idioma padrão de C, mas o nome da função, os três primeiros nomes de parâmetro, o buffer de caminho de 1024 bytes e a sequência `snprintf` e `fopen("wb")` coincidem. O tratamento de erro difere. Pode ter sido adaptada do port. Conserto mais barato: renomear e reestruturar a função. |
| `tools/kof2003/growth/tests/test_graphics_size.py` | `src/game.c` | 2 linhas | O teste embute dois campos do descritor (tamanhos do programa e dos sprites), com os comentários finais do port palavra por palavra. Os tamanhos são fatos do cartucho de que o teste precisa. Os comentários são texto do port. Conserto mais barato: tirar os comentários. |

Não são cópia:

- **Interface necessária para encaixar** (5 arquivos): linhas `#include` dos cabeçalhos do toolkit, e `ng_internal.h` em `src/kof_route_f.c`.
- **Idiomas padrão:** o bloco usual de `#include`, a assinatura `main(argc, argv)`, a guarda `__main__` do Python, uma linha de PowerShell (`$here = Split-Path ...`) em `build_candidate.py`.
- **Fatos e formatos de saída:** nomes, tamanhos, CRC32 e SHA-1 de ROMs em docs e tickets; duas linhas de resultado do relatório de verificação em `tools/kof2003/match/tests/test_verify_report.py`.
- **Prosa:** nenhuma sequência de prosa de 20 símbolos ou mais é comum aos dois. As únicas coincidências longas eram linhas de traços e separadores de tabela Markdown.
- **Nomes:** dos 18 nomes definidos no port, só `write_file` aparece no repositório.
- **Nomes de arquivo:** nenhum arquivo versionado tem o nome de um arquivo de código do port (`decrypt.c`, `tables.h`, `prot_pvc.cpp`, `prot_cmc.cpp`, `game.c`).
- **Toolkit:** nenhum caminho versionado contém `neogeorecomp`, Musashi, z80 ou ymfm.

Limites: o método é textual. Não pega uma reescrita que siga a estrutura do port linha a linha com outras palavras. Só o port no commit fixado foi comparado, não a raiz do repositório do Samurai Shodown, o toolkit neogeorecomp, o recomp do Metal Slug 5 nem o MAME. Arquivos binários não foram varridos. O `AGENTS.md` ainda diz que o arquivo `LICENSE` será adicionado; ele existe desde o commit que o incluiu.

## Resolution

### English

Closed 2026-12-20 on the owner's go-ahead. Both items from the findings were removed: the `write_file` helper in `test_grown_loader.c` was renamed and rewritten (`put_bytes`, a different buffer size and a truncation check), and the port's two descriptor comments were dropped from `test_graphics_size.py`. The audit had missed the same comment in `tools/kof2003/growth/tests/test_added_space_patch.py`; it was dropped too. The 26 tests of the two growth test files pass, and the new helper was compiled and exercised on its own. `AGENTS.md` now points to the `LICENSE` file instead of saying it is still to be added. No further decision is pending.

### Português (Brasil)

Fechado em 20/12/2026 com o aval do dono. Os dois itens dos achados foram removidos: a função auxiliar `write_file` de `test_grown_loader.c` foi renomeada e reescrita (`put_bytes`, com outro tamanho de buffer e checagem de truncamento), e os dois comentários do descritor do port saíram de `test_graphics_size.py`. A auditoria tinha deixado passar o mesmo comentário em `tools/kof2003/growth/tests/test_added_space_patch.py`; ele também saiu. Os 26 testes dos dois arquivos de crescimento passam, e a nova função foi compilada e exercitada isoladamente. O `AGENTS.md` agora aponta para o arquivo `LICENSE` em vez de dizer que ele ainda será adicionado. Nenhuma decisão pendente.
