---
title: "Launch module and Back to approved"
triage: ready-for-agent
status: open
touches: [import-tools]
---

# 06 Launch module and Back to approved

[Parent specification](../spec.md)

## What to build

A module with no window that turns the owner's saved edits into a playable **Editor Candidate** and moves the Rehearsal shortcut to it, or back. Given the Approved Candidate record, the saved crops and the palette store, it lists what differs from the Approved Candidate, builds Selection with the saved crops in the editor's own private folder, builds the Editor Candidate through the same trio recipe the Approved Candidate used from one snapshot of the store, checks it, and only then points the shortcut at it, keeping a way back. It also reports who holds the `rehearsal` resource. It reports progress and a final result, with a reason on failure, and never changes the shortcut after a failed step.

## Blocked by

- [05 Record the Approved Candidate when agents publish](05-record-the-approved-candidate.md)

## Acceptance criteria

- [ ] The module lists what differs from the Approved Candidate: which fighters' crops and which fighters' C and D palettes.
- [ ] Selection is built with the saved crops in the editor's own private folder. The approved Selection build is left untouched.
- [ ] The Editor Candidate is built through the same trio recipe the record names, from one snapshot of the palette store. Building twice from the same inputs gives identical ROMs.
- [ ] A check confirms that only the saved crops' and palettes' regions differ from the Approved Candidate and that the player starts (`-Smoke`).
- [ ] Only after every step passes does the module point the Rehearsal shortcut at the Editor Candidate, keeping the path back. A failed build or check leaves the shortcut unchanged and reports the reason.
- [ ] Back to approved restores the shortcut from the record.
- [ ] The module reports progress while it runs and a final result, and reports the active claims on the `rehearsal` resource from the roadmap's `--agora` report.
- [ ] Tests call the module without a window against an isolated record, an isolated shortcut and isolated stores. They cover the difference list, a repeatable build, the "only edited regions differ" check, a failure that leaves the shortcut unchanged, Back to approved and the claim report. Cases that build ROMs need the owner's private dumps and skip without them, like the trio-build cases in `test_saved_palettes.py`. The real shortcut and stores are never touched.

## Português (Brasil)

Um módulo sem janela transforma as edições salvas do dono num **Candidato do editor** jogável e move o atalho do Ensaio para ele, ou de volta. A partir do registro do Candidato aprovado, dos recortes salvos e do arquivo de cores, ele lista o que difere do Candidato aprovado, monta a Seleção com os recortes salvos numa pasta própria do editor, monta o Candidato do editor pela mesma receita do trio a partir de uma única leitura do arquivo de cores, confere e só então aponta o atalho, guardando o caminho de volta. Também informa quem está com o recurso `rehearsal`. Reporta o progresso e um resultado final, com o motivo em caso de falha, e nunca mexe no atalho depois de uma etapa que falhou.

- Lista de diferenças: recortes e paletas C e D de quais lutadores.
- Seleção montada na pasta do editor, sem tocar na montagem aprovada.
- Candidato do editor pela mesma receita, a partir de uma leitura do arquivo de cores, com ROMs idênticas em duas montagens.
- Conferência de que só as regiões editadas mudaram e de que o player abre (`-Smoke`).
- Só depois de tudo passar o atalho é reapontado, com o caminho de volta guardado. Falha deixa o atalho como estava e diz o motivo.
- Voltar ao aprovado restaura o atalho a partir do registro.
- Progresso, resultado final e as claims do `rehearsal` do relatório `--agora`.
- Testes sem janela, com registro, atalho e arquivos isolados, cobrem tudo isso. Os casos que montam ROMs são pulados sem os dumps privados. O atalho e os arquivos reais nunca são tocados.
