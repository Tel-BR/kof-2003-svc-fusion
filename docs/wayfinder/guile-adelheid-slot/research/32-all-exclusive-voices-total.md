# Research 32 · How much own sound all SVC Exclusive Characters need, and the routes to a larger sound space

## Result

Static research on the decrypted MAME `svc` and `kof2003` dumps. MAME was not run. Each claim is marked **VERIFIED STATIC** (read from the program, the Z80 tables or the V data, with an address) or **INFERRED** (a rule or a role label). Roles are inferred statically; the MAME confirmation is ticket 33 and was not waited for. Same classification as research 30: voice, fighter-only effect, shared effect (excluded), groups by role table or move record, sizes deduplicated by V range, pages of 256 bytes.

**Scope.** Exclusive Characters are the 30 SVC fighter ids that are not one of the six Shared Characters (Kyo, Iori, Ryo, Terry, Mai, Kim). Four of the 30 (Athena, Red Arremer, Serious Mr. Karate, Shin Akuma) are not selectable on stock MVS (research 03), so the headline uses the other **26** and the 30-fighter figure is given beside it.

- **Everything the 26 own, deduplicated: 7,222,016 bytes = 28,211 pages in 934 distinct V ranges (6.89 MiB).** The 30 fighters: 8,453,120 bytes, 33,020 pages, 1,076 ranges (8.06 MiB). VERIFIED STATIC for sizes; the voice/effect labels are INFERRED. This is **575.7 times** the 12,544 free bytes of ticket 31, 440.8 times the whole 16,384-byte tail, and 43.0% of a 16 MiB V region (50.4% for the 30).
- **Per fighter** (26): from 144,640 bytes (Akuma, 565 pages) to 491,008 bytes (Dan, 1,918 pages); mean 279,513 bytes (about 1,092 pages). Guile is 197,632 bytes (772 pages), which reproduces research 30 exactly (3,840 + 162,560 + 31,232). Summed per fighter the 26 give 7,267,328 bytes; 45,312 bytes (6 ranges) are the same V range in two fighters and count once above.
- **By kind** (per-fighter sums, 26): voices 6,101,760 bytes (84.0%), fighter-only effects 1,165,568 bytes (16.0%). Shared effects (54 ranges, 518,144 bytes not already counted) are left out under the research 30 rule; see Sensitivity.
- **By level of certainty, 26 fighters:**

| Level | Ranges | Bytes | Pages | Times 12,544 |
|---|---|---|---|---|
| Attack voices only (the ticket 31 unit) | 50 | 178,176 | 696 | 14.2 |
| Attack voices and attack tier 2 | 74 | 274,944 | 1,074 | 21.9 |
| Every group with a static trigger | 659 | 4,997,632 | 19,522 | 398.4 |
| Everything, with the rows that have no static trigger | 934 | 7,222,016 | 28,211 | 575.7 |

- **The tail holds attack voices of at most four fighters.** Smallest four (Ryu 1,792, Mars People 2,560, Chun-Li 3,840, Guile 3,840) are 12,032 bytes; the largest four (Violent Ken, Earthquake, Vega, Geese) are 41,984 bytes, 2.6 times the tail. The mean attack-voice need is 6,853 bytes, so the ticket 31 figure of 3,840 per fighter is below average: only Ryu, Mars People, Chun-Li and Guile are at or under it. VERIFIED STATIC for sizes.
- **Routes, cheapest first** (details in the route section):
  1. **Tail only:** 16,384 bytes, nothing to build. Four fighters' attack voices at most.
  2. **Reclaim KOF V pages no descriptor points to:** 6,441 pages, 1,648,896 bytes, 65 runs (longest 100,352 bytes). Data and descriptor edits only. Holds the attack voices of all 26 (10.8% of it), or about 8 whole fighters. Does not hold everything: at best 6,430 of 28,211 pages (22.8%). The 6,235 non-uniform pages are INFERRED to be dead.
  3. **Appending V files alone gains nothing:** the chip's 16-bit page registers already span all 65,536 pages of the 16 MiB (research 25, re-read here).
  4. **Per-channel V bank** (native, a small patch of the vendored ymfm plus a latch and driver code): any size, but needs a bank number per sample, and the sample record has no spare byte.
  5. **Window swap** (the adapter copies one fighter's set into reclaimed pages and rewrites its descriptors when a match starts): the need drops to the two largest fighters at once, 2,406 pages (static-trigger sets) or 3,548 pages (everything), which fits the reclaimed pages. INFERRED design.
  6. **Separate native audio path:** no chip limit, largest build.
- **Two limits other than V bytes.** (a) **M1 descriptors:** KOF has 111 free rows in groups 1 to 7 that need only data (VERIFIED STATIC), against 50 distinct ranges for attack voices only, 659 for the static-trigger set, 934 for everything. Past 111 the Z80 program must change (group tables cannot grow in place; the 256-index cap per group leaves 256 free indices in all). (b) **68000 request table:** 1,080 rows need a position for everything (740 static-trigger, 51 attack-only) against 1,093 zero positions in the 3,535-position KOF table (VERIFIED STATIC count; that zeros are free is INFERRED).
- **Not duplicated in KOF.** None of the 934 ranges is byte-identical to any page-aligned run of the KOF V (0 of 934; compared by hash). VERIFIED STATIC. Reusing KOF samples saves nothing here.

## Method

1. **Sound table and groups (VERIFIED STATIC).** A row `r` is the big-endian word at `0x0A283C + 2r`: prefix byte and index byte. Prefixes `0x16` to `0x1F` select the Z80 groups (bank numbers 6, 5, 0, 9, 1, 4, 2, 8, 3, 7); the index selects a six-byte record (start page at `+1`, inclusive end page at `+3`, little-endian) in the table whose base is read from the directory at `0x2E0E` (`0x2E20` for group 9), and a 256-bit validity mask from `0x2E22`. A row is enabled when its mask bit is set. Rows 0 to 0xDEF were decoded; all 1,920 enabled sample rows are ADPCM-A. No Exclusive block uses group 8 or the ADPCM-B group.
2. **Fighters and blocks.** Fighter ids 0 to 35 and their names are the 36-entry list in the SVC program at `0x0B1073`. Each fighter's block is a run of rows from the 36-word base table at `0x0AF3E8` to the next base (two corrections: Mr. Karate's block ends at row `0x450`; Serious Mr. Karate's block is rows `0x450` to `0x4A0`). Blocks hold 79 to 112 rows.
3. **What a fighter uses (VERIFIED STATIC).** Fourteen fighter-indexed word tables (`0x026D72`, `0x02EAC6`, `0x02EB0E`, `0x02EB56`, `0x02EB9E`, `0x0AF186`, `0x0AF1CE`, `0x0AF310`, `0x0AF358`, `0x0AF3A0`, `0x0AF3E8`, `0x0AF430`, `0x0AF478`, `0x0B0416`) give the role of a row: attack voices (two tables) and attack tier 2, three hurt classes (four tables), launch hurt, KO, three taunts, throw, break-fall. Move records called through `0x025A2E` carry three sound words each; immediates `move.w #row,D0` followed by a call to `0x008476`, `0x00844C`, `0x0084AA` or `0x00848C` (or stored in the fighter object) are the remaining static triggers. A row with no static trigger but in the fighter's block is "no static trigger".
4. **Voice or effect (INFERRED).** A row with a role table entry is a voice. For every other row the block layout decides: voices come first and effects follow a gap of disabled rows, with the effects in Z80 groups 6 and 7 (the effect boundary is the first enabled row from slot 36 on that is in group 6 or 7 and follows a gap, with at least 65% of the later enabled rows in groups 6 to 9). Five fighters needed a hand-set boundary where that rule failed (Iori slot 80, Geese 48, Athena 68, Akuma 48, Hugo 66; three of them are in the 26). A move-record or immediate row before the boundary is a "move voice", after it a "move effect"; rows with no trigger use the same boundary. Labels are heuristic. A label changes a byte total only through the shared-effect exclusion (rule 5): shared voices stay in, shared effects go out.
5. **Shared effect (INFERRED rule of research 30 and ticket 27).** An effect whose V range is also used by a row of another fighter or of the system (any other block) is shared and is excluded. Voices are never excluded for sharing.
6. **Dedupe and groups.** Distinct (start, end) ranges per fighter; when one range is in two groups the group with the higher priority wins (attack, attack tier 2, hurt, launch, KO, taunt, throw, break-fall, move voice, move effect, no-trigger voice, no-trigger effect). Across fighters, identical ranges count once. Pages are bytes divided by 256; all ranges are page-aligned, none overlaps another partially, none crosses a 1 MiB boundary.
7. **Recomputation.** A second script that shares no code with the first decodes the sound table, the Z80 directory, masks and records itself, reads only the classification result, and recomputes: every classified range is an independently decoded descriptor range (933 of 934 checked in the 30-fighter list; the exception is a Kyo effect row, a Shared Character outside the scope); no two ranges of one fighter overlap; the per-level totals above (50/178,176/696, 659/4,997,632/19,522, 934/7,222,016/28,211 for 26 fighters; 55/195,072/762, 757/5,829,632/22,772, 1,076/8,453,120/33,020 for 30) are identical; Guile's block is 80 rows with 38 enabled and 3,840 + 162,560 + 31,232 = 197,632; and the KOF V coverage (6,441 unreferenced pages, tail unreferenced) is identical. The roles and the shared rule are not re-derived by the second script.

## Per fighter: 26 selectable Exclusive Characters

Columns after "Own ranges" are bytes. "Block rows (enabled)" counts the rows of the fighter's own block in the sound table and how many are enabled, shared effects included. "Own ranges" is the number of distinct V ranges counted for the fighter. Attack tier 2 is the third attack voice table. "Hurt, launch, KO" is the sum of the three reaction groups; "Taunt, throw, break-fall" the three small groups (a fighter with a null table entry has 0 there). "Move voices" are voices triggered from move records and immediates (specials, supers, other moves). Totals are per fighter; the deduplicated total across fighters is in the Result.


| Id | Fighter | Block rows (enabled) | Own ranges | Attack voices | Attack tier 2 | Hurt, launch, KO | Taunt, throw, break-fall | Move voices (specials, supers) | Voices with no static trigger | Own effects | Total bytes | Pages | Shared effects left out (ranges, bytes) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | Kasumi | 96 (45) | 35 | 7,168 | 4,352 | 36,864 | 9,216 | 79,616 | 45,568 | 37,376 | 220,160 | 860 | 3, 18,688 |
| 7 | Mr. Karate | 80 (41) | 32 | 5,376 | 3,584 | 27,648 | 8,960 | 123,904 | 50,176 | 7,680 | 227,328 | 888 | 7, 59,904 |
| 8 | Choi | 80 (43) | 33 | 7,168 | 2,816 | 40,192 | 13,056 | 101,376 | 52,992 | 77,824 | 295,424 | 1,154 | 4, 41,216 |
| 9 | Earthquake | 80 (46) | 38 | 10,752 | 5,120 | 48,384 | 19,712 | 151,808 | 26,624 | 79,104 | 341,504 | 1,334 | 4, 29,440 |
| 10 | Genjuro | 112 (77) | 49 | 6,912 | 4,608 | 43,264 | 15,360 | 167,424 | 98,560 | 81,152 | 417,280 | 1,630 | 7, 88,320 |
| 11 | Shiki | 80 (43) | 32 | 5,120 | 2,560 | 34,304 | 11,776 | 102,912 | 55,296 | 21,248 | 233,216 | 911 | 8, 72,192 |
| 12 | Geese | 80 (52) | 42 | 11,264 | 7,168 | 75,264 | 14,848 | 136,448 | 104,192 | 56,832 | 406,016 | 1,586 | 5, 50,944 |
| 13 | Mars People | 96 (43) | 25 | 2,560 | 4,096 | 20,480 | 13,056 | 20,736 | 0 | 142,336 | 203,264 | 794 | 2, 28,672 |
| 14 | Goenitz | 80 (46) | 33 | 6,912 | 4,352 | 35,584 | 22,016 | 72,704 | 119,040 | 19,456 | 280,064 | 1,094 | 7, 55,040 |
| 16 | Ryu | 80 (38) | 25 | 1,792 | 3,328 | 18,688 | 12,288 | 67,840 | 49,408 | 0 | 153,344 | 599 | 7, 95,744 |
| 17 | Ken | 96 (51) | 32 | 8,704 | 3,840 | 26,112 | 12,800 | 82,176 | 53,504 | 0 | 187,136 | 731 | 9, 93,184 |
| 18 | Chun-Li | 80 (46) | 35 | 3,840 | 0 | 38,144 | 8,960 | 60,160 | 67,584 | 8,704 | 187,392 | 732 | 7, 77,056 |
| 19 | Guile | 80 (38) | 33 | 3,840 | 4,352 | 35,328 | 9,728 | 73,472 | 39,680 | 31,232 | 197,632 | 772 | 3, 23,040 |
| 20 | Dhalsim | 80 (45) | 29 | 5,376 | 4,096 | 45,568 | 32,000 | 54,784 | 57,088 | 20,224 | 219,136 | 856 | 5, 46,592 |
| 21 | M. Bison | 97 (55) | 38 | 6,912 | 2,816 | 51,712 | 17,920 | 83,968 | 121,088 | 12,032 | 296,448 | 1,158 | 6, 46,080 |
| 22 | Balrog | 79 (47) | 28 | 8,448 | 3,840 | 33,792 | 18,432 | 64,256 | 47,104 | 10,752 | 186,624 | 729 | 8, 68,352 |
| 23 | Sagat | 80 (37) | 25 | 7,424 | 4,352 | 36,608 | 7,424 | 65,024 | 59,136 | 0 | 179,968 | 703 | 6, 63,232 |
| 24 | Vega | 96 (50) | 40 | 10,752 | 3,328 | 63,488 | 16,128 | 93,952 | 122,880 | 22,272 | 332,800 | 1,300 | 7, 50,432 |
| 25 | Akuma | 80 (53) | 21 | 8,192 | 3,584 | 47,872 | 0 | 56,320 | 16,128 | 12,544 | 144,640 | 565 | 15, 136,704 |
| 26 | Hugo | 96 (60) | 47 | 8,448 | 6,144 | 53,248 | 15,616 | 129,792 | 134,656 | 41,216 | 389,120 | 1,520 | 4, 27,136 |
| 27 | Tessa | 80 (51) | 44 | 7,168 | 2,560 | 32,512 | 7,424 | 69,376 | 39,424 | 170,240 | 328,704 | 1,284 | 4, 45,824 |
| 28 | Zero | 96 (67) | 58 | 5,120 | 0 | 56,064 | 27,904 | 62,208 | 84,224 | 133,376 | 368,896 | 1,441 | 6, 96,512 |
| 29 | Demitri | 80 (44) | 35 | 5,632 | 2,816 | 51,712 | 15,360 | 88,320 | 77,824 | 65,280 | 306,944 | 1,199 | 7, 86,528 |
| 30 | Dan | 96 (73) | 61 | 6,144 | 4,608 | 46,592 | 6,912 | 210,432 | 183,296 | 33,024 | 491,008 | 1,918 | 6, 62,976 |
| 32 | Orochi Iori | 80 (47) | 38 | 7,936 | 4,608 | 44,800 | 19,968 | 92,416 | 139,520 | 81,664 | 390,912 | 1,527 | 4, 31,232 |
| 34 | Violent Ken | 96 (48) | 32 | 9,216 | 3,840 | 32,256 | 12,544 | 100,608 | 123,904 | 0 | 282,368 | 1,103 | 9, 95,744 |
| | **Sum of fighters** | | 940 | 178,176 | 96,768 | 1,076,480 | 369,408 | 2,412,032 | 1,968,896 | 1,165,568 | 7,267,328 | 28,388 | |

## Per fighter: the four other non-shared fighters

Athena, Red Arremer, Serious Mr. Karate and Shin Akuma, same columns. They are outside the 26 and inside the 30. Athena has no shared effect (her 328,448 bytes of own effects are the largest of any fighter) and her total is the largest of the 30 (628,480 bytes, 2,455 pages).

| Id | Fighter | Block rows (enabled) | Own ranges | Attack voices | Attack tier 2 | Hurt, launch, KO | Taunt, throw, break-fall | Move voices (specials, supers) | Voices with no static trigger | Own effects | Total bytes | Pages | Shared effects left out (ranges, bytes) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15 | Athena | 112 (77) | 74 | 6,656 | 4,352 | 48,896 | 13,568 | 77,824 | 148,736 | 328,448 | 628,480 | 2,455 | 0, 0 |
| 31 | Red Arremer | 80 (38) | 33 | 6,656 | 4,352 | 31,744 | 14,848 | 35,072 | 82,944 | 168,960 | 344,576 | 1,346 | 2, 25,088 |
| 33 | Serious Mr. Karate | 80 (47) | 32 | 6,144 | 2,560 | 30,720 | 9,216 | 89,344 | 60,672 | 9,984 | 208,640 | 815 | 8, 72,448 |
| 35 | Shin Akuma | 80 (46) | 23 | 8,192 | 3,584 | 47,872 | 7,168 | 38,144 | 19,456 | 51,968 | 176,384 | 689 | 11, 94,208 |
| | **Sum of fighters** | | 162 | 27,648 | 14,848 | 159,232 | 44,800 | 240,384 | 311,808 | 559,360 | 1,358,080 | 5,305 | |

## Totals by group and sensitivity

Per-fighter sums, 26 fighters (ranges are counted per fighter, so 940; the 6 repeated ranges are removed in the 934 of the Result):

| Group | Ranges | Bytes |
|---|---|---|
| Attack voices | 50 | 178,176 |
| Attack tier 2 | 24 | 96,768 |
| Hurt (light, medium, heavy) | 95 | 354,560 |
| Launch hurt | 24 | 339,200 |
| KO | 26 | 382,720 |
| Taunt | 27 | 279,040 |
| Throw | 12 | 48,384 |
| Break-fall | 10 | 41,984 |
| Move voices (specials, supers, other moves) | 312 | 2,412,032 |
| Move effects (fighter-only) | 82 | 890,368 |
| Voices with no static trigger | 236 | 1,968,896 |
| Effects with no static trigger | 42 | 275,200 |
| **Sum** | **940** | **7,267,328** |

For the 30 fighters the same groups sum to 8,625,408 bytes and 1,102 ranges; deduplicated, 8,453,120 bytes (the Mr. Karate pair and the Akuma pair share ranges).

- **Sensitivity 1: shared effects.** 56 enabled effect rows of the 26 are classed shared (530,432 bytes; 54 ranges, 518,144 bytes, are not already counted as a voice of someone else). 42 of the 56 ranges (360,704 bytes) are also used by the system rows, by Shared Characters or by fighters outside the 26. 8 ranges (110,336 bytes) are used by exactly two of the 26 and 6 ranges (59,392 bytes) by three to five. If all 26 are imported and the shared effects must be added once, the total is 7,740,160 bytes (30,235 pages), +7.2%. The 13 ranges that are shared only among the 26 and not otherwise counted are 165,120 bytes of that. For the 30: 8,983,296 bytes, 35,091 pages. INFERRED, because whether KOF already holds an equivalent sample for each shared effect is not checked (ticket 27 rule 2).
- **Sensitivity 2: rows with no static trigger.** The 934 ranges include 278 ranges (2,224,512 bytes by 26-fighter per-fighter sums: voices 1,968,896, effects 275,200... see note) that no static trigger reaches. Without them the total is 4,997,632 bytes (19,522 pages, 659 ranges). Research 30 left the eight such rows of Guile (39,680 bytes) open; the same holds here, they may be win or intro voices, and only a MAME run (ticket 33) decides.
- **Sensitivity 3: the hidden four.** Adding the four non-selectable fighters adds 1,231,104 bytes (4,809 pages) to the deduplicated total: 8,453,120 against 7,222,016.
- **Distribution.** Per fighter, the "everything" total falls between 144,640 and 491,008 bytes; the three largest are Dan (491,008), Genjuro (417,280) and Geese (406,016); the three smallest are Akuma (144,640), Ryu (153,344) and Sagat (179,968). The largest single sample is 39,680 bytes (155 pages), so every sample fits inside any reclaimed run of 155 pages or more.

## Routes to a larger sound space

### What the limits are

- **Chip address space (VERIFIED STATIC).** The YM2610 ADPCM-A start and end are each a pair of 8-bit registers, the page number being the address divided by 256 (NeoGeo Dev Wiki, ADPCM; `ymfm_adpcm.h:106-107` builds a 16-bit value, `ymfm_adpcm.cpp:128` shifts it by 8). That is 65,536 startable pages, 16 MiB, and the KOF V already spans exactly that: V1 and V2 of 8 MiB each (`game.c:40`). A sample is 256 bytes to 1 MiB and may not cross a 1 MiB boundary (NeoGeo Dev Wiki, ADPCM); ymfm's end test compares only the low 20 bits (`ymfm_adpcm.cpp:172-173`). ADPCM-B uses the same 16-bit registers and a 24-bit counter (`ymfm_adpcm.cpp:506`). Research 25 tested a start at `0x1000000` through the registers and it wrapped to 0.
- **Native V loader (VERIFIED STATIC).** It reads the files named in the descriptor's `.vrom` list, up to eight (`neogeo.c:253-259`, `NG_MAX_PARTS`), and hands them to the YM2610 adapter (`neogeo.c:270`), which concatenates them behind a 32-bit address and returns 0 beyond the last byte (`ym2610.cpp:22-29`). So the backing store can be larger than 16 MiB; the chip cannot start inside the extra part.
- **KOF V (VERIFIED STATIC).** 1,689 ADPCM-A rows with endpoints (1,646 distinct ranges) and 28 ADPCM-B rows cover 55,063 and 4,032 pages, none in both; **6,441 pages (1,648,896 bytes) are not covered by any descriptor**, in 65 runs, the tail run `0xFFC000` to `0x1000000` (16,384 bytes) among them. Run sizes: median 62 pages, 26 runs of 100 pages or more, longest five 392, 313, 275, 266 and 240 pages. Of the 6,441 pages, 206 (52,736 bytes) are one repeated byte value and 6,235 (1,596,160 bytes) are not. Two independent parses agree.
- **KOF M1 (VERIFIED STATIC).** The Z80 driver code `[0, 0x2E00)` is identical in KOF and SVC. ADPCM-A records are in groups 1 to 7 (six bytes each, directory `0x2E0E`). Free rows (table room with no mask bit and no record): 16, 42, 12, 9, 7, 7, 18 = **111** in groups 1 to 7 (KOF bases `0x4410`, `0x49B0`, `0x4E6C`, `0x540C`, `0x59AC`, `0x5F4C`, `0x64EC`); each group is capped at 256 indices, leaving 256 free indices in all (32, 96, 28, 25, 23, 23, 29). Setting a mask bit and writing a record is a data edit; moving a table to get more rows is not (see below). Bytes 0 and 5 of a record take 21 and 17 distinct values across the 1,536 KOF records (24 and 17 in SVC), so they carry data and cannot be assumed spare. Free bytes: five runs of zero bytes of 64 bytes or more in the fixed window beyond `0x2E00` (85 at `0x2E3C`, 426 at `0x2ED2`, 64 at `0x30DC`, 90 at `0x333C`, 64 at `0x7765`; 729 bytes in all), and a run of 6,250 identical bytes at file offsets `[0x1E796, 0x20000)` of the 512 KiB M1, repeated in each 128 KiB region. The native adapter masks bank offsets to 256 KiB (`audio.c:149-157`), so the first two regions are reachable.
- **KOF 68000 request table (VERIFIED STATIC, research 25).** 3,535 word positions from `0x016CC2` to the next routine at `0x018860`, 2,442 nonzero (1,093 zero). The index is 12 bits (4,096 values). The access uses an indexed PC-relative mode with an 8-bit displacement, so moving the table needs a patch of that instruction and regeneration of the recompiled code.

### Routes

| # | Route | Room it gives | What it changes | What it costs | Status |
|---|---|---|---|---|---|
| A | **Tail only** | 16,384 bytes (64 pages), 12,544 after Guile's 3,840 | Nothing new | Attack voices of at most four fighters (smallest four 12,032 bytes). Everything else stays out. | VERIFIED STATIC for sizes and for the run being unreferenced; contiguity of the 12,544 is INFERRED (ticket 30) |
| B | **Reclaim V pages no descriptor points to** | 6,441 pages = 1,648,896 bytes incl. the tail (65 runs; each sample must fit one run and not cross 1 MiB; splitting the runs at 1 MiB leaves the 65 runs unchanged) | Data: samples copied from the SVC V into the runs at page-aligned places, one descriptor each in the 111 free rows, one 68000 request position each, then wiring as in the first import. Tool: a placement script (first-fit-decreasing packs well) and a V writer in the generator, like the reversible graphics script. | All 50 attack-voice ranges (696 pages, 10.8% of the room) and tier 2 (1,074 pages, 16.7%) fit; 111 rows cover 50 attack voices plus 61 more. Static-trigger sets: 6,408 of 19,522 pages placed (32.8%), 11 whole fighters by smallest-first (5,980 pages). Everything: 6,430 of 28,211 pages (22.8%), 8 whole fighters (5,625 pages). Risk: a non-uniform unreferenced page may be read by something not traced (BIOS sound driver, a Z80 path that does not use the tables). The 6,235 non-uniform pages are a count, not a proof of being dead. | Sizes VERIFIED STATIC; "dead" INFERRED |
| C | **Grow V by appending files** (the graphics growth precedent) | 0 startable pages. The backing store grows; the registers cannot name it | One more name in `.vrom` (`game.c:40`), within `NG_MAX_PARTS` 8. The graphics precedent is one value (`.crom_size`), a reversible script, a loader that zero-fills and pads (`growth/README.md:65`, `graphics-set-growth/spec.md:42-46`). V has no such value: the loader uses the real file sizes. | Useful only with D or E. Alone it gives nothing (research 25 wrap test). | VERIFIED STATIC |
| D | **Per-channel V bank** (native only) | Any size up to the files the loader takes (one more 8 MiB file holds all 7.2 MB; 64 MiB at eight files) | Vendored ymfm: OR a bank number above bit 24 into the 32-bit counter set at key-on (`ymfm_adpcm.cpp:128`), which the 20-bit end compare ignores; same for ADPCM-B if used (not used by these fighters). Adapter: a latch on a free Z80 output port (`audio.c:198-211` leaves ports `0x01-0x03`, `0x09-0x0B`, `0x0D-0x0F` unused) and a bank per sample. Z80 driver: write the latch before key-on, with a bank number per sample from a record byte or a new group. The vendored ymfm and the toolkit are third-party with the licence undecided, so the change must be a repeatable script like the graphics one. | The record bytes 0 and 5 are in use, so the bank needs a new record format or group, hence Z80 code in the 729 free bytes of the fixed window (size not measured) or banked code. Still bound by descriptors (111 free rows, 256 free indices) and by the 68000 positions. Capacity of the extra file is not the limit. | Chip side VERIFIED STATIC (lines read, change not built); Z80 side INFERRED |
| E | **Window swap** (native only) | A window of reclaimed pages reused per match: the two largest fighters at once need 2,406 pages (static-trigger sets, Genjuro and Geese or Earthquake) or 3,548 pages (everything, Dan and Genjuro); both fit the 6,441 reclaimed pages (first-fit places all) | At match start the adapter copies the chosen fighters' samples into the window and rewrites their descriptors (the native program keeps M1 in memory) and the 68000 mapping stays fixed per slot. No chip change. | Descriptors: the two most descriptor-heavy fighters need 72 (static-trigger) or 119 (everything: Dan 61, Zero 58) rows; the 111 free data-only rows cover the first, not the second. A swap hook, a data store of every fighter's set, and a rule for the second fighter's window. Copy time at load. | Sizes VERIFIED STATIC; the design INFERRED |
| F | **Separate native audio path** | No chip limit. The 26 fighters are 7,222,016 bytes of ADPCM-A (6.89 MiB), or about 27.5 MiB decoded to 16-bit PCM (two samples per byte, two bytes each; arithmetic) | Adapter: intercept the sound command and mix the fighter's sample outside the YM2610; an ADPCM-A decoder or a pre-decoded store; a timing, pan, volume and cut-off rule for 60 Hz triggers and for sharing the six channels (research 25 names these as the open rules). Nothing in V, M1 or the Z80. | The largest build and a new behaviour surface (mixing with the KOF audio), but no descriptor, V-page or Z80 limit. | INFERRED |

**Reading the table.** B is the only route that is data-only and has real room; it is enough for every fighter's attack voices and for roughly a third of the voices that have a static trigger, never for everything. To hold everything (28,211 pages, 934 descriptors, 1,080 request positions) a route must lift three limits at once: V pages (D, E or F), M1 descriptors (a Z80 change, or swapping descriptors as in E, or F) and 68000 positions (1,093 zero positions, or a relocated table up to 4,096 positions, 1,654 free). Of these, only F removes all three; E removes the V and, for the static-trigger set, the descriptor limit.

**Descriptor cost beyond 111.** A group table cannot grow in place (the next table follows it). A new table in the 729 free fixed-window bytes holds about 121 records (729/6). The 6,250-byte run holds 1,041 records (the 934 needed take 5,604 bytes), but the driver reads descriptors through 16-bit table pointers in the directory, and a table above `0x8000` needs bank-switching around each read. INFERRED: the Z80 reader was not disassembled in this ticket.

## Unresolved and what only a MAME run or a build can confirm

- **Roles and labels (ticket 33).** The voice/effect/no-trigger labels are static; the voice or effect nature of the 278 no-trigger ranges and of the 82 move effects is not heard. The group totals are stable; the shared-effect exclusion moves with the labels (Sensitivity 1).
- **Whether the "dead" KOF pages are dead.** 6,235 non-uniform unreferenced pages; the BIOS sound driver, ADPCM-B uses beyond the 28 rows, and any Z80 path outside the tables were not traced.
- **The Z80 reader of descriptors and the key-on path.** Cost of D and of table relocation needs the disassembly of the driver; this ticket measured only the free bytes.
- **Whether zero positions in the KOF 68000 table are free** (1,093 of them), and how the first import's request wiring (ticket 27) will be applied to 26 fighters at once.
- **The SVC versions of Shared Characters** (Kyo, Iori, Ryo, Terry, Mai, Kim) are outside this count; the map lists them as a later question.
- **Real playing length and the page-by-page order of the 26 sets** (the sizes are nominal).
- **The NeoGeo Dev Wiki page on the Z80 I/O ports could not be fetched**; the free output ports are read from the toolkit's `z_out` only, and a port free in the toolkit may be used on hardware.

## Sources

Addresses read (decrypted MAME dumps, not committed; only addresses, sizes, counts remain here):

- SVC main CPU (`svc-mame/maincpu.bin`): sound table `0x0A283C` (rows 0 to `0xDEF`); fighter block bases `0x0AF3E8`; fighter id list `0x0B1073`; role tables `0x026D72`, `0x02EAC6`, `0x02EB0E`, `0x02EB56`, `0x02EB9E`, `0x0AF186`, `0x0AF1CE`, `0x0AF310`, `0x0AF358`, `0x0AF3A0`, `0x0AF3E8`, `0x0AF430`, `0x0AF478`, `0x0B0416`; move-record call `0x025A2E`; sound helpers `0x008476`, `0x00844C`, `0x0084AA`, `0x00848C`, `0x01C81C`, `0x01C838`; Guile block `0x0A3BBC` to `0x0A3C5A`.
- SVC Z80 (`svc-assets-mame/audiocpu.bin`, file offset `0x10000` is Z80 address 0): directory `0x2E0E`, `0x2E20`, masks `0x2E22`, group bases `0x3FE4`, `0x442E`, `0x49CE`, `0x4F6E`, `0x550E`, `0x5AAE`, `0x604E`, `0x64B6`. SVC V (`svc-assets-mame/adpcma.bin`, 16,777,216 bytes).
- KOF Z80 (`kof2003-mame/audiocpu.bin`): directory `0x2E0E`, bases `0x3FE4`, `0x4410`, `0x49B0`, `0x4E6C`, `0x540C`, `0x59AC`, `0x5F4C`, `0x64EC`, group 8 `0x6AAC`, ADPCM-B table `0x75FA` to `0x7766` (13-byte rows). KOF V (`kof2003-mame/adpcma.bin`, 16,777,216 bytes). KOF 68000: table `0x016CC2` to `0x018860`.
- Repository: `private/work/samsho-runtime-source/neogeorecomp/src/neogeo.c:253-270`, `src/ym2610.cpp:22-29`, `src/audio.c:128-160,172-211`, `ext/ymfm/src/ymfm_adpcm.cpp:128,172-179,506`, `ext/ymfm/src/ymfm_adpcm.h:106-107`; `private/work/kof2003-port/src/game.c:40`; `tools/kof2003/growth/README.md:65`; `docs/specs/graphics-set-growth/spec.md:42-46`; research 03 (roster), 25 (KOF playback, V and M1 facts, `25-findings` lines 31, 41, 43, 47, 67-69), 26 and 30 (SVC Guile sounds and classification), tickets 27, 31 and 32.
- NeoGeo Dev Wiki, ADPCM: https://wiki.neogeodev.org/index.php?title=ADPCM (register pairs, 256-byte steps, sample 256 bytes to 1 MiB, no crossing of 1 MiB pages, ADPCM-B up to 16 MiB).

Scratch tools (git-ignored, under `private/research-wt/32/`): the classification pipeline built on research 30's `lib.py`, a V packing script, and `crosscheck.py` (the independent recomputation).

---

# Pesquisa 32 · Quanto som próprio todos os Personagens Exclusivos do SVC pedem e as rotas para um espaço de som maior

## Resultado

Pesquisa estática nos dumps decifrados do MAME de `svc` e `kof2003`. O MAME não foi executado. Cada afirmação está rotulada como **ESTÁTICO VERIFICADO** (lido do programa, das tabelas do Z80 ou dos dados de V, com endereço) ou **INFERIDO** (uma regra ou rótulo de papel). Os papéis são inferidos estaticamente; a confirmação via MAME é o ticket 33 e não foi aguardada aqui. Mesma classificação da pesquisa 30: voz, efeito exclusivo do lutador, efeito compartilhado (excluído), grupos por tabela de papel ou registro de golpe, tamanhos desduplicados por faixa V, páginas de 256 bytes.

**Escopo.** Personagens Exclusivos são os 30 IDs de lutadores do SVC que não são um dos seis Personagens Compartilhados (Kyo, Iori, Ryo, Terry, Mai, Kim). Quatro dos 30 (Athena, Red Arremer, Serious Mr. Karate, Shin Akuma) não são selecionáveis no hardware MVS padrão (pesquisa 03), logo o número principal usa os outros **26**, e o número de 30 lutadores é apresentado ao lado.

- **Tudo o que os 26 possuem, desduplicado: 7.222.016 bytes = 28.211 páginas em 934 faixas V distintas (6,89 MiB).** Os 30 lutadores: 8.453.120 bytes, 33.020 páginas, 1.076 faixas (8,06 MiB). ESTÁTICO VERIFICADO para tamanhos; rótulos de voz/efeito são INFERIDOS. Isso representa **575,7 vezes** os 12.544 bytes livres do ticket 31, 440,8 vezes a cauda inteira de 16.384 bytes, e 43,0% de uma região V de 16 MiB (50,4% para os 30).
- **Por lutador** (26): de 144.640 bytes (Akuma, 565 páginas) a 491.008 bytes (Dan, 1.918 páginas); média de 279.513 bytes (cerca de 1.092 páginas). Guile soma 197.632 bytes (772 páginas), reproduzindo a pesquisa 30 com exatidão (3.840 + 162.560 + 31.232). Somados lutador a lutador, os 26 dão 7.267.328 bytes; 45.312 bytes (6 faixas) são a mesma faixa V em dois lutadores e contam uma vez acima.
- **Por tipo** (somas por lutador, 26): vozes 6.101.760 bytes (84,0%), efeitos exclusivos do lutador 1.165.568 bytes (16,0%). Efeitos compartilhados (54 faixas, 518.144 bytes não contados previamente) ficam de fora pela regra da pesquisa 30; ver Sensibilidade.
- **Por nível de certeza, 26 lutadores:**

| Nível | Faixas | Bytes | Páginas | Vezes 12.544 |
|---|---|---|---|---|
| Apenas vozes de ataque (unidade do ticket 31) | 50 | 178.176 | 696 | 14,2 |
| Vozes de ataque e 2º nível de ataque | 74 | 274.944 | 1.074 | 21,9 |
| Todo grupo com gatilho estático | 659 | 4.997.632 | 19.522 | 398,4 |
| Tudo, incluindo as linhas sem gatilho estático | 934 | 7.222.016 | 28.211 | 575,7 |

- **A cauda comporta vozes de ataque de no máximo quatro lutadores.** Os quatro menores (Ryu 1.792, Mars People 2.560, Chun-Li 3.840, Guile 3.840) somam 12.032 bytes; os quatro maiores (Violent Ken, Earthquake, Vega, Geese) somam 41.984 bytes, 2,6 vezes a cauda inteira. A necessidade média de vozes de ataque é de 6.853 bytes, portanto o valor de 3.840 do ticket 31 está abaixo da média: apenas Ryu, Mars People, Chun-Li e Guile estão nele ou abaixo. ESTÁTICO VERIFICADO para tamanhos.
- **Rotas, da mais barata à mais cara** (detalhes na seção de rotas):
  1. **Apenas a cauda livre:** 16.384 bytes, nada a construir. No máximo as vozes de ataque de quatro lutadores.
  2. **Reaproveitar páginas V do KOF sem descritor:** 6.441 páginas, 1.648.896 bytes, 65 trechos (o maior com 100.352 bytes). Apenas edição de dados e descritores. Comporta as vozes de ataque de todos os 26 (10,8% do espaço), ou cerca de 8 lutadores completos. Não comporta tudo: no máximo 6.430 de 28.211 páginas (22,8%). As 6.235 páginas não uniformes são INFERIDAS como mortas.
  3. **Apenas anexar arquivos V não ganha nada:** os registradores de página de 16 bits do chip já cobrem todas as 65.536 páginas dos 16 MiB (pesquisa 25, relida aqui).
  4. **Banco V por canal** (nativo, pequeno remendo no ymfm embutido mais um latch e código no driver): qualquer tamanho, mas necessita de número de banco por amostra, e o registro da amostra não possui byte sobrando.
  5. **Troca de janela** (o adaptador copia o conjunto do lutador para as páginas reaproveitadas e reescreve seus descritores quando a partida inicia): a necessidade cai para os dois maiores lutadores simultâneos, 2.406 páginas (conjuntos com gatilho estático) ou 3.548 páginas (tudo), o que cabe nas páginas reaproveitadas. Projeto INFERIDO.
  6. **Caminho de áudio nativo separado:** sem limite de chip, maior build.
- **Dois limites além dos bytes de V.** (a) **Descritores na M1:** o KOF possui 111 linhas livres nos grupos 1 a 7 que pedem apenas dados (ESTÁTICO VERIFICADO), contra 50 faixas distintas só para vozes de ataque, 659 para o conjunto com gatilho estático e 934 para tudo. Acima de 111 o programa do Z80 precisa mudar (as tabelas de grupos não podem crescer no lugar; o teto de 256 índices por grupo deixa 256 índices livres no total). (b) **Tabela de pedidos do 68000:** 1.080 linhas precisam de posição para tudo (740 com gatilho estático, 51 só de ataque) contra 1.093 posições zeradas na tabela de 3.535 posições do KOF (contagem ESTÁTICA VERIFICADA; que zeros estejam livres é INFERIDO).
- **Sem duplicação no KOF.** Nenhuma das 934 faixas é byte a byte idêntica a qualquer trecho alinhado a página do V do KOF (0 de 934; comparado por hash). ESTÁTICO VERIFICADO. Reaproveitar amostras do KOF não economiza nada aqui.

## Método

1. **Tabela de som e grupos (ESTÁTICO VERIFICADO).** Uma linha `r` é a palavra big-endian em `0x0A283C + 2r`: byte de prefixo e byte de índice. Prefixos `0x16` a `0x1F` selecionam os grupos do Z80 (números de banco 6, 5, 0, 9, 1, 4, 2, 8, 3, 7); o índice seleciona um registro de seis bytes (página inicial em `+1`, página final inclusiva em `+3`, little-endian) na tabela cuja base é lida do diretório em `0x2E0E` (`0x2E20` para o grupo 9), e uma máscara de validade de 256 bits em `0x2E22`. Uma linha está ativa quando o bit da sua máscara está ligado. As linhas 0 a `0xDEF` foram decodificadas; todas as 1.920 linhas de amostra ativas são ADPCM-A. Nenhum bloco Exclusivo usa o grupo 8 ou o grupo ADPCM-B.
2. **Lutadores e blocos.** Os IDs de lutadores 0 a 35 e seus nomes são a lista de 36 entradas no programa do SVC em `0x0B1073`. O bloco de cada lutador é um trecho de linhas da tabela base de 36 palavras em `0x0AF3E8` até a próxima base (duas correções: o bloco do Mr. Karate termina na linha `0x450`; o bloco do Serious Mr. Karate são as linhas `0x450` a `0x4A0`). Os blocos contêm de 79 a 112 linhas.
3. **O que um lutador usa (ESTÁTICO VERIFICADO).** Catorze tabelas de palavras indexadas por lutador (`0x026D72`, `0x02EAC6`, `0x02EB0E`, `0x02EB56`, `0x02EB9E`, `0x0AF186`, `0x0AF1CE`, `0x0AF310`, `0x0AF358`, `0x0AF3A0`, `0x0AF3E8`, `0x0AF430`, `0x0AF478`, `0x0B0416`) fornecem o papel de uma linha: vozes de ataque (duas tabelas) e 2º nível de ataque, três classes de dor (quatro tabelas), dor de lançamento, nocaute, três provocações, arremesso, recuperação de queda. Registros de golpes chamados através de `0x025A2E` carregam três palavras de som cada; imediatos `move.w #linha,D0` seguidos por chamada a `0x008476`, `0x00844C`, `0x0084AA` ou `0x00848C` (ou gravados no objeto do lutador) são os demais gatilhos estáticos. Uma linha sem gatilho estático dentro do bloco do lutador é "sem gatilho estático".
4. **Voz ou efeito (INFERIDO).** Uma linha com entrada numa tabela de papel é uma voz. Para todas as demais linhas, a disposição do bloco decide: vozes vêm primeiro e efeitos vêm após um vão de linhas desativadas, com efeitos nos grupos 6 e 7 do Z80 (a fronteira de efeitos é a primeira linha ativa a partir do slot 36 que pertença ao grupo 6 ou 7 e siga um vão, com ao menos 65% das linhas ativas posteriores nos grupos 6 a 9). Cinco lutadores precisaram de fronteira manual onde a regra falhou (Iori slot 80, Geese 48, Athena 68, Akuma 48, Hugo 66; três deles entre os 26). Linhas de registros de golpes ou imediatos antes da fronteira são "voz de golpe", após ela "efeito de golpe"; linhas sem gatilho seguem a mesma fronteira. Rótulos são heurísticos. Um rótulo só altera o total de bytes pela exclusão de efeitos compartilhados (regra 5): vozes compartilhadas permanecem, efeitos compartilhados saem.
5. **Efeito compartilhado (regra INFERIDA da pesquisa 30 e ticket 27).** Um efeito cuja faixa V também é usada por uma linha de outro lutador ou do sistema (qualquer outro bloco) é compartilhado e excluído. Vozes nunca são excluídas por compartilhamento.
6. **Desduplicação e grupos.** Faixas (início, fim) distintas por lutador; quando uma faixa está em dois grupos, o grupo de maior prioridade vence (ataque, 2º nível de ataque, dor, lançamento, nocaute, provocação, arremesso, recuperação, voz de golpe, efeito de golpe, voz sem gatilho, efeito sem gatilho). Entre lutadores distintos, faixas idênticas contam uma única vez. Páginas são bytes divididos por 256; todas as faixas são alinhadas em páginas, nenhuma se sobrepõe parcialmente, nenhuma cruza fronteira de 1 MiB.
7. **Recomputação.** Um segundo script que não compartilha código com o primeiro decodifica a tabela de som, o diretório do Z80, máscaras e registros diretamente, lê apenas a classificação de saída e recomputa: toda faixa classificada é uma faixa de descritor decodificada de forma independente (933 de 934 conferidas na lista de 30 lutadores; a exceção é uma linha de efeito do Kyo, Personagem Compartilhado fora do escopo); nenhuma faixa do mesmo lutador se sobrepõe; os totais por nível acima (50/178.176/696, 659/4.997.632/19.522, 934/7.222.016/28.211 para 26 lutadores; 55/195.072/762, 757/5.829.632/22.772, 1.076/8.453.120/33.020 para 30) são idênticos; o bloco do Guile tem 80 linhas com 38 ativas e 3.840 + 162.560 + 31.232 = 197.632; e a cobertura de V do KOF (6.441 páginas não referenciadas, cauda livre) é idêntica. Os papéis e a regra de compartilhamento não são rederivados pelo segundo script.

## Por lutador: 26 Personagens Exclusivos selecionáveis

As colunas após "Faixas próprias" estão em bytes. "Linhas do bloco (ativas)" conta as linhas do bloco próprio do lutador na tabela de som e quantas estão ativas, incluindo efeitos compartilhados. "Faixas próprias" é a quantidade de faixas V distintas contadas para o lutador. 2º nível de ataque é a terceira tabela de vozes de ataque. "Dor, lançamento, nocaute" é a soma dos três grupos de reação; "Provocação, arremesso, recuperação" os três grupos menores (um lutador com entrada nula na tabela tem 0 ali). "Vozes de golpes" são vozes disparadas por registros de golpes e imediatos (especiais, supers, outros golpes). Os totais são por lutador; o total desduplicado entre todos os lutadores está no Resultado.

| Id | Lutador | Linhas do bloco (ativas) | Faixas próprias | Vozes de ataque | 2º nível de ataque | Dor, lançamento, nocaute | Provocação, arremesso, recuperação | Vozes de golpes (especiais, supers) | Vozes sem gatilho estático | Efeitos próprios | Total de bytes | Páginas | Efeitos compartilhados excluídos (faixas, bytes) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | Kasumi | 96 (45) | 35 | 7,168 | 4,352 | 36,864 | 9,216 | 79,616 | 45,568 | 37,376 | 220,160 | 860 | 3, 18,688 |
| 7 | Mr. Karate | 80 (41) | 32 | 5,376 | 3,584 | 27,648 | 8,960 | 123,904 | 50,176 | 7,680 | 227,328 | 888 | 7, 59,904 |
| 8 | Choi | 80 (43) | 33 | 7,168 | 2,816 | 40,192 | 13,056 | 101,376 | 52,992 | 77,824 | 295,424 | 1,154 | 4, 41,216 |
| 9 | Earthquake | 80 (46) | 38 | 10,752 | 5,120 | 48,384 | 19,712 | 151,808 | 26,624 | 79,104 | 341,504 | 1,334 | 4, 29,440 |
| 10 | Genjuro | 112 (77) | 49 | 6,912 | 4,608 | 43,264 | 15,360 | 167,424 | 98,560 | 81,152 | 417,280 | 1,630 | 7, 88,320 |
| 11 | Shiki | 80 (43) | 32 | 5,120 | 2,560 | 34,304 | 11,776 | 102,912 | 55,296 | 21,248 | 233,216 | 911 | 8, 72,192 |
| 12 | Geese | 80 (52) | 42 | 11,264 | 7,168 | 75,264 | 14,848 | 136,448 | 104,192 | 56,832 | 406,016 | 1,586 | 5, 50,944 |
| 13 | Mars People | 96 (43) | 25 | 2,560 | 4,096 | 20,480 | 13,056 | 20,736 | 0 | 142,336 | 203,264 | 794 | 2, 28,672 |
| 14 | Goenitz | 80 (46) | 33 | 6,912 | 4,352 | 35,584 | 22,016 | 72,704 | 119,040 | 19,456 | 280,064 | 1,094 | 7, 55,040 |
| 16 | Ryu | 80 (38) | 25 | 1,792 | 3,328 | 18,688 | 12,288 | 67,840 | 49,408 | 0 | 153,344 | 599 | 7, 95,744 |
| 17 | Ken | 96 (51) | 32 | 8,704 | 3,840 | 26,112 | 12,800 | 82,176 | 53,504 | 0 | 187,136 | 731 | 9, 93,184 |
| 18 | Chun-Li | 80 (46) | 35 | 3,840 | 0 | 38,144 | 8,960 | 60,160 | 67,584 | 8,704 | 187,392 | 732 | 7, 77,056 |
| 19 | Guile | 80 (38) | 33 | 3,840 | 4,352 | 35,328 | 9,728 | 73,472 | 39,680 | 31,232 | 197,632 | 772 | 3, 23,040 |
| 20 | Dhalsim | 80 (45) | 29 | 5,376 | 4,096 | 45,568 | 32,000 | 54,784 | 57,088 | 20,224 | 219,136 | 856 | 5, 46,592 |
| 21 | M. Bison | 97 (55) | 38 | 6,912 | 2,816 | 51,712 | 17,920 | 83,968 | 121,088 | 12,032 | 296,448 | 1,158 | 6, 46,080 |
| 22 | Balrog | 79 (47) | 28 | 8,448 | 3,840 | 33,792 | 18,432 | 64,256 | 47,104 | 10,752 | 186,624 | 729 | 8, 68,352 |
| 23 | Sagat | 80 (37) | 25 | 7,424 | 4,352 | 36,608 | 7,424 | 65,024 | 59,136 | 0 | 179,968 | 703 | 6, 63,232 |
| 24 | Vega | 96 (50) | 40 | 10,752 | 3,328 | 63,488 | 16,128 | 93,952 | 122,880 | 22,272 | 332,800 | 1,300 | 7, 50,432 |
| 25 | Akuma | 80 (53) | 21 | 8,192 | 3,584 | 47,872 | 0 | 56,320 | 16,128 | 12,544 | 144,640 | 565 | 15, 136,704 |
| 26 | Hugo | 96 (60) | 47 | 8,448 | 6,144 | 53,248 | 15,616 | 129,792 | 134,656 | 41,216 | 389,120 | 1,520 | 4, 27,136 |
| 27 | Tessa | 80 (51) | 44 | 7,168 | 2,560 | 32,512 | 7,424 | 69,376 | 39,424 | 170,240 | 328,704 | 1,284 | 4, 45,824 |
| 28 | Zero | 96 (67) | 58 | 5,120 | 0 | 56,064 | 27,904 | 62,208 | 84,224 | 133,376 | 368,896 | 1,441 | 6, 96,512 |
| 29 | Demitri | 80 (44) | 35 | 5,632 | 2,816 | 51,712 | 15,360 | 88,320 | 77,824 | 65,280 | 306,944 | 1,199 | 7, 86,528 |
| 30 | Dan | 96 (73) | 61 | 6,144 | 4,608 | 46,592 | 6,912 | 210,432 | 183,296 | 33,024 | 491,008 | 1,918 | 6, 62,976 |
| 32 | Orochi Iori | 80 (47) | 38 | 7,936 | 4,608 | 44,800 | 19,968 | 92,416 | 139,520 | 81,664 | 390,912 | 1,527 | 4, 31,232 |
| 34 | Violent Ken | 96 (48) | 32 | 9,216 | 3,840 | 32,256 | 12,544 | 100,608 | 123,904 | 0 | 282,368 | 1,103 | 9, 95,744 |
| | **Soma dos lutadores** | | 940 | 178,176 | 96,768 | 1,076,480 | 369,408 | 2,412,032 | 1,968,896 | 1,165,568 | 7,267,328 | 28,388 | |
## Por lutador: os quatro outros personagens não compartilhados

Athena, Red Arremer, Serious Mr. Karate e Shin Akuma, mesmas colunas. Ficam fora dos 26 e dentro dos 30. Athena não tem efeito compartilhado (seus 328.448 bytes de efeitos próprios são os maiores de qualquer lutador) e seu total é o maior dos 30 (628.480 bytes, 2.455 páginas).

| Id | Lutador | Linhas do bloco (ativas) | Faixas próprias | Vozes de ataque | 2º nível de ataque | Dor, lançamento, nocaute | Provocação, arremesso, recuperação | Vozes de golpes (especiais, supers) | Vozes sem gatilho estático | Efeitos próprios | Total de bytes | Páginas | Efeitos compartilhados excluídos (faixas, bytes) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15 | Athena | 112 (77) | 74 | 6,656 | 4,352 | 48,896 | 13,568 | 77,824 | 148,736 | 328,448 | 628,480 | 2,455 | 0, 0 |
| 31 | Red Arremer | 80 (38) | 33 | 6,656 | 4,352 | 31,744 | 14,848 | 35,072 | 82,944 | 168,960 | 344,576 | 1,346 | 2, 25,088 |
| 33 | Serious Mr. Karate | 80 (47) | 32 | 6,144 | 2,560 | 30,720 | 9,216 | 89,344 | 60,672 | 9,984 | 208,640 | 815 | 8, 72,448 |
| 35 | Shin Akuma | 80 (46) | 23 | 8,192 | 3,584 | 47,872 | 7,168 | 38,144 | 19,456 | 51,968 | 176,384 | 689 | 11, 94,208 |
| | **Soma dos lutadores** | | 162 | 27,648 | 14,848 | 159,232 | 44,800 | 240,384 | 311,808 | 559,360 | 1,358,080 | 5,305 | |
## Totais por grupo e sensibilidade

Somas por lutador, 26 lutadores (as faixas são contadas por lutador, totalizando 940; as 6 faixas repetidas são removidas nas 934 do Resultado):

| Grupo | Faixas | Bytes |
|---|---|---|
| Vozes de ataque | 50 | 178.176 |
| 2º nível de ataque | 24 | 96.768 |
| Dor (leve, média, forte) | 95 | 354.560 |
| Dor de lançamento | 24 | 339.200 |
| Nocaute | 26 | 382.720 |
| Provocação | 27 | 279.040 |
| Arremesso | 12 | 48.384 |
| Recuperação de queda | 10 | 41.984 |
| Vozes de golpes (especiais, supers, outros golpes) | 312 | 2.412.032 |
| Efeitos de golpes (exclusivos do lutador) | 82 | 890.368 |
| Vozes sem gatilho estático | 236 | 1.968.896 |
| Efeitos sem gatilho estático | 42 | 275.200 |
| **Soma** | **940** | **7.267.328** |

Para os 30 lutadores os mesmos grupos somam 8.625.408 bytes e 1.102 faixas; desduplicados, 8.453.120 bytes (os pares Mr. Karate/Serious Mr. Karate e Akuma/Shin Akuma compartilham faixas).

- **Sensibilidade 1: efeitos compartilhados.** 56 linhas ativas de efeito dos 26 são classificadas como compartilhadas (530.432 bytes; 54 faixas, 518.144 bytes, não são contadas previamente como voz de outro). 42 das 56 faixas (360.704 bytes) também são usadas por linhas do sistema, por Personagens Compartilhados ou por lutadores fora dos 26. 8 faixas (110.336 bytes) são usadas por exatamente dois dos 26 e 6 faixas (59.392 bytes) por três a cinco. Se todos os 26 forem importados e os efeitos compartilhados tiverem de entrar uma vez, o total é 7.740.160 bytes (30.235 páginas), +7,2%. As 13 faixas compartilhadas apenas entre os 26 e não contadas em outro lugar somam 165.120 bytes disso. Para os 30: 8.983.296 bytes, 35.091 páginas. INFERIDO, pois não foi checado se o KOF já possui amostra equivalente para cada efeito compartilhado (regra 2 do ticket 27).
- **Sensibilidade 2: linhas sem gatilho estático.** As 934 faixas incluem 278 faixas (2.224.512 bytes em somas por lutador nos 26: vozes 1.968.896, efeitos 275.200) que nenhum gatilho estático alcança. Sem elas o total é 4.997.632 bytes (19.522 páginas, 659 faixas). A pesquisa 30 deixou as oito linhas do Guile (39.680 bytes) em aberto; o mesmo vale aqui, podendo ser vozes de vitória ou introdução que apenas uma execução no MAME (ticket 33) pode decidir.
- **Sensibilidade 3: os quatro ocultos.** Incluir os quatro lutadores não selecionáveis no arcade adiciona 1.231.104 bytes (4.809 páginas) ao total desduplicado: 8.453.120 contra 7.222.016.
- **Distribuição.** Por lutador, o total completo varia entre 144.640 e 491.008 bytes; os três maiores são Dan (491.008), Genjuro (417.280) e Geese (406.016); os três menores são Akuma (144.640), Ryu (153.344) e Sagat (179.968). A maior amostra isolada tem 39.680 bytes (155 páginas), portanto qualquer amostra cabe dentro de um trecho reaproveitado de 155 páginas ou mais.

## Rotas para um espaço de som maior

### Quais são os limites

- **Espaço de endereçamento do chip (ESTÁTICO VERIFICADO).** O início e fim de ADPCM-A no YM2610 são registradores de 8 bits em pares, sendo o número da página o endereço dividido por 256 (NeoGeo Dev Wiki, ADPCM; `ymfm_adpcm.h:106-107` monta um valor de 16 bits, `ymfm_adpcm.cpp:128` desloca em 8). Isso dá 65.536 páginas alcançáveis, 16 MiB, e o V do KOF já cobre exatamente isso: V1 e V2 de 8 MiB cada (`game.c:40`). Uma amostra tem de 256 bytes a 1 MiB e não pode cruzar fronteira de 1 MiB (NeoGeo Dev Wiki, ADPCM); a checagem de fim do ymfm compara apenas os 20 bits baixos (`ymfm_adpcm.cpp:172-173`). ADPCM-B usa os mesmos registradores de 16 bits e um contador de 24 bits (`ymfm_adpcm.cpp:506`). A pesquisa 25 testou um início em `0x1000000` via registradores e ele deu volta para 0.
- **Carregador nativo de V (ESTÁTICO VERIFICADO).** Lê os arquivos nomeados na lista `.vrom` do descritor, até oito (`neogeo.c:253-259`, `NG_MAX_PARTS`), e os entrega ao adaptador YM2610 (`neogeo.c:270`), que os concatena após um endereço de 32 bits e retorna 0 além do último byte (`ym2610.cpp:22-29`). Assim, o armazenamento em memória pode ser maior que 16 MiB; o chip é que não consegue iniciar reprodução na parte extra.
- **V do KOF (ESTÁTICO VERIFICADO).** 1.689 linhas ADPCM-A com pontos finais (1.646 faixas distintas) e 28 linhas ADPCM-B cobrem 55.063 e 4.032 páginas, nenhuma em ambos; **6.441 páginas (1.648.896 bytes) não são cobertas por nenhum descritor**, em 65 trechos contínuos, entre eles o trecho final de `0xFFC000` a `0x1000000` (16.384 bytes). Tamanhos de trecho: mediana de 62 páginas, 26 trechos de 100 páginas ou mais, os cinco mais longos com 392, 313, 275, 266 e 240 páginas. Das 6.441 páginas, 206 (52.736 bytes) têm um único byte repetido e 6.235 (1.596.160 bytes) não. Duas análises independentes concordam.
- **M1 do KOF (ESTÁTICO VERIFICADO).** O código do driver Z80 em `[0, 0x2E00)` é idêntico no KOF e no SVC. Registros ADPCM-A ficam nos grupos 1 a 7 (seis bytes cada, diretório em `0x2E0E`). Linhas livres (espaço de tabela sem bit de máscara e sem registro): 16, 42, 12, 9, 7, 7, 18 = **111** nos grupos 1 a 7 (bases do KOF `0x4410`, `0x49B0`, `0x4E6C`, `0x540C`, `0x59AC`, `0x5F4C`, `0x64EC`); cada grupo é limitado a 256 índices, restando 256 índices livres no total (32, 96, 28, 25, 23, 23, 29). Ligar um bit de máscara e escrever um registro é alteração de dados; mover uma tabela para obter mais linhas não é (ver abaixo). Bytes 0 e 5 de um registro assumem 21 e 17 valores distintos nos 1.536 registros do KOF (24 e 17 no SVC), logo contêm dados e não podem ser considerados vagos. Bytes livres: cinco trechos de zeros de 64 bytes ou mais na janela fixa além de `0x2E00` (85 em `0x2E3C`, 426 em `0x2ED2`, 64 em `0x30DC`, 90 em `0x333C`, 64 em `0x7765`; 729 bytes no total), e um trecho de 6.250 bytes idênticos nas posições de arquivo `[0x1E796, 0x20000)` da M1 de 512 KiB, repetido em cada região de 128 KiB. O adaptador nativo mascara os deslocamentos de banco para 256 KiB (`audio.c:149-157`), de modo que as duas primeiras regiões são acessíveis.
- **Tabela de pedidos do 68000 no KOF (ESTÁTICO VERIFICADO, pesquisa 25).** 3.535 posições de palavras de `0x016CC2` até a rotina seguinte em `0x018860`, 2.442 não nulas (1.093 zeradas). O índice tem 12 bits (4.096 valores). O acesso usa modo relativo ao PC indexado com deslocamento de 8 bits, logo mover a tabela exige remendar essa instrução e regenerar o código recompilado.

### Rotas

| # | Rota | Espaço que oferece | O que altera | O que custa | Estado |
|---|---|---|---|---|---|
| A | **Apenas a cauda livre** | 16.384 bytes (64 páginas), 12.544 após os 3.840 do Guile | Nada de novo | Vozes de ataque de no máximo quatro lutadores (os quatro menores somam 12.032 bytes). Tudo o mais fica de fora. | ESTÁTICO VERIFICADO para tamanhos e para o trecho não ter referências; contiguidade dos 12.544 é INFERIDA (ticket 30) |
| B | **Reaproveitar páginas V não referenciadas** | 6.441 páginas = 1.648.896 bytes incluindo a cauda (65 trechos; cada amostra deve caber num trecho e não cruzar 1 MiB) | Dados: amostras copiadas do V do SVC para os trechos em posições alinhadas a páginas, um descritor cada nas 111 linhas livres, uma posição de pedido no 68000 cada, com ligações como na primeira importação. Ferramenta: script de alocação e gravador de V no gerador. | Todas as 50 faixas de voz de ataque (696 páginas, 10,8% do espaço) e 2º nível (1.074 páginas, 16,7%) cabem; 111 linhas cobrem 50 vozes de ataque mais 61 outras. Conjunto com gatilho estático: 6.408 de 19.522 páginas alocadas (32,8%), 11 lutadores inteiros pelos menores primeiro (5.980 páginas). Tudo: 6.430 de 28.211 páginas (22,8%), 8 lutadores inteiros (5.625 páginas). Risco: páginas não uniformes podem ser lidas por caminhos não rastreados (driver da BIOS, Z80 sem tabelas). 6.235 páginas não uniformes são uma contagem, não prova de estarem mortas. | Tamanhos ESTÁTICOS VERIFICADOS; "mortas" INFERIDO |
| C | **Crescer V anexando arquivos** (precedente dos gráficos) | 0 páginas alcançáveis. O armazenamento cresce; os registradores não conseguem endereçar | Mais um arquivo em `.vrom` (`game.c:40`), até `NG_MAX_PARTS` 8. | Útil apenas junto com D ou E. Sozinha não dá nada (teste de volta da pesquisa 25). | ESTÁTICO VERIFICADO |
| D | **Banco V por canal** (apenas nativo) | Qualquer tamanho até o suporte do carregador (mais um arquivo de 8 MiB comporta todos os 7,2 MB; 64 MiB em 8 arquivos) | ymfm embutido: aplicar OR de um número de banco acima do bit 24 no contador de 32 bits no key-on (`ymfm_adpcm.cpp:128`), ignorado pela comparação de 20 bits de fim. Adaptador: latch em porta livre do Z80 (`audio.c:198-211` deixa portas `0x01-0x03`, `0x09-0x0B`, `0x0D-0x0F` livres) e banco por amostra. Driver Z80: escrever o latch antes do key-on. | Bytes 0 e 5 dos registros estão em uso, logo o banco exige novo formato de registro ou grupo, demandando código Z80 nos 729 bytes livres da janela fixa ou em banco. Ainda limitado pelos descritores (111 linhas livres, 256 índices livres) e posições do 68000. | Lado do chip ESTÁTICO VERIFICADO; lado do Z80 INFERIDO |
| E | **Troca de janela** (apenas nativo) | Uma janela de páginas reaproveitadas reutilizada por luta: os dois maiores lutadores simultâneos pedem 2.406 páginas (gatilho estático) ou 3.548 páginas (tudo); ambos cabem nas 6.441 páginas reaproveitadas | No início da luta o adaptador copia as amostras dos lutadores escolhidos para a janela e reescreve seus descritores (o programa nativo mantém a M1 em memória) e o mapeamento do 68000 fica fixo por vaga. Sem alteração no chip. | Descritores: os dois lutadores mais pesados em descritores precisam de 72 (gatilho estático) ou 119 (tudo: Dan 61, Zero 58) linhas; as 111 linhas livres cobrem o primeiro, mas faltam 8 para o segundo. Exige gancho de troca, armazenamento de cada conjunto e tempo de cópia na carga. | Tamanhos ESTÁTICOS VERIFICADOS; projeto INFERIDO |
| F | **Caminho de áudio nativo separado** | Sem limite de chip. Os 26 lutadores somam 7.222.016 bytes de ADPCM-A (6,89 MiB), ou cerca de 27,5 MiB decodificados para PCM de 16 bits | Adaptador: intercepta o comando de som e mixa a amostra fora do YM2610; decodificador ADPCM-A ou amostras pré-decodificadas; regras de temporização, pan, volume e interrupção a 60 Hz. Nada em V, M1 ou Z80. | Maior esforço de build e nova superfície de comportamento (mixagem com áudio do KOF), mas remove completamente limites de descritores, páginas de V e Z80. | INFERIDO |

**Leitura da tabela.** B é a única rota que depende apenas de dados e tem espaço real; é suficiente para as vozes de ataque de todos os lutadores e para cerca de um terço das vozes com gatilho estático, mas nunca para tudo. Para comportar tudo (28.211 páginas, 934 descritores, 1.080 posições de pedido), uma rota precisa suspender três limites ao mesmo tempo: páginas de V (D, E ou F), descritores na M1 (mudança no Z80, troca de descritores como em E, ou F) e posições no 68000 (1.093 posições zeradas, ou mover a tabela até 4.096 posições, com 1.654 livres). Dessas, apenas F elimina os três limites; E elimina o limite de V e, para o conjunto com gatilho estático, o de descritores.

**Custo de descritores acima de 111.** Uma tabela de grupo não pode crescer no local (a próxima tabela vem logo a seguir). Uma nova tabela nos 729 bytes livres da janela fixa comporta cerca de 121 registros (729/6). O trecho de 6.250 bytes comporta 1.041 registros (os 934 necessários tomam 5.604 bytes), mas o driver lê descritores por ponteiros de 16 bits no diretório, e uma tabela acima de `0x8000` exige troca de banco ao redor de cada leitura. INFERIDO: o leitor Z80 não foi desmontado neste ticket.

## Em aberto e o que só uma execução no MAME ou um build podem confirmar

- **Papéis e rótulos (ticket 33).** Os rótulos de voz/efeito/sem gatilho são estáticos; a natureza das 278 faixas sem gatilho e dos 82 efeitos de golpe não foi ouvida. Os totais de grupo são estáveis; a exclusão de efeitos compartilhados acompanha os rótulos (Sensibilidade 1).
- **Se as páginas "mortas" do KOF estão realmente mortas.** 6.235 páginas não uniformes e sem referências; o driver de som da BIOS, usos de ADPCM-B além das 28 linhas e qualquer caminho no Z80 fora das tabelas não foram rastreados.
- **O leitor de descritores do Z80 e o caminho de key-on.** O custo de D e da relocação de tabelas exige a desmontagem do driver; este ticket mediu apenas os bytes livres.
- **Se as posições zeradas na tabela do 68000 do KOF estão livres** (1.093 delas), e como a ligação de pedidos da primeira importação (ticket 27) será aplicada a 26 lutadores de uma vez.
- **As versões do SVC de Personagens Compartilhados** (Kyo, Iori, Ryo, Terry, Mai, Kim) ficam fora desta contagem; o mapa as coloca como questão futura.
- **Duração real de reprodução e a ordem página a página dos 26 conjuntos** (os tamanhos são nominais).
- **A página da NeoGeo Dev Wiki sobre portas de E/S do Z80 não pôde ser obtida**; as portas de saída livres foram lidas apenas do `z_out` do kit, e uma porta livre no kit pode ser utilizada no hardware real.

## Fontes

Endereços lidos (dumps decifrados do MAME, não versionados; apenas endereços, tamanhos e contagens constam aqui):

- CPU principal do SVC (`svc-mame/maincpu.bin`): tabela de som `0x0A283C` (linhas 0 a `0xDEF`); bases dos blocos dos lutadores `0x0AF3E8`; lista de IDs de lutadores `0x0B1073`; tabelas de papéis `0x026D72`, `0x02EAC6`, `0x02EB0E`, `0x02EB56`, `0x02EB9E`, `0x0AF186`, `0x0AF1CE`, `0x0AF310`, `0x0AF358`, `0x0AF3A0`, `0x0AF3E8`, `0x0AF430`, `0x0AF478`, `0x0B0416`; chamada de registro de golpes `0x025A2E`; rotinas auxiliares de som `0x008476`, `0x00844C`, `0x0084AA`, `0x00848C`, `0x01C81C`, `0x01C838`; bloco do Guile de `0x0A3BBC` a `0x0A3C5A`.
- Z80 do SVC (`svc-assets-mame/audiocpu.bin`, deslocamento de arquivo `0x10000` é endereço Z80 0): diretório `0x2E0E`, `0x2E20`, máscaras `0x2E22`, bases de grupos `0x3FE4`, `0x442E`, `0x49CE`, `0x4F6E`, `0x550E`, `0x5AAE`, `0x604E`, `0x64B6`. V do SVC (`svc-assets-mame/adpcma.bin`, 16.777.216 bytes).
- Z80 do KOF (`kof2003-mame/audiocpu.bin`): diretório `0x2E0E`, bases `0x3FE4`, `0x4410`, `0x49B0`, `0x4E6C`, `0x540C`, `0x59AC`, `0x5F4C`, `0x64EC`, grupo 8 `0x6AAC`, tabela ADPCM-B de `0x75FA` a `0x7766` (linhas de 13 bytes). V do KOF (`kof2003-mame/adpcma.bin`, 16.777.216 bytes). 68000 do KOF: tabela de `0x016CC2` a `0x018860`.
- Repositório: `private/work/samsho-runtime-source/neogeorecomp/src/neogeo.c:253-270`, `src/ym2610.cpp:22-29`, `src/audio.c:128-160,172-211`, `ext/ymfm/src/ymfm_adpcm.cpp:128,172-179,506`, `ext/ymfm/src/ymfm_adpcm.h:106-107`; `private/work/kof2003-port/src/game.c:40`; `tools/kof2003/growth/README.md:65`; `docs/specs/graphics-set-growth/spec.md:42-46`; pesquisa 03 (elenco), 25 (reprodução de som do KOF, fatos de V e M1), 26 e 30 (sons do Guile no SVC e classificação), tickets 27, 31 e 32.
- NeoGeo Dev Wiki, ADPCM: https://wiki.neogeodev.org/index.php?title=ADPCM (pares de registradores, passos de 256 bytes, amostras de 256 bytes a 1 MiB, sem cruzamento de páginas de 1 MiB, ADPCM-B até 16 MiB).

Ferramentas auxiliares (ignoradas pelo git, sob `private/research-wt/32/`): pipeline de classificação construído sobre `lib.py` da pesquisa 30, script de empacotamento em V e `crosscheck.py` (recomputação independente).
