---
title: "Dhalsim (Slot $31) selection presentation assets and Fighter Declaration"
triage: ready-for-human
assignee: codex-dhalsim
status: closed
---

# 05 Dhalsim (Slot $31) selection presentation assets and Fighter Declaration

[Parent specification](../spec.md)

> [!CAUTION]
> **CRITICAL DIRECTIVE: DO NOT REUSE LEGACY GUILE/HUGO PROTOTYPE CODE OR METHODS**
> All previous prototype methods from the Guile/Hugo phase (`presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, letter-splicing in `name_plate.py`, and `is_guile()` in `src/kof2003_hooks.c`) are **officially deprecated and strictly BANNED** (see [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md) and ADR 0005).
>
> **Strict Bans for this Ticket:**
> 1. **DO NOT copy patterns from `presentation_assets.py`**: Do NOT use `80×96` px dialogue face crops, cursor tiles, or colliding palette formula `28 + 2·ID`.
> 2. **DO NOT splice letters from other fighters' plates**: Use the declared KOF 2003 Name Alphabet from Ticket 03.
> 3. **DO NOT use Template Fighter logic, Ash Crimson wrappers, or tag-sniffing hooks**.
>
> All assets must be implemented cleanly from scratch using:
> - True SVC selection grid icon from tilemap `$2AFCA0` (TL `$0C203`, TR `$0C20F`, BL `$0C204`, BR `$0C210`, palette `$26C4`; owner-confirmed correction recorded below).
> - SVC post-match victory illustration Table 40 (`$071418`, Pair 3, L1 `15×8` at `$3ED75A`, L2 `9×8` at `$3ED772`, `dx = +55` px).
> - Verified free palette slots: `230` (grid cell), `142`/`143` (portrait), `151` (team icon), `118`/`119` (order strip).
> - The relocated Group `$2C` directory and lookup tables from Ticket 02.
>
> _PT-BR: **DIRETRIZ CRÍTICA: NÃO REUTILIZAR CÓDIGO OU MÉTODOS DO PROTÓTIPO LEGADO DE GUILE/HUGO**_
> _Todos os métodos de protótipo da fase anterior de Guile/Hugo (`presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, `name_plate.py` recorte e ganchos em C) estão **oficialmente descontinuados e terminantemente BANIDOS** (ver [docs/legacy/guile-hugo-prototypes-archival.md](../../../legacy/guile-hugo-prototypes-archival.md) e ADR 0005). Proibido usar moldes, fórmulas antigas de paleta (`28 + 2·ID`), recortes de diálogo ou de placas. Toda a implementação do Dhalsim deve ser feita do zero com os ativos autênticos catalogados na spec._

## What to build

Implement the complete selection presentation assets for Dhalsim (Slot `$31`, SVC Table 20) using parameterized tooling (`--id 0x31`):
1. Center grid `24×16` px thumbnail in `BACK DIR` `$012F52` (sub-ID 3 map `$13`, column 1 of Row 11) using a head crop of standing idle Frame 0, 2 Added Space tiles, and free palette slot `230` in `$060DEA`.
2. Large selection portrait (`7×8` tiles, `112×128` px) and order-select strip (`2×7` tiles, `32×112` px) cropped from SVC Table 40 (`Cols 3..9` L1, `Cols 0..6` L2 with `dx = +55` px shift packing into Added Space), using default A/C illustration palettes mapped to free slots `142`/`143` in `$060DEA` and `118`/`119` in `$060FEA`.
3. Picked team-slot icon (`32×32` px) from SVC tilemap `$2AFCA0` (TL `$0C203`, TR `$0C20F`, BL `$0C204`, BR `$0C210`, palette `$26C4`) positioned in `3×2`-tile team boxes (`Y = 160`) using free palette slot `151` in `$060DEA`.
4. Selection name label `DHALSIM` mapped via the Group `$2C` lookup table.
5. Create Dhalsim's centralized Fighter Declaration at `docs/fighters/dhalsim.md` recording all selection stage parameters.

_PT-BR: Implementar os ativos completos de apresentação de seleção para o Dhalsim (Slot `$31`, Tabela 20 do SVC) usando ferramentas parametrizadas (`--id 0x31`): miniatura `24×16` px na grade central (mapa `$13` de `BACK DIR`, coluna 1 da Linha 11) com recorte da cabeça da pose parada, 2 tiles no Espaço acrescentado e paleta livre `230` em `$060DEA`; retrato grande `7×8` e faixa de ordem `2×7` recortados da Tabela 40 do SVC com compactação sub-tile `dx = +55` px no Espaço acrescentado e paletas livres `142`/`143` em `$060DEA` e `118`/`119` em `$060FEA`; ícone de time `32×32` px do tilemap `$2AFCA0` do SVC na caixa `3×2` com paleta livre `151` em `$060DEA`; etiqueta de nome `DHALSIM`; e criação da Declaração do lutador em `docs/fighters/dhalsim.md`._

## Blocked by

- [01 Selection grid layout, navigation bounds and boss shift](01-selection-grid-and-navigation.md)
- [02 Group $2C lookup tables and relocated banked directory](02-group-2c-lookup-tables.md)
- [03 KOF 2003 Name Alphabet and hyphen glyph generator](03-name-alphabet-and-hyphen.md)

## Acceptance criteria

- [x] Row 11 col 1 displays Dhalsim's `24×16` px thumbnail with 1 px colour-15 border and palette `230`.
- [x] Hovering over Slot `$31` displays Dhalsim's `112×128` px victory-cropped portrait on P1 and P2 without layer tearing or distortion.
- [x] Name label `DHALSIM` displays at `X = 12, Y = 145` (palette 19).
- [x] Picking Slot `$31` displays Dhalsim's genuine `32×32` px SVC icon in team boxes `1/2/3` with palette `151`.
- [x] Order Select displays Dhalsim's `32×112` px order strip with palettes `118`/`119`.
- [x] Fighter Declaration initiated at `docs/fighters/dhalsim.md` detailing tiles, crop offsets, and palette entries.
- [x] Pytest unit test battery passes for Dhalsim's selection ROM assets and tool idempotence.

_PT-BR:_

- _[x] Linha 11 col 1 exibe a miniatura `24×16` px do Dhalsim com borda de 1 px na cor 15 e paleta `230`._
- _[x] Posicionar o cursor no Slot `$31` exibe o retrato `112×128` px do Dhalsim em P1 e P2 sem rasgos na sobreposição das camadas._
- _[x] Rótulo de nome `DHALSIM` aparece em `X = 12, Y = 145` (paleta 19)._
- _[x] Escolher o Slot `$31` exibe o ícone genuíno `32×32` px do SVC nas caixas `1/2/3` com a paleta `151`._
- _[x] Tela de ordem exibe a faixa de `32×112` px do Dhalsim com as paletas `118`/`119`._
- _[x] Declaração do lutador iniciada em `docs/fighters/dhalsim.md` com tiles, janelas de recorte e paletas._
- _[x] Bateria de testes pytest passa conferindo os ativos de seleção do Dhalsim na ROM e a idempotência da ferramenta._

## Implementation record — 2026-11-24

Claimed by `codex-dhalsim`. Clean implementation: `tools/kof2003/import_slot/selection_dhalsim.py`, using the new shared `selection_source.py`; declaration: [Dhalsim](../../../fighters/dhalsim.md). No archived prototype module or method was reused.

**Owner-approved source correction:** the originally prescribed icon tiles `$0C201/$0C202/$0C20D/$0C20E`, palette `$26C2`, depict **Chun-Li**, not Dhalsim. Decoding all twelve Capcom icons and matching them to MAME `svc` frame 640 and its VRAM log identifies Dhalsim at screen `X=240,Y=88`, VRAM columns 194/195, palette `$D4`: TL `$0C203`, TR `$0C20F`, BL `$0C204`, BR `$0C210`, ROM palette `$26C4` at `$5AFDB8`. Source tilemap `$2AFCA0` is four columns of thirteen four-byte entries without a dimensions header. Tilemap offsets in TL/TR/BL/BR order are `$2AFCB4/$2AFCE8/$2AFCB8/$2AFCEC`.

Cause: the earlier research assigned character identities by roster order, without verifying the face drawn by each icon. Lesson: verify tilemap position, loaded palette and screenshot identity together; a valid tile address alone does not establish character identity. The owner explicitly authorized correcting proven source mismatches on 2026-11-24. Only addresses, counts and algorithms are recorded in git.

The agent's first montage interpretation also misidentified Sagat (`$0C21D/$26C7`, eyepatch) as Dhalsim. The owner corrected it before commit with `$0C203/$26C4`, verified against Dhalsim's red forehead markings and the Table 40 face. Production parameters and tests now use that owner-confirmed identity. This correction is retained so future sessions do not revive the intermediate wrong mapping.

Private proof: `private/work/guile-adelheid-slot/05-guile-svc-inventory/runs/sel/f00640.png` and `sprites.tsv`; fresh complete icon montage, corrected Dhalsim icon and extraction previews under `private/work/special-ops-selection/dhalsim/`. The declaration records all crop coordinates and source palettes, including idle head window `(29,14,22,14)` and Table 40 sub-tile remainder `7`.

TDD: the new module initially failed import; its first real-ROM test then exposed an empty idle canvas in the shared extractor, fixed by constructing a real luminance transparency mask. A second red test rejected the wrongly attributed icon palette before the source correction. `python -m pytest tools/kof2003/import_slot/tests/test_selection_dhalsim.py -q` passes **4 real-ROM tests**, covering the bordered head crop, genuine icon, held illustration alignment, source palettes and repeatable extraction. `py_compile` passes. Final per-ID CLI installation/idempotence and candidate P1/P2/team/order screenshots must still be recorded before closing visual acceptance criteria.

_PT-BR: Claim de `codex-dhalsim`. Implementação limpa em `selection_dhalsim.py`, extração compartilhada nova em `selection_source.py` e [Declaração do Dhalsim](../../../fighters/dhalsim.md). Nenhum método arquivado foi reutilizado._

_O dono autorizou corrigir os dados de origem comprovadamente errados: os tiles e paleta originalmente atribuídos ao Dhalsim desenham Chun-Li. O ícone real usa TL `$0C203`, TR `$0C20F`, BL `$0C204`, BR `$0C210`, paleta ROM `$26C4` em `$5AFDB8`, conforme ROM, captura MAME no quadro 640 e log de VRAM. O erro veio de atribuir nomes pela ordem do elenco sem conferir o rosto renderizado. O aprendizado é cruzar posição no mapa, paleta carregada e identidade visual._

_As evidências privadas estão nos caminhos acima; nenhum conteúdo protegido foi versionado. TDD detectou primeiro o módulo ausente, depois a máscara que deixava a cabeça invisível e a paleta de ícone incorreta. Os quatro testes de ROM real estão verdes, cobrindo miniatura com borda, ícone correto, alinhamento da ilustração, paletas e repetibilidade. Ainda faltam registrar a instalação CLI com `--id 0x31`/idempotência e as capturas P1/P2/time/ordem do candidato antes de encerrar os critérios visuais._

_O agente também confundiu inicialmente Sagat (`$0C21D/$26C7`, tapa-olho) com Dhalsim ao ler a montagem. O dono corrigiu antes do commit com `$0C203/$26C4`, conferido pelas marcas vermelhas na testa e pelo rosto da Tabela 40. Perfil e testes usam a identidade confirmada pelo dono; o registro evita ressuscitar o mapeamento intermediário errado._

CLI follow-up: **5 tests pass**, including subprocess execution of the shared installer with `--id 0x31` against real owner-supplied KOF/SVC binaries. The resulting Character Select palette slot `151` resolves to the source palette at `$5AFDB8`. Reinstalling from the first output program and Added Space yields identical SHA-256 for `program.bin`, `added-sprites.bin` and `metadata.json`. The complete source-art comparison is private: `private/work/special-ops-selection/dhalsim/trio-source-comparison.png`. Candidate runtime visual acceptance remains open.

_PT-BR: **5 testes passam**, incluindo subprocesso real do instalador com `--id 0x31`. A paleta `151` do programa gerado aponta para a paleta doadora em `$5AFDB8`. Reinstalar sobre o programa e Espaço acrescentado gerados produz hashes idênticos dos três arquivos de saída. A comparação completa da arte do trio fica no caminho privado acima; a aceitação visual no candidato ainda está aberta._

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

T / E / R / I: **5 / ? / ≥2 / 1**. See the [central ledger](../../../playbooks/stage-counts.md)
for sources, shared attribution and historical unknowns. Shared alphabet/installer
and theme/runner cases are counted once: 18 shared + 14 fighter cases = 32.
The round retains E≥4 shared corrections, R≥2 distinct owner events and three
recorded all-box coverage inferences. Ticket 07 approval does not by itself
provide the missing per-position stills. This consolidation changes no ROMs.

_PT-BR: T / E / R / I: **5 / ? / ≥2 / 1**. Fontes, atribuição compartilhada e lacunas
históricas estão na tabela central. São 18 casos compartilhados e 14 próprios,
32 no total. A rodada mantém E≥4 correções compartilhadas, R≥2 eventos distintos
e três inferências de cobertura das caixas. Aprovação do ticket 07 sozinha não
fornece os prints por posição que faltam. Esta consolidação não altera ROMs._
