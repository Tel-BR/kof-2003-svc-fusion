---
title: "Chun-Li (Slot $32) selection presentation assets and Fighter Declaration"
triage: ready-for-human
assignee: codex-chunli
status: closed
---

# 06 Chun-Li (Slot $32) selection presentation assets and Fighter Declaration

[Parent specification](../spec.md)

> [!CAUTION]
> **CRITICAL DIRECTIVE: DO NOT REUSE LEGACY GUILE/HUGO PROTOTYPE CODE OR METHODS**
> All previous prototype methods from the Guile/Hugo phase (`presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, letter-splicing in `name_plate.py`, and `is_guile()` in `src/kof2003_hooks.c`) are **officially deprecated and strictly BANNED** (see [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md) and ADR 0005).
>
> **Strict Bans for this Ticket:**
> 1. **DO NOT copy patterns from `presentation_assets.py`**: Do NOT use `80×96` px dialogue face crops, cursor tiles, or colliding palette formula `28 + 2·ID`.
> 2. **DO NOT splice letters from other fighters' plates**: Use the declared KOF 2003 Name Alphabet from Ticket 03 (with the custom hyphen glyph for `CHUN-LI`).
> 3. **DO NOT use Template Fighter logic, Ash Crimson wrappers, or tag-sniffing hooks**.
>
> All assets must be implemented cleanly from scratch using:
> - True SVC selection grid icon from tilemap `$2AFCA0` (`$0C201`–`$0C20E`, palette `$26C2`).
> - SVC post-match victory illustration Table 40 (`$071418`, Pair 3, L1 `15×8` at `$3ED618`, L2 `8×8` at `$3ED630`, `dx = +39` px).
> - Verified free palette slots: `231` (grid cell), `144`/`145` (portrait), `152` (team icon), `120`/`121` (order strip).
> - The relocated Group `$2C` directory and lookup tables from Ticket 02.
>
> _PT-BR: **DIRETRIZ CRÍTICA: NÃO REUTILIZAR CÓDIGO OU MÉTODOS DO PROTÓTIPO LEGADO DE GUILE/HUGO**_
> _Todos os métodos de protótipo da fase anterior de Guile/Hugo (`presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, `name_plate.py` recorte e ganchos em C) estão **oficialmente descontinuados e terminantemente BANIDOS** (ver [docs/legacy/guile-hugo-prototypes-archival.md](../../../legacy/guile-hugo-prototypes-archival.md) e ADR 0005). Proibido usar moldes, fórmulas antigas de paleta (`28 + 2·ID`), recortes de diálogo ou de placas. Toda a implementação da Chun-Li deve ser feita do zero com os ativos autênticos catalogados na spec._

## What to build

Implement the complete selection presentation assets for Chun-Li (Slot `$32`, SVC Table 18) using parameterized tooling (`--id 0x32`):
1. Center grid `24×16` px thumbnail in `BACK DIR` `$012F52` (sub-ID 3 map `$13`, column 2 of Row 11) using a head crop of standing idle Frame 0, 2 Added Space tiles, and free palette slot `231` in `$060DEA`.
2. Large selection portrait (`7×8` tiles, `112×128` px) and order-select strip (`2×7` tiles, `32×112` px) cropped from SVC Table 40 (`Cols 4..10` L1, `Cols 1..7` L2 with `dx = +39` px shift packing into Added Space), using default A/C illustration palettes mapped to free slots `144`/`145` in `$060DEA` and `120`/`121` in `$060FEA`.
3. Picked team-slot icon (`32×32` px) from SVC tilemap `$2AFCA0` (`$0C201`–`$0C20E`, palette `$26C2`) positioned in `3×2`-tile team boxes (`Y = 160`) using free palette slot `152` in `$060DEA`.
4. Selection name label `CHUN-LI` (using the custom hyphen glyph) mapped via the Group `$2C` lookup table.
5. Create Chun-Li's centralized Fighter Declaration at `docs/fighters/chunli.md` recording all selection stage parameters.

_PT-BR: Implementar os ativos completos de apresentação de seleção para a Chun-Li (Slot `$32`, Tabela 18 do SVC) usando ferramentas parametrizadas (`--id 0x32`): miniatura `24×16` px na grade central (mapa `$13` de `BACK DIR`, coluna 2 da Linha 11) com recorte da cabeça da pose parada, 2 tiles no Espaço acrescentado e paleta livre `231` em `$060DEA`; retrato grande `7×8` e faixa de ordem `2×7` recortados da Tabela 40 do SVC com compactação sub-tile `dx = +39` px no Espaço acrescentado e paletas livres `144`/`145` em `$060DEA` e `120`/`121` em `$060FEA`; ícone de time `32×32` px do tilemap `$2AFCA0` do SVC na caixa `3×2` com paleta livre `152` em `$060DEA`; etiqueta de nome `CHUN-LI` (com o hífen desenhado); e criação da Declaração da lutadora em `docs/fighters/chunli.md`._

## Blocked by

- [01 Selection grid layout, navigation bounds and boss shift](01-selection-grid-and-navigation.md)
- [02 Group $2C lookup tables and relocated banked directory](02-group-2c-lookup-tables.md)
- [03 KOF 2003 Name Alphabet and hyphen glyph generator](03-name-alphabet-and-hyphen.md)

## Acceptance criteria

- [x] Row 11 col 2 displays Chun-Li's `24×16` px thumbnail with 1 px colour-15 border and palette `231`.
- [x] Hovering over Slot `$32` displays Chun-Li's `112×128` px victory-cropped portrait on P1 and P2 without layer tearing or distortion.
- [x] Name label `CHUN-LI` displays at `X = 12, Y = 145` with authentic hyphen (palette 19).
- [x] Picking Slot `$32` displays Chun-Li's genuine `32×32` px SVC icon in team boxes `1/2/3` with palette `152`.
- [x] Order Select displays Chun-Li's `32×112` px order strip with palettes `120`/`121`.
- [x] Fighter Declaration initiated at `docs/fighters/chunli.md` detailing tiles, crop offsets, and palette entries.
- [x] Pytest unit test battery passes for Chun-Li's selection ROM assets and tool idempotence.

_PT-BR:_

- _[x] Linha 11 col 2 exibe a miniatura `24×16` px da Chun-Li com borda de 1 px na cor 15 e paleta `231`._
- _[x] Posicionar o cursor no Slot `$32` exibe o retrato `112×128` px da Chun-Li em P1 e P2 sem rasgos na sobreposição das camadas._
- _[x] Rótulo de nome `CHUN-LI` aparece em `X = 12, Y = 145` com o hífen autêntico (paleta 19)._
- _[x] Escolher o Slot `$32` exibe o ícone genuíno `32×32` px do SVC nas caixas `1/2/3` com a paleta `152`._
- _[x] Tela de ordem exibe a faixa de `32×112` px da Chun-Li com as paletas `120`/`121`._
- _[x] Declaração da lutadora iniciada em `docs/fighters/chunli.md` com tiles, janelas de recorte e paletas._
- _[x] Bateria de testes pytest passa conferindo os ativos de seleção da Chun-Li na ROM e a idempotência da ferramenta._

## Implementation record — 2026-11-24

Claimed by `codex-chunli`. Clean extraction lives in `selection_chunli.py`, with
the shared declared `selection_alphabet.py`; neither imports prototype modules.
TDD began with absent public modules (red), then real-ROM asset tests (green).
Ten tests pass across `test_selection_chunli.py` and `test_selection_alphabet.py`.
`selection_install.py --id 0x32` and Python compilation pass; installation is
byte-identical when repeated. Outputs stay in
`private/work/special-ops-selection/chunli-build/`.

Owner-authorized source corrections: the real Chun-Li icon is TL `$C201`,
TR `$C20D`, BL `$C202`, BR `$C20E`, palette `$26C2`; the original literal was Ryu.
Table 40 animation `$CE` held step points to record 235, descriptor `$3ED618`
(`15×8`), not `$3ED5AC`; the overlay remains `$3ED630`, `dx=+39`. See the
[Fighter Declaration](../../../fighters/chunli.md) for evidence and learning.
Native P1/P2 and order screenshots remain the final acceptance gate coordinated
by the parent integration session; source previews are not marked as visual proof.

_PT-BR: Claim de `codex-chunli`. Extração limpa e alfabeto declarado implementados
sem módulos de protótipo. O ciclo começou vermelho com as interfaces ausentes e
ficou verde com dez testes de ROM real; a CLI `--id 0x32`, a compilação e a
reinstalação idêntica passaram. O dono autorizou corrigir o ícone que era de Ryu
e usar o descritor sustentado `$3ED618` identificado na Tabela 40. As provas
nativas de P1/P2 e ordem continuam como critério final da integração. Contagens:
153 tiles, quatro paletas únicas, zero páginas VROM e zero linhas M1._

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

T / E / R / I: **4 / ? / ≥1 / 1**. See the [central ledger](../../../playbooks/stage-counts.md)
for sources, shared attribution and historical unknowns. Shared alphabet/installer
and theme/runner cases are counted once: 18 shared + 14 fighter cases = 32.
The round retains E≥4 shared corrections, R≥2 distinct owner events and three
recorded all-box coverage inferences. Ticket 07 approval does not by itself
provide the missing per-position stills. This consolidation changes no ROMs.

_PT-BR: T / E / R / I: **4 / ? / ≥1 / 1**. Fontes, atribuição compartilhada e lacunas
históricas estão na tabela central. São 18 casos compartilhados e 14 próprios,
32 no total. A rodada mantém E≥4 correções compartilhadas, R≥2 eventos distintos
e três inferências de cobertura das caixas. Aprovação do ticket 07 sozinha não
fornece os prints por posição que faltam. Esta consolidação não altera ROMs._
