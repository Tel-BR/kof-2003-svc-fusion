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

## Pre-fight & Intro Stage (2026-11-25)

Slot `$31` authentic round intro sequence — animation half. The intro voice is
deferred to [ticket 10](../specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md)
by owner decision (2026-11-25): the 71-page sample does not fit any contiguous
safe VROM run (largest 58 pages).

- **Action:** `action D0 = $0370` mapped to State `$0C0` (`H_ROUND_ENTRY`).
- **Animation:** SVC animation 348 (levitates down in lotus posture, touches ground, rises into fighting guard).
  - 28 display frames, 130 ticks total, ending with `END_HOLD` (`0x00`). The 30 SVC steps are 28 display frames + a leading sound opcode + `OP_HOLD` (`0xFE`).
  - Frames and step script compiled into Added Space (`$80000+` in Graphics Set, Bank 1 and Bank 2 table expansions). ID `$31` receives its own frame bank through `relocate_frames.place_frames(..., imported_id=0x31)`; `install_fighter_slice(fighter_id=0x31)` places frames at the bank window and steps in free space, byte-identical on repeated fresh installs.
- **Rival Scanner Tables:** `$052C00` (P1) and `$052D00` (P2) set to `b'\xff\xff\xff\xff'` at index `$31` (`$052CC4`/`$052DC4`), ensuring universal dispatch to generic `action $0370` across all opponent pairings.
- **Intro voice — deferred (ticket 10):** source SVC V1 offset `$110700`, 18,176 bytes (71 pages), SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`. The compiled step script is **silent**: the sound opcode `0xFC` (row `$0A18`, preceding display frame 0) is suppressed by an empty sound whitelist in `kof_compiler` until the owner chooses a placement route. No VROM pages, M1 descriptor rows or 68000 sound-table entries are allocated for Dhalsim.
- **Tests:** `tools/kof2003/import_slot/tests/test_dhalsim_intro_animation.py` (6 cases). The frame-by-frame visual match to the levitation sequence is the spec's description; runtime visual proof belongs to ticket 08.

_PT-BR: Sequência autêntica de entrada de round do slot `$31` — metade da animação. A voz de intro fica adiada para o [ticket 10](../specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md) por decisão do dono (25/11/2026): a amostra de 71 páginas não cabe em nenhum trecho seguro contíguo da VROM (maior 58 páginas)._

- _**Ação:** `action D0 = $0370` mapeada para o Estado `$0C0` (`H_ROUND_ENTRY`)._
- _**Animação:** SVC animação 348 (levita em postura de lótus, toca o chão, ergue-se na guarda)._
  - _28 quadros exibidos, 130 ticks no total, finalizando com `END_HOLD` (`0x00`). Os 30 passos SVC são 28 quadros + opcode de som inicial + `OP_HOLD` (`0xFE`)._
  - _Quadros e script de passos compilados no Espaço Acrescentado (`$80000+` no Conjunto Gráfico, expansões dos Bancos 1 e 2). O ID `$31` recebe banco de quadros próprio via `relocate_frames.place_frames(..., imported_id=0x31)`; `install_fighter_slice(fighter_id=0x31)` coloca os quadros na janela do banco e os passos em espaço livre, byte-idêntico em reinstalações frescas._
- _**Tabelas de Varredura de Rivais:** `$052C00` (P1) e `$052D00` (P2) configuradas com `b'\xff\xff\xff\xff'` no índice `$31` (`$052CC4`/`$052DC4`), garantindo despacho universal para `action $0370` contra qualquer oponente._
- _**Voz de intro — adiada (ticket 10):** origem SVC V1 offset `$110700`, 18.176 bytes (71 páginas), SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`. O script de passos compilado é **silencioso**: o opcode de som `0xFC` (linha `$0A18`, antes do quadro 0) é suprimido por uma lista branca de som vazia no `kof_compiler` até o dono escolher a rota de alocação. Nenhuma página VROM, linha de descritor M1 ou entrada na tabela de som do 68000 é alocada para o Dhalsim._
- _**Testes:** `tools/kof2003/import_slot/tests/test_dhalsim_intro_animation.py` (6 casos). A correspondência visual quadro a quadro da levitação é a descrição da spec; a prova visual em execução pertence ao ticket 08._
