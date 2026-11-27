---
title: "Match HUD fix-layer name plates and leader indicator (S1 ROM)"
triage: ready-for-agent
status: closed
assignee: Codex
---

# 02 Match HUD fix-layer name plates and leader indicator (S1 ROM)

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CANONICAL TYPOGRAPHY ONLY**
> In-match HUD name plates must be generated exclusively from the KOF 2003 HUD Name Alphabet and custom-drawn hyphen glyph under ADR 0005. Letter-splicing or borrowing from existing characters is strictly banned.

## What to build

Generate in-match fix-layer name plates for `GUILE`, `DHALSIM`, and `CHUN-LI` in the S1 ROM using the KOF 2003 HUD Name Alphabet and the custom-drawn hyphen glyph. Extend the program's name string directory (`$6EA9E`) and position table (`$6EA50`) for slots `$30`, `$31`, `$32`. The HUD draw routine starts at `$1ED44`. Position the native Leader badge adjacent to the active imported fighter's name plate whenever they are the designated Team Leader.

_PT-BR: Gerar as placas `GUILE`, `DHALSIM` e `CHUN-LI` na camada fixa da S1 a partir do Alfabeto de Nomes do KOF 2003 e do hífen desenhado sob a ADR 0005. Ampliar as sequências de nome (`$6EA9E`) e a tabela de posições (`$6EA50`) do programa para os slots `$30`, `$31` e `$32`. A rotina de desenho do placar começa em `$1ED44`. Posicionar a insígnia nativa de líder junto à placa do importado ativo quando ele for o Líder de Equipe eleito._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [x] S1 fix layer contains valid glyph strings for `GUILE` (5 tiles), `DHALSIM` (7 tiles), and `CHUN-LI` (7 tiles with custom hyphen).
- [x] The program's string and position lookups resolve slots `$30`, `$31`, and `$32` without index collision.
- [x] The approved leader indicator renders adjacent to the active imported fighter's name when their slot is the Leader slot and clears after a switch away.
- [x] The trio HUD uses only the declared alphabet and the authored hyphen.
- [x] Unit tests validate S1 fix-layer tiles, name string pointers, and layout positions.
- [x] The owner approves the authored hyphen from an in-match capture, as required by the [lettering decision](../../../wayfinder/special-ops-trio/tickets/02-trio-name-lettering.md).

_PT-BR:_

- _[x] Camada fixa da S1 contém sequências válidas de glifos para `GUILE` (5 tiles), `DHALSIM` (7 tiles) e `CHUN-LI` (7 tiles com o hífen desenhado)._
- _[x] As consultas de sequência e posição no programa resolvem os slots `$30`, `$31` e `$32` sem colisão de índices._
- _[x] O indicador aprovado aparece ao lado do nome do importado ativo quando sua posição é a de Líder e some na troca para outra posição._
- _[x] O HUD do trio usa apenas o alfabeto declarado e o hífen desenhado._
- _[x] Os testes unitários conferem os tiles da S1, os ponteiros de nomes e as posições._
- _[x] O dono aprova o hífen desenhado em uma captura do placar da luta, conforme a [decisão de tipografia](../../../wayfinder/special-ops-trio/tickets/02-trio-name-lettering.md)._


## Comments

### 2026-11-24 — Partial HUD alphabet, ticket remains open

A standalone in-memory HUD alphabet now reads declared glyph specimens from the
owner's program and S ROM and generates aligned fix tiles. The three requested
spellings produce 5, 7 and 7 tiles for both sides in tests with the private base
files. The original hyphen is provisional and has not been approved visually.
The generator does not install tiles, patch pointers, change the candidate or
render the Leader indicator. `name_plate.py` remains an archived prototype; the
new module does not depend on it.

The ticket describes `$1ED44` as S1 coordinates: existing research identifies it
as a program drawing routine, with positions at `$6EA50` and strings at
`$6EA9E`. No implementation of the badge should be inferred from the ticket's
unverified description. Its native behavior and leader status must be traced,
then the installer and runtime proof completed. The hyphen requires owner visual
approval under the lettering decision.

Metrics for this partial work: T = 0 confirmed red/green cases (3 new parametrized cases; the initial
run failed during collection), E = 1 subsequent code edit, R = not yet reviewed, I = not yet assessed. Three cases passed using the
private base files; five existing prototype tests also passed. This is not a
completed stage or a runtime proof.

_PT-BR: Alfabeto parcial em memória gera as três grafias com 5, 7 e 7 tiles nos
dois lados; o hífen ainda precisa de aprovação visual. Nada foi instalado no
candidato. A rotina `$1ED44` está no programa e as posições estão em `$6EA50`;
a insígnia e o estado de líder precisam ser rastreados antes da implementação.
Métricas parciais: T = 0 ciclos red/green confirmados (3 casos novos; a
primeira execução falhou na coleta), E = 1, R = sem avaliação, I = ainda não apurado.
Três testes novos e cinco testes existentes passaram; o ticket permanece aberto._

### 2026-11-27 — HUD installer and local proof / Instalador do HUD e prova local

Run the [HUD installer](../../../../tools/kof2003/import_slot/match_hud.py) on a program with the Selection or Match stage and its matching S1. Use a new output directory. Install the resulting `271-pd.bin` and `271-s1.s1` together before generating the native player.

```powershell
python tools/kof2003/import_slot/match_hud.py --program private/match/271-pd.bin --srom private/match/271-s1.s1 --output private/match-hud
```

The installer builds the alphabet once. It writes 19 tiles per side in each of the four fix banks, with complementary checkerboards in banks 1 and 2 for reserve names. It keeps the original string directory and adds three name records and an extended position table in `$53500`–`$535FF`. The archived builder and this installer share HUD addresses, so feed the new installer a program with the original HUD sites. The command was exercised on the approved Selection image.

The `$01ED70` path from [ticket 01](01-order-select-and-leader-registration.md) selects the native lifebar palette for each row via `$6EFB4`/`$6EFC4`. The HUD uses the native directed lifebar cap in the leader palette beside the imported name. The renderer compares the selected leader (`$107D18`/`$107D19`) with the active team slot and clears the adjacent cell after a switch away. The owner approved this visual and the authored Chun-Li hyphen from the match HUD captures on 2026-11-27.

The isolated 68000 proof exercised 216 combinations of fighter, side, row, leader and active slot, plus the redraw trigger used on a tag. The native `cand-guile-hud` replay showed the actual Guile plate and leader marker. Controlled HUD replays drew the remaining plates in active rows, including Chun-Li on P2. The P1 marker cleared when the replay advanced the active slot away from the leader. The close-up sheet is at `private/work/special-ops-trio/cand-guile-hud/prova-hud-nomes.png`. The native verification replay reported zero state mismatches, with interpreter fallbacks at pre-existing program addresses outside the HUD. The isolated proof sources and logs stay in `private/`.

`Jogar-Ensaio.cmd -Smoke` opens `cand-guile-hud`. Start a match and put the first member from Character Select in the first Order Select position to see Guile's name and indicator. This local build inherits the Guile-only intro candidate. Playable integration of the other two fighters is tracked in [ticket 08](08-visual-proof-candidate-and-rehearsal.md).

_PT-BR: O comando instala o HUD após a Seleção ou a montagem de luta e grava uma dupla de ROMs em uma pasta nova. Use as duas juntas para gerar o player. O alfabeto é montado uma vez. São 19 tiles por lado em cada um dos quatro bancos, com versões quadriculadas nos bancos 1 e 2 para os nomes dos reservas. O diretório original continua disponível e a extensão usa `$53500`–`$535FF`. O instalador espera os pontos originais do HUD, pois o builder arquivado usa os mesmos endereços. O comando foi conferido sobre a imagem aprovada da Seleção._

_A rotina `$01ED70` seleciona a paleta da barra por linha em `$6EFB4`/`$6EFC4`. O HUD desenha a ponta nativa da barra com a paleta de líder ao lado do nome do importado. O desenho compara a posição do líder (`$107D18`/`$107D19`) com a posição ativa e apaga a marca ao trocar para um reserva. Em 27/11/2026, o dono aprovou o indicador e o hífen de Chun-Li pelas capturas do placar da luta._

_A prova 68000 passou em 216 combinações de lutador, lado e posições, além do gatilho de redesenho da troca. O replay nativo exibiu Guile com seu nome e o indicador. Replays controlados do HUD exibiram os outros nomes em linhas ativas, incluindo Chun-Li em P2, e apagaram a marca de P1 ao mover a posição ativa para um reserva. A prova ampliada está em `private/work/special-ops-trio/cand-guile-hud/prova-hud-nomes.png`. A comparação do player nativo registrou zero divergências de estado e encontrou execução interpretada em endereços anteriores fora da rotina do HUD. Os arquivos de prova ficam em `private/`._

_O atalho abre `cand-guile-hud` e passou em `-Smoke`. Inicie uma partida e coloque na primeira posição da Seleção de Ordem o primeiro membro que você escolheu para ver o nome de Guile e o indicador. Esse candidato reaproveita a intro do Guile. A integração jogável dos outros dois segue no [ticket 08](08-visual-proof-candidate-and-rehearsal.md)._

This slice added four confirmed red/green test cases (T=4), including an extra red/green pass for the reserve banks in the install test. It took seven follow-up code edits (E=7), with zero owner rejections (R=0) and zero unresolved HUD inferences in the verified local scenarios (I=0). The two-axis review led to preserving alignment validation in the existing renderer and adding a binary check for the authored hyphen. [Stage ledger](../../../playbooks/stage-counts.md#match-hud-installation-2026-11-27--instalação-do-hud-da-luta)

_Este recorte acrescentou quatro casos red/green confirmados (T=4), incluindo mais um ciclo no teste de instalação para cobrir os bancos dos reservas. Foram sete edições posteriores de código (E=7), zero reprovações do dono (R=0) e zero inferências pendentes do HUD nos cenários locais verificados (I=0). A revisão de padrões e de spec levou à preservação da validação de alinhamento no renderizador existente e a uma verificação binária do hífen. [Livro-caixa da etapa](../../../playbooks/stage-counts.md#match-hud-installation-2026-11-27--instalação-do-hud-da-luta)_
