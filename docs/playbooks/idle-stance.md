# Standing Idle Stage Playbook / Roteiro da etapa de Postura Parada

## 1. Stage Overview & Done Criteria / Visão geral e critérios de conclusão

Repeat the clean [ADR 0005](../adr/0005-curated-tier-and-template-free-architecture.md)
Standing Idle verification and stabilization pattern. Starting from an approved
[Pre-fight & Intro](pre-fight-intro.md) candidate with Route F audio, this stage
proves that every imported fighter leaves its round entrance and settles into its
exact donor Standing Idle (`$000`) on both sides, repeats the complete cycle
silently in rhythm with SVC Chaos, and returns cleanly to Standing Idle after both
unilateral and simultaneous normal team switches. Round 1 is Guile `$30` (SVC
Table 19), Dhalsim `$31` (Table 20) and Chun-Li `$32` (Table 18). The
[spec](../specs/special-ops-idle-stance/spec.md) defines the stage, with its
initial Guile premise updated by [ticket 02](../specs/special-ops-idle-stance/issues/02-restore-guile-idle-and-trio-parity.md#resolution--resolução)
and the standing-turn index corrected by [trio diagnosis ticket 02](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolution).

| Behavior | Verified pattern |
|---|---|
| Standing Idle (`$000`) parity | Compiles SVC Animation `0` with `END_RESTART` on the final step only and zero sound words (`idle_cycle.py`). Native replays check two full uninterrupted cycles plus the restart on both P1 and P2 (`idle_native_replay.py`). Always track the engine step counter (`obj +$48`) alongside drawn pose (`obj +$64`): donor animations that repeat images across steps (Guile's records 4–7 repeat 0–3) look like half-cycles under pose-only telemetry. [Ticket 02](../specs/special-ops-idle-stance/issues/02-restore-guile-idle-and-trio-parity.md) |
| Silence | Donor Standing Idle scripts carry zero fighter-specific sound commands (`sound is None` on every compiled step). Runtime sound-queue verification during idle is carried as an explicit note to Basic Combat. |
| Normal switch recovery | Stationary actions (`$000`, `$033`–`$037`) and tag-in landing (`$064`) begin with step command `$02` (`CMD_VELOCITY_ZERO` via `kof_compiler.STATIONARY_ACTIONS`) so tag-in leap horizontal speed (`vel_x = $00140000`) zeroes on landing. Incoming fighters settle into a repeating Standing Idle within 60 ticks (measured: 21 ticks, 0 turn ticks) facing the opponent across all unilateral and simultaneous switches without stalling in `$036`. [Ticket 01](../specs/special-ops-idle-stance/issues/01-return-to-standing-idle-after-switches.md) |
| Standing turn (`$036`) & index guard | Turn actions (`$036` standing turn, `$037` crouching turn) are one-shot (`END_HOLD`, `ONE_SHOT_POSTURE_ACTIONS`). Standing turn `$036` maps to authentic SVC animation `$18` (requested by SVC shared code at `$028CB6` after facing check `$017FC4`), correcting the earlier `$1A` mapping (standing guard start). `round_fighter.round_tables` enforces `MappingStatus` and refuses to install `UNVERIFIED` placeholder states. [Diagnosis ticket 02](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md) |
| Comparison anchors | Anchor KOF 2003 to the first released Standing Idle frame (state `0`, action `0`, step `0` after `GO`). Anchor SVC to the first standing-animation restart **after** the round countdown begins (never pre-fight dialogue), confirming every anchor against probe telemetry. Compare pose order, per-step holds, loop restart, default palette, facing on both sides and foot-origin alignment; each game keeps its own HUD, camera, announcer and stage art. |
| Side-by-side clips & Rehearsal | Generate one paired lossless `.webp` (`15 fps`) + self-contained interactive `.html` viewer (2× side-by-side, pose segment timeline with restart marker, and 3× Foot-Origin Light Table at `(80, 204)`) per fighter under `private/` (`idle_clips.py`). Build one deterministic cumulative Route F candidate (`prepare_trio_route_f.py`), verify identical hashes across two builds, and repoint `Jogar-Ensaio.cmd` only when permitted by `docs/agents/parallel-work.md`. [Ticket 03](../specs/special-ops-idle-stance/issues/03-comparison-clips-candidate-and-rehearsal.md) |

**Done** requires all of the following:
- each fighter's compiled Standing Idle declares its exact donor step count, hold sequence, single final-step restart and zero sound words, matching live post-countdown MAME measurements in SVC;
- `match.idle_native_replay` passes two full cycles plus restart on both P1 and P2 for every fighter, using step counter `+$48` and drawn pose `+$64`;
- `match.idle_proof` passes every unilateral and simultaneous normal switch segment (correct incoming ID, facing opponent, repeating Standing Idle within 60 ticks, no stalled or flapping `$036` turn);
- verified posture indices (`$000` idle = `$00`, `$036` standing turn = `$18`) pass `test_svc_posture_indices.py` with no unverified placeholder installed;
- Selection, Pre-fight & Intro (`intro_proof --order-frame 4280`) and Route F (`test_route_f_trio_runtime.py`) regressions stay green on the integrated candidate, and two builds yield identical ROM and pack SHA-256 hashes;
- one paired `.webp` + `.html` side-by-side comparison clip per fighter is generated under `private/` and approved by the owner;
- `Jogar-Ensaio.cmd` opens the verified candidate cleanly (`-Smoke` exit 0) when parallel-work rules permit;
- Fighter Declarations, this playbook, the stage skill, sourced [stage counts](stage-counts.md) and the trio map are updated.

Out of scope: walk/jump physics and speeds, hitboxes/hurtboxes, normals, guard and hit reactions, throws, specials, supers, and full Multi-Shift / Change Attack rules.

**Banned anti-patterns:**
- running legacy template-copy scripts (`relocate_action_tables.py`, `wire_slot_lookups.py`, `map_fighter_handlers.py`, `relocate_frames.py`, `build_candidate.py`) or borrowing another fighter's action tables (ADR 0005);
- diagnosing idle period from drawn pose alone without checking the engine step counter (`obj +$48`);
- anchoring SVC comparison clips before the round countdown starts (capturing pre-fight dialogue or early stance poses);
- omitting `CMD_VELOCITY_ZERO` (`$02`) from stationary posture actions or tag-in landing (`$064`);
- installing unverified placeholder SVC animation numbers (such as `$1A` standing guard start for `$036` standing turn);
- committing ROMs, probe logs, frames, `.webp`/`.html` clips or any derived game data outside ignored `private/`.

_PT-BR: Repetir o padrão limpo (ADR 0005) de verificação e estabilização da Postura Parada. Partindo de um candidato aprovado de Pré-luta e Intro com áudio na Rota F, a etapa comprova que cada lutador sai da entrada de round diretamente para sua Postura Parada (`$000`) autêntica nos dois lados, repete o ciclo inteiro em silêncio no ritmo do SVC Chaos e retorna de forma limpa à Postura Parada após trocas normais unilaterais e simultâneas. A rodada 1 é Guile `$30` (Tabela 19), Dhalsim `$31` (Tabela 20) e Chun-Li `$32` (Tabela 18)._

- _**Paridade da Postura Parada (`$000`):** compila a Animação `0` do SVC com `END_RESTART` apenas no último passo e zero palavras de som. Os replays nativos conferem dois ciclos completos mais o reinício em P1 e P2, lendo sempre o contador de passo (`obj +$48`) junto da pose desenhada (`obj +$64`) para não confundir imagens repetidas do doador (como os registros 4–7 do Guile) com meio ciclo._
- _**Silêncio:** os scripts doadores de Postura Parada têm zero comandos de som próprios. A checagem da fila de som em execução fica registrada como nota para o Combate Básico._
- _**Retorno após troca normal:** as ações paradas (`$000`, `$033`–`$037`) e o pouso (`$064`) começam com `$02` (`CMD_VELOCITY_ZERO`), zerando o deslizamento horizontal do salto de troca e eliminando o travamento na virada em pé `$036`._
- _**Virada em pé (`$036`) e guarda de índices:** as viradas (`$036`, `$037`) são de execução única (`END_HOLD`). A virada em pé `$036` usa a animação autêntica `$18` do SVC (`$028CB6`), corrigindo o antigo mapeamento `$1A` (início da defesa em pé) feito antes do ticket 02 do diagnóstico. O `round_tables` recusa estados `UNVERIFIED`._
- _**Âncoras e clipes:** KOF 2003 ancorado no primeiro quadro liberado em Postura Parada; SVC ancorado no primeiro reinício da animação em pé **após** o cronômetro começar a contar, confirmado pela sonda. Gera-se um par `.webp` sem perdas (`15 fps`) + `.html` interativo com Mesa de Luz 3× em `(80, 204)` por lutador sob `private/`._

_**Pronto** exige: ciclos compilados idênticos às durações do SVC (e medições ao vivo no MAME), bateria nativa 6/6 verde nos dois lados, prova de trocas 16/16 verde, testes de índices de postura verdes, regressões de Seleção/Intro/Rota F verdes com hashes idênticos em duas montagens, clipes lado a lado aprovados pelo dono, `Jogar-Ensaio.cmd -Smoke` verde (quando permitido) e documentação/contagens fechadas. Ficam fora: movimentação, caixas, golpes, reações e regras completas de Multi-Shift. São proibidos: scripts legados de molde, medição de ciclo sem `+$48`, âncora SVC pré-contagem, ações paradas sem `CMD_VELOCITY_ZERO`, índices provisórios não verificados (como `$1A` para `$036`) e dados de jogo fora de `private/`._

## 2. Stage Tools / Ferramentas da etapa

Run from the repository root with Python 3, Pillow and pytest, using the owner's
private dumps and a probe-enabled native player (`KOF2003_NATIVE_PROBE=ON`). Read
tool internals only on failure or extension.

| Tool | Role / Função |
|---|---|
| [kof_compiler.py](../../tools/kof2003/import_slot/kof_compiler.py) | Universal state matrix with `MappingStatus`, `STATIONARY_ACTIONS` (`CMD_VELOCITY_ZERO`), `ONE_SHOT_POSTURE_ACTIONS`, and `SVC_ENGINE_ANIMATION_SITES` (including standing turn `$18` at `$028CB6`) / matriz universal e índices verificados |
| [round_fighter.py](../../tools/kof2003/import_slot/round_fighter.py) | Shared declaration compiler (`round_tables`) enforcing verified indices, velocity braking and one-shot turns / compilador compartilhado da declaração |
| [prepare_trio_route_f.py](../../tools/kof2003/import_slot/prepare_trio_route_f.py) | Deterministic cumulative Route F candidate builder plus `rom_hashes` verification / construtor determinístico do candidato integrado |
| [idle_cycle.py](../../tools/kof2003/import_slot/idle_cycle.py) | Reads the compiled Standing Idle (`$000`) steps, holds, restart flag and sound words from `round_tables` / leitor do ciclo compilado |
| [idle_replay.py](../../tools/kof2003/match/idle_replay.py) | Core verifier checking two full cycles + restart, step/pose agreement, palette, facing, floor height and silence / verificador central de ciclo |
| [idle_native.py](../../tools/kof2003/match/idle_native.py) & [idle_native_replay.py](../../tools/kof2003/match/idle_native_replay.py) | Native probe adapter and 6-leader P1/P2 round-start replay battery over `round-intro-30/31/32.txt` / bateria nativa nos dois lados |
| [idle_proof.py](../../tools/kof2003/match/idle_proof.py) & [trio-switches.txt](../../tools/kof2003/match/scripts/trio-switches.txt) | Native replay verifier for unilateral (`p1-alone`, `p2-alone`) and `simultaneous` normal team switches / prova de retorno após trocas |
| [idle_clips.py](../../tools/kof2003/match/idle_clips.py) | Post-countdown SVC vs. KOF 2003 telemetry alignment and paired lossless `.webp` + interactive `.html` Light Table generator / gerador de clipes comparativos |

Build the cumulative Route F candidate (run twice into distinct output paths under
`private/` to compare hashes, and build an `--unvoiced` control when running
Route F audio regressions):

```powershell
$work = 'private/work/special-ops-trio'
$dumps = 'private/work/decryption-mame/results'
python tools/kof2003/import_slot/prepare_trio_route_f.py --selection "$work/cand-selection/roms" --stock "$dumps/kof2003-port" --svc-dir "$dumps/svc-port" --svc-program "$dumps/svc-program-mame/maincpu.bin" --output "$work/cand-idle-integrated"
```

Run the Standing Idle native parity battery, switch-return proof, and comparison
clip builder from `tools/kof2003` (all outputs must stay under `private/`):

```powershell
Set-Location tools/kof2003
py -3 -m match.idle_native_replay ../../private/work/special-ops-trio/cand-idle-integrated ../../private/work/special-ops-idle-stance/integrated-idle-battery
py -3 -m match.idle_proof "../../private/work/special-ops-trio/cand-idle-integrated/build/KOF 2003.exe" ../../private/work/special-ops-trio/cand-idle-integrated/roms ../../private/work/special-ops-idle-stance/integrated-switch-proof
py -3 -m match.idle_clips ../../private/work/special-ops-trio/cand-idle-integrated ../../private/work/special-ops-idle-donor ../../private/work/special-ops-idle-stance/clips
```

_PT-BR: Execute os comandos acima a partir da raiz (montagem do candidato) e de `tools/kof2003` (bateria nativa de Postura Parada, prova de trocas e geração dos clipes comparativos). Todas as entradas privadas e saídas permanecem sob `private/`._

## 3. Red/Green Test Battery / Bateria de testes red/green

The agreed seams are:
- compiled round tables, stationary velocity braking, one-shot turns, and verified SVC posture indices (`$000`, `$033`–`$037`);
- compiled Standing Idle cycle holds, single restart, silence, and agreement with live SVC MAME holds (`private/work/special-ops-idle-donor/live-summary.json`);
- synthetic and native Standing Idle capture verification (catching 4-step Guile restarts, skipped/repeated steps, drift, frozen loops, anchor mismatch, palette/facing/floor/sound regressions);
- unilateral and simultaneous normal-switch recovery analysis (catching stalled `$036` turns, flapping turns, wrong incoming ID, facing away, late return or non-repeating idle);
- SVC post-countdown & KOF release clip anchoring, step alignment, lossless `.webp` + interactive `.html` output and `private/` path guards;
- deterministic candidate hashing (`rom_hashes`), plus Stage 1–2 and Route F regressions.

Use `/tdd` for behavior changes. Documentation tickets need link, structure and roadmap checks only.

```powershell
$env:PYTHONPATH = 'tools/kof2003'
python -m pytest -q `
  tools/kof2003/import_slot/tests/test_round_fighter.py `
  tools/kof2003/import_slot/tests/test_idle_cycles.py `
  tools/kof2003/import_slot/tests/test_svc_posture_indices.py `
  tools/kof2003/import_slot/tests/test_prepare_trio_route_f.py `
  tools/kof2003/match/tests/test_idle_proof.py `
  tools/kof2003/match/tests/test_idle_replay.py `
  tools/kof2003/match/tests/test_idle_native.py `
  tools/kof2003/match/tests/test_idle_native_replay.py `
  tools/kof2003/match/tests/test_idle_clips.py
```

Also run the Stage 2 regressions on the integrated candidate before sign-off:
- `python -m match.intro_proof ../../private/work/special-ops-trio/cand-idle-integrated --order-frame 4280` (from `tools/kof2003`);
- `test_route_f_trio_runtime.py` with `KOF_ROUTE_F_TRIO_CANDIDATE` and `KOF_ROUTE_F_TRIO_CONTROL` (probe + `KOF2003_YM_TRACE` player);
- `python -m pytest tools/roadmap` and the full active suite (`python -m pytest tools`).

**Known automated limits (carried to Basic Combat):**
- `idle_native.py` checks engine stability on palette word (`obj +$6C`: `0070`/`0072`/`0070`) and normalised floor height (`obj +$28 == 0`) rather than pixel-comparing against SVC; the side-by-side 3× Light Table clips supply the visual SVC check.
- `idle_cycle.py` / `idle_native.py` check silence from the compiled step script (`0` sound words), not from a live YM2610 / Route F sound-queue trace during the idle loop.
- Standing turn `$036` (`$1A→$18`) is verified statically against SVC `$028CB6` (`test_svc_posture_indices.py`), because `CMD_VELOCITY_ZERO` resolves post-switch drift (`turn_ticks == 0`) so no current switch replay triggers `$036` at runtime.

_PT-BR: A bateria cobre tabelas compiladas, frenagem de velocidade nas ações paradas, índices verificados de postura (`$18` para virada em pé), ciclos e durações do doador, verificador sintético e nativo nos dois lados, retorno após trocas unilaterais/simultâneas, alinhamento e geração dos clipes e hashes determinísticos. Antes do aceite, rode também `intro_proof`, `test_route_f_trio_runtime.py`, `tools/roadmap` e a suíte completa. Os limites conhecidos (paleta/chão comparados ao motor em vez dos pixels do SVC, silêncio lido no script compilado e virada `$036` ainda não disparada em replay vivo) seguem documentados para o Combate Básico._

## 4. Step-by-Step Procedure / Procedimento passo a passo

1. Run `python tools/roadmap/build_roadmap.py --agora <ticket>`, claim the ticket
   (isolating in `private/worktrees/` if another agent is active), and read this
   playbook's section 1, ADR 0005 and each target fighter's declaration.
2. Verify donor facts from the owner's SVC dumps and live post-countdown MAME
   captures under `private/`: Standing Idle (`$000` / SVC Animation `$00`,
   verified by live SVC measurement) step count, ordered holds, any repeated
   donor pose records, silence (0 sound words), and verified posture/turn
   indices (`$15`–`$19` in `kof_compiler.SVC_ENGINE_ANIMATION_SITES`, including
   standing turn `$18` at `$028CB6`).
3. Confirm `round_fighter.round_tables` installs only `VERIFIED` / `OWNER_APPROVED`
   rows, zeroes velocity on `STATIONARY_ACTIONS` + `$064`, and keeps turns one-shot
   (`END_HOLD`). Add or update per-fighter cycle expectations in `test_idle_cycles.py`
   and `idle_native_replay.py` when extending to a new round (e.g. Round 2 Shotos).
4. Build the cumulative Route F candidate twice with `prepare_trio_route_f.py` and
   verify identical SHA-256 hashes across all ROMs and `route-f.bin` (`rom_hashes`).
   Build an `--unvoiced` control if audio regressions will run.
5. Run the focused pytest battery (section 3), `match.idle_native_replay` (all
   leaders on both sides), `match.idle_proof` (unilateral + simultaneous switches),
   and Stage 2 regressions (`intro_proof`, `test_route_f_trio_runtime.py`).
6. Generate the paired `.webp` + `.html` side-by-side comparison clips with
   `match.idle_clips`, confirm post-countdown SVC anchors and KOF release anchors
   in `summary.json`, and inspect every clip. Repoint `Jogar-Ensaio.cmd` only when
   all checks pass and `--agora` shows no other active holder of `rehearsal`, then
   confirm `./Jogar-Ensaio.cmd -Smoke` exits 0 and present the clips to the owner.
7. After owner approval, update each Fighter Declaration (section 6), record
   sourced T/E/R/I counts in the closing ticket and [stage-counts.md](stage-counts.md),
   update the trio map, run `python -m pytest tools` and `/code-review`, and commit
   only task-owned tracked files.

_PT-BR:_
1. _Rode `--agora`, faça o claim (em worktree própria se houver outro agente ativo) e leia a seção 1, ADR 0005 e as declarações._
2. _Confirme nos dumps do SVC e nas capturas ao vivo pós-contagem do MAME sob `private/`: contagem de passos da Postura Parada (Animação `$00`, verificada em medição ao vivo), durações em ordem, eventuais registros repetidos, silêncio e índices verificados em `SVC_ENGINE_ANIMATION_SITES` (`$15`–`$19`, incluindo virada `$18`)._
3. _Confirme que `round_tables` aceita apenas estados verificados/aprovados, zera velocidade nas ações paradas + `$064` e mantém viradas em `END_HOLD`._
4. _Monte o candidato cumulativo com Rota F duas vezes e compare todos os hashes (`rom_hashes`), gerando o controle `--unvoiced` quando rodar regressão de som._
5. _Rode a bateria pytest da seção 3, `idle_native_replay`, `idle_proof` e as regressões de Pré-luta/Rota F._
6. _Gere os clipes `.webp` + `.html` com `idle_clips`, confira as âncoras em `summary.json` e inspecione cada clipe. Reaponte o `Jogar-Ensaio.cmd` apenas quando tudo passar e `--agora` permitir, confira `-Smoke` e apresente os clipes ao dono._
7. _Após aprovação, atualize as Declarações, registre T/E/R/I com fontes no ticket e em `stage-counts.md`, atualize o mapa, rode os testes e `/code-review`, e commite só arquivos rastreados da tarefa._

## 5. Owner Proof / Prova do dono

This stage uses **side-by-side SVC vs. KOF 2003 comparison clips** backed by
automated native replays, plus an optional Rehearsal check through
`Jogar-Ensaio.cmd`.

Generate the private clips from `tools/kof2003`:

```powershell
py -3 -m match.idle_clips ../../private/work/special-ops-trio/cand-idle-integrated ../../private/work/special-ops-idle-donor ../../private/work/special-ops-idle-stance/clips
```

| Deliverable / Entregável | Inspect / Conferir |
|---|---|
| `clips/postura-parada-<slug>.html` | Interactive viewer opening at `15 fps` (`¼×`) with `60 fps` toggle: **2× Side-by-Side** tab + **Pose Segment Timeline** showing the loop restart marker, and **3× Foot-Origin Light Table** anchored at `(80, 204)` for onion-skin / diff alignment / visualizador interativo com fita de poses e Mesa de Luz 3× nos pés |
| `clips/postura-parada-<slug>.webp` | Lossless 24-bit animated clip (`15 fps`, 48 frames) covering the full cycle plus restart / clipe animado sem perdas cobrindo o ciclo completo e o reinício |
| `clips/summary.json` | Confirmed post-countdown `svc_clock_started` / `svc_anchor`, `kof_anchor`, `period`, `holds`, and `frame_count` per fighter / âncoras pós-contagem e durações confirmadas por lutador |

For in-game confirmation in `Jogar-Ensaio.cmd`:
- open `Jogar-Ensaio.cmd`, press **5** (credit) and **1** (start);
- pick the imported trio on Row 11 (and optionally on P2);
- watch each fighter settle from its entrance into Standing Idle with no input;
- perform unilateral and simultaneous normal team switches and confirm every incoming fighter lands facing the opponent and resumes its Standing Idle without stalling in a turn;
- press **Esc** to exit.

_PT-BR: A prova principal da etapa são os **clipes comparativos lado a lado SVC vs. KOF 2003** gerados em `private/work/special-ops-idle-stance/clips/` (`.webp` sem perdas + `.html` interativo com fita de segmentos e Mesa de Luz 3× em `(80, 204)`), apoiados pelas baterias nativas automatizadas. Para conferir jogando, abra `Jogar-Ensaio.cmd`, escolha o trio na Linha 11, observe a chegada à Postura Parada após a intro sem apertar botões e teste trocas normais unilaterais e simultâneas para confirmar o retorno imediato à Postura Parada voltado ao oponente._

## 6. Fighter Declaration Schema / Esquema da declaração do lutador

Add a `Standing Idle Stage` section to `docs/fighters/<slug>.md`. Use
[Guile](../fighters/guile.md), [Dhalsim](../fighters/dhalsim.md) and
[Chun-Li](../fighters/chunli.md) as current references.

| Required field | Meaning / Significado |
|---|---|
| Identity and scope | Slot ID, SVC table, stage spec/tickets, clean builder modules (ADR 0005) / ID, tabela, tickets e ferramentas limpas |
| Standing Idle cycle | SVC animation number (`0`), step count, exact ordered tick holds, total period, restart step (`END_RESTART`) / contagem de passos, durações ordenadas, período e reinício |
| Fighter-specific notes | Any repeated donor pose records, non-uniform hold rhythms, or telemetry caveats (e.g. Guile's `+$48` step counter note) / particularidades do lutador |
| Silence | Confirmation of 0 fighter-specific sound commands across all idle steps and carry-over sound-queue note / confirmação de silêncio no roteiro |
| Switch recovery & standing turn | Velocity braking (`CMD_VELOCITY_ZERO` on stationary actions + `$064`), measured return timing/turn ticks, one-shot turn (`END_HOLD`) and verified SVC standing-turn index (`$18` via `$028CB6`) / retorno pós-troca e virada `$18` |
| Telemetry & clip evidence | Native replay anchors (P1/P2), default palette word, floor height, switch proof result, private `.html`/`.webp` clip paths with SVC/KOF anchors, and candidate ROM SHA-256 / provas nativas e clipes privados |
| Owner approval & open notes | Owner approval date(s) and any remaining automated-check limits carried to later stages / datas de aprovação e notas abertas |
| Counts pointer | Closing ticket and central [stage-counts.md](stage-counts.md) ledger link / ponteiro das contagens |

Record addresses, indices, sizes, hashes and counts only — never paste game bytes,
disassembly listings or images.

_PT-BR: Acrescente a seção `Standing Idle Stage` à declaração de cada lutador em `docs/fighters/<slug>.md`, preenchendo os campos da tabela acima (identidade, ciclo de Postura Parada, particularidades, silêncio, retorno pós-troca e virada `$18`, evidências de telemetria/clipes, aprovação/notas abertas e ponteiro das contagens). Registre apenas endereços, índices, tamanhos, hashes e contagens — nunca bytes, disassembly ou imagens dos jogos._
