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

Slot `$31` authentic round intro sequence and two-part Route B intro voice ([ticket 05](../specs/special-ops-pre-fight-intro/issues/05-dhalsim-intro-animation-and-voice.md), [ticket 10](../specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md), [ticket 13](../specs/special-ops-pre-fight-intro/issues/13-reintegrate-dhalsim-round-intro.md)).

- **Action:** `action D0 = $0370` mapped to State `$0C0` (`H_ROUND_ENTRY`).
- **Animation:** SVC Table 20 animation 348 (levitates down in lotus posture, touches ground, rises into fighting guard).
  - 28 display frames, 130 ticks total, ending with `END_HOLD` (`0x00`). The 30 SVC steps are 28 display frames + a leading sound opcode (`0x0A18`) + `OP_HOLD` (`0xFE`).
  - Frames and step script compiled into the slot's own frame bank (`$300000`) and step table (`$306000`), with tiles in Added Space (`$85149`–`$873B6` in the Graphics Set).
- **Rival Scanner Tables:** `$052C00` (P1) and `$052D00` (P2) relocated to 64 rows; slot `$31` is filled with `0xFFFFFFFF` terminators, ensuring universal dispatch to generic `action $0370` across all opponent pairings.
- **Intro voice (+8, split across Route B Run 57 and Run 12):** source SVC V1 offset `$110700`–`$114DFF`, 18,176 bytes (71 pages), SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`, SVC M1 descriptor `$5C6A`, animation sound `$0A18`. By owner decision (2026-11-29), the 71-page sample is split at the natural speech pause after page 14 (`acc=0, idx=0`, where fresh ADPCM-A decode is bit-for-bit identical to the continuous decode):
  - **Part 1 (15 pages, 3,840 B):** SVC V1 `$110700`–`$1115FF` (SHA-256 `4923fb3fb6df4b4b6d4c57926520146f265d6803bc42190f6d6c90e6159978ab`) → Route B **Run 57** in `271-v2c.v2`, logical V pages `$C060`–`$C06E` (V2 offset `$406000`). M1 Group 1 row `$2F` (`$452A`: `70 60 C0 6E C0 DA`, validity bit 0 at `$3F09`), 68000 sound-table entry `$51` (`$16D64`: `$1A2F`), triggered by step sound word `$4051` on display step 1 (deferred from step 0 so it does not collide with the `$023BEA` match-init stage BGM command in the 68000 queue).
  - **Part 2 (56 pages, 14,336 B):** SVC V1 `$111600`–`$114DFF` (SHA-256 `c28fe2fe706139fb73ac262e35ecea9949a2369a55da7ea2bc107905f0f1423f`) → Route B **Run 12** in `271-v1c.v1`, logical V pages `$4EDA`–`$4F11` (V1 offset `$4EDA00`). M1 Group 1 row `$30` (`$4530`: `70 DA 4E 11 4F DA`, validity bit 7 at `$3F0A`), 68000 sound-table entry `$52` (`$16D66`: `$1A30`), triggered by step sound word `$4052` on display step 6 (25 ticks after step 1, 0.45 frames after Part 1's 24.55-frame playback completes).

| Resource / Recurso | Source / Origem | Placement / Destino |
|---|---|---|
| Graphics / Gráficos | 487 pose records, 8,814 tiles in SVC C5/C6 | Frame directory at `$300000`, tiles `$85149`–`$873B6` in C9/C10 |
| Script and palettes / Script e paletas | Table 20 animations and colours | Fixed storage `$59000`–`$5BC0A`, steps at `$306000`, palette indices `$7240`– |
| Rival scans / Tabelas de rivais | Both native tables, 37 original rows each | Relocated `$052C00` and `$052D00`, slot `$31` selects generic intro `$0370` |
| Voice Part 1 / Voz Parte 1 | SVC +8 pages 0–14 (`$110700`–`$1115FF`), M1 `$5C6A`, sound `$0A18` | Route B Run 57, 15 pages `$C060`–`$C06E` in `271-v2c.v2`; M1 group 1 row `$2F`, command `$1A2F` |
| Voice Part 2 / Voz Parte 2 | SVC +8 pages 15–70 (`$111600`–`$114DFF`) | Route B Run 12, 56 pages `$4EDA`–`$4F11` in `271-v1c.v1`; M1 group 1 row `$30`, command `$1A30` |
| Triggers / Disparos | Leading SVC `OP_SOUND $0A18` + natural pause at page 15 (25 ticks) | KOF step sound words `$4051` (display step 1) and `$4052` (display step 6), handler `$00737A` |

To rebuild, run `dhalsim_round.py SVC_PROGRAM ODD_C5 EVEN_C6 EXISTING_ROMS OUTPUT --voice` under `tools/kof2003/import_slot/` with private paths, supplying the C9/C10 chips after `guile_round.py`, then compose the trio with `match_install.py` and install the voice with `intro_voice.py ROMS_DIR SVC_DIR --voice dhalsim`. Tests: `test_dhalsim_intro_animation.py` (6 cases), `test_dhalsim_round.py` (3 cases), `test_intro_voice.py` (14 cases) and `test_intro_voice_runtime.py` (`dhalsim`). Private candidate receipt: `private/work/special-ops-trio/cand-dhalsim-voice/metadata.json`.

_PT-BR: Sequência autêntica de entrada de round do slot `$31` e voz de intro em duas partes na Rota B ([ticket 05](../specs/special-ops-pre-fight-intro/issues/05-dhalsim-intro-animation-and-voice.md), [ticket 10](../specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md), [ticket 13](../specs/special-ops-pre-fight-intro/issues/13-reintegrate-dhalsim-round-intro.md))._

- _**Ação:** `action D0 = $0370` mapeada para o Estado `$0C0` (`H_ROUND_ENTRY`)._
- _**Animação:** SVC Tabela 20 animação 348 (levita em postura de lótus, toca o chão, ergue-se na guarda): 28 quadros exibidos, 130 ticks no total, finalizando com `END_HOLD` (`0x00`)._
- _**Tabelas de Varredura de Rivais:** `$052C00` (P1) e `$052D00` (P2) realocadas para 64 linhas; o slot `$31` usa terminadores `0xFFFFFFFF`, garantindo despacho universal para `action $0370`._
- _**Voz de intro (+8, dividida entre Run 57 e Run 12 da Rota B):** origem SVC V1 `$110700`–`$114DFF`, 18.176 bytes (71 páginas), SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`, descritor M1 `$5C6A`, som `$0A18`. Por decisão do dono (29/11/2026), a amostra de 71 páginas é dividida na pausa natural da fala após a página 14 (`acc=0, idx=0`):_
  - _**Parte 1 (15 páginas, 3.840 B):** SVC V1 `$110700`–`$1115FF` → **Run 57** da Rota B em `271-v2c.v2`, páginas V lógicas `$C060`–`$C06E` (offset V2 `$406000`). Linha `$2F` do Grupo 1 da M1 (`$452A`, bit 0 em `$3F09`), entrada `$51` do 68000 (`$16D64`: `$1A2F`), disparada pela palavra `$4051` no passo 1 da intro (adiada do passo 0 para não colidir com o comando de música de abertura da luta em `$023BEA`)._
  - _**Parte 2 (56 páginas, 14.336 B):** SVC V1 `$111600`–`$114DFF` → **Run 12** da Rota B em `271-v1c.v1`, páginas V lógicas `$4EDA`–`$4F11` (offset V1 `$4EDA00`). Linha `$30` do Grupo 1 da M1 (`$4530`, bit 7 em `$3F0A`), entrada `$52` do 68000 (`$16D66`: `$1A30`), disparada pela palavra `$4052` no passo 6 (25 ticks após o passo 1, 0,45 quadros após o fim dos 24,55 quadros da Parte 1)._
- _Para remontar, execute `dhalsim_round.py ... --voice` e `intro_voice.py ... --voice dhalsim` com caminhos privados. Recibo do candidato privado: `private/work/special-ops-trio/cand-dhalsim-voice/metadata.json`._
