---
title: "Crop Adjuster and Color Edit usability"
status: open
triage: ready-for-agent
---

# Crop Adjuster and Color Edit usability / Usabilidade do Ajustador de Recorte e do Color Edit

This is the primary specification for the Crop Adjuster. It carries forward the existing color behavior and the remaining large-portrait work from [Crop Adjuster colors in the Rehearsal](../crop-adjuster-color-edit/spec.md). The original tickets retain their acceptance criteria and evidence.

## Problem Statement

The owner adjusts Selection crops and fight colors in the Crop Adjuster. Work is easy to lose there. Nothing marks unsaved changes, and switching fighter, closing the window or pressing R throws edits away without asking. There is no undo. Save behaves differently in each mode. In the crop modes it rewrites the fighter's Selection profile and rebuilds the approved Selection build in place, then says the Rehearsal is updated, although the Rehearsal shortcut opens a later candidate. In Color Edit, Save only writes to disk. A dialog has to be dismissed after every save.

Crops and colors share one window behind a row of mode buttons. Color Edit leaves most of the sprite area empty and squeezes its controls into a fixed-width panel. The preview is one still frame at one zoom level. The editor does not say whether the open C or D is a palette the owner saved or the color the build generates. Emoji stand in for icons. To play his own saved edits, the owner has to ask an agent to build and publish a candidate.

## Solution

Rebuild the tool's interaction around safety and clear actions, giving equal weight to crops and colors:

1. **Tabs**: Grid, Large Portrait, Order Portrait and Colors. Each tab lays out its own space, and the Colors tab gives the sprite more room. Keep the dark theme with better contrast and spacing. Use plain text labels instead of emoji. Show save and launch results in a banner at the top that dismisses itself. Only errors open a dialog.
2. **Safe editing**: an asterisk marks every fighter and tab with unsaved changes. The tool asks before changing fighter, restoring or closing. One undo history of ten actions covers the whole tool (Ctrl+Z / Ctrl+Y). It survives Save until the window closes. Undoing an action from another fighter or tab switches there. **Revert to original** returns the selected swatches to the colors that were saved when the tool opened.
3. **Save only writes.** Crops go to the fighter's profile and colors to the private palette store. Save never builds.
4. **Launch to candidate**: a separate, deliberate button builds an **Editor Candidate** from the **Approved Candidate** with everything currently saved. It runs a quick check and points the Rehearsal shortcut at the result. **Back to approved** points the shortcut back. Agents record the Approved Candidate whenever they publish one.
5. **Richer previews**: drag the crop rectangle with the mouse, and keep the arrow keys for fine moves. In Colors, show A/B/C/D thumbnails side by side, an animated Standing Idle with pause, and a badge saying whether the open C or D is saved or generated.

## User Stories

1. As the owner, I want tabs for Grid, Large Portrait, Order Portrait and Colors, so that each task has its own clear space.
2. As the owner, I want the Colors tab to give the sprite most of the window, so that I can judge colors at a useful size.
3. As the owner, I want buttons that name their action in plain words, so that I never guess what an icon means.
4. As the owner, I want the dark theme kept with readable contrast, so that sprites and game colors stay comfortable to judge.
5. As the owner, I want an asterisk on any fighter or tab with unsaved changes, so that I always know what is not yet on disk.
6. As the owner, I want the tool to ask before I change fighter while it has unsaved changes, so that I never lose edits by switching.
7. As the owner, I want the tool to ask before restoring saved values, so that pressing R by accident costs nothing.
8. As the owner, I want the tool to ask before closing with unsaved changes, so that closing the window is safe.
9. As the owner, I want Ctrl+Z to undo my last action, so that I can try things without fear.
10. As the owner, I want Ctrl+Y to redo what I undid, so that I can compare before and after.
11. As the owner, I want one undo history for the whole tool, so that Ctrl+Z always undoes the last thing I did, wherever it was.
12. As the owner, I want undo to take me to the fighter and tab of the undone action, so that I can see what changed back.
13. As the owner, I want a whole drag, a run of arrow presses, an applied group adjustment, a copy from A or B, or a library load to count as one action, so that one Ctrl+Z undoes one gesture.
14. As the owner, I want the last ten actions kept, so that I can step back a reasonable distance.
15. As the owner, I want undo to keep working after Save until I close the window, so that saving does not lock in a mistake.
16. As the owner, I want undoing after Save to mark the fighter unsaved again, so that the asterisk stays truthful.
17. As the owner, I want a Revert to original button for the selected swatches, so that I can undo a color experiment in one step without losing other changes.
18. As the owner, I want reverting to be undoable, so that it is as safe as any other edit.
19. As the owner, I want Save to write my crops and colors and nothing else, so that saving is quick and predictable.
20. As the owner, I want the save result in a banner that disappears by itself, so that I am not interrupted by dialogs.
21. As the owner, I want errors to stay in a dialog that names the problem and what to do, so that I cannot miss them.
22. As the owner, I want a Launch to candidate button, so that I can play my saved edits when I decide to.
23. As the owner, I want the launch to carry everything I saved, crops and colors of every fighter, so that the candidate always matches my files.
24. As the owner, I want the button to offer Save and launch, Launch saved only, or Cancel when I have unsaved changes, so that I choose what goes in.
25. As the owner, I want a confirmation listing what differs from the Approved Candidate, so that I launch with my eyes open.
26. As the owner, I want the confirmation to say whether an agent is working on the Rehearsal, so that I do not overwrite its work by surprise.
27. As the owner, I want the build to run in the background with progress, so that I can keep editing meanwhile.
28. As the owner, I want a quick check before the shortcut changes, so that a broken build never replaces what I can play.
29. As the owner, I want a failed build or check to leave the shortcut unchanged and say why, so that I know what happened.
30. As the owner, I want the Rehearsal shortcut to open my Editor Candidate after a successful launch, so that I test it the usual way.
31. As the owner, I want a Back to approved button, so that I can return the shortcut to the agents' Approved Candidate at any time.
32. As the owner, I want to drag the crop rectangle with the mouse, so that I can place it quickly.
33. As the owner, I want the arrow keys to keep moving the crop by 1 px (Shift: 5 px), so that I can still place it precisely.
34. As the owner, I want A, B, C and D thumbnails of the Standing Idle side by side, so that I can compare variants at a glance.
35. As the owner, I want clicking a thumbnail to open that variant, so that switching is direct.
36. As the owner, I want the Standing Idle animated, with pause, so that I judge colors on the moving sprite.
37. As the owner, I want a badge saying whether the open C or D is saved or generated, so that I know what the build will use.
38. As the owner, I want the group HSB adjustment, per-swatch RGB, copying from A or B and the palette library to keep working, so that nothing I already use is lost.
39. As an agent, I want to record the Approved Candidate when I publish a Rehearsal candidate, so that the editor launches from the right base.
40. As an agent, I want to know that the shortcut may point at an Editor Candidate, so that I check the record instead of assuming the shortcut is mine.

## Implementation Decisions

- **One window with tabs** replaces the mode row. Crop tabs and the Colors tab keep their current tasks. The Colors tab gains the space now left empty around the sprite. The text in the existing controls (group HSB, RGB, copy, library) moves to plain labels and keeps its behavior.
- **Edit session.** One in-memory model of the tool's edits per fighter (crops and the C/D palettes) knows the values saved when the tool opened, the current values, and which fighters and tabs differ from disk. The asterisks, the leave/close prompts, Revert and Save all read from it.
- **Undo history.** One history of at most ten actions for the whole tool. Each action records its fighter, tab and the values before and after, so undo and redo can switch to that place. One action is one gesture: a slider released after a drag, a run of arrow presses ending when another kind of input arrives, a group Apply, a copy from A or B, a library load, a crop drag, or a Revert. A pending group HSB adjustment is not an action until it is applied. The history lasts until the window closes and is not cleared by Save.
- **Revert to original** sets the selected swatches of the open C or D to the values saved when the tool opened, as one undoable action. Restore (R) keeps reloading the whole fighter from disk, now after confirmation.
- **Save** writes only: crops to the fighter's Selection profile, colors to the private palette store, under its existing lock. It no longer rebuilds the approved Selection build or claims anything about the Rehearsal.
- **Approved Candidate record.** A private record names the Approved Candidate: its folder, its player, its build recipe inputs and when it was published. Agents write it as part of publishing a Rehearsal candidate. The Rehearsal integration playbook, the Rehearsal shortcut rules in `AGENTS.md` and step 5 of the parallel-work protocol change to say this. They also say that the shortcut may legitimately point at an Editor Candidate. The owner chose not to record this in an ADR; this spec is the record.
- **Launch module (new, no window).** Given the Approved Candidate record, the saved crops and the palette store, it does five things. (1) It lists what differs from the Approved Candidate. (2) It builds Selection with the saved crops in the editor's own private folder, leaving the approved Selection build untouched. (3) It builds the Editor Candidate through the same trio recipe the Approved Candidate used, from one snapshot of the store. (4) It checks that only the saved crops' and palettes' regions differ from the Approved Candidate and that the player starts (`-Smoke`). (5) It points the Rehearsal shortcut at the Editor Candidate, keeping a way back. Back to approved restores the shortcut from the record. The module reports progress and a final result with a reason on failure. It never changes the shortcut after a failed step.
- **Launch button in the editor.** If anything is unsaved, the button offers Save and launch / Launch saved only / Cancel. It then shows the difference list and the active claims on the `rehearsal` resource from the roadmap's `--agora` report, and asks for confirmation. The launch runs in the background with a progress indicator while editing continues. A second launch waits for the first.
- **Colors previews.** Four Standing Idle thumbnails (A/B/C/D) that open their variant. The animated Standing Idle cycle comes from the frames the editor already renders for the palette library, with pause. A saved/generated badge reads the palette store.
- **Crop dragging.** Mouse drag moves the crop rectangle within the same bounds as the arrow keys, as one undoable action.
- **Kept behavior.** Group HSB, per-swatch RGB, A/B read-only, copy from A or B, and the palette library.

## Color behavior carried forward

- **Saved palettes in play.** The editor and candidate build use the same private palette store and fighter/variant mapping. Resolve C and D independently, using the generated palette for a variant with no saved entry. Read one consistent snapshot per build. A saved variant has 16 unsigned Neo Geo words. An unreadable store or invalid entry stops publication. Apply saved colors to the verified Standing Idle slot, preserving index zero, the dark bit, A/B, effect palettes and unrelated slots. The editor's launch flow uses this existing build support. [Saved C/D delivery and verification](../crop-adjuster-color-edit/issues/01-apply-saved-c-and-d-palettes-in-the-rehearsal.md)
- **Group HSB.** Click selects one swatch and Ctrl-click toggles membership in the group. Relative adjustments start from the values at the start of the gesture and preview the quantized Neo Geo result. Hue wraps, saturation and brightness clamp, and neutral input preserves the exact values. Apply commits the group edit in memory and Cancel restores the starting colors. Resolve a pending adjustment before changing context. The implementation and regression checks are recorded, with the owner's hands-on check still pending. [Group HSB ticket](../crop-adjuster-color-edit/issues/02-edit-palette-swatches-together-with-hsb.md)

## Large Selection portrait frame

The owner's chosen treatment clips the artwork to the 106 × 113 px inside of the frame and keeps the border fully visible within the 112 × 128 px portrait. The editor preview and the installed Selection portrait use the same composition, with the saved position and scale on P1 and P2. The implementation ticket covers verification of the border, layer order and bounds, with the grid thumbnails, team-slot icons and Order Select strips as regression controls. [Recorded decision](../crop-adjuster-color-edit/issues/03-compare-large-selection-portrait-frame-treatments.md) · [Pending implementation](../crop-adjuster-color-edit/issues/04-apply-the-chosen-portrait-frame-treatment.md)

## Testing Decisions

- Test the behavior the owner sees, never widget internals. Two seams, agreed with the owner:
  1. **The editor**, driven through its public methods with synthetic crops and palette stores in temporary folders, as `test_crop_adjuster.py` and `test_saved_palettes.py` already do. Cover tabs, asterisks, the leave/close/restore prompts and their three answers, undo and redo across fighters and tabs, the ten-action limit, gesture grouping, undo after Save, Revert, Save writing only, previews (thumbnail colors in hardware RGB, badge, animation frames), crop drag bounds, and that group HSB, RGB, copy and library still work.
  2. **The launch module**, called without a window against an isolated Approved Candidate record, an isolated shortcut and isolated stores. Cover the difference list, a repeatable build, the "only edited regions differ" check, a failure that leaves the shortcut unchanged, Back to approved, and the claim report. The cases that build ROMs need the owner's private dumps and skip without them, like the trio-build cases in `test_saved_palettes.py`. The real shortcut and store are never touched.
- Tk start-up on the owner's Windows Python fails at random (`tcl_findLibrary`). Editor tests skip or retry on that error instead of failing.
- At the end, launch a real Editor Candidate from a copy of the owner's saved edits. Run `installed_palettes`, the Standing Idle in-play check on P1 and P2, `idle_native_replay` and `test_recovered_rehearsal`. Check that Back to approved restores the shortcut, and `-Smoke` both.

## Out of Scope

- Changes to the build recipes themselves, to the palette store format or to the crop values' storage location.
- Editing other poses, effect palettes or multiple palette slots.
- The [palette library gallery](../color-edit-palette-library/issues/01-browse-the-library-as-a-gallery-and-delete-entries.md), beyond keeping the library reachable from Colors.
- Changing the glossary meaning of Rehearsal.
- Light theme.

## Further Notes

- Agreed with the owner in a grilling session on 2026-12-06, after group HSB was implemented. The new glossary terms are **Approved Candidate** and **Editor Candidate**.
- Assumptions the owner did not object to: Revert covers the selected swatches only, and the Colors previews are the three listed above (zoom control left out).

## Português (Brasil)

Esta é a especificação principal do Ajustador de Recorte. Ela incorpora o comportamento de cores que já existe e a entrega pendente do retrato grande, registrados em [Cores do Ajustador de Recorte no Ensaio](../crop-adjuster-color-edit/spec.md). Os tickets de origem guardam os critérios de aceite e as evidências.

### Problema

O dono ajusta os recortes da Seleção e as cores de luta no Ajustador de Recorte, e lá é fácil perder trabalho. Nada mostra alteração não salva. Trocar de lutador, fechar a janela ou apertar R descarta edições sem perguntar, e não existe desfazer. O Salvar muda de comportamento em cada modo. Nos recortes, ele reescreve o perfil de Seleção do lutador, remonta no próprio lugar a montagem aprovada da Seleção e diz que o Ensaio foi atualizado, embora o atalho abra um candidato posterior. No Color Edit, só grava no disco. Depois de cada salvamento aparece uma janela que precisa ser fechada. Recortes e cores dividem a mesma janela atrás de uma fileira de modos. O Color Edit deixa quase vazia a área do sprite e espreme os controles num painel de largura fixa. A prévia é um único quadro parado, num zoom fixo. A ferramenta não diz se a C ou a D aberta foi salva pelo dono ou é a cor gerada pelo build. Emojis fazem papel de ícone. Para jogar as próprias edições, o dono depende de um agente montar e publicar um candidato.

### Solução

1. **Abas**: Grade, Retrato grande, Retrato de ordem e Cores, com mais espaço para o sprite na aba Cores. O tema escuro fica, com contraste e espaçamento melhores e rótulos em texto no lugar dos emojis. Resultados aparecem numa faixa no topo que some sozinha, e só erros abrem janela.
2. **Edição segura**: um asterisco marca lutador e aba com alteração não salva, e a ferramenta pergunta antes de trocar de lutador, restaurar ou fechar. Há um histórico único de 10 ações para a ferramenta toda (Ctrl+Z / Ctrl+Y). Ele continua depois de Salvar e, ao desfazer algo de outro lutador ou aba, leva até lá. **Reverter para a cor original** devolve às amostras selecionadas a cor salva quando a ferramenta abriu.
3. **Salvar só grava.** Os recortes vão para o perfil do lutador e as cores para o arquivo privado. Salvar nunca monta.
4. **Lançar no candidato**: um botão próprio, de uso deliberado, monta um **Candidato do editor** a partir do **Candidato aprovado** com tudo o que está salvo. Confere rapidamente e reaponta o atalho do Ensaio. **Voltar ao aprovado** desfaz o reapontamento. Os agentes registram o Candidato aprovado ao publicar.
5. **Prévias mais ricas**: arrastar o retângulo de recorte com o mouse, com as setas para o ajuste fino. Na aba Cores, miniaturas A/B/C/D lado a lado, a pose parada animada com pausa e um selo de paleta salva ou gerada.

### Decisões de implementação

- Abas no lugar da fileira de modos, mantendo as tarefas atuais e liberando espaço para o sprite nas Cores.
- Um modelo da sessão de edição por lutador, com os valores de quando a ferramenta abriu, os atuais e o que difere do disco. Ele alimenta os asteriscos, as perguntas, o Reverter e o Salvar.
- Histórico único de até 10 ações. Cada ação guarda lutador, aba, antes e depois, e corresponde a um gesto: arrastar e soltar, uma série de setas, o Aplicar do grupo, copiar A ou B, carregar da biblioteca, arrastar o recorte ou Reverter. Um ajuste em grupo pendente só vira ação quando é aplicado. O histórico vale até fechar a janela.
- O Reverter atua nas amostras selecionadas e pode ser desfeito. O Restaurar (R) recarrega o lutador inteiro, agora com confirmação.
- O Salvar só grava e deixa de remontar a montagem aprovada da Seleção.
- Um registro privado do Candidato aprovado, gravado pelos agentes ao publicar. O playbook de integração do Ensaio, as regras do atalho no `AGENTS.md` e o passo 5 do protocolo de trabalho paralelo passam a dizer isso e que o atalho pode estar num Candidato do editor. Sem ADR, por escolha do dono: esta spec é o registro.
- Um módulo de lançamento, sem janela. Ele lista as diferenças em relação ao Candidato aprovado e monta a Seleção com os recortes salvos numa pasta própria do editor. Monta o Candidato do editor pela mesma receita do trio, a partir de uma única leitura do arquivo de cores. Confere que só mudaram as regiões editadas e que o jogo abre (`-Smoke`), e só então reaponta o atalho, guardando o caminho de volta. Nunca mexe no atalho depois de uma etapa que falhou.
- O botão no editor: oferece Salvar e lançar / Lançar só o salvo / Cancelar, mostra as diferenças e se algum agente está com o Ensaio (`--agora`), pede confirmação e monta em segundo plano com progresso.
- Prévias: miniaturas A/B/C/D, pose parada animada com os quadros que o editor já desenha para a biblioteca, e o selo salva/gerada.
- Recorte arrastável com o mouse, dentro dos mesmos limites das setas.
- Continuam valendo o HSB em grupo, o RGB por amostra, A/B só para consulta, as cópias de A/B e a biblioteca.

### Comportamento de cores preservado

- **Paletas salvas no jogo.** O editor e a montagem leem o mesmo arquivo privado e usam a mesma correspondência de lutador e variante. C e D são resolvidas separadamente. Quando falta uma variante salva, vale a paleta gerada. Cada montagem lê o arquivo uma vez e usa os dados dessa leitura até o fim. Uma variante salva tem 16 palavras Neo Geo sem sinal. Se o arquivo estiver ilegível ou uma entrada for inválida, a publicação para. As cores salvas vão para o slot verificado da pose parada, preservando o índice zero, o bit de escurecimento, A/B, as paletas de efeitos e os demais slots. O lançamento pelo editor reaproveita esse caminho de montagem. [Entrega e verificação de C/D](../crop-adjuster-color-edit/issues/01-apply-saved-c-and-d-palettes-in-the-rehearsal.md)
- **HSB em grupo.** Clique seleciona uma amostra e Ctrl+clique inclui ou retira a amostra do grupo. Os ajustes relativos partem dos valores do início do gesto e a prévia mostra o resultado na precisão do Neo Geo. O matiz dá a volta, saturação e brilho respeitam os limites e um ajuste neutro preserva os valores exatos. Aplicar incorpora o ajuste em memória e Cancelar restaura as cores iniciais. Um ajuste pendente é resolvido antes da troca de contexto. A implementação e as regressões estão registradas, com a validação prática do dono ainda pendente. [Ticket de HSB em grupo](../crop-adjuster-color-edit/issues/02-edit-palette-swatches-together-with-hsb.md)

### Moldura do retrato grande da Seleção

A escolha do dono recorta a arte por dentro da moldura de 106 × 113 px e mantém a borda inteira na área de 112 × 128 px do retrato. A prévia do editor e o retrato instalado na Seleção usam a mesma composição, com a posição e a escala salvas em P1 e P2. O ticket de implementação inclui a conferência da borda, da ordem das camadas e dos limites, com as miniaturas da grade, os ícones de time e as faixas da Seleção de Ordem como controle de regressão. [Decisão registrada](../crop-adjuster-color-edit/issues/03-compare-large-selection-portrait-frame-treatments.md) · [Implementação pendente](../crop-adjuster-color-edit/issues/04-apply-the-chosen-portrait-frame-treatment.md)

### Decisões de teste

- Testar o comportamento visto pelo dono por dois pontos combinados com ele. O primeiro é o editor dirigido pelos testes com recortes e cores sintéticos, como já fazem `test_crop_adjuster.py` e `test_saved_palettes.py`. O segundo é o módulo de lançamento sem janela, com registro, atalho e arquivos isolados. Os casos que montam ROMs usam os dumps privados e são pulados sem eles. O atalho e o arquivo reais nunca são tocados.
- A falha aleatória do Tk ao abrir no Windows (`tcl_findLibrary`) faz o teste pular ou tentar de novo, não falhar.
- No fim, lançar um Candidato do editor real a partir de uma cópia das edições do dono e rodar `installed_palettes`, a pose parada em P1 e P2, `idle_native_replay` e `test_recovered_rehearsal`. Conferir também o Voltar ao aprovado e o `-Smoke`.

### Fora do escopo

- Mudanças nas receitas de montagem, no formato do arquivo de cores ou no lugar onde ficam os recortes.
- Edição de outras poses, paletas de efeito ou vários slots de paleta.
- A [galeria da biblioteca de paletas](../color-edit-palette-library/issues/01-browse-the-library-as-a-gallery-and-delete-entries.md), além de mantê-la acessível pela aba Cores.
- Mudar o significado de Ensaio no glossário. Tema claro.

### Observações

- Combinado com o dono em sessão de perguntas em 06/12/2026. Termos novos no glossário: **Candidato aprovado** e **Candidato do editor**.
- Suposições sem objeção do dono: o Reverter atua só nas amostras selecionadas, e as prévias são as três listadas, sem controle de zoom.
