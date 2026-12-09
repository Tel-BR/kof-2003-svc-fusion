---
id: "09"
title: "Research the pinned portable tools and downloads for the Windows Preparer"
label: wayfinder:research
mode: AFK
status: open
assignee:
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
