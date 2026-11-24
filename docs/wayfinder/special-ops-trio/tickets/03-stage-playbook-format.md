---
id: "03"
title: "Choose how a Stage Playbook, its stage skill and the stage counts are written and kept"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: owner
blocked_by: []
---

# 03 Choose how a Stage Playbook, its stage skill and the stage counts are written and kept

## Question

The owner decided (2026-11-23) that each Import Stage leaves a Stage Playbook (tools, the stage's tests, a written procedure) plus a stage skill kept in the repository and readable by any agent, and that every implementation ticket records four counts per fighter (tests, edits after the first green, owner rejections, facts left inferred). Where do playbooks and skills live, what sections does each have, how does a skill point at the tools and tests instead of repeating them, and where and in what shape are the counts recorded so the two rounds can be compared?

_PT-BR:_

## Pergunta

O dono decidiu (23/11/2026) que cada etapa deixa um Roteiro da etapa (ferramentas, testes da etapa, procedimento escrito) mais uma skill da etapa guardada no repositório e legível por qualquer agente, e que cada ticket de implementação anota quatro contagens por lutador (testes, edições depois do primeiro verde, reprovações do dono, fatos deixados como inferidos). Onde ficam roteiros e skills, que seções cada um tem, como a skill aponta para ferramentas e testes sem repeti-los, e onde e em que formato as contagens ficam para comparar as duas rodadas?

## Resolution

Decided with the owner on 2026-11-23.

1. **Storage locations:**
   - **Stage Playbooks:** Live in `docs/playbooks/<stage>.md` (bilingual English / Brazilian Portuguese). They serve as human and agent reference documentation detailing the repeatable pattern of each stage.
   - **Stage Skills:** Live in `.agents/skills/import-stage-<stage>/SKILL.md`. This is Antigravity's standard workspace discovery path, making them immediately invocable as skills by any agent without cluttering human-facing docs.
   - **Fighter Declarations:** Stored in a single centralized file per fighter at `docs/fighters/<fighter-slug>.md` (e.g. `docs/fighters/guile.md`), accumulating the per-fighter data across stages as the fighter progresses.

2. **Standard sections:**
   - **Stage Playbook (6 canonical sections):**
     1. *Stage Overview & Done Criteria*: Stage goal, scope boundaries, and unambiguous definition of done.
     2. *Stage Tools*: CLI tools and scripts in `tools/` with usage commands.
     3. *Red/Green Test Battery*: Automated ROM tests, assertions, and verification criteria.
     4. *Step-by-Step Procedure*: The deterministic procedure followed for any fighter.
     5. *Owner Proof*: Which of the 3 verification levels is used (screenshot, side-by-side comparison clip, or in-game via Rehearsal shortcut).
     6. *Fighter Declaration Schema*: The fields each fighter must specify in `docs/fighters/<fighter-slug>.md`.
   - **Stage Skill (3 concise sections):**
     1. *Frontmatter*: Skill name (`import-stage-<stage>`) and rich description with invocation triggers.
     2. *Operational Procedure*: Step-by-step agent workflow and commands to execute.
     3. *Context Pointers*: Direct clickable `file://` links to the playbook, tools, and tests without duplicating their content.

3. **Progressive Disclosure:**
   - The stage skill acts as a lean operational guide. It contains execution CLI commands and markdown links to the playbook, scripts, and tests. Agents only inspect script or test internals on demand when a test fails or details are needed, protecting the context budget.

4. **Recording the four stage counts:**
   - The four metrics per stage and per fighter (Tests written [red/green], Edits after first green, Owner rejections, Facts left inferred) have **dual recording**:
     - Recorded in the closing comment of each fighter's implementation ticket.
     - Consolidated into a central comparative table at `docs/playbooks/stage-counts.md`, enabling an immediate side-by-side comparison between Round 1 (Special Operations Trio) and Round 2 (Shotos).

_PT-BR:_

## Resolução

Decidido com o dono em 23/11/2026.

1. **Locais de armazenamento:**
   - **Roteiros da Etapa (Stage Playbooks):** Ficam em `docs/playbooks/<etapa>.md` (bilíngues inglês / português do Brasil). Servem de documentação de referência para humanos e agentes, detalhando o padrão reproduzível de cada etapa.
   - **Skills de Etapa:** Ficam em `.agents/skills/import-stage-<etapa>/SKILL.md`. É o caminho padrão de descoberta de workspace do Antigravity, permitindo invocação direta por qualquer agente sem poluir a documentação legível por pessoas.
   - **Declarações dos Lutadores (Fighter Declarations):** Ficam em um arquivo centralizado por lutador em `docs/fighters/<slug-lutador>.md` (ex.: `docs/fighters/guile.md`), acumulando as particularidades de cada etapa conforme o personagem avança.

2. **Seções padronizadas:**
   - **Roteiro da Etapa (6 seções canônicas):**
     1. *Visão Geral da Etapa e Critérios de Conclusão (Done)*: Objetivo, limites de escopo e definição clara de pronto.
     2. *Ferramentas da Etapa*: Scripts e ferramentas CLI em `tools/` com sintaxe de execução.
     3. *Bateria de Testes Red/Green*: Testes automatizados na ROM, fixtures e asserções.
     4. *Procedimento Passo a Passo*: Sequência determinística a ser executada para qualquer lutador.
     5. *Prova do Dono*: Qual dos 3 níveis de validação é usado (print, clipe comparativo lado a lado ou jogo aberto pelo atalho do Ensaio).
     6. *Esquema da Declaração do Lutador*: Quais campos cada personagem preenche em `docs/fighters/<slug-lutador>.md`.
   - **Skill de Etapa (3 seções enxutas):**
     1. *Frontmatter*: Nome da skill (`import-stage-<stage>`) e descrição detalhada com gatilhos de ativação.
     2. *Fluxo Operacional do Agente*: Passo a passo de execução das ações e comandos.
     3. *Ponteiros de Contexto*: Links diretos `file://` para o roteiro, ferramentas e testes, sem duplicar o conteúdo.

3. **Revelação Progressiva (Progressive Disclosure):**
   - A skill de etapa funciona como um guia operacional enxuto. Ela traz comandos CLI e links markdown para o roteiro, scripts e testes. O agente só inspeciona o código ou testes a fundo sob demanda quando um teste falhar, economizando a janela de contexto.

4. **Registro das quatro contagens da etapa:**
   - As quatro contagens por etapa e por lutador (Testes escritos [red/green], Edições após o primeiro verde, Reprovações pelo dono, Fatos deixados como inferidos) têm **registro duplo**:
     - Registradas no comentário de fechamento do ticket de implementação de cada lutador.
     - Consolidadas em uma tabela comparativa central em `docs/playbooks/stage-counts.md`, permitindo comparar lado a lado a 1ª rodada (Trio de Operações Especiais) com a 2ª rodada (Shotos).
