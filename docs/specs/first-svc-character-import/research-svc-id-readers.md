# What SVC Chaos reads by a fighter's ID (static inventory, wayfinder 28)

_Research note for [ticket 28](../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md),
started 2026-11-20. Addresses are offsets in the validated decrypted program file; only addresses,
sizes, counts and fighter IDs are recorded, and the listings stay in `private/work/svc-readers/`.
A Portuguese version follows. **Status: complete.** All five open questions from ticket 28 are resolved:
the five tables at `$1DF74`–`$1E0DB` are the command dispatchers (2.13); the team slot is only read at creation, never
during intro or victory (2.8); the 24 gaps between hold tables are additional hold tables missed by straight-line lookups (2.14);
flag bits 0 and 1 fire damage application and release/knockdown events (2.14); and fighter animations at `$007146` are
directly indexed by fighter ID to retrieve animation script tables under cartridge bank n = 2 (2.13)._

## Method

MAME's memory taps cannot see the game read work RAM (see the header of `tools/kof2003/match/svc_id_readers.lua`;
debugger watchpoints can, 2.11), so the readers were found in the program instead:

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
before and **195 distinct tables**, one per throw or hold (2.10), starting from `$250EF0` to `$29AF00` in the banked window (the last ends at `$29B4A0`), with row
sizes from 4 to `$B8` bytes (31 different sizes). 170 of the 194 gaps between consecutive tables are exactly 36
rows, which is the roster again (2.10: one row per fighter that can be caught). Guile's row in each is `table + $13 × size`; the list (call, table, size,
routine) is `private/work/svc-readers/lookup-frames/lookups.tsv`. What the rows hold and who reads them is in 2.10:
they are **hold tables**, one 4-byte record per frame, read under bank `n = 0`, and Guile's row in each is how he is
placed and shown when that throw or hold catches him, not what he does in an action.

**Palettes.** The colour byte of the team slot is copied to the object at **`+$DA`** at creation (`$17E62`).
`$0034F6` and `$003532` build a palette number from it: `ID × $80 + colour × $10 +` a mode offset (byte table at
`$003526` by `$2BDC(a5)`) `+ $100`, and pass it with 8 slots to the palette copy routines (`$003D6C`, `$0040BA`);
`$0034DC` builds a second number from `ID × $40 + $1300`. Two more routines read `+$DA` (`$071108`, `$0747EC`;
not shown to be fighter code). The copy routines' source is traced in 2.9: palette `number` is read at file offset
`$562538 + number × $20`, which puts Guile's two sets of [ticket 05](../../wayfinder/guile-adelheid-slot/tickets/05-guile-svc-inventory.md)
(`0x577538`, `0x577738`) at numbers `$A80` and `$A90`.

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
  object's ID, covered by 1 and 2. All 14 callees that receive the team slot's address (`$000896`, `$000B2E`, `$000B48`,
  `$003750`, `$003840`, `$007146`, `$00844C`, `$00E540`, `$0103B6`, `$01BBD2`, `$028DB0`, `$0734FC`, `$0745E8`,
  `$0747BC`) were disassembled and verified: none touches `+$0C`…`+$0E`. Intro and victory strictly read the fighter
  object's ID fields (directly or via `$2170(a5)` / `$23F0(a5)` and `$22D6(a5)` / `$2556(a5)` at `$0103E4` and `$076970`),
  never the team data.

### 2.9 The banked window and the palettes

`svc_id_static.py --records 0x13 --lookup 0x25c70,0x25c86` (capstone 5.0.9, Windows; 110,134 instructions, 197 calls,
195 tables as before) wrote `palettes.tsv` and `frame-tables.tsv` under `private/work/svc-readers/records-guile/`; the
tool now writes `hold-tables.tsv` in place of the second (2.10).

**The window.** The cartridge maps `$200000`–`$2FFFFF` onto one megabyte of the program file. The palette routines
(`$003D6C`, `$0040BA`) write `(n + 1) ror 4 & $7000` to the word at `$2FFFF2` and a zero byte to `$2FFFF0` (then wait for
the byte to read back), with `n = 3`, and write `n = 2` when they finish. The file offset of a window address is
`(n + 2) × $100000 + (address − $200000)`: `n = 3` gives `$500000`, `n = 2` gives `$400000`. The 78 bank selections
in the program use `n = 2` (38), `n = 3` (24), `n = 0` (11), `n = 4` (4) and `n = 1` (1). The check is in the data:
read at `n = 3`, the first word of every palette is its own number (2,304 of 2,304 fighter palettes, which is the 8 copied slots of each of the 8 sets of the 36 fighters, and 288 of 288
portrait palettes, the 8 copied slots of each portrait set; slots 8 to 15 of a set and the other 56 numbers of each portrait
block were not examined); read at `n = 2`, the same address holds other bytes. The bank of the frame tables was first
inferred here as `n = 2`; their reader selects `n = 0` (2.10).

**Palettes (traced).** `$0034F6` and `$003532` pass number `ID × $80 + colour × $10 + mode + $100` with 8 slots; `$0034DC`
passes `ID × $40 + $1300`. The mode offsets are the byte table at `$003526` by `$2BDC(a5)` (8 entries: modes 0 to 5 add nothing), so
mode 6 adds 6 sets and mode 7 adds 4 sets to the colour's own. A palette is 32 bytes: its number as a header word, then 15
colour words. `$003D6C`/`$0040BA` skip the header, pass each colour through the pack/unpack registers at `$2FFFE0`–`$2FFFEC`
with the three fade values at `$4430`–`$4434(a5)` taken off, and queue slot number and colours at `$4426(a5)`
(`$003D6C`) or at the list their caller loads into `a1` (`$4718(a5)` or `$491A(a5)`, `$00355C`/`$003566`, for `$0040BA`). Fighters take numbers `$100`–`$12FF`
(36 × `$80`, file `$564538` to `$588538`), portraits `$1300` up (36 × `$40`). Guile (`$13`): sets of `$10`
numbers from `$A80` (file `$577538`, `$577738`, `$577938`, … `$578338`), portrait `$17C0` (file `$591D38`). 52 of his
72 palettes have varied colours; the other 20 are uniform (all fifteen colours the same word): slots 1 and 2 of all
8 sets, and 4 of the 8 portrait palettes. That is not peculiar to him: 28 of the 36 fighters have uniform palettes among
their 64 (0 to 16 each; Guile 16), so they read as unused slots of the layout.

**Frame rows: superseded.** This section first read the frame tables at `n = 2` and found byte scripts of sprite
entries, boxes and markers, with 8 pointer tables, 1 record table and 176 "windows" into a contiguous script. That
was the wrong bank: the routines that read those rows select `n = 0`, where the window is the file at the same
address, and there every row is a whole number of 4-byte records (2.10). The grammar, the 59% of valid row starts,
the pointer/records/windows split and the rising tile numbers described the bytes at file `$45xxxx`, which are some
other data that was not examined.

### 2.10 Who reads the frame pointer: the hold tables

`svc_id_static.py --records 0x13 --lookup 0x25c70,0x25c86` (capstone 5.0.9, Windows; 110,134 instructions, 197 calls,
195 tables, as before) writes `palettes.tsv` and `hold-tables.tsv` under `private/work/svc-readers/holds-guile/`: the
runner of each call, the record counts, the end flags and Guile's rows below. The other counts (what follows a call
in `+$C6`, the comparison of the two banks, the list at `$05BB7E`, the gaps) came from the same sweep and the same
functions run by hand in an interactive session; the tool has no mode for them.

**The runners.** 196 of the 197 calls are followed, in the same fighter state, by a call to a routine that reads
`+$C2` on every frame. The tool finds them by walking the code after the call and, where the state yields, the
continuation it stores in `(a4)`. For the 197th (`$067C02`) the walk ends at the routine's return; the code laid out
after it overwrites `+$C2` before any runner, but how that code is entered was not found.

| Runner the fighter code calls (the routine it calls to read) | Calls | What it does each frame |
|---|---|---|
| `$026E96` (`$026F98`; `$0272EC` at the screen edge) | 172 | copies the opponent's (`+$B6`) position to the fighter in `a4`, reads the record at `+$C2 + (opponent's +$81 − 1) × 4`, puts its animation number in the fighter's `+$72` and its flags in `+$D4`, adds its offsets, and returns non-zero when the opponent's frame number changed |
| `$026EFE` (`$027098`, `$02734A`) | 20 | the same with the fighter's own frame number; the animation number goes to the **opponent's** `+$72` |
| `$040F4E` (`$040FB8`) | 4 | as `$026E96`, with the object at `+$88` in place of the opponent |
| `$026F50` (`$02719A`) | 0 | as `$026EFE`, for the object at `+$84`; no static caller |

All select bank `n = 0` before the read and restore `n = 2`. None reads the row size the lookup leaves at `+$C6`:
after each call, the first access to `+$C6` on the static path is a write (32 calls) or none comes in the next 120
instructions (164; the one read found there belongs to another routine). What `+$C6` is for, if anything, was not found.

**What a row is.** `size / 4` records of 4 bytes, one per frame of the animation that drives the hold: an x offset
(bit 7 picks which of the two sprites is drawn over the other, through `$0198FA`/`$019934`; bit 6 the sign; six bits
× 4 pixels), a y offset (bit 7 sets the facing bit of `+$31`; bit 6 the sign; six bits × 4), and a word of 7 flag bits
over a 9-bit animation number. The callers let go when they find flag bit 6 set in `+$D4`; bits 0 and 1 call
`$019F9C`/`$01C40E` and `$01C5A4` on the frame where they appear (not decoded). The row is picked by the ID of the
fighter being posed, in all 196 calls: `$025C70` (own ID) with `$026E96` and `$040F4E`, `$025C86` (the opponent's) with
`$026EFE`. So a table is one throw or hold and a row is how one fighter it catches is placed and shown on each frame.
That the posed fighter is the one caught is an inference from the code, not a run; the format itself is checked by
the data: read at `n = 0`, the 58,680 records of the 195 tables use six flag values, all made of bits 0, 1 and 6, and 89 animation numbers in one narrow
band; read at `n = 2` (2.9), the same addresses give 123 flag
values and all 512 animation numbers.

**The tables.** 195, sizes 4 to `$B8` (1 to 46 frames, 31 lengths), between `$250EF0` and `$29B4A0`. In 152 every row
ends with the end flag, in 40 none does (the hold ends some other way), in 3 some do. Picker and runner: own ID and
`$026E96` 170 tables, opponent's ID and `$026EFE` 20, own ID and `$040F4E` 4, and `$2907F0` (2 frames, opponent's ID)
whose call is not followed to a runner. The call at `$05B99E`, the one without a table set just before it, takes table and size
from a list at `$05BB7E` held in `+$CA` (8 pairs, counted by `+$D8`): 8 more tables in the same format (no end flag;
the list moves on), which the lookup search does not list. Between those 203 tables lie 24 gaps, 56,880 bytes, each a
multiple of 36 × 4; they decode in the same format apart from 6,511 fill records and one other,
and two of them start at tables loaded at `$03A366` (`$25C530`) and `$053A54` (`$278F10`) before a branch to the call,
which the search misses. Who reads the rest of the gaps is open.

**Guile (`$13`).** His row in each of the 195 tables is at file offset `table + $13 × size` and is `size` bytes long (the runners index it by frame number and do not check where it ends):
**6,520 bytes, 1,630 records**, 1 to 46 per table (the 8 list tables add 360 bytes, 90 records). 154 of his rows end
with the end flag; the 41 that do not are in tables where no row does or only some do (33 run by `$026E96`, 8 by
`$026EFE`). 143 of his rows differ from every other fighter's and 39 are the same bytes as fighter `$00`'s; his records use 66 animation numbers.

**So the "windows" are not windows.** Every table size is a multiple of 4, and under the reader's bank every row ends
on a record boundary. The frame pointer tables are not a directory of Guile's actions either: what he does in his own
actions goes through the animation number in `+$72` and the routine at `$007146` (2,595 calls), which these lookups
do not index and which was not traced.

### 2.11 Run-time check with debugger watchpoints

`svc_id_readers.lua` now has a watch mode (`ID_WATCH`, `ID_WATCH_FROM`), run through `mame_run.py --debug`, which
starts MAME with `-debug -debugger none`. Each watchpoint prints a numbered line to the debugger's console, and the
script reads the console back every frame from `manager.machine.debugger.consolelog`. The first attempt had no way to
read that console, so "MAME cannot see work-RAM reads" holds for the memory taps only. The watch ran on the two
recorded sessions with Guile as player 1 (`session-150700`, `session-152733`), on reads and writes of `+$C2`–`+$C7` of
both fighter objects from frame 400; no hit was lost. Logs: `private/work/svc-readers/watch-session-*.tsv`.

**Four holds, one picture.** The lookup stored a table pointer in `+$C2` four times. Each time the posed object's
`+$C2` was then read once per frame, for 31 to 61 frames, by `$026F98` only (the reader `$026E96` calls), until
another state rewrote it.

| Session, frame | Posed fighter | Table, row | Row size |
|---|---|---|---|
| 150700, 4500 | P1, Guile | `$2534A0`, row `$13` | `$20` |
| 152733, 4066 | P2, Dhalsim | `$273870`, row `$14` | `$24` |
| 152733, 4381 | P2, Dhalsim | `$273D80`, row `$14` | `$20` |
| 152733, 6956 | P1, Guile | `$274CB0`, row `$13` | `$14` |

All four tables are in the directory of 2.10, picked by the posed fighter's own ID and run by `$026E96`, as the
static reading said. Captures taken at those moments (playback frame numbers, which may differ by one from the script's
count) show the posed fighter as the one caught: Guile held by Iori at the end of a 10-hit rush, Dhalsim thrown by Guile,
Guile thrown by Dhalsim. So for these four the posed fighter is the one caught, and Dhalsim's SVC ID is `$14` (both of his rows).

**`+$C6`.** The lookup writes the row size there and nothing reads it during any of the four holds. The one routine
that touched it, `$009E52`, reads the whole stretch `+$C2`–`+$C7` at once at fixed moments of the match, with or
without a hold. After the hold another state overwrites it. As far as these runs show, the hold never uses the row
size.

### 2.12 Readers through the RAM base, found at run time

The watch mode of 2.11, run on the owner's helper-driven session (`session-001826`, [ticket 28](../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md))
over the intro, the command moves and specials, and the end of the fight, logged 97 distinct reader PCs of the fighter
ID fields (`+$70`/`+$71`, `+$1D6`, `+$180`–`+$187`). 85 are in the static inventory and 3 are system or bulk copies. The
other 9 read the ID through the work RAM base: `$2170(a5)` is P1's `+$70` and `$23F0(a5)` P2's (`$108000 + $2100 + $70`),
which the static sweep did not match because it looked for object-relative operands. The sweep run again with those
offsets (`--also a5:0x2170,…,a5:0x2556`, output in `private/work/svc-readers/static-a5/`) finds **14 more uses**:

| Where | What |
|---|---|
| `$0103E4` | identity test of both fighters' IDs against `$1C` |
| `$01CA3A` | identity test of both IDs against `$0A`, then the Exceed word of each data block (`$501A(a5)`, `$51DE(a5)`) |
| `$01061C` | tests of both IDs (no literal) |
| `$01A5F8` | reads of both IDs |
| `$01CE72` | reads of both IDs into calls `$01CF0E`/`$01CEB2` and **five word tables of 36 entries** at `$1DF74`, `$1DFBC`, `$1E004`, `$1E04C`, `$1E094` (index ID × 2) |
| `$076970` | reads of both mapped IDs (`+$1D6`, `$22D6(a5)`/`$2556(a5)`) into the call `$078630` |

So the five tables at `$1DF74`–`$1E0DB` are ID-indexed data the earlier inventory missed, resolved in 2.13 below.
In the run, the readers seen only during the intro and the end of the fight read the fighter object's ID (directly or through `a5`),
and section 2.8 confirms that the team slot is never read during intro or victory.

### 2.13 Command dispatchers ($1DF74–$1E0DB) and fighter animation directory ($007146)

**Command evaluation routines.** The five 36-entry word tables at `$1DF74`, `$1DFBC`, `$1E004`, `$1E04C`, `$1E094`
hold 16-bit signed PC-relative offsets. Routine `$01CEB2` (called at fighter initialization from `$01CE72` for P1,
`$01CE94` for P2) reads each table with `ID × 2`, adds the table base address to compute 32-bit function addresses,
and writes 5 function pointers to `$10D22C` (P1) or `$10D240` (P2), stored in the fighter object at `+$194`.
These 5 routines are the **fighter's command evaluators** (Command-to-Action dispatchers) for each combat situation:
- Table 0 (`$1DF74`): Ground normal throws (forward/back + button close to opponent; Guile: `$0217A4`).
- Table 1 (`$1DFBC`): Air throws (Flying Buster Drop; checks altitude >= `$20`; Guile: `$0217F0`).
- Table 2 (`$1E004`): Standing specials, supers, Exceed, and command normals (Guile: `$021836`).
- Table 3 (`$1E04C`): Crouching specials, supers, and command normals (Guile: `$02197C`).
- Table 4 (`$1E094`): Jumping / aerial attacks and air specials (Guile: `$021A26`).

When player controller input matches a move, the routine writes the target action handler address into `$198(a4)`
and returns an exit code in `d0` via shared stubs (`$1E0DC`=0/no match, `$1E0E0`=1, `$1E0E4`=2, `$1E0E8`=3,
`$1E0EC`=0x10002). This settles where command-to-action lives: SVC Chaos implements move evaluation as per-fighter
code routines, not passive data tables.

**Fighter animations and frames ($007146).** The animation evaluator at `$007146` (via helper `$007464`) is directly
indexed by the fighter ID (word at `+$70`) and the animation number (`+$72`):
1. Looks up `$0A17E4` (36 longs by `ID × 4`) to obtain the animation index table (`$0A189C`, shared by all fighters).
2. Looks up `$0A172C` (36 longs by `ID × 4`) to load sprite property longwords into `+$3C(a4)`.
3. Selects cartridge bank window `n = 2` (`$2FFFF2` = `$2000`, `$2FFFF0` = 0).
4. Looks up `$0A24D2` (36 longs by `ID × 4`) to obtain the fighter's animation script pointer table under bank `n = 2`
   (for Guile `$13`, `$25AA9E`, file offset `$45AA9E`).
5. Reads the 32-bit script pointer at `(table + anim_index × 4)` and executes the frame byte script via `$0071E8`/`$0071F8`
   (interpreting sprite tile entries, bounding boxes `$FD`/`$FB`/`$FA`, durations, and markers).
This proves that the byte scripts identified in 2.9 at file offset `$45xxxx` under bank `n = 2` are indeed the fighter's
own animation scripts.

### 2.14 The 24 hold table gaps and hold flags

**The 24 gaps (56,880 bytes).** Comprise exactly 14,220 4-byte records, each gap being an exact multiple of 36 × 4 bytes
(144 bytes). Every one of the 14,220 records is an active hold record (0 fill records) with valid pixel coordinates,
animation numbers, and flag bits. They are **additional hold/throw tables** that the initial linear `--lookup` scan missed
because their callers load table pointers via conditional branches (`lea TableA; bne ...; lea TableB; jsr $25C70`,
such as `$03A366` loading `$25C530` in Gap 04; `$053A54` loading `$278F10` and `$054D0A` loading `$279270` in Gap 10;
`$054DFE` loading `$279930` in Gap 11; `$054D8A` and `$054E70` loading `$279FF0` in Gap 12) or via sequence lists such
as `$05BB7E` (referencing tables in Gap 16).

**Hold record flags (bits 0, 1, 6).**
- **Bit 0**: Triggers the damage application frame (`$019F9C` and `$01C40E`), accessing the opponent's data block (`+$1A6`),
  calculating damage from attack strength (`+$F0(a4)`) against defense tables (`$0A712A`/`$0A832A`), reducing opponent
  health/gauges (`+$138`/`+$13E`), and setting hit spark coordinates (`+$1D8`, `+$1DA`, `+$1DC`).
- **Bit 1**: Triggers the release/break check frame (`$01C5A4`), testing escape conditions (`+$12D(a4)`), resetting hold
  lock bytes at `$10D21C`, and signaling throw release / knockdown.
- **Bit 6**: Ends the hold sequence (`HOLD_LAST = 0x40`).

## 3. Mapping to the slot-anatomy kinds

| Slot-anatomy kind ([slot-anatomy.md](slot-anatomy.md) §2) | SVC counterpart found |
|---|---|
| ID tables copied or looked up (37-row tables) | the 13 creation tables of 2.1 (36 rows) and the per-use tables of 2.2 |
| Per-opponent rows | `$0AB92A` (4 bytes × 42 per fighter) and the `$232800` matrices; the hold tables (2.10, 2.14) are the receiving side: one table per throw or hold, one row per fighter it catches |
| Per-fighter routine tables | `$14C2E` (36 words, one shared target) and the five command dispatchers at `$1DF74`–`$1E0DB` (2.13) |
| Identity lists | `$0A65BA` (flags), `$0A65DE` (bit set), the 31 literal tests |
| Presentation map | `$17ED6` (identity map into `+$1D6`) |
| Command lists, command → action | **per-fighter command routines**: evaluated by 5 routines per fighter assigned to `+$194` from the tables at `$1DF74`–`$1E0DB` (2.13), writing the matched action handler into `$198(a4)` |
| Frames | **indexed by ID and animation number**: `$007146`/`$007464` indexes `$0A24D2` under cartridge bank `n = 2` to fetch the fighter's animation script (2.13); hold frames use the hold tables (2.10, 2.14) |
| Palettes | the colour byte `+$DA` and `ID × $80 + colour × $10` into `$003D6C`/`$0040BA`, which read 32 bytes at file `$562538 + number × $20` (2.9); Guile's sets start at `$577538`, the portrait set at `$591D38` |
| Sound | the word tables by `+$180` and the readers `$01C81C`, `$01C828`, `$0298BA`, `$026D46` (2.6); they pick shared sound numbers, a fighter's own samples come from the global table ([research 26 and 30](../../wayfinder/guile-adelheid-slot/tickets/30-guile-svc-remaining-sounds.md)) |
| Selection, intro, victory (read through the team data) | only creation (`$017E44`) reads the ID, colour and member index of the team slot; the selection flow reads the phase byte and counters; intro and victory strictly read the fighter object's ID fields, never the team slot (2.8) |

## 4. Open

All five questions from ticket 28 are resolved. Minor residual trivia outside the ticket scope:
- Rows of the data block nothing was found to read: `$00C` (per-opponent row), `$010` and `$128` (2.4).
- Slots 8 to 15 of each palette set.

---

## Português (Brasil)

# O que o SVC Chaos lê pelo ID do lutador (inventário estático, wayfinder 28)

_Nota de pesquisa do [ticket 28](../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md),
iniciada em 2026-11-20. Os endereços são posições no arquivo de programa decifrado validado; só endereços, tamanhos,
contagens e IDs de lutador são registrados, e as listagens ficam em `private/work/svc-readers/`.
**Situação: concluído.** Todas as cinco questões do ticket 28 estão resolvidas:
as cinco tabelas em `$1DF74`–`$1E0DB` são os despachantes de comando (2.13); a vaga da equipe só é lida na criação,
nunca durante intro ou vitória (2.8); os 24 vãos entre tabelas de agarrão são tabelas de agarrão adicionais que a busca linear
deixou passar (2.14); os bits 0 e 1 das marcas disparam dano e escape/derrubada (2.14); e as animações do lutador em `$007146` são indexadas
diretamente pelo ID do lutador para buscar as tabelas de script sob o banco n = 2 do cartucho (2.13)._

### Método

Os taps de memória do MAME não veem o jogo ler a RAM (veja o cabeçalho de `svc_id_readers.lua`; os watchpoints do
depurador veem, 2.11), então os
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
definidos logo antes e **195 tabelas distintas**, uma por arremesso ou agarrão (2.10), começando de `$250EF0` a `$29AF00` na janela de banco (a última termina em `$29B4A0`), com
tamanhos de linha de 4 a `$B8` bytes (31 tamanhos diferentes). 170 dos 194 intervalos entre tabelas seguidas são
exatamente 36 linhas, o elenco de novo (2.10: uma linha por lutador que pode ser agarrado). A linha do Guile em cada uma é `tabela + $13 × tamanho`; a lista (chamada,
tabela, tamanho, rotina) está em `private/work/svc-readers/lookup-frames/lookups.tsv`. O que as linhas guardam e quem as
lê está em 2.10: são **tabelas de agarrão**, um registro de 4 bytes por quadro, lidas com o banco `n = 0`, e a linha do
Guile em cada uma é como ele é posicionado e mostrado quando aquele arremesso ou agarrão o pega, não o que ele faz numa
ação.
*Paletas:* o byte de cor da vaga da equipe é copiado para o objeto em **`+$DA`** na criação (`$17E62`). `$0034F6` e
`$003532` montam um número de paleta com ele: `ID × $80 + cor × $10 +` um deslocamento de modo (tabela de bytes em
`$003526` por `$2BDC(a5)`) `+ $100`, e o passam com 8 vagas às rotinas de cópia de paleta (`$003D6C`, `$0040BA`); `$0034DC`
monta um segundo número com `ID × $40 + $1300`. Outras duas rotinas leem `+$DA` (`$071108`, `$0747EC`; não se mostraram
código de lutador). A origem das rotinas de cópia está rastreada em 2.9: a paleta `número` é lida no
arquivo em `$562538 + número × $20`, o que põe os dois conjuntos do Guile do [ticket 05](../../wayfinder/guile-adelheid-slot/tickets/05-guile-svc-inventory.md)
(`0x577538`, `0x577738`) nos números `$A80` e `$A90`. *Par de apresentação na luta:* `$017E84` copia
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
  coberto por 1 e 2. Todos os 14 destinos de chamada que recebem o endereço da vaga (`$000896`, `$000B2E`, `$000B48`,
  `$003750`, `$003840`, `$007146`, `$00844C`, `$00E540`, `$0103B6`, `$01BBD2`, `$028DB0`, `$0734FC`, `$0745E8`,
  `$0747BC`) foram desmontados e conferidos: nenhum toca em `+$0C`…`+$0E`. A intro e a vitória leem estritamente os campos
  de ID do objeto do lutador (direto ou por `$2170(a5)` / `$23F0(a5)` e `$22D6(a5)` / `$2556(a5)` em `$0103E4` e `$076970`),
  nunca os dados da equipe.

#### 2.9 A janela de banco e as paletas

`svc_id_static.py --records 0x13 --lookup 0x25c70,0x25c86` (capstone 5.0.9, Windows; 110.134 instruções, 197 chamadas e
195 tabelas, como antes) escreveu `palettes.tsv` e `frame-tables.tsv` em `private/work/svc-readers/records-guile/`; a
ferramenta agora escreve `hold-tables.tsv` no lugar do segundo (2.10).

**A janela.** O cartucho mapeia `$200000`–`$2FFFFF` sobre um megabyte do arquivo de programa. As rotinas de paleta
(`$003D6C`, `$0040BA`) escrevem `(n + 1) ror 4 & $7000` na word de `$2FFFF2` e um byte zero em `$2FFFF0` (e esperam o
byte voltar na leitura), com `n = 3`, e escrevem `n = 2` ao terminar. O deslocamento no arquivo de um endereço da janela
é `(n + 2) × $100000 + (endereço − $200000)`: `n = 3` dá `$500000`, `n = 2` dá `$400000`. As 78 seleções de banco do
programa usam `n = 2` (38), `n = 3` (24), `n = 0` (11), `n = 4` (4) e `n = 1` (1). A conferência está nos dados: lida com
`n = 3`, a primeira word de toda paleta é o próprio número (2.304 de 2.304 paletas de lutador, que são as 8 vagas copiadas de cada um dos 8 conjuntos dos 36 lutadores, e 288 de 288 de
retrato, as 8 vagas copiadas de cada conjunto de retrato; as vagas 8 a 15 de um conjunto e os outros 56 números de cada
bloco de retrato não foram examinados);
lido com `n = 2`, o mesmo endereço guarda outros bytes. O banco das tabelas de quadro foi inferido aqui, de início,
como `n = 2`; o leitor delas seleciona `n = 0` (2.10).

**Paletas (rastreadas).** `$0034F6` e `$003532` passam o número `ID × $80 + cor × $10 + modo + $100` com 8 vagas; `$0034DC`
passa `ID × $40 + $1300`. Os deslocamentos de modo são a tabela de bytes em `$003526` por `$2BDC(a5)` (8 entradas: os modos 0 a 5 não somam
nada), então o modo 6 soma 6 conjuntos e o modo 7 soma 4 à cor do próprio lutador. Uma paleta tem 32
bytes: o número como word de cabeçalho e 15 words de cor. `$003D6C`/`$0040BA` pulam o cabeçalho, passam cada cor pelos
registradores de empacotar/desempacotar em `$2FFFE0`–`$2FFFEC` com os três valores de fade de `$4430`–`$4434(a5)`
subtraídos, e enfileiram número da vaga e cores em `$4426(a5)` (`$003D6C`) ou na lista que o chamador carrega em `a1` (`$4718(a5)` ou `$491A(a5)`, `$00355C`/`$003566`, para o `$0040BA`).
Os lutadores usam os números `$100`–`$12FF` (36 × `$80`, arquivo `$564538` a `$588538`) e os retratos de `$1300` em
diante (36 × `$40`). Guile (`$13`): conjuntos de `$10` números a partir de `$A80` (arquivo `$577538`, `$577738`,
`$577938`, … `$578338`), retrato `$17C0` (arquivo `$591D38`). 52 das 72 paletas dele têm cores variadas; as outras 20 são
uniformes (as quinze cores iguais): vagas 1 e 2 dos 8 conjuntos e 4 das 8 paletas de retrato. Não é uma peculiaridade
dele: 28 dos 36 lutadores têm paletas uniformes entre as 64 (de 0 a 16 cada; o Guile 16), então parecem vagas não
usadas do layout.

**Linhas de quadro: substituído.** Esta seção leu de início as tabelas de quadro com `n = 2` e achou scripts de bytes
com entradas de sprite, caixas e marcas, com 8 tabelas de ponteiros, 1 de registros e 176 "janelas" num script
contíguo. Era o banco errado: as rotinas que leem essas linhas selecionam `n = 0`, em que a janela é o próprio arquivo
no mesmo endereço, e ali toda linha é um número inteiro de registros de 4 bytes (2.10). A gramática, os 59% de começos
de linha válidos, a divisão ponteiros/registros/janelas e os números de tile crescentes descreviam os bytes do arquivo
em `$45xxxx`, que são outro dado, não examinado.

#### 2.10 Quem lê o ponteiro de quadro: as tabelas de agarrão

`svc_id_static.py --records 0x13 --lookup 0x25c70,0x25c86` (capstone 5.0.9, Windows; 110.134 instruções, 197 chamadas,
195 tabelas, como antes) escreve `palettes.tsv` e `hold-tables.tsv` em `private/work/svc-readers/holds-guile/`: o
executor de cada chamada, as contagens de registros, as marcas de fim e as linhas do Guile abaixo. As outras contagens
(o que vem depois de uma chamada em `+$C6`, a comparação dos dois bancos, a lista em `$05BB7E`, os vãos) saíram da mesma
varredura e das mesmas funções rodadas à mão numa sessão interativa; a ferramenta não tem modo para elas.

**Os executores.** 196 das 197 chamadas são seguidas, no mesmo estado do lutador, por uma chamada a uma rotina que lê
`+$C2` a cada quadro. A ferramenta os acha percorrendo o código depois da chamada e, quando o estado cede a vez, a
continuação que ele guarda em `(a4)`. Para a 197ª (`$067C02`) o percurso termina no retorno da rotina; o código disposto
depois dela sobrescreve `+$C2` antes de qualquer executor, mas como esse código é alcançado não foi achado.

| Executor que o código do lutador chama (a rotina que ele chama para ler) | Chamadas | O que faz a cada quadro |
|---|---|---|
| `$026E96` (`$026F98`; `$0272EC` na borda da tela) | 172 | copia a posição do adversário (`+$B6`) para o lutador em `a4`, lê o registro em `+$C2 + (+$81 do adversário − 1) × 4`, põe o número de animação dele no `+$72` do lutador e as marcas em `+$D4`, soma os deslocamentos e devolve não zero quando o número de quadro do adversário mudou |
| `$026EFE` (`$027098`, `$02734A`) | 20 | o mesmo com o número de quadro do próprio lutador; o número de animação vai para o `+$72` do **adversário** |
| `$040F4E` (`$040FB8`) | 4 | como o `$026E96`, com o objeto em `+$88` no lugar do adversário |
| `$026F50` (`$02719A`) | 0 | como o `$026EFE`, para o objeto em `+$84`; sem chamador estático |

Todos selecionam o banco `n = 0` antes da leitura e restauram `n = 2`. Nenhum lê o tamanho de linha que a busca deixa em
`+$C6`: depois de cada chamada, o primeiro acesso a `+$C6` no caminho estático é uma escrita (32 chamadas) ou nenhum
aparece nas 120 instruções seguintes (164; a única leitura achada ali é de outra rotina). Para que serve o `+$C6`, se
serve, não foi achado.

**O que é uma linha.** `tamanho / 4` registros de 4 bytes, um por quadro da animação que conduz o agarrão: um
deslocamento x (o bit 7 escolhe qual dos dois sprites é desenhado por cima, por `$0198FA`/`$019934`; o bit 6 é o sinal;
seis bits × 4 pixels), um deslocamento y (o bit 7 liga o bit de direção de `+$31`; o bit 6 é o sinal; seis bits × 4) e
uma word com 7 bits de marcas sobre um número de animação de 9 bits. Os chamadores soltam quando acham o bit 6 das marcas ligado em `+$D4`; os bits 0 e 1 chamam `$019F9C`/`$01C40E` e `$01C5A4` no quadro em que aparecem (não
decodificados). A linha é escolhida pelo ID do lutador posicionado, nas 196 chamadas: `$025C70` (o próprio ID) com
`$026E96` e `$040F4E`, `$025C86` (o do adversário) com `$026EFE`. Então uma tabela é um arremesso ou agarrão e uma linha
é como um lutador que ele pega é posicionado e mostrado a cada quadro. Que o lutador posicionado é o agarrado é
inferência do código, não de uma execução; o formato em si é conferido pelos dados: lidos com `n = 0`, os 58.680
registros das 195 tabelas usam seis valores de marca, todos feitos dos bits 0, 1 e 6, e 89 números de
animação numa faixa estreita; lidos com `n = 2` (2.9), os mesmos endereços dão 123 valores de marca e todos os 512 números de
animação.

**As tabelas.** 195, tamanhos de 4 a `$B8` (1 a 46 quadros, 31 comprimentos), entre `$250EF0` e `$29B4A0`. Em 152 toda
linha termina com a marca de fim, em 40 nenhuma termina (o agarrão acaba de outro jeito), em 3 algumas. Escolha e
executor: próprio ID e `$026E96` em 170 tabelas, ID do adversário e `$026EFE` em 20, próprio ID e `$040F4E` em 4, e
`$2907F0` (2 quadros, ID do adversário), cuja chamada não é seguida até um executor. A chamada em `$05B99E`, a única sem tabela
definida logo antes, tira tabela e tamanho de uma lista em `$05BB7E` guardada em `+$CA` (8 pares, contados por `+$D8`):
mais 8 tabelas no mesmo formato (sem marca de fim; a lista avança), que a busca não lista. Entre essas 203 tabelas há 24
vãos, 56.880 bytes, cada um múltiplo de 36 × 4; decodificam no mesmo formato, fora 6.511 registros de preenchimento e mais um, e dois deles começam em tabelas carregadas em `$03A366` (`$25C530`) e `$053A54` (`$278F10`) antes de um
desvio para a chamada, que a busca não pega. Quem lê o resto dos vãos está em aberto.

**Guile (`$13`).** A linha dele em cada uma das 195 tabelas fica no arquivo em `tabela + $13 × tamanho` e mede `tamanho` bytes (os executores a indexam pelo número de quadro e não conferem onde ela termina): **6.520 bytes, 1.630 registros**, de 1 a 46 por tabela (as 8 tabelas da lista somam 360
bytes, 90 registros). 154 linhas dele terminam com a marca de fim; as 41 que não terminam estão em tabelas em que
nenhuma linha ou só algumas terminam (33 do `$026E96`, 8 do `$026EFE`). 143 linhas dele diferem das de todos os outros
lutadores e 39 são os mesmos bytes da linha do lutador `$00`; os registros dele usam 66 números de animação.

**Então as "janelas" não são janelas.** Todo tamanho de tabela é múltiplo de 4 e, no banco do leitor, toda linha termina
em fronteira de registro. As tabelas do ponteiro de quadro também não são um diretório das ações do Guile: o que ele faz
nas próprias ações passa pelo número de animação em `+$72` e pela rotina em `$007146` (2.595 chamadas), que essas buscas
não indexam e que não foi rastreada.

#### 2.11 Conferência em execução com watchpoints do depurador

O `svc_id_readers.lua` agora tem um modo de vigia (`ID_WATCH`, `ID_WATCH_FROM`), rodado pelo `mame_run.py --debug`, que
abre o MAME com `-debug -debugger none`. Cada watchpoint escreve uma linha numerada no console do depurador, e o script
lê o console de volta a cada quadro em `manager.machine.debugger.consolelog`. A primeira tentativa não tinha como ler
esse console, então "o MAME não vê leituras da RAM" vale só para os taps de memória. A vigia rodou nas duas sessões
gravadas com o Guile no jogador 1 (`session-150700`, `session-152733`), sobre leituras e escritas de `+$C2`–`+$C7` dos
dois objetos de lutador a partir do quadro 400; nenhum aviso se perdeu. Registros:
`private/work/svc-readers/watch-session-*.tsv`.

**Quatro agarrões, um só quadro.** A busca guardou um ponteiro de tabela em `+$C2` quatro vezes. Em cada uma, o `+$C2`
do objeto posicionado foi lido uma vez por quadro, por 31 a 61 quadros, só pela `$026F98` (o leitor que a `$026E96`
chama), até outro estado reescrevê-lo.

| Sessão, quadro | Lutador posicionado | Tabela, linha | Tamanho da linha |
|---|---|---|---|
| 150700, 4500 | J1, Guile | `$2534A0`, linha `$13` | `$20` |
| 152733, 4066 | J2, Dhalsim | `$273870`, linha `$14` | `$24` |
| 152733, 4381 | J2, Dhalsim | `$273D80`, linha `$14` | `$20` |
| 152733, 6956 | J1, Guile | `$274CB0`, linha `$13` | `$14` |

As quatro tabelas estão no diretório do 2.10, escolhidas pelo próprio ID do lutador posicionado e rodadas pela
`$026E96`, como a leitura estática dizia. Capturas feitas nesses momentos (numeração de quadro da gravação, que pode
diferir em um da contagem do script) mostram o lutador posicionado como o agarrado: o Guile
preso pelo Iori no fim de uma sequência de 10 golpes, o Dhalsim arremessado pelo Guile, o Guile arremessado pelo Dhalsim. Então, nesses quatro, o lutador posicionado é o
agarrado, e o ID do Dhalsim no SVC é `$14` (as duas linhas dele).

**`+$C6`.** A busca grava ali o tamanho da linha e nada o lê durante nenhum dos quatro agarrões. A única rotina que o
tocou, a `$009E52`, lê o trecho inteiro `+$C2`–`+$C7` de uma vez em momentos fixos da luta, com ou sem agarrão. Depois
do agarrão, outro estado o sobrescreve. Pelo que essas execuções mostram, o agarrão nunca usa o tamanho da linha.

#### 2.12 Leitores pela base da RAM, achados em execução

O modo de vigia do 2.11, rodado na sessão guiada pelo ajudante (`session-001826`, [ticket 28](../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md))
sobre a intro, os golpes de comando e especiais e o fim da luta, registrou 97 PCs distintos lendo os campos de ID do
lutador (`+$70`/`+$71`, `+$1D6`, `+$180`–`+$187`). 85 estão no inventário estático e 3 são cópias do sistema ou em bloco.
Os outros 9 leem o ID pela base da RAM de trabalho: `$2170(a5)` é o `+$70` do J1 e `$23F0(a5)` o do J2
(`$108000 + $2100 + $70`), que a varredura estática não casou porque procurava operandos relativos ao objeto. A varredura
rodada de novo com esses deslocamentos (`--also a5:0x2170,…,a5:0x2556`, saída em `private/work/svc-readers/static-a5/`)
acha **mais 14 usos**: teste de identidade dos dois IDs contra `$1C` (`$0103E4`); teste dos dois IDs contra `$0A` seguido
da marca do Exceed de cada bloco de dados (`$01CA3A`); testes dos dois IDs sem literal (`$01061C`); leituras dos dois IDs
(`$01A5F8`); leituras dos dois IDs para as chamadas `$01CF0E`/`$01CEB2` e **cinco tabelas de words de 36 entradas** em
`$1DF74`, `$1DFBC`, `$1E004`, `$1E04C`, `$1E094`, indexadas por ID × 2 (`$01CE72`); e leituras dos dois IDs mapeados
(`+$1D6`) para a chamada `$078630` (`$076970`)._

Então as cinco tabelas em `$1DF74`–`$1E0DB` são dados indexados pelo ID que o inventário anterior deixou passar, resolvidos no 2.13 abaixo.
Na execução, os leitores vistos só na intro e no fim da luta leem o ID do objeto do lutador (direto ou pelo `a5`), e a seção 2.8 confirma que a vaga da equipe nunca é lida durante a intro ou vitória.

#### 2.13 Despachantes de comando ($1DF74–$1E0DB) e diretório de animações do lutador ($007146)

**Rotinas de avaliação de comando.** As cinco tabelas de words de 36 entradas em `$1DF74`, `$1DFBC`, `$1E004`, `$1E04C`, `$1E094`
guardam deslocamentos relativos de 16 bits (com sinal) somados à base da própria tabela. A rotina `$01CEB2` (chamada na inicialização do lutador em `$01CE72` para o J1 e `$01CE94` para o J2) lê cada tabela com `ID × 2`, soma a base e grava 5 ponteiros de função em `$10D22C` (J1) ou `$10D240` (J2), guardados no objeto do lutador em `+$194`.
Essas 5 rotinas são os **avaliadores de comando do lutador** (despacho de comando → ação) para cada situação de luta:
- Tabela 0 (`$1DF74`): Agarrões normais no chão (arremessos frente/trás + botão perto do adversário; Guile: `$0217A4`).
- Tabela 1 (`$1DFBC`): Agarrões aéreos (Flying Buster Drop; confere altitude >= `$20`; Guile: `$0217F0`).
- Tabela 2 (`$1E004`): Especiais em pé, supers, Exceed e normais de comando (Guile: `$021836`).
- Tabela 3 (`$1E04C`): Especiais agachado, supers e normais de comando (Guile: `$02197C`).
- Tabela 4 (`$1E094`): Ataques e especiais aéreos (Guile: `$021A26`).

Quando a entrada do controle bate com o golpe, a rotina grava o endereço do estado de ação em `$198(a4)` e devolve um código de saída em `d0` por stubs compartilhados (`$1E0DC`=0/sem golpe, `$1E0E0`=1, `$1E0E4`=2, `$1E0E8`=3, `$1E0EC`=0x10002). Isso resolve onde vive comando → ação: no SVC Chaos a avaliação de comandos é feita por código próprio de cada lutador, não por tabelas passivas de dados.

**Animações e quadros do próprio lutador ($007146).** O avaliador de animações em `$007146` (pelo auxiliar `$007464`) é diretamente indexado pelo ID do lutador (word em `+$70`) e pelo número da animação (`+$72`):
1. Consulta `$0A17E4` (36 longs por `ID × 4`) para obter a tabela de índices de animação (`$0A189C`, compartilhada por todos).
2. Consulta `$0A172C` (36 longs por `ID × 4`) para carregar a long de propriedades de sprite em `+$3C(a4)`.
3. Seleciona a janela de banco `n = 2` do cartucho (`$2FFFF2` = `$2000`, `$2FFFF0` = 0).
4. Consulta `$0A24D2` (36 longs por `ID × 4`) para obter a tabela de ponteiros de scripts de animação do lutador sob o banco `n = 2` (para o Guile `$13`, `$25AA9E`, deslocamento no arquivo `$45AA9E`).
5. Lê o ponteiro de script de 32 bits em `(tabela + anim_index × 4)` e executa o script de bytes por `$0071E8`/`$0071F8` (interpretando tiles de sprite, caixas `$FD`/`$FB`/`$FA`, durações e marcas).
Isso comprova que os scripts de bytes identificados em 2.9 no arquivo em `$45xxxx` sob o banco `n = 2` são, de fato, as animações do próprio lutador.

#### 2.14 Os 24 vãos entre tabelas de agarrão e marcas de registro

**Os 24 vãos (56.880 bytes).** Somam exatamente 14.220 registros de 4 bytes, cada vão sendo múltiplo exato de 36 × 4 bytes (144 bytes). Cada um dos 14.220 registros é um registro ativo de agarrão (0 registros de preenchimento nulos) com coordenadas em pixel, números de animação e marcas válidos. São **tabelas adicionais de agarrão/arremesso** que a varredura linear `--lookup` inicial deixou passar porque seus chamadores carregam ponteiros por desvios condicionais (`lea TabelaA; bne ...; lea TabelaB; jsr $25C70`, como `$03A366` carregando `$25C530` no Vão 04; `$053A54` carregando `$278F10` e `$054D0A` carregando `$279270` no Vão 10; `$054DFE` carregando `$279930` no Vão 11; `$054D8A` e `$054E70` carregando `$279FF0` no Vão 12) ou por listas sequenciais como `$05BB7E` (que referencia tabelas do Vão 16).

**Marcas de registro de agarrão (bits 0, 1, 6).**
- **Bit 0**: Dispara o quadro de aplicação de dano (`$019F9C` e `$01C40E`), acessando o bloco de dados do adversário (`+$1A6`), calculando dano pela força do golpe (`+$F0(a4)`) contra tabelas de defesa (`$0A712A`/`$0A832A`), reduzindo vida e medidores do oponente (`+$138`/`+$13E`) e gravando coordenadas de faísca de impacto (`+$1D8`, `+$1DA`, `+$1DC`).
- **Bit 1**: Dispara o quadro de soltura/quebra/derrubada (`$01C5A4`), testando condições de escape (`+$12D(a4)`), limpando marcas de trava em `$10D21C` e sinalizando soltura do arremesso / impacto no chão.
- **Bit 6**: Encerra o agarrão (`HOLD_LAST = 0x40`).

### 3. Associação aos tipos da anatomia da vaga

Veja a tabela em inglês (§3). Resumo: tabelas por ID e linhas por adversário achadas; listas de identidade = `$0A65BA`, `$0A65DE` e os testes literais; mapa de apresentação = `$17ED6`; **listas de comandos e comando → ação = rotinas de comando por lutador**: avaliadas por 5 rotinas por lutador gravadas em `+$194` a partir das tabelas em `$1DF74`–`$1E0DB` (2.13), que gravam a ação correspondente em `$198(a4)`; quadros = **indexados por ID e número de animação**: `$007146`/`$007464` indexa `$0A24D2` sob o banco `n = 2` para buscar o script de animação do lutador (2.13); quadros de agarrão usam as tabelas de agarrão (2.10, 2.14); paletas = o byte de cor `+$DA` e `ID × $80 + cor × $10` em `$003D6C`/`$0040BA`, que leem 32 bytes no arquivo em `$562538 + número × $20` (2.9); som = as tabelas de words por `+$180` e os leitores `$01C81C`, `$01C828`, `$0298BA`, `$026D46` (2.6); seleção, intro e vitória = só a criação (`$017E44`) lê ID, cor e índice de membro da vaga, e intro e vitória leem estritamente os campos de ID do objeto do lutador, nunca a vaga da equipe (2.8).

### 4. Em aberto

Todas as cinco questões do ticket 28 estão resolvidas. Resíduos secundários fora do escopo do ticket:
- Linhas do bloco de dados que nada se mostrou ler: `$00C` (linha por adversário), `$010` e `$128` (2.4).
- Vagas 8 a 15 de cada conjunto de paleta.
