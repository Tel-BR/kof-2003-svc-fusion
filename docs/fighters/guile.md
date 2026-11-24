# Guile â€” Fighter Declaration

## Selection stage

Slot `$30` identifies Guile. This declaration covers selection only; it does not
install combat states or inherit an original fighter. The clean source profile is
`tools/kof2003/import_slot/selection_guile.py`; the shared decoder is
`selection_source.py`. ADR 0005 and the prototype archival ban apply.

| Asset | Authentic donor and crop | Destination |
|---|---|---|
| Grid thumbnail | SVC Table 19, standing animation 0, first displayed frame; canvas `80Ã—112`, head window `(22,20,22,14)` | `24Ã—16`, 1 px colour-15 border, selection palette `229`, Row 11 col 0 |
| Portrait L1 | SVC Table 40, `$3ED69C`, `13Ã—8`; crop x `48..159`, y `0..127` | `7Ã—8`, selection palette `140` |
| Portrait L2 | SVC Table 40, `$3ED738`, `9Ã—6`; source origin x `+50`, y `0`; shared crop x `48..159` | `7Ã—8`, selection palette `141`, exact 2 px leading gap |
| Order L1/L2 | Same illustrations; shared crop x `64..95`, y `0..111`, retaining L2 origin x `+50` | `2Ã—7` per layer, order palettes `116`/`117` |
| Picked icon | SVC tilemap `$2AFCA0`, TL `$0C219`, TR `$0C225`, BL `$0C21A`, BR `$0C226` | `32Ã—32`, selection palette `150`; first column empty in `3Ã—2` team box |
| Name | KOF 2003 declared Name Alphabet, text `GUILE` | `7Ã—1`, palette `19`, P1 x `12`, y `145`; native P2 mirroring |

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

## DeclaraÃ§Ã£o do lutador â€” etapa de seleÃ§Ã£o

O slot `$30` identifica Guile. Esta declaraÃ§Ã£o cobre somente a seleÃ§Ã£o, sem
instalar estados de luta nem herdar outro personagem. O perfil limpo fica em
`selection_guile.py`, e a decodificaÃ§Ã£o compartilhada em `selection_source.py`.
Valem a ADR 0005 e a proibiÃ§Ã£o dos mÃ©todos do protÃ³tipo arquivado.

A miniatura usa o primeiro quadro parado da Tabela 19 do SVC, janela de cabeÃ§a
`(22,20,22,14)` no canvas `80Ã—112`, borda de 1 px na cor 15 e paleta `229`.
O retrato vem das duas camadas da Tabela 40 em `$3ED69C` e `$3ED738`, com recorte
comum x `48..159` e origem real da segunda camada em `+50` px, preservando o
intervalo inicial de 2 px. A faixa usa x `64..95` e altura de 112 px, mantendo
os fragmentos de colunas das duas camadas. Paletas: `140`/`141` para o retrato e
`116`/`117` para a faixa. O Ã­cone verdadeiro mede `32Ã—32`, usa paleta `150` e os
quatro tiles da tabela acima em ordem de leitura. O nome `GUILE` vem do Alfabeto
de Nomes declarado, mede `112Ã—16` e usa paleta `19` em x `12`, y `145`.

Sem deduplicaÃ§Ã£o, sÃ£o 153 tiles incluindo o nome, 4 paletas distintas de 32 bytes,
zero pÃ¡ginas de VROM e zero linhas M1. Todos os dados derivados permanecem em
`private/`. Os testes passaram contra as ROMs reais e verificam extraÃ§Ã£o,
alinhamento e determinismo. As prÃ©vias privadas sÃ£o diagnÃ³sticos da extraÃ§Ã£o;
a aceitaÃ§Ã£o visual ainda exige as capturas do jogo de P1/P2, caixas 1/2/3 e
seleÃ§Ã£o de ordem do ticket 07.
