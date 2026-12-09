---
id: "10"
title: "Decide the Preparer's workspace model"
label: wayfinder:grilling
mode: HITL
status: open
assignee:
blocked_by: ["08"]
research:
---

# 10 Decide the Preparer's workspace model

## Question

Where does the Preparer keep what it downloads and generates, and how do the tools and tests find it, so that a stranger's machine works and the owner's own `private/` flow keeps working? Start from the table of [Inventory every private/ and fixed-path coupling in tools and tests](08-inventory-private-couplings.md) and from [ADR 0011](../../../adr/0011-first-release-is-a-local-preparer-for-windows.md) (the user chooses a folder; nothing leaves the machine; no copies of upstream pieces are kept).

Put each choice to the owner with its causes and consequences in plain language:

- **One folder, one setting.** The user picks a single workspace folder; every tool and test reads its paths through one setting, and `private/` stays the default for the owner. The cost is touching every reference in the inventory once; the gain is one place to look when something is missing.
- **Mirror the owner's layout.** The Preparer recreates `private/work/...` inside the user's folder so the code changes little. The cost is carrying the owner's folder history into every user's disk and keeping the two layouts tied together.
- **Where the toolchain comes from.** Found by path on the machine, or always the pinned copy the Preparer downloads. Consider that the owner's disk already holds about 23.7 GB under `private/` and that build folders are large.
- **Resume after an interruption.** What state the folder must hold so a half-finished download or build restarts without redoing what finished (the details are in "Not yet specified").
- **Per-user data.** The editors' saved palettes and crops stay out of the first release and out of the workspace.

Record the decision; the Preparer's spec follows.

### Português (Brasil)

Onde o preparador guarda o que baixa e gera, e como as ferramentas e os testes o encontram, de modo que a máquina de um desconhecido funcione e o fluxo atual do dono em `private/` continue funcionando? Partir da tabela de [Inventory every private/ and fixed-path coupling in tools and tests](08-inventory-private-couplings.md) e da [ADR 0011](../../../adr/0011-first-release-is-a-local-preparer-for-windows.md) (o usuário escolhe uma pasta; nada sai da máquina; nenhuma cópia das peças de terceiros é guardada).

Pôr cada escolha ao dono com causas e consequências em linguagem simples:

- **Uma pasta, uma configuração.** O usuário escolhe uma pasta de trabalho; toda ferramenta e todo teste leem os caminhos por uma única configuração, e `private/` continua como padrão do dono. O custo é mexer uma vez em cada referência do inventário; o ganho é um só lugar para olhar quando algo faltar.
- **Espelhar a organização do dono.** O preparador recria `private/work/...` dentro da pasta do usuário para o código mudar pouco. O custo é levar o histórico de pastas do dono para o disco de cada usuário e manter as duas organizações amarradas.
- **De onde vem a toolchain.** Achada por caminho na máquina, ou sempre a cópia fixa que o preparador baixa. Considerar que o disco do dono já guarda cerca de 23,7 GB em `private/` e que as pastas de build são grandes.
- **Retomar depois de uma interrupção.** Que estado a pasta precisa guardar para um download ou build pela metade recomeçar sem refazer o que terminou (os detalhes estão em "Not yet specified").
- **Dados por usuário.** As paletas e os cortes salvos dos editores ficam fora do primeiro release e fora da pasta de trabalho.

Registrar a decisão; a spec do preparador vem depois.

## Comments

- 2026-12-09, from the resolution of [Research the pinned portable tools](09-pinned-portable-tools-and-downloads.md), for the bullet "Where the toolchain comes from": the pinned download is about 255 MB per machine (llvm-mingw 20260616 alone is 188 MB); unpacked size not measured. The owner's current toolchain is found by a hardcoded path in `build_candidate.py`; what it is exactly is [Identify the owner's local build toolchain](16-identify-owner-local-toolchain.md). / _PT-BR: o download fixo é de cerca de 255 MB por máquina; o tamanho descompactado não foi medido; o que é o toolchain atual do dono é o ticket 16._
