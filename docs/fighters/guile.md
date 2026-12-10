# Guile — Fighter Declaration

## Current selection parameters (2026-11-24)

Owner crop tuning after the extraction record below is authoritative in
`selection_guile.py`: head `(16,19,22,14)`, portrait x=63, order x=80;
team `special_ops`. The [selection playbook](../playbooks/selection.md) defines
the current themed geometry and rebuild procedure. The original crop/palette
budget below describes the unthemed extraction, not the final styled candidate.
See the [stage ledger](../playbooks/stage-counts.md) for T/E/R/I and shared counts.

_PT-BR: Os ajustes posteriores do dono estão no perfil: cabeça `(16,19,22,14)`,
retrato x=63, faixa x=80 e tema `special_ops`. O roteiro define geometria temática
e recompilação. Recortes e orçamento da extração abaixo são históricos, sem tema.
As contagens T/E/R/I e a atribuição compartilhada estão no registro central._

## Selection stage

Slot `$30` identifies Guile. This declaration covers selection only; it does not
install combat states or inherit an original fighter. The clean source profile is
`tools/kof2003/import_slot/selection_guile.py`; the shared decoder is
`selection_source.py`. ADR 0005 and the prototype archival ban apply.

| Asset | Authentic donor and crop | Destination |
|---|---|---|
| Grid thumbnail | SVC Table 19, standing animation 0, first displayed frame; canvas `80×112`, head window `(22,20,22,14)` | `24×16`, 1 px colour-15 border, selection palette `229`, Row 11 col 0 |
| Portrait L1 | SVC Table 40, `$3ED69C`, `13×8`; crop x `48..159`, y `0..127` | `7×8`, selection palette `140` |
| Portrait L2 | SVC Table 40, `$3ED738`, `9×6`; source origin x `+50`, y `0`; shared crop x `48..159` | `7×8`, selection palette `141`, exact 2 px leading gap |
| Order L1/L2 | Same illustrations; shared crop x `64..95`, y `0..111`, retaining L2 origin x `+50` | `2×7` per layer, order palettes `116`/`117` |
| Picked icon | SVC tilemap `$2AFCA0`, TL `$0C219`, TR `$0C225`, BL `$0C21A`, BR `$0C226` | `32×32`, selection palette `150`; first column empty in `3×2` team box |
| Name | KOF 2003 declared Name Alphabet, text `GUILE` | `7×1`, palette `19`, P1 x `12`, y `145`; native P2 mirroring |

Portrait/order tiles come from SVC Graphics Pair 3; the icon comes from Pair 0.

Palette provenance: grid `$0A80` at donor file `$577538`; portrait/order A/C
`$23EC`/`$23ED` at `$5AA2B8`/`$5AA2D8`; icon `$26C3` at `$5AFD98`.
Selection palette-table base is `$060DEA`; order table base is `$060FEA`.
Palette values and all extracted art remain exclusively under `private/`.

L2 is packed from its complete source canvas using the true pixel origin before
cropping. Whole-column approximations would discard the 2 px alignment; order
packing similarly retains its partial source columns. A missing part outside the
96 px L2 height stays transparent.

Budget before any deduplication: 153 Added Space tiles including the 7 name tiles,
4 distinct 32-byte donor palettes (order reuses portrait palette values), zero VROM
pages and zero M1 descriptor rows. ROM record allocation is owned by the shared
installer, rather than ID-offset arithmetic in Group `$2C`.

## Validation record

The first test run failed because the new module did not exist. The subsequent
five real-ROM extraction/integration tests pass for shape, donor palette provenance, nonempty art,
exact sub-tile alignment, native direct-index step/frame references, installed
palette/format and repeated byte-identical artwork/ROM generation. The CLI
`--id 0x30` was executed against the real donor files and repeated against its
output program and Added Space; both binary files remained identical.
The unit tests are in `tools/kof2003/import_slot/tests/test_selection_guile.py`.
Private source-art previews are in
`private/work/special-ops-selection/guile/`; these are extraction diagnostics,
not proof that selection renders correctly inside the game.

The MAME/native-player P1/P2 hover, all three picked boxes and Order Select
screenshots remain the visual acceptance gate of ticket 07. Do not mark that gate
complete from source-art previews or unit tests alone.

## Declaração do lutador — etapa de seleção

O slot `$30` identifica Guile. Esta declaração cobre somente a seleção, sem
instalar estados de luta nem herdar outro personagem. O perfil limpo fica em
`selection_guile.py`, e a decodificação compartilhada em `selection_source.py`.
Valem a ADR 0005 e a proibição dos métodos do protótipo arquivado.

A miniatura usa o primeiro quadro parado da Tabela 19 do SVC, janela de cabeça
`(22,20,22,14)` no canvas `80×112`, borda de 1 px na cor 15 e paleta `229`.
O retrato vem das duas camadas da Tabela 40 em `$3ED69C` e `$3ED738`, com recorte
comum x `48..159` e origem real da segunda camada em `+50` px, preservando o
intervalo inicial de 2 px. A faixa usa x `64..95` e altura de 112 px, mantendo
os fragmentos de colunas das duas camadas. Paletas: `140`/`141` para o retrato e
`116`/`117` para a faixa. O ícone verdadeiro mede `32×32`, usa paleta `150` e os
quatro tiles da tabela acima em ordem de leitura. O nome `GUILE` vem do Alfabeto
de Nomes declarado, mede `112×16` e usa paleta `19` em x `12`, y `145`.

Sem deduplicação, são 153 tiles incluindo o nome, 4 paletas distintas de 32 bytes,
zero páginas de VROM e zero linhas M1. Todos os dados derivados permanecem em
`private/`. Os testes passaram contra as ROMs reais e verificam extração,
alinhamento e determinismo. As prévias privadas são diagnósticos da extração;
a aceitação visual ainda exige as capturas do jogo de P1/P2, caixas 1/2/3 e
seleção de ordem do ticket 07.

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

## Pre-fight & Intro Stage (2026-11-25)

Slot `$30` authentic round intro sequence:
- **Action:** `action D0 = $0370` mapped to State `$0C0` (`H_ROUND_ENTRY`).
- **Animation:** SVC animation 348 (adjusts sunglasses, draws comb, combs hair, pockets comb).
  - 26 display frames, 84 ticks total, ending with `END_HOLD` (`0x00`).
  - Frames and step script compiled into Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 table expansions).
- **Rival Scanner Tables:** `$052C00` (P1) and `$052D00` (P2) set to terminators at index `$30`, ensuring universal dispatch to generic `action $0370` across all opponent pairings.
- **Intro voice (+10):** SVC V1 offset `$52C900`, 7,424 bytes (29 pages), sound word `$09CA`, M1 descriptor `$5BCE`, SHA-256 `0f4ac786ea212f9d737aebb91c49e34ab798192634ab8249bd15dcb9f09c8b8f`. Route F word `$E001` fires once after display step 0, at the start of step 1. The candidate's `route-f.bin` holds the verified sample. The trio's Route B installation is retired.
- **Rebuild and proof:** Use the [Pre-fight & Intro playbook](../playbooks/pre-fight-intro.md#2-stage-tools--ferramentas-da-etapa) and the [Route F migration ticket](../specs/native-audio-route-f/issues/03-migrate-trio-intros-and-restore-stock-audio.md).

_PT-BR: Sequência autêntica de entrada de round do slot `$30`:_
- _**Ação:** `action D0 = $0370` mapeada para o Estado `$0C0` (`H_ROUND_ENTRY`)._
- _**Animação:** SVC animação 348 (ajeita óculos escuros, saca pente, penteia o cabelo, guarda pente)._
  - _26 quadros exibidos, 84 ticks no total, finalizando com `END_HOLD` (`0x00`)._
  - _Quadros e script de passos compilados no Espaço Acrescentado (`$80000+` no Conjunto Gráfico, expansões dos Bancos 1 e 2)._
- _**Tabelas de Varredura de Rivais:** `$052C00` (P1) e `$052D00` (P2) configuradas com terminadores no índice `$30`, garantindo despacho universal para `action $0370` contra qualquer oponente._
- _**Voz de intro (+10):** SVC V1 no offset `$52C900`, 7.424 bytes (29 páginas), som `$09CA`, descritor M1 `$5BCE`, SHA-256 `0f4ac786ea212f9d737aebb91c49e34ab798192634ab8249bd15dcb9f09c8b8f`. A palavra `$E001` da Rota F dispara uma vez após o passo de exibição 0, no início do passo 1. O `route-f.bin` do candidato leva a amostra verificada. A instalação pela Rota B foi aposentada no trio._
- _**Reconstrução e prova:** siga o roteiro de Pré-luta e Intro e o ticket de migração para a Rota F indicados acima._

The owner approved this Route F intro in `cand-route-f` on 2026-12-01. / _O dono aprovou esta intro pela Rota F no `cand-route-f` em 01/12/2026._ [Ear test / Teste de ouvido](../specs/native-audio-route-f/issues/04-approve-trio-route-f-intros-by-ear.md#resolution--resolução)

## Standing Idle Stage (2026-12-02)

Slot `$30`, SVC Table 19 ([spec](../specs/special-ops-idle-stance/spec.md), [tickets 01–04](../specs/special-ops-idle-stance/issues/04-declarations-playbook-skill-and-counts.md)), compiled template-free via `guile_round.py`, `round_fighter.py` and `prepare_trio_route_f.py` (ADR 0005).

- **Standing Idle (`$000`):** SVC Animation `0`, **8 steps × 5 ticks = 40 ticks** (`[5, 5, 5, 5, 5, 5, 5, 5]`), restarting on step 7 (`END_RESTART`).
- **Fighter-specific note (repeated donor poses):** SVC donor records 4–7 are byte-identical to records 0–3, so the 8 compiled steps display pose indices `[0, 1, 2, 3, 0, 1, 2, 3]`. Pose-only telemetry therefore appears to repeat every 20 ticks; the engine step counter (`obj +$48`) distinguishes the genuine 40-tick cycle from a 20-tick one. Guile needed no ROM change for the idle loop itself ([issue 02](../specs/special-ops-idle-stance/issues/02-restore-guile-idle-and-trio-parity.md#resolution--resolução)).
- **Silence:** 0 fighter-specific sound commands across all 8 steps (verified in the compiled script; runtime sound-queue silence during idle is carried as a Basic Combat check).
- **Switch recovery & standing turn (`$036`):** Uses the shared stationary `CMD_VELOCITY_ZERO` (`$02`) brake and one-shot `END_HOLD` turn pattern ([playbook §1](../playbooks/idle-stance.md#1-stage-overview--done-criteria--visão-geral-e-critérios-de-conclusão)), settling into Standing Idle 21 ticks after becoming active with 0 turn ticks across all unilateral and simultaneous switches ([issue 01](../specs/special-ops-idle-stance/issues/01-return-to-standing-idle-after-switches.md#resolution--resolução)). Standing turn `$036` was corrected from SVC `$1A` (standing guard start) to SVC `$18` (`$028CB6`) in [trio diagnosis ticket 02](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolution).
- **Evidence & owner approval:**
  - `match.idle_native_replay`: 2 full 40-tick cycles + restart verified on P1 (`round-intro-30.txt`) and P2 (`round-intro-32.txt`) from combat-release anchor tick `4666`, palette word `0070` (default colour), floor height `0`, across `cand-intro`, `cand-idle-integrated` (`271-pd.bin` SHA-256 `def92aab0fd8463f8e663dee55fd98992fe92eb7d36258bcea90136c8551f82a`, `route-f.bin` SHA-256 `9076871beac3547a4274ead1db884e119908ec5eddd86dc765ab37f8d3f5ef6d`), and `cand-crouch-fix`.
  - `match.idle_proof`: 16/16 switch segments passed (21-tick return, 0 turn ticks, facing opponent).
  - Side-by-side SVC comparison clip: `private/work/special-ops-idle-stance/clips/postura-parada-guile.html` / `.webp` — SVC `q.2747` (clock started `2710`) ↔ KOF `q.4666` (40 ticks, 8 steps, 48 frames, 3× Foot-Origin Light Table at `(80, 204)`).
  - Owner approved the clips and `cand-idle-integrated` on 2026-12-02 ([issue 03](../specs/special-ops-idle-stance/issues/03-comparison-clips-candidate-and-rehearsal.md#resolution--resolução)), and confirmed the trio's neutral crouch on `cand-crouch-fix` (which also carries the statically verified `$18` standing turn) on 2026-12-02.
- **Playbook, skill & counts:** [Standing Idle playbook](../playbooks/idle-stance.md), [stage skill](../../.agents/skills/import-stage-idle-stance/SKILL.md), [Stage 3 closing ledger](../playbooks/stage-counts.md#standing-idle-closing-ledger-2026-12-02--registro-de-fechamento-da-postura-parada).

_PT-BR: Etapa de Postura Parada (02/12/2026) — Slot `$30`, Tabela 19 do SVC, compilação limpa ADR 0005:_
- _**Postura Parada (`$000`):** Animação `0` do SVC, **8 passos × 5 ticks = 40 ticks** (`[5, 5, 5, 5, 5, 5, 5, 5]`), reiniciando no passo 7 (`END_RESTART`)._
- _**Particularidade do lutador:** os registros 4–7 do SVC são idênticos byte a byte aos registros 0–3, exibindo os índices de pose `[0, 1, 2, 3, 0, 1, 2, 3]` (4 imagens duas vezes por ciclo). Uma sonda que lê apenas a pose aparenta repetir em 20 ticks; o contador de passo (`obj +$48`) comprova o ciclo real de 40 ticks sem alterar a ROM ([issue 02](../specs/special-ops-idle-stance/issues/02-restore-guile-idle-and-trio-parity.md#resolution--resolução))._
- _**Silêncio:** 0 comandos de som próprios nos 8 passos do roteiro compilado (a checagem da fila de som em execução segue como nota para o Combate Básico)._
- _**Retorno após troca e virada em pé (`$036`):** usa o padrão compartilhado de frenagem (`CMD_VELOCITY_ZERO`) e virada única (`END_HOLD`) do roteiro §1, estabilizando a Postura Parada em 21 ticks e 0 ticks de virada em todas as trocas. A virada em pé `$036` foi corrigida de `$1A` (defesa em pé) para `$18` (`$028CB6`) no [ticket 02 do diagnóstico](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolução-em-português)._
- _**Evidências e aprovação:** `idle_native_replay` verde em P1 (`round-intro-30.txt`) e P2 (`round-intro-32.txt`) a partir da âncora `4666` (paleta `0070`, altura `0`; `cand-idle-integrated` com hashes SHA-256 acima), `idle_proof` 16/16 verde e clipe lado a lado `postura-parada-guile.html` / `.webp` (SVC `q.2747` ↔ KOF `q.4666`, 48 quadros, Mesa de Luz 3× em `(80, 204)`). Clipes e `cand-idle-integrated` aprovados pelo dono em 02/12/2026; agachar neutro confirmado em `cand-crouch-fix` (que também traz a virada `$18` verificada estaticamente) em 02/12/2026._

## Basic Combat Stage (2026-12-10)

Slot `$30`, SVC Table 19 ([spec](../specs/special-ops-basic-combat/spec.md), tickets [01](../specs/special-ops-basic-combat/issues/01-ko-fall-lie-down-and-next-teammate-entry.md)–[10](../specs/special-ops-basic-combat/issues/10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md), with ticket [02](../specs/special-ops-basic-combat/issues/02-last-fighter-ko-round-end-and-svc-win-pose.md) closed last), compiled template-free through `guile_round.py`, `round_fighter.py`, `kof_compiler.py`, `normal_attacks.py`, `hit_reactions.py`, `jump_motion.py` and `prepare_trio_route_f.py` (ADR 0005). The state mappings shared by the trio, the procedure and the banned shortcuts are in the [Basic Combat playbook](../playbooks/basic-combat.md). This section records what is Guile's own. Frame counts are 60 fps frames.

- **KO and team flow (tickets 01, 09, 10):** `$0DA`–`$0DD` play the trio's shared SVC KO sequence (`$11B`, `$11F`, `$135`, `$139`, `$148`). The guarding KO `$0DD` plays action `$234` with Guile's 10 SVC `$111` poses on the stock step timing. The incoming `$03F` keeps the stock 20-frame arc, with `$384`/`$385` drawn from SVC `$05`/`$06`. KO voice: Route F sample 4 (`$E004`; SVC word `$172F`, descriptor `$5BC8`, 55 pages, 14,080 bytes, SHA-256 `2e577c39fb86cdf02fcec150723344f2b888e6df66f20f7c2edb9cad26a5e7c3`), played through `$3106`/`$310F` only on a round-ending final K.O. A `DOWN` with a teammate left plays the heavy hit voice instead.
- **Win, time over and draw (ticket 02):** `win_poses` = 2. `$0C3` plays `$360`/`$361` from SVC `$150`/`$151` (38 frames) or `$362`/`$363` from `$152`/`$153` (45 frames). `$0C4` plays `$368`/`$369` from SVC `$158`/`$159` (`$368` lasts 27 frames). Win voices: Route F sample 25 (SVC row `$9CC`, in `$150`) and 26 (`$9CB`, in `$152`), the two round-win voices of guile-adelheid-slot ticket 33.
- **Ground movement (ticket 03):** walk `$001`/`$002` at 3.0820 px/frame (SVC walk table `$0A695E` entry `$31500`; 8.8 operand `$0315`, the same speed as stock Ash). SVC walk animations: `$01` 6 poses over 30 frames, `$02` 6 poses over 36 frames. Run `$023` at Ash's 6.2070 px/frame, now drawn with Guile's MUGEN run (8 poses × 3 ticks, [MUGEN run spec](../specs/mugen-run-cycle/spec.md)). Backstep `$024` on Ash's 12-frame arc: first moving frame 9.375 px, 80.8572 px in total. Hurtboxes matched SVC on 85 comparable frames. Push contact with both fighters walking settles at 31.59 px, minimum active gap 23.86 px. No movement sound of his own: run and backstep use the stock shared effects.
- **Air movement (ticket 04):** SVC jumps neutral `$03`–`$06`, forward `$07`–`$0A`, backward `$0B`–`$0E`. Both directional normal hops use the neutral poses `$04`/`$05`/`$06` (`OWNER_APPROVED`, 2026-12-05). The hop launches at 3/4 of the jump's vertical speed with the jump's gravity; hyper jump and hyper hop use 1.5× horizontal speed. Hurt and push boxes matched SVC on 99/99 airborne frames. Takeoff and landing use the stock effects; the SVC jump scripts carry no sound.
- **Normals (tickets 05, 06):** ground normals `$040`–`$04B` and aerial normals `$04C`–`$057` (72 actions) use the shared SVC mapping. Guile's far D and crouching D travel 56 px each through converted SVC `$FB` velocity opcodes; close C does not move. The close D handstand poses are stored upright ([ADR 0009](../adr/0009-imported-frames-arrive-upright.md)), so the engine no longer culls Guile on those frames. Attack voices: Route F samples 7 (light) and 8 (heavy). Damage keeps the SVC fraction of a life bar; the 72-row comparison is the private `private/work/basic-combat-aerial/damage-table-extended.md`.
- **Hit reactions (ticket 07):** ground `$0E0`–`$0F5` and air `$122`–`$125` from SVC through `$0A1C8A`, with KOF 2003's hitstun. The air reaction lasts 50 frames and travels 122 px in SVC against 43+1 frames and 100 px in the candidate, because KOF timing governs. Hit voices: Route F samples 14 (light, `$3102`), 15 (heavy, `$3103`) and 16 (hard, `$3104`).
- **Knockdown, wake-up, Safe Fall and dizzy (ticket 08):** the 51 shared knockdown states. Wake-up `$0D6`/`$05A` from SVC `$049` (18 frames) and `$0D7`/`$059` from SVC `$048` (25 frames). Safe Fall `$0D5`/`$056` from SVC `$045` (6 frames) is silent, as in SVC, where Guile uses the shared effect `$0B0416[19]`. Dizzy `$058` from SVC `$047` (36 frames) with the stock `$C08B` sound. SVC air flip `$134` (6 steps, 23 frames) is recorded for the KOF systems stage.
- **Guard (ticket 10):** the six stock guard states with the 12 actions drawn from `SVC_ENGINE_GUARD_SITES`. Guile's SVC guard animations carry no sound, so the stock block sound plays.
- **Evidence:** final candidate `private/work/basic-combat-win/cand-win` (`271-pd.bin` SHA-256 `4dc3e8e830f6f31b2651a6d89b883c4e83393a45da347ccca19e9ca65de43a3a`, `route-f.bin` `297a30b7fa7e1552546af551378860974d2f7c06e7b752e80cf763c227ab5740`; 20 identical hashes in two builds). Native replays: `match.trio_fault_replay`, `match.guard_replay`, `match.last_fighter_replay`. Private clips: `private/work/basic-combat-aerial/clipes/guile-aereos.webp`, `private/work/basic-combat-hits/clipes/guile-reacoes.webp`, `private/work/basic-combat-kd/clipes/guile-quedas.webp`. The ground and air movement clips that tickets 03 and 04 cite are no longer on disk (checked 2026-12-10); `ground_clips.py` and `air_clips.py` beside each candidate regenerate them.
- **Owner approval and open notes:** each delivery's approval is listed in the [playbook §5](../playbooks/basic-combat.md#5-owner-proof--prova-do-dono). Open after the stage: received grabs, the Guard Crush victim reaction and the switch-animation bug ([ticket 13](../specs/special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md)); aerial command attacks and Guile's air throw ([ticket 12](../specs/special-ops-basic-combat/issues/12-aerial-commands-and-throws.md)).
- **Counts:** [ticket 11](../specs/special-ops-basic-combat/issues/11-fighter-declarations-stage-playbook-skill-and-counts.md) and the [Basic Combat closing ledger](../playbooks/stage-counts.md#basic-combat-closing-ledger-2026-12-10--registro-de-fechamento-do-combate-básico).

_PT-BR: Etapa de Combate Básico (10/12/2026) — slot `$30`, Tabela 19 do SVC, compilação sem molde (ADR 0005). Os mapeamentos comuns ao trio, o procedimento e os atalhos proibidos estão no roteiro; aqui fica o que é próprio do Guile._
- _**KO e equipe:** a sequência de KO comum do SVC em `$0DA`–`$0DD`; o KO defendendo (`$0DD`, ação `$234`) usa as 10 poses `$111` do Guile no tempo original. O `$03F` mantém o arco original de 20 quadros, com `$384`/`$385` desenhados de `$05`/`$06`. Voz de KO: amostra 4 da Rota F (`$E004`, palavra `$172F`, 55 páginas), só no K.O. final, por `$3106`/`$310F`; no `DOWN` com parceiro toca a voz de golpe forte._
- _**Vitória, tempo e empate:** `win_poses` = 2; `$0C3` com `$150`/`$151` (38 quadros) ou `$152`/`$153` (45 quadros); `$0C4` com `$158`/`$159` (`$368` dura 27 quadros). Vozes de vitória: amostras 25 (`$9CC`) e 26 (`$9CB`)._
- _**Chão:** anda a 3,0820 px/quadro (`$31500` na tabela `$0A695E`, igual ao Ash); corre a 6,2070 px/quadro com a corrida do MUGEN (8 poses × 3 ticks); recua 80,8572 px no arco de 12 quadros do Ash. Hurtboxes iguais ao SVC em 85 quadros; contato com os dois andando em 31,59 px. Sem som próprio de movimento._
- _**Ar:** pulos do SVC `$03`–`$0E`; os hops direcionais comuns usam as poses do pulo neutro (`OWNER_APPROVED`, 05/12/2026); hop a 3/4 da velocidade vertical do pulo; caixas iguais ao SVC em 99/99 quadros no ar._
- _**Normais:** D longe e D agachado andam 56 px cada; C perto não anda; as poses de parada de mão do D perto ficam de pé (ADR 0009). Vozes de ataque: amostras 7 e 8. A tabela privada de dano tem as 72 linhas._
- _**Reações, quedas e guarda:** reações `$0E0`–`$0F5` e `$122`–`$125` com o hitstun do KOF; vozes 14, 15 e 16. Levantar `$049` (18 quadros) e `$048` (25 quadros); Safe Fall `$045` (6 quadros) sem voz, como no SVC; tontura `$047` (36 quadros). Guarda com as 12 ações de `SVC_ENGINE_GUARD_SITES`, sem som do SVC, com o som original de bloqueio._
- _**Evidências e pendências:** candidato final `cand-win` (hashes acima), replays nativos e clipes privados de aéreos, reações e quedas. Os clipes de movimento citados nos tickets 03 e 04 não estão mais no disco (conferido em 10/12/2026); `ground_clips.py` e `air_clips.py` os refazem. Pendências nos tickets 12 e 13. Contagens no ticket 11 e no livro-caixa._
