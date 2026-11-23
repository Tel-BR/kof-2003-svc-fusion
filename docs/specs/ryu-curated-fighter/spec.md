---
title: "Ryu as the first template-free Curated Tier fighter in Imported Slot $30"
triage: wontfix
---

# Ryu as the first template-free Curated Tier fighter in Imported Slot $30

_PT-BR: a versão em português fica logo depois da versão em inglês._

> **Superseded (2026-11-23).** The owner replaced the one-fighter-at-a-time plan with a phased import of three fighters at once (the Special Operations trio: Guile, Dhalsim, Chun-Li), mapped under `docs/wayfinder/`. The decisions of 2026-11-23 recorded here still hold: Route B for sound, the Exceed as a Leader Super, and SVC comparison limited to the shared repertoire. No tickets were cut from this spec.
>
> _**Substituída (23/11/2026).** O dono trocou o plano de um lutador por vez por uma importação em etapas de três lutadores ao mesmo tempo (o trio de Operações Especiais: Guile, Dhalsim, Chun-Li), mapeada em `docs/wayfinder/`. As decisões de 23/11/2026 registradas aqui continuam valendo: Rota B no som, Exceed como Leader Super e comparação com o SVC só no repertório comum. Nenhum ticket foi gerado a partir desta spec._

## Problem Statement

The Guile and Hugo prototypes proved that the automated pipeline can extract and compile an Exclusive Character in under a minute, but they ran on a Template Fighter (Ash Crimson, Slot `$00`). The result was a hybrid the owner rejected: Ash's voices, a name plate spliced from other fighters' letters, Kyo's victory screen, and engine flags inherited from Ash that mixed crouching normals with short hops. ADR 0005 retired the Template Fighter and chose a Curated Tier of 4–8 fighters, each built "the right way". Ryu (SVC Chaos Table 16) is the first of them, so the project now needs one complete, faithful Imported Character that shows the template-free architecture works end to end and can be repeated for the next fighters.

## Solution

Ryu is selectable in Imported Slot `$30` of the native KOF 2003 port and fights like SVC Chaos's Ryu inside KOF 2003's rules. The slot is configured from scratch: its own state table, command list, projectile and effect tables and presentation entries, with no entry pointing at any original fighter's character-specific code or data. Ryu's animations, frames, boxes, displacements, spawns and sound triggers come from SVC Table 16 through the deterministic extractor and compiler. His own moves, command reading, projectiles and super logic run in a dedicated native C state machine. He speaks only with his own complete SVC voice profile, placed in KOF 2003 V pages that nothing references. He is drawn with his own SVC art: sprites and selection portraits in the Added Space, name plate and typography in the S ROM. The owner tries him through the Rehearsal shortcut.

## User Stories

1. As the project owner, I want Ryu selectable on the character select screen in Slot `$30`, so that the first Curated Tier fighter can be played.
2. As the project owner, I want Ryu built without any Template Fighter, so that nothing of Ash, Kyo or any other KOF 2003 fighter leaks into him.
3. As the project owner, I want Ryu to feel like SVC Chaos's Ryu, so that the Curated Tier delivers the arcade-quality result ADR 0005 promised.
4. As a player, I want Ryu's idle, walk, crouch and turn animations to match SVC, so that he looks right from the first second.
5. As a player, I want Ryu's jumps (neutral, forward, back) to use his own animations, so that his movement does not look borrowed.
6. As a player, I want KOF 2003's hop, hyper hop and super jump to use Ryu's own frames, so that he plays by KOF rules without visual mismatch.
7. As a player, I want Ryu's crouching normals and his short hops never to be confused, so that the `$025BDC` mix-up of the prototypes cannot come back.
8. As a player, I want every standing, crouching and jumping normal of Ryu (close and far where SVC has both) to have SVC's frames, durations and hitboxes, so that his normals hit and whiff where they should.
9. As a player, I want Ryu's command normals to come out with SVC's inputs, so that his repertoire is complete.
10. As a player, I want Hadouken (`↓↘→ + P`) to come out with a projectile that travels, hits and disappears like SVC's, so that his signature special works.
11. As a player, I want Shoryuken (`→↓↘ + P`) with SVC's rise, invincibility and landing, so that it works as an anti-air.
12. As a player, I want Tatsumaki Senpukyaku (`↓↙← + K`) on the ground, and in the air where SVC has it, with SVC's travel and hits, so that it plays as in SVC.
13. As a player, I want every other special Ryu has in SVC to be present, so that nothing of his moveset is silently missing.
14. As a player, I want Shinku Hadouken (`↓↘→↓↘→ + P`) as a super that spends KOF 2003 stocks and shows the super flash, so that his supers fit KOF's gauge.
15. As a player, I want every other SVC super of Ryu as a stock super, so that his super list is complete.
16. As a player, I want Ryu's SVC Exceed as a Leader Super available only when Ryu leads the team, so that it stays his rare strongest move without a new gauge (owner decision, 2026-11-23).
17. As a player, I want KOF 2003's input leniency for Ryu's motions, so that his commands feel like the rest of the roster.
18. As a player, I want Ryu's throws with his own animations and voices, so that grabbing does not look or sound borrowed.
19. As a player, I want Ryu's evasive rolls, guard cancel roll and guard cancel attack built from his SVC data as ADRs 0002 and 0003 require, so that KOF systems work with his body.
20. As a player, I want Ryu's cancels (normal into special, special into super) to follow what SVC's data allows, so that his combos are his own (ADR 0003).
21. As a player, I want Ryu to take hits, block, get knocked down, wake up and get dizzy with his own animations, so that reactions never show another fighter.
22. As a player, I want Multi-Shift and tag entries and exits to use Ryu's own frames, so that team play does not break him.
23. As a player, I want Ryu's round intro and victory pose to be his own, so that the match starts and ends in character.
24. As a player, I want Ryu's victory screen to show his own art and text instead of Kyo's, so that winning feels finished.
25. As a player, I want every voice SVC's Ryu has — light and heavy attack voices, special and super shouts, throw, hurt, knockout, taunt, intro and win lines — so that he sounds complete.
26. As a player, I want never to hear another fighter's voice from Ryu, so that the Ash-voice bleed of the prototypes is gone.
27. As a player, I want shared combat effects (steps, swings, impacts, guard) to keep KOF 2003's sounds, so that Ryu sounds consistent with the rest of the game.
28. As a player, I want Ryu's selection portrait, order-select strip and team icon drawn from his own SVC art, so that selection looks native.
29. As a player, I want Ryu's name plate under the life bar drawn with genuine lettering instead of letters cut from other names, so that the HUD looks authentic.
30. As a player, I want Ryu's colours (one per selection button) to come from SVC's palettes, so that his alternate colours are his own.
31. As a tester, I want a scripted match on the native player to record, frame by frame, Ryu's state, action, displayed pose, position, boxes, spawns and sound requests, so that behaviour is checked by comparison, not by eye.
32. As a tester, I want that trace compared action by action against a MAME capture of Ryu in SVC, so that frame and timing differences are caught.
33. As a tester, I want the compared script to use only things both games share — nothing exclusive to SVC or to KOF 2003 — so that the comparison can pass at all (owner decision, 2026-11-23).
34. As a tester, I want KOF-only behaviours (rolls, guard cancels, Multi-Shift, Leader Super, MAX) checked on the native trace alone, so that they are verified without a reference that does not exist.
35. As a tester, I want the first divergent frame reported with its action and field, so that a failure points straight at its cause.
36. As a tester, I want the trace to assert that no sound request resolves to another fighter's sample and no state entry reaches another fighter's own routine, so that bleed is caught automatically.
37. As a tester, I want the `--verify` oracle to keep checking 100% of the original KOF 2003 engine while skipping only Ryu's registered hook addresses, so that the native code cannot hide a regression.
38. As a contributor, I want all 485 animation index entries of Table 16 accounted for — bound to a universal action, bound to one of Ryu's own states, or listed as unused with a reason — so that nothing is dropped silently.
39. As a contributor, I want that account generated by the tools rather than maintained by hand, so that the banned manual dictionaries do not return.
40. As a contributor, I want Ryu's build to be one deterministic command over my own dumps in `private/`, so that I can reproduce it.
41. As a contributor, I want Ryu's C state machine readable and self-contained, so that I can read one fighter without reading the others.
42. As the implementer of the next Curated Tier fighter, I want the fighter registry and Ryu's module to be the pattern I copy, so that Ken or Chun-Li do not need new plumbing.
43. As a contributor, I want every sample placement recorded in the sound ledger with offset, size, hash, descriptor and sound word, so that the V region stays auditable.
44. As the project owner, I want the reclaimed V pages proved unread by the original game before any sample is written there, so that no KOF 2003 sound can break.
45. As the project owner, I want work to stop and come back to me with options if that proof fails or the space runs out, so that no other audio route is built without my decision.
46. As the project owner, I want the Rehearsal shortcut repointed at the Ryu candidate when the work ends, so that I can test him with a double-click.
47. As the project owner, I want no game data in git, so that the hard rule of `AGENTS.md` holds: only hashes, addresses, sizes and counts are recorded.
48. As the project owner, I want the Guile and Hugo prototype hooks removed from Slot `$30`, so that Ryu's slot carries nothing of the archived Template Fighter work.

## Implementation Decisions

### Slot and identity

- Ryu takes Imported Slot `$30`. The Guile and Hugo prototype code that occupies it (Template Fighter scaffolding, tag-sniffing between the two) is retired from the slot, as recorded in the legacy archive.
- The slot is configured from scratch: its own 721-entry state table, projectile and effect tables, command list, presentation entries and per-fighter data. No entry may point at an original fighter's character-specific routine or data. The presentation map resolves `$30` to itself.
- Universal states (`$00`–`$6F`) run on KOF 2003's shared engine routines, fed only by Ryu's own compiled data (ADR 0004). Shared engine routines are not Template Fighter logic; another fighter's tables or flags are. Any universal state whose result diverges from SVC on the Shared Repertoire gets a Native Dispatch Hook.

### Static data pipeline

- Source: SVC Chaos Table 16, read by the extractor from the owner's decrypted program. Measured counts: 1,222 records, 397 poses, 485 animation index entries resolving to 299 distinct scripts, 2,051 steps (1,222 frames, 495 boxes, 288 holds, 11 loops, 13 spawns, 12 sound triggers using 11 distinct codes, 10 displacements), zero unknown opcodes.
- The compiler turns those scripts into KOF 2003 step scripts, 6-byte boxes, the action `$3FF` pushbox set and normalized displacements, relocated into Slot `$30`.
- A generated coverage account lists all 485 index entries with their binding: universal action (from the compiler's universal state matrix), one of Ryu's own states, or unused with a reason. It is produced by the tools from the extracted data and the state machine's declared bindings, never typed by hand. Counts go in git; anything carrying game data stays in `private/`.
- Ryu's own move animations are identified from SVC's own move records and confirmed by MAME capture, as the Guile reader inventory did.

### Native state machine

- One dedicated C module for Ryu among the authored fighter sources (ADR 0005 names it `ryu_state`). It owns command evaluation, special and super states, projectiles and child objects, throws, the Leader Super, and every universal-state override Ryu needs.
- States follow KOF 2003's coroutine protocol already documented in the hooks header: the table entry runs once on the state commit and points the object at its per-frame continuation; hooks enter by JSR and leave like an RTS; 68000 engine helpers are run to completion through the existing call-68k bridge, never called as C functions.
- Command reading uses the input descriptor and input-change ring with KOF 2003's leniency windows. Ryu has no charge moves.
- A fighter-agnostic registry, split from fighter code, maps each imported slot to its fighter module and owns the `--verify` whitelist. Ryu's module exposes a single registration entry point; its states stay private. No fighter is identified by sniffing tags or name lengths: the slot identifies the fighter.
- Move list: Hadouken, Shoryuken, Tatsumaki Senpukyaku (ground, and air if SVC has it), every other special in SVC's move records, Shinku Hadouken and every other SVC super as stock supers, and the Exceed as a Leader Super (owner decision, 2026-11-23, same rule as Guile's Sonic Hurricane). What a Leader Super costs and whether it is marked in data or code is measured during implementation, as ticket 34 left open.
- Evasive rolls follow ADR 0002; cancels come from SVC data per ADR 0003.

### Sound profile

- Owner decision, 2026-11-23: Route B of research 32 — reclaim the KOF 2003 V pages no descriptor points to (6,441 pages, 1,648,896 bytes, 65 runs, longest 100,352 bytes).
- Ryu's complete profile: 25 own V ranges, 153,344 bytes, 599 pages (attack voices 1,792; attack tier 2 3,328; hurt, launch, KO 18,688; taunt, throw, break-fall 12,288; move voices 67,840; voices with no static trigger 49,408). It uses 25 of the 111 free M1 descriptor rows and 25 of the 1,093 free 68000 request positions.
- Before placement, a verification proves that no original reader touches the reclaimed pages (research 32 marks 6,235 of them as only inferred dead), as ticket 09 did for the tail. If the proof fails, or the pages do not hold the profile, work stops and returns to the owner with options and costs.
- Placement: each sample whole, page-aligned, inside one run, never crossing a 1 MiB boundary; first-fit-decreasing; one descriptor and one request position per range; every placement recorded in the sound ledger.
- Ryu's sound codes point only at his own samples. Shared combat effects keep the KOF 2003 code of the equivalent action (ledger rule 2). Voices with no static trigger are requested by the state machine at the moments the MAME voice-role capture confirms.
- For Curated Tier fighters this supersedes ledger rules 1 (attack voices only), 3 (no conditional voice choice) and 4 (tail only); the ledger records the change.

### Art and presentation

- Ryu's sprite tiles go into the Added Space of the grown Graphics Set; his palettes come from SVC.
- Selection portrait, order-select strip and team icon are cropped from Ryu's own SVC art. In KOF 2003 these are sprite frame records, so their tiles live in the Added Space even though ADR 0005 says "SROM".
- The in-fight name plate and any typography (victory text) are drawn into the S ROM fix layer from SVC's own lettering for Ryu, not spliced from KOF plate letters.
- Round intro, victory pose and victory screen use Ryu's own data; nothing is routed to Kyo.

### Build and delivery

- One deterministic command builds the Ryu candidate from the owner's dumps in `private/`, after the Graphics Set growth.
- At the end, the Rehearsal shortcut points at the Ryu candidate (AGENTS.md rule).

## Testing Decisions

- A good test checks external behaviour — what the player sees and hears, recorded as data — never internal structure. Tests must not assert how the state machine is organized, only what the fighter does.
- **Seam 1 — scripted match trace (behaviour).** A scripted input file drives the native player; the trace records Ryu's state, action, displayed pose and duration, position, boxes, spawns and sound requests per frame. The comparison is action-aligned (from each action's start) against a MAME capture of Ryu in SVC, because the opponent and the engine around Ryu differ.
  - The compared script uses only the Shared Repertoire: actions both games have. Nothing exclusive to SVC (Exceed gauge, SVC-only guard mechanics) or to KOF 2003 (rolls, Multi-Shift, MAX, Leader Super) enters the comparison (owner decision, 2026-11-23).
  - Pose order and durations must match exactly; boxes, displacements and positions match after the compiler's SVC-to-KOF normalization.
  - KOF-only behaviours are asserted on the native trace alone: the state is reached, finishes, returns to neutral and shows Ryu's own frames and voices.
  - Bleed assertions run on every trace: no sound request resolves outside Ryu's samples or the shared KOF effects, and no state entry lands in another fighter's own routine.
  - The `--verify` oracle runs with only Ryu's registered hook addresses whitelisted.
- **Seam 2 — build tests (existing pytest seam).** Synthetic tests that need no private assets, plus integration tests that skip when the owner's dumps are absent: Table 16 compiles; the coverage account holds all 485 entries; sound placements fit verified pages without overlap, stay inside one run, are page-aligned and have valid descriptors; the S ROM plate is written; the slot's tables point at no original fighter's own routine.
- Prior art: the extractor and compiler tests (synthetic plus private-ROM integration), the voice-sample patch and candidate-build tests, the paired MAME capture and comparison tools of spec ticket 05 (Guile and Hugo capture protocols), the voice-role capture of wayfinder ticket 33, and the `--verify` oracle.
- Final acceptance is the owner's playtest through the Rehearsal shortcut (human, not automated).

## Out of Scope

- Any other Curated Tier fighter (Guile, Hugo, Ken, Chun-Li, Sagat, Boxer).
- Reworking the archived Guile and Hugo prototypes.
- Audio Routes E (window swap) and F (native audio path), and growing the V region.
- The local Versus mode with SVC rules, Character Versions, and online rollback.
- Rebalancing Ryu for KOF 2003 beyond what SVC's data gives.
- Rewriting KOF 2003 engine systems (rendering, tag, sound driver).
- The project licence and the move to GitHub Issues.

## Further Notes

- Count correction: "485 scripts" in earlier notes is the number of animation index entries, which every SVC table has (Guile and Hugo too). Table 16 has 299 distinct scripts behind them. All 485 entries are accounted for; 299 scripts are compiled.
- ADR conflicts surfaced, not overridden: ADR 0005 lists Guile and Hugo first, while the glossary, the legacy archive and the owner's request make Ryu the pioneer. ADR 0005's "SROM portraits" is read as above (portraits are sprites, plate and typography are fix layer).
- Risk for later fighters, not for Ryu: 111 free M1 descriptor rows may not hold complete profiles for eight fighters (Ryu needs 25, Ken 32, Chun-Li 35). Measure it when the second Curated Tier fighter is specified.
- Glossary gap for `/domain-modeling`: "Shared Repertoire" (the actions both games have, the only ones compared against SVC captures) is used here but not yet defined in the glossary.

---

# Ryu como primeiro lutador do Elenco Curado, sem molde, no Slot Importado $30

## Problema

Os protótipos do Guile e do Hugo provaram que o pipeline automatizado extrai e compila um Personagem exclusivo em menos de um minuto, mas rodavam sobre um Lutador-molde (Ash Crimson, Slot `$00`). O resultado foi um híbrido que o dono rejeitou: vozes do Ash, placa de nome montada com letras de outros lutadores, tela de vitória do Kyo e flags do motor herdadas do Ash que misturavam normais agachados com pulos curtos. A ADR 0005 aposentou o Lutador-molde e escolheu um Elenco Curado de 4 a 8 lutadores, cada um feito "do jeito certo". O Ryu (Tabela 16 do SVC Chaos) é o primeiro, então o projeto precisa agora de um Personagem importado completo e fiel, que mostre a arquitetura sem molde funcionando de ponta a ponta e possa ser repetido nos próximos lutadores.

## Solução

O Ryu pode ser escolhido no Slot Importado `$30` do port nativo do KOF 2003 e luta como o Ryu do SVC Chaos dentro das regras do KOF 2003. O slot é montado do zero: tabela de estados, lista de comandos, tabelas de projéteis e efeitos e entradas de apresentação próprias, sem nenhuma entrada apontando para código ou dados próprios de um lutador original. Animações, quadros, caixas, deslocamentos, objetos filhos e gatilhos de som vêm da Tabela 16 do SVC pelo extrator e pelo compilador determinísticos. Os golpes próprios, a leitura de comandos, os projéteis e a lógica dos supers rodam numa máquina de estados nativa em C dedicada. Ele fala só com o próprio perfil de voz completo do SVC, colocado em páginas da V do KOF 2003 que nada referencia. É desenhado com a própria arte do SVC: sprites e portraits de seleção no Espaço acrescentado, placa de nome e tipografia na S ROM. O dono testa pelo atalho do Ensaio.

## Histórias de usuário

1. Como dono do projeto, quero o Ryu selecionável na tela de seleção no Slot `$30`, para jogar o primeiro lutador do Elenco Curado.
2. Como dono do projeto, quero o Ryu feito sem Lutador-molde, para que nada do Ash, do Kyo ou de outro lutador do KOF 2003 vaze para ele.
3. Como dono do projeto, quero que o Ryu tenha a sensação do Ryu do SVC Chaos, para o Elenco Curado entregar a qualidade de arcade prometida na ADR 0005.
4. Como jogador, quero as animações de parado, andar, agachar e virar iguais às do SVC, para ele parecer certo desde o primeiro segundo.
5. Como jogador, quero os pulos (neutro, para frente, para trás) com as animações dele, para o movimento não parecer emprestado.
6. Como jogador, quero o hop, o hyper hop e o super pulo do KOF 2003 com os quadros do próprio Ryu, para ele jogar pelas regras do KOF sem descompasso visual.
7. Como jogador, quero que normais agachados e pulos curtos nunca se confundam, para a mistura da `$025BDC` dos protótipos não voltar.
8. Como jogador, quero todos os normais em pé, agachado e no ar (perto e longe onde o SVC tem os dois) com quadros, durações e caixas do SVC, para acertarem e errarem onde devem.
9. Como jogador, quero os golpes de comando com os inputs do SVC, para o repertório ficar completo.
10. Como jogador, quero o Hadouken (`↓↘→ + P`) com um projétil que viaja, acerta e some como no SVC, para o especial marca registrada funcionar.
11. Como jogador, quero o Shoryuken (`→↓↘ + P`) com a subida, a invencibilidade e a queda do SVC, para funcionar como anti-aéreo.
12. Como jogador, quero o Tatsumaki Senpukyaku (`↓↙← + K`) no chão, e no ar onde o SVC tiver, com o deslocamento e os acertos do SVC.
13. Como jogador, quero todos os outros especiais que o Ryu tem no SVC, para nada do repertório faltar em silêncio.
14. Como jogador, quero o Shinku Hadouken (`↓↘→↓↘→ + P`) como super que gasta estoques do KOF 2003 e mostra o flash de super, para os supers caberem na barra do KOF.
15. Como jogador, quero os outros supers do Ryu no SVC como supers de estoque, para a lista de supers ficar completa.
16. Como jogador, quero o Exceed do SVC como Leader Super, disponível só quando o Ryu lidera o time, para continuar sendo o golpe raro e mais forte sem uma barra nova (decisão do dono, 23/11/2026).
17. Como jogador, quero a tolerância de input do KOF 2003 nos comandos do Ryu, para parecerem com os do resto do elenco.
18. Como jogador, quero os arremessos do Ryu com animações e vozes próprias, para o agarrão não parecer nem soar emprestado.
19. Como jogador, quero esquivas, Guard Cancel rolamento e Guard Cancel ataque feitos a partir dos dados do SVC, como pedem as ADRs 0002 e 0003, para os sistemas do KOF funcionarem com o corpo dele.
20. Como jogador, quero os cancelamentos (normal em especial, especial em super) seguindo o que os dados do SVC permitem, para os combos serem dele (ADR 0003).
21. Como jogador, quero que o Ryu apanhe, defenda, caia, levante e fique tonto com animações próprias, para as reações nunca mostrarem outro lutador.
22. Como jogador, quero entradas e saídas de Multi-Shift e TAG com os quadros do Ryu, para o jogo em equipe não quebrar.
23. Como jogador, quero a abertura de round e a pose de vitória próprias, para a luta começar e terminar com o personagem.
24. Como jogador, quero a tela de vitória com arte e texto do Ryu em vez dos do Kyo, para vencer parecer acabado.
25. Como jogador, quero todas as vozes do Ryu do SVC — vozes de ataque fraco e forte, gritos de especiais e supers, arremesso, dor, nocaute, provocação, abertura e vitória — para ele soar completo.
26. Como jogador, quero nunca ouvir a voz de outro lutador saindo do Ryu, para o vazamento de voz do Ash dos protótipos sumir.
27. Como jogador, quero os efeitos de combate compartilhados (passos, golpes no ar, impactos, defesa) com os sons do KOF 2003, para o Ryu soar coerente com o resto do jogo.
28. Como jogador, quero o portrait de seleção, a faixa da seleção de ordem e o ícone de time feitos da arte do próprio Ryu no SVC, para a seleção parecer nativa.
29. Como jogador, quero a placa de nome sob a barra de vida com letras genuínas em vez de letras recortadas de outros nomes, para o HUD parecer autêntico.
30. Como jogador, quero as cores do Ryu (uma por botão de seleção) tiradas das paletas do SVC, para as cores alternativas serem dele.
31. Como testador, quero uma luta roteirizada no player nativo que registre, quadro a quadro, estado, ação, pose exibida, posição, caixas, objetos filhos e sons pedidos do Ryu, para conferir o comportamento por comparação e não a olho.
32. Como testador, quero esse registro comparado ação por ação com uma captura do Ryu no SVC pelo MAME, para pegar diferenças de quadro e de tempo.
33. Como testador, quero que o roteiro comparado use só o que os dois jogos têm em comum — nada exclusivo do SVC nem do KOF 2003 — para que a comparação possa passar (decisão do dono, 23/11/2026).
34. Como testador, quero os comportamentos só do KOF (esquivas, Guard Cancels, Multi-Shift, Leader Super, MAX) conferidos só no registro nativo, para verificá-los sem uma referência que não existe.
35. Como testador, quero o primeiro quadro divergente informado com a ação e o campo, para uma falha apontar direto a causa.
36. Como testador, quero que o registro afirme que nenhum som pedido cai numa amostra de outro lutador e nenhuma entrada de estado cai numa rotina própria de outro lutador, para o vazamento ser pego automaticamente.
37. Como testador, quero o oráculo `--verify` conferindo 100% do motor original do KOF 2003 e pulando só os endereços dos ganchos registrados do Ryu, para o código nativo não esconder regressões.
38. Como colaborador, quero as 485 entradas do índice de animações da Tabela 16 todas contabilizadas — ligadas a uma ação universal, a um estado próprio do Ryu ou listadas como sem uso com o motivo — para nada ser descartado em silêncio.
39. Como colaborador, quero essa contabilidade gerada pelas ferramentas e não mantida à mão, para os dicionários manuais banidos não voltarem.
40. Como colaborador, quero o build do Ryu como um comando determinístico sobre meus próprios dumps em `private/`, para poder reproduzi-lo.
41. Como colaborador, quero a máquina de estados em C do Ryu legível e autocontida, para ler um lutador sem ler os outros.
42. Como quem vai fazer o próximo lutador do Elenco Curado, quero o registro de lutadores e o módulo do Ryu como o padrão a copiar, para Ken ou Chun-Li não precisarem de encanamento novo.
43. Como colaborador, quero cada amostra colocada anotada no livro-caixa de som com deslocamento, tamanho, hash, descritor e sound word, para a região V continuar auditável.
44. Como dono do projeto, quero provado que o jogo original não lê as páginas reaproveitadas da V antes de escrever qualquer amostra nelas, para nenhum som do KOF 2003 quebrar.
45. Como dono do projeto, quero que o trabalho pare e volte para mim com opções se essa prova falhar ou o espaço acabar, para nenhuma outra rota de áudio ser construída sem decisão minha.
46. Como dono do projeto, quero o atalho do Ensaio apontado para o candidato do Ryu ao fim do trabalho, para testá-lo com dois cliques.
47. Como dono do projeto, quero nenhum dado dos jogos no git, para a regra obrigatória do `AGENTS.md` valer: só hashes, endereços, tamanhos e contagens.
48. Como dono do projeto, quero os ganchos dos protótipos do Guile e do Hugo removidos do Slot `$30`, para o slot do Ryu não carregar nada do trabalho arquivado de Lutador-molde.

## Decisões de implementação

### Slot e identidade

- O Ryu ocupa o Slot Importado `$30`. O código dos protótipos do Guile e do Hugo que hoje o ocupa (andaimes de Lutador-molde, distinção entre os dois por etiqueta) sai do slot, como registra o arquivo de legado.
- O slot é montado do zero: tabela de estados própria de 721 entradas, tabelas de projéteis e efeitos, lista de comandos, entradas de apresentação e dados por lutador. Nenhuma entrada pode apontar para rotina ou dado próprio de um lutador original. O mapa de apresentação resolve `$30` para ele mesmo.
- Os estados universais (`$00`–`$6F`) rodam nas rotinas compartilhadas do motor do KOF 2003, alimentadas só pelos dados compilados do próprio Ryu (ADR 0004). Rotina compartilhada do motor não é lógica de Lutador-molde; tabelas ou flags de outro lutador são. Qualquer estado universal cujo resultado divirja do SVC no Repertório Comum ganha um Gancho nativo de despacho.

### Pipeline de dados estáticos

- Fonte: Tabela 16 do SVC Chaos, lida pelo extrator a partir do programa decriptado do dono. Contagens medidas: 1.222 registros, 397 poses, 485 entradas no índice de animações que resolvem para 299 scripts distintos, 2.051 passos (1.222 quadros, 495 caixas, 288 sustentações, 11 laços, 13 objetos filhos, 12 gatilhos de som com 11 códigos distintos, 10 deslocamentos), nenhum opcode desconhecido.
- O compilador transforma esses scripts em step scripts do KOF 2003, caixas de 6 bytes, o conjunto de pushbox da ação `$3FF` e deslocamentos normalizados, realocados no Slot `$30`.
- Uma contabilidade gerada lista as 485 entradas do índice com sua ligação: ação universal (da matriz de estados universais do compilador), um dos estados próprios do Ryu, ou sem uso com o motivo. É produzida pelas ferramentas a partir dos dados extraídos e das ligações declaradas pela máquina de estados, nunca digitada à mão. Contagens vão para o git; o que carrega dado do jogo fica em `private/`.
- As animações dos golpes próprios do Ryu são identificadas a partir dos registros de golpe do próprio SVC e confirmadas por captura no MAME, como fez o inventário de leitores do Guile.

### Máquina de estados nativa

- Um módulo C dedicado ao Ryu entre os fontes autorais de lutadores (a ADR 0005 o chama de `ryu_state`). Ele cuida da leitura de comandos, estados de especiais e supers, projéteis e objetos filhos, arremessos, o Leader Super e toda sobrescrita de estado universal de que o Ryu precisar.
- Os estados seguem o protocolo de corrotina do KOF 2003 já documentado no cabeçalho dos ganchos: a entrada da tabela roda uma vez na confirmação do estado e aponta o objeto para a continuação por quadro; os ganchos entram por JSR e saem como um RTS; as auxiliares 68000 do motor rodam até o fim pela ponte call-68k existente, nunca chamadas como funções C.
- A leitura de comandos usa o descritor de input e o anel de mudanças de input com as janelas de tolerância do KOF 2003. O Ryu não tem golpes de carga.
- Um registro independente de lutador, separado do código dos lutadores, associa cada slot importado ao módulo do seu lutador e cuida da whitelist do `--verify`. O módulo do Ryu expõe um único ponto de registro; os estados ficam privados. Nenhum lutador é identificado farejando etiquetas ou tamanho de nome: o slot identifica o lutador.
- Lista de golpes: Hadouken, Shoryuken, Tatsumaki Senpukyaku (no chão, e no ar se o SVC tiver), todos os outros especiais dos registros de golpe do SVC, Shinku Hadouken e os outros supers do SVC como supers de estoque, e o Exceed como Leader Super (decisão do dono, 23/11/2026, mesma regra do Sonic Hurricane do Guile). Quanto custa um Leader Super e se ele é marcado em dados ou em código é medido na implementação, como o ticket 34 deixou em aberto.
- Esquivas seguem a ADR 0002; cancelamentos vêm dos dados do SVC conforme a ADR 0003.

### Perfil sonoro

- Decisão do dono, 23/11/2026: Rota B da pesquisa 32 — reaproveitar as páginas da V do KOF 2003 para as quais nenhum descritor aponta (6.441 páginas, 1.648.896 bytes, 65 trechos, o maior com 100.352 bytes).
- Perfil completo do Ryu: 25 faixas V próprias, 153.344 bytes, 599 páginas (vozes de ataque 1.792; ataque nível 2 3.328; dor, lançamento, KO 18.688; provocação, arremesso, queda 12.288; vozes de golpes 67.840; vozes sem gatilho estático 49.408). Usa 25 das 111 linhas livres de descritor do M1 e 25 das 1.093 posições livres da tabela de pedidos do 68000.
- Antes de colocar qualquer amostra, uma verificação prova que nenhum leitor original toca as páginas reaproveitadas (a pesquisa 32 marca 6.235 delas como mortas só por inferência), como o ticket 09 fez para a cauda. Se a prova falhar, ou as páginas não comportarem o perfil, o trabalho para e volta ao dono com opções e custos.
- Colocação: cada amostra inteira, alinhada em página, dentro de um único trecho, sem cruzar limite de 1 MiB; primeiro-encaixe-decrescente; um descritor e uma posição de pedido por faixa; toda colocação anotada no livro-caixa de som.
- Os códigos de som do Ryu apontam só para amostras dele. Efeitos de combate compartilhados mantêm o código do KOF 2003 da ação equivalente (regra 2 do livro-caixa). Vozes sem gatilho estático são pedidas pela máquina de estados nos momentos que a captura de papéis de voz no MAME confirmar.
- Para os lutadores do Elenco Curado isto substitui as regras 1 (só vozes de ataque), 3 (sem escolha condicional de voz) e 4 (só a cauda) do livro-caixa; o livro-caixa registra a mudança.

### Arte e apresentação

- Os tiles de sprite do Ryu vão para o Espaço acrescentado do Conjunto gráfico ampliado; as paletas vêm do SVC.
- Portrait de seleção, faixa da seleção de ordem e ícone de time são recortados da arte do próprio Ryu no SVC. No KOF 2003 eles são registros de quadro de sprite, então os tiles moram no Espaço acrescentado, ainda que a ADR 0005 diga "SROM".
- A placa de nome da luta e toda tipografia (texto de vitória) são desenhadas na camada fixa da S ROM a partir das letras do próprio SVC para o Ryu, não recortadas das placas do KOF.
- Abertura de round, pose de vitória e tela de vitória usam os dados do Ryu; nada é desviado para o Kyo.

### Build e entrega

- Um comando determinístico monta o candidato do Ryu a partir dos dumps do dono em `private/`, depois da ampliação do Conjunto gráfico.
- No fim, o atalho do Ensaio aponta para o candidato do Ryu (regra do AGENTS.md).

## Decisões de teste

- Um bom teste confere comportamento externo — o que o jogador vê e ouve, registrado como dado — nunca a estrutura interna. Os testes não afirmam como a máquina de estados está organizada, só o que o lutador faz.
- **Seam 1 — registro de luta roteirizada (comportamento).** Um arquivo de inputs roteirizado conduz o player nativo; o registro guarda, por quadro, estado, ação, pose exibida e duração, posição, caixas, objetos filhos e sons pedidos do Ryu. A comparação é alinhada por ação (a partir do início de cada ação) contra uma captura do Ryu no SVC pelo MAME, porque o oponente e o motor em volta do Ryu são diferentes.
  - O roteiro comparado usa só o Repertório Comum: ações que os dois jogos têm. Nada exclusivo do SVC (barra de Exceed, mecânicas de defesa só do SVC) nem do KOF 2003 (esquivas, Multi-Shift, MAX, Leader Super) entra na comparação (decisão do dono, 23/11/2026).
  - Ordem e duração das poses têm de bater exatamente; caixas, deslocamentos e posições batem depois da normalização SVC→KOF do compilador.
  - Os comportamentos só do KOF são conferidos só no registro nativo: o estado é alcançado, termina, volta ao neutro e mostra quadros e vozes do próprio Ryu.
  - Afirmações de vazamento rodam em todo registro: nenhum som pedido cai fora das amostras do Ryu ou dos efeitos compartilhados do KOF, e nenhuma entrada de estado cai na rotina própria de outro lutador.
  - O oráculo `--verify` roda com só os endereços dos ganchos registrados do Ryu na whitelist.
- **Seam 2 — testes de build (seam pytest existente).** Testes sintéticos que não precisam de arquivos privados, mais testes de integração que são pulados sem os dumps do dono: a Tabela 16 compila; a contabilidade tem as 485 entradas; as amostras cabem em páginas verificadas sem sobreposição, ficam dentro de um trecho, alinhadas em página e com descritores válidos; a placa da S ROM é gravada; as tabelas do slot não apontam para rotina própria de lutador original.
- Precedentes: os testes do extrator e do compilador (sintéticos mais integração com a ROM privada), os testes do patch de amostra de voz e do build do candidato, as ferramentas de captura pareada e comparação no MAME do ticket 05 da spec (protocolos de captura do Guile e do Hugo), a captura de papéis de voz do ticket 33 do wayfinder e o oráculo `--verify`.
- A aceitação final é o teste do dono pelo atalho do Ensaio (humano, não automatizado).

## Fora do escopo

- Qualquer outro lutador do Elenco Curado (Guile, Hugo, Ken, Chun-Li, Sagat, Boxer).
- Refazer os protótipos arquivados do Guile e do Hugo.
- As rotas de áudio E (troca de janela) e F (caminho de áudio nativo) e a ampliação da região V.
- O Versus local com regras do SVC, Versões do personagem e o online com rollback.
- Rebalancear o Ryu para o KOF 2003 além do que os dados do SVC dão.
- Reescrever sistemas do motor do KOF 2003 (renderização, TAG, driver de som).
- A licença do projeto e a mudança para GitHub Issues.

## Notas

- Correção de contagem: "485 scripts" nas notas anteriores é o número de entradas do índice de animações, que toda tabela do SVC tem (Guile e Hugo também). A Tabela 16 tem 299 scripts distintos por trás delas. As 485 entradas são contabilizadas; os 299 scripts são compilados.
- Conflitos com ADR apontados, não sobrescritos: a ADR 0005 lista Guile e Hugo primeiro, enquanto o glossário, o arquivo de legado e o pedido do dono fazem do Ryu o pioneiro. O "portraits na SROM" da ADR 0005 é lido como acima (portraits são sprites; placa e tipografia são camada fixa).
- Risco para os próximos lutadores, não para o Ryu: as 111 linhas livres de descritor do M1 podem não comportar perfis completos de oito lutadores (Ryu precisa de 25, Ken de 32, Chun-Li de 35). Medir quando o segundo lutador do Elenco Curado for especificado.
- Lacuna no glossário para o `/domain-modeling`: "Repertório Comum" (as ações que os dois jogos têm, as únicas comparadas com capturas do SVC) é usado aqui mas ainda não está definido no glossário.
