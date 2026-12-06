---
title: "Browse the palette library as a gallery, save and delete entries"
triage: ready-for-agent
status: open
touches: [import-tools]
---

# 01 Browse the palette library as a gallery, save and delete entries

[Parent specification](../spec.md)

## What to build

The owner asked on 2026-12-06 to replace the palette library's drop-down picker with a gallery. Opening "Biblioteca de paletas…" shows every entry for the selected fighter as a thumbnail of the actual Standing Idle art in that entry's effective native colors, with its name underneath. Clicking a thumbnail selects it and shows the large preview; "Carregar em C" and "Carregar em D" keep working on the selection. From the same window the owner saves the current C or D as a new named entry, which appears in the gallery at once, and deletes the selected entry after a confirmation.

## Blocked by

- None for the code. The ticket shares `import-tools` with [Color Edit 01](../../crop-adjuster-color-edit/issues/01-apply-saved-c-and-d-palettes-in-the-rehearsal.md); check `--agora` before starting.

## Acceptance criteria

- [ ] Red first: library tests cover deleting an entry (others and other fighters untouched, file rewritten atomically, deleting a missing name reports an error without writing) and saving under an existing name (asks before overwriting; cancel leaves the entry as it was).
- [ ] The gallery lists every entry for the selected fighter, in a stable order, as Standing Idle thumbnails in native precision; with many entries it scrolls; with none it shows an empty-state message and the save buttons.
- [ ] Selecting a thumbnail highlights it and updates the large preview; loading into C or D copies the selection, as before.
- [ ] Saving the current C or D asks for a name, adds the thumbnail without reopening the window, and keeps the existing Color Edit save as the separate action that assigns C and D.
- [ ] Deleting asks for confirmation naming the entry, removes the thumbnail, and leaves the saved C and D assignments untouched. Deleted imported entries come back by importing the pack again.
- [ ] Synthetic palettes only in tests; library contents and evidence stay under `private/`.

## Português (Brasil)

O dono pediu em 06/12/2026 para trocar a lista suspensa da biblioteca de paletas por uma galeria. Ao abrir "Biblioteca de paletas…", cada entrada do lutador aparece como miniatura da pose parada com as cores da entrada, com o nome embaixo. Clicar seleciona e mostra a prévia grande; "Carregar em C" e "Carregar em D" continuam valendo para a seleção. Na mesma janela o dono guarda a C ou D atual como entrada nova, que aparece na hora, e exclui a entrada selecionada depois de confirmar. Excluir não mexe nas escolhas salvas de C e D; uma entrada importada excluída volta se o pacote for importado de novo.
