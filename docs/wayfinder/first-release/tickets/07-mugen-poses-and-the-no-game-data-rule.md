---
id: "07"
title: "Decide how the MUGEN run poses fit the no-game-data rule"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: claude
blocked_by: ["06"]
research:
---

# 07 Decide how the MUGEN run poses fit the no-game-data rule

## Question

The owner's decision stands (2026-12-09): the MUGEN run poses ship in the release and in the repository, credited to the character authors, and the risk of not having their permission is his alone. He also stated that the poses are few (only the run animation), that they exist in **no SNK game** (which is why he chose them), that it is **not known** whether the authors drew them from scratch or derived them, and that he is trying to reach the authors, which may fail because the files are very old.

So the poses are not game data from the games the project ports, and the hard rule in `AGENTS.md` does not target them. What is left to settle is how the repository treats them, because that rule says images are never fine and says nothing about credited community assets, so a guard or an agent reading it literally would refuse them. Start from the verdict of [Establish where the MUGEN run poses come from](06-mugen-run-poses-provenance.md), then put each choice to the owner with its causes and consequences in plain language:

- **The rule's wording.** Leave `AGENTS.md` as it is and record the poses as an owner-approved exception only in their credits file, or add one sentence naming a second class, "credited community assets approved by the owner, kept in one folder". The first changes nothing for anyone else but leaves the next agent to rediscover the question; the second makes the guard's allowed path and the agents' behavior consistent.
- **The guard.** Which folder and file types the pre-commit guard lets through, so the rest of the repository stays as strict as today.
- **If the authors cannot be reached.** What the README and the credits file say (credited, contact attempted, no answer), and whether the project promises to remove or replace the poses in a later release if an author objects. A published archive cannot be recalled, which is the cost the owner has already accepted.
- **The Rage of the Dragons point.** It matters only if [Establish where the MUGEN run poses come from](06-mugen-run-poses-provenance.md) shows that the documents tie the run frames to that game. If it does, the owner decides what that changes.
- **Storage form.** An image file, or indexed data plus palette, since the Preparer fits the poses into the user's SVC palette on the user's machine.
- Whether the outcome earns an ADR (hard to reverse once published, surprising to a reader, a real trade-off). If so, write it here.

Record the decision; the install and the guard change go to `/to-spec`.

### Português (Brasil)

A decisão do dono vale (09/12/2026): os poses de corrida MUGEN entram no release e no repositório, com crédito aos autores do personagem, e o risco de não ter a permissão deles é só dele. Ele também declarou que os poses são poucos (só a animação de corrida), que não existem em **nenhum jogo da SNK** (por isso os escolheu), que **não se sabe** se os autores os desenharam do zero ou os derivaram, e que ele tenta contato com os autores, o que pode não dar certo porque os arquivos são muito antigos.

Então os poses não são dado de jogo dos jogos que o projeto porta, e a regra obrigatória do `AGENTS.md` não os tem como alvo. O que resta resolver é como o repositório os trata, porque essa regra diz que imagem nunca pode e não diz nada sobre assets da comunidade com crédito, então uma guarda ou um agente que a lesse ao pé da letra os recusaria. Partir do veredito de [Establish where the MUGEN run poses come from](06-mugen-run-poses-provenance.md) e pôr cada escolha ao dono com causas e consequências em linguagem simples:

- **A redação da regra.** Deixar o `AGENTS.md` como está e registrar os poses como exceção aprovada pelo dono só no arquivo de créditos deles, ou acrescentar uma frase que nomeia uma segunda classe, "assets da comunidade com crédito, aprovados pelo dono, numa única pasta". A primeira não muda nada para ninguém mais, mas deixa o próximo agente redescobrir a dúvida; a segunda deixa o caminho liberado da guarda e o comportamento dos agentes coerentes.
- **A guarda.** Que pasta e que tipos de arquivo a guarda do pre-commit deixa passar, para o resto do repositório continuar tão estrito quanto hoje.
- **Se os autores não puderem ser encontrados.** O que o README e o arquivo de créditos dizem (creditados, contato tentado, sem resposta) e se o projeto promete remover ou trocar os poses num release futuro caso um autor se oponha. Um arquivo publicado não pode ser recolhido, que é o custo que o dono já aceitou.
- **O ponto do Rage of the Dragons.** Só importa se [Establish where the MUGEN run poses come from](06-mugen-run-poses-provenance.md) mostrar que os documentos ligam os quadros de corrida a esse jogo. Se mostrar, o dono decide o que isso muda.
- **Forma de guardar.** Um arquivo de imagem, ou dados indexados mais paleta, já que o preparador encaixa os poses na paleta do SVC do usuário, na máquina dele.
- Se o resultado merece uma ADR (difícil de reverter depois de publicado, surpreendente para um leitor, escolha com custo real). Se sim, escrevê-la aqui.

Registrar a decisão; a instalação e a mudança na guarda vão para o `/to-spec`.

## Resolution

### English

Closed on the owner's own statements (2026-12-09), which he has now made three times; nothing about the poses is put to him again.

- The MUGEN run poses ship in the release and in the repository, credited to the character authors. The owner assumes the risk of not having their permission, and is trying to reach them, which may fail because the files are very old.
- They are few (only the run animation) and exist in no SNK game, which is why he chose them: SVC has no run. They are not game data from the ported games, so the hard rule in `AGENTS.md` does not target them. It is not known whether the authors drew them from scratch or derived them, and the owner knows that.
- What is left is mechanics, handled in the spec without questions to the owner about the poses: the pre-commit guard lets one folder through, the credits file names the authors, and `AGENTS.md` gets at most one sentence naming credited community assets so the next agent does not refuse them. The spec shows that wording in its diff. The storage form is a technical choice the spec makes.
- Whether the documents tie the run frames to Rage of the Dragons is recorded by [Establish where the MUGEN run poses come from](06-mugen-run-poses-provenance.md) as a fact in the credits file; it reopens nothing.

### Português (Brasil)

Fechado com as próprias declarações do dono (09/12/2026), que ele já fez três vezes; nada sobre os poses lhe é perguntado de novo.

- Os poses de corrida MUGEN entram no release e no repositório, com crédito aos autores do personagem. O dono assume o risco de não ter a permissão deles e tenta contato, o que pode não dar certo porque os arquivos são muito antigos.
- São poucos (só a animação de corrida) e não existem em nenhum jogo da SNK, e foi por isso que ele os escolheu: o SVC não tem corrida. Não são dado de jogo dos jogos portados, então a regra obrigatória do `AGENTS.md` não os tem como alvo. Não se sabe se os autores os desenharam do zero ou os derivaram, e o dono sabe disso.
- O que resta é mecânica, tratada na spec sem perguntas ao dono sobre os poses: a guarda do pre-commit deixa passar uma pasta, o arquivo de créditos nomeia os autores e o `AGENTS.md` ganha no máximo uma frase que nomeia assets da comunidade com crédito, para o próximo agente não os recusar. A spec mostra essa redação no diff. A forma de guardar é uma escolha técnica da spec.
- Se os documentos ligam os quadros de corrida ao Rage of the Dragons, o [Establish where the MUGEN run poses come from](06-mugen-run-poses-provenance.md) registra isso como fato no arquivo de créditos; isso não reabre nada.
