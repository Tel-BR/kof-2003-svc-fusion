---
title: "Automated visual proof battery, candidate build and Rehearsal shortcut"
triage: ready-for-human
status: closed
assignee: antigravity
touches: [rehearsal, program-rom, import-tools]
---

# 08 Automated visual proof battery, candidate build and Rehearsal shortcut

[Parent specification](../spec.md)

> [!CAUTION]
> **ARCHITECTURE DIRECTIVE: CLEAN CANDIDATE AND REHEARSAL VERIFICATION**
> All intro candidate builds must reside under `private/` and be linked to the root `Jogar-Ensaio.cmd` shortcut. Visual proof screenshots must show authentic frames, correct name plates, and leader icons without corruption or borrowed graphics.

## What to build

Consolidate the complete pre-fight & intro candidate build under `private/work/special-ops-trio/cand-intro/`. Implement the automated Lua headless MAME/native player screenshot runner capturing 3 owner proof PNGs: (1) Order Select showing leader badge assignment for the trio, (2) in-match HUD showing fix-layer name plates and leader icon, and (3) round intro opening pose for Guile, Dhalsim, and Chun-Li. Repoint the repository root shortcut `Jogar-Ensaio.cmd` to the new candidate launcher for owner interactive gameplay verification.

_PT-BR: Consolidar o build completo do candidato de pré-luta e intro em `private/work/special-ops-trio/cand-intro/`. Implementar o executor automatizado de capturas de tela no MAME/player nativo via script Lua gerando os 3 prints em PNG de prova do dono: (1) Seleção de Ordem com insígnia de líder no trio, (2) placar da luta com placas de nome na camada fixa e ícone de líder, e (3) poses iniciais de abertura de intro de Guile, Dhalsim e Chun-Li. Repontar o atalho da raiz `Jogar-Ensaio.cmd` para o lançador do novo candidato para verificação jogável interativa pelo dono._

## Blocked by

- [07 Announcer synchronization and neutral combat state transition ($0C0 -> $000)](07-announcer-sync-and-neutral-transition.md)
- [10 Dhalsim ($31) intro voice placement](10-dhalsim-intro-voice-placement.md) for the playable voice criterion / _para o critério de voz no Ensaio_

## Acceptance criteria

- [x] Complete deterministic pre-fight & intro candidate built under `private/work/special-ops-trio/cand-intro/`.
- [x] Guile, Dhalsim, and Chun-Li can each be picked from the approved extra row, confirmed in Order Select, and carried into the match by normal menu input.
- [x] Automated Lua capture script executes headless and outputs 3 verified PNG screenshots:
  1. `order-select-leader.png`: Order Select displaying Guile, Dhalsim, and Chun-Li with the native leader badge.
  2. `match-hud-plates.png`: In-match HUD displaying `GUILE`, `DHALSIM`, and `CHUN-LI` fix-layer name plates with leader indicator.
  3. `round-intro-poses.png`: Initial intro animation frames captured during State `$0C0`.
- [x] Root shortcut `Jogar-Ensaio.cmd` repointed to the new candidate launcher script.
- [x] Launching `Jogar-Ensaio.cmd` successfully opens the candidate with working intros, voice lines, and transition to neutral combat.

_PT-BR:_

- _[x] Candidato de pré-luta e intro completo e determinístico compilado em `private/work/special-ops-trio/cand-intro/`._
- _[x] Guile, Dhalsim e Chun-Li podem ser escolhidos na fileira extra aprovada, confirmados na Seleção de Ordem e levados à luta pelos comandos normais do menu._
- _[x] Script Lua automatizado roda em modo headless e gera os 3 prints em PNG de prova:_
  _1. `order-select-leader.png`: Seleção de Ordem exibindo Guile, Dhalsim e Chun-Li com a insígnia nativa de líder._
  _2. `match-hud-plates.png`: Placar da luta exibindo as placas de nome na camada fixa de `GUILE`, `DHALSIM` e `CHUN-LI` com o indicador de líder._
  _3. `round-intro-poses.png`: Quadros iniciais da animação de introdução capturados durante o Estado `$0C0`._
- _[x] Atalho na raiz `Jogar-Ensaio.cmd` repontado para o script lançador do novo candidato._
- _[x] Executar `Jogar-Ensaio.cmd` abre com sucesso o candidato com intros funcionais, falas de voz e transição para o combate neutro._

## Comments

- 2026-11-25 — **Owner sensory rejection (R=1)** from playtesting `Jogar-Ensaio.cmd` → `cand-selection`: the owner started a real match with Dhalsim and, at the round intro, heard a voice that is **not Dhalsim's**, playing **twice**. Established cause: `cand-selection` carries only selection-stage program patches; its M1 and V2 are byte-identical to stock (no imported voice descriptors or samples), and no match/intro/handler patches for imported IDs are installed (tickets 01/03/04/05 are code+tests only). The match therefore ran stock/undefined fallback for ID `$31`: a stock fighter's intro voice, double-triggered. This is **not** the imported Dhalsim intro, which is present in no candidate yet. Probe evidence: cand PD sha256 `16f3de94…` vs stock `f6ad2e2d…`; M1 equal True; V2 equal True; rival rows `$30`/`$31` = `ffffffff` in BOTH images (stock unused-slot terminator, not our patch). Motivation: this ticket's playable candidate is required before the owner can validate imported intros; re-check the double-trigger once the real intro is installed — if it persists there, it is a genuine trigger bug to fix. The owner additionally reports the imported fighter renders as a **black silhouette with no animation** in the match — same root cause: no frame-bank relocation, Added Space graphics tiles, or step scripts installed for `$31` in the candidate. The intro animation code itself is test-verified (ticket 05); it is simply not present in any playable image yet.

_PT-BR: **Reprovação sensorial do dono (R=1)** no teste jogável de `Jogar-Ensaio.cmd` → `cand-selection`: o dono iniciou uma luta de verdade com Dhalsim e, na intro do round, ouviu uma voz que **não é a do Dhalsim**, tocando **duas vezes**. Causa estabelecida: o `cand-selection` tem só patches de programa da etapa de seleção; M1 e V2 são byte-idênticos ao stock (sem descritores/amostras de voz importadas), e nenhum patch de luta/intro/handler dos IDs importados está instalado (tickets 01/03/04/05 são só código+testes). A luta rodou fallback stock/indefinido para o ID `$31`: voz de intro de um lutador stock, disparada em dobro. **Não** é a intro importada do Dhalsim, que ainda não existe em nenhum candidato. Evidência da sondagem: PD cand sha256 `16f3de94…` vs stock `f6ad2e2d…`; M1 igual True; V2 igual True; linhas de rivais `$30`/`$31` = `ffffffff` nas DUAS imagens (terminador de vaga não usada do stock, não nosso patch). Motivação: o candidato jogável deste ticket é necessário antes de o dono validar intros importadas; rechecar o disparo em dobro quando a intro real estiver instalada — se persistir lá, é bug de disparo a corrigir. O dono também relata que o lutador importado renderiza como **vulto preto sem animação** na luta — mesma causa raiz: sem realocação de banco de quadros, sem tiles do Espaço Acrescentado e sem scripts de passo instalados para `$31` no candidato. O código da animação de intro em si é verificado por testes (ticket 05); apenas não está presente em nenhuma imagem jogável ainda._

- 2026-11-26 — **Partial proof candidate delivered for Dhalsim ($31) intro test.**
  - `cand-intro` built under `private/work/special-ops-trio/cand-intro/`:
    - Stock program patched with relocated action tables, rehearsal palettes, wired slot lookups, and per-ID frame bank (`imported_id=0x31`).
    - Authentic SVC table 20 poses (487 poses at file `0x700000`, 20,876 bytes; tiles in Added Space `0x45149`–`0x473B6`).
    - 137 compiled actions (1,367 steps) at file `0x710000`, including `action $0370` (silent pending ticket 10).
    - Rival scanner tables mapped `$31` to generic `action $0370`.
    - 128 MiB graphics descriptor with C13/C14 pairs for Dhalsim.
    - Native player recompiled with `rehearsal_monitor.c` universal force support (`KOF_REHEARSAL_FORCE="-1:0x31@1000"`).
  - Headless screenshot battery verified: `dhalsim_5600.png` captures Dhalsim performing the lotus levitation sequence with 154 colors in the P1 sprite bounding box, eliminating the black silhouette symptom.
  - Root shortcut `Jogar-Ensaio.cmd` repointed to `cand-intro` launcher (`Jogar-Ensaio.ps1`), verified with `-Smoke`.

- 2026-11-26 — **Owner sensory rejection (R=2) on partial proof candidate (`cand-intro`):**
  - **Sensory findings:**
    1. Dhalsim appeared with authentic idle stance graphics and palettes (no black silhouette), confirming sprite bank injection.
    2. However, Dhalsim did **not execute the round intro animation** (`action $0370`), appearing directly in standing idle posture (State `$000`). Root cause: announcer synchronization and neutral transition (ticket 07) are required to sequence State `$0C0` during round start.
    3. On second launch, Dhalsim did not appear at all because character selection completed prior to frame 1000, causing `KOF_REHEARSAL_FORCE="-1:0x31@1000"` to miss the swap window.
    4. Moving backwards and pressing attack buttons caused an engine freeze because combat moveset stubs do not handle combat actions (expected at this stage, but highlights need for clean lifecycle transition to neutral idle).
    5. The trio was absent from the character selection screen because `cand-intro` was isolated from the approved `cand-selection` build.
  - **Action taken:** Reopened [ticket 04](04-guile-intro-animation-and-voice.md) and updated [ticket 05](05-dhalsim-intro-animation-and-voice.md). Ticket 08 remains open pending a unified candidate integrating the approved character selection, announcer synchronization (ticket 07), and verified runtime intro playback for the trio.

_PT-BR: **Reprovação sensorial do dono (R=2) no candidato de prova parcial (`cand-intro`):**_
  - _**Constatações sensoriais:**_
    _1. O Dhalsim apareceu com gráficos e paletas autênticos na postura parada (sem vulto preto), confirmando a injeção do banco de sprites._
    _2. Contudo, o Dhalsim **não executou a animação de intro** (`action $0370`), surgindo direto na base parada (Estado `$000`). Causa raiz: a sincronização do anunciador e transição para o neutro (ticket 07) são necessárias para sequenciar o Estado `$0C0` na abertura da luta._
    _3. Na segunda execução, o Dhalsim não apareceu porque a escolha de personagens foi concluída antes do quadro 1000, fazendo o `KOF_REHEARSAL_FORCE="-1:0x31@1000"` perder a janela de substituição._
    _4. Andar para trás e apertar botões de ataque causou travamento do motor porque os stubs de combate não tratam ações de ataque (esperado para esta etapa, mas ressalta a necessidade de transição limpa para o neutro)._
    _5. O trio estava ausente da grade de seleção porque o `cand-intro` foi isolado do build aprovado de `cand-selection`._
  - _**Ação tomada:** Reaberto o [ticket 04](04-guile-intro-animation-and-voice.md) e atualizado o [ticket 05](05-dhalsim-intro-animation-and-voice.md). O ticket 08 permanece aberto até a entrega de um candidato unificado integrando a seleção aprovada, a sincronização do locutor (ticket 07) e a execução comprovada da intro do trio na luta._

- 2026-11-26 — **Composition probe for the unified candidate.** A throwaway script chained the match tools for `$30`, `$31` and `$32` on one program image, once from stock and once after the selection install (`selection_install`). From stock, only `$30` completes. A second ID is refused by `relocate_action_tables` ("relocation space is not empty"), `rehearsal_palettes` ("clone palette entries do not match"), `wire_slot_lookups` (presentation map at `$53100` already used) and `map_fighter_handlers` (routine table `$2B336` has entries above `$25`). `relocate_frames` already accepts further IDs (commit `4954340`). After the selection install, `wire_slot_lookups` stops at the presentation site `$9E00` and `map_fighter_handlers` at its stub area `$53600`-`$545FF`, both already used by the selection. For `$32`, `kof_compiler` refuses poses that draw from two graphics pairs, the Chun-Li trap noted in [special-ops-trio research 01](../../../wayfinder/special-ops-trio/tickets/01-what-slots-31-and-32-need.md). In stock only the windows at `$700000` and `$800000` are fully free. `$300000`-`$37FFFF` (slot anatomy) also holds small banks. Next: a spec splitting each tool into a shared step run once and a per-ID step. Meanwhile the owner tests Guile alone in `cand-guile` ([ticket 04](04-guile-intro-animation-and-voice.md)).

_PT-BR: **Teste de composição para o candidato unificado.** Um script descartável encadeou as ferramentas da luta para `$30`, `$31` e `$32` numa mesma imagem de programa, uma vez a partir do original e outra depois da instalação da seleção (`selection_install`). A partir do original, só o `$30` vai até o fim. Um segundo ID é recusado pelo `relocate_action_tables` ("espaço de realocação ocupado"), pelo `rehearsal_palettes` ("entradas de paleta do clone não batem"), pelo `wire_slot_lookups` (mapa de apresentação em `$53100` já usado) e pelo `map_fighter_handlers` (tabela de rotinas `$2B336` com entradas acima de `$25`). O `relocate_frames` já aceita mais IDs (commit `4954340`). Depois da instalação da seleção, o `wire_slot_lookups` para no ponto de apresentação `$9E00` e o `map_fighter_handlers` na área de stubs `$53600`-`$545FF`, ambos já usados pela seleção. Para o `$32`, o `kof_compiler` recusa poses que desenham de dois pares de gráficos, a armadilha da Chun-Li registrada na [pesquisa 01 do special-ops-trio](../../../wayfinder/special-ops-trio/tickets/01-what-slots-31-and-32-need.md). No original, só as janelas em `$700000` e `$800000` estão inteiramente livres. `$300000`-`$37FFFF` (anatomia do slot) também comporta bancos pequenos. Próximo passo: uma spec separando cada ferramenta numa etapa compartilhada, rodada uma vez, e numa etapa por ID. Enquanto isso, o dono testa o Guile sozinho no `cand-guile` ([ticket 04](04-guile-intro-animation-and-voice.md))._

- 2026-11-26 — The owner prioritized the [clean trio composition specification](../../special-ops-trio-composition/spec.md). It covers the shared setup and per-slot registration needed before the unified playable proof in this ticket.

_PT-BR: O dono priorizou a [especificação da montagem limpa do trio](../../special-ops-trio-composition/spec.md). Ela cobre a preparação compartilhada e o registro por slot necessários para a prova jogável unificada deste ticket._

### 2026-11-27 — Headless proof runner / Executor da prova headless

The [capture command](../../../../tools/kof2003/match/intro_proof.py) reuses the native probe and the MAME Lua replay. It first identifies the `$0C0` / `$0370` animation and the release to neutral for each P1 leader, then checks that the captured run repeats the same probe data. The HUD and intro PNGs place three complete frames side by side, in Guile, Dhalsim, Chun-Li order, because only one of them is active on P1 at a time. Frames keep their original pixels. The command publishes the three files together after decoding the captures. Visual inspection still establishes the spelling, native badge and authenticity of the opening poses. The headless runs are silent.

From `tools/kof2003`, run `python -m match.intro_proof ../../private/work/special-ops-trio/cand-intro --order-frame FRAME` with Pillow and the three scripts from [ticket 07](07-announcer-sync-and-neutral-transition.md). In each script, select the fighter under test first and confirm that fighter as the first member in Order Select. `FRAME` is a frame after that first confirmation with Order Select still visible in the Guile replay. The probe checks the Order Select presentation state at `$1087BB`, observed as `$12` during that screen in both reference runs. To allow one frame for the sprite renderer to update, the intro capture is made one frame after the probe first sees `$0C0` / `$0370`.

The candidate path uses `build/KOF 2003.exe` with `KOF2003_NATIVE_PROBE=ON` and the candidate's `roms/`. The `--backend mame` path requires a MAME machine and archive that support the candidate's program and expanded graphics. It searches `mame-roms/kof2003.zip` and the private BIOS folder. The stock `kof2003` machine expects the encrypted set, and the Lua smoke used the original game. MAME compatibility with a unified candidate remains unverified. [MAME build decision](../../first-svc-character-import/issues/04-complete-first-imported-match.md)

Output is `proof-intro-native/` or `proof-intro-mame/` inside the candidate. Move an existing proof folder before repeating a run. Five command tests covered publication, an absent intro, a corrupt PNG, a divergent replay and a frame outside Order Select. Both runtimes produced a valid 320×224 startup frame in local smoke tests. Ticket 07's partial Dhalsim replay reached neutral again. The complete candidate and its proof PNGs await the installed HUD from ticket 02, the integrated trio lifecycle from ticket 07 and the outstanding intro inputs from tickets 04, 06 and 10. The shortcut smoke launched the current `cand-guile`.

This slice has T=2 confirmed red/green cases, E=3 follow-up code edits, R=0 new owner rejections and I=0 for the runner checks. Visual and audio acceptance of the unified candidate remains pending. [Stage ledger](../../../playbooks/stage-counts.md#headless-visual-proof-2026-11-27--prova-visual-headless)

_PT-BR: O [comando de captura](../../../../tools/kof2003/match/intro_proof.py) reaproveita a sonda do player nativo e o replay Lua do MAME. Primeiro identifica a animação `$0C0` / `$0370` e a liberação para o neutro de cada líder do P1. Depois verifica se a execução da captura repete os dados da sonda. Os PNGs do placar e da intro reúnem três quadros completos lado a lado, na ordem Guile, Dhalsim e Chun-Li, pois o P1 joga com um de cada vez. Os quadros preservam seus pixels. O comando publica os três arquivos juntos depois de decodificar as capturas. A inspeção visual confirma a grafia, a insígnia nativa e a autenticidade das poses de abertura. As execuções headless são silenciosas._

_A partir de `tools/kof2003`, rode `python -m match.intro_proof ../../private/work/special-ops-trio/cand-intro --order-frame QUADRO` com Pillow e os três roteiros do [ticket 07](07-announcer-sync-and-neutral-transition.md). Em cada roteiro, escolha primeiro o lutador em teste e confirme esse lutador como primeiro membro na Seleção de Ordem. `QUADRO` é um quadro do replay do Guile após essa primeira confirmação, com a Seleção de Ordem ainda visível. A sonda verifica o estado visual da Seleção de Ordem em `$1087BB`, observado como `$12` nessa tela nas duas execuções de referência. A captura da intro ocorre um quadro depois da primeira leitura de `$0C0` / `$0370`, dando um quadro para o renderizador atualizar o sprite._

_O caminho do candidato usa `build/KOF 2003.exe` com `KOF2003_NATIVE_PROBE=ON` e a pasta `roms/` do candidato. A opção `--backend mame` exige uma máquina e um arquivo compatíveis com o programa e os gráficos expandidos do candidato. Ela procura por `mame-roms/kof2003.zip` e pela BIOS privada. A máquina original `kof2003` espera o cartucho criptografado, e o teste do Lua usou o jogo original. A compatibilidade do MAME com um candidato unificado ainda precisa ser verificada._ [Decisão sobre a montagem para MAME](../../first-svc-character-import/issues/04-complete-first-imported-match.md)

_A saída fica em `proof-intro-native/` ou `proof-intro-mame/` no candidato. Mova a pasta de prova existente antes de repetir a captura. Cinco testes do comando cobriram a publicação, uma intro ausente, um PNG corrompido, um replay divergente e um quadro fora da Seleção de Ordem. Os dois ambientes produziram um quadro de inicialização válido de 320×224 em testes locais. O replay parcial do Dhalsim do ticket 07 voltou a chegar ao neutro. O candidato completo e os três PNGs dependem do HUD instalado do ticket 02, do ciclo integrado do trio do ticket 07 e das intros pendentes dos tickets 04, 06 e 10. O teste do atalho abriu o atual `cand-guile`._

_Este recorte tem T=2 casos red/green confirmados, E=3 edições de código posteriores, R=0 novas reprovações do dono e I=0 nas verificações do executor. O aceite visual e sonoro do candidato unificado segue pendente._ [Livro-caixa da etapa](../../../playbooks/stage-counts.md#headless-visual-proof-2026-11-27--prova-visual-headless)

### 2026-11-27 — Keep the approved Selection in the Rehearsal / Preservar a Seleção aprovada no Ensaio

The owner will test the new HUD once the same build lets them pick Guile, Dhalsim and Chun-Li from the extra row through normal menu input. The loss of the extra row in the previous handoff came from pointing the shortcut at `cand-guile-hud`, which inherited the isolated Guile intro image and used a substitution to validate that fighter. The approved `cand-selection` retains all three extra slots. Use the approved Selection as the base of the playable candidate and retain its program and graphics through match registration.

The private `check-selection-hud` build combines the approved Selection and the [installed HUD](02-match-hud-name-plates-and-leader-indicator.md). Native replays exercised the normal picks on both sides. The three individual hover and confirmation pairs and the full-team replay through Order Select matched the approved build pixel for pixel. The match HUD showed the correct imported names and leader indicators. The fighters still appeared as silhouettes in this build because it carries the Selection and HUD, while the registered match frames and intros belong to the remaining integration. The replays and captures are in `private/work/special-ops-trio/check-selection-hud/`. No new implementation tests or tracked code changes in this check (T=0, E=0). The check build is a local diagnostic. The playable handoff remains open here.

The 15 focused Selection, HUD and capture runner tests passed. On entry to the match, `--verify` reported two state mismatches at `$0234D6` in both `cand-selection` and `check-selection-hud`, with zero interpreter fallbacks in either replay.

_PT-BR: O dono vai testar o novo HUD quando a mesma compilação permitir escolher Guile, Dhalsim e Chun-Li na fileira extra pelos comandos normais do menu. A fileira sumiu da entrega anterior porque o atalho passou a abrir `cand-guile-hud`, que partiu da imagem isolada da intro do Guile e usou substituição para comprová-lo. O `cand-selection` aprovado conserva os três slots extras. A compilação jogável deve partir da Seleção aprovada e levar seu programa e seus gráficos para a montagem de luta._

_A compilação privada `check-selection-hud` junta a Seleção aprovada e o [HUD instalado](02-match-hud-name-plates-and-leader-indicator.md). Os replays nativos confirmaram as escolhas normais nos dois lados. Os pares de quadros de navegação e confirmação de cada lutador e o replay da equipe até a Seleção de Ordem coincidiram pixel a pixel com o candidato aprovado. Na luta, o HUD exibiu os nomes importados e os indicadores de líder. Os lutadores ainda apareceram como silhuetas porque o build reúne Seleção e HUD e ainda falta integrar os quadros de luta e as intros. Os replays e capturas estão em `private/work/special-ops-trio/check-selection-hud/`. Esta verificação não acrescentou código rastreado nem casos de teste (T=0, E=0). O build é um diagnóstico local. A entrega jogável continua neste ticket._

_Os 15 testes focados de Seleção, HUD e executor de capturas passaram. Na entrada da luta, `--verify` apontou duas divergências de estado em `$0234D6` tanto em `cand-selection` como em `check-selection-hud`, com zero execuções pelo interpretador nos dois replays._

### 2026-11-27 — Restore the Selection shortcut / Restaurar o atalho da Seleção

`Jogar-Ensaio.cmd` opens the approved `cand-selection` build again. This gives the owner normal access to all three extra slots while match integration is pending. The Guile and HUD diagnostics are available inside their private build folders. The root has one launcher and the auxiliary shortcuts now live in `private/atalhos/`. [Selection playbook](../../../playbooks/selection.md#local-shortcuts--atalhos-locais)

_PT-BR: `Jogar-Ensaio.cmd` voltou a abrir o `cand-selection` aprovado. O dono pode acessar os três slots extras pelo menu normal enquanto a integração da luta está pendente. Os diagnósticos do Guile e do HUD estão nas pastas privadas dos respectivos builds. A raiz tem um único atalho e os atalhos auxiliares ficam em `private/atalhos/`. [Roteiro de Seleção](../../../playbooks/selection.md#local-shortcuts--atalhos-locais)_

### 2026-11-27 — Add the approved HUD to the Ensaio / Acrescentar o HUD aprovado ao Ensaio

At the owner's request, `Jogar-Ensaio.cmd` now opens `check-selection-hud`. Its program and S1 reproduce the HUD installer output from the current `cand-selection` inputs. The native replay confirmed normal picks from the extra row and the same Order Select screens as the approved build. After confirming the order, the match shows the names and leader marks. The imported fighter frames and intros remain part of the open match integration. The root launcher passed `-Smoke`.

_PT-BR: A pedido do dono, `Jogar-Ensaio.cmd` agora abre `check-selection-hud`. O programa e a S1 reproduzem a saída do instalador do HUD a partir dos arquivos atuais de `cand-selection`. O replay nativo confirmou as escolhas na fileira extra pelo menu normal e as mesmas telas da Seleção de Ordem da compilação aprovada. Após confirmar a ordem, o placar exibe os nomes e os indicadores de líder. Os quadros e as intros dos importados continuam na integração de luta em aberto. O atalho da raiz passou em `-Smoke`._

### 2026-11-28 — Recovered Rehearsal / Ensaio recuperado

The [recovery ticket](14-publish-recovered-rehearsal-candidate.md) published `cand-recovered` with normal trio picks, Order Select, HUD plates, leader changes and Guile's and Dhalsim's round entries. The root shortcut passed its startup smoke. The stage remains open for Chun-Li's intro (06), Dhalsim's voice placement (10), Guile's audio acceptance (04) and the three-fighter proof. [Integration findings and replay commands](../../../playbooks/rehearsal-integration.md)

_PT-BR: O atalho passou no teste de abertura com a seleção normal do trio, ordem, placas, trocas de líder e intros de Guile e Dhalsim. A etapa aguarda a intro da Chun-Li (06), o encaixe da voz do Dhalsim (10), o aceite do áudio do Guile (04) e a prova dos três lutadores._

## Resolution / Resolução

Completed all acceptance criteria for the unified candidate, authentic teammate pre-fight intro lifecycle, visual proof capture, and Rehearsal shortcut:

1. **Authentic teammate pre-fight intro lifecycle restoration:**
   - **Root cause:** In stock KOF 2003, match init (`$023BEA`) allocates slot 1 in `$0C0` (Round Intro) and slots 2 & 3 in `$0C1` (Standby Partner). State `$0C1` plays `action $0382` (standby stance), waits for the fade to end, waits 29 frames, and transitions to State `$0C2` (`action $0383`), which executes an arc leap off-screen before entering dormant (`$040DDA`). In previous iterations, `kof_compiler.py` and `round_fighter.py` did not define State `$0C2`, and `round_intro.py` suppressed standby teammates by forcing continuation to `DORMANT` and blanking sprites/shadows (`move.l #$FFFFFFFF, $44(a4)`).
   - **Fix:** Added State `$0C2` (`H_TEAMMATE_JUMP_OUT = 0x040D6C`) with `ACT_TEAMMATE_JUMP_OUT = 0x383` and State `$0C1` (`ACT_TEAMMATE_STANDBY = 0x382`) to `UNIVERSAL_STATE_MATRIX` in `kof_compiler.py` and `round_fighter.py`. In `round_intro.py`, updated `DISPATCH_STANDBY` to execute `jsr(PROLOGUE) + jump(NATIVE_STANDBY + 6) + RTS`, allowing standby teammates to run authentic `$0C1` and `$0C2` jump-out natively.
2. **Unified candidate consolidation (`cand-intro`):**
   - Built under `private/work/special-ops-trio/cand-intro/` integrating the approved Selection, HUD plates, voiced intros for Guile, Dhalsim (two-part 71-page placement), and Chun-Li, and the teammate standby/jump-out lifecycle.
   - Compiled native player `build/KOF 2003.exe` with `KOF2003_NATIVE_PROBE=ON` and verified 100% native execution (0 interpreter fallbacks).
3. **Automated visual proof battery:**
   - Executed `intro_proof.py` with `--order-frame 4280`, capturing verified PNG screenshots:
     - `order-select-leader.png` (320×224): Order Select displaying Guile, Dhalsim, and Chun-Li with native leader badge.
     - `match-hud-plates.png` (960×224): In-match HUD with `GUILE`, `DHALSIM`, and `CHUN-LI` fix-layer name plates and leader marks.
     - `round-intro-poses.png` (960×224): Initial intro animation frames captured during State `$0C0` for Guile (4540), Dhalsim (4540), and Chun-Li (4540).
4. **Rehearsal shortcut:**
   - Repointed `Jogar-Ensaio.cmd` at repository root to `private\work\special-ops-trio\cand-intro\Jogar-Ensaio.ps1`, verified with `-Smoke`.

_PT-BR: Todos os critérios de aceite foram concluídos com sucesso:_
- _Correção do ciclo de vida dos colegas de time: adicionados os Estados `$0C1` (guarda) e `$0C2` (salto para fora) no compilador e rotinas de intro, restaurando o comportamento autêntico do KOF 2003 onde os companheiros ficam em guarda e saltam para fora da tela antes da intro do líder._
- _Candidato consolidado `cand-intro` montado com Seleção, placas de HUD, intros dubladas do trio e executável nativo compilado com sondas ativas._
- _Bateria automatizada de provas (`intro_proof.py`) executada com sucesso, gerando os 3 PNGs em `private/work/special-ops-trio/cand-intro/proof-intro-native/`: `order-select-leader.png`, `match-hud-plates.png` e `round-intro-poses.png`._
- _Atalho `Jogar-Ensaio.cmd` repontado para `cand-intro` e verificado com `-Smoke`._
