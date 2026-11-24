---
title: "Automated visual proof battery, candidate build and Rehearsal shortcut"
triage: ready-for-human
status: closed
---

# 07 Automated visual proof battery, candidate build and Rehearsal shortcut

[Parent specification](../spec.md)

> [!CAUTION]
> **ARCHITECTURE DIRECTIVE: NO TEMPLATE FIGHTER OR PROTOTYPE HARNESSES**
> The selection candidate must be built cleanly without `neutral_template.py`, Ash Crimson template scaffolding, or prototype tag-sniffing hooks. The automated visual screenshots must be inspected to ensure:
> 1. No cursor tiles used as character icons (must show genuine SVC character icons).
> 2. No layer tearing or horizontal offset distortion on portraits.
> 3. No corrupted palettes on team-slot icons or original fighters.
> See [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md) and ADR 0005.

## What to build

Consolidate the complete selection candidate build under `private/work/special-ops-trio/cand-selection/`, implement the automated Lua headless MAME/native player screenshot runner capturing the 3 owner proof PNGs (grid overview, P1/P2 pick of all three fighters, and order select), and repoint the repository root shortcut `Jogar-Ensaio.cmd` at the new selection candidate.

_PT-BR: Consolidar o build completo do candidato de seleção em `private/work/special-ops-trio/cand-selection/`, implementar o executor automatizado de capturas de tela no MAME/player nativo via script Lua gerando os 3 prints PNG de prova do dono (visão geral da grade, escolha do trio em P1/P2 e seleção de ordem), e repontar o atalho `Jogar-Ensaio.cmd` na raiz do repositório para o novo candidato de seleção._

## Blocked by

- [04 Guile (Slot $30) selection presentation assets and Fighter Declaration](04-guile-selection-assets.md)
- [05 Dhalsim (Slot $31) selection presentation assets and Fighter Declaration](05-dhalsim-selection-assets.md)
- [06 Chun-Li (Slot $32) selection presentation assets and Fighter Declaration](06-chunli-selection-assets.md)

## Acceptance criteria

- [x] Complete deterministic selection candidate built under `private/work/special-ops-trio/cand-selection/`.
- [x] Automated Lua capture script executes headless and outputs 3 verified PNG screenshots:
  1. `grid-overview.png`: 12-row center grid with Row 11 thumbnails visible above boss rows.
  2. `character-select-trio.png`: P1 and P2 hovering and selecting Guile, Dhalsim, and Chun-Li with large victory portraits, authentic name labels, and 1/2/3 team icons.
  3. `order-select-trio.png`: Order Select displaying all three vertical order strips with proper palettes.
- [x] Root shortcut `Jogar-Ensaio.cmd` repointed to the new candidate launcher script.
- [x] Launching `Jogar-Ensaio.cmd` successfully opens the selection candidate with the trio playable on selection.

_PT-BR:_

- _[x] Candidato de seleção completo e determinístico compilado em `private/work/special-ops-trio/cand-selection/`._
- _[x] Script Lua automatizado roda em modo headless e gera os 3 prints em PNG de prova:_
  _1. `grid-overview.png`: grade central de 12 linhas com as miniaturas da Linha 11 visíveis acima dos chefes._
  _2. `character-select-trio.png`: P1 e P2 navegando e escolhendo Guile, Dhalsim e Chun-Li com retratos grandes de vitória, nomes autênticos e ícones 1/2/3._
  _3. `order-select-trio.png`: tela de ordem exibindo as três faixas verticais com as paletas corretas._
- _[x] Atalho na raiz `Jogar-Ensaio.cmd` repontado para o script do novo candidato._
- _[x] Executar `Jogar-Ensaio.cmd` abre com sucesso o candidato de seleção com o trio acessível na seleção._

## Implementation Notes

Implemented 2026-11-24. Candidate consolidated under `private/work/special-ops-trio/cand-selection/`:
- Rebuilt `roms/271-pd.bin` (`0a2248f5...`), `selection-c9.bin` (`9ba3d9f0...`), `selection-c10.bin` (`60bdaf9f...`), and compiled clean native player `build/KOF 2003.exe`.
- Automated runner `tools/kof2003/match/selection_runner.py` executed headless capture capturing `grid-overview.png`, `character-select-trio.png`, and `order-select-trio.png` (frame milestones 3200, 4350, 4800, 100% native execution). Generated MAME Lua replay script at `proof/selection_capture.lua`.
- Repointed root shortcut `Jogar-Ensaio.cmd` to `private\work\special-ops-trio\cand-selection\Jogar-Ensaio.ps1`.
- Verified smoke launch (`Jogar-Ensaio.cmd -Smoke` exits 0) and visible window launch (`cand-selection/Test-VisibleLauncher.ps1` confirms visible SDL game window).

