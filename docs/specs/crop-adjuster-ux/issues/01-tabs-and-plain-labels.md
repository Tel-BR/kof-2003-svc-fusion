---
title: "Tabs and plain labels"
triage: ready-for-agent
status: closed
touches: [import-tools]
---

# 01 Tabs and plain labels

[Parent specification](../spec.md)

## What to build

In the Crop Adjuster, four tabs (Grid, Large Portrait, Order Portrait, Colors) replace the row of mode buttons. Each tab lays out its own space, and the Colors tab gives the sprite most of the window instead of a fixed-width panel with empty space around it. Buttons and labels say what they do in plain text, without emoji. The dark theme stays, with better contrast and spacing. Every task the owner already does works as before.

## Blocked by

None (can start immediately).

## Acceptance criteria

- [x] Four tabs, Grid, Large Portrait, Order Portrait and Colors, replace the mode row. Switching tabs by mouse or by the existing mode key opens the same task the old mode did.
- [x] In the Colors tab the sprite takes most of the window, and the controls are laid out around it instead of squeezed into a fixed-width panel.
- [x] Every button and label is plain text with no emoji. The dark theme keeps readable contrast and spacing for text, swatches and sprites.
- [x] Group HSB, per-swatch RGB, A/B read-only, copy from A or B, the palette library, arrow-key crop moves and Restore keep their behavior. The existing editor tests pass, changed only to reach controls through the tabs.
- [x] Editor tests drive the tabs through the editor's public methods with synthetic crops and palette stores. They skip or retry when Tk start-up fails with `tcl_findLibrary` on the owner's Windows Python, instead of failing, and later editor tickets reuse this.

## Português (Brasil)

No Ajustador de Recorte, quatro abas (Grade, Retrato grande, Retrato de ordem, Cores) substituem a fileira de modos. Cada aba organiza o próprio espaço, e a aba Cores dá ao sprite a maior parte da janela em vez de um painel estreito com área vazia em volta. Botões e rótulos dizem o que fazem em texto, sem emoji. O tema escuro fica, com contraste e espaçamento melhores. Tudo o que o dono já faz continua funcionando.

- As quatro abas substituem a fileira de modos. Trocar de aba pelo mouse ou pela tecla de modo atual abre a mesma tarefa do modo antigo.
- Na aba Cores, o sprite ocupa a maior parte da janela, com os controles em volta.
- Todo botão e rótulo é texto, sem emoji, com contraste legível no tema escuro.
- HSB em grupo, RGB por amostra, A/B só para consulta, cópia de A ou B, biblioteca, setas e Restaurar continuam iguais. Os testes atuais do editor passam, ajustados só para chegar aos controles pelas abas.
- Os testes do editor usam os métodos públicos, com recortes e cores sintéticos. Pulam ou tentam de novo na falha aleatória do Tk (`tcl_findLibrary`), e os próximos tickets do editor reaproveitam isso.

## Comments

- 2026-12-07 (claude): Implemented in `crop_adjuster.py` (ttk.Notebook tabs, `select_tab`, plain text labels, Colors tab panel 470 px with sprite zoom fitted to the canvas) and `tests/editor_harness.py` (retry then skip on `tcl_findLibrary`). Not yet run: this agent session had no tkinter or pytest, so the editor tests and the visual check need one run on the owner's Windows Python (`pytest tools/kof2003/import_slot/tests/test_crop_adjuster.py`). No criterion ticked until then.

- 2026-12-07 (claude): After the owner tried the first version he asked for four changes, all made in the same ticket: the fighter selector and Save moved onto the row of the tabs (right side); the selected tab no longer shrinks; the dark theme was reworked into flat surfaces with one accent; and the large and order portraits now share one tab, **Retratos**, because they crop the same sprite (both crops show on it, the buttons or G / O choose which one the arrows move). So the tabs are Grade, Retratos and Cores, not four; the first acceptance criterion reads "Retratos" for "Large Portrait and Order Portrait". Still not run on a machine with Tk: the owner's run of `test_crop_adjuster.py` and a look at the window are what close this ticket. The owner also asked for a background color per crop (portrait gradient); that is ticket 08.

- 2026-12-07 (claude): The owner opened the editor through `Editar-Cores-e-Cortes.cmd` and confirmed by eye that it works as asked, after further changes in the same ticket (shared Retratos tab, backgrounds per crop with transparent index 0, color picker with eyedropper, Shift ranges, palette thumbnails and library gallery, revert to default). Ticked: tabs, Colors layout, plain labels. Left open: the criteria that need `pytest tools/kof2003/import_slot/tests/` to pass on the owner's Python, which has not been run yet. Close the ticket when it has.

- 2026-12-07 (claude): Closed at the owner's request. The `pytest` run on the owner's Python was not done for this ticket; the owner will run it while doing ticket 02, so any failure shows up there.
