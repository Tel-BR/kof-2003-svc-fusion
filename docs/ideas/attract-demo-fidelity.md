# Attract / demo fight fidelity — owner priority (2026-11-25)

_Not yet specified. Owner priority: **HIGHEST**. Route via `/wayfinder` → `/to-spec` → `/to-tickets` before implementation. Recorded from the owner's playtest of `Jogar-Ensaio.cmd` (candidate `cand-selection`)._

## Observation (owner playtest)

- Boot → memory-card screen ("CARREGANDO DADOS DO MEMORY CARD. NÃO DESLIGUE O SISTEMA." / "ACESSANDO MEMORY CARD") → an **opening video** right after it, where a sound fires. The owner flags this sound as a **diagnostic clue, NOT a priority**.
- Character-select screen sounds are audible, and a **demo fight (attract mode) almost starts**.

## Requirement (owner, highest priority)

The attract **demo fight must render exactly as it does in the original game** (picture and sound). This is the top priority to work perfectly. The opening-video sound is secondary/diagnostic only.

## Open questions / hypotheses

1. Does the demo fight complete and render correctly in `cand-selection`, or diverge / stall / crash? At which frame or scene?
2. Is any divergence caused by the **selection-stage patches** in the `cand-selection` ROM perturbing attract, or by the **native player runtime** (boot / attract path)? Compare against a stock reference build.
3. The opening-video sound after the memory-card screen: which sample / 68000 request fires it? Useful diagnostic for the audio path (and for Condition S / group-8 safety).

## Pointers

- Research 05 (`git show research/05-route-b-pages-unread:docs/wayfinder/special-ops-trio/research/05-route-b-pages-unread.md`): a 25-min MAME attract run played 59 distinct group-8 samples from 29 runs; Condition S unproven; `adpcm_log.lua` key-on method.
- [graphics-set-growth spec](../specs/graphics-set-growth/spec.md): headless native-player capture seam covering boot, attract, selection and fight; reference-vs-build capture comparison by hash.
- [research-id30-table-reads](../specs/first-svc-character-import/research-id30-table-reads.md): attract logs (39,300 frames).
- Candidate + launcher: `private/work/special-ops-trio/cand-selection/` (`Jogar-Ensaio.ps1`, `-Smoke` = headless/mute/30 frames); root `Jogar-Ensaio.cmd`.

---

# Fidelidade do attract / luta de demonstração — prioridade do dono (25/11/2026)

_Ainda não especificado. Prioridade do dono: **MÁXIMA**. Rotear via `/wayfinder` → `/to-spec` → `/to-tickets` antes de implementar. Registrado do teste jogável do dono com `Jogar-Ensaio.cmd` (candidato `cand-selection`)._

## Observação (teste jogável do dono)

- Boot → tela de memory card ("CARREGANDO DADOS DO MEMORY CARD. NÃO DESLIGUE O SISTEMA." / "ACESSANDO MEMORY CARD") → um **vídeo de abertura** logo depois, onde dispara um som. O dono marca esse som como **pista de diagnóstico, NÃO prioridade**.
- Ouvem-se sons da tela de seleção de personagens, e uma **luta de demonstração (attract) quase começa**.

## Requisito (dono, prioridade máxima)

A **luta de demonstração do attract deve renderizar exatamente como no jogo original** (imagem e som). É a prioridade máxima para funcionar perfeitamente. O som do vídeo de abertura é secundário/diagnóstico apenas.

## Perguntas abertas / hipóteses

1. A luta de demonstração completa e renderiza corretamente no `cand-selection`, ou diverge / trava / quebra? Em qual quadro ou cena?
2. A divergência vem dos **patches da etapa de seleção** na ROM do `cand-selection` perturbando o attract, ou do **runtime do player nativo** (caminho de boot / attract)? Comparar contra um build de referência stock.
3. O som do vídeo de abertura após a tela de memory card: qual amostra / pedido do 68000 o dispara? Diagnóstico útil para o caminho de áudio (e para a condição S / segurança do grupo 8).

## Ponteiros

- Pesquisa 05 (`git show research/05-route-b-pages-unread:docs/wayfinder/special-ops-trio/research/05-route-b-pages-unread.md`): execução MAME de 25 min em attract tocou 59 amostras distintas do grupo 8 em 29 trechos; condição S não provada; método de key-on `adpcm_log.lua`.
- [Spec graphics-set-growth](../specs/graphics-set-growth/spec.md): ponto de captura headless do player nativo cobrindo boot, attract, seleção e luta; comparação de capturas referência-vs-build por hash.
- [research-id30-table-reads](../specs/first-svc-character-import/research-id30-table-reads.md): logs de attract (39.300 quadros).
- Candidato + lançador: `private/work/special-ops-trio/cand-selection/` (`Jogar-Ensaio.ps1`, `-Smoke` = headless/mute/30 quadros); `Jogar-Ensaio.cmd` na raiz.
