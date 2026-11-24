---
label: wayfinder:map
title: "Map: Special Operations trio, imported stage by stage / Mapa: trio Operações Especiais, importado etapa por etapa"
status: open
---

# Map: Special Operations trio, imported stage by stage

_Mapa: trio Operações Especiais, importado etapa por etapa. Cada seção traz o inglês primeiro e o português do Brasil logo depois._

Tickets live in [`tickets/`](./tickets/), one file per ticket. See "Wayfinding operations" in `docs/agents/issue-tracker.md` for how to query the frontier, claim, and resolve.

## Destination

Guile, Dhalsim and Chun-Li (SVC Tables 19, 20 and 18) playable in KOF 2003 through every Import Stage of the first Import Round, built template-free (ADR 0005), each stage specified only after the previous one is implemented and approved by the owner, and each stage leaving a Stage Playbook and the four stage counts, so that the Shotos (Ryu, Ken, Dan) can run as the second Import Round.

_PT-BR: Guile, Dhalsim e Chun-Li (Tabelas 19, 20 e 18 do SVC) jogáveis no KOF 2003 em todas as etapas da primeira rodada de importação, feitos sem molde (ADR 0005), cada etapa especificada só depois que a anterior foi implementada e aprovada pelo dono, e cada etapa deixando um Roteiro da etapa e as quatro contagens, para os Shotos (Ryu, Ken, Dan) rodarem como a segunda rodada._

## Notes

- **Living roadmap (overrides "plan, don't do").** This map stays open through the whole Import Round. Each Import Stage is a ticket that resolves into a spec (`/to-spec`), implemented outside the map (`/to-tickets` → `/implement` with `/tdd` and `/code-review`). The next stage graduates from the fog only after the previous stage is implemented, its Stage Playbook written and the owner has approved it.
- **Stage order (owner, 2026-11-23):** selection (portraits and names) → pre-fight (leader and order) and intro → idle stance (every frame against SVC) → movement (ground and air speed) and boxes → normals → reactions (hit, guard, knockdown, wake-up, dizzy) → throws → specials and projectiles → supers and Leader Super → KOF systems (rolls, Guard Cancel, Multi-Shift, MAX) → victory (pose and screen). Sound enters inside each stage, not as a stage of its own.
- **Patterns vs particulars.** At the end of every stage, what repeats across the three becomes the Stage Playbook (tools, the stage's tests, a written procedure and a stage skill kept in the repository, readable by any agent); what belongs to one fighter becomes that fighter's Fighter Declaration.
- **Stage counts**, per stage and per fighter, recorded when each implementation ticket closes: tests written (red/green), edits after the first green, owner rejections, and facts left inferred instead of verified. The second round should show fewer edits, rejections and inferences.
- **Owner proof.** The agent drives red/green wherever it can. The owner judges what only eyes and ears can, at one of three levels chosen per stage: a screenshot; a side-by-side SVC vs KOF 2003 comparison clip (made by a dedicated tool, so it costs no tokens); or opening the game through the Rehearsal shortcut.
- **Carried decisions (2026-11-23, from the superseded [Ryu spec](../../specs/ryu-curated-fighter/spec.md)):** Route B for sound (reclaim the KOF 2003 V pages no descriptor points to; reopened by research 05, see ticket 09); the Exceed becomes a Leader Super (decided for Guile in the guile-adelheid map, ticket 34); behaviour is compared against SVC only on the Shared Repertoire.
- **Architecture:** ADR 0004 (ROM data tables + Native Dispatch Hooks) and ADR 0005 (Curated Tier, no Template Fighter). Selection cells sit in Row 11 right below the last row of common fighters and before the hidden boss rows, with `24×16` px grid thumbnails drawn from each fighter's in-match head sprite and an on/off switch (updated in ticket 07 from guile-adelheid ticket 07). Imported IDs follow guile-adelheid ticket 06 (`$30`-`$3E`, import order).
- **Fact:** the import tools hard-code ID `$30` today (one imported fighter). The trio needs `$30`-`$32`.
- **Skills per session:** `grilling` + `domain-modeling` for grilling tickets, `research` for research tickets, `prototype` for prototype tickets, `to-spec` when a stage ticket closes. One ticket per session (research excepted). Talk to the owner in Brazilian Portuguese; questions through the interactive tool, with causes and consequences.
- **Hard rule:** no game data in git (`AGENTS.md`).

_PT-BR:_
- _**Roteiro vivo (substitui o "planejar, não fazer").** O mapa fica aberto a rodada inteira. Cada etapa é um ticket que vira spec (`/to-spec`), implementada fora do mapa (`/to-tickets` → `/implement` com `/tdd` e `/code-review`). A etapa seguinte sai da névoa só depois que a anterior foi implementada, teve o Roteiro da etapa escrito e foi aprovada pelo dono._
- _**Ordem das etapas (dono, 23/11/2026):** seleção (portraits e nomes) → pré-luta (líder e ordem) e intro → postura parada (cada quadro contra o SVC) → movimentação (velocidade no chão e no ar) e caixas → normais → reações (apanhar, defender, cair, levantar, tontura) → arremessos → especiais e projéteis → supers e Leader Super → sistemas do KOF (esquivas, Guard Cancel, Multi-Shift, MAX) → vitória (pose e tela). O som entra dentro de cada etapa, não como etapa própria._
- _**Padrão e particularidade.** No fim de cada etapa, o que se repete entre os três vira o Roteiro da etapa (ferramentas, os testes da etapa, um procedimento escrito e uma skill da etapa guardada no repositório, legível por qualquer agente); o que é de um só lutador vira a Declaração do lutador._
- _**Contagens da etapa**, por etapa e por lutador, anotadas ao fechar cada ticket de implementação: testes escritos (red/green), edições depois do primeiro verde, reprovações do dono e fatos deixados como inferidos em vez de verificados. A segunda rodada deve ter menos edições, reprovações e inferências._
- _**Prova do dono.** O agente faz red/green sempre que puder. O dono julga o que só olhos e ouvidos julgam, num de três níveis escolhido por etapa: um print; um clipe comparativo lado a lado SVC vs KOF 2003 (feito por ferramenta própria, para não gastar tokens); ou abrindo o jogo pelo atalho do Ensaio._
- _**Decisões herdadas (23/11/2026, da [spec do Ryu](../../specs/ryu-curated-fighter/spec.md) substituída):** Rota B no som (reaproveitar as páginas da V do KOF 2003 sem descritor; reaberta pela pesquisa 05, ver ticket 09); o Exceed vira Leader Super (decidido para o Guile no mapa guile-adelheid, ticket 34); o comportamento só é comparado com o SVC no Repertório Comum._
- _**Arquitetura:** ADR 0004 (tabelas de dados na ROM + Ganchos nativos de despacho) e ADR 0005 (Elenco Curado, sem Lutador-molde). As células de seleção ficam na Linha 11 logo abaixo da última linha de lutadores comuns e antes das linhas ocultas dos chefes, com miniaturas de `24×16` px na grade tiradas da cabeça do sprite de luta e chave liga/desliga (atualizado no ticket 07 em relação ao ticket 07 do mapa guile-adelheid). Os IDs importados seguem o ticket 06 do mesmo mapa (`$30`-`$3E`, ordem de importação)._
- _**Fato:** as ferramentas de importação fixam o ID `$30` hoje (um lutador importado). O trio precisa de `$30`-`$32`._
- _**Skills por sessão:** `grilling` + `domain-modeling` nos tickets de grilling, `research` nos de pesquisa, `prototype` nos de protótipo, `to-spec` quando um ticket de etapa fecha. Um ticket por sessão (exceto pesquisa). Fale com o dono em português do Brasil; perguntas pela ferramenta interativa, com causas e consequências._
- _**Regra obrigatória:** nada dos jogos no git (`AGENTS.md`)._

## Decisions so far

<!-- the index: one line per closed ticket, enough to judge relevance -->

- [What the import tools need to fill IDs $31 and $32](tickets/01-what-slots-31-and-32-need.md): Stage-1 structures already reach `$31`-`$3F`; the tools and contents only reach `$30` and must split into install-once / fill-one-ID with `--id`; selection art offsets collide for all three IDs (needs per-ID art tables); fixed room exists at `$55600`/`$56600`; Chun-Li's tiles span two SVC graphics pairs.
- [Choose how the trio's names are lettered on the selection screen and in the match HUD](tickets/02-trio-name-lettering.md): GUILE, DHALSIM, CHUN-LI spelt from a name alphabet built once from KOF 2003's own font (selection label and HUD plate alike), no per-name letter cutting; missing glyphs (the hyphen) drawn by the agent and approved by screenshot; ADR 0005 gains a clarifying note.
- [Choose how a Stage Playbook, its stage skill and the stage counts are written and kept](tickets/03-stage-playbook-format.md): Playbooks in docs/playbooks/<stage>.md (6 sections), stage skills in .agents/skills/import-stage-<stage>/SKILL.md (3 sections, progressive disclosure), fighter declarations in docs/fighters/<fighter>.md, and dual recording of the four stage counts in tickets and docs/playbooks/stage-counts.md.
- [Whether any KOF 2003 sound reader touches the V pages Route B would reclaim](tickets/05-route-b-pages-unread.md): Yes: a tenth M1 sample table (group 8, `$6AAC`, reader `$0296`) plays 6,172 of the 6,441 pages (58 runs, MAME-confirmed); only 269 pages in 7 runs are safe, conditionally, and just 205 pages (52,480 bytes) are new room beyond the tail. Route B as sized by research 32 does not exist.
- [Inventory the trio's SVC sound profiles by Import Stage](tickets/06-trio-sound-inventory.md): 97 own ranges, 2,360 pages; 97 of 111 free M1 rows and 105 of 1,093 positions; per-stage page budget from intro (131) to victory (217). Fits research 32's 6,441 pages but, after research 05, not the 269 safe ones; only 14 rows left for the Shotos.
- [Measure the trio's SVC victory portraits and KOF 2003's selection grid cells](tickets/10-victory-portraits-and-grid-cells.md): SVC post-match victory illustrations sit in Table 40 (`$071418`, Pair 3, two 128 px-tall layers with A/C and B/D palette pairs at `$5A9938+`, L2 offset by `dx=+39/+50/+55` px); KOF 2003's 3×11 grid is drawn by `BACK DIR` `$012F52` (`$2DD328`/`$2DD408`, `24×16` px cells = 1.5 tiles with colour-15 border, 6 new tiles for Row 11); stage palette loader `$001080` (`$060DEA`) shows `102`–`138` are original team icons (`124`–`129` collide), with `139`–`191` and `229`–`255` free; true SVC `32×32` grid icons sit in `$2AFCA0` (`$0C1FF+`, Pair 0; `$6CD96` was the cursor).
- [Define the selection Import Stage for the trio, ready for /to-spec](tickets/07-selection-stage.md): Row 11 (cells 33–35: Guile `$30`, Dhalsim `$31`, Chun-Li `$32` at `Y_top=208..223`, normal row limit `11`) placed below Row 10 and before the hidden boss rows; `24×16` px grid thumbnails drawn from standing idle Frame 0 heads (6 tiles, palettes `229`–`231` in `$060DEA`); `7×8` (`112×128` px) portraits and `2×7` (`32×112` px) order strips cropped from SVC Table 40 victory illustrations with default A/C palettes (portraits in free `$060DEA` slots `140`–`145`, strips in `$060FEA` slots `116`–`121`); `32×32` team icons from SVC `$2AFCA0` (palettes `150`–`152` = `102+ID`); four 64-entry Group `$2C` lookup tables; KOF 2003 Name Alphabet labels; native UI SFX only; automated screenshot proof and full red/green + playbook done criteria.

- **Selection implementation evidence (2026-11-24):** tickets [04](../../specs/special-ops-selection/issues/04-guile-selection-assets.md), [05](../../specs/special-ops-selection/issues/05-dhalsim-selection-assets.md), [06](../../specs/special-ops-selection/issues/06-chunli-selection-assets.md) carry the clean per-ID pipeline and source corrections. The owner approved the donor portraits, strips, icons and head crops for all three. Runtime visual gates remain separate. Owner layout decision: move the center grid up 16 px and center TIME COUNT in the footer. Future request: a manual crop tool using keyboard arrows, to refine framing; this is a follow-up, not part of the current asset tickets. / _Os tickets registram pipeline limpo e correções de fontes; o dono aprovou as prévias dos três. A prova visual rodando é separada. Decisão: subir a grade central 16 px e centralizar TIME COUNT no rodapé. Pedido futuro: ferramenta para ajustar recortes com as setas, fora dos tickets atuais._

- [Trio selection verification](../../specs/special-ops-selection/verification.md): tickets 04–06 implemented; native P1/P2 and order captures available, final grid raised 16 px with footer TIME COUNT, clean Rehearsal launcher checked. Ticket 07 retains reusable capture-matrix consolidation. / _Tickets 04–06 implementados; provas nativas P1/P2 e ordem disponíveis, grade elevada 16 px, relógio no rodapé e atalho limpo conferido. A consolidação da matriz reutilizável fica no ticket 07._

## Not yet specified

<!-- Fog of war: in-scope investigations that will sharpen as the frontier advances -->
- **Every Import Stage after selection** (pre-fight and intro, idle stance, movement and boxes, normals, reactions, throws, specials and projectiles, supers and Leader Super, KOF systems, victory). Each graduates into its own stage ticket only after the previous stage is approved.
- **Dhalsim's divergent physics and body:** floaty jump arc (the ADR 0004 example of a universal state overridden in C), stretching limbs that move hurtboxes, teleport with no KOF counterpart. Sharpens at the movement, normals and specials stages.
- **Guile's charge supers:** still undescribed since guile-adelheid ticket 35; due at the supers stage.
- **Which proof level each stage uses** (screenshot, comparison clip, in-game), decided inside each stage ticket.
- **Closing the Import Round:** what the owner checks before calling the trio done and opening the Shotos round.
- **Selection grid full redesign (Ticket 11):** [Redesign the character selection screen with T-layout for imported teams](tickets/11-selection-grid-redesign.md), scheduled for future adjustment after initial rounds succeed, implementing the owner's approved [T-Layout design](../../ideas/selection-grid-t-layout.md) (12 Capcom fighters across symmetrical upper wings).

_PT-BR:_
- _**Toda etapa depois da seleção** (pré-luta e intro, postura parada, movimentação e caixas, normais, reações, arremessos, especiais e projéteis, supers e Leader Super, sistemas do KOF, vitória). Cada uma vira ticket de etapa só depois que a anterior for aprovada._
- _**Física e corpo divergentes do Dhalsim:** arco de pulo flutuante (o exemplo da ADR 0004 de estado universal sobrescrito em C), membros que esticam e movem as caixas de dano, teleporte sem equivalente no KOF. Fica nítido nas etapas de movimentação, normais e especiais._
- _**Supers de carga do Guile:** ainda não descritos desde o ticket 35 do mapa guile-adelheid; entram na etapa de supers._
- _**Qual nível de prova cada etapa usa** (print, clipe comparativo, jogo aberto), decidido dentro de cada ticket de etapa._
- _**Fechamento da rodada:** o que o dono confere antes de dar o trio por pronto e abrir a rodada dos Shotos._
- _**Redesenho completo da grade de seleção (Ticket 11):** [Redesenhar a tela de seleção de personagens com layout em T para os times importados](tickets/11-selection-grid-redesign.md), programado para ajuste futuro após o sucesso das rodadas iniciais, implementando o design aprovado pelo dono em [Layout em T](../../ideas/selection-grid-t-layout.md) (12 lutadores da Capcom em asas superiores simétricas)._

## Out of scope

<!-- Ruled beyond the destination -->
- The second Import Round (Shotos: Ryu, Ken, Dan) itself: it gets its own map once this one closes. / _A segunda rodada (Shotos: Ryu, Ken, Dan) em si: ganha mapa próprio quando este fechar._
- Any other team of the drafts and the full widescreen selection-screen redesign (guile-adelheid ticket 07). / _Qualquer outro time dos rascunhos e o redesenho completo da tela de seleção para widescreen (ticket 07 do mapa guile-adelheid)._
- Audio Routes E and F, the local Versus mode with SVC rules, online rollback. / _As rotas de áudio E e F, o Versus local com regras do SVC, o online com rollback._
