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
