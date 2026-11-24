---
title: "Group $2C lookup tables and relocated banked directory"
triage: ready-for-agent
---

# 02 Group $2C lookup tables and relocated banked directory

[Parent specification](../spec.md)

> [!CAUTION]
> **ARCHITECTURE DIRECTIVE: ELIMINATE PROTOTYPE FORMULA COLLISIONS**
> The prototype approach in `presentation_assets.py` used linear `ID + offset` additions that collided with native animations (e.g. portraits colliding with team icons). This ticket permanently replaces that legacy method with four 64-entry word lookup tables and banked directory space (`>= 512`). Do NOT reuse any formula from `presentation_assets.py`. See [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md).

## What to build

Replace the hardcoded `ID + offset` lookups across native selection subroutines with four 64-entry word lookup tables (name labels, large portraits, picked team-slot icons, and order-select strips). Map original fighters (`$00`–`$24`) to their native animation indices, while mapping imported IDs (`$30`–`$3E`) to new entries (`>= 512`) in a relocated Group `$2C` directory placed in free banked ROM space (`$716FB8`–`$8FFFFF`), safely within the 1,024-entry limit. This permanently eliminates Group `$2C` animation collisions.

_PT-BR: Substituir as buscas diretas por `ID + deslocamento` nas rotinas nativas de seleção por quatro tabelas de busca de 64 words (nomes, retratos grandes, ícones de time e faixas de ordem). Mapear lutadores originais (`$00`–`$24`) para seus índices de animação nativos e mapear IDs importados (`$30`–`$3E`) para novas entradas (`>= 512`) num diretório do Grupo `$2C` realocado em espaço bancado livre na ROM (`$716FB8`–`$8FFFFF`), respeitando o teto de 1.024 entradas. Isso elimina permanentemente as colisões no Grupo `$2C`._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [ ] Four 64-entry word lookup tables installed at dedicated ROM addresses:
  1. Name label lookup table.
  2. Large portrait lookup table.
  3. Picked team-slot icon lookup table.
  4. Order-select strip lookup table.
- [ ] For IDs `$00`–`$24`, lookup tables return their native original animation indices.
- [ ] For IDs `$30`–`$3E`, lookup tables return animation indices `>= 512` pointing into the relocated banked directory.
- [ ] Seven native subroutine call sites updated to read via the lookup tables instead of direct additions.
- [ ] Pytest unit test battery passes verifying that original fighter lookups match 100% of native indexes and imported IDs resolve to valid banked targets.

_PT-BR:_

- _[ ] Quatro tabelas de busca de 64 words instaladas em endereços dedicados da ROM:_
  _1. Tabela de busca de nomes._
  _2. Tabela de busca de retratos grandes._
  _3. Tabela de busca de ícones de time._
  _4. Tabela de busca de faixas de ordem._
- _[ ] Para os IDs `$00`–`$24`, as tabelas retornam seus índices de animação originais._
- _[ ] Para os IDs `$30`–`$3E`, as tabelas retornam índices `>= 512` apontando para o diretório bancado realocado._
- _[ ] Sete pontos de chamada nas rotinas nativas atualizados para ler através das tabelas de busca em vez de somas diretas._
- _[ ] Bateria de testes pytest passa conferindo que os lutadores originais mantêm 100% dos índices nativos e que os IDs importados resolvem para alvos bancados válidos._
