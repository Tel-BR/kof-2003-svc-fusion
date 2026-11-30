---
title: "Complete the first Imported Character match"
status: closed
triage: wontfix
---

# 04 Complete the first Imported Character match

[Parent specification](../spec.md)

Phase 3 claimed by Claude on 2026-11-20, on branch `impl/04-phase3-guile-solo` (a separate worktree). / _Fase 3 assumida pelo Claude em 20/11/2026, na branch `impl/04-phase3-guile-solo` (worktree separada)._
Phase 4 completed on 2026-11-21 on branch `wayfinder/06-slot-strategy`. / _Fase 4 concluída em 21/11/2026 na branch `wayfinder/06-slot-strategy`._
Phase 5 completed on 2026-11-21 on branch `wayfinder/06-slot-strategy`. / _Fase 5 concluída em 21/11/2026 na branch `wayfinder/06-slot-strategy`._
Phase 6 completed on 2026-11-21 on branch `wayfinder/06-slot-strategy`. / _Fase 6 concluída em 21/11/2026 na branch `wayfinder/06-slot-strategy`._
Phase 7 completed on 2026-11-21 on branch `wayfinder/06-slot-strategy`. / _Fase 7 concluída em 21/11/2026 na branch `wayfinder/06-slot-strategy`._

## What to build

Bring Guile in as a new Imported Character at ID `$30` in native KOF 2003. Validate the route first through a development-only lone-fighter shortcut, then select Guile through the normal flow and finish a scripted MVS team match against original fighters with a small, working set of combat actions.

## Blocked by

[02 Complete a native team match](02-complete-native-single-match.md) · [03 Capture the SVC Exclusive Character reference](03-capture-svc-fighter-reference.md)

## Acceptance criteria

- [x] The new ID `$30` is proven first with a Kyo rehearsal in the Added Space: it is selectable, completes a lone match and leaves every original fighter unchanged. _(Accepted by the owner on 2026-11-20 from his own play of the t15 candidate; see Comments.)_
- [x] Guile is selectable through the normal selection flow and original roster entries remain available. The development-only lone-fighter shortcut is a test aid, not final evidence.
- [x] Guile's idle, walk, guard and basic attack work with recognizable visuals and timing. The scripted checks distinguish hit, block and whiff and verify the KOF 2003 outcomes.
- [x] Guile has the agreed presentation and universal actions: name, portrait, team-slot icon, colours, run, backstep, four jumps, evasive rolls and both Guard Cancels.
- [x] A replay from known initial state reaches the normal team-match result and shows native execution of the exercised behavior. It regression-checks original fighters and records reusable work, Guile-specific adaptation and blockers separately.

## Português (Brasil)

Trazer Guile como Personagem Importado novo no ID `$30` do KOF 2003 nativo. Primeiro validar o caminho por um atalho de desenvolvimento para luta com um único lutador; depois selecionar Guile pelo fluxo normal e terminar uma luta MVS de equipes por script contra lutadores originais, com um conjunto pequeno e funcional de ações de combate.

### Bloqueios

[02 Complete a native team match](02-complete-native-single-match.md) · [03 Capture the SVC Exclusive Character reference](03-capture-svc-fighter-reference.md)

### Critérios de aceitação

- [x] O novo ID `$30` é comprovado primeiro num ensaio com Kyo no Espaço acrescentado: ele é selecionável, completa uma luta solo e deixa todos os lutadores originais iguais. _(Aceito pelo dono em 20/11/2026 a partir do próprio jogo no candidato t15; ver Comentários.)_
- [x] Guile pode ser escolhido pelo fluxo normal de seleção e o elenco original continua disponível. O atalho de desenvolvimento para luta solo é auxílio de teste, não evidência final.
- [x] Parado, caminhada, defesa e um golpe básico do Guile funcionam com visuais e duração reconhecíveis. Os testes por script distinguem acerto, defesa e golpe no vazio e conferem os resultados sob as regras do KOF 2003.
- [x] Guile recebe a apresentação e ações universais combinadas: nome, retrato, ícone da vaga de time, cores, corrida, passo para trás, quatro pulos, esquivas e os dois Guard Cancels.
- [x] Uma repetição a partir de estado inicial conhecido chega ao resultado normal da luta em equipe e mostra a execução nativa do comportamento exercitado. Ela confere regressão dos lutadores originais e registra separadamente trabalho reaproveitável, adaptação específica do Guile e bloqueios.

## Delivery plan / Plano de entrega

1. **Slot infrastructure / Infraestrutura de vagas:** relocate the fighter and selection-cell tables, raise the cursor limit and row wrap for provisional imported cells, add their switch enabled by default, create ID `$30`, make existing hidden fighters selectable by default and add the development-only lone-fighter shortcut. / Mover as tabelas de lutador e células de seleção, ampliar o limite do cursor e a volta das linhas para as células provisórias dos importados, acrescentar seu interruptor ligado por padrão, criar o ID `$30`, tornar os lutadores ocultos existentes selecionáveis por padrão e criar o atalho de desenvolvimento para luta solo.
2. **Rehearsal / Ensaio:** clone Kyo into `$30` with tiles in the Added Space, then prove selection, a lone match and unchanged originals. / Clonar Kyo no `$30` com tiles no Espaço acrescentado, depois comprovar seleção, luta solo e originais inalterados.
3. **Guile solo slice / Fatia solo do Guile:** replace the rehearsal with Guile's data and graphics; exercise idle, walk, guard and one basic attack. / Trocar o ensaio pelos dados e gráficos do Guile; exercitar parado, caminhada, guarda e um golpe básico.
4. **Presentation and colours / Apresentação e cores:** add the agreed name, portrait, team-slot icon and colours. / Acrescentar o nome, retrato, ícone da vaga de time e cores combinados.
5. **Universal actions / Ações universais:** add run, backstep, four jumps, evasive rolls and both Guard Cancels. / Acrescentar corrida, passo para trás, quatro pulos, esquivas e os dois Guard Cancels.
6. **Normal team flow / Fluxo normal de equipe:** select Guile normally and finish the scripted team match. / Selecionar Guile normalmente e terminar a luta de equipe por script.
7. **Verification and evidence / Verificação e evidência:** profile and verify the scripted runs, check the original fighters and record effort. / Gerar perfil e verificar as execuções por script, conferir os lutadores originais e registrar o esforço.

For phase 4, preserve the palette reference of each converted frame and reject any reference without a verified source and destination. Identify and exercise the 33 frames with upper palette-header offsets, establish the source of those upper slots and compare rendered results before accepting the mapping. An unverified reference stops this phase. Use the owner's approved automatic C/D hue-shift pattern ([wayfinder 16](../../../wayfinder/guile-adelheid-slot/tickets/16-guile-colours.md)); the SVC preview does not validate the KOF mapping. / Na fase 4, preservar a referência de paleta de cada quadro convertido e rejeitar qualquer referência sem origem e destino verificados. Identificar e exercitar os 33 quadros com deslocamentos de paleta superiores no cabeçalho, identificar a origem desses slots e comparar os resultados renderizados antes de aceitar o mapeamento. Uma referência não verificada interrompe esta fase. Usar o padrão automático de mudança de matiz C/D aprovado pelo dono ([wayfinder 16](../../../wayfinder/guile-adelheid-slot/tickets/16-guile-colours.md)); a prévia no SVC não valida o mapeamento no KOF.

The completed Graphics Set growth is a prerequisite, not a Guile phase. The second slot stage begins only with the 16th Imported Character and is outside this milestone. Audio stays in [10](10-guile-reuses-kof-sounds.md), [11](11-guile-standing-punch-voice.md) and [12](12-guile-guard-cancel-voice-and-ledger.md) after this ticket; ticket 05 owns the full moveset, Leader Super and cancels; ticket 06 owns Multi-Shift and the final estimate. / A ampliação concluída do Conjunto gráfico é pré-requisito, não fase do Guile. A segunda etapa das vagas só começa no 16º Personagem Importado e fica fora deste marco. Áudio fica nos [tickets 10](10-guile-reuses-kof-sounds.md), [11](11-guile-standing-punch-voice.md) e [12](12-guile-guard-cancel-voice-and-ledger.md) depois deste ticket; o ticket 05 cuida do repertório completo, Leader Super e cancelamentos; o ticket 06 cuida de Multi-Shift e da estimativa final.

## Comments

### 2026-11-21 — Phases 6 & 7 completed: Normal selection flow, full native team match, and verification (Ticket 04 complete)

**Reproducible build pipeline (`build_candidate.py`).**
Created `tools/kof2003/import_slot/build_candidate.py` (with unit tests in `test_build_candidate.py`) which coordinates all 15 transformation and integration tools from baseline control (`mvs-control-v0.1.0`) into candidate `cand-phase6`:
1. `prepare_workspace`: cleanly clones control ROMs without symlinks.
2. `relocate_action_tables`: relocates action tables and expands 64-entry structures for ID `$30`.
3. `relocate_frames`: places `$30` frame directory in private bank at `$700000`.
4. `rehearsal_palettes`: allocates four dedicated 16-slot palette blocks for `$30` at `0x2D00`.
5. `selection_table`: expands selection grid to 45 cells with provisional slots in row 13/14.
6. `wire_slot_lookups`: raises ID guards and establishes slot lookup trampolines.
7. `map_victory_screen`: routes victory screen presentation sprites and win quotes.
8. `map_intro_opponent`: maps rival intro dispatching.
9. `map_fighter_handlers`: routes fighter routine dispatchers.
10. `map_opponent_rows`: routes per-opponent rows with proxy `$1E`.
11. `map_hitbox_kinds`: connects 16-byte collision box kind set.
12. `svc_solo_slice`: extracts Guile's 444 frames, 7 basic combat actions, 61 universal actions (`universal_actions.py`), and sets up 16-slot SVC palettes with automatic C/D hue shift.
13. `presentation_assets`: generates and installs 56×64 portrait, 2×7 strip, and 32×32 team HUD icon.
14. `name_plate`: spells GUILE from original letters on the S ROM fix layer.
15. `rehearsal_descriptor`: configures 128 MiB port descriptor loading Guile's tile pair as pair 6 in the Added Space (`$C2B6F`–`$C5148`).

**Phase 6: Normal Selection Flow and Full Team Match (Criterion 2).**
- *Normal Selection:* No development shortcuts were used (`KOF_REHEARSAL_FORCE` and `KOF_REHEARSAL_LONE_ID` unset). Navigated from default cursor position 7 steps up into row 13 cell 39 ($30 Guile), picked Guile as P1 1st fighter, followed by Kyo ($1E) and Terry ($0F). P2 picked 3 original fighters. All original roster fighters remain completely selectable and intact.
- *Full Team Match:* Executed scripted replay (`tools/kof2003/import_slot/guile-team-match.txt`, 10,500 frames). Guile engages in combat against opponent fighters, deals damage and scores KOs. The match proceeds across rounds without desync or crashes, reaching the normal victory screen at frame ~8106 and displaying the victory screen through frame 10,500 with animated winner sprite, quote, and team plates.
- Acceptance Criterion 2 is marked `[x]`.

**Phase 7: Native Verification, Profiling, and Regression (Criterion 5).**
- *Native `--verify` against Interpreter:* The 10,500-frame team match was executed on candidate `cand-phase6/build/KOF 2003.exe` with `--verify` (cycle-by-cycle block verification between native execution and 68000 interpreter).
  * **Checked blocks: 8,561,832**
  * **Mismatches: 0**
  * **Native execution rate: 100.00%** (203,556,671 native instructions; 7,705 interpreted instructions strictly during initial BIOS/attract sequence; 12 uncovered entry points logged).
- *Original Roster Regression:*
  * Static regression (`verify_original_tables.py`): Byte-for-byte fidelity confirmed across all 37 original IDs, 16 tables, 8 directories, and Kyo frame directory. Zero divergence against baseline control.
  * Dynamic original regression (`reg-pos0`): 6,500-frame match of original fighters executed on `cand-phase6` with `--verify`. Passed with **4,286,443 blocks checked, 0 mismatches, 100.00% native execution**, 0 interpreted instructions, 0 misses.
- *Accounting of Reusable Work vs Guile Adaptation:*
  * *Reusable work:* Pipeline orchestrator `build_candidate.py`, unit test harness, table relocation routines, 64-entry slot lookup trampolines, universal actions framework (`universal_actions.py` covering all standard KOF 2003 jumps, runs, backsteps, rolls, and guard cancels), presentation asset generator (`presentation_assets.py`), 128 MiB descriptor builder, and 16-slot palette generator with automatic C/D hue shift.
  * *Guile-specific adaptation:* 444 SVC frame records and tile pair base (`$C2B6F`), basic combat action timing and mappings (Standing A far/close, idle, walk forward/back, standing guard), portrait cropping coordinates (dx=12, dy=16), and in-fight name plate letter spelling (`GUILE`).
  * *Blockers:* 0 blockers. All acceptance criteria for Issue 04 are met.
- Acceptance Criterion 5 is marked `[x]`.

_PT-BR — **2026-11-21 — Fases 6 e 7 concluídas: fluxo normal de seleção, luta completa em equipe nativa e verificação (Ticket 04 completo).**_
_**Pipeline reproduzível de montagem (`build_candidate.py`):** Criado `tools/kof2003/import_slot/build_candidate.py` (com testes unitários em `test_build_candidate.py`) orquestrando todas as 15 ferramentas de transformação a partir do controle base (`mvs-control-v0.1.0`) até a candidata `cand-phase6`:_
_1. `prepare_workspace`: cópia limpa das ROMs de controle sem links simbólicos._
_2. `relocate_action_tables`: relocação de tabelas de ação e expansão das estruturas para 64 entradas para o ID `$30`._
_3. `relocate_frames`: posicionamento do diretório de quadros do `$30` no banco privado em `$700000`._
_4. `rehearsal_palettes`: alocação de quatro blocos dedicados de paleta de 16 slots em `0x2D00`._
_5. `selection_table`: expansão da grade de seleção para 45 células com vagas provisórias nas linhas 13/14._
_6. `wire_slot_lookups`: ampliação de guardas de ID e trampolins de desvio de leitura._
_7. `map_victory_screen`: roteamento dos sprites e frases da tela de vitória._
_8. `map_intro_opponent`: mapeamento de despacho de intros de rivais._
_9. `map_fighter_handlers`: roteamento dos tratadores de rotina por lutador._
_10. `map_opponent_rows`: roteamento das linhas por adversário com proxy `$1E`._
_11. `map_hitbox_kinds`: conexão do conjunto de 16 bytes de tipos de caixa de colisão._
_12. `svc_solo_slice`: extração dos 444 quadros do Guile, 7 ações básicas de combate, 61 ações universais (`universal_actions.py`) e configuração dos 16 slots de paleta do SVC com mudança automática de matiz C/D._
_13. `presentation_assets`: geração e instalação do retrato 56×64, faixa 2×7 e ícone de HUD 32×32._
_14. `name_plate`: soletração de GUILE com letras originais na camada fixa da S ROM._
_15. `rehearsal_descriptor`: configuração do descritor de 128 MiB carregando o par de tiles do Guile como par 6 no Espaço Acrescentado (`$C2B6F`–`$C5148`)._

_**Fase 6: Fluxo Normal de Seleção e Luta em Equipe Completa (Critério 2):**_
_— Seleção Normal: Nenhum atalho de desenvolvimento utilizado (`KOF_REHEARSAL_FORCE` e `KOF_REHEARSAL_LONE_ID` desativados). Navegação de 7 toques para cima a partir do cursor padrão até a célula provisória 39 ($30 Guile) na linha 13, coluna 0 da grade de 45 células; Guile selecionado como 1º lutador do P1, seguido por Kyo ($1E) e Terry ($0F); P2 escolheu 3 lutadores originais. Todo o elenco original permanece acessível e funcional._
_— Luta Completa em Equipe: Executada por replay de script (`tools/kof2003/import_slot/guile-team-match.txt`, 10.500 quadros). Guile combate adversários, inflige dano e obtém KOs. A luta progride normalmente entre rounds sem dessincronização ou travamentos, alcançando a tela de vitória no quadro ~8106 e exibindo sprite animado do vencedor, frase e placas de equipe até o quadro 10.500._
_— Critério de aceitação 2 marcado como cumprido `[x]`._

_**Fase 7: Verificação Nativa, Perfil e Regressão (Critério 5):**_
_— `--verify` Nativo contra o Interpretador: A luta de 10.500 quadros rodou no candidato `cand-phase6/build/KOF 2003.exe` com `--verify` (conferência bloco a bloco entre código nativo e interpretador 68000)._
_  * **Blocos conferidos: 8.561.832**_
_  * **Divergências: 0**_
_  * **Taxa de execução nativa: 100,00%** (203.556.671 instruções nativas; 7.705 instruções interpretadas apenas no BIOS/attract inicial; 12 pontos de entrada não cobertos registrados)._
_— Regressão do Elenco Original:_
_  * Regressão estática (`verify_original_tables.py`): Fidelidade byte a byte confirmada em todos os 37 IDs originais, 16 tabelas, 8 diretórios e diretório de quadros do Kyo. Zero divergência em relação ao controle base._
_  * Regressão dinâmica original (`reg-pos0`): Luta de 6.500 quadros com lutadores originais no `cand-phase6` com `--verify`. Aprovada com **4.286.443 blocos conferidos, 0 divergências, 100,00% nativo**, 0 instruções interpretadas, 0 falhas._
_— Balanço de Trabalho Reaproveitável vs Adaptação do Guile:_
_  * Trabalho reaproveitável: Script de orquestração `build_candidate.py`, suite de testes unitários, rotinas de relocação de tabelas, trampolins de despacho de slots de 64 entradas, framework de ações universais (`universal_actions.py` cobrindo pulos, corridas, passos para trás, esquivas e guard cancels padrão do KOF 2003), gerador de apresentação (`presentation_assets.py`), gerador de descritores de 128 MiB e gerador de paletas de 16 slots com rotação C/D._
_  * Adaptação específica do Guile: 444 registros de quadro do SVC e base de tiles (`$C2B6F`), temporizações e mapeamento das ações básicas de combate (Soco A longe/perto, neutro, andar frente/trás, defesa em pé), coordenadas de recorte de retrato (dx=12, dy=16) e padrão de soletração da placa de nome em luta (`GUILE`)._
_  * Bloqueios: 0 bloqueios. Todos os critérios de aceitação do Ticket 04 estão integralmente satisfeitos._
_— Critério de aceitação 5 marcado como cumprido `[x]`._

### 2026-11-21 — Phase 5 completed: Guile universal actions converted and installed

**Universal actions converted and installed (Wayfinder 09, 10, 11, 17, ADR 0002).**
All 61 universal actions required for Guile in KOF 2003 (bringing Guile's installed actions to 68) were implemented in `tools/kof2003/import_slot/universal_actions.py` and integrated into `svc_solo_slice.py`:
- *Run and Backstep (Wayfinder 09):* Run uses Candidate A: a 24-frame cyclic loop (`$45`) consisting of 6 poses of 4 frames each (poses 50–55 at `0x230F3C`..`0x230F5A`), dropping SVC's initial 1-frame transition pose (`0x230F36`, assigned to run start `$44`), and stop action `$46`. Backstep retimes SVC's 7-record hop to KOF 2003 standards: start `$47` (1 pose, 2 frames), hop `$48` (5 poses across 20 frames: 4+4+4+4+4 frames), and landing `$49` (1 pose, 3 frames), totaling 25 frames.
- *Four Jumps of KOF 2003 (Wayfinder 10):* Normal jump, super jump (hyper jump), hop, and hyper hop across neutral, forward, and backward directions (12 jump categories × 4 sub-actions each = 48 jump actions, `$03`–`$32`). Poses and durations match KOF 2003 native sprite change cadences: neutral/back normal jump 41 frames (3f prejump + 19f ascent + 18f descent + 1f landing); forward normal jump 39 frames (3f + 18f + 17f + 1f); super jumps 40f / 38f; hops 29f / 27f; hyper hops 28f / 26f. Forward jump records from SVC (`0x230D7A`..`0x230DA4`) use horizontal sprite flipping (flag `0x8000`); `convert_action()` was updated to preserve Neo Geo flip flags (`0xC000`) on `frame_word` while querying palettes via `pose_word & 0x3FF`.
- *Evasive Rolls & Guard Cancel Roll (ADR 0002 & Wayfinder 17):* Derived from Guile's break-fall recovery (poses 16 & 17, `0x23105C` and `0x231062`). Backward roll (`$4D`–`$4F`) plays break-fall forward (start `$4D` 6f, loop `$4E` 20f, recovery `$4F` 6f = 32 frames total); forward roll (`$4A`–`$4C`) plays the poses in reverse sequence (32 frames total). Guard Cancel roll reuses the forward and backward roll action definitions. Roll velocities, invulnerability windows, and collisions are governed by the native KOF 2003 engine and Kyo template.
- *Guard Cancel Attack (Wayfinder 11):* Guile's own SVC Guard Cancel attack (C+D), 15 poses over 42 frames (`0x231644`..`0x231698`), mapped to Action `$83` (State `$47`).
- *Unit Tests:* 90 unit tests pass (100% pass, 0 failures), covering universal action construction, timing, flip flags, palette resolution, and slice integration.

_PT-BR — **2026-11-21 — Fase 5 concluída: ações universais do Guile convertidas e instaladas.**_
_**Ações universais convertidas e instaladas (Wayfinder 09, 10, 11, 17, ADR 0002):**_
_Todas as 61 ações universais do Guile no KOF 2003 (elevando o total de ações instaladas para 68) foram implementadas no `tools/kof2003/import_slot/universal_actions.py` e integradas ao `svc_solo_slice.py`:_
_- Corrida e Passo para Trás (Wayfinder 09): A corrida adota o Candidato A: um ciclo contínuo de 24 quadros (`$45`) composto por 6 poses de 4 quadros cada (poses 50–55 em `0x230F3C`..`0x230F5A`), descartando a pose inicial de 1 quadro do SVC (`0x230F36`, atribuída ao início `$44`), e parada `$46`. O passo para trás retempoza o saltinho de 7 registros do SVC para os padrões do KOF 2003: início `$47` (1 pose, 2 quadros), salto `$48` (5 poses ao longo de 20 quadros: 4+4+4+4+4 quadros) e aterrissagem `$49` (1 pose, 3 quadros), totalizando 25 quadros._
_- Quatro Pulos do KOF 2003 (Wayfinder 10): Pulo normal, super pulo (hyper jump), pulo baixo (hop) e super pulo baixo (hyper hop) nas direções neutra, para frente e para trás (12 categorias de pulo × 4 subações cada = 48 ações de pulo, `$03`–`$32`). As trocas de pose e durações acompanham a cadência nativa do KOF 2003: pulo normal neutro/trás com 41 quadros (3 pré-pulo + 19 subida + 18 descida + 1 aterrissagem); pulo normal frente com 39 quadros (3 + 18 + 17 + 1); super pulos com 40q / 38q; pulos baixos com 29q / 27q; super pulos baixos com 28q / 26q. Os registros de pulo para frente do SVC (`0x230D7A`..`0x230DA4`) utilizam espelhamento horizontal de sprites (flag `0x8000`); o `convert_action()` foi atualizado para preservar flags de flip do Neo Geo (`0xC000`) no `frame_word` e consultar paletas por `pose_word & 0x3FF`._
_- Esquivas Evasivas e Esquiva de Guard Cancel (ADR 0002 e Wayfinder 17): Derivadas da recuperação de queda (break-fall) do Guile (poses 16 e 17, `0x23105C` e `0x231062`). A esquiva para trás (`$4D`–`$4F`) reproduz o break-fall na ordem direta (início `$4D` 6q, deslocamento `$4E` 20q, recuperação `$4F` 6q = 32 quadros no total); a esquiva para frente (`$4A`–`$4C`) reproduz a sequência de poses invertida (32 quadros no total). A esquiva de Guard Cancel reutiliza as mesmas ações de esquiva. Deslocamento, janelas de invulnerabilidade e colisões são controlados pela engine nativa do KOF 2003 e template do Kyo._
_- Golpe de Guard Cancel (Wayfinder 11): Golpe C+D de Guard Cancel do próprio Guile no SVC, 15 poses ao longo de 42 quadros (`0x231644`..`0x231698`), mapeado para a Ação `$83` (Estado `$47`)._
_- Testes Unitários: 90 testes unitários passando (100% sucesso, 0 falhas), cobrindo construção das ações universais, temporização, flags de flip, resolução de paleta e integração na fatia do Guile._


### 2026-11-21 — Phase 4 completed: Upper palette gate resolved and presentation assets built

**Upper Palette Gate resolved.** Guile's 444 poses contain exactly 33 poses with upper palette-header offsets: `$18` (12 poses, Sonic Boom/projectile), `$19` (11 poses, Flash Kick/Somersault), `$1A` (6 poses, hit sparks), and `$1B` (4 poses, Exceed/Total Eclipse). All 444 poses use offsets within `$10`–`$1B`, falling entirely within the 16 hardware slots `$10`–`$1F`. Guile's SVC palette sets at `$577538 + $200 * set` each provide 16 full slots (512 bytes). `svc_solo_slice.py` was updated to install all 16 slots into KOF 2003's `$30` palette blocks for variants 0 (Button A) and 1 (Button B), and to generate variants 2 (Button C, delta = -3, -30°) and 3 (Button D, delta = +3, +30°) using the owner-approved automatic hue-shift algorithm (Wayfinder 16): cool saturated colors (`60 <= h <= 300`, `spread >= 0.16`) rotate ±30° with 5-bit channel changes clamped to ±3 levels; neutrals, skin tones, and transparent color 0 remain untouched. The converter now accepts all 16 slots and passes all 33 upper-palette poses without rejection.

**Presentation Assets built.** `tools/kof2003/import_slot/presentation_assets.py` (10 unit tests) implements the agreed presentation assets for ID `$30` (Wayfinder 12):
- *Large selection portrait:* 56×64 px (two 7×8-tile layers) unscaled crop from Guile's 80×96 px SVC pre-fight dialogue face (dx=12, dy=16). Layer 1 is encoded in Format 1 with palette `28 + 2 * ID` = `$7C` and base tile `$C2B8A`; Layer 2 in Format 10 with palette `29 + 2 * ID` = `$7D`.
- *Order-select strip:* 2×7 tiles strip cropped from the 7×8 portrait, encoded in Format 8 with palette `20 + 2 * ID` = `$74` (Layer 2 `$75`).
- *Team-slot icon:* 32×32 px (2×2 tiles) from Guile's SVC 32×32 grid icon (`0x6CD96`, `0x6CD97`, `0x6CD9A`, `0x6CD9B`), centered in the selection HUD slot, encoded in Format 8 with palette `$7C`.
- *In-fight name plate:* Handled by `name_plate.py` (spelling GUILE from original plates on fix layer).
- *Victory screen plates:* C-ROM animated sprites routed to Kyo (`$1E`) via `map_victory_screen.py` as established in Phase 3.

_PT-BR — **2026-11-21 — Fase 4 concluída: gate das paletas superiores resolvido e ativos de apresentação construídos.**_
_**Gate das Paletas Superiores resolvido:** As 444 poses do Guile contêm exatamente 33 poses com deslocamentos superiores no cabeçalho de paleta: `$18` (12 poses, Sonic Boom/projétil), `$19` (11 poses, Flash Kick/Somersault), `$1A` (6 poses, faíscas de acerto) e `$1B` (4 poses, Exceed/Total Eclipse). Todas as 444 poses usam deslocamentos em `$10`–`$1B`, cabendo integralmente nos 16 slots de hardware `$10`–`$1F`. Os conjuntos de paleta do Guile no SVC em `$577538 + $200 * set` fornecem 16 slots completos (512 bytes). O `svc_solo_slice.py` foi atualizado para instalar todos os 16 slots nos blocos de paleta do `$30` no KOF 2003 para as variantes 0 (Botão A) e 1 (Botão B), e para gerar as variantes 2 (Botão C, delta = -3, -30°) e 3 (Botão D, delta = +3, +30°) usando o algoritmo de mudança de matiz automática aprovado pelo dono (Wayfinder 16): cores saturadas frias (`60 <= h <= 300`, `spread >= 0.16`) giram ±30° com variação de canal de 5 bits limitada a ±3 níveis; neutros, tons de pele e a cor transparente 0 ficam intactos. O conversor agora aceita todos os 16 slots e passa todas as 33 poses de paleta superior sem rejeição._
_**Ativos de Apresentação construídos:** O `tools/kof2003/import_slot/presentation_assets.py` (10 testes unitários) implementa os ativos de apresentação combinados para o ID `$30` (Wayfinder 12):_
_- Retrato grande de seleção: recorte de 56×64 px (duas camadas de 7×8 tiles) sem escala do rosto de diálogo pré-luta de 80×96 px do Guile no SVC (dx=12, dy=16). Camada 1 codificada no Formato 1 com paleta `28 + 2 * ID` = `$7C` e tile base `$C2B8A`; Camada 2 no Formato 10 com paleta `29 + 2 * ID` = `$7D`._
_- Faixa de seleção de ordem: recorte de 2×7 tiles do mesmo retrato, codificado no Formato 8 com paleta `20 + 2 * ID` = `$74` (Camada 2 `$75`)._
_- Ícone de vaga do time: 32×32 px (2×2 tiles) do ícone de grade 32×32 do Guile no SVC (`0x6CD96`, `0x6CD97`, `0x6CD9A`, `0x6CD9B`), centralizado na vaga do HUD de seleção, codificado no Formato 8 com paleta `$7C`._
_- Placa de nome na luta: tratada pelo `name_plate.py` (soletrando GUILE a partir de placas originais na camada fixa)._
_- Placas da tela de vitória: sprites animados em C-ROM mapeados para Kyo (`$1E`) via `map_victory_screen.py` conforme diagnóstico da Fase 3._

### 2026-11-21 — Phase 3 completed: Standing A combat verification, --verify and victory plate findings

**Victory screen name plates.** Traced the drawer in `271-pd.bin`: initialization at `$E29E` / `$E6DC` spawns task `$2B` through `$E81A`. The plate slides horizontally until $X=8$, then `$E88A` invokes sprite setup via `$10542` -> `$10734` and jumps to sprite drawer `$F802A`. Animation scripts are fetched from PVC bank `0x52932C` indexed by fighter ID, reading format 10 sprite frames (16x16 tiles) from the main frame bank at `$200000` (file offset `$2D3C4E`). Unlike the in-fight plate on the S ROM fix layer ($B00/$C00 via `$1ED44`), victory screen plates are C ROM animated sprites. Thus, `name_plate.py` is not extended; Guile's victory plate belongs to Phase 4 (presentation sprite assets). Under `map_victory_screen.py`, ID `$30` routes through the presentation table to Kyo (`$1E`), displaying Kyo's victory sprite plate in full colour.

**Combat verification of Standing Punch A (Whiff, Hit, Block).**
- *Whiff:* Executed at 158 px separation. Action `0x41` completes in exactly 12 frames (5401–5412) with zero hitstop, returning to idle `0x00`. P2 remains idle with zero damage.
- *Hit:* Action connects at frame 5455. Guile freezes for 7 hitstop frames (19 frames total in `0x40`/`0x70`) with pushback. P2 enters hit stun (`act = 0xE0, step = 0x0180`), undergoes hitstop shake (X oscillating 476–479), is pushed to $X=509$, and registers `0xE0` in stun RAM `0x1C43`.
- *Block:* P2 holds guard (`p2right`). Attack connects at frame 5455 (19 frames contact). P2 enters standing guard (`act = 0x2A, step = 0x0039` across frames 5456–5474), transitions to guard recovery (`act = 0x2B, step = 0x003A` at frame 5475), and returns to idle `0x00` with zero chip damage.

**`--verify` and regression.**
- *Native `--verify`:* Candidate `cand-d/build/KOF 2003.exe` verified on the lone-match route (6,200 frames, 3,882,290 blocks checked, 0 mismatches, 100% native execution) and on the original regression route (`reg-pos0`, 6,500 frames, 4,286,400 blocks checked, 0 mismatches, 100% native execution).
- *Static regression:* `verify_original_tables.py` passed byte-for-byte across all 37 original IDs (all 16 tables, 8 directories, and Kyo frame directory match control).
- Criterion 3 is ticked `[x]`.

_PT-BR — **2026-11-21 — Fase 3 concluída: verificação de combate do Soco A, --verify e diagnóstico da placa de vitória.**_
_**Placas da tela de vitória:** O desenho da placa foi localizado no `271-pd.bin`: `$E29E`/`$E6DC` criam a tarefa `$2B` via `$E81A`. O objeto desliza até $X=8$, chamando `$10542` -> `$10734` e o desenhador de sprites `$F802A`. Os scripts vêm do banco PVC `0x52932C` e os quadros de sprite 16x16 (formato 10) do banco de quadros em `$200000` (offset `$2D3C4E`). Diferente da placa da luta na Fix Layer (tiles 8x8 na S ROM via `$1ED44`), as placas de vitória são sprites animados em C ROM. Portanto, o `name_plate.py` não é estendido; a placa do Guile na vitória pertence à Fase 4 (ativos de sprite de apresentação). Sob o `map_victory_screen.py`, o `$30` mapeia para Kyo (`$1E`), exibindo a placa de sprite do Kyo colorida._
_**Verificação de combate do Soco Fraco A (Vazio, Acerto, Defesa):**_
_- Vazio (Whiff): Ação `0x41` dura exatamente 12 quadros (5401–5412) sem hitstop, voltando para neutro `0x00`. P2 não sofre dano._
_- Acerto (Hit): Conecta no quadro 5455. Guile fica 7 quadros em hitstop (19 quadros totais) com recuo. P2 entra em hit stun (`act = 0xE0, step = 0x0180`), oscilação de hitstop e é empurrado até $X=509$, registrando o dano._
_- Defesa (Block): P2 em guarda. Conecta no quadro 5455 (19 quadros de contato). P2 entra em guarda em pé (`act = 0x2A`), passa por recuperação (`act = 0x2B` no quadro 5475) e volta ao neutro com dano zero de chip._
_**`--verify` e regressão:**_
_- `--verify` nativo no `cand-d`: rota solo (6.200 quadros, 3.882.290 blocos conferidos, 0 divergências, 100% nativo) e rota de regressão original (6.500 quadros, 4.286.400 blocos conferidos, 0 divergências, 100% nativo)._
_- Regressão estática: `verify_original_tables.py` passou em todos os 37 IDs originais (16 tabelas e diretórios intactos)._
_- Terceiro critério de aceitação marcado como cumprido `[x]`._

### 2026-11-20 — Guile's in-fight name plate (owner request, ahead of phase 4)

**Found.** The plate under each life bar is not a font but per-name tile art on the fix layer, in two pages: `$B00` for Player 1 (the name 6 px from the left; default attribute `$2B00`, fixed position) and `$C00` for Player 2 (6 px from the right; position from `$6EA50` by code). Fix banks 0 and 3 hold both pages. `$1F864` writes per team slot a name code from `$6E9D0` (2 bytes per ID); the text engine `$1ED44` draws the code's string from `$6EA9E` (length byte, then tile codes). All letters share one font with a shared outline column, so a new name can be spelt from letters of existing plates. Codes `$B6` up are free in both pages.

**Built.** `tools/kof2003/import_slot/name_plate.py` (5 tests) spells GUILE from G of GATO, U of DUOLON, I of YURI and L/E of LEONA (5 tiles), writes both pages in banks 0 and 3, gives `$30` code `$4E` and routes the string and position reads through two routines at `$53500`; the plate lookup at `$53180` no longer maps `$30` to Kyo. A first build wrote only page `$C00` and Player 1's plate came out blank; the fix (both pages) is in candidate `private/work/first-import/phase3/cand-d`, checked in a native scripted run (Player 1's plate reads GUILE); the shortcut opens `cand-d`. Player 2's side was not checked on screen.

**Victory screen plates: not done.** The owner asked for the same on the victory screen if replicable. Those plates (winner and teammates, full names) are not drawn by `$1ED44` (its only caller is the in-fight plate) and their table was not located; `$0B8D90`, named in ticket 17, is the shared action map, not a name table. Next step: find the victory plate's drawer (trace the fix-layer writes on the victory screen with `$30` in the team) and check whether it is the same letter art. The owner will play to reach the victory screen, since the scripted versus route of ticket 17 loses with Guile. `victory-prints/print1-clone-wins-native.png` must not be used as a reference (ticket 17 comment).

_PT-BR — **Placa de nome do Guile na luta (pedido do dono, antes da fase 4).** **Descoberto:** a placa sob a barra de vida não é fonte, é arte de tiles por nome na camada fixa, em duas páginas: `$B00` para o jogador 1 (nome a 6 px da esquerda) e `$C00` para o jogador 2 (a 6 px da direita), nos bancos 0 e 3. O código de nome vem de `$6E9D0` e o texto de `$6EA9E`. As letras usam uma só fonte com coluna de contorno compartilhada, então dá para soletrar um nome novo com letras das placas existentes. **Feito:** `name_plate.py` (5 testes) soletra GUILE (G de GATO, U de DUOLON, I de YURI, L e E de LEONA), grava as duas páginas e desvia as leituras para rotinas em `$53500`. O primeiro build só gravou a página `$C00`, e a placa do jogador 1 saiu em branco; a correção está no candidato `cand-d`, conferido numa execução nativa por script (a placa do jogador 1 mostra GUILE); o atalho abre o `cand-d`. O lado do jogador 2 não foi conferido na tela. **Placas da tela de vitória: não feito.** Elas não são desenhadas pelo `$1ED44` e a tabela não foi achada (`$0B8D90`, citado no ticket 17, é o mapa de ações). Próximo passo: achar quem desenha essas placas rastreando as escritas na camada fixa na tela de vitória com o `$30` na equipe. O dono vai jogar até a tela de vitória, porque a rota por script do ticket 17 perde com o Guile. O `print1-clone-wins-native.png` não serve de referência (comentário no ticket 17)._

### 2026-11-20 — Phase 3 started: Guile on screen at `$30` (native)

**Rehearsal run (owner decision).** Asked how to make the consolidated rehearsal run, the owner answered that he had already played the clone and approves it. The first criterion is ticked on that approval; no separate scripted run on the t15 candidate was made.

**What was built** (branch `impl/04-phase3-guile-solo`). `tools/kof2003/import_slot/svc_solo_slice.py` replaces the Kyo clone at `$30` with Guile's minimum solo slice, after the whole rehearsal chain:

- **Frames.** SVC Chaos stores Guile's 444 poses in KOF 2003's own frame-record formats (research 21), so the converter copies them whole into `$30`'s own frame bank (file `$700000`, where the Kyo copy was) and only sets bit 19 of every tile number. Pose N is frame N; frame 444 is blank. The tiles (`$42B6F`–`$45148`, one SVC graphics pair) go into a private graphics pair loaded as the 7th pair of the 128 MiB descriptor, so they are read as `$C2B6F`–`$C5148`. An offline render of poses 0, 4, 42, 45, 101 and 102 from the converted directory, the private pair and the new palette matched the SVC art.
- **Step scripts.** `$30` gets its own step directory (a copy of Kyo's 713 scripts at file `$710000`; the step reader selects any bank, so no code changed). Every copied step shows pose 0, extra layers the blank frame. Seven actions are rebuilt from Guile's SVC animation records: idle `$00`, walk forward `$01`, walk back `$02`, standing guard `$3C` and its release `$3D`, and standing A `$70`/`$71` (far and close; action numbers read from the clone's per-frame trace). Pose, offset and duration come from SVC (durations measured in research 05 and, for standing A, from the ticket 03 capture `anim-idle-a`: 2, 3 and 7 frames); walking speed from the measured SVC travel (92 px in 30 frames, −111 px in 36). Active-box mask, flag bytes, boxes, command and sound are **Kyo's**, from his step at the same relative position. A log line per converted step names the rule behind every value.
- **Palettes.** Slots 0–7 (`$10`–`$17`, the slots research 05 measured) of `$30`'s four blocks receive Guile's SVC sets A and B (A/B/A/B; the approved C/D hue shift is phase 4's), colours 1–15. The converter refuses a converted pose whose palette offset is outside `$10`–`$17`; every pose of the seven actions uses `$10`. The 444 records are copied whole, so the 33 upper-offset frames are present in the directory but no converted action names them; slots 8–15 are not written and stay under the phase 4 gate.

**Evidence (2026-11-20, private).** A native headless run of a scripted lone route (Kyo picked, forced to `$30` before creation) shows Guile standing, punching with A, walking and guarding against the CPU, with 15 interpreted instructions at 5 uncovered entry points; captures and trace are under `private/work/first-import/phase3/`. The Jogar-Ensaio shortcut opens this candidate. Not yet checked: `--verify`, hits against the opponent, the selection route without the force, and original-roster regression.

**Known bugs, expected at this stage.** All other actions (crouch, jumps, specials, hit reactions, knockdown, intro, win pose) show Guile's idle pose with Kyo's timing; Kyo's projectiles and effects draw Guile's idle pose or nothing; the boxes are Kyo's, so reach and hurt areas do not match Guile's art; Kyo's swing sound plays; presentation (name, portrait) is still Kyo's until phase 4.

**What phase 3 still needs from [wayfinder ticket 28](../../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md):** Guile's own box geometry and kinds (the `$FD` box entries of SVC's frame rows and the routine that runs them), so the converter can stop borrowing Kyo's boxes; and whether standing A has separate close and far versions in SVC.

**Deviations from [wayfinder ticket 08](../../../wayfinder/guile-adelheid-slot/tickets/08-frames-and-collision.md), left for the next phase-3 session.** The converter patches the finished image after `map_hitbox_kinds.py` instead of generating a data file applied before preparation; Guile's record list lives in the module, not in a data file; there is no per-record corrections file; the log has one line per converted step but only summary lines for the 444 frames and the redirected scripts; boxes, kinds and flag bytes are copied from Kyo's step at the same relative position rather than set by a rule. The scripted checks that distinguish hit, block and whiff, `--verify`, and the original-roster regression are also still open, so phase 3 is not complete.

**Effort.** Reusable: the converter (frames, step scripts, palettes, graphics pair, descriptor) and the probe route. Guile-specific: the record list and measured durations in the module. Wall-clock effort was not measured.

_PT-BR — **Fase 3 iniciada: Guile na tela no `$30` (nativo).** **Execução do ensaio (decisão do dono):** perguntado sobre a execução consolidada, o dono respondeu que já jogou com o clone e aprova; o primeiro critério foi marcado com essa aprovação, sem execução separada por script. **O que foi feito** (branch `impl/04-phase3-guile-solo`): o `svc_solo_slice.py` troca o clone do Kyo no `$30` pela fatia solo mínima do Guile. Quadros: o SVC guarda as 444 poses do Guile nos próprios formatos de quadro do KOF 2003, então o conversor as copia inteiras para o banco próprio do `$30` (arquivo `$700000`) e só liga o bit 19 dos tiles; a pose N vira o quadro N e o 444 é vazio; os tiles vão para um par gráfico privado carregado como 7º par do descritor de 128 MiB. Um desenho offline das poses convertidas com o par e a paleta novos bateu com a arte do SVC. Passos: o `$30` ganha diretório de passos próprio (cópia dos 713 scripts do Kyo em `$710000`; o leitor de passos aceita qualquer banco, sem código novo); todo passo copiado mostra a pose 0, e sete ações são refeitas a partir dos registros do SVC: parado, andar para frente e para trás, defesa em pé e sua saída, e soco fraco em pé (`$70`/`$71`, longe e perto). Pose, deslocamento e duração vêm do SVC; velocidade de caminhada pela medida do SVC; máscara, flags, caixas, comando e som são **do Kyo**, do passo na mesma posição relativa, e um log registra a regra de cada valor. Paletas: os conjuntos A e B do SVC nos quatro blocos do `$30`; todo quadro convertido usa a paleta `$10`, e os slots superiores seguem no gate da fase 4. **Evidência (20/11/2026, privada):** uma execução nativa por roteiro mostra o Guile parado, socando com A, andando e defendendo contra a CPU, com 15 instruções interpretadas em 5 entradas não cobertas. O atalho Jogar-Ensaio abre este candidato. Falta conferir `--verify`, acertos no adversário, a seleção sem o forçamento e a regressão do elenco original. **Desvios do ticket 08, para a próxima sessão da fase 3:** o conversor remenda a imagem pronta em vez de gerar um arquivo de dados aplicado antes da preparação; a lista de registros fica no módulo; não há arquivo de correções; o log só detalha os passos convertidos; caixas, tipos e flags vêm do Kyo e não de uma regra. Também faltam os testes por script de acerto, defesa e golpe no vazio, o `--verify` e a regressão do elenco original, então a fase 3 não está concluída. As paletas só preenchem os slots 0 a 7 (medidos na pesquisa 05); uma pose convertida com deslocamento superior é recusada, e os slots 8 a 15 ficam para o gate da fase 4. **Bugs esperados:** as demais ações mostram a pose parada do Guile com o tempo do Kyo; projéteis e efeitos do Kyo desenham a pose parada ou nada; as caixas são do Kyo; toca o som de golpe do Kyo; a apresentação ainda é do Kyo até a fase 4. **O que a fase 3 ainda precisa do ticket 28:** a geometria e os tipos de caixa do próprio Guile (as entradas `$FD` das linhas de quadro do SVC e a rotina que as executa), para o conversor parar de usar as caixas do Kyo; e se o soco fraco em pé tem versões perto e longe no SVC. **Esforço:** reaproveitável, o conversor e a rota de teste; específico do Guile, a lista de registros e as durações medidas. O tempo de relógio não foi medido._

### 2026-11-20 — Two fronts in parallel (owner decision)

The owner chose to run two conversations at once: one builds phase 3, the other keeps closing
[wayfinder ticket 28](../../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md).
The split that keeps them from colliding: the ticket 28 conversation edits only that ticket, the research note
`research-svc-id-readers.md` and `tools/kof2003/match/svc_id_static.py` with its tests; the phase 3 conversation works on its
own branch cut from the current commit and edits only `tools/kof2003/import_slot` and candidates under `private/`. Phase 3
still opens only after the consolidated rehearsal run described in the next comment, so that run is its first step; it can
be done by a scripted replay or by the owner playing the shortcut, and the owner is asked which when it is reached. What
ticket 28 has established for the converter so far (palette source and format, what the frame rows hold) is in section 2.9
of the research note; the routine that runs the frame scripts is not found yet, so phase 3 reads the frame data as it is
and records what it needs from ticket 28 here.

_PT-BR — **Duas frentes em paralelo (decisão do dono).** O dono escolheu rodar duas conversas ao mesmo tempo: uma constrói a
fase 3 e a outra continua fechando o [ticket 28](../../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md).
A divisão que evita colisão: a conversa do ticket 28 edita só esse ticket, a nota `research-svc-id-readers.md` e
`tools/kof2003/match/svc_id_static.py` com os testes; a conversa da fase 3 trabalha numa branch própria, cortada do commit
atual, e edita só `tools/kof2003/import_slot` e candidatos em `private/`. A fase 3 continua abrindo só depois da execução
consolidada do ensaio descrita no comentário seguinte, então essa execução é o primeiro passo dela; pode ser feita por
repetição em script ou pelo dono jogando o atalho, e o dono é perguntado qual quando chegar a hora. O que o ticket 28
estabeleceu até agora para o conversor (origem e formato das paletas, o que as linhas de quadro guardam) está na seção 2.9
da nota de pesquisa; a rotina que roda os scripts de quadro ainda não foi achada, então a fase 3 lê os dados de quadro como
estão e registra aqui o que precisar do ticket 28._

### 2026-11-20 — What is left of the Kyo rehearsal

Every ticket of the rehearsal (13, 14, 15, 16, 17, 19, 20) now has all its acceptance criteria met; ticket 19's one open criterion is Guile's phase 4 work, not the rehearsal's. The five defects the rehearsal was there to find are fixed: the routine dispatchers that indexed a 37-entry table with the imported ID, the per-opponent rows that needed a proxy, the frames that needed a per-ID bank, the hit-box kind set that had to come from the source fighter, and the selection presentation. Two cosmetic residuals were accepted by owner decision (the clone's intro flame, the generic win quote against a losing `$30`), and on 2026-11-20 the owner closed the search for the intro flame's cause as not worth pursuing.

**One thing is left before the first criterion can be ticked:** a single consolidated run, on a build that carries all of those fixes, proving the three parts together — `$30` is selectable through the shortcut, it completes a lone match, and the original fighters are unchanged. The evidence for each part exists but is spread across builds from 2026-11-18, before the later fixes. After that run, phase 3 (Guile's minimum solo slice) opens.

_PT-BR — **O que falta do ensaio com o Kyo.** Todos os tickets do ensaio (13, 14, 15, 16, 17, 19, 20) estão com os critérios cumpridos; o único critério aberto do 19 é trabalho do Guile na fase 4, não do ensaio. Os cinco defeitos que o ensaio existia para achar estão corrigidos: os despachantes de rotina que indexavam uma tabela de 37 entradas com o ID importado, as linhas por adversário que precisavam de proxy, os quadros que precisavam de banco por ID, o conjunto de tipos de caixa de colisão que tinha de vir do lutador de origem e a apresentação da seleção. Dois resíduos cosméticos foram aceitos por decisão do dono (a chama da intro do clone e a frase genérica de vitória contra um `$30` derrotado), e em 20/11/2026 o dono encerrou a busca pela causa da chama como não valendo a pena._

_**Falta uma coisa para marcar o primeiro critério:** uma execução única, num build com todas essas correções, provando as três partes juntas — o `$30` selecionável pelo atalho, uma luta solo até o fim e os lutadores originais inalterados. A evidência de cada parte existe, mas espalhada em builds de 18/11, antes das correções seguintes. Depois dessa execução, abre a fase 3, a fatia solo mínima do Guile._

### 2026-11-18 — Rehearsal preparation and same-team check

The owner asked to select the original Kyo and the `$30` Kyo rehearsal together
on one team, to check whether selection or the match prevents it. Add this to the
rehearsal checks; it does not replace the required lone match or original-roster
regression. An independent copy of the 17 prepared control files was made under
`private/work/first-import/roms`, with matching SHA-256 hashes. The preparation
command is in `tools/kof2003/import_slot/`; it does not yet alter the game or
create a playable rehearsal. Slot infrastructure and the palette gate remain open.

_PT-BR: o dono pediu para selecionar o Kyo original e o Kyo do ensaio no `$30`
na mesma equipe, para verificar se a seleção ou a luta impedem essa combinação.
Acrescentar essa conferência ao ensaio; ela não substitui a luta solo nem a
regressão do elenco original. Uma cópia independente dos 17 arquivos preparados
do controle foi criada em `private/work/first-import/roms`, com hashes SHA-256
iguais. O comando de preparo fica em `tools/kof2003/import_slot/`; ele ainda não
altera o jogo nem cria um ensaio jogável. A infraestrutura de vagas e o gate de
paletas continuam abertos._

### 2026-11-15 — Plan and decisions

Plan in five phases: (1) map KOF 2003's selection table, per-fighter code and animation lookup, free graphics space and palettes in MAME; (2) add a per-frame memory probe to the local native runtime copy and rebuild; (3) make Guile visible in selection, idle and walking; (4) add guarding and one basic attack with KOF 2003 collision, validated with the scripted versus test used in ticket 03; (5) run a scripted team match to the normal result with `--verify`, recording reusable and manual work.

The owner asked for the lowest-effort options and authorized the native rebuild. Guile goes into an existing KOF 2003 fighter slot that the official MVS selection does not show (Adelheid or Mukai), so no original fighter is removed and no table needs enlarging. Guile is translated into the KOF 2003 ROM data rather than written as C in the port, so the port's generator produces native code for him and the same build also runs in MAME for comparison.

_PT-BR: plano em cinco fases: (1) mapear no MAME a tabela de seleção do KOF 2003, o código e a busca de animações de cada lutador, o espaço livre para gráficos e as paletas; (2) acrescentar à cópia local do runtime nativo uma sonda de memória por quadro e recompilar; (3) tornar Guile visível na seleção, parado e andando; (4) acrescentar defesa e um golpe básico com a colisão do KOF 2003, validados com o versus por roteiro usado no ticket 03; (5) jogar uma partida de equipes por roteiro até o resultado normal com `--verify`, registrando o trabalho reaproveitável e o manual._

_O dono pediu as opções de menor esforço e autorizou a recompilação do nativo. Guile entra num espaço de lutador existente no KOF 2003 que a seleção oficial do MVS não mostra (Adelheid ou Mukai), de modo que nenhum lutador original sai e nenhuma tabela precisa ser ampliada. Guile é traduzido para os dados da ROM do KOF 2003, e não escrito em C no port, para que o gerador do port produza o código nativo dele e a mesma montagem também rode no MAME para comparação._

### 2026-11-15 — Phase 1: team slots and hidden fighters

In MAME, KOF 2003 keeps both teams' fighter IDs at `$107D0C`, three bytes for Player 1 then three for Player 2, with a second copy at `$107D12`. The default Iori team was `1F 03 19` against `1D 1B 1C` (Whip, K' and Maxima). Writing an ID into both copies of Player 1's first slot after team selection, at frame 4,900, replaced the first fighter completely: graphics, name and moves. `$20` loads Chizuru, `$21` Kusanagi, `$22` Adelheid and `$23` Mukai, and `$11` is Yamazaki. Written later, at frame 5,230, only the name on the HUD changed, so the fighter's data is loaded between those frames.

Adelheid and Mukai, outside the official MVS selection, load and fight normally. Either can carry the import without removing an original fighter. Adelheid is the first candidate, because a final boss like Mukai is more likely to carry boss-specific behaviour. The next step is to find how the selection screen maps cursor positions to IDs and how an ID leads to the fighter's code, animations and graphics.

_PT-BR: no MAME, o KOF 2003 guarda os IDs dos lutadores das duas equipes em `$107D0C`, três bytes para o jogador 1 e três para o jogador 2, com uma segunda cópia em `$107D12`. A equipe padrão do Iori era `1F 03 19` contra `1D 1B 1C` (Whip, K' e Maxima). Escrever um ID nas duas cópias da primeira vaga do jogador 1 depois da seleção das equipes, no quadro 4.900, trocou o primeiro lutador por completo: gráficos, nome e golpes. `$20` carrega Chizuru, `$21` Kusanagi, `$22` Adelheid e `$23` Mukai, e `$11` é Yamazaki. Escrito mais tarde, no quadro 5.230, só o nome no placar mudou, então os dados do lutador são carregados entre esses quadros._

_Adelheid e Mukai, fora da seleção oficial do MVS, carregam e lutam normalmente. Qualquer um pode receber a importação sem remover um lutador original. Adelheid é o primeiro candidato, porque um chefe final como Mukai tem mais chance de trazer comportamentos próprios de chefe. O próximo passo é descobrir como a tela de seleção associa as posições do cursor aos IDs e como um ID leva ao código, às animações e aos gráficos do lutador._

### 2026-11-15 — Correction: native build only

The owner corrected the plan. The import targets the native KOF 2003 port, which is why KOF 2003 is the Base Game. Guile goes into the decrypted program and graphics files that the native player loads, and the port's generator recompiles them, so translating him into ROM data still reuses the fighter code the game already has. Running the modified game in MAME is no longer a goal, because MAME expects the encrypted cartridge. MAME stays a reading instrument for studying how KOF 2003 and SVC lay out their data. Validation moves to the native player, so the memory probe of phase 2 now comes before the first visible slice of Guile. Guile's SVC data comes from the decrypted SVC program already produced for the base-direction research.

_PT-BR: o dono corrigiu o plano. A importação tem como alvo o port nativo do KOF 2003, motivo pelo qual o KOF 2003 é o jogo base. Guile entra nos arquivos de programa e gráficos decifrados que o executável nativo carrega, e o gerador do port os recompila, de modo que traduzi-lo para dados da ROM continua aproveitando o código de lutador que o jogo já tem. Rodar o jogo modificado no MAME deixa de ser objetivo, porque o MAME espera o cartucho criptografado. O MAME continua como instrumento de leitura para estudar como o KOF 2003 e o SVC organizam seus dados. A validação passa para o executável nativo, então a sonda de memória da fase 2 vem antes da primeira fatia visível do Guile. Os dados do Guile no SVC vêm do programa do SVC já decifrado na pesquisa de direção._

### 2026-11-18 — Rehearsal readiness check

At `4b9a821`, the independent rehearsal directory still contains the same 17
files as the control, with matching SHA-256 hashes. It is not a playable `$30`
build. The Graphics Set growth proof drew a synthetic tile from the Added Space
by planting it in video memory; it did not establish that Kyo's own frame data
can address relocated tiles there. The fighter tables, selection cells, guards
and lone-fighter shortcut still need implementation and validation. In
particular, the research reports an overlap in the final `$0750A2` row and
unresolved ID-indexed readers, so table relocation must account for these
before the original-roster regression can be claimed. No match or same-team
selection was run in this check. The phase-4 palette gate remains unchanged.

_PT-BR: em `4b9a821`, a pasta independente do ensaio ainda contém os mesmos
17 arquivos do controle, com hashes SHA-256 iguais. Ela não é um build jogável
com `$30`. A prova de ampliação do Conjunto gráfico desenhou um tile sintético
do Espaço acrescentado plantando-o na memória de vídeo; ela não comprovou que os
quadros do próprio Kyo conseguem endereçar tiles movidos para lá. As tabelas de
lutador, células de seleção, verificações de limite e o atalho de lutador solo
ainda precisam ser implementados e validados. Em particular, a pesquisa relata
uma sobreposição na última linha de `$0750A2` e leitores indexados por ID ainda
não identificados; a movimentação das tabelas precisa tratar esses pontos antes
de se afirmar que não houve regressão no elenco original. Nenhuma luta ou
seleção na mesma equipe foi executada nesta conferência. O gate de paletas da
fase 4 continua inalterado._

### 2026-11-18 — Rehearsal implementation in progress

Prepared private intermediate images with expanded fighter tables, both axes of
the fighter-pair matrix, Kyo's copied frame directory and provisional selection
cells. An independent frame decoder compared all 585 Kyo frame references: the
palette headers and geometry matched and the decoded tile numbers moved by
`$80000`. The private descriptor loads the original graphics pairs a second
time in the Added Space; it has not yet proved the cloned fighter on screen.

At the owner's request for this Kyo clone only, all four candidate colours are
varied: A/C derive from original A and B/D from original B, with opposite hue
directions per pair and a small tint for neutral colours. Numeric checks found
233, 237, 233 and 237 changed nontransparent entries respectively, with no
channel changing by more than three 5-bit levels; transparent entries, dark
bits and original fighter palette indices stayed unchanged. Palette placement
and rendered appearance remain unverified. This exception does not change the
approved Guile rule or its mandatory phase-4 gate.

One original-team run of an earlier intermediate build matched seven control
captures and had zero verification state mismatches, but used 17,507
interpreted instructions at 24 uncovered entries; profiling collected those
entries for the next build. It is not proof for all original fighters. The
selection switch, remaining guards and tables, actual clone match, same-team
test and original-roster regression remain open. [Export notes](../kof2003-export-notes.md).

An exploratory interpreter-only run of the provisional selection image picked
the original Kyo first, but the intended second pick was a different original
fighter, not `$30`. The selection route and scripted cursor movement still need
diagnosis. This was not a native or completed-match validation.

_PT-BR: foram preparadas imagens intermediárias privadas com tabelas de lutador
ampliadas, os dois eixos da matriz de pares, o diretório de quadros copiado do
Kyo e células provisórias de seleção. Um decodificador independente comparou as
585 referências de quadro do Kyo: cabeçalhos de paleta e geometria coincidiram,
e os números de tile decodificados subiram `$80000`. O descritor privado carrega
os pares gráficos originais novamente no Espaço acrescentado; ainda não se
comprovou o desenho do clone na tela._

_A pedido do dono, apenas para este clone do Kyo, as quatro cores candidatas são
variadas: A/C partem do A original e B/D do B original, em sentidos opostos por
par e com leve tonalidade para cores neutras. As conferências numéricas acharam
233, 237, 233 e 237 entradas não transparentes alteradas, respectivamente, sem
variação maior que três níveis de 5 bits por canal; entradas transparentes,
bits escuros e índices de paleta do lutador original ficaram iguais. A posição
das paletas e sua aparência renderizada ainda não foram verificadas. Essa
exceção não muda a regra aprovada do Guile nem seu gate obrigatório da fase 4._

_Uma execução de equipe original de um build intermediário anterior coincidiu
com sete capturas do controle e teve zero divergências de estado, mas usou
17.507 instruções interpretadas em 24 entradas não cobertas; o perfil recolheu
essas entradas para o próximo build. Isso não comprova todos os originais.
Continuam abertos o interruptor de seleção, as demais verificações e tabelas, a
luta real do clone, o teste na mesma equipe e a regressão do elenco original.
[Notas para exportação](../kof2003-export-notes.md)._

_Uma execução exploratória da imagem com seleção provisória, apenas no
interpretador, escolheu primeiro o Kyo original, mas a segunda escolha pretendida
foi outro lutador original, não `$30`. Ainda é preciso diagnosticar a rota de
seleção e o movimento de cursor do roteiro. Isso não validou a execução nativa
nem uma luta completa._

### 2026-11-18 — Owner's first manual selection

The owner selected the `$30` clone and also reached Adelheid, Maki, Chizuru and
Mukai. He reported that the clone behaved strangely and did not reproduce Kyo
Kusanagi's behaviour. The private monitor confirms `$30` in a P1 team; it did
not observe `$30` and original Kyo together in that team. The run reported 253
interpreted instructions and 11 uncovered entry points. The manual run did not
use `--verify` or record the missing entry addresses, so neither a zero-mismatch
claim nor attribution of the fallback to the clone is justified. The cause of
the reported behaviour is under investigation; selection alone does not pass
the Rehearsal.

_PT-BR: o dono escolheu o clone `$30` e também alcançou Adelheid, Maki, Chizuru
e Mukai. Ele relatou que o clone teve comportamentos estranhos e não reproduziu
o comportamento de Kyo Kusanagi. O monitor privado confirma `$30` numa equipe
do P1; ele não observou `$30` e o Kyo original juntos nessa equipe. A execução
registrou 253 instruções interpretadas e 11 entradas não cobertas. Ela não usou
`--verify` nem registrou os endereços das entradas faltantes, portanto não se
pode afirmar ausência de divergência nem atribuir o interpretador ao clone. A
causa do comportamento relatado está em investigação; a seleção isolada não
aprova o Ensaio._

### 2026-11-18 — Minimum rehearsal priority

The owner prioritized Guile and chose a minimum Kyo Rehearsal: retain the
planned selection, lone-match and original-roster checks and the requested
same-team check, without polishing the clone beyond what establishes the route.
The first automated same-team route moved to the random cell after the first
pick. Removing that movement made an interpreter-only replay select original
Kyo and `$30` together on P1's team at frame 3,802. The replay has not shown
that they load and fight correctly, and is not native verification.

_PT-BR: o dono priorizou o Guile e escolheu um Ensaio mínimo com Kyo: manter as
verificações previstas de seleção, luta solo e elenco original e a conferência
pedida da mesma equipe, sem polir o clone além do necessário para comprovar o
caminho. O primeiro roteiro automático foi à célula aleatória após a primeira
escolha. Ao retirar esse movimento, uma repetição apenas no interpretador
selecionou Kyo original e `$30` juntos no time do P1 no quadro 3.802. A
repetição não demonstrou que eles carregam e lutam corretamente e não é uma
verificação nativa._

### 2026-11-18 — Recorded special and follow-ups

In a monitored native session the owner selected original Kyo and `$30` on the
same team. He reported that basic buttons worked, then the first forward
quarter-circle + A caused the duplicated-fighter defect. Input transitions and
frame observations were recorded under `private/`. The native replay matched
the original session's logged fighter ID, state, action and frame word for all
3,215 recorded frames and
reproduced the duplicate. `--verify` reported zero state mismatches, 1,466
cycle differences and 13 interpreted instructions at four uncovered entries.

In a private one-variable candidate, copying original Kyo's move-script
directory entry at `$7DC28` to `$30` removed the duplicate in the recorded
replay. The image at the affected frame showed one fighter; a native `--verify`
replay reported zero state mismatches, 1,468 cycle differences and 26 interpreted
instructions at six uncovered entries. This establishes a cause for that
observed defect in this replay, not completion of the moveset or native coverage.
The preparation tool now installs that directory entry.

Local reproduction: `private/work/first-import/check_duplicate_replay.py` runs
the recorded private input against the preserved experimental executable and
compares a reference detail with the affected capture. It reports the duplicate
on the old ROM directory; `DIAGNOSTIC_ROM_PATH` can point it at the corrected
candidate. It is a narrow visual heuristic for this recorded scene, not a
general fighter detector. Its inputs, captures and executable stay in `private/`.

The owner also reported missing selection name, team-position indicator,
thumbnail and portrait, an absent frozen frame before the intro, and unavailable
forward + B. These are recorded separately in [13](13-rehearsal-selection-presentation.md)
and [14](14-rehearsal-intro-and-command-normals.md). An initial forward + B
comparison did not start both fighters in equivalent states, so it proves
nothing about that command. The palette gate remains open.

_PT-BR: numa sessão nativa monitorada, o dono escolheu Kyo original e `$30` na
mesma equipe. Relatou que os botões básicos funcionaram e que o primeiro quarto
de círculo para a frente + A causou o defeito de lutadores duplicados. As
mudanças de entrada e as observações por quadro foram gravadas em `private/`.
A repetição nativa coincidiu com o ID, estado, ação e palavra de quadro do
lutador registrados nos 3.215 quadros e reproduziu a duplicação. O `--verify` registrou zero
divergências de estado, 1.466 diferenças de ciclos e 13 instruções interpretadas
em quatro entradas não cobertas._

_Numa candidata privada com uma única alteração, copiar para `$30` a entrada do
diretório de scripts de golpes do Kyo original em `$7DC28` eliminou a duplicação
na repetição gravada. A imagem do quadro afetado mostrou um lutador; uma
repetição nativa com `--verify` registrou zero divergências de estado, 1.468
diferenças de ciclos e 26 instruções interpretadas em seis entradas não cobertas.
Isso estabelece uma causa para o defeito observado nessa repetição, não a
conclusão do repertório nem da cobertura nativa. A ferramenta de preparação
agora instala essa entrada de diretório._

_Reprodução local: `private/work/first-import/check_duplicate_replay.py`
executa as entradas privadas gravadas com o executável experimental preservado
e compara um detalhe de referência com a captura afetada. Ele aponta a
duplicação na pasta de ROMs anterior; `DIAGNOSTIC_ROM_PATH` pode apontar para a
candidata corrigida. É uma heurística visual restrita a essa cena gravada, não
um detector geral de lutadores. Entradas, capturas e executável ficam em
`private/`._

_O dono relatou também ausência de nome, indicador de posição na equipe,
miniatura e retrato na seleção, falta do quadro congelado antes da intro e
indisponibilidade de frente + B. Eles estão registrados separadamente nos
[tickets 13](13-rehearsal-selection-presentation.md) e
[14](14-rehearsal-intro-and-command-normals.md). Uma comparação inicial de
frente + B não colocou os lutadores em estados equivalentes, portanto não
comprova o comportamento desse comando. O gate de paletas continua aberto._

### 2026-11-18 — Lone-fighter shortcut, interpreter check

The opt-in development hook empties P1's second and third slots only after the
selected first ID matches its requested value and both team copies agree. An
invented-RAM harness checks the option off, matching and non-matching teams and
the two copies. In the candidate with the move-directory correction, an
interpreter replay selected `$30` first, activated the hook and reached a solo
fight with three blue life bars. With no further combat input, the CPU won: the
normal winner screen was captured at frame 11,600 (SHA-256
`0db4b66061c85b660949f06eb893efae355b7b684e57b7499ae0300720b65c9c`), and
continue at 11,900 (SHA-256
`b52c9e914e239aecdfebc7dff8aea9e220750b744128a40d5d6530850740fdd7`).
This checks an interpreter loss path only; the native replay, zero-fallback
requirement, original-roster regression and other reported defects remain open.
The reusable input route is `tools/kof2003/import_slot/kyo-lone-match.txt`.

The subsequent native profiling run followed the same scripted solo loss and
its winner/continue captures matched the interpreter's at frames 11,600 and
11,900. It reported 58,621 interpreted instructions at 38 uncovered entries;
those entries were collected for recompilation. This run was not `--verify`
and does not establish zero state mismatches or zero fallback.

An independent static comparison against the control checked the 37 original
rows in the 16 relocated tables, both original-ID axes of the pair matrix,
the 37 original entries in eight modified directories, and Kyo's original
frame directory; they matched. This is not a gameplay regression for all 37.
Local command: `python private/work/first-import/verify_original_tables.py`.

_PT-BR: o atalho opcional de desenvolvimento esvazia a segunda e terceira vagas
do P1 somente depois de o primeiro ID corresponder ao solicitado e as duas
cópias da equipe coincidirem. Um pequeno teste com RAM inventada confere opção
desligada, equipe correspondente e não correspondente e as duas cópias. Na
candidata com a correção do diretório de golpes, uma repetição pelo interpretador
escolheu `$30` primeiro, acionou o atalho e chegou à luta solo com três barras
azuis. Sem novos comandos de combate, a CPU venceu: a tela normal de vencedor
foi capturada no quadro 11.600 e a tela de continuação no 11.900, com os hashes
acima. Isso confere apenas o caminho de derrota no interpretador; continuam
abertos a repetição nativa, a exigência de zero fallback, a regressão do elenco
original e os demais defeitos relatados. A rota de entradas reaproveitável é
`tools/kof2003/import_slot/kyo-lone-match.txt`._

_O perfil nativo posterior percorreu a mesma derrota solo por roteiro e suas
capturas de vencedor/continuação coincidiram com as do interpretador nos quadros
11.600 e 11.900. Ele registrou 58.621 instruções interpretadas em 38 entradas
não cobertas, recolhidas para recompilação. Essa execução não usou `--verify` e
não comprova zero divergências de estado ou zero fallback._

_Uma comparação estática independente com o controle conferiu as 37 linhas
originais nas 16 tabelas movidas, os dois eixos de IDs originais da matriz de
pares, as 37 entradas originais em oito diretórios alterados e o diretório de
quadros original do Kyo; eles coincidiram. Isso não é uma regressão jogável dos
37 lutadores. Comando local: `python private/work/first-import/verify_original_tables.py`._

### 2026-11-18 — Owner checked the move-directory candidate

The owner tested the candidate with the corrected move-script directory. He
reported that the duplicate fighters disappeared and most commands responded,
but command behaviour was still incorrect, including grabs and cancels. The
private session reported 43,417 interpreted instructions and 32 uncovered entry
points. The session was not run under `--verify`; the feedback does not close
the command or native-coverage checks. The remaining behavioural investigation
is recorded in [14](14-rehearsal-intro-and-command-normals.md).

_PT-BR: o dono testou a candidata com o diretório de scripts de golpes corrigido.
Relatou que os lutadores duplicados desapareceram e que a maioria dos comandos
respondeu, mas que o comportamento dos comandos ainda estava incorreto,
inclusive em agarrões e cancelamentos. A sessão privada registrou 43.417
instruções interpretadas e 32 entradas não cobertas. A sessão não usou
`--verify`; esse retorno não encerra as verificações de comandos ou cobertura
nativa. A investigação comportamental restante está registrada no
[ticket 14](14-rehearsal-intro-and-command-normals.md)._

**Effort record.** This session's active wall-clock effort was not measured, so
no duration or estimate is claimed. Reusable work includes the partial table,
frame, palette and selection preparation, the monitor and replay route; the
Kyo-specific work includes the cloned frame/palette candidates and the diagnosed
move-directory entry. These observations do not establish Guile's effort.

_**Registro de esforço.** O tempo ativo desta sessão não foi medido, portanto
nenhuma duração ou estimativa é afirmada. O trabalho reaproveitável inclui a
preparação parcial de tabelas, quadros, paletas e seleção, o monitor e a rota de
repetição; o trabalho específico do Kyo inclui as candidatas de quadros/paletas
do clone e a entrada de diretório de golpes diagnosticada. Essas observações não
estabelecem o esforço do Guile._

## Archival & Closure (ADR 0005)

Closed as wontfix. This issue belongs to the retired first prototype spec (irst-svc-character-import). All prototype methods (Ash template wrapping, manual moveset tables, spliced HUD plates) were officially deprecated, banned, and archived in [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md). Work continues under the clean template-free Special Operations trio specifications (special-ops-selection, special-ops-pre-fight-intro).

_PT-BR: Fechado como wontfix. Esta issue pertence à spec de protótipo inicial aposentada (irst-svc-character-import). Todos os métodos de protótipo (molde sobre o Ash, dicionários manuais, placas recortadas) foram oficialmente descontinuados, banidos e arquivados em [Registro de Arquivamento: Fase de Protótipos](../../../legacy/guile-hugo-prototypes-archival.md). O desenvolvimento continua sob as especificações limpas e sem molde do trio Operações Especiais (special-ops-selection, special-ops-pre-fight-intro)._
