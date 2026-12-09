---
id: "05"
title: "Research MAME's decryption of the four SVC donor files"
label: wayfinder:research
mode: AFK
status: open
assignee:
blocked_by: []
research:
---

# 05 Research MAME's decryption of the four SVC donor files

## Question

The owner decided (2026-12-09) that the Preparer decrypts the user's own SVC dump with project code written from MAME's published algorithms (BSD-3-Clause, credited), and that the new code must reproduce, byte for byte, the files [base-direction ticket 06](../../base-direction/tickets/06-decryption-existing-tools.md) verified against MAME 0.289. This research gives the later `/to-spec` what it needs to write that code.

For each of the four donor files the pipeline reads (`svc-program-mame/maincpu.bin`, `svc-assets-mame/sprites.bin`, `svc-port/269-c5r.c5`, `269-c6r.c6`, per the [assessment](../../../release/first-release-assessment.md)):

- which cartridge files are the input, and which MAME routine (source file, function, version 0.289) turns them into the output, including the SVC-specific steps (for the program region: two 32-byte XOR keys, a bit permutation, block reordering);
- the algorithm in plain prose and parameter tables, with the license header and copyright holders of each MAME source file, so the spec can credit them correctly. Do not paste MAME source: describe it;
- whether the two `svc-port` files really need a graphics-ROM decryption that MAME also publishes, or whether they come from the port's PolyForm `tools/decrypt.c` (which must not be copied);
- the **byte-for-byte contract**: the sizes and SHA-256 hashes that ticket 06 verified (read them from its Resolution and from `private/work/decryption-mame/results/`; record hashes and sizes only);
- a way to test the new code with **synthetic inputs**, with no game bytes in the repository (for example, apply the forward encryption to a small made-up buffer and check the round trip).

State what remains unestablished. No game data anywhere in the findings.

### Português (Brasil)

O dono decidiu (09/12/2026) que o preparador decifra o dump do SVC do próprio usuário com código do projeto escrito a partir dos algoritmos publicados do MAME (BSD-3-Clause, com crédito), e que o código novo precisa reproduzir, byte a byte, os arquivos que o [ticket 06 do base-direction](../../base-direction/tickets/06-decryption-existing-tools.md) verificou contra o MAME 0.289. Esta pesquisa dá ao `/to-spec` seguinte o que ele precisa para escrever esse código.

Para cada um dos quatro arquivos doadores que o pipeline lê (`svc-program-mame/maincpu.bin`, `svc-assets-mame/sprites.bin`, `svc-port/269-c5r.c5`, `269-c6r.c6`, segundo a [avaliação](../../../release/first-release-assessment.md)):

- quais arquivos do cartucho são a entrada e qual rotina do MAME (arquivo-fonte, função, versão 0.289) a transforma na saída, incluindo as etapas próprias do SVC (na região do programa: duas chaves XOR de 32 bytes, uma permutação de bits e reordenação de blocos);
- o algoritmo em prosa e em tabelas de parâmetros, com o cabeçalho de licença e os titulares de cada arquivo-fonte do MAME, para a spec creditar certo. Não colar código do MAME: descrevê-lo;
- se os dois arquivos `svc-port` realmente precisam de uma decifragem de ROM gráfica que o MAME também publica, ou se vêm do `tools/decrypt.c` PolyForm do port (que não pode ser copiado);
- o **contrato byte a byte**: os tamanhos e SHA-256 que o ticket 06 verificou (ler da Resolução dele e de `private/work/decryption-mame/results/`; registrar só hashes e tamanhos);
- um jeito de testar o código novo com **entradas sintéticas**, sem bytes de jogo no repositório (por exemplo, aplicar a cifragem direta a um buffer pequeno inventado e conferir a ida e volta).

Dizer o que não ficou estabelecido. Nenhum dado de jogo nos achados.
