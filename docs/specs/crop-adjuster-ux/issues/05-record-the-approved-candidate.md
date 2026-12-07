---
title: "Record the Approved Candidate when agents publish"
triage: ready-for-agent
status: open
touches: [import-tools]
---

# 05 Record the Approved Candidate when agents publish

[Parent specification](../spec.md)

## What to build

A private record names the **Approved Candidate** (see the glossary): its folder, its player, the inputs of the build recipe that made it and when it was published. Agents write it as part of publishing a Rehearsal candidate through one small command, and the record already names the candidate the Rehearsal shortcut opens today. The Rehearsal integration playbook, the Rehearsal shortcut rules in `AGENTS.md` and step 5 of the parallel-work protocol say so, and say that the shortcut may legitimately point at an **Editor Candidate**, so an agent checks the record instead of assuming the shortcut is its own. No ADR, by the owner's choice: the spec is the record.

## Blocked by

None (can start immediately).

## Acceptance criteria

- [ ] The record has the folder, the player, the build recipe inputs and the publication time of the Approved Candidate, is private (never committed) and can be read by the launch module without a window.
- [ ] One command writes the record from a candidate folder. It refuses a folder that is missing a file the record needs and tells the agent what is missing.
- [ ] The record is filled in for the candidate the Rehearsal shortcut opens today, and a check confirms that the shortcut and the record agree.
- [ ] The playbook, the `AGENTS.md` shortcut section and step 5 of `parallel-work.md` say that agents record the Approved Candidate when publishing and that the shortcut may point at an Editor Candidate. The English and Portuguese versions of each edited section agree.
- [ ] Tests with synthetic candidate folders and an isolated record cover writing, reading, a refused incomplete folder and the shortcut-and-record check. The real record and shortcut are not touched by the tests.

## Português (Brasil)

Um registro privado nomeia o **Candidato aprovado** (veja o glossário): a pasta, o player, as entradas da receita de montagem e a hora da publicação. Os agentes o gravam ao publicar um candidato do Ensaio, por um comando pequeno, e o registro já nomeia o candidato que o atalho abre hoje. O playbook de integração do Ensaio, as regras do atalho no `AGENTS.md` e o passo 5 do protocolo de trabalho paralelo passam a dizer isso, e que o atalho pode apontar para um **Candidato do editor**, de modo que o agente consulte o registro em vez de supor que o atalho é dele. Sem ADR, por escolha do dono: a spec é o registro.

- O registro tem pasta, player, entradas da receita e hora; é privado e legível pelo módulo de lançamento sem janela.
- Um comando grava o registro a partir de uma pasta de candidato e recusa a pasta que não tiver algo necessário, dizendo o que falta.
- O registro já está preenchido para o candidato que o atalho abre hoje, e uma checagem confirma que atalho e registro concordam.
- Playbook, seção do atalho no `AGENTS.md` e passo 5 do `parallel-work.md` dizem isso, com as versões em inglês e português coerentes.
- Testes com pastas sintéticas e registro isolado cobrem gravar, ler, a pasta recusada e a checagem. O registro e o atalho reais não são tocados.
