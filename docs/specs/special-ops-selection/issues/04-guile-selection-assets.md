---
title: "Guile (Slot $30) selection presentation assets and Fighter Declaration"
triage: ready-for-human
assignee: codex-guile
status: closed
---

# 04 Guile (Slot $30) selection presentation assets and Fighter Declaration

[Parent specification](../spec.md)

> [!CAUTION]
> **CRITICAL DIRECTIVE: DO NOT REUSE LEGACY GUILE/HUGO PROTOTYPE CODE OR METHODS**
> The previous prototype implementation of Guile in `tools/kof2003/import_slot/presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, `name_plate.py` (letter-splicing mode), and `src/kof2003_hooks.c` is **officially deprecated and strictly BANNED** (see [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md) and ADR 0005).
>
> **Strict Bans for this Ticket:**
> 1. **DO NOT import, copy, or adapt `presentation_assets.py`**: It contains four fatal flaws that corrupt the game:
>    - It used SVC cursor tiles (`$06CD96`–`$06CD9B`), NOT Guile's character icon!
>    - It used a small `80×96` px pre-fight dialogue crop instead of the `112×128` px victory portrait.
>    - It used the naive formula `28 + 2·ID` for palettes, which collides with original team-slot icons (`102`–`138`) in `$060DEA`.
>    - It used naive `ID + offset` formulas which collide with Group `$2C` animations.
> 2. **DO NOT splice letters from other fighters' plates**: Use the declared KOF 2003 Name Alphabet from Ticket 03.
> 3. **DO NOT use Template Fighter logic, Ash Crimson wrappers, or tag-sniffing hooks**.
>
> All assets must be implemented cleanly from scratch using:
> - True SVC selection grid icon from tilemap `$2AFCA0` (`$0C219`–`$0C226`, palette `$26C3`).
> - SVC post-match victory illustration Table 40 (`$071418`, Pair 3, L1 `13×8` at `$3ED69C`, L2 `9×6` at `$3ED738`, `dx = +50` px).
> - Verified free palette slots: `229` (grid cell), `140`/`141` (portrait), `150` (team icon), `116`/`117` (order strip).
> - The relocated Group `$2C` directory and lookup tables from Ticket 02.
>
> _PT-BR: **DIRETRIZ CRÍTICA: NÃO REUTILIZAR CÓDIGO OU MÉTODOS DO PROTÓTIPO LEGADO DE GUILE/HUGO**_
> _A implementação anterior de protótipo do Guile em `presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, `name_plate.py` (modo recorte) e `src/kof2003_hooks.c` está **oficialmente descontinuada e terminantemente BANIDA** (ver [docs/legacy/guile-hugo-prototypes-archival.md](../../../legacy/guile-hugo-prototypes-archival.md) e ADR 0005). É estritamente proibido importar ou reaproveitar `presentation_assets.py` (que usava tiles de cursor do SVC, janelas pequenas de diálogo e paletas/offsets colidentes), recortar letras de outras placas ou usar moldes do Ash. Toda a implementação deste ticket deve ser feita do zero com os ativos autênticos catalogados na spec._

## What to build

Implement the complete selection presentation assets for Guile (Slot `$30`, SVC Table 19) using parameterized tooling (`--id 0x30`):
1. Center grid `24×16` px thumbnail in `BACK DIR` `$012F52` (sub-ID 2 map `$12`, column 0 of Row 11) using a head crop of standing idle Frame 0, 2 Added Space tiles, and free palette slot `229` in `$060DEA`.
2. Large selection portrait (`7×8` tiles, `112×128` px) and order-select strip (`2×7` tiles, `32×112` px) cropped from SVC Table 40 (`Cols 3..9` L1, `Cols 0..6` L2 with `dx = +50` px shift packing into Added Space), using default A/C illustration palettes mapped to free slots `140`/`141` in `$060DEA` and `116`/`117` in `$060FEA`.
3. Picked team-slot icon (`32×32` px) from SVC tilemap `$2AFCA0` (`$0C219`–`$0C226`, palette `$26C3`) positioned in `3×2`-tile team boxes (`Y = 160`) using free palette slot `150` in `$060DEA`.
4. Selection name label `GUILE` mapped via the Group `$2C` lookup table.
5. Create Guile's centralized Fighter Declaration at `docs/fighters/guile.md` recording all selection stage parameters.

_PT-BR: Implementar os ativos completos de apresentação de seleção para o Guile (Slot `$30`, Tabela 19 do SVC) usando ferramentas parametrizadas (`--id 0x30`): miniatura `24×16` px na grade central (mapa `$12` de `BACK DIR`, coluna 0 da Linha 11) com recorte da cabeça da pose parada, 2 tiles no Espaço acrescentado e paleta livre `229` em `$060DEA`; retrato grande `7×8` e faixa de ordem `2×7` recortados da Tabela 40 do SVC com compactação sub-tile `dx = +50` px no Espaço acrescentado e paletas livres `140`/`141` em `$060DEA` e `116`/`117` em `$060FEA`; ícone de time `32×32` px do tilemap `$2AFCA0` do SVC na caixa `3×2` com paleta livre `150` em `$060DEA`; etiqueta de nome `GUILE`; e criação da Declaração do lutador em `docs/fighters/guile.md`._

## Blocked by

- [01 Selection grid layout, navigation bounds and boss shift](01-selection-grid-and-navigation.md)
- [02 Group $2C lookup tables and relocated banked directory](02-group-2c-lookup-tables.md)
- [03 KOF 2003 Name Alphabet and hyphen glyph generator](03-name-alphabet-and-hyphen.md)

## Acceptance criteria

- [x] Row 11 col 0 displays Guile's `24×16` px thumbnail with 1 px colour-15 border and palette `229`.
- [x] Hovering over Slot `$30` displays Guile's `112×128` px victory-cropped portrait on P1 and P2 without layer tearing or distortion.
- [x] Name label `GUILE` displays at `X = 12, Y = 145` (palette 19).
- [x] Picking Slot `$30` displays Guile's genuine `32×32` px SVC icon in team boxes `1/2/3` with palette `150`.
- [x] Order Select displays Guile's `32×112` px order strip with palettes `116`/`117`.
- [x] Fighter Declaration initiated at `docs/fighters/guile.md` detailing tiles, crop offsets, and palette entries.
- [x] Pytest unit test battery passes for Guile's selection ROM assets and tool idempotence.

_PT-BR:_

- _[x] Linha 11 col 0 exibe a miniatura `24×16` px do Guile com borda de 1 px na cor 15 e paleta `229`._
- _[x] Posicionar o cursor no Slot `$30` exibe o retrato `112×128` px do Guile em P1 e P2 sem rasgos na sobreposição das camadas._
- _[x] Rótulo de nome `GUILE` aparece em `X = 12, Y = 145` (paleta 19)._
- _[x] Escolher o Slot `$30` exibe o ícone genuíno `32×32` px do SVC nas caixas `1/2/3` com a paleta `150`._
- _[x] Tela de ordem exibe a faixa de `32×112` px do Guile com as paletas `116`/`117`._
- _[x] Declaração do lutador iniciada em `docs/fighters/guile.md` com tiles, janelas de recorte e paletas._
- _[x] Bateria de testes pytest passa conferindo os ativos de seleção do Guile na ROM e a idempotência da ferramenta._


## Implementation record — 2026-11-24

Claimed by `codex-guile`. New clean modules `selection_guile.py` and
`selection_source.py` extract the specified Table 40 illustrations, first idle
head crop and true tilemap icon directly from the owner's decrypted SVC files.
No archived presentation, template, moveset or letter-splicing module is imported
or adapted. Parameters and budget are centralized in
[Guile's Fighter Declaration](../../../fighters/guile.md).

TDD: the initial test failed because the module did not exist. Five real-ROM
extraction/integration tests now pass, including the 2 px L2 leading gap, deterministic output,
and icon bytes matched to the actual `$2AFCA0` map entries at `$2AFD10`, `$2AFD14`,
`$2AFD44`, `$2AFD48`. The real-ROM installer/idempotence test now passes, including native direct-index
step/frame dereferencing and the installed palette/format for each asset family.
The shared CLI was executed with `--id 0x30` and repeated against its generated
program and Added Space files; both outputs were byte-identical. Automated
game screenshots remain required; private extraction previews alone do not prove
the P1/P2 hover, picked team boxes or Order Select acceptance criteria.

Budget before deduplication: 153 Added Space tiles including name, four distinct
32-byte palettes, zero VROM pages, zero M1 descriptor rows. All generated artwork,
ROMs and previews are private and must never be staged.

_PT-BR: Ticket assumido por `codex-guile`. Os módulos novos extraem diretamente
os dados reais das ROMs privadas, sem reutilizar os protótipos. Cinco testes reais
de extração e integração passaram após o vermelho inicial. A CLI `--id 0x30`
e sua repetição sobre o programa e os tiles gerados produziram saídas idênticas.
As capturas automatizadas do jogo continuam sendo a exigência visual. Os
parâmetros e as contagens ficam na Declaração do Guile; nada dos jogos vai ao git._

## Resolution — native integration (2026-11-24)

Selection assets are installed and the acceptance behavior is implemented. See the
[verification record](../verification.md) for actual P1/P2 screenshots, native order
strips, CLI idempotence, regression results, private candidate identities and the
remaining reusable capture matrix in ticket 07. The source-art preview was approved
by the owner. The final candidate has the raised grid and footer TIME COUNT requested
by the owner. The shortcut starts it successfully. No game data or prototype methods
were added to tracked files.

Integration metrics, shared by the three tickets: 22 selection test cases; four
red/green integration corrections (directory index zero, held-step terminator,
foreground label, bottom-anchored grid). The owner corrected one source identity
(Dhalsim/Sagat) and rejected one inverted grid adjustment. One visual coverage case
per fighter remains inferred from the common native frame routing rather than a
separate still: all box positions before the final-pick transition. Ticket 07 owns
that reusable capture matrix; this is not reported as screenshot-proven.

_PT-BR: Os ativos foram instalados e o comportamento de aceitação foi implementado.
O registro de verificação acima reúne capturas P1/P2 e ordem, idempotência, testes,
identidade do candidato e a matriz reutilizável de capturas que fica no ticket 07.
O dono aprovou as prévias da arte. O candidato final tem grade elevada e TIME COUNT
no rodapé, e o atalho passou na inicialização. Nenhum dado de jogo ou método dos
protótipos foi adicionado aos arquivos versionados._

_As métricas compartilhadas são 22 casos de teste e quatro correções de integração
com red/green: índice zero do diretório, terminador da pose mantida, nome em primeiro
plano e âncora da grade. O dono corrigiu uma identidade de origem (Dhalsim/Sagat) e
reprovou o ajuste invertido da grade. Um caso de cobertura visual por lutador segue
inferido do mesmo quadro nativo: todas as posições das caixas antes da transição
da última escolha. Essa matriz fica no ticket 07; não foi declarada comprovada
por um print separado._

## Closing counts consolidation (ticket 08, 2026-11-24)

T / E / R / I: **5 / ? / ≥1 / 1**. See the [central ledger](../../../playbooks/stage-counts.md)
for sources, shared attribution and historical unknowns. Shared alphabet/installer
and theme/runner cases are counted once: 18 shared + 14 fighter cases = 32.
The round retains E≥4 shared corrections, R≥2 distinct owner events and three
recorded all-box coverage inferences. Ticket 07 approval does not by itself
provide the missing per-position stills. This consolidation changes no ROMs.

_PT-BR: T / E / R / I: **5 / ? / ≥1 / 1**. Fontes, atribuição compartilhada e lacunas
históricas estão na tabela central. São 18 casos compartilhados e 14 próprios,
32 no total. A rodada mantém E≥4 correções compartilhadas, R≥2 eventos distintos
e três inferências de cobertura das caixas. Aprovação do ticket 07 sozinha não
fornece os prints por posição que faltam. Esta consolidação não altera ROMs._
