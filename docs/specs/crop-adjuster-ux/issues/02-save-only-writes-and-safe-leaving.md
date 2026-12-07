---
title: "Save only writes, unsaved marks and safe leaving"
triage: ready-for-agent
status: open
touches: [import-tools]
---

# 02 Save only writes, unsaved marks and safe leaving

[Parent specification](../spec.md)

## What to build

The owner can no longer lose edits by accident, and Save does one predictable thing. An edit session knows, for each fighter, the crops and C/D palettes saved when the tool opened, the current values, and which fighters and tabs differ from disk. An asterisk marks every fighter and tab with unsaved changes. The tool asks before changing fighter, restoring (R) or closing. Save writes crops to the fighter's Selection profile and colors to the private palette store, and never builds. Its result appears in a banner at the top that dismisses itself; only errors open a dialog.

## Blocked by

- [01 Tabs and plain labels](01-tabs-and-plain-labels.md)

## Acceptance criteria

- [ ] Save in a crop tab writes only the fighter's Selection profile. Save in Colors writes only C and D to the private palette store under its existing lock. Save runs no build, leaves the approved Selection build untouched and says nothing about the Rehearsal.
- [ ] A successful Save shows its result in a banner at the top that dismisses itself. An error opens a dialog that names the problem and what to do.
- [ ] One edit-session model per fighter holds the values saved when the tool opened, the current values and which fighters and tabs differ from disk. The asterisks, the prompts and Save all read from it.
- [ ] An asterisk marks each fighter and tab whose current values differ from disk. It disappears after Save and returns when a value differs again.
- [ ] With unsaved changes, changing fighter or closing the window asks Save / Discard / Cancel, and each answer does what it says. Restore (R) always asks before reloading the whole fighter from disk. A pending group HSB adjustment is still resolved first.
- [ ] Editor tests with synthetic crops and stores in temporary folders cover the asterisks, each prompt and its three answers, Save writing only (no build started, approved Selection build unchanged), the banner and the error dialog.

## Português (Brasil)

O dono deixa de perder edições por acidente, e o Salvar passa a fazer uma única coisa previsível. Uma sessão de edição guarda, por lutador, os recortes e as paletas C/D salvos quando a ferramenta abriu, os valores atuais e quais lutadores e abas diferem do disco. Um asterisco marca lutador e aba com alteração não salva. A ferramenta pergunta antes de trocar de lutador, restaurar (R) ou fechar. Salvar grava os recortes no perfil de Seleção do lutador e as cores no arquivo privado, e nunca monta nada. O resultado aparece numa faixa no topo que some sozinha; só erros abrem janela.

- Salvar numa aba de recorte grava só o perfil de Seleção; nas Cores grava só C e D no arquivo privado, com a trava atual. Não monta nada, não mexe na montagem aprovada da Seleção e não fala do Ensaio.
- Faixa no topo que some sozinha para o sucesso; janela com o problema e o que fazer para o erro.
- Um modelo da sessão por lutador alimenta asteriscos, perguntas e Salvar.
- O asterisco some depois de Salvar e volta quando algo difere de novo.
- Com alteração não salva, trocar de lutador ou fechar pergunta Salvar / Descartar / Cancelar. O R sempre pede confirmação. Um ajuste de grupo pendente continua sendo resolvido antes.
- Testes do editor com dados sintéticos cobrem asteriscos, as três respostas de cada pergunta, o Salvar que só grava, a faixa e a janela de erro.
