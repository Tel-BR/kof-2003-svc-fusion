---
title: "Group $2C lookup tables and relocated banked directory"
triage: ready-for-agent
status: closed
assignee: codex
touches: [rehearsal, program-rom, import-tools]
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

- [x] Four 64-entry word lookup tables installed at dedicated ROM addresses:
  1. Name label lookup table.
  2. Large portrait lookup table.
  3. Picked team-slot icon lookup table.
  4. Order-select strip lookup table.
- [x] For IDs `$00`–`$24`, lookup tables return their native original animation indices.
- [x] For IDs `$30`–`$3E`, lookup tables return animation indices `>= 512` pointing into the relocated banked directory.
- [x] All four native animation selectors route through the lookup tables. See the address audit below.
- [x] Pytest verifies every original fighter lookup and every reserved import animation target.

_PT-BR:_

- _[x] Quatro tabelas de busca de 64 words instaladas em endereços dedicados da ROM:_
  _1. Tabela de busca de nomes._
  _2. Tabela de busca de retratos grandes._
  _3. Tabela de busca de ícones de time._
  _4. Tabela de busca de faixas de ordem._
- _[x] Para os IDs `$00`–`$24`, as tabelas retornam seus índices de animação originais._
- _[x] Para os IDs `$30`–`$3E`, as tabelas retornam índices `>= 512` apontando para o diretório bancado realocado._
- _[x] As quatro rotinas nativas de escolha de animação consultam as tabelas. Veja a conferência de endereços abaixo._
- _[x] O pytest confere cada índice original e cada destino de animação reservado para importação._

## Resolution (2026-11-30)

The stock program has four fighter-ID-to-animation additions for these assets.
Name at `$009068` reads `$054800`, portrait at `$00914A` reads `$054880`,
picked icon at `$009270` reads `$054900`, and order strip at `$009E04` reads
`$054980`. The earlier count of seven included three RAM index calculations
using `$130`. The acceptance criterion now reflects the four animation sites.
[Address audit](../verification.md#spec)

The relocated frame directory at `$721000` and step directory at `$730000`
have 1,024 entries each. The installer preserves all 512 native steps and
585 native frames, plus the original action mapping. The 15 reserved IDs have
60 distinct actions in `$200`–`$23B`. Vacant actions resolve to the held blank
step at `$733FF4` and its blank frame at `$727FF6`. A fighter install reads
its actions from the same four tables. Reapplying the shared installer to a V1
image fills vacant targets and keeps the steps already installed for the trio.

Local ROM tests verified all 148 original lookups. Tests with invented data
checked all 60 reserved actions, the V1 upgrade and rejection of corrupt bank
references. The private `cand-intro-group-2c` build matched six baseline native
captures pixel for pixel across selection, ordering, HUD and intros.
`Jogar-Ensaio.cmd -Smoke` started that candidate and exited successfully.

_PT-BR: O programa original tem quatro pontos que somam o ID do lutador para
escolher essas animações. Nome em `$009068` consulta `$054800`, retrato em
`$00914A` consulta `$054880`, ícone em `$009270` consulta `$054900` e faixa
de ordem em `$009E04` consulta `$054980`. A contagem anterior de sete incluía
três cálculos de índice em RAM com `$130`. O critério foi corrigido para
refletir os quatro endereços._ [Conferência de endereços](../verification.md#spec)

_Os diretórios realocados de quadros em `$721000` e de passos em `$730000`
têm 1.024 entradas cada. A instalação preserva os 512 passos, os 585 quadros
e o mapeamento de ações originais. Os 15 IDs reservados têm 60 ações distintas
entre `$200` e `$23B`. Até receber arte, cada ação aponta para um passo vazio
sustentado em `$733FF4` e seu quadro vazio em `$727FF6`. A instalação por
lutador lê os índices das mesmas quatro tabelas. Ao reaplicar o instalador a
uma imagem V1, ele preenche os destinos vazios e preserva os passos do trio._

_Os testes com a ROM local conferiram as 148 buscas originais. Os testes com
dados inventados verificaram as 60 ações reservadas, a atualização a partir
de V1 e a rejeição de referências bancadas inválidas. As seis capturas do
candidato privado `cand-intro-group-2c` coincidiram pixel por pixel com as de
referência na seleção, na ordem, no HUD e nas intros. O atalho
`Jogar-Ensaio.cmd -Smoke` iniciou esse candidato e terminou com sucesso._
