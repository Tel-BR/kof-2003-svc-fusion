---
title: "Special Operations Trio: Pre-fight & Intro Import Stage"
triage: ready-for-agent
status: closed
---

# Special Operations Trio: Pre-fight & Intro Import Stage / Trio Operações Especiais: Etapa de Pré-luta e Intro

_Specification for the second Import Stage of the Special Operations trio (Guile `$30`, Dhalsim `$31`, Chun-Li `$32`), covering Order Select, Leader designation, Fix-layer match HUD name plates, authentic SVC round intro animations, intro voices in safe VROM, and the lifecycle transition to neutral combat. English first, Brazilian Portuguese second._

---

## Problem Statement

Following the completion and owner approval of the Selection Import Stage, Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`) are fully selectable on the character selection screen. However, advancing past selection into a match currently fails to provide an authentic, crash-free presentation:
1. The Order Select screen does not formally register the trio as valid team members (1st, 2nd, or 3rd) and fails to assign Team Leader status.
2. In-match HUD displays corrupt, missing, or borrowed name plates on the fix layer, violating ADR 0005.
3. The match engine lacks authentic round entrance animations for the trio, leaving them in unhandled states or falling back to placeholder routines.
4. Character-specific intro voices are missing, and the 269-page safe VROM budget has not been allocated to round-start audio.
5. The lifecycle transition from round-start entrance (State `$0C0`) to neutral standing combat (State `$000`) upon the announcer's "READY... GO!" signal is unverified for the imported IDs.

_PT-BR:_

Após a conclusão e aprovação pelo dono da etapa de Seleção, Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`) estão selecionáveis na tela de escolha. Contudo, ao avançar para a partida, a apresentação ainda não é autêntica nem estável:
1. A tela de Seleção de Ordem não registra formalmente o trio como membros válidos (1º, 2º ou 3º) nem atribui a condição de Líder de Equipe.
2. O placar da luta na camada fixa exibe placas de nome corrompidas, ausentes ou costuradas com letras emprestadas, violando a ADR 0005.
3. O motor de combate não possui animações autênticas de entrada de round para o trio, deixando-os em estados não tratados ou caindo em rotinas de placeholder.
4. As vozes de introdução dos personagens estão ausentes, e o orçamento de 269 páginas seguras da VROM não foi alocado para os áudios de início de round.
5. A transição de ciclo de vida da entrada de round (Estado `$0C0`) para o combate neutro parado (Estado `$000`) ao término do anúncio "READY... GO!" não está verificada para os IDs importados.

---

## Solution

Implement the complete, clean ADR 0005 Pre-fight & Intro Import Stage for the Special Operations trio:
1. **Order Select & Leader Assignment:** Enable Guile, Dhalsim, and Chun-Li to be selected in any team position (1st, 2nd, or 3rd) in Order Select, support electing any of them as Team Leader with the native leader badge, and pass member orders and leader status into match initialization.
2. **Authentic Fix-Layer HUD Name Plates:** Generate genuine fix-layer name plates for `GUILE`, `DHALSIM`, and `CHUN-LI` from the KOF 2003 HUD Name Alphabet using the custom-drawn hyphen, with leader indicators rendered adjacent to the active name.
3. **Match Object Allocation & Standby Setup:** Ensure match initialization correctly instantiates the active leader in State `$0C0` (`$0409CC`) and standby teammates in State `$0C1` (`$040C50`) off-screen.
4. **Authentic SVC Round Intro Animations:** Implement `action $0370` for all three fighters using authentic step scripts and sprite frames in the Added Space (Guile adjusting glasses/combing hair, Dhalsim levitating down into stance, Chun-Li performing martial salute/bow).
5. **Authentic Intro Voices:** Allocate 131 pages from the 269 safe pages of Route B to install and trigger authentic round-entry voices for Guile (+10), Dhalsim (+8), and Chun-Li (+9) via animation script sound commands (`0x00737A`).
6. **Announcer Sync & Lifecycle Transition:** Synchronize entrance animations with the KOF 2003 announcer sequence ("ROUND 1... READY... GO!"), lock player controls during the intro, and transition the active leader smoothly into State `$000` (Idle) with input unlocking.
7. **Verification & Proof:** Validate via automated static tests, headless runtime lifecycle tests, automated screenshots, and playable verification through `Jogar-Ensaio.cmd`.

_PT-BR:_

Implementar a etapa de Pré-luta e Intro limpa sob a ADR 0005 para o trio Operações Especiais:
1. **Seleção de Ordem e Líder:** Permitir Guile, Dhalsim e Chun-Li em qualquer posição (1º, 2º ou 3º), permitir eleger qualquer um como Líder com a insígnia correspondente e repassar ordem e líder para a inicialização da luta.
2. **Placas de Nome Autênticas no Placar:** Gerar placas genuínas na camada fixa para `GUILE`, `DHALSIM` e `CHUN-LI` a partir do Alfabeto de Nomes do KOF 2003 com o hífen desenhado e a insígnia de líder ao lado do lutador ativo.
3. **Alocação de Objetos e Reserva:** Garantir que a inicialização instancie o líder ativo no Estado `$0C0` (`$0409CC`) e os parceiros no Estado `$0C1` (`$040C50`) fora da tela.
4. **Animações Autênticas de Intro do SVC:** Implementar `action $0370` para os três com scripts e quadros autênticos no Espaço Acrescentado (Guile penteando o cabelo, Dhalsim levitando, Chun-Li saudando).
5. **Vozes Autênticas de Intro:** Alocar 131 páginas das 269 seguras da Rota B para instalar e tocar as vozes de entrada do Guile (+10), Dhalsim (+8) e Chun-Li (+9) pelo comando de som do script de animação.
6. **Sincronia com o Locutor e Transição:** Sincronizar com "ROUND 1... READY... GO!", manter controles travados na intro e transicionar o líder para o Estado `$000` (Parado) destravando os controles.
7. **Verificação e Prova:** Validar por testes estáticos de ROM, teste de execução de ciclo de vida, prints automáticos e teste jogável com `Jogar-Ensaio.cmd`.

---

## User Stories

1. As a player in Order Select, I want to arrange Guile, Dhalsim, and Chun-Li in any team slot (1st, 2nd, or 3rd), so that I can field my team in the tactical order I prefer.
2. As a player in Order Select, I want to designate any of the imported fighters as my Team Leader, so that they receive leader privileges and visual leader status.
3. As a player, I want to see the authentic Order Select strip and leader badge for the selected leader, so that the UI clearly communicates my team configuration.
4. As a player entering a match, I want to see `GUILE` clearly spelt on the HUD fix layer when Guile is fighting, so that his identity matches native KOF 2003 fighters.
5. As a player entering a match, I want to see `DHALSIM` clearly spelt on the HUD fix layer when Dhalsim is fighting, so that his name plate is sharp and proportional.
6. As a player entering a match, I want to see `CHUN-LI` spelt with a genuine hyphen on the HUD fix layer, so that typography conforms to official character naming standards.
7. As a player, I want to see the Leader icon displayed next to the active fighter's name plate when they are the Team Leader, so that leader presence is unmistakable in the match HUD.
8. As a player, I want Guile to perform his authentic SVC intro pose (adjusting sunglasses and combing hair) at round start, so that his character personality is preserved.
9. As a player, I want Dhalsim to perform his authentic SVC intro pose (levitating down into fighting stance) at round start, so that his esoteric martial art is showcased.
10. As a player, I want Chun-Li to perform her authentic SVC intro pose (martial arts bow/salute) at round start, so that her classic fighting heritage is respected.
11. As a player, I want to hear Guile's authentic SVC round entrance voice line as the match begins, so that the audio experience matches the visual presentation.
12. As a player, I want to hear Dhalsim's authentic SVC round entrance voice line as he descends into stance, so that his spiritual chanting is heard.
13. As a player, I want to hear Chun-Li's authentic SVC round entrance voice line as she performs her bow, so that her iconic dialogue accompanies her pose.
14. As a player, I want the intro voice lines to be clearly audible alongside the native KOF 2003 announcer calling "ROUND 1", so that the soundscape feels natural and integrated.
15. As a player, I want movement and attack buttons to remain disabled during the intro animation, so that neither player can act prematurely before the fight starts.
16. As a player, I want my active fighter to transition smoothly into their standing neutral pose the moment the announcer calls "READY... GO!", so that I have immediate, responsive control of my character.
17. As a player, I want standby partners (members 2 and 3) to remain dormant off-screen in State `$0C1` during round start, so that they do not interfere with the active duel until tagged.
18. As a developer, I want all three intro voice samples placed strictly within the 269 safe pages of Route B in VROM, so that unverified ROM pages remain untouched and safe from playback glitches.
19. As a developer, I want the HUD name plates generated from a single declared font alphabet rather than letter-splicing, so that ADR 0005 typographical standards are strictly enforced.
20. As a developer, I want State `$0C0` round entry routines mapped through universal table offsets `+$300` in `$704A2`, so that engine dispatch mechanics follow KOF 2003 standards.
21. As a developer, I want automated unit tests verifying ROM byte structures, S1 fix-layer strings, and VROM sound descriptors, so that regressions are caught before runtime.
22. As a tester, I want an automated headless smoke test verifying the round start lifecycle from State `$0C0` to State `$000`, so that infinite loops and crashes are ruled out deterministically.
23. As a project owner, I want automated screenshots showing Order Select with the leader icon, match HUD plates, and intro opening poses, so that visual approval can be given rapidly.
24. As a project owner, I want the Rehearsal shortcut (`Jogar-Ensaio.cmd`) to open the newly built candidate with working intros and voices, so that I can personally test the game on my PC.

---

## Implementation Decisions

### Order Select & Team Leader Registration
- Order Select (`stage_id = $12`) reads the trio's order-select strips from Group `$2C` table `$054980` (hooked at `$009E04` to resolve `$30` -> 515, `$31` -> 519, `$32` -> 523) and stage palettes from `$060FEA` slots `116`–`121` installed in Stage 1.
- Logic is verified to permit assigning Guile (`$30`), Dhalsim (`$31`), or Chun-Li (`$32`) to any team slot (`1`, `2`, or `3`) without clamping (`$00A226`).
- Team Leader designation is established on Character Select (member 0). When member 0 is assigned to slot `d1` (`0`, `1`, or `2`) on Order Select, the Leader slot index is recorded at `$107D18` (P1) or `$107D19` (P2), and the 3 assigned fighter IDs are stored at `$107D12`–`$107D14` (P1) and `$107D15`–`$107D17` (P2).
- When a member is designated Leader, the native leader badge is rendered atop their order strip, and the leader status is evaluated during combat via subroutine `IS_LEADER` (`$028120`), which sets bit 3 of offset `+$15D` in the active fighter object at `$0232FA`.

### Match Initialization & Fighter Object Allocation
- Match initialization routine (`$023BEA`) allocates the active leader and standby teammates by querying fighter handler table pointers at `$704A2[ID]`:
  - **Active Leader (Slot 1):** Instantiated at `$101080` (P1) or `$101980` (P2) using handler offset `+$300` (State `$0C0`, `$0409CC`).
  - **Standby Partners (Slots 2 & 3):** Instantiated at `$101380`/`$101680` (P1) and `$101C80`/`$101F80` (P2) using handler offset `+$304` (State `$0C1`, `$040CF2`, resolving historical `$040C50` typo), initializing them in off-screen standby (`action = $0000`).
- Relocated `$704A2` tables are validated to ensure offsets `+$300` and `+$304` correctly map to `$0409CC` and `$040CF2` across slots `$30`, `$31`, and `$32`.

### Match HUD Fix-Layer Name Plates (S1 ROM)
- Replaces legacy letter-splicing with clean typography rendered from the KOF 2003 HUD Name Alphabet:
  - Spells `GUILE` (5 tiles), `DHALSIM` (7 tiles), and `CHUN-LI` (7 tiles including custom hyphen).
  - Stores the tiles in S1. The program keeps the native `$1ED44` draw routine, extends the strings at `$6EA9E` and relocates the position table from `$6EA50` with the new entries for IDs `$30`, `$31`, `$32`.
  - Shows the leader indicator beside the active imported fighter's fix-layer name plate when their slot matches the designated Team Leader slot. See [ticket 02](issues/02-match-hud-name-plates-and-leader-indicator.md) for the native lifebar trace and visual acceptance.

_PT-BR: A S1 guarda os tiles. O programa usa a rotina de desenho em `$1ED44`, estende as sequências em `$6EA9E` e realoca a tabela de posições de `$6EA50` com entradas para `$30`, `$31` e `$32`. O indicador aparece junto ao nome do importado ativo quando sua posição é a do líder eleito. O [ticket 02](issues/02-match-hud-name-plates-and-leader-indicator.md) registra o rastreamento da barra nativa e o aceite visual._

### Authentic SVC Round Intro Animations (`action $0370`)
- State `$0C0` (`$0409CC`) dispatches the generic round entrance animation via action code `action D0 = $0370`:
  - **Guile (`$30`):** SVC entrance animation 348 (adjusts sunglasses, draws comb, combs hair, pockets comb).
  - **Dhalsim (`$31`):** SVC entrance animation (floats down in lotus posture, touches ground, stands into guard).
  - **Chun-Li (`$32`):** SVC entrance animation 352 (salutes with martial arts fist/palm greeting, steps into fighting stance).
- Authentic animation step scripts and sprite pose descriptors are placed in the Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 table expansions).
- **Rival Scanning:** Tables `$052C00` and `$052D00` leave imported fighters without custom rival variants. The shared round intro registration selects action `$0370` for the active import across opponent pairings. Custom rival banter and balloon objects are deferred.

### Safe VROM Intro Audio Allocation (Owner Decision)
- Allocates exactly **131 pages** from the 269 safe, non-colliding pages of Route B in VROM:
  - Guile round-start voice +10 (anim 348).
  - Dhalsim intro voice +8.
  - Chun-Li intro voice +9 (anim 352).
- M1 sound descriptors and 68000 request positions are configured to trigger through the animation script sound opcode `0xFC` (`0x00737A`), firing at the authentic frame of the intro pose.
- Mixes harmoniously with the native KOF 2003 round announcement audio.

> **Note (2026-11-25):** A per-run contiguity check established that Dhalsim's +8 sample is 71 pages (18,176 B) while the largest safe run is 58 pages (Run 12); the 131-page aggregate holds, but no single run fits Dhalsim. By owner decision the voice is deferred to [ticket 10](issues/10-dhalsim-intro-voice-placement.md) (options and costs recorded there); the intro animation proceeds without voice. Evidence: research 05 (`research/05-route-b-pages-unread` branch) and the sound ledger rule 5 stop condition.
>
> _PT-BR: Uma verificação de contiguidade por trecho estabeleceu que a amostra +8 do Dhalsim tem 71 páginas (18.176 B) enquanto o maior trecho seguro tem 58 páginas (Run 12); o total de 131 páginas fecha, mas nenhum trecho sozinho comporta o Dhalsim. Por decisão do dono, a voz fica adiada para o [ticket 10](issues/10-dhalsim-intro-voice-placement.md) (opções e custos registrados lá); a animação de intro prossegue sem voz. Evidência: pesquisa 05 (branch `research/05-route-b-pages-unread`) e condição de parada da regra 5 do livro-caixa de sons._


### Announcer Synchronization & Neutral Combat Transition
- Registered fighters play action `$0370` in State `$0C0`. The round director can start `READY… GO!` once the imported intro holds its last pose and the other active fighter is ready.
- The intro handler withholds gameplay commands until the native round director marks combat live at `$107D60`. At release it requests State `$000` via `$02732A`, commits it and enters Standing Idle (`$02580A`).
- Fighter field `+$D0` stores the last attacker offset. Input lock and release are verified by scripted stick and button inputs and by the fighter's response.

_PT-BR:_

- _Lutadores registrados executam a ação `$0370` no Estado `$0C0`. O controlador do round pode iniciar `READY… GO!` quando a intro importada sustenta sua última pose e o outro lutador ativo está pronto._
- _O estado de intro bloqueia comandos de luta até o controlador nativo sinalizar a liberação em `$107D60`. Nesse momento, solicita o Estado `$000` por `$02732A`, confirma a troca e entra na Postura Parada (`$02580A`)._
- _O campo `+$D0` do lutador guarda o deslocamento do último atacante. O bloqueio e a liberação são verificados por direcionais e botões roteirizados e pela resposta do lutador._

---

## Testing Decisions

### What Makes a Good Test
Tests must verify observable, deterministic behavior rather than transient internal details:
- **Binary integrity:** Test that S1 ROM, VROM descriptors, and relocated `$704A2` tables hold exact declared structures and valid pointers.
- **Lifecycle execution:** Test that match allocation instantiates the active fighter in State `$0C0` and partners in State `$0C1`, and that State `$0C0` cleanly transitions to State `$000` on round start without hanging, crashing, or corrupting registers.
- **Idempotence:** Test that build tools can be run repeatedly without altering byte hashes of output binaries.

### Modules Tested
1. **Order Select & Leader Dispatch:** Unit tests checking leader bit registration and match handoff.
2. **HUD Name Plates:** Unit tests verifying S1 fix-layer text strings and hyphen rendering.
3. **Round Intro State Machine:** Tests checking State `$0C0` and `$0C1` pointers, `action $0370` step scripts, and Added Space frame bindings.
4. **VROM Sound Tables:** Tests verifying the 131 pages of intro voices in safe VROM and M1 descriptor registration.
5. **Runtime Lifecycle Smoke Test:** Automated test executing the round start sequence to State `$000`.

### Prior Art
- Builds upon `special-ops-selection` unit test suite (32 focused tests).
- Builds upon `relocate_action_tables.py`, `wire_slot_lookups.py`, and `kof_compiler.py` state machine test suites.

---

## Out of Scope

1. **Idle Stance Frame-by-Frame Parity (Import Stage 3):** Comparing every frame of the idle stance against SVC is deferred to the next stage; this stage ensures the state machine successfully enters State `$000` (holding Frame 0).
2. **Combat Normals, Movement, Physics & Boxes (Stages 4–6):** Walk speed, jump arcs, normals, and hitboxes are out of scope.
3. **Throws, Specials, Supers & Leader Supers (Stages 7–9):** Combat specials and Exceed/Leader Super mechanics are out of scope.
4. **Custom Rival Intros & Dialogue Balloons:** Unique opponent-specific banter, speech bubbles, or custom animations are deferred.
5. **Full Selection Grid Redesign (Ticket 11):** The T-layout redesign remains scheduled for later adjustment.
6. **Large Selection Portrait Background Color:** Future cosmetic item requested by owner on 2026-11-24.

---

## Further Notes

- **Stage Counts Tracking:** Every implementation ticket under this specification must log its metrics (`T / E / R / I`) in both its closing comment and the central ledger at `docs/playbooks/stage-counts.md`.
- **Handoff:** Following specification approval, implementation tickets will be generated (`/to-tickets`), followed by `/implement` with `/tdd` and `/code-review`.
- **Owner Testing:** The candidate build will be updated in `private/` and wired to `Jogar-Ensaio.cmd` for interactive verification.
