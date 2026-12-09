---
id: "07"
title: "Decide how the MUGEN run poses fit the no-game-data rule"
label: wayfinder:grilling
mode: HITL
status: open
assignee:
blocked_by: ["06"]
research:
---

# 07 Decide how the MUGEN run poses fit the no-game-data rule

## Question

On 2026-12-09 the owner decided that the MUGEN run poses ship in the release and in the repository, with credit, and assumed alone the risk of not waiting for the authors' permission. The hard rule in `AGENTS.md` says the repository never contains anything from the games or derived from them, and names images explicitly. _This may contradict that rule, depending on the verdict of [Establish where the MUGEN run poses come from](06-mugen-run-poses-provenance.md), and is worth settling before any file moves._

Start from that verdict, then settle, with the causes and consequences of each option put to the owner in plain language:

- **If the poses were drawn originally:** they are the community's work, not the games'. Decide the folder they live in, how the pre-commit guard tells them apart from game images (an allowed path, with the guard rejecting everything else under the usual extensions), and the wording of the credits file.
- **If any frame derives from a game, or it is not established:** the options are to amend the hard rule for this folder with an ADR and keep shipping; to ship a converter so the poses are built on the user's machine from the user's own MUGEN download, never redistributed; or to leave the poses out of `v0.1.0-preview`. Each has a cost: the first weakens the one rule every other decision relies on, the second makes the release depend on the user finding the packages, the third leaves Guile and Chun-Li without the run cycle in the first release.
- What form the poses are stored in (an image file or indexed data plus palette), since the Preparer fits them into the user's SVC palette on the user's machine.
- Whether the outcome earns an ADR (hard to reverse once published, surprising to a reader of `AGENTS.md`, a real trade-off): if so, write it here.

Record the decision; the install and the guard change go to `/to-spec`.

### Português (Brasil)

Em 09/12/2026 o dono decidiu que os poses de corrida MUGEN entram no release e no repositório, com crédito, e assumiu sozinho o risco de não esperar a permissão dos autores. A regra obrigatória do `AGENTS.md` diz que o repositório nunca contém nada dos jogos nem derivado deles, e cita imagens de forma explícita. _Isso pode contradizer a regra, conforme o veredito de [Establish where the MUGEN run poses come from](06-mugen-run-poses-provenance.md), e vale resolver antes de qualquer arquivo mudar de lugar._

Partir desse veredito e depois resolver, com as causas e consequências de cada opção postas ao dono em linguagem simples:

- **Se os poses foram desenhados originalmente:** são trabalho da comunidade, não dos jogos. Decidir a pasta onde ficam, como a guarda do pre-commit os distingue de imagens de jogo (um caminho liberado, com a guarda rejeitando todo o resto nas extensões de sempre) e o texto do arquivo de créditos.
- **Se algum quadro deriva de um jogo, ou não ficou estabelecido:** as opções são alterar a regra obrigatória para essa pasta por uma ADR e seguir distribuindo; distribuir um conversor que monta os poses na máquina do usuário a partir do download MUGEN do próprio usuário, sem redistribuir; ou deixar os poses fora da `v0.1.0-preview`. Cada uma tem custo: a primeira enfraquece a única regra de que todas as outras decisões dependem, a segunda faz o release depender de o usuário achar os pacotes, a terceira deixa Guile e Chun-Li sem o ciclo de corrida no primeiro release.
- Em que forma os poses são guardados (arquivo de imagem ou dados indexados mais paleta), já que o preparador os encaixa na paleta do SVC do usuário, na máquina dele.
- Se o resultado merece uma ADR (difícil de reverter depois de publicado, surpreendente para quem lê o `AGENTS.md`, escolha com custo real): se sim, escrevê-la aqui.

Registrar a decisão; a instalação e a mudança na guarda vão para o `/to-spec`.
