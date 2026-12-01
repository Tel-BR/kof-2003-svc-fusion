---
id: 02
title: "Complete fighter and stage inventory"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: antigravity
blocked_by: []
research:
---

## Question

Which entries make up the complete Versus selection? Start from the official playable MVS roster, including fighters unlocked by built-in codes, and count both versions of each Shared Character. Decide how the selection presents the two versions and whether stage variations such as alternate times of day get their own entries. [Rosters in both directions](../../base-direction/tickets/03-rosters-both-directions.md)

_PT-BR: quais entradas compõem a seleção completa do Versus? Partir do elenco jogável oficial do MVS, incluindo lutadores liberados por códigos do jogo, e contar as duas versões de cada personagem compartilhado. Decidir como a seleção apresenta essas duas versões e se variações de cenário, como horários diferentes do dia, ganham entradas próprias._ [Rosters in both directions](../../base-direction/tickets/03-rosters-both-directions.md)

## Resolution

Decided with the owner on 2026-12-01. This inventory defines the complete target selection of fighters and stages for local Versus across both Base Games.

- **Complete fighter inventory — 72 selectable entries (36 KOF 2003 + 36 SVC Chaos).**
  - **60 visible slots on the select grid (representing 66 fighter entries):**
    - *KOF 2003 Exclusive Characters (28):* All 26 regular exclusive fighters plus the 2 MVS code-unlocked mid-boss/boss fighters (**Kusanagi**, **Chizuru Kagura**).
    - *SVC Chaos Exclusive Characters (26):* All 18 regular exclusive fighters (12 Capcom + 6 SNK) plus the 8 MVS code-unlocked mid-bosses (**Geese Howard**, **Goenitz**, **Mars People**, **Orochi Iori**, **Dan Hibiki**, **Demitri Maximoff**, **Zero**, **Violent Ken**).
    - *Shared Characters (6 slots → 12 Character Versions):* **Kyo Kusanagi**, **Iori Yagami**, **Terry Bogard**, **Ryo Sakazaki**, **Kim Kaphwan**, and **Mai Shiranui** (each present in both a KOF 2003 version and an SVC Chaos version).
    - All 10 stock-MVS code-unlocked fighters are directly visible and selectable in Versus without requiring secret MVS button/stick codes.
  - **6 hidden-region final/overpower boss entries (no visible frame and no secret code):**
    - *KOF 2003 (2):* **Adelheid Bernstein**, **Mukai** (Maki Kagura remains non-playable as a standalone fighter).
    - *SVC Chaos (4):* **Serious Mr. Karate**, **Shin Akuma**, **Princess Athena** (1986, distinct from KOF 2003's Athena Asamiya), **Red Arremer**.
    - These 6 overpower final bosses sit in an unmarked hidden region of the character select screen — no secret input code is required; players simply move the cursor into the hidden region and confirm. Because these 6 were not code-selectable on stock MVS, verifying and completing any missing playable data is handled when their future implementation stage arrives.
- **Shared Character version selection (Start-hold rule).**
  - Each Shared Character occupies a single slot on the select grid.
  - *Symmetry across both Base Games:* Normal confirmation selects the **chosen Base Game's native Character Version**; **holding Start while confirming** on that slot selects the **Donor Game's Character Version**, with live visual feedback (portrait/indicator switching while Start is held). In all cases, both Character Versions play under the **chosen Base Game's rules** (for example, holding Start on Terry in KOF 2003 mode selects SVC Terry playing under KOF 2003 rules; holding Start on Terry in SVC Chaos mode selects KOF 2003 Terry playing under SVC Chaos rules).
  - *KOF 2003 3v3 team restriction (updates [Rules fidelity in local Versus](01-rules-fidelity.md)):* Selecting one Character Version of a Shared Character **blocks the other version on that same 3-person team** (at most one version of each Shared Character per team). P1 and P2 remain free to pick opposite or identical versions against each other.
- **Complete stage inventory (future implementation phase).**
  - **All regular stages and all boss stages** from both games belong to the complete Versus stage inventory, to be implemented in a future stage phase.
  - **Time-of-day variations get their own separate entries** in the Versus stage list.
  - *KOF 2003 (MVS):* All 7 regular locations (**Japan**, **China**, **Korea**, **Mexico**, **Egypt**, **Czech Republic / Prague**, **New Zealand**) with each alternate time-of-day / lighting variation (such as Day / Evening / Night versions of China, Czech Republic, Egypt, etc.) listed as its own entry, plus all boss stages (**Sky Noah**, **Chizuru & Maki's shrine/cave**, **Mukai's final arena**, and **Kusanagi's mid-boss stage** if distinct in the MVS stage table). Exact MVS stage IDs and variant counts will be confirmed directly from the ROM stage table during the stage implementation spec.
  - *SVC Chaos (MVS) — 10 entries:* All 8 fixed-time standard stages (**Factory Abandoned**, **Station Obsolete**, **Green of Forest**, **Nude Place / Church**, **Crystal Shrine**, **Power Generation Room**, **Blockade Space**, **Guardian Dogs Temple**) plus both secret final boss stages (**Athena's Holy World** and **A Village in the Maniac World**).

_PT-BR:_

## Resolução

Decidido com o dono em 01/12/2026. Este inventário define a seleção completa de lutadores e cenários do modo Versus local nos dois Jogos Base.

- **Inventário completo de lutadores — 72 entradas selecionáveis (36 KOF 2003 + 36 SVC Chaos).**
  - **60 slots visíveis na grade de seleção (representando 66 entradas de lutadores):**
    - *Personagens Exclusivos do KOF 2003 (28):* Todos os 26 lutadores exclusivos normais mais os 2 subchefes/chefes liberados por código no MVS (**Kusanagi**, **Chizuru Kagura**).
    - *Personagens Exclusivos do SVC Chaos (26):* Todos os 18 lutadores exclusivos normais (12 Capcom + 6 SNK) mais os 8 subchefes liberados por código no MVS (**Geese Howard**, **Goenitz**, **Mars People**, **Orochi Iori**, **Dan Hibiki**, **Demitri Maximoff**, **Zero**, **Violent Ken**).
    - *Personagens Compartilhados (6 slots → 12 Versões do Personagem):* **Kyo Kusanagi**, **Iori Yagami**, **Terry Bogard**, **Ryo Sakazaki**, **Kim Kaphwan** e **Mai Shiranui** (cada um disponível nas versões KOF 2003 e SVC Chaos).
    - Todos os 10 lutadores originalmente liberados por código no MVS ficam diretamente visíveis e selecionáveis no Versus, sem exigir códigos secretos.
  - **6 chefes finais "overpower" na região oculta da tela (sem moldura visível e sem código secreto):**
    - *KOF 2003 (2):* **Adelheid Bernstein**, **Mukai** (Maki Kagura segue não jogável como lutadora avulsa).
    - *SVC Chaos (4):* **Serious Mr. Karate**, **Shin Akuma**, **Princesa Athena** (1986, distinta de Athena Asamiya do KOF 2003), **Red Arremer**.
    - Esses 6 chefes finais ficam em uma região oculta sem slot visível na tela de seleção — sem necessidade de código especial; basta mover o cursor até a região correta e confirmar. Como não eram selecionáveis por código no MVS padrão, a verificação e complementação de dados jogáveis que faltarem fica para a etapa futura de implementação deles.
- **Seleção das versões dos Personagens Compartilhados (regra de segurar Start).**
  - Cada Personagem Compartilhado ocupa um único slot na grade de seleção.
  - *Simetria nos dois Jogos Base:* A confirmação normal seleciona a **Versão do Personagem nativa do Jogo Base escolhido**; **segurar Start ao confirmar** sobre esse slot seleciona a **Versão do Personagem do Jogo Doador**, com retorno visual imediato (troca de retrato/indicador enquanto Start estiver pressionado). Em qualquer caso, as duas versões lutam sob as **regras do Jogo Base escolhido** (por exemplo, segurar Start no Terry no modo KOF 2003 escolhe o Terry do SVC jogando sob as regras do KOF 2003; segurar Start no Terry no modo SVC Chaos escolhe o Terry do KOF 2003 jogando sob as regras do SVC Chaos).
  - *Restrição no 3x3 do KOF 2003 (atualiza [Rules fidelity in local Versus](01-rules-fidelity.md)):* Escolher uma Versão do Personagem de um Personagem Compartilhado **bloqueia a outra versão no mesmo time de 3** (no máximo uma versão por trio). P1 e P2 continuam livres para escolher versões opostas ou iguais entre si.
- **Inventário completo de cenários (fase futura de implantação).**
  - **Todos os cenários normais e todos os cenários de chefe** dos dois jogos entram no inventário completo do Versus, para implantação em uma fase futura dedicada a cenários.
  - **Variações de horário do dia ganham entradas próprias** na lista de cenários do Versus.
  - *KOF 2003 (MVS):* Todos os 7 locais normais (**Japão**, **China**, **Coreia**, **México**, **Egito**, **República Tcheca / Praga**, **Nova Zelândia**) com cada variação de horário/iluminação (como dia/tarde/noite de China, República Tcheca, Egito etc.) como entrada separada, mais todos os cenários de chefe (**Sky Noah**, **templo/caverna de Chizuru & Maki**, **arena final do Mukai** e o **cenário de subchefe do Kusanagi**, se distinto na tabela de cenários do MVS). Os IDs exatos de cenário e a contagem de variações serão conferidos diretamente na tabela de cenários da ROM na especificação de implementação de cenários.
  - *SVC Chaos (MVS) — 10 entradas:* Todos os 8 cenários padrão de horário fixo (**Factory Abandoned**, **Station Obsolete**, **Green of Forest**, **Nude Place / Church**, **Crystal Shrine**, **Power Generation Room**, **Blockade Space**, **Guardian Dogs Temple**) mais os 2 cenários secretos de chefe final (**Athena's Holy World** e **A Village in the Maniac World**).
