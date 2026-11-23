---
id: "05"
title: "Whether any KOF 2003 sound reader touches the V pages Route B would reclaim"
label: wayfinder:research
mode: AFK
status: closed
assignee: claude-research
blocked_by: []
research: research/05-route-b-pages-unread:docs/wayfinder/special-ops-trio/research/05-route-b-pages-unread.md
---

# 05 Whether any KOF 2003 sound reader touches the V pages Route B would reclaim

## Question

Route B reclaims the 6,441 KOF 2003 V pages that no descriptor points to (1,648,896 bytes, 65 runs; research 32 of the guile-adelheid map). Research 32 marks 6,235 of them as dead only by inference. Do the M1 driver's sample readers, and any other path, ever start or continue a sample inside those pages? Prove it the way guile-adelheid spec ticket 09 proved the free tail: every reader bounded, with addresses and counts, plus which runs are safe and which are not.

_PT-BR:_

## Pergunta

A Rota B reaproveita as 6.441 páginas da V do KOF 2003 para as quais nenhum descritor aponta (1.648.896 bytes, 65 trechos; pesquisa 32 do mapa guile-adelheid). A pesquisa 32 marca 6.235 delas como mortas só por inferência. Os leitores de amostra do driver do M1, ou qualquer outro caminho, iniciam ou continuam uma amostra dentro dessas páginas? Provar como o ticket 09 da spec guile-adelheid provou a cauda livre: todo leitor limitado, com endereços e contagens, e quais trechos são seguros e quais não.

## Resolution

Findings: `git show research/05-route-b-pages-unread:docs/wayfinder/special-ops-trio/research/05-route-b-pages-unread.md` (commit `b827273`).

- **Yes: almost all of the Route B pages are played.** The M1 driver has a tenth sample table that research 25, research 32 and spec ticket 09 never read: group 8, 240 records of 11 bytes at M1 `$6AAC`, played by the reader at `$0296`. Its 229 non-empty records are all enabled in the validity map and are 229 distinct ranges covering 6,172 of the 6,441 "unreferenced" pages, filling 58 of the 65 runs completely. VERIFIED statically, and in MAME: 25 minutes of attract mode played 59 distinct group-8 samples from 29 of those runs; all 436 distinct key-ons matched a table record.
- **Unsafe:** 58 runs, 6,172 pages, 1,580,032 bytes.
- **Safe under condition S:** 7 runs, 269 pages, 68,864 bytes, one of them the ticket 09 tail (already holding Guile's two attack voices). **New room beyond the tail:** 6 runs, 205 pages, 52,480 bytes; largest run 58 pages (14,848 bytes).
- Research 32's Route B capacity and route E's window-swap sizes no longer hold.
- **Unverified (condition S):** that no sound sequence uses an invalid index; the worst case is 17 disabled ADPCM-B rows whose range is the whole V, read by the sequencer without the validity check. Ticket 09's tail proof rests on the same unstated condition. The BIOS SM1 writes ADPCM page registers and was not decoded (it played nothing during boot and attract). What the 229 group-8 sounds are, and which 68000 requests reach them, is open. The MAME run covered boot and attract only.

_PT-BR: Sim, quase todas as páginas da Rota B são tocadas. O driver do M1 tem uma décima tabela (grupo 8, 240 registros em `$6AAC`, leitor em `$0296`) que nenhuma pesquisa anterior leu; ela cobre 6.172 das 6.441 páginas, e o MAME tocou 59 dessas amostras no modo de demonstração. Sobram 269 páginas seguras sob uma condição ainda não provada (7 trechos, incluindo a cauda do ticket 09), das quais só 205 páginas (52.480 bytes) são espaço novo. A capacidade da Rota B da pesquisa 32 não vale mais._
