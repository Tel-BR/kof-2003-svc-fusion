---
id: "09"
title: "Research the pinned portable tools and downloads for the Windows Preparer"
label: wayfinder:research
mode: AFK
status: closed
assignee: claude
blocked_by: []
research: research/09-pinned-portable-tools-and-downloads:docs/wayfinder/first-release/research/09-pinned-portable-tools-and-downloads.md
---

# 09 Research the pinned portable tools and downloads for the Windows Preparer

## Question

[ADR 0011](../../../adr/0011-first-release-is-a-local-preparer-for-windows.md) says the Preparer downloads pinned portable tools and the third-party port with SHA-256 checked, keeps no copies and stops if a pinned source disappears. The [assessment](../../../release/first-release-assessment.md) has pins only for the port (`196b3f8e…`), the toolkit (`c745e972…`) and SDL2 2.32.10; it has none for Clang, CMake and Ninja.

For each download (Clang/LLVM, CMake, Ninja, SDL2, the port's release zip, the toolkit, the embeddable Python the zip itself carries), find:

- the official Windows x64 portable download, the version to pin, and how its integrity is verified (an official SHA-256 or signature, never a guessed hash);
- which Clang version compiles the very large generated C file at `-O0`, with the evidence from the owner's working build (`docs/specs/first-svc-character-import/native-mvs-windows.md`);
- how stable the URL is: does the host keep old versions, and what happens to a pin when upstream retires it;
- whether the **PowerShell 7.4** requirement belongs to the build itself or only to the manual recipe in `native-mvs-windows.md`, and so whether the Preparer can run the recipe's steps from Python;
- download sizes, since the cost is a large download on every machine.

Answer in a table with source links. Do not download large archives only to hash them when an official checksum exists; say what is unverified. No game data.

### Português (Brasil)

A [ADR 0011](../../../adr/0011-first-release-is-a-local-preparer-for-windows.md) diz que o preparador baixa ferramentas portáteis fixas e o port de terceiros com o SHA-256 conferido, não guarda cópias e para se uma fonte fixa sumir. A [avaliação](../../../release/first-release-assessment.md) só tem versões fixas para o port (`196b3f8e…`), o toolkit (`c745e972…`) e o SDL2 2.32.10; não há para Clang, CMake e Ninja.

Para cada download (Clang/LLVM, CMake, Ninja, SDL2, o zip da versão do port, o toolkit, o Python embarcável que o próprio zip leva), descobrir:

- o download portátil oficial para Windows x64, a versão a fixar e como a integridade é verificada (SHA-256 ou assinatura oficial, nunca um hash chutado);
- qual versão do Clang compila o arquivo C gerado muito grande em `-O0`, com a evidência do build que funciona na máquina do dono (`docs/specs/first-svc-character-import/native-mvs-windows.md`);
- quão estável é a URL: o host guarda versões antigas, e o que acontece com a versão fixa quando a origem a retira;
- se a exigência do **PowerShell 7.4** é do build em si ou só da receita manual do `native-mvs-windows.md`, e portanto se o preparador pode rodar os passos da receita a partir do Python;
- os tamanhos dos downloads, já que o custo é um download grande em cada máquina.

Responder numa tabela com links das fontes. Não baixar arquivos grandes só para calcular o hash quando há checksum oficial; dizer o que ficou sem verificação. Nenhum dado de jogo.

## Resolution

Resolved 2026-12-09 from the findings at `research/09-pinned-portable-tools-and-downloads:docs/wayfinder/first-release/research/09-pinned-portable-tools-and-downloads.md` (read with `git show`; the branch stays as the record).

| Download | Pin | Size | Integrity |
| --- | --- | --- | --- |
| Clang/LLVM | llvm-mingw `20260616` (LLVM 22.1.8), `llvm-mingw-20260616-ucrt-x86_64.zip` | 187.5 MB | GitHub digest `b9b68a4d…`; no author checksum or signature |
| CMake | 3.31.12, `cmake-3.31.12-windows-x86_64.zip` | 46.7 MB | Author SHA-256 list (PGP-signed) `0c4baa40…`; signature not yet run through `gpg --verify` |
| Ninja | 1.13.2, `ninja-win.zip` | 0.3 MB | GitHub digest `07fc8261…`; not confirmed against the owner's build |
| SDL2 | 2.32.10, `SDL2-devel-2.32.10-mingw.tar.gz` | 13.9 MB | GitHub digest `83a5d740…`, equal to the recipe's hash |
| Port release zip | `v0.1.0`, `KOF.2003-Windows-x64.zip` | 6.2 MB | `d08cd845…` in the author's `SHA256SUMS.txt`, the GitHub digest and the recipe; downloaded and checked |
| Port source | commit `196b3f8e…` | 0.1 MB | git commit id; needs a per-file SHA-256 manifest (archive bytes are not stable) |
| Toolkit | commit `c745e972…` of Samurai-Shodown-Recomp | 0.6 MB | same as the port source |
| Embeddable Python (inside the Preparer zip, not downloaded) | 3.11.9, `python-3.11.9-embed-amd64.zip` | 11.2 MB | MD5, GPG and Sigstore from python.org; verify once when building the zip, then record the SHA-256 |

- **Cost:** about 255 MB downloaded per machine (about 930 MB if the official MSVC-ABI LLVM archive were used, which also does not match the recipe's `x86_64-w64-windows-gnu` target).
- **Clang at `-O0`:** the only recorded working version is 22.1.8. Only `recomp_06.c` (one of 25 generated files) is built at `-O0` with Clang; the others at `-O1`. The rule keys on the compiler, not its version. About 17 minutes of build on the owner's PC; not measured on another machine.
- **PowerShell 7.4** belongs to the manual recipe only (`$PSNativeCommandUseErrorActionPreference`). The build is CMake plus Ninja, `build_candidate.py` already drives it from Python, and the port's `Prepare-ROMs.ps1` runs on Windows PowerShell 5.1. The Preparer can run every step from Python, and must parse `verify.log` rather than trust the player's exit code.
- **URL stability:** low risk for LLVM, llvm-mingw, CMake, Ninja, SDL and python.org (old releases kept). **High risk for the port and the toolkit:** single personal repositories, no forks, and no known second copy of the adapted toolkit; if either disappears the Preparer stops, as ADR 0011 says. This surfaced [Decide what the Preparer does if the port or toolkit source disappears](15-port-and-toolkit-source-loss.md).
- **Licensing of the port's prebuilt `kof2003_decrypt.exe`** (raised here, answered by ticket 02's table): the user downloads the port from upstream and runs it on their machine for a noncommercial purpose; the project redistributes nothing of it. This is a reading of the texts, not legal advice.
- **Not established:** where the owner's own Clang bundle comes from (UCRT or msvcrt, which Ninja), which surfaced [Identify the owner's local build toolchain](16-identify-owner-local-toolchain.md); whether llvm-mingw builds and verifies the player (second-PC validation); CMake's PGP signature; per-file manifests for the two commits; unpacked disk size and download time; the embeddable Python has no `pip`, so any NumPy dependency must be vendored.

_PT-BR: versões fixas: llvm-mingw 20260616 (Clang 22.1.8, a mesma do build do dono), CMake 3.31.12, Ninja 1.13.2, SDL2 2.32.10, zip do port v0.1.0, os commits do port e do toolkit e o Python embarcável 3.11.9 dentro do zip; cerca de 255 MB por máquina. Só o CMake e o zip do port têm checksum do próprio autor; o resto usa o SHA-256 calculado pelo GitHub, e os dois commits precisam de um manifesto de SHA-256 por arquivo. O PowerShell 7.4 é só da receita manual: o preparador pode fazer tudo pelo Python. O risco alto é o port e o toolkit, em repositórios pessoais sem cópia conhecida; isso virou o ticket 15. Falta confirmar o Clang que o dono usa hoje (ticket 16)._
