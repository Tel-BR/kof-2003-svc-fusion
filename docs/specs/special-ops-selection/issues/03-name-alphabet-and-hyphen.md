---
title: "KOF 2003 Name Alphabet and hyphen glyph generator"
triage: ready-for-agent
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

- [ ] Font extractor compiles the declared character glyph set from KOF 2003 Group `$2C` name labels (`$1B`–`$3F`).
- [ ] Hyphen glyph drawn matching the font outline, height, and metrics, stored cleanly as project art without copyrighted ROM bytes in git.
- [ ] Name generator formats `GUILE`, `DHALSIM`, and `CHUN-LI` into `7×1`-tile sprite frame records referencing palette index 19.
- [ ] Pytest unit test battery passes verifying glyph extraction, hyphen tile generation, and exact string layout for all three names.

_PT-BR:_

- _[ ] Extrator de fonte compila o conjunto de glifos a partir dos rótulos de nome do Grupo `$2C` do KOF 2003 (`$1B`–`$3F`)._
- _[ ] Glifo de hífen desenhado respeitando o contorno, altura e métricas da fonte, armazenado como arte do projeto sem dados de ROM no git._
- _[ ] Gerador de nomes monta `GUILE`, `DHALSIM` e `CHUN-LI` em registros de quadro de sprite de `7×1` tiles usando a paleta 19._
- _[ ] Bateria de testes pytest passa conferindo extração de glifos, geração do hífen e layout exato dos três nomes._
