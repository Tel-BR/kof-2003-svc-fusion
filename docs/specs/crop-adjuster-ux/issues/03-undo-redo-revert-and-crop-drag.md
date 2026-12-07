---
title: "Undo, redo, Revert to original and crop dragging"
triage: ready-for-agent
status: open
touches: [import-tools]
---

# 03 Undo, redo, Revert to original and crop dragging

[Parent specification](../spec.md)

## What to build

The owner can try things without fear. One history of the last ten actions covers the whole tool (Ctrl+Z / Ctrl+Y). Each action is one gesture, and undoing or redoing one switches to its fighter and tab. The history survives Save until the window closes, and undoing after Save marks the fighter unsaved again. A Revert to original button returns the selected swatches to the colors saved when the tool opened, and can itself be undone. In the crop tabs the owner also drags the crop rectangle with the mouse, with the arrow keys kept for fine moves.

## Blocked by

- [02 Save only writes, unsaved marks and safe leaving](02-save-only-writes-and-safe-leaving.md)

## Acceptance criteria

- [ ] One history of at most ten actions covers every fighter and tab. Ctrl+Z undoes the latest action and Ctrl+Y redoes it. Beyond ten actions the oldest is dropped.
- [ ] Each action records its fighter, tab and the values before and after, so undo and redo switch to that fighter and tab.
- [ ] One gesture is one action: a slider released after a drag, a run of arrow presses that ends when another kind of input arrives, a group Apply, a copy from A or B, a library load, a crop drag and a Revert. A pending group HSB adjustment is not an action until it is applied.
- [ ] The history is not cleared by Save and lasts until the window closes. Undoing after Save marks the fighter unsaved again, and the asterisk stays truthful.
- [ ] Revert to original sets the selected swatches of the open C or D to the values saved when the tool opened, leaving other swatches and other changes alone. It is one undoable action.
- [ ] Dragging the crop rectangle with the mouse moves it within the same bounds as the arrow keys and counts as one action. Arrow keys still move by 1 px, or 5 px with Shift.
- [ ] Editor tests with synthetic crops and stores cover undo and redo across fighters and tabs, the ten-action limit, each kind of gesture grouping, undo after Save, Revert and its undo, and crop drag bounds.

## Português (Brasil)

O dono pode experimentar sem medo. Um histórico das últimas dez ações vale para a ferramenta toda (Ctrl+Z / Ctrl+Y). Cada ação é um gesto, e desfazer ou refazer leva ao lutador e à aba dela. O histórico continua depois de Salvar até a janela fechar, e desfazer depois de Salvar marca o lutador como não salvo. O botão Reverter para a cor original devolve às amostras selecionadas a cor salva quando a ferramenta abriu, e também pode ser desfeito. Nas abas de recorte, o retângulo se arrasta com o mouse, e as setas ficam para o ajuste fino.

- Histórico único de até dez ações; a mais antiga sai depois disso.
- Cada ação guarda lutador, aba, antes e depois.
- Um gesto é uma ação: soltar um slider, uma série de setas, o Aplicar do grupo, copiar de A ou B, carregar da biblioteca, arrastar o recorte e Reverter. Ajuste de grupo pendente só vira ação ao ser aplicado.
- Salvar não limpa o histórico, e desfazer depois de Salvar traz o asterisco de volta.
- O Reverter atua só nas amostras selecionadas e é desfazível.
- Arrastar o recorte respeita os limites das setas e conta como uma ação. As setas movem 1 px, ou 5 px com Shift.
- Testes do editor com dados sintéticos cobrem tudo isso.
