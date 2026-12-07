---
title: "Background color of each crop, with a portrait gradient"
triage: needs-info
status: open
touches: [import-tools, graphics-rom]
---

# 08 Background color of each crop, with a portrait gradient

[Parent specification](../spec.md)

## What to build

The owner picks the background color of each crop in the Crop Adjuster: one color behind the Grid head, and a top and bottom color for the large portrait and for the order portrait, which the editor blends into a gradient close to the one the game uses. The choice shows in the editor's previews and goes into the build, so the Rehearsal candidate shows the same backgrounds.

The owner chose that the backgrounds reach the game, not only the preview, and that he picks the two gradient colors himself, with the team theme as the starting suggestion.

## Open question (why this is `needs-info`)

The repository does not say how the game paints the portrait backdrop, and a 16-color portrait palette with a transparent index may not hold a smooth gradient. Before building, an agent finds out (a research ticket, or the owner's screenshot of the game) which of these holds, and writes the answer here:

- the game draws the backdrop outside the portrait layers, so the build only needs to match its colors;
- the backdrop is part of the portrait art, so the build must paint rows into the portrait layers and spend palette entries on the gradient steps.

## Blocked by

- [01 Tabs and plain labels](01-tabs-and-plain-labels.md)
- [06 Launch module and back to approved](06-launch-module-and-back-to-approved.md)

## Acceptance criteria

- [ ] The open question above is answered in this file, without pasting game data (hashes, sizes and counts only).
- [ ] The Grid head and each portrait have a background color control in the editor. The portraits take a top and a bottom color and show the gradient between them. Defaults come from the team theme.
- [ ] The previews show the chosen backgrounds. Undo, Save and the unsaved marker treat a background change like any other edit.
- [ ] Save writes the backgrounds with the crops. Launch to candidate carries them into the Editor Candidate, and the quick check accepts a difference only in the regions the saved crops, palettes and backgrounds own.
- [ ] Editor tests with synthetic crops and colors cover the gradient, the defaults, saving and reopening. A build test covers the background pixels of a portrait.

## Português (Brasil)

O dono escolhe no Ajustador de Recorte a cor de fundo de cada recorte: uma cor atrás da cabeça da Grade e, para o retrato grande e o de ordem, uma cor de cima e uma de baixo que o editor mistura num degradê próximo ao do jogo. A escolha aparece nas prévias e vai para o build, então o candidato do Ensaio mostra os mesmos fundos.

O dono decidiu que os fundos chegam ao jogo, não só à prévia, e que ele mesmo escolhe as duas cores do degradê, com o tema do time como sugestão inicial.

Pergunta em aberto: o repositório não diz como o jogo pinta o fundo dos retratos, e uma paleta de 16 cores com índice transparente pode não comportar um degradê suave. Antes de construir, um agente descobre (pesquisa ou captura de tela do dono) se o fundo é desenhado fora das camadas do retrato ou faz parte da arte, e registra a resposta aqui.

## Comments

- 2026-12-07 (claude): The editor side was built at the owner's request, ahead of the open question: `crop_backgrounds.py` (colors snapped to the hardware, defaults from the team theme, vertical gradient, JSON `crop_backgrounds.json` beside the palette store), color buttons and a reset on the Grade and Retratos tabs, the chosen backgrounds drawn on the sprite stage and in the previews (the Grade preview paints the cell with the chosen color, as `style_grid_cell` does with the team color), and Save writing the file with the crops. **Not done:** the build does not read the file yet, so nothing reaches the Rehearsal candidate. The first, third and fourth criteria stay open (answer to the open question, undo and unsaved marker for a background change, Launch carrying it). Tests: `tests/test_crop_backgrounds.py` (no window needed, ran green on the agent VM) and three Tk tests in `tests/test_crop_adjuster.py` (not run, no Tk on the VM).
