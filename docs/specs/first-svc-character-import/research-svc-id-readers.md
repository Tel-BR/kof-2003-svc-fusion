# What SVC Chaos reads by a fighter's ID (static inventory, wayfinder 28)

_Research note for [ticket 28](../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md),
started 2026-11-20. Addresses are offsets in the validated decrypted program file; only addresses,
sizes, counts and fighter IDs are recorded, and the listings stay in `private/work/svc-readers/`.
A Portuguese version follows. **Status: the static inventory of what was asked is done; run-time
confirmation and the gaps in §4 are open.** The readers of the fighter object's ID, the tables creation copies by ID and who reads those
rows (2.4), the frame and palette lookups (2.5), the sound readers (2.6), the per-fighter lists and
routines (2.7) and the readers of the team slot (2.8) are inventoried. Command lists and
command → action tables are **not** indexed by the fighter ID anywhere the static follow reaches (§3)._

## Method

MAME cannot see the game read work RAM (taps and `-debug` watchpoints: see the header of
`tools/kof2003/match/svc_id_readers.lua`), so the readers were found in the program instead:

```
py -3 -m pip install capstone
py -3 -m match.svc_id_static ..\..\private\work\decryption-mame\results\svc-learned-maincpu.bin ..\..\private\work\svc-readers\static
```

(from `tools/kof2003`; `--also 0x70` or `--also a5:0x2c34` follow more offsets, `--range` limits the report).
It sweeps the 68000 code, lists every instruction that touches the ID offsets of a fighter object, and
follows the loaded value forward to the tables it indexes. Three more modes answer the second half of the
ticket (each writes one more TSV under `private/`):

- `--through 0x1a6` follows a pointer stored in the object (the data block) to every use of what it points
  to, through `lea` and copied registers (`through.tsv`); `--through a5:0x2c24,a5:0x2c48` does the same from
  the address of a team slot.
- `--lookup 0x25c70,0x25c86` lists the calls to routines that pick a row by ID for their caller, with the
  table (`a0`) and row size (`d0`) loaded just before (`lookups.tsv`).
- `--also` with `a5:` offsets or object offsets follows copies made at creation (`+$64`, `+$F1`–`+$F3`,
  `+$DA`, `$4E50`).

Reference sweep: capstone 5.0.9 for Windows gives 110,134 instructions and reproduces `uses.tsv` and
`tables.tsv` of the first run byte for byte. A Linux build of capstone decoded the same file into a different
count (124,364), so every number below comes from the Windows sweep. Three facts about the file that cost time:

- MAME's export stores every 16-bit word **byte-swapped** (the reset vector's stack pointer only reads as a
  work-RAM address after swapping); the tool puts it right. Offsets are unchanged.
- The code is **`$000000`–`$07FFFF`** (about 2,500 `rts`); `$080000` upward is data, and a sweep through
  it produces false readers.
- The word at **`+$70`** is every object's type or state (a menu counter, an effect's kind), so it is not
  an ID reader by itself; only code known to run on fighter objects tells it apart.

## 1. Identity

| Item | Where |
|---|---|
| Fighter objects | `$10A100` (P1) and `$10A380` (P2), `$280` apart; `a4` holds the current object in the fighter code |
| Team data (RAM base `a5` = `$108000`, so `$2C24(a5)`) | P1 `$10AC24`, P2 `$10AC48` (`$24` apart). Creation (`$17E44`–`$17E82`) reads the member index at `+$03` (only when `$10AC23` bit 0 is set, else 0), the colour byte at `+$08+index`, the **ID at `+$0C+index`** (three members, `$10AC30`–`$10AC32` for P1) and a byte at `+$11` clamped to 2 |
| ID in the object | **`+$71`** (byte; the word `+$70` is `$00`:ID), written once, by `$17E68`, from the team data. No code reads an ID back from `+$77` of a fighter object. The sites that touch `+$77` are on `a3`, an object not shown to be the fighter, and are input handling (they read `$1(a6)` and test bits 6 and 7, `$01DB20`–`$01DBD8`, `$051334`–`$051350`); the only other use is the 16-byte block `+$6F`–`+$8D` (odd bytes, so `+$71` and `+$77` both) saved to and restored from `$10D268` (`$10D278` for P2) by `$2697A`/`$269CE`. So the earlier "copy at `+$77`" is **unconfirmed**: nothing indexes by it |
| Mapped ID | **`+$1D6`**, set at `$17EBA` from the 38-byte table at **`$17ED6`** indexed by the word at `+$70`: 36 identity entries (`$00`–`$23`) plus two more (`$24`, `$FF`). Guile `$13` maps to itself. This is SVC's own presentation-map-like indirection: every identity test and most movement tables below read `+$1D6`, not `+$71` |
| Premultiplied IDs | `$17C60`–`$17C78` stores ID×2, ×4, ×8 and ×16 as words at **`+$180`, `+$182`, `+$184`, `+$186`** (the earlier "ID doubled at `+$181`" is the low byte of `+$180`). Tables read through them below |
| Roster size | **36 IDs, `$00`–`$23`**, in every table spaced by row size; Guile is `$13` (20th) |

## 2. Tables indexed by the ID

### 2.1 Copied into the fighter at creation (`$17CC0`–`$17E3C`, helper `$17EFC` copies `row size` bytes from `base + ID × row size`)

All have 36 rows. "Alt" is used for the second side (`+$171` bit 7 set). The destination is an offset in the
fighter's data block (`a2`). Guile's row is `base + $13 × row`.

| Base (alt) | Row | Table size | Block + | Guile row |
|---|---|---|---|---|
| `$0A695E` | 4 | 144 | `$000` | `$0A69AA` |
| `$0A69EE` | 8 | 288 | `$004` | `$0A6A86` |
| `$0A6B0E` | 2 | 72 | `$010` | `$0A6B34` |
| `$0A6B56` | 10 | 360 | `$012` | `$0A6C14` |
| `$0A6CBE` | 18 | 648 | `$01C` | `$0A6E14` |
| `$0A712A` (`$0A7A2A`) | 64 | 2,304 | `$0A2` | `$0A75EA` (alt `$0A7EEA`) |
| `$0A952A` (`$0A9E2A`) | 64 | 2,304 | `$0E2` | `$0A99EA` (alt `$0AA2EA`) |
| `$0A7066` | 2 | 72 | `$122` | `$0A708C` |
| `$0A6F46` (`$0A6FD6`) | 4 | 144 | `$124` | `$0A6F92` (alt `$0A7022`) |
| `$0A70F6` | 1 | 36 | `$128` | `$0A7109` |
| `$0A832A` (`$0A8C2A`) | 64 | 2,304 | `$138` | `$0A87EA` (alt `$0A90EA`) |
| `$0AA72A` (`$0AB02A`) | 64 | 2,304 | `$178` | `$0AABEA` (alt `$0AB4EA`) |
| `$0A70AE` | 2 | 72 | `$1B8` | `$0A70D4` |

Per-opponent rows: **`$0AB92A`**, `$A8` bytes per fighter (42 entries of 4 bytes), 36 rows, ends `$0AD0CA`; the copy
(`$17F0A`, at `$17CE6`) takes 4 bytes at `ID × $A8 + opponent ID × 4`, where the opponent's ID is the word at
`+$70` of the object at `+$B6`; destination block + `$00C`. Guile's row is `$0AC5A2`.

### 2.2 Read on every use

| Reader | What | Size / count |
|---|---|---|
| `$14C12` | Per-fighter dispatch: word offsets at **`$14C2E`** indexed by `+$1D6`×2, then `jmp` | 36 words (`$14C2E`–`$14C75`); **every entry points at the same routine, `$14C76`**, so there is no per-fighter code here |
| `$14D2A`, `$152B0`, `$1572C` | Flag byte table **`$0A65BA`** by `+$1D6` | 36 bytes; set for IDs `$09`, `$1A`, `$20` only (not Guile) |
| `$15B3E` (call `$1BBD2`) | Membership in the 64-bit set at **`$0A65DE`** by the opponent's `+$1D6` | 2 longs; 26 members; Guile is a member |
| `$158DE` | Pair matrix: `$232800` (alt `$833800`, the second ROM bank state) `+ {0, $1440, $2880}` (three variants chosen from the opponent's state) `+ ID × $90 + opponent ID × 4` | 3 × 36 × 36 entries of 4 bytes (distance bands: the code compares the horizontal distance with four bytes) |
| `$15D2E` | 4 KiB block per fighter: `$201000` (alt `$802000`) `+ ID × $1000 + …` | 36 × `$1000` bytes in the banked ROM; decision data for the computer opponent (2.4) |
| `$0180B8` | 16 bytes per fighter at `$0180EA` (alt `$0180DA`) by `+$186`; reads 4 bytes into `+$27A` | 36 × 16 |
| `$019C6C` | Words at `$019CDE` by `+$186` and a state | 36 × 16 |
| `$017E96` | Pair of longs at `$0AD4BA`/`$0AD4BE` by `+$186` and a state | 36 × 16 |
| `$01B064` | Words at `$01B1F8` by `+$180` | 38 words (36 + 2 extra, the last is `$FFFF`) |
| `$01B130` | Longs at `$01B168` by `+$182` | 36 longs |
| `$026D46` | Words at `$026D72` by `+$180` | 38 words |
| `$02A82E` | Longs at `$02AB40` by `+$182` | 36 longs |
| `$01C81C`, `$0298CC`–`$0298E8` | `adda.w +$180` into pointers | sound tables, resolved in 2.6 |

### 2.3 Identity tests (`+$1D6` compared with a literal ID)

31 comparisons in 15 places (`$014CA0`, `$0153DA`, `$015A48`–`$015C26`, `$0178FC`, `$01790E`) against IDs
`$01`, `$03`, `$09`, `$0A`, `$0D`, `$11`, `$12`, `$14`, `$15`, `$17`, `$1A`, `$1D`. Two more tests on the word at `+$70`
(`$01ADD0`–`$01AE94`, IDs `$09` and `$1A`). **Nothing in the program compares an ID with `$13`:
Guile has no ID-specific branch**, which is the SVC side of "is anything special-cased for him".

### 2.4 Who reads the rows creation copies (the data block at `+$1A6`)

The rows of 2.1 land in a data block whose address sits in the fighter object at **`+$1A6`**: `$10CE60` for
P1 and `$10D024` for P2 (`$1C4` apart; set at `$17B80` and `$17BC8`, and `a2` in 2.1). No other code names
those addresses. `--through 0x1a6` follows the pointer from each of the 111 loads of `+$1A6` (the follow is
by offset, so the objects a fighter spawns, which copy the pointer at `$25AA4`, are included) and finds
**136 uses in 106 routines**, plus 29 calls made while the pointer is held (to 14 routines: creation, the two
rescale routines below, the arithmetic helper they share, and eight others, all opened, none of which touches
the rows). Of the 136 uses, 31 in 4 routines reach the rows; the other 105 do not:

| Rows (block offset, size) | Read by | What the reader does |
|---|---|---|
| `$000` (4), `$004` (8), `$012` (10), `$01C` (18) | `$01CD58` | rescales the values in place (reads and writes at `$000`, `$004`, `$008`, `$014`, `$01E`, `$026`, `$02A`) |
| same four | `$01CE00` | copies the same four rows again from the ROM tables of 2.1 (a refresh) |
| `$000`, as a copy at `+$64` | `$01ABF0`, `$01AD20`, `$0333D8` | read the copy; `+$64` is shared with other object types, so those three are not shown to be fighter code |
| `$0A2`, `$0E2`, `$138`, `$178` (64 each; the alternates for the second side) | `$019FD4` | takes one byte from the **opponent's** block at the index held in `+$EF` of the object at `+$B2`, halves a non-zero value (never below 1): one value per attack index |
| `$122` (2), `$1B8` (2) | `$01A2A0` | through copies made at creation (`$123` → `+$144`, `$1B9` → `+$14C`): the recovery step and interval of two gauges at `+$13E` and `+$146` (capped) |
| `$124` (3 of 4 bytes) | `$01A21C`, `$01A23C`, `$01A25C` | through `+$F1`–`+$F3` (set at `$17DC2`–`$17DCE`): each lowers one byte of the block by a step chosen by how full a gauge is (`+$138`, `+$13E`, `+$146`, set at creation) |
| `$00C` (per-opponent row), `$010`, `$128` | none found | not read through the pointer, nor through a copy that was followed |

The other 105 uses are in 102 small routines, 95 writes and 10 tests, at 21 offsets creation does not fill
(the odd bytes `$6F`–`$8D` and `$1BA`–`$1C2`): each sets or tests one flag, in runs of identical routines from
`$0149FA` to `$016F64`. That is run-time state kept in the block, not per-ID data.

The 4 KiB blocks of `$15D2E` (2.2) are decision data: the routine picks `$201000` (`$802000`, second bank
state) `+ mapped ID × $1000 +` an offset from the level and the opponent's state, draws a random byte from
`$000808` (the game's generator) and compares it with thresholds in the tables at `$0A6626` and `$0A6656`,
then sets `+$172`. It is consistent with the computer opponent's choices; it was not run.

### 2.5 Frames and palettes by ID

**Frames.** The routine at **`$025C70`** sets the frame pointer `+$C2` to `table + map[ID] × row size` and
`+$C6` to the row size, from the table in `a0` and the size in `d0`; **`$025C86`** does the same with the
opponent's ID (the object at `+$B6`). The map is the byte table at **`$025C94`** (38 entries: identity for
`$00`–`$23`, then two more; Guile `$13` maps to itself). `--lookup 0x25c70,0x25c86` finds **197 calls in 172
routines** (176 with the fighter's own ID, 21 with the opponent's), 196 with both table and size set just
before and **195 distinct tables**, one per action, at `$250EF0`–`$29AF00` in the banked window, with row
sizes from 4 to `$B8` bytes (31 different sizes). 170 of the 194 gaps between consecutive tables are exactly 36
rows, which is the roster again. Guile's record in each is `table + $13 × size`; the list (call, table, size,
routine) is `private/work/svc-readers/lookup-frames/lookups.tsv`. This is the directory of "what Guile does in
each action"; what the records hold was not read here.

**Palettes.** The colour byte of the team slot is copied to the object at **`+$DA`** at creation (`$17E62`).
`$0034F6` and `$003532` build a palette number from it: `ID × $80 + colour × $10 +` a mode offset (byte table at
`$003526` by `$2BDC(a5)`) `+ $100`, and pass it with 8 slots to the palette copy routines (`$003D6C`, `$0040BA`);
`$0034DC` builds a second number from `ID × $40 + $1300`. Two more routines read `+$DA` (`$071108`, `$0747EC`;
not shown to be fighter code). The palette data itself is in the banked region ([ticket 05](../../wayfinder/guile-adelheid-slot/tickets/05-guile-svc-inventory.md):
`0x577538`, `0x577738`); the copy routines' source was not traced.

**In-fight presentation pair.** `$017E84` copies a pair of longs from `$0AD4BA`/`$0AD4BE` (16 bytes per fighter,
the state picks 8 of them, read through `+$186`) to `$4E50(a5)` (P1) or `$4E58(a5)` (P2); `$0185AC` reads them
and uses the first as an address in a drawing routine. They are per-ID pointers for something drawn during the fight.

### 2.6 Sound by ID

Sound requests go through `$008476` (`$0084AA` is the conditional variant): the number in `d0` indexes the word
table at **`$0A283C`**, and the word is queued at `$4440(a5)`. Guile's block of 80 rows in [ticket 30](../../wayfinder/guile-adelheid-slot/tickets/30-guile-svc-remaining-sounds.md)
(`$0A3BBC`) is sound numbers 2,496–2,575 of that table (arithmetic only). What chooses a number by fighter:

| Reader | What it does | Tables (Guile's entry = base + `$26` for the word tables) |
|---|---|---|
| `$01C81C` | plays the word at `+$180` (ID × 2) of the table in `a0` | callers `$01C614` (`$0AF186`), `$02AB38` (`$0AF478`), `$02BC34` (`$0AF1CE`), `$02DE22` (`$0B0416`), `$02E40E`/`$02E440` (tables picked at run time through `$02EABA` and `$02EB9E`) |
| `$01C828` | byte of the table in `a0` by `+$70`, doubled, indexes the word list in `a1` | 14 callers in `$02A6C6`–`$02EC8E`; byte tables at `$02A6F4`, `$02A786`, `$02A802`, `$02ACC4`, `$02EC58` and more behind pc-relative loads |
| `$0298BA` | reads one word from each of three tables by `+$180` into `+$1BC`, `+$1BE`, `+$1C0` (and sets the byte at `+$1BB` to 3); plays the first one itself, or not, depending on a test of the word at `+$70` against the list at `$02996E` | 36-word tables `$0AF310`, `$0AF358`, `$0AF3A0`; `$01C866` plays whichever of the three words is non-zero later, through the conditional variant `$0084AA` |
| `$026D46` | plays one word per fighter | 38 words at `$026D72` by `+$180` |

All of them are per-fighter words picking shared sound numbers, so a fighter's own samples come from rows of
the global table; nothing here is a reader by Guile's `$13`.

### 2.7 Per-fighter lists and routines

| Where | What | Notes |
|---|---|---|
| `$01B1F8` (read at `$01B064`, entered from `$01AFD0`) | 38 word offsets by `+$180`, all distinct, added to the table address and jumped to | per-fighter code; Guile's entry leads to a branch to the shared default (`$01B846`), like the entries beside it |
| `$01B168` (read at `$01B130`) | 36 longs by `+$182`, 5 distinct targets: lists of words ended by `$FFFF` | Guile is on the shared default list, as are 31 others |
| `$02AB40` (read at `$02A82E`) | 36 longs by `+$182`, 11 distinct target routines, jumped to | Guile is on the shared default, as are 25 others |
| `$14C2E` (2.2) | 36 words, one routine | no per-fighter code |

### 2.8 Readers of the team slot

`--through a5:0x2c24,a5:0x2c48` finds **93 uses in 20 routines** (`through-team/through.tsv`): 71 reach the
slot and 22 are calls made while its address is held. `--also` over every byte of both slots (`$2C24`–`$2C6B`
from `a5`, `team-direct/uses.tsv`) adds the direct reads; nothing reaches the team data by absolute address
(`$10AC24` and `$10AC48` appear nowhere as operands). Findings:

- **The ID bytes (`+$0C`…`+$0E`) are read only by creation, `$017E44`** (as `$C(a0,index)`). No direct access to
  those offsets exists, and every other routine that reaches `+$0C` writes it (`$00D620` clears the slot at the
  start of a mode; `$00F8AA`, `$00F9C0` and `$01074E` fill it). Of the callees that receive the slot's address,
  `$0747BC` reads only `+$08` and `$00E540` writes `+$04`; the rest are shared helpers (object spawn, sound,
  bit-set test) that were not read for slot access.
- The selection-phase byte at `+$04` is read by `$00E368` (also `+$05`–`+$07`, `+$12`), `$00F3DA`, `$00F934`
  (which copies it to the ID `+$70` of a screen object), `$00FFAC`, `$0110FE`, `$0748C8` and, directly,
  `$07449A`; the colour byte `+$08` is read by `$00F3DA`, `$00FFAC`, `$0747BC` and creation, and tested by
  `$0140DE` and `$014100`; `+$10`, `+$14`, `+$18` and `+$03` belong to the selection flow (`$00EE64`, `$00EF9E`,
  `$00F066`, `$00F3DA`, `$0121A0`, `$00F288`, `$00FC98`, `$01146C`).
- So the intro and victory screens do not read the ID from the slot: once the fighter exists they use the
  object's ID, covered by 1 and 2. This is an inference from the code reached statically; the callees above
  that were not read are the open end.

## 3. Mapping to the slot-anatomy kinds

| Slot-anatomy kind ([slot-anatomy.md](slot-anatomy.md) §2) | SVC counterpart found |
|---|---|
| ID tables copied or looked up (37-row tables) | the 13 creation tables of 2.1 (36 rows) and the per-use tables of 2.2 |
| Per-opponent rows | `$0AB92A` (4 bytes × 42 per fighter) and the `$232800` matrices |
| Per-fighter routine tables | `$14C2E` (36 words, one shared target) |
| Identity lists | `$0A65BA` (flags), `$0A65DE` (bit set), the 31 literal tests |
| Presentation map | `$17ED6` (identity map into `+$1D6`) |
| Command lists, command → action | **not located by ID**: no table indexed by the fighter ID was found that holds commands or maps a command to an action; the 4 KiB blocks at `$201000`/`$802000` are decision data (2.4) and the `$0A2`/`$0E2`/`$138`/`$178` row blocks hold one value per attack index (2.4). Command evaluation is probably shared code, an inference that needs a run-time check |
| Frames | the two row pickers `$025C70`/`$025C86`: 197 calls, 195 tables of 36 rows, one per action (2.5); what the records hold was not read |
| Palettes | the colour byte `+$DA` and `ID × $80 + colour × $10` into the palette copy routines `$003D6C`/`$0040BA` (2.5); the source data (research 05: `$577538`, `$577738`) was not traced |
| Sound | the word tables by `+$180` and the readers `$01C81C`, `$01C828`, `$0298BA`, `$026D46` (2.6); they pick shared sound numbers, a fighter's own samples come from the global table ([research 26 and 30](../../wayfinder/guile-adelheid-slot/tickets/30-guile-svc-remaining-sounds.md)) |
| Selection, intro, victory (read through the team data) | only creation (`$017E44`) reads the ID, colour and member index of the team slot; the selection flow reads the phase byte and counters (2.8); intro and victory use the fighter object's ID |

## 4. Open

- Rows of the data block nothing was found to read: `$00C` (per-opponent row), `$010` and `$128` (2.4). Either a
  reader goes through a path the follow did not take, or they are unused.
- What the frame records of 2.5 hold, and where the palette copy routines get their data from.
- Command lists and command → action: where the command evaluation reads them, if it does so by ID at all.
- The callees that receive the team slot's address and were not read for slot access (2.8).
- Confirming a reader at run time: MAME cannot (see the Lua header); the SVC native player from `svc-port` could.
  This is also the check for the two inferences above (intro and victory use the object's ID; commands are shared).

---

## Português (Brasil)

# O que o SVC Chaos lê pelo ID do lutador (inventário estático, wayfinder 28)

_Nota de pesquisa do [ticket 28](../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md),
iniciada em 2026-11-20. Os endereços são posições no arquivo de programa decifrado validado; só endereços, tamanhos,
contagens e IDs de lutador são registrados, e as listagens ficam em `private/work/svc-readers/`.
**Situação: o inventário estático do que foi pedido está feito; a confirmação em execução e as lacunas do item 4 estão
em aberto.** Estão inventariados os leitores do ID do objeto de lutador, as tabelas que a criação copia por ID e quem lê
essas linhas (2.4), as buscas de quadros e paletas (2.5), os leitores de som (2.6), as listas e rotinas por lutador (2.7)
e os leitores da vaga da equipe (2.8). Listas de comandos e comando → ação **não** são indexadas pelo ID do lutador em
nenhum ponto que o rastreio estático alcança (item 3)._

### Método

O MAME não vê o jogo ler a RAM (taps e watchpoints de `-debug`: veja o cabeçalho de `svc_id_readers.lua`), então os
leitores foram achados no próprio programa. A ferramenta `match.svc_id_static` (comando acima) varre o código 68000,
lista toda instrução que toca os deslocamentos de ID de um objeto de lutador e segue o valor carregado até as tabelas
que ele indexa. Três modos a mais respondem à segunda metade do ticket (cada um grava mais um TSV em `private/`):

- `--through 0x1a6` segue um ponteiro guardado no objeto (o bloco de dados) até cada uso do que ele aponta, por `lea` e
  registradores copiados; `--through a5:0x2c24,a5:0x2c48` faz o mesmo a partir do endereço de uma vaga da equipe.
- `--lookup 0x25c70,0x25c86` lista as chamadas às rotinas que escolhem uma linha por ID para quem chama, com a tabela
  (`a0`) e o tamanho da linha (`d0`) carregados logo antes.
- `--also`, com deslocamentos de `a5:` ou do objeto, segue cópias feitas na criação (`+$64`, `+$F1`–`+$F3`, `+$DA`, `$4E50`).

Varredura de referência: o capstone 5.0.9 para Windows dá 110.134 instruções e reproduz byte a byte `uses.tsv` e
`tables.tsv` da primeira rodada. A versão Linux do capstone decodificou o mesmo arquivo em outra contagem (124.364), então
todo número abaixo vem da varredura do Windows. Três fatos sobre o arquivo que custaram tempo:

- A exportação do MAME guarda cada palavra de 16 bits **com os bytes trocados**; a ferramenta corrige. Os deslocamentos
  não mudam.
- O código ocupa **`$000000`–`$07FFFF`**; de `$080000` em diante é dado, e varrer isso produz leitores falsos.
- A palavra em **`+$70`** é o tipo ou estado de qualquer objeto (contador de menu, tipo de efeito), então ela sozinha
  não é leitura de ID; só o código que roda em objetos de lutador a distingue.

### 1. Identidade

- Objetos de lutador em `$10A100` (J1) e `$10A380` (J2), a cada `$280`. Dados da equipe (base de RAM `a5` = `$108000`, ou seja `$2C24(a5)`): J1 `$10AC24`, J2 `$10AC48`
  (`$24` de distância). A criação (`$17E44`–`$17E82`) lê o índice do membro em `+$03` (só se o bit 0 de `$10AC23` estiver
  ligado, senão 0), o byte de cor em `+$08+índice` e o **ID em `+$0C+índice`** (três membros, `$10AC30`–`$10AC32` no J1).
- O ID no objeto fica em **`+$71`** (byte; a word `+$70` é `$00`:ID), escrito uma vez em `$17E68` a partir da equipe.
  **Nenhum código lê o ID de volta em `+$77`** de um objeto de lutador: os pontos que tocam `+$77` usam `a3`, objeto que não se
  mostrou ser o lutador, e tratam entrada de controle (leem `$1(a6)`, testam bits 6 e 7); o outro uso é o bloco de 16 bytes
  `+$6F`–`+$8D` (bytes ímpares, logo `+$71` e `+$77`) salvo e restaurado em `$10D268` (`$10D278` no J2) por `$2697A`/`$269CE`.
  A "cópia em `+$77`" do ticket fica **não confirmada**: nada indexa por ela.
- **`+$1D6`** é preenchido em `$17EBA` pela tabela de 38 bytes em **`$17ED6`**, indexada pela word de `+$70`: 36 entradas
  de identidade (`$00`–`$23`) mais duas (`$24`, `$FF`). O Guile `$13` mapeia para ele mesmo. É um mapa de apresentação
  próprio do SVC: quase todo teste de identidade e tabela de movimento abaixo lê `+$1D6`, não `+$71`.
- `$17C60`–`$17C78` guarda ID×2, ×4, ×8 e ×16 como words em **`+$180`, `+$182`, `+$184`, `+$186`** (o "ID dobrado em
  `+$181`" do ticket é o byte baixo de `+$180`).
- O elenco tem **36 IDs, `$00`–`$23`**, em toda tabela medida pelo espaçamento; o Guile é `$13` (o 20º).

### 2. Tabelas indexadas pelo ID

**2.1 Copiadas para o lutador na criação** (`$17CC0`–`$17E3C`; a rotina `$17EFC` copia `tamanho da linha` bytes de
`base + ID × linha`): são as 13 tabelas da tabela em inglês acima, todas de 36 linhas; a "alt" vale para o segundo lado
(`+$171` bit 7). A linha do Guile é `base + $13 × linha` e está na última coluna. Linhas por adversário: **`$0AB92A`**, `$A8`
bytes por lutador (42 entradas de 4 bytes), 36 linhas, terminando em `$0AD0CA`; a cópia (`$17F0A`, em `$17CE6`) pega 4 bytes
em `ID × $A8 + ID do adversário × 4` (o adversário é o objeto em `+$B6`); a linha do Guile é `$0AC5A2`.

**2.2 Lidas a cada uso:** despacho por lutador (`$14C12`, palavras em `$14C2E`: 36 palavras, **todas apontam para a mesma
rotina `$14C76`**, então não há código por lutador ali); byte de marca `$0A65BA` (36 bytes, ligado só nos IDs `$09`, `$1A`
e `$20`, não no Guile); conjunto de bits `$0A65DE` (26 membros, o Guile é membro); matrizes de pares `$232800`
(alt `$833800`) `+ {0, $1440, $2880}` `+ ID × $90 + ID adversário × 4` (3 × 36 × 36 entradas de 4 bytes, faixas de distância);
blocos de 4 KiB por lutador em `$201000` (alt `$802000`), dados de decisão (2.4); e as tabelas por `+$180`…`+$186` da
tabela em inglês.

**2.3 Testes de identidade:** 31 comparações de `+$1D6` com um ID literal em 15 lugares, contra `$01`, `$03`, `$09`,
`$0A`, `$0D`, `$11`, `$12`, `$14`, `$15`, `$17`, `$1A`, `$1D`; mais dois testes na word `+$70` (`$09` e `$1A`).
**Nada no programa compara um ID com `$13`: o Guile não tem desvio específico por ID.**

**2.4 Quem lê as linhas que a criação copia** (o bloco de dados em `+$1A6`): as linhas de 2.1 caem num bloco cujo
endereço fica no objeto do lutador em **`+$1A6`**: `$10CE60` no J1 e `$10D024` no J2 (`$1C4` de distância; gravado em
`$17B80` e `$17BC8`). Nenhum outro código cita esses endereços. `--through 0x1a6` segue o ponteiro a partir das 111
cargas de `+$1A6` (o rastreio é por deslocamento, então entram os objetos que o lutador gera e que copiam o ponteiro em
`$25AA4`) e acha **136 usos em 106 rotinas**, mais 29 chamadas feitas com o ponteiro na mão (para 14 rotinas: a criação,
as duas rotinas de reescala abaixo, o auxiliar aritmético que elas dividem e outras oito, todas abertas, nenhuma toca as
linhas). Dos 136 usos, 31 em 4 rotinas chegam às linhas; os outros 105 não:

| Linhas (deslocamento no bloco, tamanho) | Lidas por | O que o leitor faz |
|---|---|---|
| `$000` (4), `$004` (8), `$012` (10), `$01C` (18) | `$01CD58` | reescala os valores no próprio lugar (lê e grava em `$000`, `$004`, `$008`, `$014`, `$01E`, `$026`, `$02A`) |
| as mesmas quatro | `$01CE00` | copia as mesmas quatro linhas de novo das tabelas de ROM de 2.1 (uma renovação) |
| `$000`, como cópia em `+$64` | `$01ABF0`, `$01AD20`, `$0333D8` | leem a cópia; `+$64` é compartilhado com outros tipos de objeto, então essas três não se mostraram código de lutador |
| `$0A2`, `$0E2`, `$138`, `$178` (64 cada; as alternativas do segundo lado) | `$019FD4` | pega um byte do bloco do **adversário** no índice guardado em `+$EF` do objeto em `+$B2` e divide ao meio um valor diferente de zero (nunca abaixo de 1): um valor por índice de ataque |
| `$122` (2), `$1B8` (2) | `$01A2A0` | por cópias feitas na criação (`$123` → `+$144`, `$1B9` → `+$14C`): passo e intervalo de recuperação de dois medidores em `+$13E` e `+$146` (com teto) |
| `$124` (3 dos 4 bytes) | `$01A21C`, `$01A23C`, `$01A25C` | por `+$F1`–`+$F3` (gravados em `$17DC2`–`$17DCE`): cada uma reduz um byte do bloco por um passo escolhido pelo quanto um medidor está cheio (`+$138`, `+$13E`, `+$146`, iniciados na criação) |
| `$00C` (linha por adversário), `$010`, `$128` | nenhuma achada | não lidas pelo ponteiro, nem por uma cópia que foi seguida |

Os outros 105 usos estão em 102 rotinas pequenas, 95 gravações e 10 testes, em 21 deslocamentos que a criação não
preenche (os bytes ímpares `$6F`–`$8D` e `$1BA`–`$1C2`): cada uma liga ou testa uma marca, em sequências de rotinas
idênticas de `$0149FA` a `$016F64`. É estado de execução guardado no bloco, não dado por ID.

Os blocos de 4 KiB de `$15D2E` (2.2) são dados de decisão: a rotina escolhe `$201000` (`$802000`, no segundo estado de
banco) `+ ID mapeado × $1000 +` um deslocamento vindo do nível e do estado do adversário, sorteia um byte em `$000808`
(o gerador do jogo) e compara com limiares das tabelas `$0A6626` e `$0A6656`; depois grava `+$172`. É compatível com as
escolhas do adversário controlado pelo computador; não foi executado.

**2.5 Quadros e paletas por ID.** *Quadros:* a rotina **`$025C70`** grava o ponteiro de quadro `+$C2` como
`tabela + mapa[ID] × tamanho da linha` e `+$C6` com o tamanho, a partir da tabela em `a0` e do tamanho em `d0`;
**`$025C86`** faz o mesmo com o ID do adversário (o objeto em `+$B6`). O mapa é a tabela de bytes em **`$025C94`** (38
entradas: identidade de `$00` a `$23`, mais duas; o Guile `$13` mapeia para ele mesmo). `--lookup 0x25c70,0x25c86` acha
**197 chamadas em 172 rotinas** (176 com o ID do próprio lutador, 21 com o do adversário), 196 com tabela e tamanho
definidos logo antes e **195 tabelas distintas**, uma por ação, de `$250EF0` a `$29AF00` na janela de banco, com
tamanhos de linha de 4 a `$B8` bytes (31 tamanhos diferentes). 170 dos 194 intervalos entre tabelas seguidas são
exatamente 36 linhas, o elenco de novo. O registro do Guile em cada uma é `tabela + $13 × tamanho`; a lista (chamada,
tabela, tamanho, rotina) está em `private/work/svc-readers/lookup-frames/lookups.tsv`. É o diretório de "o que o Guile
faz em cada ação"; o conteúdo dos registros não foi lido aqui.
*Paletas:* o byte de cor da vaga da equipe é copiado para o objeto em **`+$DA`** na criação (`$17E62`). `$0034F6` e
`$003532` montam um número de paleta com ele: `ID × $80 + cor × $10 +` um deslocamento de modo (tabela de bytes em
`$003526` por `$2BDC(a5)`) `+ $100`, e o passam com 8 vagas às rotinas de cópia de paleta (`$003D6C`, `$0040BA`); `$0034DC`
monta um segundo número com `ID × $40 + $1300`. Outras duas rotinas leem `+$DA` (`$071108`, `$0747EC`; não se mostraram
código de lutador). Os dados de paleta ficam na região de banco ([ticket 05](../../wayfinder/guile-adelheid-slot/tickets/05-guile-svc-inventory.md):
`0x577538`, `0x577738`); a origem das rotinas de cópia não foi rastreada. *Par de apresentação na luta:* `$017E84` copia
um par de longs de `$0AD4BA`/`$0AD4BE` (16 bytes por lutador, o estado escolhe 8 deles, lidos por `+$186`) para
`$4E50(a5)` (J1) ou `$4E58(a5)` (J2); `$0185AC` os lê e usa o primeiro como endereço numa rotina de desenho. São ponteiros
por ID para algo desenhado durante a luta.

**2.6 Som por ID.** Os pedidos de som passam por `$008476` (`$0084AA` é a variante condicional): o número em `d0` indexa a
tabela de words em **`$0A283C`**, e a word é enfileirada em `$4440(a5)`. O bloco de 80 linhas do Guile no [ticket 30](../../wayfinder/guile-adelheid-slot/tickets/30-guile-svc-remaining-sounds.md)
(`$0A3BBC`) são os números de som 2.496–2.575 dessa tabela (só aritmética). O que escolhe um número por lutador:
`$01C81C` toca a word em `+$180` (ID × 2) da tabela em `a0` (chamadores `$01C614` com `$0AF186`, `$02AB38` com `$0AF478`,
`$02BC34` com `$0AF1CE`, `$02DE22` com `$0B0416`, `$02E40E`/`$02E440` com tabelas escolhidas em execução); `$01C828` usa o
byte da tabela em `a0` por `+$70`, dobrado, para indexar a lista de words em `a1` (14 chamadores em `$02A6C6`–`$02EC8E`);
`$0298BA` lê uma word de cada uma de três tabelas de 36 words (`$0AF310`, `$0AF358`, `$0AF3A0`) por `+$180` para `+$1BC`,
`+$1BE`, `+$1C0` (e põe 3 no byte `+$1BB`), toca a primeira ou não conforme um teste de `+$70` contra a lista em `$02996E`, e
`$01C866` toca depois as que não forem zero pela variante condicional `$0084AA`; `$026D46` toca uma word por lutador (38
words em `$026D72`, por `+$180`). Todas são words por lutador que escolhem números de som compartilhados, então as
amostras próprias do lutador vêm de linhas da tabela global; nada aqui é leitura pelo `$13` do Guile.

**2.7 Listas e rotinas por lutador.** `$01B1F8` (lida em `$01B064`, entrada por `$01AFD0`): 38 deslocamentos de word por
`+$180`, todos distintos, somados ao endereço da tabela e usados num salto; é código por lutador, e a entrada do Guile
leva a um desvio para o padrão compartilhado (`$01B846`), como as vizinhas. `$01B168` (lida em `$01B130`): 36 longs por
`+$182`, 5 destinos distintos, listas de words terminadas por `$FFFF`; o Guile está na lista padrão, como outros 31.
`$02AB40` (lida em `$02A82E`): 36 longs por `+$182`, 11 rotinas de destino distintas, usadas num salto; o Guile está no
padrão, como outros 25. `$14C2E` (2.2): 36 words, uma só rotina, sem código por lutador.

**2.8 Leitores da vaga da equipe.** `--through a5:0x2c24,a5:0x2c48` acha **93 usos em 20 rotinas**
(`through-team/through.tsv`): 71 chegam à vaga e 22 são chamadas feitas com o endereço dela na mão. `--also` sobre todos os
bytes das duas vagas (`$2C24`–`$2C6B` a partir de `a5`, `team-direct/uses.tsv`) acrescenta as leituras diretas; nada
chega aos dados da equipe por endereço absoluto (`$10AC24` e `$10AC48` não aparecem como operando).

- **Os bytes de ID (`+$0C`…`+$0E`) só são lidos pela criação, `$017E44`** (como `$C(a0,índice)`). Não há acesso direto a
  esses deslocamentos, e toda outra rotina que chega a `+$0C` grava nele (`$00D620` limpa a vaga no início de um modo;
  `$00F8AA`, `$00F9C0` e `$01074E` a preenchem). Dos destinos de chamada que recebem o endereço da vaga, `$0747BC` lê só
  `+$08` e `$00E540` grava `+$04`; os demais são auxiliares compartilhados (criar objeto, som, teste de bit) que não foram
  lidos para acesso à vaga.
- O byte de fase da seleção em `+$04` é lido por `$00E368` (também `+$05`–`+$07`, `+$12`), `$00F3DA`, `$00F934` (que o
  copia para o ID `+$70` de um objeto de tela), `$00FFAC`, `$0110FE`, `$0748C8` e, direto, `$07449A`; o byte de cor `+$08`
  é lido por `$00F3DA`, `$00FFAC`, `$0747BC` e pela criação, e testado por `$0140DE` e `$014100`; `+$10`, `+$14`, `+$18` e
  `+$03` pertencem ao fluxo da seleção (`$00EE64`, `$00EF9E`, `$00F066`, `$00F3DA`, `$0121A0`, `$00F288`, `$00FC98`,
  `$01146C`).
- Logo, as telas de intro e vitória não leem o ID pela vaga: depois que o lutador existe elas usam o ID do objeto,
  coberto por 1 e 2. É uma inferência do código alcançado estaticamente; os destinos acima que não foram lidos são a
  ponta em aberto.

### 3. Associação aos tipos da anatomia da vaga

Veja a tabela em inglês (§3). Resumo: tabelas por ID e linhas por adversário achadas; listas de identidade = `$0A65BA`,
`$0A65DE` e os testes literais; mapa de apresentação = `$17ED6`; **listas de comandos e comando → ação não localizadas
por ID** (nenhuma tabela indexada pelo ID do lutador guarda comandos ou liga comando a ação; os blocos de 4 KiB são dados
de decisão e os blocos de linhas `$0A2`/`$0E2`/`$138`/`$178` guardam um valor por índice de ataque, ambos em 2.4; a
avaliação de comandos provavelmente é código compartilhado, uma inferência que pede conferência em execução); quadros =
as duas rotinas de escolha de linha `$025C70`/`$025C86`, com 197 chamadas e 195 tabelas de 36 linhas (2.5), sem ler o
conteúdo dos registros; paletas = o byte de cor `+$DA` e `ID × $80 + cor × $10` nas rotinas de cópia `$003D6C`/`$0040BA`
(2.5), sem rastrear a origem dos dados (`$577538`, `$577738`, pesquisa 05); som = as tabelas de words por `+$180` e os
leitores `$01C81C`, `$01C828`, `$0298BA`, `$026D46` (2.6), que escolhem números de som compartilhados (pesquisas 26 e
30); seleção, intro e vitória = só a criação (`$017E44`) lê ID, cor e índice de membro da vaga, o fluxo da seleção lê o
byte de fase e contadores, e a intro e a vitória usam o ID do objeto (2.8).

### 4. Em aberto

- Linhas do bloco de dados que nada se mostrou ler: `$00C` (linha por adversário), `$010` e `$128` (2.4). Ou um leitor
  segue por um caminho que o rastreio não tomou, ou elas não são usadas.
- O que os registros de quadro de 2.5 guardam e de onde as rotinas de cópia de paleta tiram os dados.
- Listas de comandos e comando → ação: onde a avaliação de comandos as lê, se é que lê por ID.
- Os destinos de chamada que recebem o endereço da vaga da equipe e não foram lidos para acesso a ela (2.8).
- Confirmação em execução, que o MAME não faz (o player nativo do SVC a partir do `svc-port` poderia); é também a
  conferência das duas inferências acima (intro e vitória usam o ID do objeto; comandos são compartilhados).
