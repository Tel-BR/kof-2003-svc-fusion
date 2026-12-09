---
id: "15"
title: "Decide what the Preparer does if the port or toolkit source disappears"
label: wayfinder:grilling
mode: HITL
status: open
assignee:
blocked_by: []
research:
---

# 15 Decide what the Preparer does if the port or toolkit source disappears

## Question

[ADR 0011](../../../adr/0011-first-release-is-a-local-preparer-for-windows.md) says the Preparer keeps no copies of upstream pieces and stops if a pinned source disappears. [Research the pinned portable tools and downloads](09-pinned-portable-tools-and-downloads.md) found that this risk is low for the build tools and Python, but **high** for two sources: the KOF 2003 port (`omegakatana92/The-King-of-Fighters-2003`, commit `196b3f8e…` and its `v0.1.0` zip) and the adapted `neogeorecomp/` toolkit (`omegakatana92/Samurai-Shodown-Recomp`, commit `c745e972…`). Both are single personal repositories with no forks; there is no known second copy of the adapted toolkit, and the MIT upstream is not a drop-in replacement. If either goes, every Prepared Build stops being buildable.

Put to the owner, with causes and consequences in plain language:

- **Keep ADR 0011 as is:** stop with a clear message ("file gone" distinct from "file changed") and wait for upstream or a new Preparer release. Cost: the release can die overnight for reasons outside the project.
- **A fallback copy kept by the owner, private:** not published, used only to re-pin if upstream vanishes. Cost: a private copy to keep; nothing changes for users until a new pin is published.
- **A public fallback (a fork or a mirror the Preparer may fall back to):** licensing side from [Research license and notice obligations](02-third-party-license-and-notice-obligations.md): the port and the toolkit's host repository are PolyForm Noncommercial (redistribution for noncommercial use with the terms and the Required Notice lines), only `neogeorecomp/` is MIT. Cost: the project becomes a redistributor, and ADR 0011's "no copies" changes.
- **Whether the answer amends ADR 0011.**

No game data anywhere.

### Português (Brasil)

A [ADR 0011](../../../adr/0011-first-release-is-a-local-preparer-for-windows.md) diz que o preparador não guarda cópias das peças de terceiros e para se uma fonte fixa sumir. A [pesquisa 09](09-pinned-portable-tools-and-downloads.md) achou que esse risco é baixo para as ferramentas de build e o Python, mas **alto** para duas fontes: o port de KOF 2003 e o toolkit `neogeorecomp/` adaptado. As duas são repositórios pessoais sem forks; não se conhece segunda cópia do toolkit adaptado, e o original MIT não serve no lugar. Se uma delas sumir, nenhum Build preparado consegue mais ser montado.

Pôr ao dono, com causas e consequências em linguagem simples: manter a ADR 0011 como está (parar com mensagem clara e esperar); uma cópia reserva particular do dono, não publicada, só para refixar; ou uma reserva pública (fork ou espelho), o que torna o projeto redistribuidor de código PolyForm (só para uso não comercial, com o texto e as linhas `Required Notice:`), e se a resposta muda a ADR 0011.

Nenhum dado de jogo.
