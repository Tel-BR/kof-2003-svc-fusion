# Dhalsim — Fighter Declaration

## Current selection parameters (2026-11-24)

The live `selection_dhalsim.py` profile retains head `(29,14,22,14)`, portrait
x=48 and order x=80; team `special_ops` applies the approved frames and fill.
Use the [selection playbook](../playbooks/selection.md) for current themed
geometry and rebuilding, and the [stage ledger](../playbooks/stage-counts.md)
for T/E/R/I, shared work and retained coverage inferences. The table below
describes the original unthemed extraction geometry.

_PT-BR: O perfil mantém cabeça `(29,14,22,14)`, retrato x=48 e faixa x=80;
o tema `special_ops` aplica molduras e preenchimento aprovados. Consulte roteiro
para geometria temática/recompilação e registro central para contagens, trabalho
compartilhado e inferências. A tabela abaixo descreve a extração original sem tema._

Selection stage: [ticket 05](../specs/special-ops-selection/issues/05-dhalsim-selection-assets.md), [specification](../specs/special-ops-selection/spec.md). Slot `$31`, SVC fighter Table `20`; name `DHALSIM`. Extraction is clean, uses owner-supplied binaries, and imports no archived prototype module. Combat stages beyond the round intro are not implemented by this declaration; the intro animation is recorded in the Pre-fight & Intro Stage section below.

## Selection parameters

| Asset | Source and geometry | Destination palette |
|---|---|---|
| Center grid | Standing idle Animation `0`, Frame `0`, Record `0` (`$533444`), pose `$36E588`, `80×128` px. Head crop `(29,14,22,14)` relative to the idle canvas, enclosed by a one-pixel colour-15 border: `24×16` px, two Added Space tiles | Character Select `230` |
| Large portrait | Table 40 held illustration, L1 `$3ED75A` (`15×8` tiles), L2 `$3ED772` (`9×8`); window `x=48..159`, `y=0..127` in L1 coordinates. L2 origin `dx=+55`, so L2 begins at output `x=7` | Character Select `142/143` |
| Order strip | Same source layers, window `x=80..111`, `y=0..111`. L2 source begins at `x=25`, retaining the sub-tile offset | Order Select `118/119` |
| Picked team icon | Real SVC `$2AFCA0` tilemap: TL `$0C203`, TR `$0C20F`, BL `$0C204`, BR `$0C210`. `32×32` px, formatted in the stage's `3×2` team frame | Character Select `151` |
| Name | KOF 2003 selection Name Alphabet, `DHALSIM`, `112×16` px at `X=12,Y=145` for P1, native P2 presentation | `19` |

Grid source palette: SVC `$0B00`, file `$578538`. Illustration source palettes: `$23F0/$23F1`, files `$5AA338/$5AA358` (A/C). Real icon source palette: `$26C4`, file `$5AFDB8`. The tool preserves source indices and packs L2 pixels into whole-tile grids before installation. Grid placement is Row 11, column 1, cell 34, `BACK DIR` sub-ID 3/map `$13`.

No VROM pages or M1 descriptor rows are allocated. No Ash routines, templates, dialogue-face crops, cursor graphics, or individual fighter-name plate fragments are used.

## Evidence and correction

The original ticket incorrectly identified `$0C201/$0C202/$0C20D/$0C20E`, palette `$26C2`, as Dhalsim. Those tiles depict **Chun-Li**. The owner approved correcting proven source parameters on 2026-11-24. The correct Dhalsim icon is in tilemap columns 0–1, rows 5–6, with file offsets `$2AFCB4/$2AFCE8/$2AFCB8/$2AFCEC` in TL/TR/BL/BR order. The map is an array of four columns of thirteen four-byte entries, with no geometry header.

Verification used decrypted source ROMs, the existing MAME `svc` selection capture at frame 640 and its VRAM log, plus a newly decoded montage of every Capcom icon. The screenshot shows Dhalsim at screen `X=240,Y=88`; VRAM columns 194/195 use palette `$D4`, corresponding to ROM palette `$26C4`. The earlier research assigned identities by roster order instead of checking the rendered face. Future imports must match tilemap position, loaded palette and screenshot identity together.

During this implementation, the first interpretation of the montage incorrectly called the `$0C21D/$26C7` face Dhalsim; that face is **Sagat**, recognizable by his eyepatch. Before commit, the owner supplied `$0C203/$26C4`, which matches Dhalsim's red forehead markings and the Table 40 illustration. The profile and regression test use the owner-confirmed Dhalsim icon. A decoded montage establishes the available faces; its character labels still need independent verification.

Private evidence: `private/work/guile-adelheid-slot/05-guile-svc-inventory/runs/sel/f00640.png`, `sprites.tsv`, and `private/work/special-ops-selection/dhalsim/all-capcom-icons.png`. Fresh portrait, strip, grid and corrected-icon previews are in the latter directory. These extraction previews do **not** certify final KOF P1/P2, team-box or Order Select rendering; candidate screenshots remain required before visual acceptance.

Reproducible interface: `selection_dhalsim.build_assets(program, graphics)` and the shared installer with `--id 0x31`. All generated art and program images remain under ignored `private/`.

## Declaração em português

Etapa de seleção: [ticket 05](../specs/special-ops-selection/issues/05-dhalsim-selection-assets.md) e [spec](../specs/special-ops-selection/spec.md). Slot `$31`, Tabela `20` do SVC, nome `DHALSIM`. A extração é limpa, usa binários fornecidos pelo dono e não importa módulos dos protótipos arquivados. Esta declaração não implementa etapas de combate além da intro de round; a animação de intro está registrada na seção Pre-fight & Intro Stage abaixo.

Os parâmetros estão na tabela acima: miniatura de `24×16` px recortada da cabeça da pose parada, janela `(29,14,22,14)`, borda na cor 15 e paleta `230`; retrato de `112×128` px com paletas `142/143`; faixa da ordem de `32×112` px com `118/119`; ícone real de `32×32` px com `151`; e nome composto pelo Alfabeto de Nomes com paleta `19`. A Camada 2 da ilustração é compactada em pixels com deslocamento `dx=+55`, preservando os sete pixels restantes do alinhamento. A miniatura ocupa Linha 11, coluna 1, célula 34, mapa `$13` do `BACK DIR`.

Paletas do SVC: pose parada `$0B00` em `$578538`, ilustração A/C `$23F0/$23F1` em `$5AA338/$5AA358`, ícone real `$26C4` em `$5AFDB8`. Nenhuma página de VROM ou linha M1 é consumida. Não há rotinas do Ash, moldes, recortes de diálogo, gráficos de cursor ou fragmentos de placas de nomes.

O ticket original atribuiu ao Dhalsim os tiles `$0C201/$0C202/$0C20D/$0C20E`, paleta `$26C2`, que desenham **Chun-Li**. O dono autorizou corrigir os parâmetros comprovadamente errados em 24/11/2026. O ícone real do Dhalsim usa TL `$0C203`, TR `$0C20F`, BL `$0C204`, BR `$0C210`, nas colunas 0–1 e linhas 5–6 do mapa `$2AFCA0`. O mapa não tem cabeçalho de dimensões: são quatro colunas de treze entradas de quatro bytes.

A comprovação cruzou ROM, captura MAME no quadro 640 e log de VRAM, além de uma montagem nova de todos os ícones Capcom. O Dhalsim aparece em `X=240,Y=88`, com paleta RAM `$D4`, correspondente à paleta ROM `$26C4`. A pesquisa anterior inferiu identidade pela ordem dos personagens; o aprendizado é conferir posição no mapa, paleta carregada e rosto na captura em conjunto.

Nesta implementação, a primeira leitura da montagem chamou incorretamente de Dhalsim o rosto `$0C21D/$26C7`, que é **Sagat**, reconhecível pelo tapa-olho. Antes do commit, o dono informou `$0C203/$26C4`, que corresponde às marcas vermelhas na testa do Dhalsim e à ilustração da Tabela 40. O perfil e o teste de regressão usam o ícone confirmado pelo dono. A montagem decodificada comprova os rostos disponíveis; associar cada rosto ao nome ainda exige conferência independente.

As evidências ficam nos caminhos privados listados acima. As prévias extraídas conferem a arte doadora; a aceitação visual final ainda exige capturas do candidato KOF em P1/P2, nas caixas de time e na seleção de ordem. A interface reproduzível é `selection_dhalsim.build_assets(program, graphics)` e o instalador compartilhado com `--id 0x31`. Arte e imagens geradas permanecem em `private/`.

## Integrated candidate verification (2026-11-24)

The earlier extraction-only status above is superseded by the
[native integration record](../specs/special-ops-selection/verification.md).
The owner approved the source preview; native captures now cover P1/P2 names and
portraits, picked icons and Order Select. All three CLI IDs passed final idempotence.
The candidate uses the owner-approved raised grid and footer clock. Full per-box
screenshot-matrix automation remains in ticket 07.

_PT-BR: O status intermediário de extração acima foi substituído pelo registro de
integração nativa. O dono aprovou a prévia; há capturas P1/P2, ícones na escolha e
ordem. As três CLIs passaram na idempotência final. A grade elevada e o relógio no
rodapé seguem a decisão do dono. A matriz automatizada por posição de caixa fica
no ticket 07._

## Pre-fight & Intro Stage (2026-11-29)

Slot `$31` authentic round intro sequence and continuous Route F intro voice ([ticket 05](../specs/special-ops-pre-fight-intro/issues/05-dhalsim-intro-animation-and-voice.md), [ticket 10](../specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md), [ticket 13](../specs/special-ops-pre-fight-intro/issues/13-reintegrate-dhalsim-round-intro.md)).

- **Action:** `action D0 = $0370` mapped to State `$0C0` (`H_ROUND_ENTRY`).
- **Animation:** SVC Table 20 animation 348 (levitates down in lotus posture, touches ground, rises into fighting guard).
  - 28 display frames, 130 ticks total, ending with `END_HOLD` (`0x00`). The 30 SVC steps are 28 display frames + a leading sound opcode (`0x0A18`) + `OP_HOLD` (`0xFE`).
  - Frames and step script compiled into the slot's own frame bank (`$300000`) and step table (`$306000`), with tiles in Added Space (`$85149`–`$873B6` in the Graphics Set).
- **Rival Scanner Tables:** `$052C00` (P1) and `$052D00` (P2) relocated to 64 rows; slot `$31` is filled with `0xFFFFFFFF` terminators, ensuring universal dispatch to generic `action $0370` across all opponent pairings.
- **Intro voice (+8):** SVC V1 offset `$110700`, 18,176 bytes (71 pages), SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`, M1 descriptor `$5C6A`, sound word `$0A18`. Route F word `$E002` plays the full sample once on display step 1. The previous Route B split and step-6 continuation are retired.

| Resource / Recurso | Source / Origem | Placement / Destino |
|---|---|---|
| Graphics / Gráficos | 487 pose records, 8,814 tiles in SVC C5/C6 | Frame directory at `$300000`, tiles `$85149`–`$873B6` in C9/C10 |
| Script and palettes / Script e paletas | Table 20 animations and colours | Fixed storage `$59000`–`$5BC0A`, steps at `$306000`, palette indices `$7240`– |
| Rival scans / Tabelas de rivais | Both native tables, 37 original rows each | Relocated `$052C00` and `$052D00`, slot `$31` selects generic intro `$0370` |
| Voice / Voz | SVC +8, M1 `$5C6A`, sound `$0A18` | One 71-page sample in the candidate's `route-f.bin` |
| Trigger / Disparo | Leading SVC sound retained at the approved display step | Route F word `$E002` at display step 1 |

For rebuild and proof, use the [Pre-fight & Intro playbook](../playbooks/pre-fight-intro.md#2-stage-tools--ferramentas-da-etapa) and the [Route F migration ticket](../specs/native-audio-route-f/issues/03-migrate-trio-intros-and-restore-stock-audio.md).

_PT-BR: Sequência autêntica de entrada de round do slot `$31` e voz contínua de intro na Rota F ([ticket 05](../specs/special-ops-pre-fight-intro/issues/05-dhalsim-intro-animation-and-voice.md), [ticket 10](../specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md), [ticket 13](../specs/special-ops-pre-fight-intro/issues/13-reintegrate-dhalsim-round-intro.md))._

- _**Ação:** `action D0 = $0370` mapeada para o Estado `$0C0` (`H_ROUND_ENTRY`)._
- _**Animação:** SVC Tabela 20 animação 348 (levita em postura de lótus, toca o chão, ergue-se na guarda): 28 quadros exibidos, 130 ticks no total, finalizando com `END_HOLD` (`0x00`)._
- _**Tabelas de Varredura de Rivais:** `$052C00` (P1) e `$052D00` (P2) realocadas para 64 linhas; o slot `$31` usa terminadores `0xFFFFFFFF`, garantindo despacho universal para `action $0370`._
- _**Voz de intro (+8):** SVC V1 no offset `$110700`, 18.176 bytes (71 páginas), SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`, descritor M1 `$5C6A`, som `$0A18`. A palavra `$E002` da Rota F toca a amostra inteira uma vez no passo de exibição 1. A antiga divisão da Rota B e a continuação no passo 6 foram aposentadas._
- _**Reconstrução e prova:** siga o roteiro de Pré-luta e Intro e o ticket de migração para a Rota F indicados acima._

The owner approved this Route F intro in `cand-route-f` on 2026-12-01. / _O dono aprovou esta intro pela Rota F no `cand-route-f` em 01/12/2026._ [Ear test / Teste de ouvido](../specs/native-audio-route-f/issues/04-approve-trio-route-f-intros-by-ear.md#resolution--resolução)

## Standing Idle Stage (2026-12-02)

Slot `$31`, SVC Table 20 ([spec](../specs/special-ops-idle-stance/spec.md), [tickets 01–04](../specs/special-ops-idle-stance/issues/04-declarations-playbook-skill-and-counts.md)), compiled template-free via `dhalsim_round.py`, `round_fighter.py` and `prepare_trio_route_f.py` (ADR 0005).

- **Standing Idle (`$000`):** SVC Animation `0`, **14 steps = 35 ticks** with non-uniform holds `[4, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2, 2]` (`4`, then `5 × 3`, then `8 × 2`), restarting on step 13 (`END_RESTART`).
- **Silence:** 0 fighter-specific sound commands across all 14 steps (verified in the compiled script; runtime sound-queue silence during idle is carried as a Basic Combat check).
- **Switch recovery & standing turn (`$036`):** Uses the shared stationary `CMD_VELOCITY_ZERO` (`$02`) brake and one-shot `END_HOLD` turn pattern ([playbook §1](../playbooks/idle-stance.md#1-stage-overview--done-criteria--visão-geral-e-critérios-de-conclusão)), eliminating the earlier 546-tick standing-turn stall on P2 after the second simultaneous switch so incoming Dhalsim settles into Standing Idle in 21 ticks with 0 turn ticks ([issue 01](../specs/special-ops-idle-stance/issues/01-return-to-standing-idle-after-switches.md#resolution--resolução)). Standing turn `$036` was corrected from SVC `$1A` (standing guard start) to SVC `$18` (`$028CB6`) in [trio diagnosis ticket 02](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolution).
- **Evidence & owner approval:**
  - `match.idle_native_replay`: 2 full 35-tick cycles + restart verified on both P1 and P2 (`round-intro-31.txt`) from combat-release anchor tick `4705`, palette word `0072` (default colour), floor height `0`, across `cand-intro`, `cand-idle-integrated` (`271-pd.bin` SHA-256 `def92aab0fd8463f8e663dee55fd98992fe92eb7d36258bcea90136c8551f82a`, `route-f.bin` SHA-256 `9076871beac3547a4274ead1db884e119908ec5eddd86dc765ab37f8d3f5ef6d`), and `cand-crouch-fix`.
  - `match.idle_proof`: 16/16 switch segments passed (21-tick return, 0 turn ticks, facing opponent).
  - Side-by-side SVC comparison clip: `private/work/special-ops-idle-stance/clips/postura-parada-dhalsim.html` / `.webp` — SVC `q.2824` (clock started `2802`) ↔ KOF `q.4705` (35 ticks, 14 steps, 48 frames, 3× Foot-Origin Light Table at `(80, 204)`).
  - Owner approved the clips and `cand-idle-integrated` on 2026-12-02 ([issue 03](../specs/special-ops-idle-stance/issues/03-comparison-clips-candidate-and-rehearsal.md#resolution--resolução)), and confirmed the trio's neutral crouch on `cand-crouch-fix` (which also carries the statically verified `$18` standing turn) on 2026-12-02.
- **Playbook, skill & counts:** [Standing Idle playbook](../playbooks/idle-stance.md), [stage skill](../../.agents/skills/import-stage-idle-stance/SKILL.md), [Stage 3 closing ledger](../playbooks/stage-counts.md#standing-idle-closing-ledger-2026-12-02--registro-de-fechamento-da-postura-parada).

_PT-BR: Etapa de Postura Parada (02/12/2026) — Slot `$31`, Tabela 20 do SVC, compilação limpa ADR 0005:_
- _**Postura Parada (`$000`):** Animação `0` do SVC, **14 passos = 35 ticks** com durações não uniformes `[4, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2, 2]` (`4`, depois `5 × 3` e `8 × 2`), reiniciando no passo 13 (`END_RESTART`)._
- _**Silêncio:** 0 comandos de som próprios nos 14 passos do roteiro compilado (a checagem da fila de som em execução segue como nota para o Combate Básico)._
- _**Retorno após troca e virada em pé (`$036`):** usa o padrão compartilhado de frenagem (`CMD_VELOCITY_ZERO`) e virada única (`END_HOLD`) do roteiro §1, eliminando o travamento anterior de 546 ticks no J2 após a segunda troca simultânea e estabilizando a Postura Parada em 21 ticks e 0 ticks de virada. A virada em pé `$036` foi corrigida de `$1A` (defesa em pé) para `$18` (`$028CB6`) no [ticket 02 do diagnóstico](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolução-em-português)._
- _**Evidências e aprovação:** `idle_native_replay` verde em P1 e P2 (`round-intro-31.txt`) a partir da âncora `4705` (paleta `0072`, altura `0`; `cand-idle-integrated` com hashes SHA-256 acima), `idle_proof` 16/16 verde e clipe lado a lado `postura-parada-dhalsim.html` / `.webp` (SVC `q.2824` ↔ KOF `q.4705`, 48 quadros, Mesa de Luz 3× em `(80, 204)`). Clipes e `cand-idle-integrated` aprovados pelo dono em 02/12/2026; agachar neutro confirmado em `cand-crouch-fix` (que também traz a virada `$18` verificada estaticamente) em 02/12/2026._

## Basic Combat Stage (2026-12-10)

Slot `$31`, SVC Table 20 ([spec](../specs/special-ops-basic-combat/spec.md), tickets [01](../specs/special-ops-basic-combat/issues/01-ko-fall-lie-down-and-next-teammate-entry.md)–[10](../specs/special-ops-basic-combat/issues/10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md), with ticket [02](../specs/special-ops-basic-combat/issues/02-last-fighter-ko-round-end-and-svc-win-pose.md) closed last), compiled template-free through `dhalsim_round.py`, `round_fighter.py`, `kof_compiler.py`, `normal_attacks.py`, `hit_reactions.py`, `jump_motion.py` and `prepare_trio_route_f.py` (ADR 0005). The state mappings shared by the trio, the procedure and the banned shortcuts are in the [Basic Combat playbook](../playbooks/basic-combat.md). This section records what is Dhalsim's own. Frame counts are 60 fps frames.

- **KO and team flow (tickets 01, 09, 10):** `$0DA`–`$0DD` play the trio's shared SVC KO sequence (`$11B`, `$11F`, `$135`, `$139`, `$148`). Dhalsim's SVC guarding KO collapse `$111` has 9 poses against the 10 steps of stock action `$234`, so `$0DD` holds the ninth pose through the final stock step. The incoming `$03F` keeps the stock 20-frame arc, with `$384`/`$385` drawn from SVC `$05`/`$06`. KO voice: Route F sample 5 (`$E005`; SVC word `$1748`, descriptor `$5C5E`, 63 pages, 16,128 bytes, SHA-256 `9bb4dcd23f2b9ed9ae9fb0d45d4a9d9296254683056ef81c64e78c3f379efede`), played through `$3106`/`$310F` only on a round-ending final K.O.
- **Win, time over and draw (ticket 02):** `win_poses` = 2. `$0C3` plays `$360`/`$361` from SVC `$150`/`$151` (130 frames) or `$362`/`$363` from `$152`/`$153` (127 frames). `$0C4` plays `$368`/`$369` from SVC `$158`/`$159` (`$368` lasts 5 frames). Win voice: Route F sample 27 (SVC row `$A19`), played by both win poses.
- **Ground movement (ticket 03):** walk `$001`/`$002` at 2.0000 px/frame (SVC walk table `$0A695E` entry `$20000`). SVC walk animations: `$01` 12 poses over 36 frames, `$02` 14 poses over 42 frames. Run `$023` at Ash's 6.2070 px/frame with the SVC dash phases `$2D`–`$2F`; Dhalsim keeps this loop because no MUGEN run was found for him ([MUGEN run spec](../specs/mugen-run-cycle/spec.md)). Backstep `$024` on Ash's 12-frame arc: first moving frame 9.375 px, 80.8572 px in total. Hurtboxes matched SVC on 90 comparable frames. Push contact with both fighters walking settles at 31.80 px, minimum active gap 25.93 px. No movement sound of his own.
- **Air movement (ticket 04):** SVC jumps neutral `$03`–`$06`, forward `$07`–`$0A`, backward `$0B`–`$0E`, with his own somersault poses. Unlike Guile and Chun-Li, his directional normal hops keep the directional SVC pose sequences (`OWNER_APPROVED`, 2026-12-05). The hop launches at 3/4 of the jump's vertical speed with the jump's gravity. Hurt and push boxes matched SVC on 165/165 airborne frames. The owner approved the evasion previews built from the forward rotation `$08`–`$09` and the backward rotation `$0C`–`$0D` for the KOF systems stage ([ADR 0002](../adr/0002-evasive-rolls-from-recovery-animation.md)); timing and travel will come from KOF 2003. The preview HTML is no longer on disk (checked 2026-12-10); `private/work/basic-combat-air/make_dhalsim_evade_preview.py` regenerates it.
- **Normals (tickets 05, 06):** ground normals `$040`–`$04B` and aerial normals `$04C`–`$057` (72 actions) use the shared SVC mapping. Attack voices: Route F samples 9 (light) and 10 (heavy). The stretch effect, Route F sample 13 (SVC cue `$A4C`, category `sfx`), plays on every aerial normal. Damage keeps the SVC fraction of a life bar (private table `private/work/basic-combat-aerial/damage-table-extended.md`).
- **Hit reactions (ticket 07):** ground `$0E0`–`$0F5` and air `$122`–`$125` from SVC through `$0A1C8A`, with KOF 2003's hitstun. The air reaction lasts 46 frames in SVC against 41+1 frames in the candidate. Hit voices: Route F samples 17 (light, `$3102`), 18 (heavy, `$3103`) and 19 (hard, `$3104`).
- **Knockdown, wake-up, Safe Fall and dizzy (ticket 08):** the 51 shared knockdown states. Wake-up `$0D6`/`$05A` from SVC `$049` (18 frames) and `$0D7`/`$059` from SVC `$048` (16 frames). Safe Fall `$0D5`/`$056` from SVC `$045` (28 frames, the Yoga fade), with Route F sample 23 (`$E017`). Dizzy `$058` from SVC `$047` (55 frames) with the stock `$C08B` sound. SVC air flip `$134` (9 steps, 22 frames) is recorded for the KOF systems stage.
- **Guard (ticket 10):** the six stock guard states with the 12 actions drawn from `SVC_ENGINE_GUARD_SITES`. His SVC guard animations carry no sound, so the stock block sound plays.
- **Evidence:** final candidate `private/work/basic-combat-win/cand-win` (`271-pd.bin` SHA-256 `4dc3e8e830f6f31b2651a6d89b883c4e83393a45da347ccca19e9ca65de43a3a`, `route-f.bin` `297a30b7fa7e1552546af551378860974d2f7c06e7b752e80cf763c227ab5740`; 20 identical hashes in two builds). Native replays: `match.trio_fault_replay`, `match.guard_replay`, `match.last_fighter_replay`. Private clips: `private/work/basic-combat-aerial/clipes/dhalsim-aereos.webp`, `private/work/basic-combat-hits/clipes/dhalsim-reacoes.webp`, `private/work/basic-combat-kd/clipes/dhalsim-quedas.webp`. The ground and air movement clips that tickets 03 and 04 cite are no longer on disk (checked 2026-12-10); `ground_clips.py` and `air_clips.py` beside each candidate regenerate them.
- **Owner approval and open notes:** each delivery's approval is listed in the [playbook §5](../playbooks/basic-combat.md#5-owner-proof--prova-do-dono). Open after the stage: received grabs, the Guard Crush victim reaction and the switch-animation bug ([ticket 13](../specs/special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md)); aerial command attacks ([ticket 12](../specs/special-ops-basic-combat/issues/12-aerial-commands-and-throws.md)); the teleport belongs to the specials stage.
- **Counts:** [ticket 11](../specs/special-ops-basic-combat/issues/11-fighter-declarations-stage-playbook-skill-and-counts.md) and the [Basic Combat closing ledger](../playbooks/stage-counts.md#basic-combat-closing-ledger-2026-12-10--registro-de-fechamento-do-combate-básico).

_PT-BR: Etapa de Combate Básico (10/12/2026) — slot `$31`, Tabela 20 do SVC, compilação sem molde (ADR 0005). Os mapeamentos comuns ao trio, o procedimento e os atalhos proibidos estão no roteiro; aqui fica o que é próprio do Dhalsim._
- _**KO e equipe:** a sequência de KO comum do SVC em `$0DA`–`$0DD`; o colapso `$111` do KO defendendo tem 9 poses para os 10 passos da ação `$234`, então a nona pose fica até o último passo original. O `$03F` mantém o arco original. Voz de KO: amostra 5 da Rota F (`$E005`, palavra `$1748`, 63 páginas), só no K.O. final._
- _**Vitória, tempo e empate:** `win_poses` = 2; `$0C3` com `$150`/`$151` (130 quadros) ou `$152`/`$153` (127 quadros); `$0C4` com `$158`/`$159` (`$368` dura 5 quadros). As duas poses tocam a amostra 27 (`$A19`)._
- _**Chão:** anda a 2,0000 px/quadro (`$20000`); corre a 6,2070 px/quadro com o laço do avanço do SVC `$2D`–`$2F` (não há corrida do MUGEN para ele); recua 80,8572 px. Hurtboxes iguais ao SVC em 90 quadros; contato com os dois andando em 31,80 px. Sem som próprio de movimento._
- _**Ar:** os hops direcionais comuns mantêm as poses direcionais do SVC (`OWNER_APPROVED`); caixas iguais ao SVC em 165/165 quadros no ar. O dono aprovou as prévias de esquiva com os giros `$08`–`$09` e `$0C`–`$0D` para a etapa de sistemas do KOF (ADR 0002). O HTML da prévia não está mais no disco; `make_dhalsim_evade_preview.py` o refaz._
- _**Normais:** vozes de ataque nas amostras 9 e 10; o efeito de esticar (amostra 13, deixa `$A4C` do SVC) toca em todos os normais aéreos._
- _**Reações, quedas e guarda:** vozes 17, 18 e 19; reação aérea de 46 quadros no SVC contra 41+1 no candidato. Levantar `$049` (18 quadros) e `$048` (16 quadros); Safe Fall `$045` (28 quadros, o sumiço do Yoga) com a amostra 23 (`$E017`); tontura `$047` (55 quadros). Guarda com as 12 ações de `SVC_ENGINE_GUARD_SITES` e o som original de bloqueio._
- _**Evidências e pendências:** candidato final `cand-win`, replays nativos e clipes privados de aéreos, reações e quedas. Os clipes de movimento citados nos tickets 03 e 04 não estão mais no disco; os scripts os refazem. Pendências nos tickets 12 e 13; o teleporte fica para a etapa de especiais. Contagens no ticket 11 e no livro-caixa._
