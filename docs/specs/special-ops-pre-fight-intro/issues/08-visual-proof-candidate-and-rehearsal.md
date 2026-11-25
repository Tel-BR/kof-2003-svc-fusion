---
title: "Automated visual proof battery, candidate build and Rehearsal shortcut"
triage: ready-for-human
---

# 08 Automated visual proof battery, candidate build and Rehearsal shortcut

[Parent specification](../spec.md)

> [!CAUTION]
> **ARCHITECTURE DIRECTIVE: CLEAN CANDIDATE AND REHEARSAL VERIFICATION**
> All intro candidate builds must reside under `private/` and be linked to the root `Jogar-Ensaio.cmd` shortcut. Visual proof screenshots must show authentic frames, correct name plates, and leader icons without corruption or borrowed graphics.

## What to build

Consolidate the complete pre-fight & intro candidate build under `private/work/special-ops-trio/cand-intro/`. Implement the automated Lua headless MAME/native player screenshot runner capturing 3 owner proof PNGs: (1) Order Select showing leader badge assignment for the trio, (2) in-match HUD showing fix-layer name plates and leader icon, and (3) round intro opening pose for Guile, Dhalsim, and Chun-Li. Repoint the repository root shortcut `Jogar-Ensaio.cmd` to the new candidate launcher for owner interactive gameplay verification.

_PT-BR: Consolidar o build completo do candidato de pré-luta e intro em `private/work/special-ops-trio/cand-intro/`. Implementar o executor automatizado de capturas de tela no MAME/player nativo via script Lua gerando os 3 prints em PNG de prova do dono: (1) Seleção de Ordem com insígnia de líder no trio, (2) placar da luta com placas de nome na camada fixa e ícone de líder, e (3) poses iniciais de abertura de intro de Guile, Dhalsim e Chun-Li. Repontar o atalho da raiz `Jogar-Ensaio.cmd` para o lançador do novo candidato para verificação jogável interativa pelo dono._

## Blocked by

- [02 Match HUD fix-layer name plates and leader indicator (S1 ROM)](02-match-hud-name-plates-and-leader-indicator.md)
- [07 Announcer synchronization and neutral combat state transition ($0C0 -> $000)](07-announcer-sync-and-neutral-transition.md)

## Acceptance criteria

- [ ] Complete deterministic pre-fight & intro candidate built under `private/work/special-ops-trio/cand-intro/`.
- [ ] Automated Lua capture script executes headless and outputs 3 verified PNG screenshots:
  1. `order-select-leader.png`: Order Select displaying Guile, Dhalsim, and Chun-Li with the native leader badge.
  2. `match-hud-plates.png`: In-match HUD displaying `GUILE`, `DHALSIM`, and `CHUN-LI` fix-layer name plates with leader indicator.
  3. `round-intro-poses.png`: Initial intro animation frames captured during State `$0C0`.
- [ ] Root shortcut `Jogar-Ensaio.cmd` repointed to the new candidate launcher script.
- [ ] Launching `Jogar-Ensaio.cmd` successfully opens the candidate with working intros, voice lines, and transition to neutral combat.

_PT-BR:_

- _[ ] Candidato de pré-luta e intro completo e determinístico compilado em `private/work/special-ops-trio/cand-intro/`._
- _[ ] Script Lua automatizado roda em modo headless e gera os 3 prints em PNG de prova:_
  _1. `order-select-leader.png`: Seleção de Ordem exibindo Guile, Dhalsim e Chun-Li com a insígnia nativa de líder._
  _2. `match-hud-plates.png`: Placar da luta exibindo as placas de nome na camada fixa de `GUILE`, `DHALSIM` e `CHUN-LI` com o indicador de líder._
  _3. `round-intro-poses.png`: Quadros iniciais da animação de introdução capturados durante o Estado `$0C0`._
- _[ ] Atalho na raiz `Jogar-Ensaio.cmd` repontado para o script lançador do novo candidato._
- _[ ] Executar `Jogar-Ensaio.cmd` abre com sucesso o candidato com intros funcionais, falas de voz e transição para o combate neutro._
