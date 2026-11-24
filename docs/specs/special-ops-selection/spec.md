---
title: "Special Operations Trio Selection Import Stage"
triage: ready-for-agent
---

# Special Operations Trio Selection Import Stage

_PT-BR: a versão em português fica logo depois da versão em inglês._

> [!CAUTION]
> **STRICT DIRECTIVE: DO NOT REUSE LEGACY GUILE/HUGO PROTOTYPE LOGIC**
> All tools and patterns from the prototype phase (`presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, letter-splicing in `name_plate.py`, and tag-sniffing in `src/kof2003_hooks.c`) are **officially deprecated and strictly BANNED**.
> See [Archival Record: Guile and Hugo Prototype Phase and Banned Methods](../../legacy/guile-hugo-prototypes-archival.md) and ADR 0005. Every asset for Guile, Dhalsim, and Chun-Li must be constructed cleanly from authentic SVC ROM data and genuine KOF 2003 font alphabets without template borrowing or colliding formulas.

## Problem Statement

Following the architectural reset of ADR 0005, the project imports characters cleanly without Template Fighters (`Lutador-molde`) in structured, three-fighter Import Rounds. The Special Operations trio—Guile (Slot `$30`), Dhalsim (Slot `$31`), and Chun-Li (Slot `$32`)—forms the first Import Round. The very first stage of their integration is character selection.

Currently, the selection tools and ROM structures in the repository suffer from significant architectural limitations:
1. Existing import tools hardcode ID `$30`, lacking parameterized support for filling multiple imported IDs (`$31` and `$32`).
2. Selection presentation assets previously computed via naive `ID + offset` formulas collide directly with existing KOF 2003 animation entries in Group `$2C` (for example, names collide with original portraits, and portraits collide with team icons).
3. The previous palette allocation formula (`28 + 2·ID`) collides directly with original team-slot icon palettes (`102`–`138`) in Character Select table `$060DEA`.
4. The center selection grid has no cells or visual thumbnails for the trio; the hidden boss rows have not been cleanly shifted; and cursor navigation cannot reach Row 11 without developer mode.
5. Earlier prototype presentation assets used compromised art sources: a low-resolution `80×96` px pre-fight dialogue crop instead of full selection portraits, the wrong SVC cursor tile indices instead of genuine grid icons, and name lettering spliced letter-by-letter from borrowed plates.

Without a dedicated, fully specified selection Import Stage, the trio cannot be chosen cleanly by Player 1 and Player 2 without visual artifacts, animation collisions, or template leaks.

## Solution

Guile (`$30`), Dhalsim (`$31`), and Chun-Li (`$32`) are integrated cleanly into KOF 2003's character selection and order selection screens as Row 11 (cells 33, 34, 35) directly beneath the common fighters (Row 10: K', Maxima, Whip) and immediately above the shifted hidden boss rows (Rows 12–13: Kusanagi, Adelheid, Mukai, Chizuru, Maki, second random):

- **Grid Navigation & Layout:** Cell coordinates at relocated table `$052A20` position the trio at `X = 132, 156, 180` and `Y_table = 54` (`Y_top = 192..207`). Normal cursor navigation bounds at `$9523` and `$9556` expand to row index `11`, allowing players to press Down from Row 10 to reach the trio and press Down from Row 11 to wrap smoothly to Row 0 without needing developer mode (`BIOS_DEVMODE`). Upper cell bounds at `$95DA` and `$95E1` are updated to index `41` to accommodate the shifted boss rows. The random cell logic remains restricted to the 32 original fighters.
- **Center Grid Thumbnails:** Two background tilemaps in `BACK DIR` `$012F52` (sub-ID 2, map `$12` at `$2DD328`, extended to `5×12` tiles; and sub-ID 3, map `$13` at `$2DD408`, extended to `2×12` tiles) display `24×16` px thumbnails for each fighter. Each cell features a 1 px border in colour index 15 (`$F`) enclosing a `22×14` px inner face cropped from each fighter's in-match standing idle Frame 0 sprite, rendered via 6 new C-ROM tiles in the Added Space and free stage palette slots `229`, `230`, `231` in `$060DEA`.
- **Large Selection Portraits & Order Strips:** High-resolution `7×8`-tile (`112×128` px) selection portraits and `2×7`-tile (`32×112` px) order-select strips are cropped from SVC Chaos post-match victory screen illustrations (Table 40, held pose, SVC Graphics Pair 3). Sub-tile layer offsets (`dx = +50, +55, +39` px) between the two SVC sprite layers are pre-shifted and packed into aligned tiles in the Added Space (`$80000+`). They display using default A/C victory illustration palette pairs mapped to verified free palette slots in Character Select (`140`–`145` in `$060DEA`) and Order Select (`116`–`121` in `$060FEA`).
- **Picked Team-Slot Icons:** The trio's true `32×32` px (`2×2`-tile) selection grid icons from SVC Chaos tilemap `$2AFCA0` are placed inside KOF 2003's `3×2`-tile (`48×32` px) team boxes (`Y = 160`) with an empty first column, utilizing verified free palette slots `150`–`152` (`102+ID`) in `$060DEA`.
- **Name Labels & Typography:** Names are spelt `GUILE`, `DHALSIM`, and `CHUN-LI` in `7×1` tiles (`112×16` px at `X = 12, Y = 145`, palette 19) generated by a declared KOF 2003 Name Alphabet extracted from native Group `$2C` name labels (`$1B`–`$3F`), complemented by an artisanally drawn hyphen glyph matching the font's native metrics and outline.
- **Group `$2C` Collision Elimination:** Colliding `ID + offset` formulas are replaced with four 64-entry lookup word tables (name label, large portrait, team-slot icon, order strip) that redirect imported IDs `$30`–`$32` to new animation entries (`>= 512`) in a relocated Group `$2C` directory in free banked ROM space.
- **Button Colours & Audio:** Selection buttons A, B, C, D set the standard 2 colour bits in the team selection byte (`A = 00, B = 10, C = 01, D = 11`) to determine in-match palettes, while selection artwork consistently displays iconic A/C illustration colours. Audio strictly reuses native KOF 2003 UI sound effects without consuming VROM pages or M1 descriptor rows.
- **Reproducible Pipeline & Stage Deliverables:** The import tools are refactored into a shared install routine and a parameterized per-ID tool (`--id`). The stage yields a comprehensive Stage Playbook (`docs/playbooks/selection.md`), a lean Stage Skill (`.agents/skills/import-stage-selection/SKILL.md`), centralized Fighter Declarations (`docs/fighters/*.md`), stage count metrics (`docs/playbooks/stage-counts.md`), and an updated Rehearsal launcher shortcut.

## User Stories

1. As the project owner, I want Guile, Dhalsim, and Chun-Li selectable on the character select screen in Row 11, so that the Special Operations trio can be chosen in the native port.
2. As the project owner, I want the selection stage built strictly template-free under ADR 0005, so that no selection logic or presentation entry points to an original KOF 2003 character's private data.
3. As the project owner, I want the selection tools split into a one-time shared machinery installer and a per-ID tool with `--id`, so that any imported ID can be populated deterministically.
4. As the project owner, I want automated screenshot proofs captured from MAME and native player runs, so that I can verify visual fidelity without spending manual playtest overhead.
5. As the project owner, I want no game data or copyrighted ROM assets committed to git, so that the hard repository rule in `AGENTS.md` is strictly obeyed.
6. As the project owner, I want the Rehearsal shortcut (`Jogar-Ensaio.cmd`) updated to launch the new selection candidate, so that I can inspect the selection screen with a double-click.
7. As the project owner, I want a reusable Stage Playbook and Stage Skill produced at the end of the stage, so that the second Import Round (the Shotos) can execute selection automatically.
8. As the project owner, I want the four stage counts recorded in tickets and in `docs/playbooks/stage-counts.md`, so that process efficiency between rounds can be audited.
9. As Player 1, I want to navigate the selection cursor down from Row 10 directly onto Guile, Dhalsim, and Chun-Li in Row 11, so that selecting the trio feels completely native.
10. As Player 1, I want pressing Down from Row 11 to wrap smoothly to Row 0, so that vertical cursor navigation is seamless and circular.
11. As Player 2, I want identical, independent cursor navigation across Row 11, so that both players have equal access to the trio simultaneously.
12. As a player, I want to see `24×16` px grid cell thumbnails in Row 11 with distinct borders matching the rest of the grid, so that the trio looks visually integrated into the center panel.
13. As a player, I want the grid thumbnails to display head crops from each fighter's in-match idle sprite, so that their faces match the aesthetic of original KOF 2003 cells.
14. As a player, I want hovering over Guile in Slot `$30` to display his `112×128` px victory-cropped large portrait on the left panel (P1) or right panel (P2), so that his selection visual is crisp and arcade-authentic.
15. As a player, I want hovering over Dhalsim in Slot `$31` to display his `112×128` px victory-cropped large portrait, so that his presentation matches Guile's standard.
16. As a player, I want hovering over Chun-Li in Slot `$32` to display her `112×128` px victory-cropped large portrait, so that her presentation matches the rest of the trio.
17. As a player, I want hovering over Guile to show the name label `GUILE` under the portrait, so that his identity is clearly communicated.
18. As a player, I want hovering over Dhalsim to show the name label `DHALSIM` under the portrait, so that his identity is clearly communicated.
19. As a player, I want hovering over Chun-Li to show the name label `CHUN-LI` with an authentic hyphen, so that her name is spelled accurately in KOF's font style.
20. As a player, I want picking Guile, Dhalsim, or Chun-Li to place their genuine `32×32` px SVC selection grid icon inside the picked team boxes (`1/2/3`), so that chosen team members are unmistakable.
21. As a player, I want pressing buttons A, B, C, or D during character selection to register the appropriate in-match colour selection bits, so that I can play with my preferred costume palette.
22. As a player, I want the large selection portrait to remain in its default iconic illustration colours regardless of which button is pressed, so that selection visuals adhere to KOF 2003's native presentation rule.
23. As a player, I want to proceed to the Order Select screen and see `32×112` px vertical strips for each chosen member of the trio, so that team ordering is visually clear.
24. As a player, I want the order-select strips to show cropped artwork matching the large victory portrait style, so that visual continuity is preserved between screens.
25. As a player, I want standard KOF 2003 selection sound effects to play when moving the cursor and confirming picks, so that the selection experience has responsive auditory feedback.
26. As a player, I want hidden boss selection (Adelheid, Mukai, etc.) to remain functional on Rows 12–13, so that shifting rows does not break secret character access.
27. As a player, I want the Random cell to pick exclusively from the 32 original fighters, so that random selection does not pick partially imported characters.
28. As a contributor, I want four 64-entry lookup tables for Group `$2C` animations, so that adding new imported IDs never causes animation index collisions.
29. As a contributor, I want the KOF 2003 Name Alphabet declared once as a reusable font dictionary, so that spelling names for future fighters (Ryu, Ken, Dan) requires no custom letter splicing.
30. As a contributor, I want the stage palette allocations in `$060DEA` and `$060FEA` documented with exact ranges, so that future fighter slots can allocate palettes without clashing.
31. As a contributor, I want the Added Space tile packing for two-layer portraits with non-zero sub-tile horizontal offsets automated by build tools, so that graphic alignment is mathematically exact.
32. As a tester, I want an automated Lua script to run headless MAME and native player sessions to capture selection screen PNGs, so that regression tests can run in automated pipelines.
33. As a tester, I want a pytest test battery that validates the relocated cell coordinate table in ROM, so that coordinate or ID regressions are caught immediately.
34. As a tester, I want the pytest battery to verify cursor boundary limits at `$9523`, `$9556`, `$95DA`, and `$95E1`, so that navigation crashes are prevented.
35. As a tester, I want the pytest battery to assert that `BACK DIR` tilemaps `$12` and `$13` have valid dimensions, Added Space tile indices, and palette assignments, so that background rendering errors are caught.
36. As a tester, I want the pytest battery to assert that Group `$2C` lookup tables map `$30`–`$32` to animations `>= 512` while preserving original IDs `$00`–`$24`, so that legacy fighter presentation is protected.
37. As a tester, I want the pytest battery to verify that all palette entries written to `$060DEA`, `$060FEA`, and `PALETTE_BANK` contain valid non-zero RGB555 words, so that black-box or invisible sprite bugs are caught.
38. As a tester, I want the pytest battery to verify that running import tools with `--id 0x30`, `0x31`, and `0x32` is completely idempotent, so that rebuilding does not corrupt data.

## Implementation Decisions

### 1. Selection Coordinate Table & Cursor Navigation

- **Relocated Coordinate Table:** The cell table at relocated ROM address `$052A20` defines 42 total cells (33 original common cells `0`–`32`, 3 new trio cells `33`–`35`, and 6 shifted boss cells `36`–`41`).
- **Row 11 Cell Placement:**
  - Guile (Slot `$30`, cell 33): Col 0, `X = 132`, `Y_table = 54` (`Y_top = 192..207`).
  - Dhalsim (Slot `$31`, cell 34): Col 1, `X = 156`, `Y_table = 54` (`Y_top = 192..207`).
  - Chun-Li (Slot `$32`, cell 35): Col 2, `X = 180`, `Y_table = 54` (`Y_top = 192..207`).
- **Vertical Screen Budget:** By the owner's 2026-11-24 decision, the grid origin is `Y_top = 16`. Every grid row and its cursor move up 16 px. Row 11 occupies `Y_top = 192..207`, leaving the centered `TIME COUNT` label and digits in the footer (`208..223`).
- **Cursor Boundary Adjustments:**
  - Standard maximum visible row indices in program ROM at `$9523` and `$9556` rise from `10` to `11`.
  - Normal Down-navigation moves from Row 10 into Row 11, and Down from Row 11 wraps back to Row 0. Developer mode (`BIOS_DEVMODE`) is not required for the trio.
  - Total cell bounds at `$95DA` and `$95E1` expand to index `41` (covering shifted boss cells 36–41).
  - The imported-cell enable switch and the Random cell rule (drawing only from the 32 original common fighters) established in previous wayfinder decisions remain active.

### 2. Center Grid Cell Thumbnails

- **Tilemap Expansion in `BACK DIR` `$012F52`:**
  - Center grid background tilemaps are updated in ROM: Sub-ID 2 (`$013098`, `X = 124, raw Y = 32`, map `$12` at `$2DD328`) expands from `5×11` to `5×12` tiles. Sub-ID 3 (`$0130DA`, `X = 148, raw Y = 32`, map `$13` at `$2DD408`) expands from `2×11` to `2×12` tiles.
- **Cell Pixel Anatomy:** Each cell measures `24×16` px and spans 1.5 horizontal tiles (a left tile of 16 px and a right half-tile of 8 px). The right half-tile places pixel columns `0..7` in bytes `32..63`, while pixel columns `8..15` (bytes `0..31`) are filled with colour index 0 (transparent) so the overlapping middle column chain at `X = 148` displays without clipping.
- **Border & Face Window:** Each cell features a 1 px border in colour index 15 (`$F`) enclosing an inner window of `22×14` px.
- **Art Source & Graphics Space:** The inner face is populated with a `22×14` px crop from each character's in-match standing idle Frame 0 sprite. This requires 6 new C-ROM tiles (2 tiles per fighter) stored in the Added Space (`$80000+`).
- **Palette Allocation:** Cells use verified free palette entries `229`, `230`, `231` (`$E5`–`$E7` at `$060FB4`–`$060FB9`) in Character Select table `$060DEA`, which are automatically faded in by native subroutine `BACK DIR` `$014398`.

### 3. Large Selection Portraits & Order-Select Strips

- **Art Source:** Extracted from SVC Chaos post-match victory screen illustrations (Table 40 at `$071418`, Step 1 held pose, SVC Graphics Pair 3). This replaces earlier prototype dialogue face crops.
- **Verified Layer Windows:**
  - Guile (`$30`): Portrait spans Layer 1 cols `3..9` (`13×8` at `$3ED69C`) and Layer 2 cols `0..6` (`9×6` at `$3ED738`, `dx = +50` px). Order strip spans Layer 1 cols `4..5` (rows `0..6`) and Layer 2 cols `1..2`.
  - Dhalsim (`$31`): Portrait spans Layer 1 cols `3..9` (`15×8` at `$3ED75A`) and Layer 2 cols `0..6` (`9×8` at `$3ED772`, `dx = +55` px). Order strip spans Layer 1 cols `5..6` (rows `0..6`) and Layer 2 cols `2..3`.
  - Chun-Li (`$32`): Portrait spans Layer 1 cols `4..10` (`15×8` at `$3ED618`) and Layer 2 cols `1..7` (`8×8` at `$3ED630`, `dx = +39` px). Order strip spans Layer 1 cols `6..7` (rows `0..6`) and Layer 2 cols `4..5`.
- **Sub-Tile Offset Pre-Packing:** Because SVC Layer 2 has horizontal offsets (`dx = +50, +55, +39` px; `dx mod 16 = 2, 7, 7` px) relative to Layer 1, while KOF 2003 Group `$2C` multi-layer animation steps share a common sprite origin `(X = 6, Y = 32)`, the extraction tool shifts and re-packs Layer 2 pixel data directly into aligned `7×8` and `2×7` tile grids in the Added Space (`$80000+`).
- **Palette Mapping:** Artwork displays using default A/C victory illustration palette pairs (`$23EC`/`$23ED` Guile, `$23F0`/`$23F1` Dhalsim, `$23E8`/`$23E9` Chun-Li at `$5A9938+`).
- **Stage Table Entries:**
  - Large portraits in Character Select table `$060DEA` take verified free slots `140`–`145` (`$8C`–`$91` at `$060F02`–`$060F0D`): Guile `140`/`141`, Dhalsim `142`/`143`, Chun-Li `144`/`145`.
  - Order-select strips in Order Select table `$060FEA` take verified free slots `116`–`121` (`20 + 2·ID`, `$74`–`$79` at `$0610D2`–`$0610DD`): Guile `116`/`117`, Dhalsim `118`/`119`, Chun-Li `120`/`121`.

### 4. Picked Team-Slot Icons

- **Art Source:** Drawn from SVC Chaos's authentic selection grid icons in tilemap `$2AFCA0` (SVC Graphics Pair 0):
  - Guile (`$30`): Tiles `$0C219, $0C21A, $0C225, $0C226`, palette `$26C3` (`$5AFD98`).
  - Dhalsim (`$31`): Tiles `$0C203, $0C204, $0C20F, $0C210`, palette `$26C4` (`$5AFDB8`).
  - Chun-Li (`$32`): Tiles `$0C201, $0C202, $0C20D, $0C20E`, palette `$26C2` (`$5AFD78`).
- **Frame Layout:** Icons measure `32×32` px (`2×2` tiles) and are centered inside KOF 2003's `3×2`-tile (`48×32` px) team-slot boxes (`X = 12/48/84` P1, `X = 274/238/202` P2, `Y = 160`) with an unmapped first tile column (`masks = [0x00, 0x03, 0x03]`).
- **Palette Allocation:** Mapped to free slots `150`–`152` (`102 + ID` = `$96`–`$98` at `$060F16`–`$060F1B`) in Character Select table `$060DEA`.

### 5. Name Labels & Typography

- **Name Alphabet Engine:** Name labels are composed using the KOF 2003 Name Alphabet extracted from Group `$2C` name labels (`$1B`–`$3F`). A newly authored hyphen glyph matching the font's native height, baseline, and outline is added to the dictionary.
- **Dimensions & Placement:** Labels measure `7×1` tiles (`112×16` px), placed at `X = 12, Y = 145` (P1) and mirrored for P2, using native font palette index 19.
- **Rendered Strings:** The generator spells `GUILE`, `DHALSIM`, and `CHUN-LI`. Splicing letters from individual character plates is deprecated.

### 6. Group `$2C` Animation Architecture & Lookup Tables

- **Collision Elimination:** The hardcoded `ID + offset` lookups across native selection subroutines are replaced with four 64-entry word lookup tables:
  1. Name label lookup table.
  2. Large portrait lookup table.
  3. Picked team-slot icon lookup table.
  4. Order-select strip lookup table.
- **Relocated Directory in Banked Space:** For original fighters `$00`–`$24`, lookup tables return their original animation indices. For imported IDs `$30`–`$32`, lookup tables return new animation indices (`>= 512`) pointing into a relocated Group `$2C` directory placed in free banked ROM space (`$716FB8`–`$8FFFFF`), safely within the 1,024-entry ceiling at `$10758`.
- **Frame Formats:** Frame records utilize native Format 1, Format 8, or Format 10 multi-layer structures referencing Added Space tile numbers (`$80000+`) and the assigned stage palette slots.

### 7. In-Match Palette Selection & Audio

- **Colour Button Mapping:** Buttons A, B, C, and D write the 2 colour bits into team RAM bytes `$107D0C` and `$107D0F` (`A = 00, B = 10, C = 01, D = 11`) to determine in-match fighter palettes during later combat stages.
- **Audio Discipline:** Character selection exclusively plays native KOF 2003 UI sound effects (cursor movement and pick confirmation). Zero VROM pages and zero M1 descriptor rows are allocated during this stage.

### 8. Toolchain Architecture & Stage Deliverables

- **CLI Tool Refactoring:** Pipeline scripts in `tools/kof2003/import_slot/` are structured into two distinct execution modes:
  - `--install-shared`: Installs relocated coordinate tables, lookup tables, boundary patches, and blank directory structures once.
  - `--id <hex_id>`: Populates assets, palettes, frame records, and lookup entries for a single specific fighter slot.
- **Stage Outputs:**
  - **Stage Playbook:** Authored at `docs/playbooks/selection.md` following the 6 canonical sections defined in ticket 03.
  - **Stage Skill:** Authored at `.agents/skills/import-stage-selection/SKILL.md` following progressive disclosure.
  - **Fighter Declarations:** Centralized per-fighter records initiated at `docs/fighters/guile.md`, `docs/fighters/dhalsim.md`, and `docs/fighters/chunli.md`.
  - **Stage Count Tracking:** Recorded in implementation tickets and consolidated into `docs/playbooks/stage-counts.md`.
  - **Rehearsal Shortcut:** Root shortcut `Jogar-Ensaio.cmd` repointed to the resulting selection candidate ROM.

## Testing Decisions

### What Makes a Good Test

A good test asserts externally observable behavior and ROM data integrity rather than ephemeral script internals. Tests must verify that generated binary images conform to Neo Geo hardware requirements, table layouts, boundary constraints, and visual presentation standards without depending on private dump files being committed to git.

### Seam 1: Automated Visual & Headless Screenshot Verification (Highest Seam)

The primary acceptance seam is an automated headless test runner using MAME or the native player guided by a scripted Lua input file:
- Captures automated frame-perfect PNG screenshots:
  1. Selection grid overview: Verifies the 12-row center grid with Row 11 displaying `24×16` px thumbnails for Guile, Dhalsim, and Chun-Li above the hidden boss rows.
  2. Cursor hover & selection: Verifies P1 and P2 navigating to Row 11, selecting each of the three fighters, and displaying `112×128` px victory-cropped portraits, authentic name labels (`GUILE`, `DHALSIM`, `CHUN-LI`), and `32×32` px team-slot icons in boxes `1/2/3`.
  3. Order Select screen: Verifies that Order Select displays `32×112` px order-select strips for all three fighters with correct palette rendering.
- These screenshots serve as the sole owner acceptance artifact for visual proof, eliminating manual testing overhead.

### Seam 2: Automated Pytest Unit & ROM Integrity Battery

A deterministic pytest battery verifies ROM binary structures and tool interfaces:
- **Selection Geometry & Limits:** Asserts that cell table `$052A20` contains correct coordinates for Row 11 (`33..35`) and shifted boss rows (`36..41`), and that row bounds at `$9523`/`$9556` equal `11` and cell bounds at `$95DA`/`$95E1` equal `41`.
- **Background Tilemap Integrity:** Asserts that `BACK DIR` tilemaps `$12` and `$13` have updated row dimensions, reference valid Added Space tiles with 1 px colour-15 borders and transparent overlay bytes (`0..31`), and assign palette attributes `229`–`231`.
- **Group `$2C` Table Routing:** Asserts that the four 64-entry lookup tables preserve original entries for `$00`–`$24` and map `$30`–`$32` to valid animation indices `>= 512`.
- **Frame Record Validity:** Validates that frame records in banked space use valid Format 1/8/10 headers, Added Space tile indices (`$80000+`), and proper palette bytes (`19` for names, `140`–`145` for portraits, `150`–`152` for icons, `116`–`121` for strips).
- **Name Alphabet Generation:** Asserts that spelling `GUILE`, `DHALSIM`, and `CHUN-LI` generates exact 7-tile sprite definitions with the custom hyphen glyph.
- **Palette Non-Zero Check:** Asserts that stage tables `$060DEA` and `$060FEA` map to non-zero, valid RGB555 words in `PALETTE_BANK`.
- **Tool Idempotence:** Asserts that invoking tools with `--id 0x30`, `0x31`, and `0x32` multiple times produces byte-identical output.

### Prior Art

- Existing synthetic ROM tests in `tools/kof2003/growth/tests/` and `tools/kof2003/import_slot/tests/`.
- Headless MAME capture infrastructure in `tools/kof2003/match/svc_capture.py` and `tools/kof2003/match/lua/`.
- Prototype selection table relocation tests in `tools/kof2003/import_slot/selection_table.py`.

## Out of Scope

- Pre-fight introductions, leader selection logic, and in-match round announcements (covered in Import Stage 2).
- Standing idle poses, walking, jumping, and collision boxes (covered in Import Stages 3 and 4).
- Normal attacks, command moves, special moves, supers, and Leader Supers.
- In-match HUD fix-layer name plates under life bars (covered during in-match stages).
- Character voice profiles, VROM sample extractions, and M1 sound descriptor programming.
- Complete widescreen redesign of the selection screen (deferred to post-Round 2).
- The second Import Round (the Shotos: Ryu, Ken, Dan).

## Further Notes

- **Chun-Li Graphics Set Consideration:** While Chun-Li's in-match combat sprites span SVC Graphics Pairs 1 and 2, her post-match victory illustration sits entirely in SVC Graphics Pair 3, and her selection icon sits in Pair 0. Her selection assets do not encounter cross-pair extraction restrictions.
- **Future Vertical Grid Expansion:** The grid already starts at `Y_top = 16`; Row 11 occupies `192..207` and the footer clock occupies `208..223`. Adding Row 12 requires a new layout decision that reserves space for the clock. Do not apply another `32→16` shift or place the new row over the footer.

---

# Etapa de Importação da Seleção para o Trio Operações Especiais

> [!CAUTION]
> **DIRETRIZ ESTRITA: NÃO REUTILIZAR LÓGICA DO PROTÓTIPO LEGADO DE GUILE/HUGO**
> Todas as ferramentas e padrões da fase de protótipos (`presentation_assets.py`, `guile_moveset.py`, `neutral_template.py`, recorte de letras em `name_plate.py` e tag-sniffing em `src/kof2003_hooks.c`) estão **oficialmente descontinuados e terminantemente BANIDOS**.
> Veja [Registro de Arquivamento: Fase de Protótipos de Guile e Hugo e Métodos Banidos](../../legacy/guile-hugo-prototypes-archival.md) e ADR 0005. Todos os ativos de Guile, Dhalsim e Chun-Li devem ser construídos do zero a partir dos dados autênticos da ROM do SVC e dos alfabetos de fonte genuínos do KOF 2003, sem moldes herdados ou fórmulas com colisão.

## Problema

Após o alinhamento arquitetural da ADR 0005, o projeto importa personagens de forma limpa, sem Lutadores-molde (`Template Fighters`), em Rodadas de importação estruturadas com três personagens por vez. O trio de Operações Especiais — Guile (Slot `$30`), Dhalsim (Slot `$31`) e Chun-Li (Slot `$32`) — constitui a primeira Rodada de importação. A primeiríssima etapa de integração é a tela de seleção de personagens.

Atualmente, as ferramentas de importação e as estruturas de ROM no repositório apresentam limitações arquiteturais severas:
1. As ferramentas existentes fixam o ID `$30`, sem suporte parametrizado para preencher múltiplos IDs importados (`$31` e `$32`).
2. Os elementos de apresentação de seleção calculados por fórmulas simples de `ID + deslocamento` colidem diretamente com animações originais do Grupo `$2C` do KOF 2003 (por exemplo, nomes colidem com retratos originais, e retratos colidem com ícones de time).
3. A fórmula anterior de paletas (`28 + 2·ID`) colide diretamente com as paletas dos ícones de time originais (`102`–`138`) na tabela de seleção de personagens `$060DEA`.
4. A grade central de seleção não possui células nem miniaturas visuais para o trio; as linhas ocultas dos chefes não foram deslocadas; e a navegação do cursor não alcança a Linha 11 sem modo desenvolvedor.
5. Os protótipos anteriores usavam fontes visuais comprometidas: um recorte de diálogo pré-luta de baixa resolução (`80×96` px) em vez de retratos de seleção completos, os tiles errados do cursor do SVC em vez dos ícones genuínos da grade, e placas de nomes costuradas letra por letra a partir de placas alheias.

Sem uma etapa de seleção dedicada e formalmente especificada, o trio não pode ser escolhido de forma limpa pelos Jogadores 1 e 2 sem artefatos visuais, colisões de animação ou vazamentos de molde.

## Solução

Guile (`$30`), Dhalsim (`$31`) e Chun-Li (`$32`) são integrados de forma limpa nas telas de seleção de personagem e seleção de ordem do KOF 2003 na Linha 11 (células 33, 34 e 35), posicionada logo abaixo da última linha de lutadores comuns (Linha 10: K', Maxima, Whip) e imediatamente acima das linhas deslocadas dos chefes ocultos (Linhas 12–13: Kusanagi, Adelheid, Mukai, Chizuru, Maki e segundo aleatório):

- **Navegação e Posição da Grade:** A tabela de coordenadas realocada em `$052A20` posiciona o trio em `X = 132, 156, 180` e `Y_table = 54` (`Y_top = 192..207`). Os limites de navegação normal do cursor em `$9523` e `$9556` sobem para o índice de linha `11`, permitindo apertar Para Baixo na Linha 10 para alcançar o trio e Para Baixo na Linha 11 para dar a volta suavemente para a Linha 0, sem necessidade de modo desenvolvedor (`BIOS_DEVMODE`). Os limites superiores em `$95DA` e `$95E1` são atualizados para o índice `41` para acomodar os chefes deslocados. A célula aleatória continua restrita aos 32 lutadores originais.
- **Miniaturas da Grade Central:** Dois mapas de tiles em `BACK DIR` `$012F52` (sub-ID 2, mapa `$12` em `$2DD328`, ampliado para `5×12` tiles; e sub-ID 3, mapa `$13` em `$2DD408`, ampliado para `2×12` tiles) exibem miniaturas de `24×16` px para cada lutador. Cada célula tem uma borda de 1 px na cor de índice 15 (`$F`) envolvendo uma janela interna de `22×14` px recortada do sprite de luta parado no chão (quadro 0) de cada lutador, desenhada com 6 novos tiles na C-ROM do Espaço acrescentado e paletas livres `229`, `230` e `231` em `$060DEA`.
- **Retratos Grandes de Seleção e Faixas de Ordem:** Retratos grandes de alta resolução em `7×8` tiles (`112×128` px) e faixas verticais de `2×7` tiles (`32×112` px) para a seleção de ordem são recortados das ilustrações da tela de vitória pós-luta do SVC Chaos (Tabela 40, pose sustentada, Par Gráfico 3). Deslocamentos horizontais sub-tile (`dx = +50, +55, +39` px) entre as duas camadas do SVC são pré-deslocados e compactados diretamente em grids alinhados no Espaço acrescentado (`$80000+`). Usam o par de paletas titular (A/C) da ilustração de vitória, alocado nos slots livres comprovados da tela de seleção (`140`–`145` em `$060DEA`) e da seleção de ordem (`116`–`121` em `$060FEA`).
- **Ícones das Vagas do Time:** Os verdadeiros ícones de seleção de `32×32` px (`2×2` tiles) do tilemap `$2AFCA0` do SVC Chaos são posicionados nas caixas de time `3×2` tiles (`48×32` px) do KOF 2003 (`Y = 160`) com a primeira coluna vazia, usando os slots livres comprovados `150`–`152` (`102+ID`) em `$060DEA`.
- **Nomes e Tipografia:** Os nomes são escritos como `GUILE`, `DHALSIM` e `CHUN-LI` em `7×1` tiles (`112×16` px em `X = 12, Y = 145`, paleta 19) gerados por um Alfabeto de nomes declarado a partir das etiquetas originais do Grupo `$2C` (`$1B`–`$3F`), complementado por um glifo de hífen desenhado artesanalmente no mesmo estilo, altura e contorno da fonte nativa.
- **Eliminação de Conflitos no Grupo `$2C`:** Fórmulas de `ID + deslocamento` são substituídas por quatro tabelas de busca de 64 words (nome, retrato, ícone de time, faixa de ordem) que redirecionam os IDs importados `$30`–`$32` para novas animações (`>= 512`) num diretório realocado do Grupo `$2C` no espaço livre com banco na ROM.
- **Cores por Botão e Som:** Os botões de seleção A, B, C e D gravam os 2 bits padrão de cor no byte de seleção de time (`A = 00, B = 10, C = 01, D = 11`) para as paletas em luta, enquanto a arte de seleção sempre exibe as cores icônicas da ilustração titular A/C. O som reaproveita estritamente os efeitos nativos de interface do KOF 2003, com zero gasto de VROM ou linhas M1.
- **Pipeline Reprodutível e Entregáveis da Etapa:** As ferramentas de importação são refatoradas num instalador de infraestrutura compartilhada única e numa ferramenta por ID (`--id`). A etapa gera o Roteiro da etapa canônico (`docs/playbooks/selection.md`), a Skill da etapa (`.agents/skills/import-stage-selection/SKILL.md`), as Declarações dos lutadores (`docs/fighters/*.md`), as quatro contagens (`docs/playbooks/stage-counts.md`) e atualiza o atalho do Ensaio.

## Histórias de Usuário

1. Como dono do projeto, quero Guile, Dhalsim e Chun-Li selecionáveis na tela de seleção na Linha 11, para que o trio de Operações Especiais possa ser jogado no port nativo.
2. Como dono do projeto, quero a etapa de seleção construída estritamente sem Lutadores-molde sob a ADR 0005, para que nenhuma rotina ou dado de apresentação aponte para código privado de lutador original do KOF 2003.
3. Como dono do projeto, quero as ferramentas divididas em instalação única de infraestrutura compartilhada e preenchimento por ID com `--id`, para que qualquer ID importado possa ser gerado deterministicamente.
4. Como dono do projeto, quero provas visuais em capturas automáticas do MAME e do player nativo, para validar a fidelidade estética sem sobrecarga de testes manuais.
5. Como dono do projeto, quero nenhum dado do jogo ou asset sob direitos autorais versionado no git, respeitando rigorosamente a regra obrigatória do `AGENTS.md`.
6. Como dono do projeto, quero o atalho do Ensaio (`Jogar-Ensaio.cmd`) apontando para o novo candidato de seleção, para inspecionar a tela de seleção com dois cliques.
7. Como dono do projeto, quero um Roteiro da etapa e uma Skill da etapa produzidos ao final, para que a segunda Rodada de importação (os Shotos) execute a seleção automaticamente.
8. Como dono do projeto, quero as quatro contagens registradas nos tickets e em `docs/playbooks/stage-counts.md`, para auditar a evolução do processo entre rodadas.
9. Como Jogador 1, quero mover o cursor para baixo a partir da Linha 10 e cair diretamente sobre Guile, Dhalsim e Chun-Li na Linha 11, para a navegação parecer perfeitamente nativa.
10. Como Jogador 1, quero que apertar Para Baixo na Linha 11 dê a volta suavemente para a Linha 0, para a navegação vertical ser fluida e circular.
11. Como Jogador 2, quero navegação idêntica e independente pela Linha 11, para ambos os jogadores terem acesso igual ao trio simultaneamente.
12. Como jogador, quero ver miniaturas de `24×16` px na Linha 11 com bordas idênticas ao restante da grade, para o trio parecer visualmente integrado à grade central.
13. Como jogador, quero que as miniaturas exibam a cabeça do sprite em pé na luta, para que os rostos combinem com a estética das células originais do KOF 2003.
14. Como jogador, quero que posicionar o cursor sobre o Guile no Slot `$30` exiba seu retrato grande de vitória de `112×128` px no painel esquerdo (P1) ou direito (P2), com alta nitidez e visual autêntico de arcade.
15. Como jogador, quero que posicionar o cursor sobre o Dhalsim no Slot `$31` exiba seu retrato grande de vitória de `112×128` px, mantendo o padrão visual do Guile.
16. Como jogador, quero que posicionar o cursor sobre a Chun-Li no Slot `$32` exiba seu retrato grande de vitória de `112×128` px, integrando-a ao padrão do trio.
17. Como jogador, quero que posicionar o cursor sobre o Guile mostre a etiqueta de nome `GUILE` abaixo do retrato, identificando claramente o personagem.
18. Como jogador, quero que posicionar o cursor sobre o Dhalsim mostre a etiqueta de nome `DHALSIM` abaixo do retrato, identificando claramente o personagem.
19. Como jogador, quero que posicionar o cursor sobre a Chun-Li mostre a etiqueta de nome `CHUN-LI` com um hífen autêntico, grafando seu nome com fidelidade na tipografia do KOF.
20. Como jogador, quero que escolher Guile, Dhalsim ou Chun-Li coloque seus ícones genuínos de `32×32` px do SVC nas caixas de time escolhido (`1/2/3`), para os integrantes ficarem inconfundíveis.
21. Como jogador, quero que apertar os botões A, B, C ou D na seleção grave os bits correspondentes de cor da luta, para jogar com meu uniforme alternativo favorito.
22. Como jogador, quero que o retrato grande de seleção permaneça na cor titular da ilustração independentemente do botão pressionado, respeitando a regra nativa do KOF 2003.
23. Como jogador, quero avançar para a tela de seleção de ordem e ver as faixas verticais de `32×112` px de cada membro escolhido do trio, tornando clara a definição da ordem do time.
24. Como jogador, quero que as faixas de seleção de ordem mostrem arte recortada do retrato de vitória, mantendo a coerência visual entre as telas.
25. Como jogador, quero ouvir os efeitos sonoros nativos de interface do KOF 2003 ao mover o cursor e confirmar escolhas, para uma resposta sonora imediata e agradável.
26. Como jogador, quero que a seleção dos chefes ocultos (Adelheid, Mukai, etc.) continue funcionando nas Linhas 12–13, para que o deslocamento de linhas não quebre códigos secretos.
27. Como jogador, quero que a célula aleatória sorteie apenas entre os 32 lutadores comuns originais, impedindo o sorteio de personagens importados ainda incompletos.
28. Como colaborador, quero quatro tabelas de busca de 64 words no Grupo `$2C`, para que a inclusão de novos IDs importados nunca gere colisões de índices de animação.
29. Como colaborador, quero o Alfabeto de nomes do KOF 2003 declarado como fonte reutilizável, para que escrever os nomes dos próximos lutadores (Ryu, Ken, Dan) não exija remendar letras.
30. Como colaborador, quero as alocações de paletas em `$060DEA` e `$060FEA` documentadas com faixas exatas, para futuros lutadores alocarem paletas sem conflito.
31. Como colaborador, quero a compactação dos tiles no Espaço acrescentado para retratos de duas camadas com deslocamentos sub-tile automatizada por ferramentas, garantindo alinhamento matematicamente exato.
32. Como testador, quero um script Lua que execute sessões automatizadas e sem janela no MAME e no player nativo para salvar prints em PNG, viabilizando integração contínua.
33. Como testador, quero uma bateria pytest que valide a tabela de coordenadas realocada na ROM, para pegar regressões de coordenadas ou IDs imediatamente.
34. Como testador, quero a bateria pytest conferindo os limites do cursor em `$9523`, `$9556`, `$95DA` e `$95E1`, prevenindo travamentos de navegação.
35. Como testador, quero a bateria pytest garantindo que os mapas de tiles em `BACK DIR` `$12` e `$13` tenham dimensões corretas, apontem para o Espaço acrescentado com bordas na cor 15 e transparências certas, e atribuam paletas `229`–`231`.
36. Como testador, quero a bateria pytest assegurando que as tabelas do Grupo `$2C` mapeiem `$30`–`$32` para animações `>= 512` e preservem os originais `$00`–`$24`, protegendo a apresentação dos lutadores nativos.
37. Como testador, quero a bateria pytest conferindo se as entradas de paleta em `$060DEA`, `$060FEA` e `PALETTE_BANK` contêm valores RGB555 válidos e diferentes de zero, evitando sprites pretos ou invisíveis.
38. Como testador, quero a bateria pytest conferindo se as ferramentas com `--id 0x30`, `0x31` e `0x32` são idempotentes, garantindo que regerar os dados não corrompa a ROM.

## Decisões de Implementação

### 1. Tabela de Coordenadas da Seleção e Navegação do Cursor

- **Tabela de Coordenadas Realocada:** A tabela no endereço realocado `$052A20` define 42 células (33 células comuns originais `0`–`32`, 3 novas células do trio `33`–`35` e 6 células de chefes deslocadas `36`–`41`).
- **Posição das Células da Linha 11:**
  - Guile (Slot `$30`, célula 33): Coluna 0, `X = 132`, `Y_table = 54` (`Y_top = 192..207`).
  - Dhalsim (Slot `$31`, célula 34): Coluna 1, `X = 156`, `Y_table = 54` (`Y_top = 192..207`).
  - Chun-Li (Slot `$32`, célula 35): Coluna 2, `X = 180`, `Y_table = 54` (`Y_top = 192..207`).
- **Espaço Vertical na Tela:** Por decisão do dono em 24/11/2026, a origem da grade fica em `Y_top = 16`. Todas as linhas e seus cursores sobem 16 px. A Linha 11 ocupa `Y_top = 192..207`, deixando `TIME COUNT` e os dígitos centralizados no rodapé (`208..223`).
- **Limites do Cursor na ROM:**
  - O índice de linha máximo no código em `$9523` e `$9556` sobe de `10` para `11`.
  - Apertar Para Baixo na Linha 10 leva à Linha 11, e Para Baixo na Linha 11 volta à Linha 0. Não é necessário modo de desenvolvedor (`BIOS_DEVMODE`).
  - Os limites de células em `$95DA` e `$95E1` expandem para o índice `41` (cobrindo as células 36–41 dos chefes deslocados).
  - A chave liga/desliga de células importadas e a regra da célula aleatória (sorteando somente entre os 32 lutadores comuns originais) continuam ativas.

### 2. Miniaturas das Células da Grade Central

- **Ampliação dos Mapas em `BACK DIR` `$012F52`:**
  - Os mapas de fundo da grade central são ampliados na ROM: Sub-ID 2 (`$013098`, `X = 124, raw Y = 32`, mapa `$12` em `$2DD328`) cresce de `5×11` para `5×12` tiles. Sub-ID 3 (`$0130DA`, `X = 148, raw Y = 32`, mapa `$13` em `$2DD408`) cresce de `2×11` para `2×12` tiles.
- **Anatomia em Pixels da Célula:** Cada célula mede `24×16` px e ocupa 1,5 tile horizontal (um tile esquerdo de 16 px e meio tile direito de 8 px). O meio tile direito coloca as colunas de pixel `0..7` nos bytes `32..63`, enquanto as colunas `8..15` (bytes `0..31`) recebem a cor 0 (transparente), permitindo que a coluna central sobreposta em `X = 148` desenhe sem cortes.
- **Borda e Janela de Rosto:** Cada célula tem borda de 1 px na cor de índice 15 (`$F`) em torno de uma janela interna de `22×14` px.
- **Fonte da Arte e Espaço Gráfico:** A janela interna é preenchida com um recorte de `22×14` px da cabeça do quadro 0 da pose parada em luta de cada personagem. Isso requer 6 novos tiles na C-ROM gravados no Espaço acrescentado (`$80000+`).
- **Alocação de Paleta:** As células usam as entradas livres comprovadas `229`, `230` e `231` (`$E5`–`$E7` em `$060FB4`–`$060FB9`) da tabela da seleção `$060DEA`, que sofrem fade-in automático pela rotina nativa `BACK DIR` `$014398`.

### 3. Retratos Grandes de Seleção e Faixas da Seleção de Ordem

- **Fonte da Arte:** Ilustrações da tela de vitória pós-luta do SVC Chaos (Tabela 40 em `$071418`, Passo 1, pose sustentada, Par Gráfico 3). Substitui o antigo recorte do rosto de diálogo.
- **Janelas de Recorte Comprovadas:**
  - Guile (`$30`): Retrato usa colunas `3..9` da Camada 1 (`13×8` em `$3ED69C`) e colunas `0..6` da Camada 2 (`9×6` em `$3ED738`, `dx = +50` px). Faixa de ordem usa colunas `4..5` da Camada 1 (linhas `0..6`) e colunas `1..2` da Camada 2.
  - Dhalsim (`$31`): Retrato usa colunas `3..9` da Camada 1 (`15×8` em `$3ED75A`) e colunas `0..6` da Camada 2 (`9×8` em `$3ED772`, `dx = +55` px). Faixa de ordem usa colunas `5..6` da Camada 1 (linhas `0..6`) e colunas `2..3` da Camada 2.
  - Chun-Li (`$32`): Retrato usa colunas `4..10` da Camada 1 (`15×8` em `$3ED618`) e colunas `1..7` da Camada 2 (`8×8` em `$3ED630`, `dx = +39` px). Faixa de ordem usa colunas `6..7` da Camada 1 (linhas `0..6`) e colunas `4..5` da Camada 2.
- **Alinhamento e Compactação Sub-Tile:** Como a Camada 2 no SVC possui deslocamentos em pixels (`dx = +50, +55, +39` px; `dx mod 16 = 2, 7, 7` px) sobre a Camada 1, enquanto os quadros multicamada do Grupo `$2C` do KOF 2003 compartilham uma única origem `(X = 6, Y = 32)`, a ferramenta de extração desloca e compacta os pixels da Camada 2 diretamente em grids alinhados de `7×8` e `2×7` tiles no Espaço acrescentado (`$80000+`).
- **Paletas Utilizadas:** Arte exibida no par titular A/C das ilustrações de vitória (`$23EC`/`$23ED` Guile, `$23F0`/`$23F1` Dhalsim, `$23E8`/`$23E9` Chun-Li em `$5A9938+`).
- **Entradas nas Tabelas de Estágio:**
  - Retratos grandes na tabela `$060DEA` usam os slots livres comprovados `140`–`145` (`$8C`–`$91` em `$060F02`–`$060F0D`): Guile `140`/`141`, Dhalsim `142`/`143`, Chun-Li `144`/`145`.
  - Faixas de ordem na tabela `$060FEA` usam os slots livres comprovados `116`–`121` (`20 + 2·ID`, `$74`–`$79` em `$0610D2`–`$0610DD`): Guile `116`/`117`, Dhalsim `118`/`119`, Chun-Li `120`/`121`.

### 4. Ícones das Vagas do Time

- **Fonte da Arte:** Verdadeiros ícones da grade de seleção do SVC Chaos no tilemap `$2AFCA0` (Par Gráfico 0):
  - Guile (`$30`): Tiles `$0C219, $0C21A, $0C225, $0C226`, paleta `$26C3` (`$5AFD98`).
  - Dhalsim (`$31`): Tiles `$0C203, $0C204, $0C20F, $0C210`, paleta `$26C4` (`$5AFDB8`).
  - Chun-Li (`$32`): Tiles `$0C201, $0C202, $0C20D, $0C20E`, paleta `$26C2` (`$5AFD78`).
- **Estrutura dos Quadros:** Ícones medem `32×32` px (`2×2` tiles) e ficam centralizados nas caixas de time de `3×2` tiles (`48×32` px) do KOF 2003 (`X = 12/48/84` P1, `X = 274/238/202` P2, `Y = 160`) com a primeira coluna vazia (`masks = [0x00, 0x03, 0x03]`).
- **Alocação de Paleta:** Mapeados para os slots livres `150`–`152` (`102 + ID` = `$96`–`$98` em `$060F16`–`$060F1B`) da tabela da seleção `$060DEA`.

### 5. Nomes e Tipografia

- **Motor do Alfabeto de Nomes:** Nomes são gerados usando o Alfabeto de nomes do KOF 2003 extraído das etiquetas do Grupo `$2C` (`$1B`–`$3F`). Um novo glifo de hífen desenhado no mesmo estilo, contorno e altura é adicionado ao alfabeto.
- **Dimensões e Posição:** Rótulos de `7×1` tiles (`112×16` px) posicionados em `X = 12, Y = 145` (P1) e espelhados em P2, usando a paleta nativa 19.
- **Textos Gerados:** `GUILE`, `DHALSIM` e `CHUN-LI`. Fica descartado recortar letras de placas avulsas.

### 6. Arquitetura de Animação do Grupo `$2C` e Tabelas de Busca

- **Eliminação de Conflitos:** As leituras diretas por `ID + deslocamento` são substituídas por quatro tabelas de busca de 64 words:
  1. Tabela de busca de nomes.
  2. Tabela de busca de retratos grandes.
  3. Tabela de busca de ícones de time.
  4. Tabela de busca de faixas de ordem.
- **Diretório Realocado em Espaço Bancado:** Para lutadores originais `$00`–`$24`, as tabelas retornam os índices originais. Para os IDs importados `$30`–`$32`, retornam novos índices (`>= 512`) apontando para um diretório realocado em espaço livre com banco na ROM (`$716FB8`–`$8FFFFF`), respeitando o teto de 1.024 entradas em `$10758`.
- **Formatos de Quadro:** Os registros de quadros usam Formato 1, 8 ou 10 multicamada apontando para tiles no Espaço acrescentado (`$80000+`) e atributos de paleta corretos da etapa.

### 7. Cores por Botão e Áudio

- **Mapeamento de Cores por Botão:** Botões A, B, C e D gravam 2 bits de cor na RAM em `$107D0C` e `$107D0F` (`A = 00, B = 10, C = 01, D = 11`) para as paletas em luta nas etapas futuras.
- **Disciplina de Áudio:** A seleção toca unicamente efeitos sonoros nativos de interface do KOF 2003 (navegação do cursor e confirmação). Zero páginas de VROM e zero linhas do descritor M1 são consumidas nesta etapa.

### 8. Arquitetura das Ferramentas e Entregáveis

- **Estrutura das Ferramentas CLI:** Scripts em `tools/kof2003/import_slot/` são divididos em:
  - `--install-shared`: Instala as tabelas realocadas, patches de navegação e diretórios uma única vez.
  - `--id <hex_id>`: Preenche dados, paletas e quadros para um slot importado específico.
- **Entregáveis da Etapa:**
  - **Roteiro da Etapa:** `docs/playbooks/selection.md` com as 6 seções canônicas do ticket 03.
  - **Skill da Etapa:** `.agents/skills/import-stage-selection/SKILL.md` com revelação progressiva.
  - **Declarações dos Lutadores:** Arquivos em `docs/fighters/guile.md`, `dhalsim.md` e `chunli.md`.
  - **Quatro Contagens:** Anotadas nos tickets e consolidadas em `docs/playbooks/stage-counts.md`.
  - **Atalho do Ensaio:** Raiz `Jogar-Ensaio.cmd` apontada para a ROM gerada com a nova seleção.

## Decisões de Teste

### O que Faz um Bom Teste

Um bom teste valida o comportamento externamente observável e a integridade de dados na ROM, nunca variáveis e rotinas efêmeras de código interno. Os testes devem comprovar que a ROM gerada cumpre as especificações de hardware do Neo Geo, estruturas de tabela, limites de navegação e padrões visuais sem exigir arquivos protegidos versionados no git.

### Seam 1: Verificação Visual Automatizada com MAME sem Janela (Seam Mais Alto)

O seam principal de aceitação consiste num executor automatizado no MAME ou player nativo conduzido por script Lua:
- Captura prints em PNG quadro a quadro:
  1. Visão geral da grade: Confere a grade central de 12 linhas com a Linha 11 exibindo as miniaturas `24×16` px de Guile, Dhalsim e Chun-Li acima dos chefes ocultos.
  2. Cursor e escolha: Confere P1 e P2 navegando até a Linha 11, escolhendo cada lutador e exibindo os retratos grandes `112×128` px, nomes autênticos (`GUILE`, `DHALSIM`, `CHUN-LI`) e ícones de time `32×32` px nas caixas `1/2/3`.
  3. Seleção de ordem: Confere a exibição correta das faixas `32×112` px para os três personagens.
- Esses prints formam a prova visual definitiva para aprovação do dono, dispensando testes manuais maçantes.

### Seam 2: Bateria de Testes Automatizada no Pytest (Integridade da ROM)

Uma bateria de testes determinística no pytest verifica as estruturas binárias na ROM e interfaces de linha de comando:
- **Geometria da Seleção e Limites:** Confere se a tabela `$052A20` contém as coordenadas certas para a Linha 11 (`33..35`) e chefes (`36..41`), e se os limites em `$9523`/`$9556` são `11` e em `$95DA`/`$95E1` são `41`.
- **Mapas de Fundo da Grade:** Confere dimensões ampliadas dos mapas `$12` e `$13`, referências a tiles no Espaço acrescentado com borda na cor 15 e transparências certas, e atribuição das paletas `229`–`231`.
- **Roteamento do Grupo `$2C`:** Confere se as quatro tabelas de busca preservam `$00`–`$24` e apontam `$30`–`$32` para animações `>= 512`.
- **Validade dos Registros de Quadros:** Valida se os registros bancados usam cabeçalhos Formato 1/8/10 válidos, tiles no Espaço acrescentado (`$80000+`) e paletas certas (`19` nome, `140`–`145` retrato, `150`–`152` ícone, `116`–`121` faixa).
- **Alfabeto de Nomes:** Confere se a escrita de `GUILE`, `DHALSIM` e `CHUN-LI` gera sprites de 7 tiles exatos com o hífen desenhado.
- **Validação de Paletas:** Confere se as tabelas `$060DEA` e `$060FEA` apontam para palavras RGB555 válidas e não-nulas no `PALETTE_BANK`.
- **Idempotência das Ferramentas:** Confere se rodar as ferramentas com `--id 0x30`, `0x31` e `0x32` repetidamente produz saída idêntica byte a byte.

### Precedentes

- Testes sintéticos existentes em `tools/kof2003/growth/tests/` e `tools/kof2003/import_slot/tests/`.
- Infraestrutura de captura automatizada em `tools/kof2003/match/svc_capture.py` e scripts Lua.
- Testes de realocação de tabela de seleção em `tools/kof2003/import_slot/selection_table.py`.

## Fora do Escopo

- Animações e rotinas de introdução de luta, seleção de líder e falas de round (etapa 2).
- Poses de luta parado, andar, pular e caixas de colisão (etapas 3 e 4).
- Golpes normais, golpes de comando, especiais, supers e Leader Supers.
- Placa de nome na camada fixa do placar em luta (etapas de luta).
- Perfis de voz dos personagens, extração de VROM e descritores M1.
- Redesenho completo da tela de seleção para widescreen (após a 2ª rodada).
- A segunda Rodada de importação (os Shotos: Ryu, Ken, Dan).

## Notas

- **Pares Gráficos da Chun-Li:** Enquanto os sprites de luta da Chun-Li cruzam os Pares Gráficos 1 e 2 do SVC, sua ilustração de vitória está inteiramente no Par Gráfico 3 e seu ícone de seleção no Par 0, não sofrendo restrições de corte entre arquivos.
- **Expansão Vertical Futura da Grade:** A grade já começa em `Y_top = 16`; a Linha 11 ocupa `192..207` e o relógio ocupa `208..223`. Adicionar a Linha 12 exige uma nova decisão de layout que preserve espaço para o relógio. Não repetir o deslocamento `32→16` nem colocar a nova linha sobre o rodapé.

## Verified source corrections (2026-11-24)

The owner authorized correcting proven source-address errors and retaining their causes and lessons. The SVC map at `$2AFCA0` is column-major and has no separate header; reading it as a header-bearing map led to wrong fighter identities. Dhalsim uses tiles `$0C203/$0C204/$0C20F/$0C210`, palette `$26C4` at `$5AFDB8`; Chun-Li uses `$0C201/$0C202/$0C20D/$0C20E`, palette `$26C2` at `$5AFD78`. Guile's icon parameters remain correct. An intermediate agent identification of `$0C21D/$26C7` as Dhalsim was also wrong: that is Sagat; the owner supplied the correction. Never accept identity from tile geometry or a plausible palette alone: show labeled donor previews and confirm against the actual character.

Chun-Li's held Table 40 Layer 1 is `$3ED618` (`15×8`), reached through animation `$CE`, held step 1; the previously listed `$3ED5AC` descriptor does not identify that held layer. Layer 2 remains `$3ED630`. Follow the binary step chain instead of selecting a nearby descriptor by address. The authentic portraits and strips still use the specified crop windows and sub-tile shifts.

Private evidence: `private/work/special-ops-selection/dhalsim/trio-source-comparison.png`, the per-fighter previews and the runtime capture records referenced in tickets 04–06. No images or source bytes are tracked.

_PT-BR:_

_O dono autorizou corrigir endereços comprovadamente errados e registrar causa e aprendizado. O mapa do SVC em `$2AFCA0` é organizado por colunas e não tem cabeçalho separado; tratá-lo como mapa com cabeçalho levou à identificação de personagens errados. Dhalsim usa `$0C203/$0C204/$0C20F/$0C210`, paleta `$26C4` em `$5AFDB8`; Chun-Li usa `$0C201/$0C202/$0C20D/$0C20E`, paleta `$26C2` em `$5AFD78`. O ícone do Guile estava correto. A identificação intermediária de `$0C21D/$26C7` como Dhalsim também estava errada: era Sagat; o dono forneceu a correção. Geometria e paleta plausível não confirmam identidade: é preciso mostrar prévias identificadas e conferir o personagem real._

_A Camada 1 da pose mantida da Tabela 40 da Chun-Li está em `$3ED618` (`15×8`), seguindo a animação `$CE`, passo mantido 1; o descritor anteriormente listado em `$3ED5AC` não identifica essa camada. A Camada 2 continua em `$3ED630`. O aprendizado é seguir a cadeia binária de passos, em vez de escolher um descritor próximo pelo endereço. As janelas de recorte e deslocamentos sub-tile especificados continuam válidos._

_As provas ficam em `private/work/special-ops-selection/dhalsim/trio-source-comparison.png`, nas prévias de cada lutador e nos registros de captura referenciados nos tickets 04–06. Nenhuma imagem ou byte de origem é versionado._

## Owner-approved footer and name overlay (2026-11-24)

The owner approved all three donor-art previews, then requested TIME COUNT below all fighters and chose to move the center grid up 16 px. Grid BACK objects retain raw Y=32 (the twelfth row lifts their top by 16 px because they are bottom-anchored), the trio cursor-table Y is 54, and native clock objects move down 192 px. This supersedes the earlier decision to leave all original grid coordinates unchanged. A future row must revisit the footer budget. The owner also requested a future keyboard-arrow crop-adjustment tool; it is recorded in the trio map, outside these tickets.

Runtime captures exposed two native presentation requirements: a held step needs its terminating control word, and the name must draw ahead of the full-height donor portrait. New held records use native control `$8000`; names use `$9000` (native foreground-queue bit 4), and native font palette colour 2 supplies an opaque black label background. Frame masks remain MSB-first (`$80` for a one-row name; `$C0` for a two-row icon), as verified in native ROM records. The illustrative low-bit masks `[0,3,3]` describe occupied rows, not encoded mask bytes.

_PT-BR: O dono aprovou as três prévias e depois pediu TIME COUNT abaixo de todos, escolhendo subir a grade central 16 px. Os objetos BACK mantêm Y bruto=32 (a 12ª linha sobe o topo 16 px porque o fundo é ancorado pela base), o trio usa Y=54 na tabela de cursor e os objetos nativos do relógio descem 192 px. Isso substitui a decisão anterior de manter as coordenadas de todas as células originais. Uma linha futura terá de rever o espaço do rodapé. A ferramenta futura de ajuste com setas está registrada no mapa, fora destes tickets._

_As capturas revelaram dois requisitos nativos: terminar os registros de pose mantida com o controle próprio e desenhar o nome à frente da arte completa. As poses usam `$8000`; os nomes usam `$9000` (bit 4 da fila de primeiro plano) e a cor 2 da paleta nativa da fonte fornece fundo preto opaco. As máscaras codificadas continuam com bits altos (`$80` no nome, `$C0` no ícone), como verificado na ROM. A notação `[0,3,3]` descrevia linhas ocupadas, não os bytes codificados._

Runtime lesson: decreasing BACK OBJ raw Y to 16 moved the expanded grid down, contrary to the requested visual direction. Screenshot inspection caught this; retaining raw Y=32 with the taller map places its top at screen Y=16. Tests now distinguish the encoded bottom anchor from the visual top. / _Aprendizado: reduzir Y bruto do BACK OBJ para 16 desceu a grade ampliada, no sentido contrário ao pedido. A inspeção da captura pegou o erro; manter Y bruto=32 no mapa mais alto posiciona o topo visual em Y=16. Os testes distinguem agora a âncora codificada do topo na tela._
