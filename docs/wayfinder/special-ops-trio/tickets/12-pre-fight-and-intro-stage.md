---
id: "12"
title: "Define the pre-fight and intro Import Stage for the trio, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: "owner"
blocked_by: ["07"]
---

# 12 Define the pre-fight and intro Import Stage for the trio, ready for /to-spec

## Question

The second Import Stage: Guile, Dhalsim and Chun-Li transition from Order Select into the match, receive authentic match HUD name plates, and perform their authentic round intro poses as team leaders before handing over control to neutral combat. Which elements are in (Order Select fighter order and leader registration, match object allocation in State `$0C0` and `$0C1`, HUD fix-layer name plates from the KOF 2003 alphabet, authentic SVC intro animations, intro sound policy, round announcer synchronization, transition to State `$000` Idle), what each is drawn from, what the stage's red/green tests check, which seams are tested, which proof level the owner uses, and what "done" means for this stage. When closed, run `/to-spec` on it.

_PT-BR:_

## Pergunta

A segunda etapa de importação: Guile, Dhalsim e Chun-Li fazem a transição da Seleção de Ordem para a luta, recebem placas de nome autênticas no placar da partida e executam suas poses autênticas de introdução de round como líderes de equipe antes de passar o controle para o combate neutro. Quais elementos entram (registro de ordem e líder na Seleção de Ordem, alocação de objetos de luta nos Estados `$0C0` e `$0C1`, placas de nome na camada fixa do placar a partir do alfabeto do KOF 2003, animações autênticas de intro do SVC, política de som da intro, sincronização com o locutor do round, transição para o Estado `$000` Parado), de onde cada um é extraído, o que os testes red/green da etapa conferem, quais costuras são testadas, qual nível de prova o dono usa e o que significa "pronto" nesta etapa. Ao fechar, rodar `/to-spec` sobre ele.

## Resolution

Decided with the owner on 2026-11-24, backed by [Choose how the trio's names are lettered on the selection screen and in the match HUD](02-trio-name-lettering.md), [Whether any KOF 2003 sound reader touches the V pages Route B would reclaim](05-route-b-pages-unread.md), [Inventory the trio's SVC sound profiles by Import Stage](06-trio-sound-inventory.md), [Define the selection Import Stage for the trio](07-selection-stage.md), and codebase research on the universal fight engine boundary.

1. **Selection Deliverables Sign-off:**
   - The owner officially reviewed and approved the selection stage deliverables: the six-section Stage Playbook (`docs/playbooks/selection.md`), the lean workspace Stage Skill (`.agents/skills/import-stage-selection/SKILL.md`), the central stage ledger (`docs/playbooks/stage-counts.md`), the Fighter Declarations (`docs/fighters/guile.md`, `dhalsim.md`, `chunli.md`), and the automated proof matrix / candidate build tested via `Jogar-Ensaio.cmd`. The selection stage is complete and formally closed.

2. **Order Select & Team Leader Assignment (`stage_id = $12`):**
   - Order Select strips (already installed in `$060FEA` slots `116`–`121` during Stage 1) support placing Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`) in any team order (1st, 2nd, 3rd member) and registering any of them as Team Leader (`$107D14` / `$107D17`).
   - Leader designation displays the native leader badge and passes the leader flag to match initialization (`$023BEA`).

3. **Match Object Allocation & Standby Lifecycle (`$023BEA`):**
   - **Active Team Leader (Member 1):** Allocated at `$101080` (P1) or `$101980` (P2) via offset `+$300` of `$704A2[ID]`, entering **State `$0C0` (`$0409CC`)**.
   - **Standby Partners (Members 2 & 3):** Allocated at `$101380`/`$101680` (P1) or `$101C80`/`$101F80` (P2) via offset `+$304` of `$704A2[ID]`, entering **State `$0C1` (`$040C50`)** in off-screen standby (`action = $0000`).

4. **Match HUD Fix-Layer Name Plate (S1 ROM, Fix Layer):**
   - Spelt `GUILE`, `DHALSIM`, `CHUN-LI` from the declared KOF 2003 HUD Name Alphabet ([ticket 02](02-trio-name-lettering.md)) on the S1 fix layer (`$1ED44`), using genuine typography and the custom-drawn hyphen glyph.
   - Replaces borrowed letter-splicing with clean per-ID table lookups in the fix-layer name directory.
   - Leader badge icon renders adjacent to the active leader's name plate.

5. **Authentic Round Intro Animation (`action $0370`):**
   - In State `$0C0`, the active leader executes `action D0 = $0370` using genuine SVC animation step scripts and sprite frames placed in the Added Space (`$80000+`):
     - **Guile (`$30`):** Authentic SVC round entrance (adjusts sunglasses and combs hair; SVC animation 348).
     - **Dhalsim (`$31`):** Authentic SVC round entrance (levitates/floats down into fighting position).
     - **Chun-Li (`$32`):** Authentic SVC round entrance (martial arts bow/salute; SVC animation 352).
   - **Opponent Rival Scanning (`$040BCA`):** Both intro tables (`$052C00` and `$052D00`) map the imported IDs to generic authentic intro `action $0370` for Round 1; custom rival dialogue scripts and balloons remain deferred.

6. **Intro Sound & Voice Allocation (Owner Decision):**
   - The owner decided to allocate **131 pages** from the 269 safe pages of Route B to provide authentic intro voices for the trio:
     - Guile voice +10 (round start, anim 348).
     - Dhalsim voice +8 (intro).
     - Chun-Li voice +9 (intro, anim 352).
   - Voice requests are triggered via the animation script sound handler (`0x00737A`, opcode `0xFC`) synchronized with the visual intro pose and KOF 2003 round start audio.

7. **Announcer Synchronization & Transition to Neutral (`$02732A` -> State `$000`):**
   - Player movement and attack controls (`+$D0`) remain locked during State `$0C0`.
   - As the announcer's "ROUND 1 ... READY ... GO!" sequence concludes (`$02732A`), State `$0C0` transitions the active leader directly into **State `$000` (Standing Idle, `$02580A`)**.
   - Input controls unlock, cleanly handing over the lifecycle to neutral combat.

8. **Testing Seams & Red/Green Battery:**
   - **Seam 1 (Static ROM & Table Validation):**
     - S1 fix layer contains valid glyph records for `GUILE`, `DHALSIM`, and `CHUN-LI`.
     - `$704A2` offsets `+$300` and `+$304` point to `$0409CC` and `$040C50` for IDs `$30`, `$31`, `$32`.
     - `action $0370` step scripts exist with valid frame durations, Added Space tile indices, and bounding boxes.
     - VROM sample tables and M1 descriptors hold the 131 pages of intro voices.
   - **Seam 2 (Runtime Lifecycle Smoke):**
     - Simulated round start verifies State `$0C0` execution, announcer lock, and transition to State `$000` without CPU crash or RAM corruption.
   - **Seam 3 (Idempotence & Port Descriptor):**
     - Build tools are idempotent; rebuild produces byte-identical candidate binaries.

9. **Owner Proof Level:**
   - **Combined Proof:**
     1. Automated screenshots showing Order Select with Leader indicator, match HUD with fix-layer name plates, and initial intro animation frame.
     2. Interactive play via `Jogar-Ensaio.cmd` (Rehearsal shortcut) so the owner can watch the full intro sequence, hear the voices, and test the transition to "READY... GO!" live.

10. **Definition of Done:**
    - Guile, Dhalsim, and Chun-Li configurable in Order Select with leader assignment; in-match HUD name plates rendering cleanly on the fix layer; authentic SVC intro animations and voices playing upon round start; clean transition to State `$000` after "GO!"; 100% test battery green; Stage Playbook and counts updated; Rehearsal shortcut verified.

_PT-BR:_

## Resolução

Decidido com o dono em 24/11/2026, apoiado no ticket [02](02-trio-name-lettering.md), na [pesquisa 05](05-route-b-pages-unread.md), na [pesquisa 06](06-trio-sound-inventory.md), no ticket [07](07-selection-stage.md) e na pesquisa arquitetural do motor de combate do KOF 2003.

1. **Aprovação dos entregáveis da seleção:** O dono revisou e aprovou formalmente os entregáveis da Etapa 1 (Roteiro da etapa, Skill, tabela de contagens, declarações e atalho do Ensaio verificado). A etapa de seleção está concluída e encerrada.
2. **Seleção de Ordem e Líder (`stage_id = $12`):** As faixas de ordem aceitam Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`) em qualquer posição (1º, 2º ou 3º) e permitem definir qualquer um deles como Líder (`$107D14`/`$107D17`), exibindo a insígnia de líder e transferindo o estado para a inicialização da luta (`$023BEA`).
3. **Alocação de objetos da luta (`$023BEA`):** O líder ativo (membro 1) é alocado em `$101080` (P1) ou `$101980` (P2) pelo deslocamento `+$300` de `$704A2[ID]`, entrando no **Estado `$0C0` (`$0409CC`)**. Os parceiros de reserva (membros 2 e 3) entram em `+$304`, **Estado `$0C1` (`$040C50`)**, em espera passiva fora da tela.
4. **Placa de nome no placar da luta (Fix Layer, S1 ROM):** Grafia `GUILE`, `DHALSIM` e `CHUN-LI` gerada a partir do Alfabeto de Nomes do KOF 2003 (ADR 0005, ticket 02) na camada fixa (`$1ED44`), com o hífen desenhado e a insígnia de líder ao lado do nome ativo.
5. **Animação autêntica de entrada de round (`action $0370`):** No Estado `$0C0`, o líder ativo executa `action $0370` com dados genuínos do SVC no Espaço Acrescentado (`$80000+`): Guile ajeita os óculos e penteia o cabelo (anim 348); Dhalsim levita e desce ao chão; Chun-Li faz a saudação marcial (anim 352). Varredura de rivais em `$052C00`/`$052D00` usa a intro padrão genérica para todas as lutas da Rodada 1.
6. **Alocação de som e vozes de intro (Decisão do Dono):** O dono decidiu alocar **131 páginas** das 269 seguras da Rota B para incluir as falas autênticas de intro do trio: Guile +10 (anim 348), Dhalsim +8 e Chun-Li +9 (anim 352), disparadas pelo tratador de som do script de animação (`0x00737A`, opcode `0xFC`).
7. **Sincronização com o locutor e transição para combate (`$02732A` -> Estado `$000`):** Controles bloqueados durante o Estado `$0C0`. Ao término do anúncio "READY... GO!", o lutador transiciona para o **Estado `$000` (Parado / Idle, `$02580A`)** e os controles do jogador são destravados.
8. **Costuras de teste:** Validação estática de ROM (S1 e tabelas `$704A2`), teste de ciclo de vida de execução (`$0C0` -> `$000`) e idempotência do build.
9. **Nível de prova:** Prints automatizados (Ordem, Placar e Intro) combinados com teste jogável pelo atalho `Jogar-Ensaio.cmd`.
10. **Critério de conclusão:** Trio configurável na Seleção de Ordem com líder; placa no placar correta; animações e vozes de intro tocando no início do round; transição limpa para Estado `$000` após o "GO!"; 100% dos testes verdes; roteiro e contagens atualizados; atalho do Ensaio verificado.
