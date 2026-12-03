# Selection Grid T-Layout and Team Order / Layout em T da Grade de Seleção e Ordem dos Times

**Status:** Owner's approved design for future adjustment. **Revision 2 (2026-12-03) below supersedes sections 1–4; they stay as history.** Decision record: [wayfinder ticket 11](../wayfinder/special-ops-trio/tickets/11-selection-grid-redesign.md#resolution--resolução).  
_PT-BR: Design aprovado pelo dono para ajuste futuro._

---

## Revision 2 (2026-12-03): the owner's edited layout / Revisão 2 (03/12/2026): o layout editado pelo dono

The owner redrew the screen in a spreadsheet (`Layout em T`, 1 cell = 4×4 px, positions faithful, looks not). Positions below are that drawing in pixels, rounded to 4 px; the spec pins exact values by measuring the active Rehearsal. Screen `320×224`, grid cell `24×16`.

| Element | X | Y | Size | Content |
|---|---|---|---|---|
| Top line / mini texts | 8–311 / 12–47 and 268–303 | 4–7 / 12–15 | 304×4 / 36×4 | unchanged |
| Left wing row 0 | 20, 44, 68 | 16 | 24×16 each | Ryu, Ken, Dan (Shoto) |
| Left solo, row 0 / row 1 | 96 | 16 / 32 | 24×16 | Akuma / reserved empty |
| Left wing row 1 | 20, 44, 68 | 32 | 24×16 each | Guile, Dhalsim, Chun-Li (Special Operations) |
| Center rows 0–10 | 124, 148, 172 | 16 + 16·row | 24×16 each | base roster, unchanged |
| Center row 11 (secret) | 124, 148, 172 | 192 | 24×16 each | Adelheid, Chizuru (Start arms Maki), Kusanagi |
| Mukai | 148 | 224 | 24×16 | off-screen, Down from Chizuru |
| Right solo, row 0 / row 1 | 200 | 16 / 32 | 24×16 | M. Bison / reserved empty |
| Right wing row 0 | 228, 252, 276 | 16 | 24×16 each | Sagat, Vega, Balrog (Shadaloo) |
| Right wing row 1 | 228, 252, 276 | 32 | 24×16 each | trio to define |
| Large portraits | 12–119 (left), 202–307 (right, mirrored) | 48–159 | 106×112 visible | moved down 16 px |
| `P1` / `P2` labels | 92–119 / 200–227 | 48–63 | 28×16 | replace the `PLAYER` frame, over the portrait corner |
| Names | 12–119 / 200–307 | 160–175 | 108×16 | |
| Team boxes | 12/48/84 and 200/236/272 | 176–207 | 36×32 each | right side in order 3-2-1 |
| `SELECT TEAM …` | 12–119 / 200–307 | 208–215 | 108×8 | |
| `TIME COUNT` / `CREDIT` | 132–191 / 232–287 | 208–223 / 216–223 | 60×16 / 56×8 | |

The thin bottom line is removed. No two elements overlap except the labels over the portraits.

Behaviour: 11-column cursor ring on rows 0–1 (rows 2–11 keep the original 3-column wrap); empty and not-yet-imported cells are invisible and skipped; Akuma and M. Bison are solo cells with the boss rule; fighter IDs follow import order, not position; Start on Chizuru arming Maki is an experiment. Rollout starts after the Special Operations milestone and before the Shotos are imported. **The 2026-11-24 team assignment is superseded:** Shoto is on row 0 and Special Operations on row 1, Sagat joins Shadaloo, Zero leaves, and the Extreme Fighters trio is dissolved. Section 5 (full roster expansion) needs an owner review against this layout.

_PT-BR:_ O dono redesenhou a tela numa planilha (`Layout em T`, 1 célula = 4×4 px, posições fiéis, aparência não). As posições acima são esse desenho em pixels, arredondadas a 4 px; a spec fixa os valores exatos medindo o Ensaio atual. Tela `320×224`, célula da grade `24×16`. A tabela acima vale nas duas línguas: asa esquerda linha 0 Ryu, Ken, Dan (Shoto) mais Akuma solo, linha 1 Guile, Dhalsim, Chun-Li (Operações Especiais) mais célula solo reservada vazia; centro linhas 0–10 intactas e linha 11 secreta (Adelheid, Chizuru com Start armando a Maki, Kusanagi) com Mukai fora da tela abaixo da Chizuru; asa direita linha 0 Sagat, Vega, Balrog (Shadaloo) mais M. Bison solo, linha 1 trio a definir mais célula solo reservada vazia; retratos, nomes, caixas de time e textos descem 16 px; a moldura `PLAYER` vira rótulo `P1`/`P2` sobre o retrato; a linha fina inferior foi removida. Comportamento: anel de cursor de 11 colunas nas linhas 0–1 (linhas 2–11 mantêm a volta de 3 colunas); células vazias ou ainda não importadas são invisíveis e puladas; Akuma e M. Bison são células solo com a regra de chefe; IDs seguem a ordem de importação, não a posição; Start na Chizuru armando a Maki é experimento. A implantação começa depois do marco de Operações Especiais e antes de importar os Shotos. **A distribuição de times de 24/11/2026 foi substituída:** Shoto na linha 0 e Operações Especiais na linha 1, Sagat entra na Shadaloo, Zero sai e o trio Lutadores Extremos se desfaz. A seção 5 (expansão do elenco completo) precisa de revisão do dono contra este layout.

---

## 1. Concept and Silhouette / Conceito e Silhueta (superseded by Revision 2 / substituída pela Revisão 2)

The Character Select Screen evolves into a balanced **"T" shape**:
- **Center Column (KOF 2003 Base):** The original 3-column-wide KOF 2003 selection grid remains intact in the middle, running vertically down the screen from the top teams down to `[ Kyo ][ RANDOM ][ Iori ]` and the hidden boss rows at the base.
- **Top Wings (Left and Right):** Symmetrical wings of imported trios branch out horizontally to the left and right across the upper half of the screen.
- **Lower Corners (Left and Right):** Because the top wings are only 2 to 4 rows tall (~32 to 64 px), the lower-left and lower-right regions of the screen remain completely unobstructed, providing ample room for Player 1 and Player 2 large portraits (112×128 px), name plates, and picked team-slot boxes (`1/2/3` at `Y = 160`).

```text
               Y = 24..56 (Top Wings - 32 px tall)
  [Left Wing: Capcom]           [KOF 2003 Base]          [Right Wing: Capcom]
 [Guile/Dhalsim/ChunLi]  <--->  [ Ash / Duo / Shen  ]  <--->  [Bison / Vega / Balrog]
 [  Ryu / Ken / Dan   ]  <--->  [ Terry / Joe /Tizoc]  <--->  [ Akuma / Sagat / Zero]
                                [ Ryo / Robert /Yuri]
                                [ Kim / Chang / Jhun]
                                [Leona / Ralf /Clark]
                                [Gato /Billy /Yamaz.]
                                [ King / Mai / Mary ]
                                [Benim./Shingo/Daim.]
                                [Athena/Hinako/Malin]
                                [ K' /Maxima / Whip ]
                                [ Kyo ][  ?  ][ Iori]
                                [Adel /Mukai /Kusan.]
```

_PT-BR:_

A Tela de Seleção de Personagens evolui para um formato equilibrado em **"T"**:
- **Coluna Central (Base KOF 2003):** A grade original de 3 colunas de largura do KOF 2003 permanece intacta no centro, descendo verticalmente desde os primeiros times no topo até a linha `[ Kyo ][ RANDOM ][ Iori ]` e as linhas de chefes ocultos na base.
- **Asas Superiores (Esquerda e Direita):** Asas simétricas de trios importados expandem-se horizontalmente para a esquerda e para a direita na metade superior da tela.
- **Cantos Inferiores (Esquerda e Direita):** Como as asas superiores ocupam apenas de 2 a 4 linhas de altura (~32 a 64 px), os cantos inferiores esquerdo e direito ficam completamente livres, oferecendo espaço desobstruído para os retratos grandes de P1 e P2 (112×128 px), placas de nomes e caixas dos membros de time escolhidos (`1/2/3` em `Y = 160`).

---

## 2. First Formation: 12 Capcom Fighters / Primeira Formação: 12 Lutadores da Capcom

Before importing all characters, the initial rollout focuses on **12 Capcom fighters** divided symmetrically into 4 trios (2 rows on the left wing, 2 rows on the right wing):

### Left Wing / Asa Esquerda
1. **Row 1 — Special Operations:** Guile, Dhalsim, Chun-Li (`Slots $30, $31, $32`).
2. **Row 2 — Shoto Warriors:** Ryu, Ken Masters, Dan Hibiki (`Slots $36, $37, $38`).

### Center Column / Coluna Central
* Intact KOF 2003 base roster (Hero Team down to K' Team, Kyo, Random, Iori, and bosses).

### Right Wing / Asa Direita
1. **Row 1 — Shadaloo:** M. Bison (Vega JP), Vega (Balrog JP - Claw), Balrog (M. Bison JP - Boxer) (`Slots $33, $34, $35`).
2. **Row 2 — Extreme Fighters:** Akuma (Gouki), Sagat, Zero (`Slots $39, $3A, $3B`).

### Thematic Mirroring / Rivalidade Espelhada
* **Row 1 (Military & Justice vs. Criminal Syndicate):** Special Operations heroes face their direct lore arch-nemeses from Shadaloo across the center column.
* **Row 2 (Traditional Martial Arts vs. Extreme Satsui Power):** Shoto practitioners face Akuma, Sagat, and Zero. On the center column at the exact same row sits Terry Bogard's Fatal Fury Team, placing Terry Bogard and Ryu side by side on the same horizontal plane.

_PT-BR:_

Antes de implantar todos os personagens, a formação inicial foca em **12 lutadores da Capcom** divididos simetricamente em 4 trios (2 linhas na asa esquerda, 2 linhas na asa direita):

### Asa Esquerda
1. **Linha 1 — Operações Especiais:** Guile, Dhalsim, Chun-Li (`Slots $30, $31, $32`).
2. **Linha 2 — Guerreiros Shoto:** Ryu, Ken Masters, Dan Hibiki (`Slots $36, $37, $38`).

### Coluna Central
* Elenco base do KOF 2003 intacto (do Hero Team ao Time K', Kyo, Aleatório, Iori e chefes).

### Asa Direita
1. **Linha 1 — Shadaloo:** M. Bison (Vega JP), Vega (Balrog JP - Garra), Balrog (M. Bison JP - Boxeador) (`Slots $33, $34, $35`).
2. **Linha 2 — Guerreiros Extremos:** Akuma (Gouki), Sagat, Zero (`Slots $39, $3A, $3B`).

### Rivalidade Espelhada
* **Linha 1 (Justiça Militar vs. Sindicato do Crime):** Os heróis de Operações Especiais encaram seus arqui-inimigos diretos da Shadaloo através da coluna central.
* **Linha 2 (Artes Marciais Tradicionais vs. Poder Extremo do Satsui):** Os mestres Shoto encaram Akuma, Sagat e Zero. Na coluna central, na mesma altura, fica o Time Fatal Fury de Terry Bogard, alinhando Terry e Ryu lado a lado no mesmo plano horizontal.

---

## 3. Screen Budget and Geometry (Neo Geo 320 × 224) / Dimensões de Tela e Geometria

- **Cell Dimensions:** Each thumbnail cell measures `24 × 16` px (1.5 horizontal tiles × 1 vertical tile).
- **Trio Row Width:** 3 cells × 24 px = **72 px** per trio row.
- **Horizontal Screen Budget (320 px wide):**
  - Left Wing: 72 px wide (`X ≈ 20..91`).
  - Gap 1: 16 px (`X ≈ 92..107`).
  - Center Column: 72 px wide (`X ≈ 124..195`, centered at `X = 160`).
  - Gap 2: 16 px (`X ≈ 212..227`).
  - Right Wing: 72 px wide (`X ≈ 228..299`).
  - Total combined width: 72 + 16 + 72 + 16 + 72 = 248 px (well within 320 px, leaving 36 px outer margins).
- **Vertical Screen Budget (224 px tall):**
  - Top margin / Header: `Y = 0..23`.
  - Wings: 2 rows × 16 px = **32 px tall** (`Y = 24..55`).
  - Free vertical space in side columns: from `Y = 56` to `Y = 224` (**168 pixels of clear vertical space**).
  - Center column height: 11 rows × 16 px = 176 px (`Y = 24..199`).

_PT-BR:_

- **Dimensões das Células:** Cada célula mede `24 × 16` px (1,5 tile horizontal × 1 tile vertical).
- **Largura da Linha do Trio:** 3 células × 24 px = **72 px** por linha de trio.
- **Espaço Horizontal (320 px de largura):**
  - Asa Esquerda: 72 px de largura (`X ≈ 20..91`).
  - Vão 1: 16 px (`X ≈ 92..107`).
  - Coluna Central: 72 px de largura (`X ≈ 124..195`, centrada em `X = 160`).
  - Vão 2: 16 px (`X ≈ 212..227`).
  - Asa Direita: 72 px de largura (`X ≈ 228..299`).
  - Largura total combinada: 72 + 16 + 72 + 16 + 72 = 248 px (abaixo de 320 px, com 36 px de margens externas).
- **Espaço Vertical (224 px de altura):**
  - Margem superior / Cabeçalho: `Y = 0..23`.
  - Asas: 2 linhas × 16 px = **32 px de altura** (`Y = 24..55`).
  - Espaço vertical livre nas laterais: de `Y = 56` a `Y = 224` (**168 pixels de altura livre**).
  - Altura da coluna central: 11 linhas × 16 px = 176 px (`Y = 24..199`).

---

## 4. Cursor Navigation Rules / Regras de Navegação do Cursor

- **Horizontal Transitions from Center:**
  - Cursor on Row 0 (Ash / Hero Team): pressing **Left** navigates to Special Operations (Guile); pressing **Right** navigates to Shadaloo (Bison).
  - Cursor on Row 1 (Terry / Fatal Fury Team): pressing **Left** navigates to Shoto Warriors (Ryu); pressing **Right** navigates to Extreme Fighters (Akuma).
  - Cursor on Rows 2..10: Left and Right either wrap within the 3 center cells or navigate back to the wing base.
- **Vertical Transitions within Wings:**
  - Up from Row 0 wraps to Row 1 (or wraps down to the wing base).
  - Down from Row 1 navigates to the center column or wraps to Row 0.
- **Horizontal Transitions from Wings:**
  - Pressing Right from Left Wing moves into Center Column.
  - Pressing Left from Right Wing moves into Center Column.

_PT-BR:_

- **Transições Horizontais a partir do Centro:**
  - Cursor na Linha 0 (Ash / Hero Team): apertar **Esquerda** navega para Operações Especiais (Guile); apertar **Direita** navega para Shadaloo (Bison).
  - Cursor na Linha 1 (Terry / Fatal Fury Team): apertar **Esquerda** navega para Guerreiros Shoto (Ryu); apertar **Direita** navega para Guerreiros Extremos (Akuma).
  - Cursor nas Linhas 2..10: Esquerda e Direita giram dentro das 3 células centrais ou voltam para as asas.
- **Transições Verticais dentro das Asas:**
  - Cima a partir da Linha 0 vai para a Linha 1 (ou circula).
  - Baixo a partir da Linha 1 vai para a coluna central ou circula para a Linha 0.
- **Transições Horizontais a partir das Asas:**
  - Apertar Direita na Asa Esquerda entra na Coluna Central.
  - Apertar Esquerda na Asa Direita entra na Coluna Central.

---

## 5. Future Expansion (Full Roster) / Expansão Futura (Elenco Completo)

When all SVC characters are imported:
- Left Wing expands to accommodate SNK trios (Samurai Warriors, Martial Arts Masters, Dark Forces Domination, Boss Team).
- Right Wing expands to accommodate remaining Capcom trios (Fantasy Fighters, Dark Power Team).
- Boss teams (Orochi Iori, Serious Mr. Karate, Athena, Violent Ken, Shin Akuma, Red Arremer) may optionally be grouped in the bottom secret boss area of the central stem alongside Adelheid and Mukai.

_PT-BR:_

Quando todos os personagens do SVC forem implantados:
- A Asa Esquerda expande-se para acomodar os trios da SNK (Guerreiros Samurai, Mestres Marciais, Dominação Sombria, Time de Chefes).
- A Asa Direita expande-se para acomodar os demais trios da Capcom (Lutadores de Fantasia, Poder Sombrio).
- Os times de chefes (Orochi Iori, Serious Mr. Karate, Athena, Violent Ken, Shin Akuma, Red Arremer) podem opcionalmente ser agrupados na área inferior de chefes secretos da haste central junto a Adelheid e Mukai.
