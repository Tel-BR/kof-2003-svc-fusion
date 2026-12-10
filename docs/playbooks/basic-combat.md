# Basic Combat Stage Playbook / Roteiro da etapa de Combate Básico

## 1. Stage Overview & Done Criteria / Visão geral e critérios de conclusão

Repeat the clean [ADR 0005](../adr/0005-curated-tier-and-template-free-architecture.md)
Basic Combat pattern. Starting from an approved [Standing Idle](idle-stance.md)
candidate with Route F audio and the [Basic Combat handoff](../specs/trio-runtime-bug-diagnosis/basic-combat-handoff.md),
the stage gives every imported fighter a complete basic fight on both sides: KO and
team flow, the round end with its win, time-over and draw poses, ground and air
movement with collision boxes, standing, crouching and aerial normals with adapted
damage, hit reactions, knockdowns, wake-up, Safe Fall and dizzy, and standing and
crouching guard with the guarding KO. Each state leaves the provisional guard layer
only when its measured data is installed with it. Round 1 is Guile `$30` (SVC Table 19),
Dhalsim `$31` (Table 20) and Chun-Li `$32` (Table 18). The
[spec](../specs/special-ops-basic-combat/spec.md) defines the stage and its owner
decisions; the [stage ticket](../wayfinder/special-ops-trio/tickets/17-basic-combat-stage.md#resolution--resolução)
set one stage with five ordered deliveries and one final approval.

The rule that runs through the whole stage: **KOF 2003 decides timing, rules and
team flow; SVC Chaos decides what is drawn, the boxes and the fighter's own sounds.**
Comparisons with SVC apply only to the Shared Repertoire.

| Behavior | Verified pattern |
|---|---|
| KO and team flow | Lethal hit → `$0DA` (KO fall) → `$0DC` (lie-down). `$0DC` raises the team-change request (`$027CE6`) and never commits `$000`; the incoming teammate enters the stock `$03F` (20 frames, `$384` ×17 then `$385` ×3), lands on the defeated fighter's X and obeys input on frame 21. The defeated body parks at `$04004C` 60 frames later. `$0DA`–`$0DD` draw the shared SVC KO sequence `$11B`, `$11F`, `$135`, `$139`, `$148`; `$384`/`$385` draw SVC `$05`/`$06`. The states leave the guard only through `state.bin` (handoff rules 1 and 4), with no KO exception in `stage_guard.py`. [Ticket 01](../specs/special-ops-basic-combat/issues/01-ko-fall-lie-down-and-next-teammate-entry.md#resolution--resolução) |
| KO sounds | Stock `DOWN` (teammate left) has no KO scream: it plays the heavy hit voice `$3103`. Only a round-ending final K.O. plays `$3106` (or `$310F` from `$0DD`). The 16 universal voice rows `$3100`–`$310F` are relocated to `$0BA300` (64 slots, cap `$018E96` raised from `$24` to `$3F`, the 37 stock entries kept). Each imported fighter fills rows 2–4 (hit voices), 6 and 15 (KO) with Route F words. [Tickets 01](../specs/special-ops-basic-combat/issues/01-ko-fall-lie-down-and-next-teammate-entry.md#resolution--resolução) and [07](../specs/special-ops-basic-combat/issues/07-standing-crouching-and-air-hit-reactions.md#resolution--resolução) |
| Last fighter, win, time over, draw | The last fighter's `$0DC` parks at `$040040` with no request and no `$03F`; the live flag clears; the winner enters `$0C3` the frame after it is back in `$000`. Stock `$0C3` (`$04072C`) picks a pose from the fighter's 4-byte win row (`$A5DB6` → `$052C00`) by RNG or by the button held (`$A5DA6`). The match stage writes `$D0 $D1 $FF $FF` for `win_poses` = 2; `$360`/`$361` ← SVC `$150`/`$151` and `$362`/`$363` ← `$152`/`$153`. Time-over loser and both draw fighters enter `$0C4` (`$0408A6`): `$368`/`$369` ← SVC `$158`/`$159`. Win sounds come through Route F by SVC row. [Ticket 02](../specs/special-ops-basic-combat/issues/02-last-fighter-ko-round-end-and-svc-win-pose.md#resolution--resolução) |
| Ground movement | Walk `$001`/`$002` at the donor speed read from SVC's walk table `$0A695E` (16.16) and converted to the 8.8 operand of `CMD_VELOCITY_SET`. Run `$023` at stock Ash's 6.2070 px/frame on the KOF hold-and-release handler. Backstep `$024` on Ash's 12-frame arc with the stock horizontal damping, keeping the donor's launch ratio. Pushboxes are the stock universal `$3FF` set read from the stock program at build time; hurtboxes map by SVC kind. [Ticket 03](../specs/special-ops-basic-combat/issues/03-ground-movement-with-pushboxes-and-hurtboxes.md#resolution--resolução) |
| Air movement | SVC jump animations (neutral `$03`–`$06`, forward `$07`–`$0A`, backward `$0B`–`$0E`) reproduce the donor trajectory with KOF step commands (vertical error ≤ 1/16 px). Preparation and landing keep stock KOF timing and effects. Hops launch at 3/4 of the jump's vertical speed with its gravity, unless a fighter declares a stock reference (Chun-Li reads King `$12`); hyper variants use 1.5× horizontal speed. Normal-hop poses are chosen per fighter and direction and recorded as `OWNER_APPROVED`. Refusing a pending aerial attack keeps all four airborne flags (`+$D7` bits 3–6). [Ticket 04](../specs/special-ops-basic-combat/issues/04-air-movement-with-collision-boxes.md#resolution--resolução) |
| Normals and damage | Ground normals `$040`–`$04B` (close, far and crouching A–D; KOF's native close/far dispatch) and aerial normals `$04C`–`$057` (72 actions per fighter) use `VERIFIED` SVC animations, SVC boxes and timing. SVC `$FB` velocity opcodes become KOF `$06` velocity steps followed by `$02` on the first still frame. Damage keeps the SVC fraction of a life bar (SVC life 224, KOF 112); every other attack property follows what most stock fighters do for the same normal. Aerial normals carry their jump variant's arc command on step 0; short-hop normals use hurt kind `$07` until recovery. Upside-down SVC poses are stored upright ([ADR 0009](../adr/0009-imported-frames-arrive-upright.md)). Attack voices and fighter effects come through Route F. [Tickets 05](../specs/special-ops-basic-combat/issues/05-standing-and-crouching-normals-with-adapted-damage.md#resolution--resolução) and [06](../specs/special-ops-basic-combat/issues/06-aerial-normals.md#resolution--resolução) |
| Hit reactions | Ground `$0E0`–`$0F5` and air `$122`–`$125` draw SVC animations chosen through `$0A1C8A`. Hitstun is KOF 2003's unanimous set: 11 frames light and air normal, 19 heavy, 23 super-heavy, 33 stagger. Reactions exit through `$04055E` with hitstop and lock flags cleared. Three hit voices per fighter (`$3102` light, `$3103` heavy, `$3104` hard) through Route F. [Ticket 07](../specs/special-ops-basic-combat/issues/07-standing-crouching-and-air-hit-reactions.md#resolution--resolução) |
| Knockdown, wake-up, Safe Fall, dizzy | 51 knockdown states (`$0F6`–`$11F`, `$120`–`$121`, `$126`–`$12C`) match SVC's reaction table `$0AF4C0` one to one; launch, bounce and ground timing follow stock KOF 2003. Knockdown and KO states share the stock compiled actions (`$197`, `$199`, `$1F9`–`$20F`, `$234`, `$235`–`$238`). Wake-up `$0D6`/`$0D7` ← SVC `$049`/`$048`; Safe Fall `$0D5` ← SVC `$045`; dizzy `$0D8` → `$0D9` with `$058` ← SVC `$047`. [Ticket 08](../specs/special-ops-basic-combat/issues/08-knockdown-wake-up-and-dizzy.md#resolution) |
| Guard and guarding KO | The six guard states `$029`–`$02E` keep the stock start, active and release handlers; their 12 actions draw the SVC poses in `SVC_ENGINE_GUARD_SITES` with KOF guard collision kinds and stock action totals. A blocked lethal hit leaves `+$D2` = `$1C`/`$1D`, goes to `$0DD` on H+1 (no `$0DA`, no `$0DC`), and the teammate enters at H+2. `$0DD`'s action `$234` keeps the stock timing and draws SVC `$111`. The stock block sound plays. [Tickets 09](../specs/special-ops-basic-combat/issues/09-measure-ko-while-guarding-in-kof-2003-and-svc.md#resolution) and [10](../specs/special-ops-basic-combat/issues/10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md#resolution--resolução) |
| Candidate and sound integrity | Each delivery builds one cumulative Route F candidate twice and compares all 20 ROM hashes. `271-v1c.v1`, `271-v2c.v2`, `271-m1c.m1` and the `$016CC2` table stay stock. Route F runtime tests compare against a separately built `--unvoiced` control on frame, port, register and value. |

### Corrected facts from tickets 01–10 / Fatos corrigidos nos tickets 01–10

1. **KO scream (01).** Stock `DOWN` plays `$3005`/`$3006` → `$3103`/`$3104`; only the round-ending final K.O. reaches `$0194E8`/`$019528` → `$3106`/`$310F`. The first candidate screamed on `DOWN` and the owner rejected it twice. The stock voice table `$018E6E` ended at ID `$24`, so imported IDs need the relocated table.
2. **KO slots (01).** The lethal path needs no `$0F0`/`$0FE` install: `FALLBACK_HANDLER` → `$04055E` keeps `+$158`/`+$159` and the member KO bit, so `$03CE68` commits `$0DA` on the next frame.
3. **Last-fighter fall (09).** Research 16's 98-frame fall on the last fighter is the final-KO slow motion, not a longer script.
4. **Win-pose choice (02).** The SVC picker `$01B012` chooses `$150` with B held, `$152` with C held and otherwise a frame-counter bit: the "timer phase" of tickets 01 and 09. Stock `$0C3` also plays `$362`/`$363`; 29 of the 37 stock fighters use exactly two random poses. The trio's win rows were `$FFFFFFFF`, an empty random pool that would divide by zero. The SVC rival pose `$15D` is an empty placeholder for all three.
5. **Walk speed (03).** The speed comes from SVC's table `$0A695E`; the legacy compiler's hand-typed `$0200`/`-$0180` were removed. Fighters never stand more than 256 px apart, so walk scenarios measure 24 frames of free walk.
6. **Boxes (03, 04).** SVC push contact is a fixed ~32 px, not the animation box: use the stock universal `$3FF` set. SVC slot 0 holds attack kinds and slots 1–3 hurt kinds, so hurtboxes map by kind (1 → 1, 2 → 2), never by slot. Box slots follow the active mask in SVC frame `flags[0]`.
7. **Sprite flips (04).** KOF draws H/V flips from frame-word bits 12/13, not 15/14 (`kof_frame_word`). Fighter-class sound words `$310D`/`$310E` resolve per fighter through `$18EAA`.
8. **Jump restart (04).** A refused pending aerial attack used to clear the hop, hyper hop and hyper jump flags (`+$D7` bits 4–6), letting up start a new jump in the air. Keep bits 3–6. The input script's single-frame shorthand holds an input six frames; taps need explicit one-frame ranges.
9. **Route F control clock (04).** A separately built `--unvoiced` control can drift tens of cycles inside a frame. Compare frame, port, register and value; demand exact clocks only for the same program with and without `route-f.bin`.
10. **Displacement and culling (05).** The compiler had dropped SVC `$FB` velocity opcodes (Guile's far D did not travel). Upside-down handstand poses made the engine cull Guile (`+$0C` bit 7); they are stored upright instead of hooking the engine.
11. **Aerial normals (06).** Stock `$025C7A` skips step-0 motion while airborne and runs it on instant-air entry, so each aerial normal action carries its jump variant's `CMD_JUMP_ARC`/`CMD_JUMP_ARC_X`. Short-hop aerial normals use hurt kind `$07` (measured on 36 stock fighters).
12. **Stun gauge (07).** About 7 rapid hits fill the stun gauge (`+$DC` bit `0x200000`). Until dizzy existed, the fighters stopped reacting; KO scripts pause after the 3rd, 6th and 8th swing.
13. **Shared actions (08).** Stock KOF shares compiled actions between knockdown and KO states. Installing hard knockdowns needs no new action IDs or engine redirection; `round_fighter.py` skips `$0DB`/`$0DC` in its generic loop so they keep their lie-down actions. `$12F`–`$131` have no SVC counterpart and stay outside `KNOCKDOWN_LAYOUT`.
14. **Guarding KO (09, 10).** A KO happens only below 0 HP. A blocked lethal hit takes `$0DD` on H+1, and `$0DD` is the guarding collapse, not a lie-down variant: the compiler's earlier SVC `$148` mapping for it was wrong and is now `$111`. SVC's 59-frame frozen guard before the collapse is not reproduced. The wire knockdown `$130` shares action `$234`.
15. **Throw KO (09).** A KO in a throw-victim state commits `$0DB` through the hold's script; it belongs to [ticket 13](../specs/special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md).

**Done** requires all of the following:
- every installed state uses `VERIFIED` or `OWNER_APPROVED` matrix rows with the SVC address that requests each animation, and leaves the guard layer in the same change that installs its measured data;
- `match.trio_fault_replay` (all scenarios, both sides, with the MUGEN run flags when the candidate carries them), `match.guard_replay` (imported cases and stock controls) and `match.last_fighter_replay` (42 cases) pass;
- Standing Idle (`idle_native_replay` 6/6, `idle_proof` 16/16), intro (`intro_proof --order-frame 4280`, PNGs inspected) and the Route F runtime tests (intro, KO, hits, knockdowns, normals) pass against a fresh `--unvoiced` control;
- two builds give 20 identical ROM hashes and the sound ROMs and `$016CC2` stay stock;
- each delivery's owner proof (§5) is approved;
- Fighter Declarations, this playbook, the stage skill, sourced [stage counts](stage-counts.md) and the trio map are updated.

Out of scope: throws and received grabs, specials and projectiles, supers and Leader
Super, rolls, Guard Cancel, Quick Shift and other KOF system mechanics, and victory
screens.

**Banned shortcuts:**
- legacy template-copy scripts (`relocate_action_tables.py`, `wire_slot_lookups.py`, `map_fighter_handlers.py`, `relocate_frames.py`, `build_candidate.py`) or another fighter's tables (ADR 0005);
- a KO, state or input exception inside `stage_guard.py` instead of installing the measured state;
- hand-typed speeds, arcs or physics; every motion value comes from SVC data or a named stock reference read from the supplied program;
- an invented pushbox set, or hurtboxes mapped by SVC slot instead of kind;
- writing life, the KO flag or any other RAM to produce a KO, win or time over on a candidate (stock-game measurement harnesses excepted); proofs use real hits;
- a KO scream on `DOWN`, a changed stock sound ROM or `$016CC2` table, or any Route B sound;
- hooking the engine's culling instead of storing upright frames;
- new action IDs or engine redirection for actions stock KOF shares between knockdown and KO;
- SVC timing where KOF 2003 governs (team flow, hitstun, landings, the guarding KO);
- single-frame input shorthand for taps in replay scripts;
- counting edits from commits;
- committing ROMs, traces, clips, frames or any derived game data outside ignored `private/`.

_PT-BR: Repetir o padrão limpo (ADR 0005) do Combate Básico. Partindo de um candidato aprovado de Postura Parada com Rota F e do handoff, a etapa dá a cada importado uma luta básica completa nos dois lados: KO e equipe, fim de round com poses de vitória, tempo e empate, movimentação no chão e no ar com caixas, normais em pé, agachados e aéreos com dano adaptado, reações, quedas, levantar, Safe Fall e tontura, e guarda em pé e agachada com o KO defendendo. Cada estado só sai da guarda provisória junto com os dados medidos. **O KOF 2003 decide tempos, regras e equipe; o SVC decide desenho, caixas e sons próprios.**_

- _**KO e equipe:** golpe fatal → `$0DA` → `$0DC`, que pede a troca e nunca grava `$000`; o parceiro entra pelo `$03F` original de 20 quadros e obedece no quadro 21. Queda e corpo deitado usam a sequência de KO do SVC; `$384`/`$385` usam `$05`/`$06`. Sem exceção de KO na guarda._
- _**Sons de KO:** o `DOWN` original toca a voz de golpe forte, não o grito; só o K.O. final toca `$3106`/`$310F`. A tabela universal `$3100`–`$310F` vai para `$0BA300` com teto `$3F`._
- _**Último lutador, vitória, tempo e empate:** o corpo para em `$040040` sem troca; o vencedor entra em `$0C3`. O `$0C3` original escolhe a pose pela linha de vitória (`$D0 $D1 $FF $FF` para duas poses); `$0C4` cobre derrota no tempo e empate com `$158`/`$159` do SVC._
- _**Chão e ar:** velocidade de andar lida da tabela `$0A695E`; corrida e recuo do Ash; caixas de empurrão universais `$3FF` do original e hurtboxes pela classe do SVC. Pulos do SVC com comandos do KOF, preparação e pouso do KOF, hop a 3/4 salvo referência declarada, poses dos hops por lutador como `OWNER_APPROVED` e os quatro bits de voo preservados._
- _**Normais e dano:** animações, caixas e tempos do SVC; opcodes `$FB` convertidos; dano pela fração da barra do SVC; arco do pulo no passo 0 dos aéreos; poses de cabeça para baixo gravadas de pé (ADR 0009)._
- _**Reações, quedas e guarda:** hitstun unânime do KOF; 51 estados de queda iguais à tabela `$0AF4C0` do SVC, com ações compartilhadas entre queda e KO; levantar, Safe Fall e tontura do SVC; guarda com handlers originais e poses do SVC; o KO defendendo vai a `$0DD` em H+1 com o colapso `$111` no tempo original._
- _**Fatos corrigidos:** grito de KO só no K.O. final; nenhum slot de reação para o caminho fatal; a queda de 98 quadros era câmera lenta do K.O. final; o seletor de vitória do SVC depende de botão ou de um bit de contador; as linhas de vitória vazias do trio fariam divisão por zero; velocidade de andar nunca digitada; caixas de empurrão fixas e hurtboxes pela classe; espelhamento nos bits 12/13; os quatro bits de voo; atalho de um quadro que segura seis; controle sem voz comparado por quadro; opcodes `$FB` e quadros de pé; arco no passo 0 dos aéreos; barra de tontura; ações compartilhadas entre queda e KO; `$0DD` é o colapso defendendo (`$111`, não `$148`); KO de arremesso vai ao ticket 13._
- _**Pronto** exige linhas `VERIFIED`/`OWNER_APPROVED`, as três baterias nativas verdes, as regressões de Postura Parada, intro e Rota F verdes, 20 hashes iguais com som original, as provas do dono aprovadas e a documentação e as contagens fechadas. Ficam fora arremessos, especiais, supers, sistemas do KOF e telas de vitória._
- _**Proibido:** scripts de molde; exceções na guarda; física digitada à mão; caixas inventadas ou por slot; escrever vida, KO ou RAM no candidato para produzir KO, vitória ou tempo; grito de KO no `DOWN`, som original alterado ou Rota B; gancho de culling; IDs de ação novos para ações compartilhadas; tempo do SVC onde o KOF manda; atalho de um quadro em toques; contar edições por commits; dados de jogo fora de `private/`._

## 2. Stage Tools / Ferramentas da etapa

Run from the repository root with Python 3, Pillow and pytest, the owner's private
dumps and a probe-enabled native player (`KOF2003_NATIVE_PROBE=ON`; the Route F
runtime tests also need `KOF2003_YM_TRACE`). Read tool internals only on failure or
extension.

| Tool | Role / Função |
|---|---|
| [kof_compiler.py](../../tools/kof2003/import_slot/kof_compiler.py) | Universal state matrix with `MappingStatus`, the SVC animation and guard sites, `KNOCKDOWN_LAYOUT`, `AERIAL_NORMAL_LAYOUT`, `SVC_WIN_POSES` / matriz universal e sítios verificados |
| [round_fighter.py](../../tools/kof2003/import_slot/round_fighter.py) and the [Guile](../../tools/kof2003/import_slot/guile_round.py), [Dhalsim](../../tools/kof2003/import_slot/dhalsim_round.py) and [Chun-Li](../../tools/kof2003/import_slot/chunli_round.py) declarations | Shared declaration compiler and per-fighter Python declarations (`win_poses`, hop poses, references) / compilador e declarações por lutador |
| [jump_motion.py](../../tools/kof2003/import_slot/jump_motion.py) | Jump, hop and hyper kinematics from SVC data and stock references / cinemática dos pulos |
| [normal_attacks.py](../../tools/kof2003/import_slot/normal_attacks.py) | Ground and aerial normals, velocity conversion and adapted damage rows / normais e dano adaptado |
| [hit_reactions.py](../../tools/kof2003/import_slot/hit_reactions.py) | Hit reactions, knockdowns, wake-up, Safe Fall and dizzy / reações e quedas |
| [stage_guard.py](../../tools/kof2003/import_slot/stage_guard.py) | Provisional guard for states not yet installed, preserving the airborne flags / guarda provisória |
| [match_install.py](../../tools/kof2003/import_slot/match_install.py) | Match installation, relocated universal voice table and win rows / instalação da luta |
| [prepare_trio_route_f.py](../../tools/kof2003/import_slot/prepare_trio_route_f.py) and [trio_route_f.json](../../tools/kof2003/import_slot/trio_route_f.json) | Cumulative candidate builder, `rom_hashes` and the Route F sample manifest (30 samples) / construtor do candidato e manifesto da Rota F |
| [trio_fault_replay.py](../../tools/kof2003/match/trio_fault_replay.py) | Native replay of movement, normals, reactions, knockdowns, KOs and switches on both sides (`build_team_wipe_input_script` for full wipes) / replay nativo principal |
| [guard_replay.py](../../tools/kof2003/match/guard_replay.py) | Guard, blockstun, eligibility and guarding KO replays (`--stock` controls with Kyo) / replay da guarda |
| [last_fighter_replay.py](../../tools/kof2003/match/last_fighter_replay.py) | Last-fighter KO, win poses, time over and draw (42 cases) / replay do último lutador |
| [manual_keys.py](../../tools/kof2003/import_slot/manual_keys.py) | Rehearsal keyboard lines for both players / teclas do Ensaio para os dois jogadores |

Build the cumulative candidate twice into fresh `private/` folders, plus the unvoiced
control, from the approved Selection:

```powershell
$dumps = 'private/work/decryption-mame/results'
python tools/kof2003/import_slot/prepare_trio_route_f.py --selection private/work/special-ops-trio/cand-selection/roms --stock "$dumps/kof2003-port" --svc-dir "$dumps/svc-port" --svc-program "$dumps/svc-program-mame/maincpu.bin" --output private/work/<stage-work>/cand-x
# repeat into cand-x-repeat, then add --unvoiced with --output private/work/<stage-work>/cand-x/control
```

Compare `prepare_trio_route_f.rom_hashes` of the two builds (20 files). The native
player is built per candidate under `private/`; the private
`private/work/basic-combat-win/build_cand.py` shows the full sequence used for the
final candidate. `--palettes` defaults to the Color Edit store, so saved C/D palettes
carry into every build.

Run the native batteries from `tools/kof2003` (outputs stay under `private/`):

```powershell
Set-Location tools/kof2003
$c = '../../private/work/<stage-work>/cand-x'
py -3 -m match.trio_fault_replay $c ../../private/work/<stage-work>/fault --guile-mugen-run --chunli-mugen-run
py -3 -m match.guard_replay $c ../../private/work/<stage-work>/guard
py -3 -m match.guard_replay $c ../../private/work/<stage-work>/guard-stock --stock
py -3 -m match.last_fighter_replay $c ../../private/work/<stage-work>/last
```

_PT-BR: Rode a partir da raiz (montagem) e de `tools/kof2003` (baterias nativas), com os dumps privados e o player nativo com sonda. Monte duas vezes em pastas novas de `private/` e o controle `--unvoiced`, compare os 20 hashes e use os flags da corrida do MUGEN quando o candidato a tiver. O `build_cand.py` privado do `cand-win` mostra a sequência completa, incluindo o player nativo._

## 3. Red/Green Test Battery / Bateria de testes red/green

The agreed seams are:
- the compiled matrix: verified SVC sites per state, mapping status, the shared knockdown/KO actions, win rows and the relocated voice table;
- motion compilation: walk operands, jump and hop arcs, `$FB` velocity conversion, upright frames;
- the native match path: one replay scenario per behavior, fighter and side, red on the previous candidate before installation;
- Route F runtime: each sound replayed one cue at a time against a silent twin and an `--unvoiced` control (exact YM2610 parity outside the voice window);
- deterministic candidate hashing.

Use `/tdd` for behavior changes. Documentation tickets need link, structure and roadmap checks only.

```powershell
$env:PYTHONPATH = 'tools/kof2003'
python -m pytest -q `
  tools/kof2003/import_slot/tests/test_kof_compiler.py `
  tools/kof2003/import_slot/tests/test_round_fighter.py `
  tools/kof2003/import_slot/tests/test_svc_posture_indices.py `
  tools/kof2003/import_slot/tests/test_jump_motion.py `
  tools/kof2003/import_slot/tests/test_normal_attacks.py `
  tools/kof2003/import_slot/tests/test_upright_frames.py `
  tools/kof2003/import_slot/tests/test_hit_reactions.py `
  tools/kof2003/import_slot/tests/test_knockdown_dizzy.py `
  tools/kof2003/import_slot/tests/test_hard_knockdown_red.py `
  tools/kof2003/import_slot/tests/test_stage_guard.py `
  tools/kof2003/import_slot/tests/test_match_install.py `
  tools/kof2003/import_slot/tests/test_prepare_trio_route_f.py `
  tools/kof2003/import_slot/tests/test_manual_keys.py `
  tools/kof2003/match/tests/test_trio_fault_replay.py `
  tools/kof2003/match/tests/test_last_fighter_replay.py
```

Runtime tests, with `KOF_ROUTE_F_TRIO_CANDIDATE` set to the candidate and
`KOF_ROUTE_F_TRIO_CONTROL` to its fresh `--unvoiced` control:
`test_route_f_trio_runtime.py` (intro, `DOWN` silence, final K.O.),
`test_route_f_hits_runtime.py` (hits, knockdowns, Safe Fall, dizzy) and
`test_route_f_normals_runtime.py` (every normal). Before sign-off also run
`match.idle_native_replay`, `match.idle_proof`, `match.intro_proof --order-frame 4280`,
`python -m pytest tools/roadmap` and the full suite.

**Known limits:**
- the replays drive 9 of the 26 installed hit-reaction states; back, super-heavy, stagger and crouch-by-air variants, and the face-down knockdown `$0D6`/`$05A`, are covered by compiler and SVC ROM tests only;
- pushback after a hit is checked as a floor (10/20/25 px) and hitstun on the compiled script;
- dizzy is proven by replay; the game CPU rarely lands it, so in-game checks need the player 2 keys;
- runtime idle silence (carried from Standing Idle) has no dedicated live sound-queue check;
- the repository suite fails the same 11 tests on ticket 02's branch as on its starting commit `5913789`; [ticket 13](../specs/special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md) tracks the seven residual failures ticket 10 found (Added Space hard link, Crop Adjuster, legacy intro audio).

_PT-BR: As costuras são a matriz compilada, a compilação do movimento, o fluxo nativo da luta (um cenário por comportamento, lutador e lado, vermelho antes da instalação), os testes da Rota F um som por vez contra gêmeo mudo e controle sem voz, e os hashes determinísticos. Use `/tdd` em mudanças de comportamento; tickets de documentação só precisam de links, estrutura e roadmap. Limites conhecidos: 9 dos 26 estados de reação rodam em replay; empurrão e hitstun conferidos como mínimo e no script; tontura só por replay; silêncio da Postura Parada sem checagem viva; as mesmas 11 falhas da suíte no ticket 02 e no commit de partida, com as sete do ticket 10 acompanhadas no ticket 13._

## 4. Step-by-Step Procedure / Procedimento passo a passo

1. Run `python tools/roadmap/build_roadmap.py --agora <ticket>`, claim the ticket
   (isolating in `private/worktrees/` if another agent is active), and read §1 of
   this playbook, the handoff and each target fighter's declaration.
2. Measure before installing. Use MAME 0.289 on the Windows host for stock KOF 2003
   and SVC (P1 and P2 sides), name the program address behind every number, and
   record version, method and results in the ticket. Label facts `VERIFIED RUNTIME`,
   `VERIFIED STATIC` or `HYPOTHESIS`. Where KOF 2003 governs, measure the stock
   fighters; where SVC governs, measure the donor.
3. Write the red scenario first: add the behavior to `trio_fault_replay`,
   `guard_replay` or `last_fighter_replay` for each fighter on both sides and show it
   failing on the previous candidate. Add compiler and unit tests at the matrix seam.
4. Install the state with its measured data in one change: promote the matrix rows to
   `VERIFIED`, take motion and boxes from SVC data or stock references, and let the
   state leave the guard. Never touch `stage_guard.py` to make a scenario pass.
5. Declare each fighter's own sounds in `trio_route_f.json` and the universal voice
   rows, one cue at a time, and prove them with the Route F runtime tests.
6. Build the candidate twice plus the `--unvoiced` control, compare the 20 hashes, and
   run the native batteries, the focused pytest battery (§3) and the regressions.
7. Make the owner proof (§5). Repoint `Jogar-Ensaio.cmd` only when `--agora` shows no
   other holder of `rehearsal`, check `-Smoke`, and tell the owner how to test.
8. After approval, record T/E/R/I in the ticket's Resolution, pass facts the next
   tickets need into their Comments, run `/code-review`, and commit only task-owned
   tracked files. At stage closure, update each Fighter Declaration (§6), this
   playbook, the stage skill, [stage-counts.md](stage-counts.md) and the trio map.

_PT-BR:_
1. _Rode `--agora`, faça o claim (em worktree própria se houver outro agente) e leia a §1, o handoff e as declarações._
2. _Meça antes de instalar: MAME 0.289 no Windows, nos dois lados, com o endereço por trás de cada número, registrando versão, método e resultados no ticket, com os rótulos `VERIFIED RUNTIME`, `VERIFIED STATIC` ou `HYPOTHESIS`._
3. _Escreva primeiro o cenário vermelho para cada lutador e lado e mostre a falha no candidato anterior; acrescente testes da matriz._
4. _Instale o estado junto com os dados medidos e deixe-o sair da guarda; nunca altere a guarda para um cenário passar._
5. _Declare os sons próprios na Rota F um por vez e prove com os testes de execução._
6. _Monte duas vezes e o controle sem voz, compare os hashes e rode as baterias e as regressões._
7. _Faça a prova do dono; reaponte o atalho só quando o `--agora` permitir, confira `-Smoke` e diga como testar._
8. _Após o aceite, registre T/E/R/I, passe os fatos aos tickets seguintes, rode `/code-review` e commite só os arquivos da tarefa. No fechamento, atualize declarações, roteiro, skill, contagens e mapa._

## 5. Owner Proof / Prova do dono

The stage used the proof level the [stage ticket](../wayfinder/special-ops-trio/tickets/17-basic-combat-stage.md#resolution--resolução)
chose for each delivery, backed by the native batteries.

| Delivery | Proof | Approval |
|---|---|---|
| KO and next teammate ([01](../specs/special-ops-basic-combat/issues/01-ko-fall-lie-down-and-next-teammate-entry.md#resolution--resolução)) | Rehearsal | `cand-ko`, 2026-12-03, after two audio rejections |
| Ground movement ([03](../specs/special-ops-basic-combat/issues/03-ground-movement-with-pushboxes-and-hurtboxes.md#resolution--resolução)) | Side-by-side clips with displacement and boxes | `cand-ground-final`, criterion ticked |
| Air movement ([04](../specs/special-ops-basic-combat/issues/04-air-movement-with-collision-boxes.md#resolution--resolução)) | Side-by-side clips, light tables, Rehearsal | hop poses and Chun-Li's hop height approved 2026-12-05; `cand-air-no-rejump` |
| Standing and crouching normals ([05](../specs/special-ops-basic-combat/issues/05-standing-and-crouching-normals-with-adapted-damage.md#resolution--resolução)) | Clips with overlays and damage table | closed by the owner, 2026-12-06 (`cand-normals`) |
| Aerial normals ([06](../specs/special-ops-basic-combat/issues/06-aerial-normals.md#resolution--resolução)) | Clips with overlays, extended damage table | `cand-aerial`, R = 0 |
| Hit reactions ([07](../specs/special-ops-basic-combat/issues/07-standing-crouching-and-air-hit-reactions.md#resolution--resolução)) | Clips and Rehearsal | `cand-hits`, 2026-12-06 |
| Knockdown, wake-up, Safe Fall, dizzy ([08](../specs/special-ops-basic-combat/issues/08-knockdown-wake-up-and-dizzy.md#resolution)) | Clips and Rehearsal | `cand-kd`, 2026-12-07 |
| Guard and guarding KO ([10](../specs/special-ops-basic-combat/issues/10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md#resolution--resolução)) | Rehearsal and guarding KO demonstration | `cand-guard`, 2026-12-09 |
| Last fighter, win, time over, draw ([02](../specs/special-ops-basic-combat/issues/02-last-fighter-ko-round-end-and-svc-win-pose.md#resolution--resolução)) | Rehearsal | `cand-win`, 2026-12-10; final stage approval |

Clips are lossless WebP with green hurtboxes, red attack boxes and yellow pushboxes,
SVC (MAME 0.289) beside the candidate, aligned by telemetry, with a JSON of the frames
beside each. The surviving clips are in `private/work/basic-combat-aerial/clipes/`,
`private/work/basic-combat-hits/clipes/` and `private/work/basic-combat-kd/clipes/`.
The ground and air movement clips cited by tickets 03 and 04 were no longer on disk
on 2026-12-10, and no normals clip from ticket 05 is there either; the private
`ground_clips.py`, `air_clips.py` and `normal_clips.py` beside each candidate
regenerate them.

For in-game confirmation, open `Jogar-Ensaio.cmd` (currently `cand-win`), pick the
trio on Row 11 and play. P1 uses Space/A/S/D and the numeric keypad; P2 uses the
arrows and Z, X, C, V. `-Demo Ultimo`, `-Demo VitoriaA`, `-Demo VitoriaB`,
`-Demo Tempo` and `-Demo Empate` replay the last-fighter, win, time-over and draw
inputs. Holding A or C after the final K.O. picks the first win pose and B or D the
second.

_PT-BR: Cada entrega usou o nível de prova escolhido no ticket da etapa, apoiado nas baterias nativas: Ensaio para KO, último lutador, vitória e guarda; clipes lado a lado com caixas para movimento, normais, reações e quedas. As aprovações estão na tabela acima; o aceite final da etapa foi o `cand-win` em 10/12/2026. Os clipes de movimento citados nos tickets 03 e 04 não estão mais no disco, nem há clipe de normais do ticket 05; os scripts privados os refazem. Para conferir jogando, abra `Jogar-Ensaio.cmd`, escolha o trio na Linha 11 e jogue; as demos `-Demo Ultimo`, `VitoriaA`, `VitoriaB`, `Tempo` e `Empate` repetem as entradas dos testes. Segurar A ou C após o K.O. final escolhe a primeira pose de vitória, e B ou D a segunda._

## 6. Fighter Declaration Schema / Esquema da declaração do lutador

Add a `Basic Combat Stage` section to `docs/fighters/<slug>.md`, and keep the
fighter's Python declaration (`<slug>_round.py`) as the machine-readable source. Use
[Guile](../fighters/guile.md), [Dhalsim](../fighters/dhalsim.md) and
[Chun-Li](../fighters/chunli.md) as references. Record only what differs between
fighters; shared mappings stay in §1.

| Required field | Meaning / Significado |
|---|---|
| Identity and scope | Slot ID, SVC table, spec and tickets, clean builder modules (ADR 0005) / ID, tabela, tickets e ferramentas |
| KO and team flow | Guarding-collapse pose count against action `$234`, KO voice (Route F sample, word, SVC word, pages, SHA-256) / poses do colapso e voz de KO |
| Win, time over and draw | `win_poses`, each win pose's SVC pair and length, `$368` length, win sounds by SVC row / poses e sons de vitória |
| Ground movement | Walk speed and its SVC table entry, walk animation lengths, run art and speed, backstep travel, hurtbox frame count, push contact and minimum gap / movimento no chão |
| Air movement | Hop pose choice and status, hop launch reference, airborne box comparisons, owner-approved evasion sources / pulos e hops |
| Normals | Measured displacement, upright poses, attack voices and own effects, damage-table pointer, known issues / normais |
| Reactions and knockdowns | Air reaction comparison, hit voices, wake-up, Safe Fall and dizzy lengths, Safe Fall voice or silence / reações e quedas |
| Guard | Guard sounds or their absence / guarda |
| Evidence, approval and open notes | Final candidate hashes, replays, private clip paths, approval pointer, open tickets / evidências e pendências |
| Counts pointer | Closing ticket and the [stage-counts.md](stage-counts.md) ledger / ponteiro das contagens |

Record addresses, indices, sizes, hashes and counts only — never paste game bytes,
disassembly listings or images.

_PT-BR: Acrescente a seção `Basic Combat Stage` à declaração de cada lutador e mantenha a declaração em Python como fonte para a máquina. Registre só o que difere entre lutadores, nos campos da tabela acima; os mapeamentos comuns ficam na §1. Apenas endereços, índices, tamanhos, hashes e contagens — nunca bytes, disassembly ou imagens dos jogos._
