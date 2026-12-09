---
id: "16"
title: "Identify the owner's local build toolchain"
label: wayfinder:task
mode: AFK
status: open
assignee:
blocked_by: []
research:
---

# 16 Identify the owner's local build toolchain

## Question

`build_candidate.py` hardcodes `C:/Users/Admin/.local/share/retcomm/toolchains/cmake-clang-v1/latest/bin` and expects `clang.exe`, `clang++.exe`, `ninja.exe` and `cmake.exe` there. [Research the pinned portable tools and downloads](09-pinned-portable-tools-and-downloads.md) recommends pinning llvm-mingw `20260616` (LLVM 22.1.8) but could only infer that the owner's bundle is llvm-mingw, and found no recorded Ninja version.

Run, from that folder, `clang --version`, `clang -v` (for `Target:` and `InstalledDir:`), `ninja --version` and `cmake --version`, and look for the runtime flavour (UCRT or msvcrt, e.g. which `libc++`/`api-ms-win-crt` DLLs sit beside the compiler). Record versions, target, flavour and whether it matches llvm-mingw `20260616-ucrt`. If it does not, say what it is and what would differ for the Preparer's pin.

The folder is outside the connected repository: the agent needs the owner to grant access to it (or the owner pastes the output). Nothing here touches game data.

### Português (Brasil)

Rodar, na pasta de ferramentas que o `build_candidate.py` usa, `clang --version`, `clang -v`, `ninja --version` e `cmake --version`, e ver se o runtime é UCRT ou msvcrt. Registrar versões, alvo e se bate com o llvm-mingw `20260616-ucrt` que a pesquisa 09 recomenda fixar; a pasta está fora do repositório, então o agente precisa que o dono dê acesso a ela (ou cole a saída). Nenhum dado de jogo.
