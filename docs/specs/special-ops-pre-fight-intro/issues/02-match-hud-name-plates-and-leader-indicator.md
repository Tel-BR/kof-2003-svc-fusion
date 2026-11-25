---
title: "Match HUD fix-layer name plates and leader indicator (S1 ROM)"
triage: ready-for-agent
---

# 02 Match HUD fix-layer name plates and leader indicator (S1 ROM)

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CANONICAL TYPOGRAPHY ONLY**
> In-match HUD name plates must be generated exclusively from the KOF 2003 HUD Name Alphabet and custom-drawn hyphen glyph under ADR 0005. Letter-splicing or borrowing from existing characters is strictly banned.

## What to build

Generate authentic in-match fix-layer name plates for `GUILE`, `DHALSIM`, and `CHUN-LI` in the S1 ROM using the KOF 2003 HUD Name Alphabet and the custom-drawn hyphen glyph. Extend fix-layer pointer tables at `$6EA9E` and fix-layer screen placement coordinates at `$1ED44` for slots `$30`, `$31`, `$32`. Position the native Leader badge adjacent to the active fighter's name plate whenever they are the designated Team Leader.

_PT-BR: Gerar placas de nome autênticas na camada fixa (fix layer) do placar da luta para `GUILE`, `DHALSIM` e `CHUN-LI` na ROM S1 a partir do Alfabeto de Nomes do KOF 2003 e do glifo de hífen desenhado sob a ADR 0005. Ampliar as tabelas de ponteiros da camada fixa em `$6EA9E` e as coordenadas de posicionamento em `$1ED44` para os slots `$30`, `$31`, `$32`. Posicionar a insígnia nativa de Líder ao lado da placa de nome do lutador ativo sempre que ele for o Líder de Equipe eleito._

## Blocked by

None (can start immediately). / _Nenhum (pode começar imediatamente)._

## Acceptance criteria

- [ ] S1 fix layer contains valid glyph strings for `GUILE` (5 tiles), `DHALSIM` (7 tiles), and `CHUN-LI` (7 tiles with custom hyphen).
- [ ] Fix-layer pointer tables at `$6EA9E` and coordinate mapping at `$1ED44` resolve slots `$30`, `$31`, and `$32` without index collision.
- [ ] Native Leader badge renders adjacent to the active name plate when the fighter is Team Leader and hides when they are not.
- [ ] Letter-splicing anti-patterns from prototypes are completely eliminated.
- [ ] Unit test battery passes validating S1 fix-layer binary tiles, name string pointers, and layout coordinates.

_PT-BR:_

- _[ ] Camada fixa da S1 contém sequências válidas de glifos para `GUILE` (5 tiles), `DHALSIM` (7 tiles) e `CHUN-LI` (7 tiles com o hífen desenhado)._
- _[ ] Tabelas de ponteiros em `$6EA9E` e mapeamento de coordenadas em `$1ED44` resolvem os slots `$30`, `$31` e `$32` sem colisão de índices._
- _[ ] Insígnia nativa de Líder renderiza ao lado da placa de nome ativa quando o lutador for o Líder e oculta quando não for._
- _[ ] Padrões de costura de letras emprestadas dos protótipos antigos são totalmente eliminados._
- _[ ] Bateria de testes unitários passa validando os tiles binários da camada fixa S1, ponteiros de strings de nomes e coordenadas de layout._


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
