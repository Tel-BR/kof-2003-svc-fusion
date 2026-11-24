---
id: "02"
title: "Choose how the trio's names are lettered on the selection screen and in the match HUD"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: owner
blocked_by: []
---

# 02 Choose how the trio's names are lettered on the selection screen and in the match HUD

## Question

Two earlier decisions disagree. Guile-adelheid ticket 12 (2026-11-16) chose KOF 2003's own letters for the name label and the match HUD name, with new tiles only for missing letters; the tool that did it cuts letters out of other fighters' plates. ADR 0005 (2026-11-22) rejects name plates "stitched from borrowed tiles" and asks for genuine typography. Which way do GUILE, DHALSIM and CHUN-LI get lettered, in the 7×1-tile selection label and in the fix-layer HUD plate, and where do the letter tiles come from?

_PT-BR:_

## Pergunta

Duas decisões anteriores discordam. O ticket 12 do mapa guile-adelheid (16/11/2026) escolheu as letras do próprio KOF 2003 para o nome na seleção e no placar, com tiles novos só para letras que faltassem; a ferramenta que fez isso recorta letras das placas de outros lutadores. A ADR 0005 (22/11/2026) rejeita placas "costuradas com tiles emprestados" e pede tipografia genuína. Como GUILE, DHALSIM e CHUN-LI são escritos, no nome de 7×1 tiles da seleção e na placa da camada fixa do placar, e de onde vêm os tiles das letras?


## Resolution

Decided with the owner on 2026-11-23.

- **Source: the KOF 2003 alphabet.** Each of the two KOF 2003 name fonts (the 7×1-tile selection label, drawn as sprites in animation group `$2C`, and the fix-layer HUD plate) is turned once into a declared **alphabet**: one glyph per letter, read from the owner's own files at build time. Every imported name, GUILE, DHALSIM, CHUN-LI and later the Shotos, is spelt from that alphabet. Per-name lists of "letter N of fighter X's plate" (as `name_plate.py` does today for Guile and Hugo) go away. The trio's names look like the rest of the KOF 2003 roster, not like SVC.
- **Same rule in both places.** The selection label and the HUD plate both use their KOF 2003 alphabet, so the name keeps one look from selection to match. That means two writers (sprite and fix layer), one rule.
- **Spelling: GUILE, DHALSIM, CHUN-LI**, with the hyphen.
- **Missing glyphs are drawn by the agent** in the font's own style (same height and outline), and the owner approves them from a screenshot. The hyphen is the expected case; the letters of the three names all appear in KOF 2003 roster names. Drawn glyphs are project art, not game data, so they may live in git.
- **ADR 0005 is clarified, not replaced:** a dated note says an alphabet built once from KOF 2003's own font and used to spell any name counts as genuine typography; what the ADR rejects is a plate patched per name from other fighters' plates.

**Left for the selection stage (ticket 07) and the implementation:** extracting the selection-label alphabet (never done; only the HUD plate was), whether DHALSIM fits the 7-tile plate with the 6-pixel edge, and where the drawn hyphen tile is stored.

_PT-BR:_

## Resolução

Decidido com o dono em 23/11/2026.

- **Origem: o alfabeto do KOF 2003.** Cada uma das duas fontes de nome do KOF 2003 (o nome de 7×1 tiles da seleção, em sprites no grupo `$2C`, e a placa do placar na camada fixa) vira uma vez um **alfabeto** declarado: um glifo por letra, lido dos arquivos do próprio dono na hora do build. Todo nome importado, GUILE, DHALSIM, CHUN-LI e depois os Shotos, é escrito com esse alfabeto. Somem as listas por nome de "letra N da placa do lutador X" (como o `name_plate.py` faz hoje para Guile e Hugo). Os nomes do trio ficam com a cara do elenco do KOF 2003, não do SVC.
- **Mesma regra nos dois lugares.** Seleção e placar usam cada um o seu alfabeto do KOF 2003, para o nome ter uma cara só da seleção à luta. São dois escritores (sprite e camada fixa), uma regra.
- **Grafia: GUILE, DHALSIM, CHUN-LI**, com hífen.
- **Glifo que faltar é desenhado pelo agente** no estilo da fonte (mesma altura e contorno), e o dono aprova por print. O hífen é o caso esperado; as letras dos três nomes aparecem em nomes do elenco do KOF 2003. Glifos desenhados são arte do projeto, não dado do jogo, e podem ir para o git.
- **A ADR 0005 é esclarecida, não substituída:** uma nota datada diz que um alfabeto montado uma vez a partir da fonte do próprio KOF 2003 e usado para escrever qualquer nome conta como tipografia genuína; o que a ADR rejeita é a placa remendada nome a nome com pedaços das placas de outros lutadores.

**Fica para a etapa de seleção (ticket 07) e a implementação:** extrair o alfabeto do nome da seleção (nunca feito; só a placa do placar foi), se DHALSIM cabe na placa de 7 tiles com a borda de 6 pixels, e onde fica guardado o tile do hífen desenhado.
