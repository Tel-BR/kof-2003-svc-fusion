# KOF 2003 × SVC Chaos Recomp

A planned native PC port that unites the rosters of The King of Fighters 2003 and SNK vs. Capcom: SVC Chaos (Neo Geo MVS) in one game.

_Port nativo para PC, ainda em planejamento, que une os elencos de The King of Fighters 2003 e SNK vs. Capcom: SVC Chaos (Neo Geo MVS) num só jogo. A versão em português de cada seção vem logo depois da versão em inglês._

## Hard rule: no game data in git

This repository must never contain anything from the games or derived from them:
ROMs, BIOS, C code generated from the ROMs, extracted tiles or sprites, RAM dumps,
traces carrying game data, or save states. Users supply their own dumps (bring your
own ROM). All of that lives in `private/`, which is git-ignored. Never `git add -f`
anything under `private/`, and never paste game data into tickets, research notes,
docs or commit messages. Hashes, addresses, sizes and counts are fine; bytes,
disassembly listings and images are not.

### Regra obrigatória: nada dos jogos no git

Este repositório nunca pode conter nada dos jogos nem derivado deles: ROMs, BIOS,
C gerado a partir das ROMs, tiles ou sprites extraídos, dumps de RAM, traces com
dados do jogo ou save states. Cada usuário fornece os próprios dumps. Tudo isso fica
em `private/`, que o git ignora. Nunca use `git add -f` em nada dentro de `private/`
e nunca cole dados dos jogos em tickets, notas de pesquisa, documentação ou mensagens
de commit. Hashes, endereços, tamanhos e contagens podem; bytes, listagens de
disassembly e imagens não.

## Third-party code

The owner chose PolyForm Noncommercial 1.0.0 for the project's own code (2026-12-08;
the `LICENSE` file is still to be added). Reading and studying third-party code
(MAME, FBNeo, the recomp projects) is fine; copying it into this repository is not.
Third-party projects that need to be run locally are cloned outside the repository
or under `private/`.

### Código de terceiros

O dono escolheu a PolyForm Noncommercial 1.0.0 para o código próprio do projeto
(08/12/2026; o arquivo `LICENSE` ainda será adicionado). Ler e estudar código de
terceiros (MAME, FBNeo, os projetos de recomp) é livre; copiar para este repositório
não. Projetos de terceiros que precisem rodar localmente são clonados fora do
repositório ou dentro de `private/`.

## Facts vs decisions

Agents establish facts themselves (tools, reading, subagents). Decisions belong to
the owner: ask. The owner is not a systems programmer, so every option comes with
its causes and consequences in plain language, and questions use the interactive
question tool. Talk to the owner in Brazilian Portuguese.

### Fatos e decisões

Os agentes levantam os fatos sozinhos (ferramentas, leitura, subagentes). As decisões
são do dono do repositório: pergunte. Ele não é programador de sistemas, então cada
opção vem com causas e consequências em linguagem simples, e as perguntas usam a
ferramenta interativa. Fale com ele em português do Brasil.

## Language convention

Human-facing docs (README, `docs/` outside `docs/agents/`, ADRs, glossary, tickets)
are bilingual when possible: English first, then Brazilian Portuguese. Ticket titles
are in English. Agent-operational files in `docs/agents/` are English-only so the
two versions cannot drift apart.

### Convenção de idioma

A documentação para pessoas (README, `docs/` fora de `docs/agents/`, ADRs, glossário,
tickets) é bilíngue sempre que possível: inglês primeiro, depois português do Brasil.
Títulos de tickets em inglês. Os arquivos operacionais para agentes em `docs/agents/`
ficam só em inglês, para que as duas versões não se desencontrem.

## Workflow

The repo follows the mattpocock/skills flow: `/wayfinder` maps until the way is
clear, then `/to-spec` → `/to-tickets` → `/implement` (with `/tdd` and `/code-review`).
Do not skip `/to-spec`. When working through a map, resolve one ticket per session
(research tickets excepted), claim it before starting, record the resolution in the
ticket and add a pointer to the map's "Decisions so far".

Every implementation ticket runs in two phases ([ADR 0012](docs/adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md)):
a high-reasoning phase (facts, design, the owner's decisions) that ends with a
`Low-reasoning plan` comment in the ticket and a notice to the owner that this is a good
moment to change model, then a low-reasoning phase that builds from that plan and stops,
back to the high phase, when something is not in it. Claiming a ticket without that plan
starts the high-reasoning phase.

### Fluxo de trabalho

O repositório segue o fluxo do mattpocock/skills: `/wayfinder` até o caminho ficar
claro, depois `/to-spec` → `/to-tickets` → `/implement` (com `/tdd` e `/code-review`).
Não pule o `/to-spec`. Ao percorrer um mapa, resolva um ticket por sessão (exceto
pesquisa), faça o claim antes de começar, registre a resolução no ticket e um ponteiro
em "Decisions so far" no mapa.

Todo ticket de implementação roda em duas fases ([ADR 0012](docs/adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md)):
uma de raciocínio alto (fatos, desenho, decisões do dono), que termina com um comentário
`Low-reasoning plan` no ticket e um aviso ao dono de que é um bom momento para trocar de
modelo, e outra de raciocínio baixo, que constrói por esse plano e para, voltando à fase
alta, quando algo não estiver nele. Fazer o claim de um ticket sem esse plano começa a
fase de raciocínio alto.

## Ticket references

When a user refers to a ticket only by its number, first search every ticket and issue
location. Report every match with its path, title and state (status or triage), then
ask which one they mean unless the surrounding request names exactly one path or title.
Never silently choose a match from its number alone.

### Referências a tickets

Quando o usuário mencionar um ticket só pelo número, primeiro pesquise todos os locais
de tickets e issues. Informe cada correspondência com caminho, título e estado (status
ou triage), depois pergunte qual delas ele quer, a menos que o pedido ao redor nomeie
exatamente um caminho ou título. Nunca escolha uma correspondência em silêncio apenas
pelo número.

## Roadmap dashboard

The owner opens `ROADMAP.html` at the repository root directly in a browser. To refresh it on demand, run `python tools/roadmap/build_roadmap.py` from the repository root. The script reads every map, ticket, spec and issue and also writes `private/roadmap/roadmap.html`. The Markdown tracker stays the only source: never edit the generated HTML. The dashboard depends on the conventions in `docs/agents/issue-tracker.md`, so keep them exact: every ticket and issue carries `status:`, blocking edges live in `blocked_by` or under `## Blocked by`, and resolutions go under a `Resolution` heading. When the generator or those conventions change, run `python -m pytest tools/roadmap`.

The dashboard is regenerated before every commit by the versioned hook in `tools/git-hooks/` ([ADR 0006](docs/adr/0006-roadmap-dashboard-regenerated-before-every-commit.md)). If `git config core.hooksPath` does not print `tools/git-hooks`, run `git config core.hooksPath tools/git-hooks` once. If you commit with hooks bypassed, run `python tools/roadmap/build_roadmap.py` yourself before reporting completion.

Other agents may be working at the same time. Before starting any ticket, follow `docs/agents/parallel-work.md`: check `python tools/roadmap/build_roadmap.py --agora <ticket>`, claim, and stay inside your ticket's shared resources.

### Painel do roadmap

O dono abre o `ROADMAP.html` da raiz do repositório direto no navegador. Para atualizar o painel sob demanda, rode `python tools/roadmap/build_roadmap.py` a partir da raiz. O script lê todos os mapas, tickets, specs e issues e também grava `private/roadmap/roadmap.html`. Os arquivos Markdown continuam sendo a única fonte: nunca edite o HTML gerado. O painel depende das convenções de `docs/agents/issue-tracker.md`, então mantenha-as exatas: todo ticket e toda issue têm `status:`, os bloqueios ficam em `blocked_by` ou em `## Blocked by`, e as resoluções ficam sob um título `Resolution`. Quando o gerador ou essas convenções mudarem, rode `python -m pytest tools/roadmap`.

O painel é regenerado antes de cada commit pelo hook versionado em `tools/git-hooks/` ([ADR 0006](docs/adr/0006-roadmap-dashboard-regenerated-before-every-commit.md)). Se `git config core.hooksPath` não mostrar `tools/git-hooks`, rode `git config core.hooksPath tools/git-hooks` uma vez. Se commitar com os hooks desligados, rode `python tools/roadmap/build_roadmap.py` antes de informar a conclusão.

Outros agentes podem estar trabalhando ao mesmo tempo. Antes de começar qualquer ticket, siga `docs/agents/parallel-work.md`: confira `python tools/roadmap/build_roadmap.py --agora <ticket>`, faça o claim e fique dentro dos recursos compartilhados do seu ticket.

## Agent skills

### Issue tracker

Local Markdown: wayfinder maps and tickets live under `docs/wayfinder/`, specs and implementation tickets under `docs/specs/`. Moves to GitHub Issues once there is something the community can try. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default triage labels (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Rehearsal shortcut

The owner tests the Rehearsal with the git-ignored shortcut `Jogar-Ensaio.cmd` at the repository root. Whenever the Rehearsal candidate changes (its ROM image, any patched code, or the native player built for it), rebuild what is needed and repoint the shortcut's launcher at the new candidate before reporting completion, check that it starts, and say in the report which candidate it opens and how the owner should test it. Keep the launcher and builds under `private/`; never commit them. When another agent is active, repoint the shortcut only as step 5 of `docs/agents/parallel-work.md` allows.

### Atalho do Ensaio

O dono testa o Ensaio pelo atalho `Jogar-Ensaio.cmd` na raiz do repositório, ignorado pelo git. Sempre que o candidato do Ensaio mudar (a imagem de ROM, qualquer código remendado ou o player nativo compilado para ele), recompile o que for preciso e aponte o lançador do atalho para o novo candidato antes de relatar a conclusão, confira que ele abre e diga no relatório qual candidato ele abre e como o dono deve testar. Mantenha o lançador e os builds em `private/`; nunca os versione. Quando outro agente estiver ativo, só reaponte o atalho como permite o passo 5 de `docs/agents/parallel-work.md`.

## Task completion

When a task changes tracked files, commit its intended changes on the current branch before reporting completion. Inspect the working tree, stage only files changed for that task, and review the staged diff. Keep pre-existing unrelated work out of the commit and never include anything under `private/`. Do not create an empty commit when there are no task-owned tracked changes; do not push unless the owner asks.

After each completed task, report the natural next steps. If there are none, say so. Include one ready-to-copy prompt for the next conversation that continues the most natural next step.

Keep that prompt a pointer: the skill to run, the ticket or doc path, and only the decisions or facts not yet written in the repository. The ticket, spec and docs carry the rest, so record anything the next session needs there first, including criteria your work already met in later tickets. Add one line on the session boundary: `/clear` when the repository carries the context, continue when the next step needs this conversation as its primary source.

### Conclusão de tarefas

Quando uma tarefa alterar arquivos rastreados, faça commit das mudanças pretendidas da tarefa na branch atual antes de informar a conclusão. Confira a árvore de trabalho, adicione ao stage somente os arquivos alterados por essa tarefa e revise o diff staged. Deixe mudanças preexistentes e sem relação fora do commit e nunca inclua nada de `private/`. Não crie commit vazio se não houver alteração rastreada da tarefa; não faça push sem pedido do dono.

Ao concluir cada tarefa, informe os próximos passos naturais. Se não houver, diga isso. Inclua um prompt pronto para copiar na próxima conversa, dando continuidade ao próximo passo mais natural.

Esse prompt é um ponteiro: a skill a rodar, o caminho do ticket ou documento e só as decisões ou fatos ainda não escritos no repositório. O ticket, a spec e os documentos levam o resto, então registre neles antes o que a próxima sessão precisar, inclusive critérios de tickets seguintes que seu trabalho já cumpriu. Acrescente uma linha sobre a passagem de sessão: `/clear` quando o repositório já carrega o contexto, continuar quando o próximo passo precisa desta conversa como fonte primária.
