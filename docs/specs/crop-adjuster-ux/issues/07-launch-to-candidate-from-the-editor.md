---
title: "Launch to candidate from the editor, with the real verification"
triage: ready-for-agent
status: open
touches: [rehearsal, import-tools]
---

# 07 Launch to candidate from the editor, with the real verification

[Parent specification](../spec.md)

## What to build

In the editor, a **Launch to candidate** button and a **Back to approved** button put the owner's saved edits in the Rehearsal on his own decision. With unsaved changes the launch button offers Save and launch / Launch saved only / Cancel. It then shows what differs from the Approved Candidate and whether an agent holds the Rehearsal, and asks for confirmation. The build runs in the background with a progress indicator while editing continues, and a second launch waits for the first. A success or failure shows in the banner, and a failure names its reason. The ticket ends with a real Editor Candidate launched and verified.

## Blocked by

- [02 Save only writes, unsaved marks and safe leaving](02-save-only-writes-and-safe-leaving.md)
- [06 Launch module and Back to approved](06-launch-module-and-back-to-approved.md)

## Acceptance criteria

- [ ] With unsaved changes, Launch to candidate offers Save and launch, Launch saved only and Cancel, and each answer does what it says. Launching always carries everything saved, crops and colors of every fighter.
- [ ] A confirmation lists what differs from the Approved Candidate and says whether an agent holds the `rehearsal` resource. Nothing is built until the owner confirms.
- [ ] The build runs in the background with a progress indicator while the owner keeps editing. A second launch waits for the first.
- [ ] Success and failure appear in the banner. A failure names its reason and leaves the shortcut unchanged. Back to approved returns the shortcut to the Approved Candidate.
- [ ] Editor tests drive the buttons through public methods against a stubbed launch module and cover the three answers, the confirmation text, the background run, the waiting second launch and the result messages.
- [ ] Verification with a real build, from a copy of the owner's saved edits: launch an Editor Candidate; run `installed_palettes`, the Standing Idle in-play check on P1 and P2, `idle_native_replay` and `test_recovered_rehearsal`; run Back to approved and confirm the shortcut is restored; run `-Smoke` on both. Record the commands and results in the ticket's Resolution. Leave the shortcut where the owner chooses, after the shared resource is available.

## Português (Brasil)

No editor, os botões **Lançar no candidato** e **Voltar ao aprovado** levam as edições salvas do dono ao Ensaio por decisão dele. Com alteração não salva, o botão de lançar oferece Salvar e lançar / Lançar só o salvo / Cancelar. Depois mostra o que difere do Candidato aprovado e se algum agente está com o Ensaio, e pede confirmação. A montagem roda em segundo plano, com progresso, enquanto a edição continua, e um segundo lançamento espera o primeiro. Sucesso e falha aparecem na faixa, e a falha diz o motivo. O ticket termina com um Candidato do editor real lançado e verificado.

- As três respostas fazem o que dizem, e o lançamento sempre leva tudo o que está salvo, recortes e cores de todos os lutadores.
- A confirmação lista as diferenças e diz se algum agente tem o `rehearsal`. Nada é montado antes da confirmação.
- Montagem em segundo plano com progresso; o segundo lançamento espera.
- Faixa para sucesso e falha; a falha deixa o atalho como estava. Voltar ao aprovado devolve o atalho.
- Testes do editor com o módulo de lançamento simulado cobrem as respostas, o texto, o segundo plano, a espera e as mensagens.
- Verificação real a partir de uma cópia das edições salvas: `installed_palettes`, pose parada em P1 e P2, `idle_native_replay`, `test_recovered_rehearsal`, Voltar ao aprovado e `-Smoke` nos dois. Registrar comandos e resultados na Resolução. Deixar o atalho onde o dono escolher, quando o recurso compartilhado estiver livre.
