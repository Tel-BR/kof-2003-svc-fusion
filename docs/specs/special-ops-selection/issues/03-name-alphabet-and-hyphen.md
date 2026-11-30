---
title: "KOF 2003 Name Alphabet and hyphen glyph generator"
triage: ready-for-agent
status: closed
assignee: codex
touches: [import-tools]
---

# 03 KOF 2003 Name Alphabet and hyphen glyph generator

[Parent specification](../spec.md)

> [!CAUTION]
> **ARCHITECTURE DIRECTIVE: NO LETTER SPLICING**
> Splicing letters out of other fighters' plates (as done in prototype `name_plate.py`: `GUILE = [(0x1E, 0)...]`, `HUGO = [...]`) was officially rejected by the owner and ADR 0005. Do NOT copy or adapt the letter-splicing logic. Names must be composed cleanly from the extracted Name Alphabet and the newly drawn hyphen glyph. See [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md).

## What to build

Build the declared KOF 2003 selection Name Alphabet dictionary once from native Group `$2C` name labels (`$1B`–`$3F`). Author a genuine hyphen glyph matching the font's baseline, height, and outline metrics. Implement a generator tool that spells arbitrary imported character names (producing `GUILE`, `DHALSIM`, and `CHUN-LI`) as `7×1`-tile (`112×16` px) sprite frame records at `X = 12, Y = 145` (palette 19), retiring letter-splicing hacks permanently.

_PT-BR: Montar o dicionário do Alfabeto de Nomes de seleção do KOF 2003 uma vez a partir dos rótulos originais do Grupo `$2C` (`$1B`–`$3F`). Desenhar um glifo genuíno de hífen compatível com a linha de base, altura e contorno da fonte nativa. Implementar a ferramenta geradora que escreve nomes importados arbitrários (produzindo `GUILE`, `DHALSIM` e `CHUN-LI`) como registros de quadros de sprite em `7×1` tiles (`112×16` px) em `X = 12, Y = 145` (paleta 19), aposentando definitivamente os recortes manuais de letras._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [x] Font extractor compiles the declared character glyph set from KOF 2003 Group `$2C` name labels (`$1B`–`$3F`).
- [x] Hyphen glyph drawn matching the font outline, height, and metrics, stored cleanly as project art without copyrighted ROM bytes in git.
- [x] Name generator formats `GUILE`, `DHALSIM`, and `CHUN-LI` into `7×1`-tile sprite frame records referencing palette index 19.
- [x] Pytest unit test battery passes verifying glyph extraction, hyphen tile generation, and exact string layout for all three names.

_PT-BR:_

- _[x] Extrator de fonte compila o conjunto de glifos a partir dos rótulos de nome do Grupo `$2C` do KOF 2003 (`$1B`–`$3F`)._
- _[x] Glifo de hífen desenhado respeitando o contorno, altura e métricas da fonte, armazenado como arte do projeto sem dados de ROM no git._
- _[x] Gerador de nomes monta `GUILE`, `DHALSIM` e `CHUN-LI` em registros de quadro de sprite de `7×1` tiles usando a paleta 19._
- _[x] Bateria de testes pytest passa conferindo extração de glifos, geração do hífen e layout exato dos três nomes._

## Resolution (2026-11-30)

[`extract_alphabet`](../../../../tools/kof2003/import_slot/selection_alphabet.py)
builds the declared alphabet in memory from the owner's dumps. It includes
24 uppercase letters, with `P` and `W` from the native Whip label, plus the
original two-pixel-high hyphen. The private Selection preparation recipe calls
`compose_name(alphabet, text)` with one extraction for all three slots. An
in-memory run produced the same program and graphics as the previous recipe.
`render_name` serves single-slot installs. `Q` and `V` are outside the declared
set. Names using an undeclared glyph get an explicit error.

Seven tests passed with the local dumps. They check the exact glyph positions,
hyphen geometry, six-pixel edge and the installed palette-19 frame and seven
tiles for each of the three names. The native selection code supplies the P1
origin `X = 12, Y = 145` and mirrors the placement for P2. The generated tiles
match the installed `cand-intro-group-2c` tiles byte for byte. The existing
Rehearsal candidate passed `Jogar-Ensaio.cmd -Smoke`.
[Native selection evidence](../verification.md)

_PT-BR: `extract_alphabet` monta em memória o alfabeto declarado pelos dumps
do dono. São 24 letras maiúsculas, incluindo `P` e `W` do rótulo nativo da Whip,
mais o hífen original de dois pixels de altura. A receita privada da Seleção
usa `compose_name(alphabet, text)` com uma só extração para os três slots.
A execução em memória produziu o mesmo programa e os mesmos gráficos da
receita anterior. `render_name` atende à instalação de um slot por vez.
`Q` e `V` estão fora do conjunto declarado. Nomes com glifos indisponíveis
recebem um erro explícito._

_Os sete testes passaram com os dumps locais. Eles conferem as posições dos
glifos, a geometria do hífen, a margem de seis pixels e o quadro de paleta 19
com sete tiles para cada nome. A seleção nativa posiciona P1 em `X = 12,
Y = 145` e espelha a posição para P2. Os tiles gerados são idênticos aos
instalados em `cand-intro-group-2c`. O candidato do Ensaio iniciou com
`Jogar-Ensaio.cmd -Smoke`._ [Provas da seleção nativa](../verification.md)
