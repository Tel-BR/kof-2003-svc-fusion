# Ticket 04 Research — Neutral Template, KOF 2003 Engine Boundary, and Work RAM / PVC RAM Map

_Pesquisa do Ticket 04 — Molde Neutro, Fronteira da Engine do KOF 2003 e Mapa de Work RAM / PVC RAM. A versão completa em português do Brasil (`## Resumo e Especificação (PT-BR)`) encontra-se na segunda metade deste documento._

---

> **Corrections (2026-11-22, ticket 05 diagnosis).** Measured in the native player while diagnosing the Hugo prototype; they supersede the statements below where they disagree. See [ticket 05](../tickets/05-prototype-simpler-fighter-in-rehearsal.md#diagnosis-and-fixes-2026-11-22).
> 1. **Command directories `$79872`/`$798F2` are word tables, not long tables.** The lookup `$0294B6` adds a signed word at `table + 2 × ID` to the table address, then a signed word at `block + 2 × index` (stance `+$DD & 7`, or the command number `+$0A` for `$798F2`). A list must lie within about 64 KB of `$79872`, and no free space lies there, so `$0551C4` cannot be reached. Writing longs at `table + 4 × $30` (as §2.2 specified) overwrote `$798F2`'s entries for IDs `$20`/`$21` and the condition long of the template's fifth command record. The Neutral Template now leaves both directories untouched; the per-frame command check `$029436` is replaced natively for the imported ID (its original runs for every other fighter).
> 2. **The template's command list targets its own states.** Ash's stance-0 list (20 records) targets `$000`, `$001`, `$004`, `$061` and his own `$078`–`$087`; once `$070`–`$0BF` are hook slots, inherited records send buttons into the wrong hooks or into empty `RTS` slots (the fighter freezes). Only the records whose target is below `$070` are kept for the imported fighter.
> 3. **State handlers are coroutines.** The state table is read only when a state is committed (`$026A3C` loads `(A4)`); the handler then points `(A4)` at its per-frame continuation (e.g. `$02580A` → `$025836`). A hook placed on a universal state's table entry (the idle/walk/crouch command hooks of §2.2) runs once, not every frame.
> 4. **Calling protocol of Native C Dispatch Hooks.** Recompiled routines pick their entry from `CPU.pc` and return to the dispatcher at their first `JSR`/`RTS`/`JMP`. A hook must run 68000 subroutines through a nested dispatcher (`exec_call_68k`, added to the candidate runtime by `build_candidate.patch_exec_c`) and leave like an `RTS` (`CPU.pc = pop`); calling a routine's C function directly ends in `fatal: recompiled routine entered at $0553xx`.
> 5. **Input descriptors and history.** At `$107D7A` (P1) / `$107D82` (P2): `+1` = held now, `+5` = buttons pressed (latched a few frames while `+7` counts down); `+4` is a countdown, not input. The history at `$107D8A` / `$107DCC` is a word cursor plus a 64-byte ring of 2-byte segments `{frames, input}`, one per input change; the segment at the cursor is the last completed one.
> 6. **Step-script sanitization must decode the real step format.** Steps are variable-length (research 20: layers, boxes, sound, operands); the command byte is not at `+5`. The fighter's directory length must come from the template's directory (its first word is the action count), because the imported fighter's first word points at a converted script. The 6-byte walker of §2.2 altered about 3,000 bytes of the imported fighter's scripts and pushed reaction frames out of range (invisible fighter when hit).


## Executive Summary

Under [ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md), every Imported Character and From-Scratch Fighter uses a **Hybrid Architecture**:
1. **Native KOF 2003 ROM Tables** hold static assets and declarative frame data (C-ROM sprite tiles, S1/M1/V-ROM banks, palettes, `$380000` step-script animation streams, `$200000` banked frame/collision blocks, and `$706A2` hit/attack property tables).
2. **Native C Dispatch Hooks (`src/`)** inside the static-recompiled player own character-specific gameplay logic (special move state machines, charge/command helpers, projectile/child-entity update loops, and custom mechanics), invoked at zero-cost 68000 PC boundaries via `src/exec.c` (`s_tab_fixed`).

In the first Guile Rehearsal ([Spec 01 Issue 05](../../../specs/first-svc-character-import/issues/05-validate-imported-moveset.md)), Guile (`ID $30`) was built by cloning Ash Crimson's (`ID $00`) state-handler table (`$704A2`), routine tables (`$02B336`/`$02B45A`), step scripts, and move scripts (`$7DC28`). That coupling leaked Ash-specific engine behavior into Guile: green flame burns on hit and during supers, Sans-Culotte black-tint blinking and charge-requirement removal after state `$86`, Sonic Boom traveling along the floor (`Y = 0`), and hardcoded fixed-ROM `ID == $00` checks.

This document establishes the primary-source facts from the decrypted KOF 2003 P-ROM (`271-pd.bin`), the fixed-bank code (`$000000`–`$0FFFFF`), the runtime dispatcher (`src/exec.c`, `include/neogeorecomp/bus.h`), and the existing slot-import tools (`tools/kof2003/import_slot/`) across the three goals of [Wayfinder Ticket 04](../tickets/04-neutral-template-and-engine-boundary.md):

1. **Goal 1 — KOF 2003 Generic 68000 Engine Routines & Shared Helper Subroutines:** Complete verification of the `$704A2` state-handler directory across all 37 original fighters (`$00`–`$24`), the 587 universal engine states (`$000`–`$06F` and `$0C0`–`$2C4`), and the register contracts for every shared 68000 helper subroutine that a Native C Dispatch Hook can invoke or tail-call.
2. **Goal 2 — Sanitized Neutral Template & Native C Dispatch Hook Binding (`src/`):** Exact root-cause trace of every Ash Crimson (`$00`) template quirk, complete ROM layout for a character-agnostic **Neutral Template** in free fixed ROM (`$054600`–`$0553FF`), step-script / hit-table sanitization rules, and synthetic 68000 hook address binding in `src/exec.c`.
3. **Goal 3 — Complete KOF 2003 Work RAM (`$100000`–`$10FFFF`) and NEO-PVC RAM (`$2FE000`–`$2FFFFF`) Map for Tracked C Headers in `src/`:** Verified field-by-field offsets for the `$300`-byte Fighter / Child Object struct, global Work RAM match/input/camera/object-pool structures, NEO-PVC team and per-member vitals blocks, and the proposed tracked C header layout (`src/kof2003_ram.h`, `src/kof2003_hooks.h`, `src/kof2003_hooks.c`).

---

## Goal 1 — KOF 2003 Generic 68000 Engine Routines & Shared Helper Subroutines

### 1.1 Structure of the `$704A2` State-Handler Directory and Per-Fighter Blocks

At fixed-ROM address **`$0704A2`**, KOF 2003 stores a 64-entry table of 32-bit big-endian function-table pointers indexed by `fighter_id * 4` (`$00`–`$3F`):
- **Original roster (`$00`–`$24`, 37 fighters):** Point to contiguous state-handler tables in fixed ROM between `$087B50` (Ash `$00`) and `$0A1176` (Maki `$24`).
- **Unused slots (`$25`–`$3F`, 27 slots):** In the unpatched ROM, all 27 entries point to `$0A1176` (Maki `$24`'s table).

Immediately preceding each fighter's `$704A2[ID]` main state-handler table in fixed ROM are two companion child-object state-handler tables for that same fighter:
1. **`$079672[ID]` (`"BULLET S"` Projectile State-Handler Table):** 64-entry pointer table at `$079672`. For fighter `ID`, `$029F6A` computes the number of valid projectile states as `($079772[ID] - $079672[ID]) / 4` (e.g., Ash `$00` has 8 bullet states `$00`–`$07` at `$087B1C`–`$087B3B`; Adelheid `$22` has 12 bullet states `$00`–`$0B` at `$09FA76`–`$09FAA5`).
2. **`$079772[ID]` (`"EFFECT S"` Visual-Effect State-Handler Table):** 64-entry pointer table at `$079772`. For fighter `ID`, `$02A488` computes the number of valid effect states as `($0704A2[ID] - $079772[ID]) / 4` (e.g., Ash `$00` has 5 effect states `$00`–`$04` at `$087B3C`–`$087B4F`; Adelheid `$22` has 2 effect states `$00`–`$01` at `$09FAA6`–`$09FAAD`).

Within `$0704A2[ID]`, every fighter's main state-handler table is partitioned into four contiguous regions:

| State Range | Byte Offset in `$704A2[ID]` | Entry Count | Ownership & Purpose |
| :--- | :--- | :--- | :--- |
| **`$000`–`$06F`** | `+$000`–`+$1BC` | 112 entries (448 B) | **Universal Ground/Air Movement, Guard, Multi-Shift Tag, and Normal Attacks.** Shared across the roster (see §1.2). |
| **`$070`–`$0BF`** | `+$1C0`–`+$2FC` | 80 entries (320 B) | **Character-Specific Attacks Block A.** Command normals, throws, special moves, Super Special Moves, and Leader Super Special Moves. |
| **`$0C0`–`$2C4`** | `+$300`–`+$B10` | 517 entries (2,068 B) | **Universal Engine Lifecycle, Entry/Standby, Hitstun, Blockstun, Knockdown, Throw-Reaction, and KO/Win States.** 100% identical across all 37 original fighters (`$00`–`$24`). |
| **`$2C5+`** | `+$B14+` | 0 to 53 entries | **Character-Specific Attacks Block B (Tail States).** Extra follow-up states, custom throw branches, or multi-part super sub-states beyond the 709-state baseline (e.g., Ash `$00` has 13 tail states `$2C5`–`$2D1` = 722 total; Adelheid `$22` has 12 tail states `$2C5`–`$2D0` = 721 total = `2,884` bytes). |

#### Fighter Object Creation and Offset `+$300` (Entry `$0C0` = `$0409CC`)
When a match starts or a team is initialized (`$023BEA`):
- **Active Team Leader (`$023C08`):** The engine loads `A0 = $704A2[ID]`, reads the handler pointer at **`(+$300, A0)`** — which is **state entry `$0C0` (`$0409CC`)** — passes `A0` to the master object allocator `$00FEDE` to create the `"FIGHTER "` object (`$101080` for P1, `$101980` for P2), and writes initial state `(+$20, A1) = $00C0` and `(+$140, A1) = $00C0`. State `$0C0` (`$0409CC`) manages round-intro poses and transitions the leader into state `$00` (Idle) when round control begins.
- **Standby Team Partners 2 and 3 (`$023D38` and `$023E4E`):** The engine reads **`(+$304, A0)`** — which is **state entry `$0C1` (`$040C50`)** — allocates their `"FIGHTER "` objects (`$101380`/`$101680` for P1, `$101C80`/`$101F80` for P2), and sets their state to `$00C1` (off-screen standby waiting for Multi-Shift tag-in `$38`/`$60` or KO replacement `$3F`).
- **State Bounds Guard (`$026CB8`):** Standard state dispatcher `$026A3C` checks `D0.w <= $02C4` via `$026CB8`. Every valid fighter table in `$704A2` must therefore contain at least the **709 baseline entries (`$000`–`$2C4`, `2,836` bytes)**, plus any character-specific tail entries `$2C5+` (standardized to **721 entries = `2,884` bytes** in our slot builder).

---

### 1.2 Canonical Universal State Handlers (`$000`–`$06F` and `$0C0`–`$2C4`)

Direct comparison of all 37 original fighters (`$00`–`$24`) in `271-pd.bin` confirms:
- **In `$000`–`$06F` (112 states):** **110 of the 112 entries are 100% identical across all 37 fighters** (including Ash `$00`, Kyo `$1E`, and Adelheid `$22`). Only **two** entries differ in any fighter across the entire roster:
  - **State `$025` (`+$094`):** Uses the canonical idle fallback **`$02580A`** in 33 of 37 fighters (including Ash `$00`, Kyo `$1E`, and Adelheid `$22`), and uses **`$026350`** (wall/triangle jump, action `$5B` -> state `$0C`) in 4 agile fighters (`$01` Duo Lon, `$13` Tizoc/Griffon, `$18` Gato, `$1A` Mai).
  - **State `$026` (`+$098`):** Uses the canonical idle fallback **`$02580A`** in 36 of 37 fighters, and uses **`$02F10C`** in 1 fighter (`$0B` Billy).
- **In `$0C0`–`$2C4` (517 states):** **All 517 entries are 100% identical across all 37 fighters (`0` differences).**

The complete canonical universal handler map for `$000`–`$06F` (and key anchor states in `$0C0`–`$2C4`) is:

| State ID(s) | Byte Offset | Canonical 68k Handler | Universal Action ID(s) (`+$22`) | Engine Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **`$000`** | `+$000` | `$02580A` | `$000` (stand idle), `$036` (stand turn) | Standing idle loop; calls `$0274C0` to auto-turn (`action $036`) when opponent crosses over. |
| **`$001`** | `+$004` | `$02589C` | `$001` | Walk forward (sets velocity from fighter physics table via `$0258B6`). |
| **`$002`** | `+$008` | `$0258AA` | `$002` | Walk backward (sets bit 0 of `+$DE` and velocity from physics table). |
| **`$003`** | `+$00C` | `$025958` | `$37E` | Taunt; drains opponent team power gauge by `$0E00` via `$028442`. |
| **`$004`** | `+$010` | `$0259F2` | `$033` | Stand-to-crouch transition -> state `$005` on step-script completion (`$0106D8`). |
| **`$005`** | `+$014` | `$025A60` | `$035` (crouch idle), `$037` (crouch turn) | Crouching idle loop; auto-turns via `$037`, transitions to `$006` when down is released. |
| **`$006`** | `+$018` | `$025B02` | `$034` | Crouch-to-stand transition -> state `$000`. |
| **`$007`** | `+$01C` | `$02580A` | `$000` | Unused slot (points to canonical standing idle `$02580A`). |
| **`$008`–`$00A`** | `+$020`–`+$028` | `$025DAE` | `$003` | Normal jump pre-jump squat (neutral / forward / backward) -> air states `$00B`/`$00C`/`$00D`. |
| **`$00B`–`$00D`** | `+$02C`–`+$034` | `$025E2C` | `$004`/`$005`, `$008`/`$009`, `$00C`/`$00D` | Normal jump airborne arc (neutral / forward / backward) -> landing states `$017`/`$018`/`$019`. |
| **`$00E`–`$010`** | `+$038`–`+$040` | `$025F6A` | `$028`/`$029`, `$02C`/`$02D`, `$030`/`$031` | Short hop airborne arc (neutral / forward / backward) -> landing states `$01A`/`$01B`/`$01C`. |
| **`$011`–`$013`** | `+$044`–`+$04C` | `$0260A8` | `$01C`/`$01D`, `$020`/`$021`, `$024`/`$025` | Hyper hop airborne arc (spawns afterimage trail `$0286FE`) -> landing states `$01D`/`$01E`/`$01F`. |
| **`$014`–`$016`** | `+$050`–`+$058` | `$0261FC` | `$010`/`$011`, `$014`/`$015`, `$018`/`$019` | Long/super jump airborne arc (spawns afterimage trail `$0286FE`) -> landing states `$020`/`$021`/`$022`. |
| **`$017`–`$019`** | `+$05C`–`+$064` | `$025EE4` | `$006`, `$00A`, `$00E` | Normal jump landing recovery -> state `$000`. |
| **`$01A`–`$01C`** | `+$068`–`+$070` | `$026022` | `$02A`, `$02E`, `$032` | Short hop landing recovery -> state `$000`. |
| **`$01D`–`$01F`** | `+$074`–`+$07C` | `$026176` | `$01E`, `$022`, `$026` | Hyper hop landing recovery -> state `$000`. |
| **`$020`–`$022`** | `+$080`–`+$088` | `$0262CA` | `$012`, `$016`, `$01A` | Long/super jump landing recovery -> state `$000`. |
| **`$023`** | `+$08C` | `$0263A0` | `$044` (start), `$045` (loop), `$046` (brake) | Forward run dash -> state `$000` on brake completion. |
| **`$024`** | `+$090` | `$02647C` | `$047` (start), `$048` (air), `$049` (land) | Backstep hop -> state `$000`. |
| **`$025`** | `+$094` | `$02580A` | `$000` (or `$05B` if `$026350`) | Canonical idle fallback (`$026350` triangle wall-jump only on IDs `$01`, `$13`, `$18`, `$1A`). |
| **`$026`–`$028`** | `+$098`–`+$0A0` | `$02580A` | `$000` | Canonical idle fallback (`$26` is `$02F10C` only on ID `$0B`). |
| **`$029`–`$02B`** | `+$0A4`–`+$0AC` | `$026644`, `$026732`, `$026956` | `$038`–`$03D` | Standing guard start (`$29`), active/blockstun (`$2A`), and guard release (`$2B` -> state `$000`). |
| **`$02C`–`$02E`** | `+$0B0`–`+$0B8` | `$026644`, `$026732`, `$026956` | `$03E`–`$043` | Crouching guard start (`$2C`), active/blockstun (`$2D`), and guard release (`$2E` -> state `$005`). |
| **`$02F`** | `+$0BC` | `$02580A` | `$000` | Unused slot (points to `$02580A`). |
| **`$030`–`$035`** | `+$0C0`–`+$0D4` | `$026538` | `$04A`–`$04C` (fwd), `$04D`–`$04F` (back), `$050`–`$055` (GC) | Emergency evasive roll forward/backward (`$30`/`$31`, afterimage `D0=0`) and Guard Cancel rolls (`$32`–`$35`, afterimage `D0=8`). |
| **`$036`–`$037`** | `+$0D8`–`+$0DC` | `$02580A` | `$000` | Unused slots (point to `$02580A`). |
| **`$038`** | `+$0E0` | `$0252A6` | `$063`, `$064` | Multi-Shift normal tag-in entry (incoming partner jumps in). |
| **`$039`** | `+$0E4` | `$02543E` | `$060`, `$061`, `$062` | Multi-Shift normal tag-out exit (outgoing leader leaps off-screen -> state `$0C1`). |
| **`$03A`–`$03E`** | `+$0E8`–`+$0F8` | `$02580A` | `$000` | Unused slots (point to `$02580A`). |
| **`$03F`** | `+$0FC` | `$0252D6` | `$384`, `$385` | Next-teammate entry after active fighter is KO'd. |
| **`$040`–`$04B`** | `+$100`–`+$12C` | `$025B54` | `$070`, `$071`, `$078`, `$079`, `$07A`, `$081`, `$082`, `$083`, `$08A`, `$08B`, `$08C`, `$093` | **Universal Standing Normal Attacks** (indexed via word table at `$025BBC` by `state - $40`): Far A (`$40`->`$70`), Close A (`$41`->`$71`), Far B (`$42`->`$78`), Close B (`$43`->`$79`), `$44`->`$7A`, Far C (`$45`->`$81`), Close C (`$46`->`$82`), **`$47`->`$83` (Standing CD / Heavy Variant)**, Far D (`$48`->`$8A`), Close D (`$49`->`$8B`), `$4A`->`$8C`, `$4B`->`$93`. |
| **`$04C`–`$05B`** | `+$130`–`+$16C` | `$025BDC` | `$072`–`$092` (crouch/normal jump), `$150`–`$17F` (hop/hyper/super jump) | **Universal Crouching & Jumping Normal Attacks** (indexed via `$025CBE`/`$025D36` by `state - $4C` and jump arc bits in `+$D7`): Crouch A/B/C/D (`$4C`–`$4F` -> `$72`, `$7B`, `$84`, `$8D`) and Jump A/B/C/D variants (`$50`–`$5B`). |
| **`$05C`–`$05F`** | `+$170`–`+$17C` | `$02580A` | `$000` | Unused slots (point to `$02580A`). |
| **`$060`** | `+$180` | `$0252BE` | `$068`, `$069` | Multi-Shift Change Attack (Shift Attack) incoming entry. |
| **`$061`** | `+$184` | `$02544E` | `$065`, `$066`, `$067` | Multi-Shift Quick Shift / Guard Cancel tag-out exit. |
| **`$062`** | `+$188` | `$0269F4` | `$05E` | **Guard Cancel CD Blowback Attack** (`action $05E` -> state `$000`). *(Note: Standing/Guard-Cancel CD confusion in Ash's command list is explained in Goal 2 §2.1.4).* |
| **`$063`–`$06F`** | `+$18C`–`+$1BC` | `$02580A` | `$000` | Unused slots (point to `$02580A`). |
| **`$0C0`** | `+$300` | `$0409CC` | `$370`–`$37D` | Active Team Leader round-entry / intro dispatcher (used by `$023C08` on creation). |
| **`$0C1`** | `+$304` | `$040C50` | `$000` | Inactive Standby Team Partner handler (used by `$023D38`/`$023E4E` on creation). |
| **`$0D4` / `$0DC`** | `+$350` / `+$370` | `$03DAEA` / `$03DC1E` | **`$22F` -> `$197`** | **Guard Break / Guard Crush State:** Triggered at `$03CA72` -> `$03CD7C` when PVC Guard Crush meter `$2FE924` (`+$24, A2`) drops below 0 while blocking (`btst #2, (+$DB, A4)`), setting bit 5 of `(A2)` (`$2FE900`) and bit 0 of `($10, A1)` (`$2FE810` HUD alert). Plays `A408A[04]` (`action $22F`) -> State `$0DC` (`action $197`) -> State `$000`, where `$026C8C` clears bit 5 of `(A2)` and refills `($24, A2) = $0070`. |
| **`$0D8` / `$0D9`** | `+$360` / `+$364` | `$03DBAE` / `$03DBC6` | **`$059`/`$05A` -> `$058`** | **Stun / Dizzy State:** Triggered at `$03CA6A` -> `$03CDA4` when PVC Stun meter `$2FE920` (`+$20, A2`, low byte `$2FE921`) drops below 0 on a clean hit, setting bit 6 of `(A2)` (`$2FE900`). Launches via `$0D8` and enters `$0D9` (`$03FEB0`), playing wake-up (`$059`/`$05A`) into `A408A[09]` (**`action $058`**, standing dizzy loop) for up to 240 frames (`+$15C = $F0`), with button/stick mashing (`$03FF38`) accelerating recovery. Leaving `$0D9` (`$026C58`) clears bit 6 of `(A2)` and refills `($20, A2) = $0070`. |
| **`$0C2`–`$2C4`** | `+$308`–`+$B10` | `$040A1E`..`$03F52E` | `$056`–`$38F` | Universal hitstun, blockstun, air hit/juggle, ground bounce, knockdown, safe-fall recovery (`$0D5` -> `action $056`), throw victim reactions, KO, and time-over/win poses. |

#### Multi-Shift Partner Entry, Swap, and Exit Flow (`$024504`–`$024678`, `$027438`, `$0252A6`–`$025578`)
1. **Initiating the Tag (`$024504`–`$024532`):** When the active fighter (`A4`) initiates a normal Multi-Shift (`B+C` for partner 1, `C+D` for partner 2; stored in `(+$176, A4)` at `$0246EC`) or a 1-stock Quick Shift / Change Attack:
   - Outgoing fighter (`A4`) enters **State `$039`** (`$02543E`, normal tag-out: actions `$060` -> `$061` -> `$062`) or **State `$061`** (`$02544E`, Quick Shift tag-out: actions `$065` -> `$066` -> `$067`, with bit 4 of `+$DE` set).
2. **Swapping the Active Fighter Pointer (`$024536` -> `$0246FA` -> `$027438`):**
   - Verifies that the requested standby partner is not KO'd (`btst #7, (A2) == 0` in `$2FE900 + idx*$100`).
   - Writes the incoming partner's member index (`0`, `1`, or `2`) to **`$107D1A`** (P1) or **`$107D1B`** (P2).
   - Calls **`jsr $027438`**: copies the incoming partner's object pointer from the standby slots (`$107D20`/`$107D24` for P1, `$107D40`/`$107D44` for P2) into the **active fighter pointer slot (`$107D1C` for P1, `$107D3C` for P2)**.
3. **Waking and Positioning the Incoming Partner (`$024596`–`$024670`):**
   - Copies the outgoing fighter's world X `(+$24, A4)` into the incoming partner `(+$24, A3)`, switches `A4 = A3`, and calls `jsr $02730E` (wakes incoming partner from standby):
     - **Normal Tag-In (`State $038`, `$0252A6`):** Offsets incoming X by `-$140` (`+$140` if facing left) to the screen edge (`$025332`), plays **`action $063`** leaping in at `vel_x = $140000, vel_y = $080000, acc_y = -$010000` (`$02536E`), lands with **`action $064`** (`$0253B8`), and transitions to **State `$000` (Idle)**.
     - **Change Attack / Quick Shift Tag-In (`State $060`, `$0252BE`):** Offsets incoming X by `+$30` (`-$30` if facing left) in front of the outgoing fighter (`$0245E4`), plays jumping attack **`action $068`** along the same parabolic arc, lands with **`action $069`**, and transitions to **State `$000` (Idle)**.
     - **Post-KO Next-Teammate Entry (`State $03F`, `$0252D6`):** Triggered at `$02461A` when `btst #7, (A2)` (KO) is set on the defeated fighter; plays **`action $384`** (jump-in) -> **`action $385`** (landing) -> **State `$000` (Idle)**.
   - Meanwhile, the outgoing fighter (`$039` or `$061`) leaps backward off-screen (`action $062` or `$067`, `vel_x = -$140000, vel_y = $100000, acc_y = -$010000` at `$0254F4`) and, once `btst #7, (+$0C, A4)` (off-screen) is set at `$02552A`, parks at the inactive `rts` handler **`$025578`**.

#### Evasive Rolls (`$030`, `$031`) and Guard Cancel Rolls (`$032`, `$033`) Flow (`$024886`–`$024A2C`, `$026538`–`$026643`)
1. **Normal Evasive Roll Input Detection (`$024886`–`$024912`):**
   - Triggered when the player presses **`A+B` simultaneously (`($6, A0) & $F0 == $30`)** in neutral/cancelable ground states:
     - Neutral or holding forward -> **State `$030` (Forward Roll)**.
     - Holding backward (`btst D2, D1 == 0` at `$0248DA`) -> **State `$031` (Backward Roll)**.
2. **Guard Cancel Roll & Guard Cancel CD Detection (`$024914`–`$024A2C`):**
   - Evaluated during standing/crouching blockstun (`($D8, A4) & $0800000C == $0800000C` at `$024920`) when the team has at least **1 Power Stock** (`move.w #$1, D0; jsr $0284C8`).
   - Subroutine `$024990` / `$0249D0` writes a selector `1..3` into `(+$17B, A4)`, indexing word table **`$024A24`** (`$0000, $0032, $0033, $0062`):
     - `1` (`A+B` neutral or forward): **State `$032` (Guard Cancel Forward Roll)**.
     - `2` (`A+B` while holding back): **State `$033` (Guard Cancel Backward Roll)**.
     - `3` (`C+D` while in blockstun): **State `$062` (Guard Cancel CD Blowback, `action $05E`)**.
   - On match (`$024972`–`$02498A`), sets wanted state via `$02732A`, **spends 1 Power Stock via `jsr $028506`**, and triggers the **white Guard Cancel flash via `jsr $027EE0`**.
3. **Unified Roll State Handler (`$026538`–`$026643`):**
   - States `$030`–`$035` share handler **`$026538`**, which indexes the 4-entry pointer table at **`$02661C`** by `(state - $30) & 3` to select the 3-action sequence `(start, active_roll, recovery)`:
     - **State `$030` (`$02662C`, Normal Forward Roll):** actions **`$04A` -> `$04B` -> `$04C`** -> State `$000` (afterimage `jsr $0286FE` with `D0 = 0`).
     - **State `$031` (`$026632`, Normal Backward Roll):** actions **`$04D` -> `$04E` -> `$04F`** -> State `$000` (afterimage `D0 = 0`).
     - **State `$032` (`$026638`, Guard Cancel Forward Roll):** actions **`$050` -> `$051` -> `$052`** -> State `$000` (afterimage `D0 = 8`).
     - **State `$033` (`$02663E`, Guard Cancel Backward Roll):** actions **`$053` -> `$054` -> `$055`** -> State `$000` (afterimage `D0 = 8`).
   - *(Note for `universal_actions.py`: in addition to `$04A`–`$04F`, actions **`$050`–`$052`** and **`$053`–`$055`** must also be populated with the forward/backward roll poses so Guard Cancel rolls animate properly instead of showing pose 0).*

#### Forward Run Dash (`$023`) and Backstep (`$024`) Flow (`$024DA0`–`$024E02`, `$0263A0`–`$026537`)
- **Input Detection (`$024DA0`–`$024E02`):** Double-tap forward (`→→`, command `$31` via `$029D80`) enters **State `$023` (Run)**; double-tap back (`←←`, command `$32`) enters **State `$024` (Backstep)**.
- **Run (`State $023`, `$0263A0`):** Faces opponent (`$0274C0`), plays **`action $044` (Run Start)** until `$0106D8`, enters **`action $045` (Run Loop)** with a minimum 11-frame lock (`($160, A4) = $000A` at `$0263DC`), continues looping while forward is held (`$02641C`), then plays **`action $046` (Run Stop/Brake)** (`$02642E`) -> **State `$000` (Idle)**.
- **Backstep (`State $024`, `$02647C`):** Faces opponent (`$0274C0`), plays **`action $047` (Backstep Start)** on the ground until `$0106D8`, launches into **`action $048` (Backstep Air Hop)** (step 0 velocity command supplies backward `vel_x`, upward `vel_y`, and gravity `acc_y`), waits for landing (`btst #4, (+$D4, A4) == 0` at `$0264E6`), then plays **`action $049` (Backstep Landing)** -> **State `$000` (Idle)**.

#### All Four Jump Families (`Normal Jump`, `Short Hop`, `Hyper Hop`, `Super/Long Jump` — `$024E30`–`$024F5E`, `$025DAE`–`$02634F`)
1. **Pre-Jump Squat & 4-Way Jump Classifier (`$025DAE` and `$024E30`–`$024F5E`):**
   - Pressing up (`↖`, `↑`, `↗`) enters **Pre-Jump States `$008` (neutral), `$009` (forward), or `$00A` (backward)** (`$025DAE`), which starts **`action $003`**, sets bit 0 of `(+$DF, A4)` ("in pre-jump"), and encodes the horizontal direction in bits 6–7 of `(+$D4, A4)` (`0` = neutral, `1` = forward, `2` = backward via `$025276`).
   - During the pre-jump frames (`action $003`), routine **`$024E30`** tracks two booleans:
     - **Long-Jump Impulse (`btst #2, (+$DF, A4)` or `btst #2, (+$D5, A4)`):** Set if the player tapped down (`↓`, command `$30` via `$029D80` at `$024F2E`) immediately before jumping, or jumped out of a forward run (`State $023`).
     - **Short-Tap Release (`($1, A0) & $01 == 0`):** Tested on the final frame of `action $003` (`$0106D8` true at `$025DEA`, setting bit 1 of `+$DF`). If the player **already released Up** before pre-jump ended, it becomes a **Hop**; if the player **is still holding Up**, it becomes a **Full Jump**.
   - Indexing table **`$024F52`** (or `$025E28` for normal jump) by `direction = (+$D4 >> 6) & 3` transitions into the exact airborne state:
     1. **Normal Jump (No impulse + Holding Up -> States `$00B` neutral, `$00C` fwd, `$00D` back; handler `$025E2C`, `+$D7` bit 3):**
        - *Rise (`vel_y > 0`, table `$025ED4`):* actions **`$004` (neutral), `$008` (fwd), `$00C` (back)**.
        - *Apex -> Fall (`tst.w (+$38, A4) <= 0` at `$025E72`):* switches to actions **`$005` (neutral), `$009` (fwd), `$00D` (back)**.
        - *Landing (`btst #4, (+$D4, A4) == 0` -> table `$025EE0`):* **States `$017`, `$018`, `$019`** (`$025EE4`, actions **`$006`, `$00A`, `$00E`**) -> State `$000`.
     2. **Short Hop (No impulse + Released Up during pre-jump -> States `$00E` neutral, `$00F` fwd, `$010` back; handler `$025F6A`, `+$D7` bit 4):**
        - *Rise (table `$026012`):* actions **`$028` (neutral), `$02C` (fwd), `$030` (back)**.
        - *Apex -> Fall (`vel_y <= 0` at `$025FB0`):* actions **`$029` (neutral), `$02D` (fwd), `$031` (back)**.
        - *Landing (table `$02601E`):* **States `$01A`, `$01B`, `$01C`** (`$026022`, actions **`$02A`, `$02E`, `$032`**) -> State `$000`.
     3. **Hyper Hop (With `↓`/run impulse + Released Up during pre-jump -> States `$011` neutral, `$012` fwd, `$013` back; handler `$0260A8`, `+$D7` bit 5, spawns shadow trail `jsr $0286FE`):**
        - *Rise (table `$026166`):* actions **`$01C` (neutral), `$020` (fwd), `$024` (back)**.
        - *Apex -> Fall (`vel_y <= 0` at `$0260FE`):* actions **`$01D` (neutral), `$021` (fwd), `$025` (back)**.
        - *Landing (table `$026172`):* **States `$01D`, `$01E`, `$01F`** (`$026176`, actions **`$01E`, `$022`, `$026`**) -> State `$000`.
     4. **Super Jump / Long Jump (With `↓`/run impulse + Holding Up -> States `$014` neutral, `$015` fwd, `$016` back; handler `$0261FC`, `+$D7` bit 6, spawns shadow trail `jsr $0286FE`):**
        - *Rise (table `$0262BA`):* actions **`$010` (neutral), `$014` (fwd), `$018` (back)**.
        - *Apex -> Fall (`vel_y <= 0` at `$026252`):* actions **`$011` (neutral), `$015` (fwd), `$019` (back)**.
        - *Landing (table `$0262C6`):* **States `$020`, `$021`, `$022`** (`$0262CA`, actions **`$012`, `$016`, `$01A`**) -> State `$000`.
2. **Where Jump Physics (`vel_x`, `vel_y`, `acc_y`) Live:**
   - The four airborne jump handlers (`$025E2C`, `$025F6A`, `$0260A8`, `$0261FC`) contain **zero hardcoded velocity constants**; step 0 of each rise action's step script (`$004`, `$008`, `$00C`, `$010`, `$014`, `$018`, `$01C`, `$020`, `$024`, `$028`, `$02C`, `$030`) executes an embedded step velocity/gravity command (`$010EBC` command `$0A` or `$0C`) that sets `(+$34, A4)` (`vel_x`), `(+$38, A4)` (`vel_y`), and `(+$40, A4)` (`acc_y` gravity).

---

### 1.3 Register Contracts for KOF 2003 Shared 68000 Helper Subroutines

Every fighter and child-object handler in KOF 2003 executes under a fixed 68000 register convention enforced by the master task loop (`$00FE30`):
- **`A4` (`cpu.a[4]`):** 32-bit Work RAM address of the **current Fighter or Child Object** being ticked (e.g., `$101080` for P1 slot 0).
- **`A5` (`cpu.a[5]`):** Always **`$00108000`** (Global Work RAM middle base pointer; signed 16-bit displacements `(-$8000, A5)` to `(+$7FFF, A5)` address all of `$100000`–`$10FFFF`).
- **`A3` (`cpu.a[3]`):** Loaded on demand with either the **active opponent fighter pointer** (`jsr $027420`) or the **team's active leader / parent fighter pointer** (`jsr $027408`).

A Native C Dispatch Hook (`void hook_fn(void)`) reads and writes `cpu.d[0..7]`, `cpu.a[0..7]`, and Work RAM (`ng_r8/16/32`, `ng_w8/16/32`) directly, and can call any compiled 68000 helper function `fn_0xxxxx()` directly in C. The verified contracts for the core shared helpers are:

#### 1. State Transition Helpers (`$02732A` and `$026A3C`)
- **`$02732A` (`set_wanted_state`):**
  - **Inputs:** `A4` = object pointer; `D0.w` = target state ID (`$000`–`$2C4+`).
  - **Effect:** Writes `D0.w` to `(+$140, A4)` (`wanted_state`). Preserves all registers (`D0`–`D7`, `A0`–`A6`).
- **`$026A3C` (`commit_state_transition`):**
  - **Inputs:** `A4` = fighter object pointer; `D0.w` = new state ID (typically loaded from `(+$140, A4)` right after `$02732A`).
  - **Effect:**
    1. Copies old state `(+$20, A4)` into `(+$142, A4)` (`prev_state`).
    2. Validates `D0.w <= $02C4` via `$026CB8` (if `D0.w > $02C4`, the move-script interpreter uses `$02A656` to index `$704A2[ID]` directly without the `$2C4` cap; **Native C hooks transitioning to tail states `$2C5+` should either use states `$070`–`$0BF` or write `(+$20, A4)` and `(+$00, A4)` directly**).
    3. Writes `D0.w` to `(+$20, A4)` (`current_state`), looks up `A0 = $704A2[(+$1E, A4) & $3F]`, and writes the 32-bit handler pointer `(A0, D0.w * 4)` into `(+$00, A4)`.
    4. Runs `$026A74` to reset per-state transient flags in `(+$D4..+$DF, A4)` and, for states `< $40`, invokes the state-entry setup table at `$0705A2[state * 4]`.
  - **Clobbers:** `D0`. Preserves `D1`–`D7`, `A0`–`A6`.
  - **Immediate Re-Dispatch Pattern:** Universal handlers that transition state at the end of a state (e.g., landing -> `$000`) execute:
    `D0.w = target_state` -> `fn_02732a()` -> `fn_026a3c()` -> `bset #1, (+$D4, A4)` -> tail-call the new handler at `ng_r32(cpu.a[4])`.

#### 2. Action / Step-Script Initialization (`$0272FC`) and Frame Epilogue (`$026F50` -> `$010542` -> `$0109F4`)
- **`$0272FC` (`init_action_step_script`):**
  - **Inputs:** `A4` = fighter/child object pointer; `D0.w` = action ID (`$000`–`$3FF` in the fighter's `$0B8C90` action header table).
  - **Effect:** Writes `D0.w` to `(+$22, A4)` (`current_action`), sets **bit 0 of `(+$0E, A4)`** (`0x01`, step-script initialization pending), and clears **bit 4 of `(+$0E, A4)`** (`0x10`, re-enables physics velocity integration). Preserves all registers.
- **`$0106D8` (`is_step_script_finished`):**
  - **Inputs:** `A4` = fighter/child object pointer.
  - **Output:** `D0.w = $FFFF` (`-1`, truthy) on the final tick of the final step of the current action stream (when `(+$54, A4) & $C0 != 0` and freeze bits 0–1 of `+$0E` are clear); otherwise `D0.w = $0000`.
- **`$026F50` / `$026F6C` / `$026FEA` (`shared_frame_epilogue`):**
  - **Inputs:** `A4` = fighter object pointer, `A5 = $108000`.
  - **Execution Pipeline:**
    1. **Step-Script Advancement (`$010542` -> `$0109F4`):**
       - When bit 0 of `(+$0E, A4)` is set, `$010734` looks up the action's 5-byte header in `$0B8C90[ID][action]`, stores the step-stream far pointer into `(+$44, A4)` and initial sub-flags into `(+$54, A4)`, zeroes step counters `(+$4A..+$4D, A4)`, and clears bit 0 of `+$0E`.
       - On each frame, `$01082E` increments tick counter `(+$4D, A4)` against step duration `(+$4E, A4)`. When the step expires, `$0108A8` advances `(+$44, A4)` past the current step's variable-length payload (or loops to step index `+$4C` if `END_RESTART` `$40` is set in `+$54`, or holds the last frame if `END_HOLD` `$80` is set).
       - **`$0109F4` (Step Decoder):** Switches the `$200000` window to the step bank, loads step duration `(+$4E, A4)`, layer mask `(+$4F, A4)`, and 4 step flag bytes `(+$50..+$53, A4)`. It then decodes up to 3 sprite pose layers into `(+$60..+$88, A4)` (using the fighter's frame bank from `$053340`), copies active 6-byte collision boxes (hurtboxes, attack hitbox, guard/throw box) into `(+$A0, +$A6, +$AC, +$B2, A4)`, plays an embedded step sound via `$016A70` if bit 7 of `control_b` is set, stores `control_b` in `(+$55, A4)`, and dispatches the embedded step command `(control_b & $3F)` via jump table **`$010EBC`**.
    2. **Step Command `$06` (`SET_VELOCITY` at `$01110A` in `$010EBC`):**
       - If bit 5 of `(+$0E, A4)` is clear, reads two signed 16-bit big-endian words `(vx_raw, vy_raw)` from the step's command operand stream `(A0)+`, sign-extends each to 32 bits and shifts left by 8 (`asl.l #8`, converting `8.8` fixed-point operands to `16.16` fixed-point pixels/frame), writes `vx_raw << 8` to `(+$34, A4)` (`vel_x`) and `vy_raw << 8` to `(+$38, A4)` (`vel_y`), zeroes accelerations `(+$3C, A4)` and `(+$40, A4)`, and resets damping multipliers `(+$98, A4) = $00010000` and `(+$9C, A4) = $00010000`.
       - Companion commands in `$010EBC` set velocity + acceleration: `$02` (`$010FF0`) zeroes all velocity/acceleration; `$04` (`$011024`) adds immediate `(dx, dy)` pixel offsets to `(+$24, +$28)`; `$08` (`$011150`) sets `(vx, ax, vy)` where `ax` is shifted left by 4 (`asl.l #4`) into `(+$3C, A4)`; `$0A` (`$0111A0`) sets `(vx, vy, ay)` with `ay << 4` into `(+$40, A4)`; `$0C` (`$0111F0`) sets `(vx, ax, vy, ay)`.
    3. **Physics Integration (`$027088`), Pushbox Update (`$027A1C`), Sprite Queueing (`$0F802A`), and Hitbox Registration (`$0159B0`).**

#### 3. Facing Calculation (`$027480`, `$0274C0`) and Physics Mover (`$027088`, `$02712E`, `$0271FC`)
- **`$027480` (`check_need_turn`) & `$0274C0` (`update_facing_to_opponent`):**
  - **Inputs:** `A4` = self object pointer; `A3` = opponent object pointer (load `A3` first via `jsr $027420`).
  - **Mechanism:** Compares opponent world X `(+$24, A3)` with self world X `(+$24, A4)`. Bit 1 of `(+$0F, A4)` (`0x02`) is the facing bit (`1` = facing right, `0` = facing left).
  - **Outputs:**
    - `$027480` does **not** modify `(+$0F, A4)`; returns `D0.l = 0` if already facing opponent, or `D0.l = -1` (`$FFFFFFFF`) if crossed over.
    - `$0274C0` **updates** bit 1 of `(+$0F, A4)` to face `(+$24, A3)` and returns `D0.l = 0` if unchanged, or `D0.l = -1` (`$FFFFFFFF`) if facing flipped.
- **`$027088` / `$02712E` (`physics_mover`) & `$0271FC` (`clamp_stage_x`):**
  - **Inputs:** `A4` = object pointer, `A5 = $108000`.
  - **Mechanism:**
    1. If bit 1 of `(+$0C, A4)` is set, `$027088` applies accumulated hit/pushbox separation `(+$17A, A4)` to `(+$24, A4)`.
    2. At `$02712E`, if bit 4 of `(+$0E, A4)` (`0x10`, physics freeze) is clear:
       - Multiplies `vel_x` `(+$34, A4)` by 16.16 damping factor `(+$98, A4)` via `$010466` (when `+$98 != $00010000`).
       - Signed-adds `vel_x` to `pos_x` `(+$24, A4)` — **automatically negating `vel_x` when facing left (`btst #1, (+$0F, A4) == 0`)**, unless back-walk bit 0 of `(+$DE, A4)` is set (so positive `vel_x` always means "forward toward opponent"!). Then adds `acc_x` `(+$3C, A4)` to `vel_x` `(+$34, A4)`.
       - At `$027184`, multiplies `vel_y` `(+$38, A4)` by `(+$9C, A4)`, adds `vel_y` to `pos_y` `(+$28, A4)` (where **ground is `Y = 0` and positive `Y` is upward**), and adds `acc_y` `(+$40, A4)` (negative for gravity) to `vel_y` `(+$38, A4)`.
       - Calls `$0271FC` to clamp integer X `(+$24, A4)` within camera/stage edges `[($1087CC) + $20, ($1087CE) - $20]`, setting **bit 5 of `(+$0C, A4)`** on wall contact.
       - If `vel_y != 0` or `acc_y != 0` and `(+$28, A4) < 0`, clamps `(+$28, A4) = 0` and sets **bit 6 of `(+$0C, A4)`** (`0x40`, landed on ground flag).

#### 4. Move-Script Selector (`$02A5B2`) and Shared Bytecode Interpreters (`$02A600`, `$02B07E`, `$02B1D2`)
- **`$02A5B2` (`select_move_script`):**
  - **Inputs:** `A4` = object pointer (reads fighter ID from `(+$1F, A4)`), `D1.w` = 16-bit script selector (`low byte` = group table index, `high byte` = script index within group).
  - **Effect:** Indexes master directory `$07DC28` by `2 * ID`, then `4 * (D1 & $FF)`, then `4 * ((D1 >> 8) & $FF)`, writes the resulting 32-bit ROM script pointer into `(+$144, A4)`, and clears `(+$152, A4)`.
- **`$02A600` (`run_fighter_move_script`):** Evaluates the move-script stream at `(+$144, A4)` for a `"FIGHTER "` object (immediate mask actions `$02A6C4`, per-frame branch/cancel checks `$02AA12`, wait condition `$02ADC6`, and fighter frame epilogue `$026FEA`).
- **`$02B07E` (`run_bullet_move_script`):** Evaluates `(+$144, A4)` for a `"BULLET S"` projectile child object, running projectile hit/guard/clash resolution (`$02A1E4` -> `$02A25E`), off-screen/range despawn (`$02B150` -> `$02A1AE`), and the projectile frame epilogue (`$02A1F6`: `$010542` -> `$0115E0` -> `$0235E0` -> `$027A70` -> `$0F802A` -> `$0159B0`).
- **`$02B1D2` (`run_effect_move_script`):** Evaluates `(+$144, A4)` for an `"EFFECT S"` visual-effect child object (no hitbox registration `$0159B0`), despawning via `$00FFC8` on completion and running effect frame epilogue `$02A584` (`$010542` -> `$0115E0` -> `$0F802A`).

#### 5. Child-Object / Projectile / Effect Spawners (`$00FEDE`, `$00FFC8`, `$02A0A2`, `$02A820`, `$02A8DA`, `$0286FE`)
- **Master Object Pool Allocator (`$00FEDE`) and Deallocator (`$00FFC8`):**
  - KOF 2003 maintains a pool of `$300`-byte object slots in Work RAM (`$100180`–`$107A80`), managed by an 80-entry circular free-list queue of 16-bit Work RAM offsets at **`$107C04`–`$107CA3`** (`(-$3FC, A5)`), with head index at **`$107C00`** (`(-$400, A5)`) and tail index at **`$107C02`** (`(-$3FE, A5)`). Active objects form a doubly-linked priority list rooted at `$100000` via 16-bit offsets `(+$04, obj)` (`next`) and `(+$06, obj)` (`prev`).
  - **`$00FEDE` (`alloc_object`) Inputs:** `A0` = initial task handler pointer, `D0.w` = priority key, `A4` = creator object (`A4.w` is saved into `(+$13E, A1)`).
  - **`$00FEDE` Outputs:** `A1` = allocated object pointer (`$10xxxx`), `D1.w = 0` on success (or `A1 = $107A80`, `D1.w = -1` if pool is full).
  - **`$00FFC8` (`free_object`) Inputs:** `A4` = object to destroy. Unlinks `A4` from the `(+$04 / +$06)` list, clears `(+$10, A4)`, and pushes `A4.w` onto the free queue at `$107C04`.
  - **Projectile Safe Deallocator (`$02A1AE`):** When destroying a `"BULLET S"` projectile (`A4`), always call **`$02A1AE`** (not raw `$00FFC8`): `$02A1AE` first removes `A4` from the owning player's 4-slot active projectile pointer table (`$107D2C`–`$107D38` for P1, `$107D4C`–`$107D58` for P2) by writing `$FFFFFFFF`, then calls `$00FFC8`.
- **Projectile Spawner (`$02A0A2` / `$02A820` / `$029FCC`):**
  - **`$02A0A2` (`spawn_bullet_child`) Contract:**
    - **Inputs:** `A4` = parent fighter (or parent projectile), `A0` = initial handler address, `D0.w` = priority delta (typically `$0010`), `D2.w` = signed X pixel offset relative to parent facing, `D3.w` = signed Y pixel offset relative to parent.
    - **Outputs:** `A1` = child object pointer (`D1.w = 0` on success, `-1` if either the object pool or the player's 4-slot projectile array `$107D2C`/`$107D4C` is full).
    - **Parent-to-Child Linkage & Coordinate Setup (`$02A010`):**
      1. Sets `(+$1C, A1) = ((+$1C, A4) & $000F) | $0010` (preserves P1/P2 team ownership bits 0–3, sets bit 4 = projectile entity).
      2. Resolves the team's active leader pointer `A3` via `$027408` and stores its 16-bit Work RAM offset `A3.w` into `(+$13E, A1)` (`parent_offset`).
      3. Copies parent fighter ID `(+$1E, A4)` into `(+$1E, A1)`, parent palette base `(+$90, A4)` into `(+$90, A1)`, parent facing/flip flags `(+$0C..+$0F, A4)` into `(+$0C..+$0F, A1)`, and parent coordinates `(+$24, +$28, +$2C, A4)` into `(+$24, +$28, +$2C, A1)`.
      4. Calls `$02A010`: saves `D2.w`/`D3.w` in `(+$176, A1)`/`(+$178, A1)`, negates `D2.w` if facing left (`btst #1, (+$0F, A1) == 0`), adds `D2.w` to the integer pixel high-word `(+$24, A1)`, and adds `D3.w` to the integer pixel high-word `(+$28, A1)`.
      5. Registers `A1` into the first free (`$FFFFFFFF`) slot of P1's (`$107D2C`–`$107D38`) or P2's (`$107D4C`–`$107D58`) active projectile table.
  - **`$02A820` (Move-Script Wrapper):** Calls `$02A0A2` with `A0 = $029FCC`, writes `"BULLET S"` to `(+$10..+$17, A1)`, calls `$02A8A0` (sets sprite draw order `(+$93, A1) = (+$93, A4) ± 2` and stores `(D4 >> 8) & $0F` into child `(+$17C, A1)` and parent `(+$0A, A4)`), and runs `$029FCC` with `D0.w = D4 & $FF` to load the bullet state handler from **`$079672[ID][D0.w]`** into `(+$00, A1)`.
  - **Why Guile's Sonic Boom Traveled Along the Floor (`Y = 0`) on Ash's Template:**
    In KOF 2003, a fighter's world origin `(+$24, +$28)` is at **ground level (`Y = 0`)**. Ash's Ventôse move scripts (`$0203` at `$07DDD6` and `$0303` at `$07DDF0`) spawn bullet state `$00` with offsets **`D2 = 0, D3 = 0`**, because Ash's projectile sprites have their vertical draw offset baked into the sprite frame relative to the ground. In SVC Chaos, Guile's Sonic Boom projectile entity is spawned at chest altitude and its sprite pose records (`$231AD0`) are centered around the projectile's own origin `(0, 0)`. Spawning Sonic Boom with `D3 = 0` therefore placed its center at `Y = 0` (the floor). Passing **`D2 = +28, D3 = +56`** (chest height in pixels) to `$02A0A2` (or setting `(+$28, A1)` directly in a Native C Dispatch Hook) places Sonic Boom at the exact SVC altitude.
- **Visual-Effect Spawner (`$02A4F6` / `$02A8DA` / `$02A4BA`):**
  - Identical register contract to `$02A0A2`/`$02A820`, except it sets bit 5 (`$0020`) of `(+$1C, A1)`, writes tag `"EFFECT S"`, does **not** occupy a slot in the 4-projectile collision table `$107D2C`/`$107D4C`, and loads its state handler from **`$079772[ID][D0.w]`** via `$02A4BA`.
- **Afterimage / Shadow Trail Spawner (`$0286FE`):**
  - **Inputs:** `A4` = parent fighter, `D0.w` = trail preset index (`0` = normal roll/hyper-hop trail, `8` = Guard Cancel trail). Spawns an `"NZANCTL "` / `"AZANCTL "` controller child object that clones parent sprite pose fields `(+$60, +$64)` into trailing shadow sprites.

#### 6. Sound Request Subroutine (`$016A70`)
- **`$016A70` (`request_sound`):**
  - **Inputs:** `A4` = calling object pointer, `D0.w` = 16-bit sound descriptor:
    - **Bits 0–11 (`D0 & $0FFF`):** Sound effect / voice ID (`$000`–`$FFF`, sent to the Z80 M1 driver via `$018E50` if `< $0500`).
    - **Bit 15 (`$8000`):** Play only on step 0 (`tst.b (+$4A, A4) == 0`).
    - **Bits 12–14 (`(D0 >> 12) & 7`):** Sound channel/category selector dispatched via `$016B02` (category `0` = direct SFX; categories `1`–`5` check voice/hit channel priority and random/conditional voice suppression).
  - **Clobbers:** `D0`. Preserves `D1`–`D7`, `A0`–`A6`.

---

### 1.4 Fighter Intro Architecture & Pre-Fight Dialogue Dispatching

#### 1. Fighter Object Allocation and Initial Entry State
When the match begins or a round starts (`$023BEA`):
- **Active Team Leader (`$023C08`):** The engine reads `+$300` of `$704A2[ID]` — which points to universal **State `$0C0` (`$0409CC`)** — allocates the leader's `"FIGHTER "` object (`$101080` for P1, `$101980` for P2) via `$00FEDE`, and sets initial state `(+$20, A1) = $00C0` and `(+$140, A1) = $00C0`.
- **Standby Teammates 2 and 3 (`$023D38` and `$023E4E`):** The engine reads `+$304` of `$704A2[ID]` — which points to **State `$0C1` (`$040C50`)** — allocates their objects (`$101380`/`$101680` for P1, `$101C80`/`$101F80` for P2), and places them in dormant off-screen standby (`action = $0000`) until a Multi-Shift tag (`$038`/`$060`) or KO replacement (`$03F`) occurs.

#### 2. State `$0C0` (`$0409CC`) Intro Dispatching Logic
During State `$0C0`, the active fighter executes the following sequence:
1. **Default Action Initialization:** By default, State `$0C0` invokes `$0272FC` with **`action D0 = $0370`** (the universal generic round-start entrance animation).
2. **Special Rival Intro Check:**
   - State `$0C0` calls `$0407EA` / `$040866` / `$0409E8` / `$040C70`, leading to the rival scan routine at **`$040BCA`**.
   - At `$040BE2`, the engine reads the opponent active fighter's ID from `(+$1F, A3)` (`move.b ($1F, A3), D1`).
   - It compares `D1` against the calling fighter's 4-byte row across two 37-entry special intro lookup tables:
     - **Table 1: `$0A5DB6`** (relocated to 64 rows at `$052C00` via `wire_slot_lookups.py`).
     - **Table 2: `$0A5E4A`** (relocated to 64 rows at `$052D00` via `wire_slot_lookups.py`).
3. **Branching: Generic vs Special Rival Intro:**
   - **Generic Intro:** If no opponent ID matches the rival table entries, the fighter proceeds with `action $0370` (or character-specific variants in the `$370`–`$377` range).
   - **Special Rival Intro:** If a match is found (e.g., Kyo `$1E` vs Iori `$14`, Terry vs Mary, etc.):
     - The routine overrides the action ID (e.g., `$0371`, `$0372`, etc.).
     - Companion props, flame effects, or dialogue entities are spawned via the general child/tool task allocator `$00FEDE` (`TOOLTASK`).
     - Both fighters synchronize their timing using match coordination flags in Work RAM.
4. **Relocation & Custom Slot Handling (`map_intro_opponent.py`):**
   - In unpatched KOF 2003, the rival read at `$040BE2` only expected IDs up to `$24`.
   - `map_intro_opponent.py` places a trampoline at `$053240` that routes `(+$1F, A3)` through the 64-byte presentation map at `$053100`. This allows imported/custom fighter slots (`$25`–`$3F`) to match rival rows as their proxy source fighter or with custom table rows.
5. **Handoff to Combat Neutral (Match Start):**
   - Throughout State `$0C0`, normal player input polling is suppressed.
   - When the round start manager completes the countdown ("READY... GO!") via `$02732A` / `$026A3C`, State `$0C0` transitions the active leader into **State `$000` (Standing Idle, `$02580A`)**.
   - Input polling flags (`+$D0`) are enabled, and full player control begins.

---

## Goal 2 — Sanitized Neutral Template & Native C Dispatch Hook Binding (`src/`)

### 2.1 Root-Cause Trace of the Ash Crimson (`$00`) Template Quirks

Every artifact observed in [Spec 01 Issue 05](../../../specs/first-svc-character-import/issues/05-validate-imported-moveset.md) when Guile (`ID $30`) ran on a cloned Ash Crimson (`ID $00`) template has been traced to its exact instructions and data bytes in `271-pd.bin`:

#### 1. Why Guile Burned Green on Hit and During Supers (Three Distinct Causes)
- **Cause 1A — Step-Script Flag Byte 0 (`+$50`) Bits 3–5 (`mask $38`, value `((+$50 >> 3) & 7) == 3`):**
  When an attack connects (`$03FBB4`, `$0403EC`, and hit-spark `TOOLTASK` `$041700`), the KOF 2003 hit solver reads **bits 3–5 (`$38`) of the hitting step's first flag byte (`+$50, attacker`)** (copied to `($131, spark_task)`):
  - Value `0` (`bits 3–5 = 000b`): Normal hit (standard hit spark, no elemental burn).
  - Value `1` (`bits 3–5 = 001b`): Red fire burn (`$0A5BAE[0] = $7B` palette override on victim `+$91`, flame spark `ID $23`).
  - Value `2` (`bits 3–5 = 010b`): Blue/purple fire burn (`$0A5BAE[1] = $7C` palette override on victim `+$91`, flame spark `ID $24`).
  - **Value `3` (`bits 3–5 = 011b`, i.e., `+$50 & $38 == $18`):** **Ash Crimson green fire burn!** `$040476` sets `(+$DA, victim) |= $43`, reads **`$0A5BAE[2] = $7D`**, and writes **`$7D` into `(+$91, victim)`** (turning the hit opponent green while burning), while `$0417A0` (index 3, offset `+6` -> `$0417B6`) spawns green flame burn tasks (`TOOLTASK $0045`, spark action `$0008` with palette source `$25`)!
  - Value `4` (`bits 3–5 = 100b`): Electric shock flash (`$0A5BAE[3] = $02`).
  - Value `5` (`bits 3–5 = 101b`): Dark/curse flash (`$0A5BAE[4] = $06`).
  Because `convert_on_template` preserved Ash's `+$50` step flag bytes when building Guile's step scripts, Ash's Nivôse (`$A7`/`$A9` steps 2 & 4: `+$50 = $1B`, `$1F`), Pluviôse (`$AB` steps 3, 5, 17, 19: `+$50 = $1F`), Sans-Culotte (`$B0` steps 4–15: `+$50 = $1D`), and projectile steps (`$390`–`$39B`: `+$50 = $18`, `$1D`) all carried **`bits 3–5 = 3` (`$18`)**, forcing green flame burns on every hit!
- **Cause 1B — Odd Step-Script Commands (`control_b & $3F`) Calling `$010FBC` -> `$0414DE`:**
  In the step-command jump table at `$010EBC` (`0x00`–`0x26`), **every odd command index (`$01, $03, $05, $07, ..., $25`)** executes its paired even velocity command (`cmd - 1`, or `$04` for `$05`) and then branches to **`$010FBC`**, which reads 4 extra operand bytes (`dx_byte`, `dy_byte`, `effect_id_word` stored to `$10A562`) and calls **`jsr $0414DE`** to spawn a character step visual effect! In Ash's template step scripts:
  - Action `$A7`/`$A9` (mapped to Guile's Somersault Kick) step 4 has `cmd = $1B` (`cmd $1A` velocity + `$010FBC` spawning Ash green flame effect `$001B`!).
  - Action `$AB` (mapped to Guile's Somersault Strike super) steps 4 and 18 have `cmd = $19` (`cmd $18` velocity + `$010FBC` spawning Ash green flame effect `$001B`!).
- **Cause 1C — Ash's Move Script `$0104` (State `$87`, Thermidor) Spawning Bullet State `$04`:**
  In `guile_moveset.py`, Guile's `SLASH` super was mapped to Ash's state `$87` (`$02B686`), which runs Ash's move script `D1 = $0104` (`$07DE64`). On its termination word (`mask $02000000`), that move script executes bit `$19` (`$02A820`) with `b19 = $0204_0000_0000`, which spawns **Ash's Bullet State `$04` (`$087B2C`, action `$391`)** — Ash's giant slow-moving green fireball projectile!

#### 2. Why Sans-Culotte (State `$86`) Made Guile Blink Black and Removed Charge Requirements
- Ash's state `$86` (`$02B674`) runs move script `D1 = $0204` (`$07DE7E`, action `$00B0`). At the end of action `$00B0`, the script executes bit `$07` (`mask $80000080`, `b07 = $0000`), which calls `$02AA00` -> **`$02B30E` (Per-Fighter Routine Table 1 at `$02B336`)** with routine index `D0.w = 0`.
- For Ash (`ID $00`), `RT1[0]` is **`$02B7BE`**, which calls `jsr $027F08` with `D0.w = $0258` (600 frames = 10 seconds) and `D1.w = $0001`.
- `$027F08` sets custom mode timer `(+$178, A4) = 600` and mode byte **`(+$DD, A4) = $09`** (`mode = 1`, bit 3 = custom palette flash active).
- For the next 600 frames while `(+$DD, A4) & 7 == 1`:
  1. Every frame, `$027F32` calls `$027FB4`, which indexes `$027FF6[1] = $0E` and writes **`$0E` into `(+$92, A4)`** (palette tint override). Because Guile's palette row does not have Ash's green-aura cycle sub-palette at tint `$0E`, Guile's sprites blink solid black!
  2. Every frame, command interpreter `$029482` reads **`D0 = (+$DD, A4) & 7 = 1`** to select which sub-list of `$079872[ID]` to evaluate. Sub-list `0` is the normal command list (with charge requirements), while sub-list `1` in Ash's `$079872` table is Ash's Sans-Culotte command list where Ventôse and Nivôse require **no charge**!

#### 3. Hardcoded Fighter-ID Comparisons in Fixed ROM
A full scan of fixed ROM (`$000000`–`$0FFFFF`) for comparisons against `(+$1E, A...)` and `(+$1F, A...)` confirms:
- **Checks for `ID == $00` (Ash):** At **`$03D5FA`** (`cmpi.w #$0000, ($1E, A3)`), the hitstop routine `$03D5E2` suppresses generic hit-spark `TOOLTASK $004D` when the attacker is ID `$00` (Ash), `$0C` (Goro), `$15` (Maxima), `$20` (Kusanagi), or `$24` (Maki).
- **Checks for other original IDs (`$01`–`$24`):**
  - `$02588E`: checks `ID == $13` (Tizoc) during idle `$02580A` to use alternate idle action `$3F0`.
  - `$0281C4`–`$0281EE`: checks `ID == $21` (Chizuru), `$22` (Adelheid), `$23` (Mukai), `$24` (Maki) for solo/boss max-HP (`$0150` vs `$0070`) and power-stock rules (`$02817A`).
  - `$028668`: checks `ID == $06`; `$02A3A8`: checks `ID == $11`; `$03C9C4`/`$0400E0`: checks `ID == $0E`; `$03D940`: checks `ID == $1D`; `$040444`: checks `ID == $23`; `$040600`–`$04061E`: checks `$0E`, `$1C`, `$1F`, `$23`; `$040B76`–`$040C20`: checks `$09`, `$0A`, `$19`; `$0416BE`: checks `$21`.
- **Imported Fighter Slots (`$30`–`$3E`):** There are **zero** hardcoded comparisons for `ID == $30` (or any ID in `$25`–`$3E`) anywhere in fixed ROM. An imported fighter at ID `$30` is treated as a standard 3-on-3 team member with normal `$0070` (112) max HP and zero character-specific engine overrides.

#### 4. Standing CD (`$47`) vs Guard Cancel CD (`$62`) in Command Lists
- In the universal state table (§1.2), **state `$047` (`$025B54` -> `action $083`)** is Standing Heavy/CD attack, whereas **state `$062` (`$0269F4` -> `action $05E`)** is Guard Cancel CD blowback.
- Why did `C+D` trigger state `$47` or fail in Ticket 05? In `$0798F2[ID]` (the button/normal command table evaluated by `$0295A8`), entry `$00` (`C+D` simultaneous press, command byte `$00`) is gated by a guard/cancel condition check in the command header:
  - One entry maps `C+D` during standing/crouching guard (`state $29`–`$2E`, costing 1 power stock via `$028506`) to **state `$062` (Guard Cancel CD blowback, `action $05E`)**.
  - Notice that KOF 2003 does **not** have a neutral standing `C+D` knockdown blowback in normal play (KOF 2003 replaced neutral `C+D` with `B+C` / `C+D` Shift Attack `$060` when teammates are alive, and uses `$062` for Guard Cancel CD!). In Ash's `$0798F2` table, state `$047` (`action $083`) is triggered by command normal / far-C follow-up entries, not raw `C+D`.

---

### 2.2 Specification of the Sanitized Neutral Template in Fixed ROM (Slot ID `$30`)

Verification of `271-pd.bin` confirms that the entire fixed-ROM region **`$053000`–`$05FFFF` (`53,248` bytes)** is `100%` `$FF`-filled in the original ROM. After `relocate_frames.py` (`$053340`–`$0534BF`) and `map_fighter_handlers.py --stub` (`$053600`–`$0545FF`), the range **`$054600`–`$05FFFF` (`47,616` bytes)** is completely unused.

For an Imported Character or From-Scratch Fighter in slot **`ID $30`** (and scalable across all 15 import slots `$30`–`$3E`), the **Neutral Template** allocates a clean, self-contained descriptor block in fixed ROM at **`$054600`–`$0553FF` (`3,584` bytes)**:

| Fixed-ROM Range | Size | Pointer Directory | Contents & Initialization Rule |
| :--- | :--- | :--- | :--- |
| **`$053600`–`$0545FF`** | `4,096` B | `$02B336[$30]`, `$02B45A[$30]` | **Shared 1,024-Entry Neutral `RTS` Stub Table:** Every 32-bit entry points to `$03C670` (a verified `RTS` `$4E75` instruction in fixed ROM). Neutralizes all per-fighter Routine Table 1 (`$02B30E`) and Routine Table 2 (`$02B322`) callbacks (including Ash's `RT1[0]` Sans-Culotte timer `$02B7BE`). |
| **`$054600`–`$055143`** | `2,884` B (721 × 4 B) | **`$0704A2[$30]`** (`$070562`) | **Dedicated 721-Entry Fighter State-Handler Table:**<br>• **Entries `$000`–`$06F` (`$054600`–`$0547BF`):** Populated with the **Canonical Universal 68000 Engine Handlers** from §1.2 (with `$025` and `$026` set to `$02580A`, `$040`–`$04B` set to `$025B54`, `$04C`–`$05B` set to `$025BDC`, `$060`–`$062` set to `$0252BE`/`$02544E`/`$0269F4`).<br>• **Entries `$070`–`$0BF` (`$0547C0`–`$0548FF`):** Populated by default with `$02580A` (safe return-to-idle fallback) or pointed individually to **Synthetic 68000 Hook Addresses** in `$055200+`.<br>• **Entries `$0C0`–`$2C4` (`$054900`–`$055113`):** Populated verbatim with the 517 universal engine reaction/lifecycle handlers (`$0409CC` at `$0C0`, `$040C50` at `$0C1`, etc.).<br>• **Entries `$2C5`–`$2D0` (`$055114`–`$055143`):** 12 tail state slots initialized to `$02580A` (or synthetic hook addresses). |
| **`$055144`–`$055183`** | `64` B (16 × 4 B) | **`$079672[$30]`** (`$079732`) | **Dedicated 16-Entry `"BULLET S"` Projectile State-Handler Table:** Entries `$00`–`$0F` initialized to `$02A1AE` (safe immediate projectile despawner) until bound to a synthetic C hook address in `$055200+` or a custom bullet handler. |
| **`$055184`–`$0551C3`** | `64` B (16 × 4 B) | **`$079772[$30]`** (`$079832`) | **Dedicated 16-Entry `"EFFECT S"` Visual-Effect State-Handler Table:** Entries `$00`–`$0F` initialized to `$00FFC8` (safe immediate effect despawner) until bound to a synthetic C hook address in `$055200+`. |
| **`$0551C4`–`$0551FF`** | `60` B | **`$079872[$30]`** (`$079932`), **`$0798F2[$30]`** (`$0799B2`) | **Clean Neutral Command Lists:**<br>• `$079872[$30]` (Special/Super command table) points to `$0551C4`, containing 8 sub-list 16-bit relative offsets all pointing to an immediate `$FFFF` empty-list terminator word at `$0551D4` (or a single synthetic C command-detector hook). Zero Ash motion/charge specials or `A,B,C,D` Leader Super can ever fire from ROM.<br>• `$0798F2[$30]` (Normal/Universal button command table) points to a sanitized copy of the universal normal/throw/roll/Guard-Cancel/Multi-Shift command table (with character-specific command-normal entries stripped unless explicitly declared). |
| **`$055200`–`$0553FF`** | `512` B (256 × 2 B) | Referenced by `$0704A2[$30]`, `$079672[$30]`, `$079772[$30]` | **Synthetic 68000 Hook Stub Block (256 Hook Slots):** Each 2-byte slot at `$055200 + 2 * k` (`k = 0..255`) contains the 68000 `RTS` opcode (`$4E75`) in ROM and is bound in `src/exec.c` (`s_tab_fixed`) to a Native C Dispatch Hook function `hook_slot30_xxx()`. |

#### Sanitization Rules for Template Step Scripts (`$380000`) and Hit Property Tables (`$706A2`)
Whenever the Neutral Template builder generates or copies a baseline step script (`universal_actions.py`) or hit-property table (`$706A2`..`$75C22`):
1. **Strip Elemental Burn Bits from Step Flag Byte 0 (`+$50`):**
   Mask every step's `flags[0]` byte (`+$50`) with **`flags[0] &= ~0x38`** (clears bits 3–5 to `000b` = neutral hit spark, preventing `$040476` from writing Ash's `$7D` green burn palette into victim `+$91` and preventing `$041700` from spawning green flame tasks).
2. **Convert Odd Step-Script Commands (`control_b & $3F`) to Pure Physics Commands:**
   For every step in a template action stream where `cmd = control_b & 0x3F` is odd (`cmd & 1 != 0`, or `cmd == 0x05`):
   - Replace `cmd = 0x01` with `0x00` (no command) and strip the 4 effect-spawn operand bytes.
   - Replace `cmd = 0x05` with `0x04` (`ADD_POS_XY`) and strip the trailing 4 effect-spawn operand bytes.
   - Replace any other odd command `cmd` (`0x03, 0x07, ..., 0x25`) with `cmd - 1` (preserving the exact 2–8 velocity/acceleration operand bytes) and strip the trailing 4 effect-spawn operand bytes (`dx, dy, effect_id`). This guarantees `$010FBC -> $0414DE` is never invoked by leftover template steps.
3. **Neutralize Hit-Property Table Rows (`$0706A2`..`$075C22`):**
   In the fighter's 16-byte hit-property rows (pointed to by `$0706A2[ID]` and companions `$071F62`–`$075C22`), ensure the hit-spark/sound/damage fields use standard neutral blunt/slash spark classes and zero elemental burn flags.

---

### 2.3 Native C Dispatch Hook Binding in `src/exec.c` (`s_tab_fixed`)

Look at how `private/work/first-import/diag-t17/runtime-fix/src/exec.c` dispatches 68000 function calls:
- Every `jsr (An)` / `jmp (An)` / state-handler call in the recompiled game goes through `ng_call(uint32_t pc)` / `resolve(uint32_t pc)`.
- For fixed-ROM addresses (`pc < 0x100000`), `resolve(pc)` performs a direct array lookup in **`s_tab_fixed[pc >> 1]`** (a 524,288-entry table of `recomp_fn` function pointers covering `$000000`–`$0FFFFE` at 2-byte alignment).
- In the unmodified runtime, `s_tab_fixed[pc >> 1]` is `NULL` for unreferenced free fixed-ROM addresses like `$055200`–`$0553FE`.

This gives us a clean, zero-overhead **Synthetic 68000 Hook Binding Protocol**:
1. **Reserve the Synthetic Hook Range `$055200`–`$0553FE` (256 hook addresses, 2-byte stride):**
   - Partition the 256 hook addresses by role:
     - **`$055200`–`$05529E` (80 slots, `k = 0..79`):** Character-specific states **`$070`–`$0BF`** (`hook_pc = 0x055200 + (state - 0x70) * 2`).
     - **`$0552A0`–`$0552DF` (32 slots, `k = 80..111`):** Character-specific tail states **`$2C5`–`$2E4`** (`hook_pc = 0x0552A0 + (state - 0x2C5) * 2`).
     - **`$0552E0`–`$0552FF` (16 slots, `k = 112..127`):** `"BULLET S"` projectile state handlers **`$00`–`$0F`** in `$079672[$30]` (`hook_pc = 0x0552E0 + bullet_state * 2`).
     - **`$055300`–`$05531F` (16 slots, `k = 128..143`):** `"EFFECT S"` visual-effect state handlers **`$00`–`$0F`** in `$079772[$30]` (`hook_pc = 0x055300 + effect_state * 2`).
     - **`$055320`–`$0553FE` (112 slots, `k = 144..255`):** Optional overrides for universal states in `$000`–`$06F` (e.g., custom walk speed, custom jump arc, or pre-idle command detector hook).
2. **Write `RTS` (`$4E75`) to `$055200`–`$0553FE` in the patched P-ROM:**
   - Every synthetic hook address in the patched P-ROM contains a valid 68000 `RTS` (`$4E75`) instruction. Thus, if a ROM is ever booted in a standard MVS emulator without C hooks (or if `--verify` disassembles the target address), it is a valid instruction rather than `$FFFF` (`LINE_F`).
3. **Register Native C Hooks in `src/exec.c`:**
   - After `init_tables()` populates `s_tab_fixed`, call `kof2003_register_native_hooks(s_tab_fixed)` (from tracked `src/kof2003_hooks.c`), which writes C function pointers (`s_tab_fixed[0x055200 >> 1] = hook_guile_state_070;`, etc.) directly into `s_tab_fixed`.
   - When the KOF 2003 task scheduler (`$00FE30`) calls `jsr (A0)` where `(+$00, A4) == 0x00055200`, `ng_call(0x00055200)` invokes `hook_guile_state_070()` directly in native C!
4. **Whitelist `$054600`–`$0553FF` in `build_candidate.py --verify`:**
   - Update `verify_candidate()` in `tools/kof2003/import_slot/build_candidate.py` so that handler pointers in `$0704A2[$30]`, `$079672[$30]`, and `$079772[$30]` are accepted when they point either to an existing recompiled 68k entry (`fn_0xxxxx`) **or** into the synthetic hook range `$055200`–`$0553FE` (where ROM word == `$4E75`).

---

## Goal 3 — Complete KOF 2003 Work RAM (`$100000`–`$10FFFF`) and NEO-PVC RAM (`$2FE000`–`$2FFFFF`) Map for Tracked C Headers in `src/`

### 3.1 Master Work RAM Map (`$100000`–`$10FFFF`, `A5 = $108000`)

| Work RAM Address | `A5` Offset | Size | Type | Description |
| :--- | :--- | :--- | :--- | :--- |
| **`$100000`–`$10017F`** | `-$8000` | `384` B | Header | Master doubly-linked object execution list root (`+$04` first object offset, `+$06` last object offset). |
| **`$100180`–`$10107F`** | `-$7E80` | `3,840` B | `5 × $300` B | General dynamic object slots (UI, stage controllers, helper tasks). |
| **`$101080`–`$10197F`** | `-$6F80` | `3 × $300` B | `kof_obj_t[3]` | **P1 Team Member 0..2 Fighter Objects** (`$101080`, `$101380`, `$101680`, `"FIGHTER "`). Always resolve active/standby pointers via `$107D1C[0..2]`. |
| **`$101980`–`$10257F`** | `-$6680` | `4 × $300` B | `kof_obj_t[4]` | **P1 Companion Task (`$101980`) & P2 Team Member 0..2 Fighter Objects** (`$101C80`, `$101F80`, `$102280` in 3v3; allocated dynamically by `$00FEDE`). Always resolve P2 active/standby pointers via `$107D1C[8..10]` (`$107D3C`..`$107D44`) or `jsr $027420` (`A3`). |
| **`$102580`–`$107A7F`** | `-$5A80` | `21,760` B | `28 × $300` B | **Dynamic Child Object Pool** (`"BULLET S"` projectiles, `"EFFECT S"` visuals, `"NZANCTL "`/`"ACTZANZO"` shadow trails). Allocated via `$00FEDE`, freed via `$00FFC8` / `$02A1AE`. |
| **`$107A80`–`$107BFF`** | `-$0580` | `$180` B | Dummy Slot | Overflow/sentinel object returned by `$00FEDE` when the object pool is full (`D1 = -1`). |
| **`$107C00`** | `-$0400` | `2` B (`u16`) | Ring Index | Object allocator free-list **head byte offset** (`0x00`..`0x9E`, wraps at `0xA0`, step `+2`). |
| **`$107C02`** | `-$03FE` | `2` B (`u16`) | Ring Index | Object allocator free-list **tail byte offset** (`0x00`..`0x9E`, wraps at `0xA0`, step `+2`). |
| **`$107C04`–`$107CA3`** | `-$03FC` | `160` B (`80 × u16`) | Ring Array | Circular queue of free 16-bit Work RAM object offsets (`$10xxxx & $FFFF`). |
| **`$107D0C`–`$107D0E`** | `-$02F4` | `3` B (`u8[3]`) | ID Array | P1 initial selected team fighter IDs (slots 0, 1, 2). |
| **`$107D0F`–`$107D11`** | `-$02F1` | `3` B (`u8[3]`) | ID Array | P2 initial selected team fighter IDs (slots 0, 1, 2). |
| **`$107D12`–`$107D14`** | `-$02EE` | `3` B (`u8[3]`) | ID Array | **P1 match order fighter IDs** (member 0, 1, 2; `$3F` in slot 2 if solo/2-member team). |
| **`$107D15`–`$107D17`** | `-$02EB` | `3` B (`u8[3]`) | ID Array | **P2 match order fighter IDs** (member 0, 1, 2; `$3F` in slot 2 if solo/2-member team). |
| **`$107D18` / `$107D19`** | `-$02E8` | `2` B (`u8[2]`) | Index | P1 / P2 designated **Team Leader index** (`0`, `1`, or `2`, read by `$028120` to check Leader Super eligibility!). |
| **`$107D1A` / `$107D1B`** | `-$02E6` | `2` B (`u8[2]`) | Index | P1 / P2 currently **active on-field team member index** (`0`, `1`, or `2`). |
| **`$107D1C`–`$107D5B`** | `-$02E4` | `64` B (`16 × u32`) | Ptr Table | **16-Entry Active Entity Pointer Table (`$FFFFFFFF` if empty):**<br>• `$107D1C` (`[0]`): **P1 Active Fighter pointer** (`$101080`/`$101380`/`$101680`)<br>• `$107D20` (`[1]`): P1 Standby Partner A pointer<br>• `$107D24` (`[2]`): P1 Standby Partner B pointer<br>• `$107D28` (`[3]`): P1 Striker/Helper pointer<br>• **`$107D2C`–`$107D38` (`[4..7]`): P1 Active `"BULLET S"` Projectile pointers (4 slots)**<br>• `$107D3C` (`[8]`): **P2 Active Fighter pointer** (`$101980`/`$101C80`/`$101F80`)<br>• `$107D40` (`[9]`): P2 Standby Partner A pointer<br>• `$107D44` (`[10]`): P2 Standby Partner B pointer<br>• `$107D48` (`[11]`): P2 Striker/Helper pointer<br>• **`$107D4C`–`$107D58` (`[12..15]`): P2 Active `"BULLET S"` Projectile pointers (4 slots)** |
| **`$107D60`** | `-$02A0` | `1` B (`u8`) | Flag | Match active / combat-live flag (`!= 0` during live round gameplay). |
| **`$107D62`** | `-$029E` | `2` B (`u16`) | BCD / Word | Match countdown timer. |
| **`$107D7A`–`$107D81`** | `-$0286` | `8` B | Input Struct | **P1 Live Input Descriptor** (returned by `jsr $027330` in `A0` when `+$1C & 5 != 0`):<br>• `+$00` (`$107D7A`, `u8`): P1 raw held hardware inputs (`bit 0=UP, 1=DOWN, 2=LEFT, 3=RIGHT, 4=A, 5=B, 6=C, 7=D`)<br>• `+$01` (`$107D7B`, `u8`): P1 raw newly-pressed edges<br>• `+$04` (`$107D7E`, `u8`): **P1 Facing-Normalized Held Inputs** (`bit 0=UP, 1=DOWN, 2=BACK, 3=FWD, 4=A, 5=B, 6=C, 7=D`)<br>• `+$05` (`$107D7F`, `u8`): **P1 Facing-Normalized Newly-Pressed Edges** (same bit layout) |
| **`$107D82`–`$107D89`** | `-$027E` | `8` B | Input Struct | **P2 Live Input Descriptor** (returned by `jsr $027330` in `A0` when `+$1C & 5 == 0`):<br>• `+$00`/`+$01` (`$107D82`/`$107D83`): P2 raw held / edge inputs<br>• `+$04`/`+$05` (`$107D86`/`$107D87`): **P2 Facing-Normalized Held / Newly-Pressed Edge Inputs** |
| **`$107D8A`–`$107DCB`** | `-$0276` | `66` B | Ring Buffer | **P1 64-Frame Input History Ring Buffer** (loaded by `$029456` / `$029510` for motion/charge detection):<br>• `+$00` (`$107D8A`, `u16`): Current write cursor (`0`..`63`, incremented mod 64 every frame)<br>• `+$02..+$41` (`$107D8C`–`$107DCB`, `u8[64]`): 64 frames of facing-normalized input bytes (`bits 0..3` = UP/DOWN/BACK/FWD, `bits 4..7` = A/B/C/D) |
| **`$107DCC`–`$107E0D`** | `-$0234` | `66` B | Ring Buffer | **P2 64-Frame Input History Ring Buffer**:<br>• `+$00` (`$107DCC`, `u16`): Current write cursor (`0`..`63`)<br>• `+$02..+$41` (`$107DCE`–`$107E0D`, `u8[64]`): 64 frames of P2 facing-normalized input bytes |
| **`$1087CC` / `$1087CE`** | `+$07CC` | `4` B (`s16[2]`) | World X | Current camera left world-X boundary (`$1087CC`) and right world-X boundary (`$1087CE`); `$0271FC` clamps fighters to `[left + $20, right - $20]`. |
| **`$108D3E`** | `+$0D3E` | `32` B | Palette Table | Active dynamic palette slot allocation table. |
| **`$10A542`–`$10A565`** | `+$2542` | `36` B | Scratch | Global move-script / step-script scratch (`$10A542` = current `A0` bytecode cursor during `$02A600`; `$10A562` = effect ID word for `$0414DE`). |

---

### 3.2 Complete Fighter / Child Object Struct Map (`$300` = 768 Bytes at `A4`)

Every `"FIGHTER "` (`$101080 + n * $300`), `"BULLET S"` projectile, and `"EFFECT S"` child entity shares the following `$300`-byte layout:

| Offset | Size & Type | Field Name | Verified Purpose & Bit Layout |
| :--- | :--- | :--- | :--- |
| **`+0x000`** | `u32` | `handler_pc` | Active 68000 state handler function pointer (or synthetic C hook address `$055200+`) invoked each frame by `$00FE30`. |
| **`+0x004`** | `u16` | `next_obj_off` | 16-bit Work RAM offset (`$10xxxx & $FFFF`) of next object in execution list. |
| **`+0x006`** | `u16` | `prev_obj_off` | 16-bit Work RAM offset of previous object in execution list. |
| **`+0x008`** | `u16` | `priority` | Execution and draw priority key set at `$00FEDE`. |
| **`+0x00A`** | `u8` | `active_child_mask` | Bitmask/counter of active linked projectile/effect children (`$02A8A0`, tested by move-script wait `0x0E`). |
| **`+0x00B`** | `u8` | `obj_flags_b` | Object lifecycle flags (bit 6 = marked for deletion). |
| **`+0x00C`** | `u8` | `phys_contact_flags` | Physics contact bitmask: **bit 1 (`0x02`)** = pushback active; **bit 4 (`0x10`)** = step-move stage edge contact; **bit 5 (`0x20`)** = clamped against stage/camera wall (`$0271FC`); **bit 6 (`0x40`)** = landed on ground (`Y <= 0` in `$02712E`). |
| **`+0x00D`** | `u8` | `render_flags_d` | Sprite render/clipping control bits. |
| **`+0x00E`** | `u8` | `step_ctrl_flags` | **bit 0 (`0x01`)** = step-script init pending (set by `$0272FC`, cleared by `$010734`); **bit 1 (`0x02`)** = animation paused/hitstop; **bit 3 (`0x08`)** = suppress step visual effects (`$010FBC`); **bit 4 (`0x10`)** = freeze physics velocity integration (`$02712E`); **bit 5 (`0x20`)** = ignore step velocity commands (`$01110A`). |
| **`+0x00F`** | `u8` | `facing_flags` | **bit 1 (`0x02`)** = horizontal facing (**`1` = facing right, `0` = facing left**; updated by `$0274C0`); **bit 2 (`0x04`)** = vertical flip. |
| **`+0x010`** | `char[8]` | `tag` | 8-byte ASCII signature: `"FIGHTER "`, `"BULLET S"`, `"EFFECT S"`, `"NZANCTL "`, `"ACTZANZO"`. |
| **`+0x018`** | `u32` | `init_handler_pc` | Initial handler address saved by `$00FEDE`. |
| **`+0x01C`** | `u16` | `owner_team_flags` | Ownership & entity type mask: **bits 0/2 (`0x0005`)** = Player 1 side (`!= 0` is P1, `== 0` is P2; bit 0 = P1 human/main, bit 1 = P2); **bit 4 (`0x0010`)** = `"BULLET S"` projectile; **bit 5 (`0x0020`)** = `"EFFECT S"` effect. |
| **`+0x01E`** | `u16` | `fighter_id` | Fighter slot ID (`0x0000`–`0x0024` original roster; **`0x0030` = Guile / first imported slot**). Low byte `+0x01F` is `u8` fighter ID. |
| **`+0x020`** | `u16` | `state` | Current state ID (`$000`–`$2C4+`, index into `$0704A2[fighter_id]`; or bullet/effect state index into `$079672`/`$079772`). |
| **`+0x022`** | `u16` | `action` | Current step-script action ID (`$000`–`$3FF`, set by `$0272FC`). |
| **`+0x024`** | `s32` (`16.16`) | `pos_x` | World X coordinate in `16.16` fixed point (`+0x024` signed 16-bit integer pixel X; `+0x026` fractional subpixel). |
| **`+0x028`** | `s32` (`16.16`) | `pos_y` | World Y altitude in `16.16` fixed point (**`0x00000000` = ground level; positive = upward into the air**; `+0x028` signed 16-bit integer pixel Y). |
| **`+0x02C`** | `s32` (`16.16`) | `pos_z` | Z depth / layer priority coordinate. |
| **`+0x034`** | `s32` (`16.16`) | `vel_x` | Horizontal velocity (`+` = forward toward facing direction, `-` = backward; integrated into `pos_x` by `$02712E`). |
| **`+0x038`** | `s32` (`16.16`) | `vel_y` | Vertical velocity (`+` = upward, `-` = downward; integrated into `pos_y` by `$027184`). |
| **`+0x03C`** | `s32` (`16.16`) | `acc_x` | Horizontal acceleration added to `vel_x` each frame. |
| **`+0x040`** | `s32` (`16.16`) | `acc_y` | Vertical acceleration (gravity, negative) added to `vel_y` each frame. |
| **`+0x044`** | `u32` | `step_stream_ptr` | Encoded pointer into `$380000` banked step-script stream (`$FFFFFFFF` if invalid). |
| **`+0x048`** | `u16` | `step_base_off` | Base offset of current action's step script. |
| **`+0x04A`** | `u8` | `step_index` | Current 0-based step index within the action stream. |
| **`+0x04B`** | `u8` | `step_loop_count` | Loop counter for step sub-loops. |
| **`+0x04C`** | `u8` | `step_restart_idx` | Target step index for `END_RESTART` (`$40`). |
| **`+0x04D`** | `u8` | `step_tick` | Current elapsed frame count (`0`..`step_duration - 1`) within the active step. |
| **`+0x04E`** | `u8` | `step_duration` | Total duration in frames of the active step. |
| **`+0x04F`** | `u8` | `step_layer_mask` | Active sprite layer & box presence bitmask (`bits 7..5` = layers 1..3; `bits 3..0` = boxes 1..4). |
| **`+0x050`** | `u8[4]` | `step_flags` | 4-byte step header flags (`+0x50` **bits 3–5 `$38` = elemental burn class**: `0` = normal, `1` = red fire, `2` = blue fire, `3` = Ash green fire, `4` = electric, `5` = dark; must be `0` in neutral steps!). |
| **`+0x054`** | `u8` | `step_ctrl_a` | Termination policy byte (`bit 7 $80` = `END_HOLD`, `bit 6 $40` = `END_RESTART`). |
| **`+0x055`** | `u8` | `step_ctrl_b` | Step command byte (`bit 7` = sound present; `bits 5..0` = `$010EBC` step command ID `0x00`..`0x26`). |
| **`+0x060`** | `u32` | `frame_block_ptr` | Pointer to the fighter's frame/pose table in the `$200000` banked window (`+0x5C` holds bank index). |
| **`+0x064`** | `u8[14]` | `layer1_pose` | Layer 1 decoded pose descriptor (`+0x64` frame word, `+0x6A` `s16` X offset, `+0x6C` `s16` Y offset). |
| **`+0x072`** | `u8[14]` | `layer2_pose` | Layer 2 decoded pose descriptor (`+0x72` frame word, `+0x78` `s16` X offset, `+0x7A` `s16` Y offset). |
| **`+0x080`** | `u8[14]` | `layer3_pose` | Layer 3 decoded pose descriptor (`+0x80` frame word). |
| **`+0x090`** | `u8` | `pal_base` | Base palette slot index. |
| **`+0x091`** | `u8` | `pal_hit_burn` | Victim elemental burn palette override (`$7B` red fire, `$7C` blue fire, `$7D` Ash green fire). |
| **`+0x092`** | `u8` | `pal_self_tint` | Self aura/mode palette tint override (`$0E` during Ash's Sans-Culotte mode `+$DD == 1`). |
| **`+0x093`** | `u8` | `sprite_prio` | Sprite Z-order draw priority (`$02A8A0` offsets child priority by `±2`). |
| **`+0x098`** | `s32` (`16.16`) | `damp_x` | Horizontal velocity damping multiplier per frame (`$00010000` = `1.0`, no damping). |
| **`+0x09C`** | `s32` (`16.16`) | `damp_y` | Vertical velocity damping multiplier per frame (`$00010000` = `1.0`, no damping). |
| **`+0x0A0`** | `u8[6]` | `box_guard_throw` | Collision Box 0 (Guard / Throw / Special box: `flag, x_center, y_center, half_w, half_h, attr`). |
| **`+0x0A6`** | `u8[6]` | `box_hurt_head` | Collision Box 1 (Upper / Head Hurtbox). |
| **`+0x0AC`** | `u8[6]` | `box_hurt_body` | Collision Box 2 (Lower / Body Hurtbox). |
| **`+0x0B2`** | `u8[6]` | `box_attack` | Collision Box 3 (Active Attack Hitbox). |
| **`+0x0B8`** | `u8[6]` | `box_push` | Physics body Pushbox (selected each frame by `$027A1C` from cached `action $3FF` boxes at `+0x100..+0x117`). |
| **`+0x0CC`** | `u8` | `hit_contact_flags` | Attack contact status bitmask: **bit 7 (`0x80`)** = attack connected (hit or guarded); **bit 6 (`0x40`)** = opponent guarded the attack; **bit 5 (`0x20`)** = counter-hit / clean hit. |
| **`+0x0CD`** | `u8` | `hit_confirm_flags` | Secondary contact/clash result flags (tested by move-script branch conditions). |
| **`+0x0CE`** | `u8` | `hitstop_timer` | Remaining hitstop freeze frames on this entity. |
| **`+0x0D0`** | `u16` | `attacker_obj_off` | 16-bit Work RAM offset (`$10xxxx & $FFFF`) of the entity that last hit this fighter. |
| **`+0x0D4`** | `u8` | `state_flags_d4` | State transition / cancel flags (bit 1 = state just transitioned; bit 4 = free-cancel active). |
| **`+0x0D7`** | `u8` | `jump_type_flags` | Active jump trajectory bits (`bits 3..5`: normal jump, hop, hyper hop, super jump; read by `$025BDC`). |
| **`+0x0D8`** | `u8` | `combat_flags_d8` | Combat status flags (bit 2 = airborne flag; bit 6 = KO flag set by `$028056`). |
| **`+0x0DA`** | `u8` | `burn_status_da` | Victim burn/flash status flags (set to `$43` by `$040476` on elemental hit). |
| **`+0x0DB`** | `u8` | `vuln_flags_db` | Vulnerability / dizzy-eligibility flags (bit 2 = can take stun). |
| **`+0x0DC`** | `u8` | `cancel_window_dc` | Special / Super cancel window active flags (set from step flags during active/recovery frames). |
| **`+0x0DD`** | `u8` | `special_mode_dd` | Bits 0–2 (`+$DD & 7`) = active character mode index (`0` = normal; `1` = Ash Sans-Culotte mode, switches `$079872` sub-list in `$029482` and flashes `+$92 = $0E` in `$027FB4`); bit 5 = guard meter regen lock. |
| **`+0x0DE`** | `u8` | `move_dir_flags` | Bit 0 = moving backward (`vel_x` sign inverted in `$02712E`); bit 7 = super-cancel flag. |
| **`+0x0E0`** | `u8[8]` | `hit_prop_staging` | Staged 8-byte hit/attack property descriptor from `$0706A2` (`+0xE0` hit ID, `+0xE2` damage/stun index, `+0xE4` guard/hit reaction class). |
| **`+0x100`** | `u8[24]` | `pushbox_cache` | 4 cached 6-byte pushboxes loaded at fighter creation (`$023CE6`) from step 0 of `action $3FF`. |
| **`+0x13E`** | `u16` | `parent_obj_off` | 16-bit Work RAM offset (`$10xxxx & $FFFF`) of parent/owner fighter object (set by `$00FEDE` / `$02A0A2`). |
| **`+0x140`** | `u16` | `wanted_state` | Next state ID written by `$02732A` and command decoder `$029436`/`$0295A8`. |
| **`+0x142`** | `u16` | `prev_state` | Previous state ID saved by `$026A3C`. |
| **`+0x144`** | `u32` | `move_script_ptr` | Active move-script bytecode pointer in fixed ROM (selected by `$02A5B2` from `$07DC28`). |
| **`+0x150`** | `u16` | `script_timer` | Move-script wait countdown / loop counter (`subq.w #1, (+$150, A4)` in wait mode `0x05`). |
| **`+0x152`** | `u16` | `script_travel` | Accumulated travel distance / phase counter in move scripts. |
| **`+0x154`** | `u8` | `script_phase` | Move-script internal sub-state counter. |
| **`+0x155`** | `u8` | `script_wait_kind` | Active move-script wait condition index (`0x00`..`0x1B`, dispatched via `$02ADE8`). |
| **`+0x156`** | `u8` | `script_wait_arg` | Target step / frame / counter threshold for `script_wait_kind`. |
| **`+0x172`** | `u16` | `power_gain_pend` | Pending power meter increment to award on hit/move startup (`$0283D8`). |
| **`+0x176`** | `s16` | `child_rel_x` | Child object initial X spawn offset (`D2.w` saved by `$02A010`). |
| **`+0x178`** | `s16` / `u16` | `child_rel_y` / `mode_timer` | For child objects: Y spawn offset (`D3.w`); for fighters: custom mode countdown timer (e.g., 600 frames in `$027F08`). |
| **`+0x17A`** | `s16` | `pushback_dx` | Accumulated horizontal pushback displacement applied by `$027088`. |
| **`+0x17C`** | `u8` | `child_slot_tag` | Child projectile/effect group tag (`(D4 >> 8) & $0F` set by `$02A8A0`). |

---

### 3.3 Complete NEO-PVC RAM Map (`$2FE000`–`$2FFFFF`)

The Neo Geo PVC protection/mapper chip maps 8 KB at `$2FE000`–`$2FFFFF` (`src/bus.c` `g_pvc[0x2000]`). KOF 2003 stores all team power gauges, round state flags, and per-character health/guard/stun vitals in `$2FE800`–`$2FEFFF` (accessed via helpers `jsr $027348` for self `A1`/`A2` and `jsr $0273CC` for opponent `A1`/`A2`), and uses `$2FFFE0`–`$2FFFF3` for hardware color-unpack and `$200000` P-ROM bankswitching:

#### 1. Team Header Blocks: P1 at `$2FE800`, P2 at `$2FEC00` (Loaded into `A1` by `$027348`)

| Offset from `A1` | P1 Address | P2 Address | Type | Verified Field Meaning |
| :--- | :--- | :--- | :--- | :--- |
| **`+0x00`** | `$2FE800` | `$2FEC00` | `u16` | **Power Gauge Sub-Value** (`0x0000`–`0x47FF`; each full stock is **`0x4800` = 18,432 units** in `$028472`). |
| **`+0x02`** | `$2FE802` | `$2FEC02` | `u16` | Power gain base unit (`0x0200`, written by `$0283B6`). |
| **`+0x04`** | `$2FE804` | `$2FEC04` | `u8` | **Power Stock Count (`0`..`5`):** Max cap is `3` stocks with 3 alive members, `4` stocks after 1 KO, `5` stocks after 2 KOs (`$028492`). Spent by `$028506` (`sub.b D0, (+$04, A1)`). |
| **`+0x0D`** | `$2FE80D` | `$2FEC0D` | `u8` | Bit 0 = round KO/damage lock flag (`$028104`). |
| **`+0x0E`** | `$2FE80E` | `$2FEC0E` | `u8` | Bit 0 = round time-over / end lock flag (`$028104`). |
| **`+0x0F`** | `$2FE80F` | `$2FEC0F` | `u8` | **Current Combo Hit Counter** (incremented on each hit by `addq.b #1, (+$0F, A1)` at `$02854A`). |
| **`+0x10`** | `$2FE810` | `$2FEC10` | `u8` | Team alert bitmask: **bit 0 (`0x01`)** = active fighter stunned (`$028318`); **bit 1 (`0x02`)** = active fighter KO'd (`$028074`). |
| **`+0x11`** | `$2FE811` | `$2FEC11` | `u8` | Bit 0 = stock-cap decay active (`$02835E`). |
| **`+0x12`** | `$2FE812` | `$2FEC12` | `u16` | Stock-cap decay countdown timer (`0x00F0` = 240 frames). |
| **`+0x44`** | `$2FE844` | `$2FEC44` | `u8` | Cached HUD stock count (`$028398`). |

#### 2. Per-Member Vitals Blocks (Loaded into `A2` by `$027348` via Table `$0273AC` / `$0273BC`)
- **P1 Team Members 0, 1, 2:** **`$2FE900`**, **`$2FEA00`**, **`$2FEB00`** (`$100`-byte stride).
- **P2 Team Members 0, 1, 2:** **`$2FED00`**, **`$2FEE00`**, **`$2FEF00`** (`$100`-byte stride).

| Offset from `A2` | P1 Member 0 | P2 Member 0 | Type | Verified Field Meaning |
| :--- | :--- | :--- | :--- | :--- |
| **`+0x00`** | `$2FE900` | `$2FED00` | `u8` | **Vitals Status Flags:** **bit 5 (`0x20`)** = **Guard Crushed / Guard Broken** (set by `$028314` when `+$24 < 0` while blocking, triggers State `$0D4` at `$03CA72`, cleared on exit by `$026C9E`); **bit 6 (`0x40`)** = **Dizzy / Stunned** (set by `$028292` when `+$20 < 0` on clean hit, triggers State `$0D8` -> `$0D9` at `$03CA6A`, cleared on exit by `$026C6A`); **bit 7 (`0x80`)** = KO'd / Defeated (`$028052`, counted by `$028202`). |
| **`+0x1C`** | `$2FE91C` | `$2FED1C` | `s16` | **Current HP / Life** (`0x0070` = 112 full health for normal team member; `0x0150` = 336 for solo boss; `0x0000` = KO; clamped by `$0280DC`). |
| **`+0x1E`** | `$2FE91E` | `$2FED1E` | `s16` | **Pending HP Delta** (negative = damage to subtract, positive = red-health recovery; applied to `+$1C` and zeroed each frame by `$028012`). |
| **`+0x20`** | `$2FE920` | `$2FED20` | `s16` | **Current Stun / Dizzy Meter** (`0x0070` = 112 full, low byte `$2FE921`; `< 0` clamps to `0` and sets bit 6 of `+$00` in `$028268`). |
| **`+0x22`** | `$2FE922` | `$2FED22` | `s16` | **Pending Stun / Dizzy Delta** (written by `$028D44` from tables `$72262`/`$72BA2` -> `+$E3`/`+$E4` scaled by `+$2E`; applied to `+$20` and zeroed each frame by `$028268`). |
| **`+0x24`** | `$2FE924` | `$2FED24` | `s16` | **Current Guard Crush / Guard Break Meter** (`0x0070` = 112 full; drained only when blocking `btst #2, (+$DB, A4)`; `< 0` clamps to `0`, sets bit 5 of `+$00` and bit 0 of `($10, A1)` in `$0282D2`). |
| **`+0x26`** | `$2FE926` | `$2FED26` | `s16` | **Pending Guard Crush Delta** (written by `$028CF0` from table `$73E22` -> `+$E6` when blocking; applied to `+$24` and zeroed each frame by `$0282D2`). |
| **`+0x28`** | `$2FE928` | `$2FED28` | `u8` | Stun holdoff / dizzy duration timer (`0xF0` = 240 frames set by `$026C78`, loaded into `(+$15C, A4)` in State `$0D9` at `$03FF12`). |
| **`+0x29`** | `$2FE929` | `$2FED29` | `u8` | Stun regeneration interval timer (reloaded from `+$36`, adds `+$37` to `+$20` up to `$0070` in `$028298`). |
| **`+0x2A`** | `$2FE92A` | `$2FED2A` | `u8` | Guard Crush regeneration interval timer (reloaded from `+$38`, adds `+$39` to `+$24` up to `$0070` in `$028320`). |
| **`+0x2D..+0x2F`** | `$2FE92D` | `$2FED2D` | `u8[3]` | Per-fighter defence scaling factors loaded from `$77A22`/`$77AB6` at `$027E04`: `+$2D` life damage factor, `+$2E` stun damage factor, `+$2F` power/guard factor. |
| **`+0x36` / `+0x37`** | `$2FE936` | `$2FED36` | `u8[2]` | Stun regen period (`+$36`) and step amount (`+$37`), loaded from `$77AB6`. |
| **`+0x38` / `+0x39`** | `$2FE938` | `$2FED38` | `u8[2]` | Guard Crush regen period (`+$38`) and step amount (`+$39`), loaded from `$77A22`. |

#### 4. How Power Gauges and Stocks Are Charged (`$0283A4`, `$0283F4`, `$028442`, `$028492`)
1. **Accumulator & Stock Rollover (`$028442`):**
   - Each team's power bar has two fields in its NEO-PVC header (`$2FE800` for P1, `$2FEC00` for P2):
     - **`+$00` (`u16` sub-value):** Accumulates from `0x0000` up to **`0x4800` (`18,432` units = 1 full Power Stock)**.
     - **`+$04` (`u8` stock count):** Integer number of stored Power Stocks (`0` to `D3` max cap).
   - When `jsr $028442` is called with an increment `D0.w` for fighter `A4` (and team header `A1`):
     - **Custom-Mode Suppression (`$028446`):** If `(+$DD, A4) & 7` is non-zero and not `7` (for example, during Ash's Sans-Culotte mode `+$DD & 7 == 1`), `$028442` returns immediately with **zero meter gain**!
     - Otherwise, it halves `D0.w` (`lsr.w #1, D0` at `$02845A`), calls `$028492` to determine the team's current maximum stock cap `D3` (**`3` stocks** with 3 alive members, **`4` stocks** after 1 teammate is KO'd, **`5` stocks** after 2 teammates are KO'd), and if `stocks < D3`, adds `D0.w` to `(+$00, A1)`.
     - Whenever `(+$00, A1) >= 0x4800` (`$028472`), it resets `(+$00, A1) = 0x0000` and increments `(+$04, A1)` by `1` (up to `D3`).
2. **Three Sources of Power Gauge Charging:**
   - **On Move Startup / Whiff:** Move scripts or attack initialization stage a power increment in `(+$172, A4)` and call `$028442`.
   - **On Attack Contact (`$0283A4` clean hit / `$0283F4` guarded hit):**
     - **Defender gain:** Writes base unit `0x0200` to `(+$02, A1_defender)` and calls `$028442` (`0x0200 >> 1 = 0x0100` added to defender's `$2FE800`/`$2FEC00`).
     - **Attacker gain:** Reads the attack's staged power value `D0.w = (+$172, A3_attacker)` (whose high byte comes from per-fighter 64-byte table **`$075C22[ID][attack_row]`** at `$028C9A`) and calls `$028442` for the attacker's team (`(+$172, A3) >> 1` added to attacker's `$2FE800`/`$2FEC00`).
   - **Taunt Drain (`$025958`, State `$003`):** Calls `$028442` with a negative delta (`-$0E00`) against the opponent's power gauge.

#### 3. NEO-PVC Hardware Registers (`$2FF000`–`$2FFFFF`, Handled in `src/bus.c`)
- **`$2FFFE0`–`$2FFFEF`:** Packed 16-bit palette color unpack/pack registers (`pvc_unpack` / `pvc_pack` in `src/bus.c`).
- **`$2FFFF0`–`$2FFFF3`:** 24-bit P-ROM bank offset register for the `$200000`–`$2FDFFF` sliding window (`bank_base = ((g_pvc[0x1FF2] << 16) | (g_pvc[0x1FF0] & 0xF000)) + 0x100000`).

---

### 3.4 Proposed Tracked C Header & Hook Layout in `src/`

Because `src/kof2003_ram.h`, `src/kof2003_hooks.h`, and `src/kof2003_hooks.c` contain only memory addresses, struct offset constants, and our own clean-room C gameplay logic (zero ROM bytes), they can be **tracked directly in git under `src/`** in full compliance with `AGENTS.md`:

#### 1. `src/kof2003_ram.h` (Tracked Engine & RAM Interface Header)
```c
#ifndef KOF2003_RAM_H
#define KOF2003_RAM_H

#include <stdint.h>
#include "neogeorecomp/neogeo.h"

/* Global Work RAM ($100000..$10FFFF, A5 = $108000) */
#define KOF_WRAM_BASE               0x100000u
#define KOF_A5_BASE                 0x108000u
#define KOF_FIGHTER_P1_SLOT0        0x101080u
#define KOF_FIGHTER_P2_SLOT0_3V3    0x101C80u /* Always prefer KOF_WRAM_ACTIVE_OBJ_PTRS[8] ($107D3C) */
#define KOF_OBJ_STRIDE              0x000300u

#define KOF_WRAM_P1_TEAM_IDS        0x107D12u /* u8[3] */
#define KOF_WRAM_P2_TEAM_IDS        0x107D15u /* u8[3] */
#define KOF_WRAM_P1_LEADER_IDX      0x107D18u /* u8 */
#define KOF_WRAM_P2_LEADER_IDX      0x107D19u /* u8 */
#define KOF_WRAM_P1_ACTIVE_IDX      0x107D1Au /* u8 */
#define KOF_WRAM_P2_ACTIVE_IDX      0x107D1Bu /* u8 */
#define KOF_WRAM_ACTIVE_OBJ_PTRS    0x107D1Cu /* u32[16]: [0]=P1, [4..7]=P1 bullets, [8]=P2, [12..15]=P2 bullets */
#define KOF_WRAM_ROUND_LIVE_FLAG    0x107D60u /* u8 */
#define KOF_WRAM_MATCH_TIMER        0x107D62u /* u16 */

#define KOF_WRAM_P1_INPUT_DESC      0x107D7Au /* +4 = norm held, +5 = norm edge */
#define KOF_WRAM_P2_INPUT_DESC      0x107D82u /* +4 = norm held, +5 = norm edge */
#define KOF_WRAM_P1_INPUT_RING      0x107D8Au /* u16 cursor + u8[64] history */
#define KOF_WRAM_P2_INPUT_RING      0x107DCCu /* u16 cursor + u8[64] history */
#define KOF_WRAM_CAM_LEFT_X         0x1087CCu /* s16 */
#define KOF_WRAM_CAM_RIGHT_X        0x1087CEu /* s16 */

/* Normalized Input Bits (+4 held / +5 edge in INPUT_DESC, and INPUT_RING bytes) */
#define KOF_IN_UP                   0x01u
#define KOF_IN_DOWN                 0x02u
#define KOF_IN_BACK                 0x04u
#define KOF_IN_FWD                  0x08u
#define KOF_IN_A                    0x10u
#define KOF_IN_B                    0x20u
#define KOF_IN_C                    0x40u
#define KOF_IN_D                    0x80u

/* Fighter / Child Object Offsets (relative to A4 = cpu.a[4]) */
#define KOF_OBJ_HANDLER_PC          0x000u /* u32 */
#define KOF_OBJ_ACTIVE_CHILD_MASK   0x00Au /* u8  */
#define KOF_OBJ_PHYS_CONTACT_FLAGS  0x00Cu /* u8: bit 5=wall, bit 6=landed */
#define KOF_OBJ_STEP_CTRL_FLAGS     0x00Eu /* u8: bit 0=init, bit 4=freeze_phys, bit 5=ignore_step_vel */
#define KOF_OBJ_FACING_FLAGS        0x00Fu /* u8: bit 1=facing_right (0x02) */
#define KOF_OBJ_TAG                 0x010u /* char[8] */
#define KOF_OBJ_TEAM_FLAGS          0x01Cu /* u16: mask 0x0005 != 0 -> P1; 0x0010 -> bullet; 0x0020 -> effect */
#define KOF_OBJ_FIGHTER_ID          0x01Eu /* u16 (low byte +0x01F = u8 ID) */
#define KOF_OBJ_STATE               0x020u /* u16 */
#define KOF_OBJ_ACTION              0x022u /* u16 */
#define KOF_OBJ_POS_X               0x024u /* s32 (16.16) */
#define KOF_OBJ_POS_Y               0x028u /* s32 (16.16, 0=ground, + = up) */
#define KOF_OBJ_VEL_X               0x034u /* s32 (16.16, + = forward) */
#define KOF_OBJ_VEL_Y               0x038u /* s32 (16.16, + = up) */
#define KOF_OBJ_ACC_X               0x03Cu /* s32 (16.16) */
#define KOF_OBJ_ACC_Y               0x040u /* s32 (16.16, - = gravity) */
#define KOF_OBJ_STEP_INDEX          0x04Au /* u8  */
#define KOF_OBJ_STEP_TICK           0x04Du /* u8  */
#define KOF_OBJ_STEP_DURATION       0x04Eu /* u8  */
#define KOF_OBJ_STEP_FLAGS          0x050u /* u8[4] */
#define KOF_OBJ_PAL_HIT_BURN        0x091u /* u8  */
#define KOF_OBJ_PAL_SELF_TINT       0x092u /* u8  */
#define KOF_OBJ_DAMP_X              0x098u /* s32 (16.16, 0x10000 = 1.0) */
#define KOF_OBJ_DAMP_Y              0x09Cu /* s32 (16.16, 0x10000 = 1.0) */
#define KOF_OBJ_BOX_GUARD_THROW     0x0A0u /* u8[6] */
#define KOF_OBJ_BOX_HURT_HEAD       0x0A6u /* u8[6] */
#define KOF_OBJ_BOX_HURT_BODY       0x0ACu /* u8[6] */
#define KOF_OBJ_BOX_ATTACK          0x0B2u /* u8[6] */
#define KOF_OBJ_BOX_PUSH            0x0B8u /* u8[6] */
#define KOF_OBJ_HIT_CONTACT_FLAGS   0x0CCu /* u8: bit 7=contact, bit 6=guarded */
#define KOF_OBJ_HITSTOP_TIMER       0x0CEu /* u8  */
#define KOF_OBJ_STATE_FLAGS_D4      0x0D4u /* u8  */
#define KOF_OBJ_CANCEL_WINDOW_DC    0x0DCu /* u8  */
#define KOF_OBJ_SPECIAL_MODE_DD     0x0DDu /* u8  */
#define KOF_OBJ_HIT_PROP_STAGING    0x0E0u /* u8[8] */
#define KOF_OBJ_PARENT_OFFSET       0x13Eu /* u16 */
#define KOF_OBJ_WANTED_STATE        0x140u /* u16 */
#define KOF_OBJ_PREV_STATE          0x142u /* u16 */
#define KOF_OBJ_MOVE_SCRIPT_PTR     0x144u /* u32 */
#define KOF_OBJ_SCRIPT_TIMER        0x150u /* u16 */
#define KOF_OBJ_SCRIPT_TRAVEL       0x152u /* u16 */

/* NEO-PVC RAM Vitals ($2FE800..$2FEFFF) */
#define KOF_PVC_P1_TEAM_HDR         0x2FE800u /* +0x00=gauge(u16), +0x04=stocks(u8), +0x0F=combo(u8) */
#define KOF_PVC_P2_TEAM_HDR         0x2FEC00u
#define KOF_PVC_P1_MEMBER_BASE      0x2FE900u /* + idx * 0x100 */
#define KOF_PVC_P2_MEMBER_BASE      0x2FED00u /* + idx * 0x100 */
#define KOF_PVC_MEM_FLAGS           0x00u     /* u8: bit 5=guard_crush, bit 6=dizzy/stun, bit 7=KO */
#define KOF_PVC_MEM_HP              0x1Cu     /* s16 (max 0x0070) */
#define KOF_PVC_MEM_HP_DELTA        0x1Eu     /* s16 */
#define KOF_PVC_MEM_STUN            0x20u     /* s16 (max 0x0070, low byte $2FE921) */
#define KOF_PVC_MEM_STUN_DELTA      0x22u     /* s16 */
#define KOF_PVC_MEM_GUARD           0x24u     /* s16 (max 0x0070, drained while blocking) */
#define KOF_PVC_MEM_GUARD_DELTA     0x26u     /* s16 */

#endif /* KOF2003_RAM_H */
```

#### 2. `src/kof2003_hooks.h` (Tracked Native C Hook Interface & Engine Bridge Wrappers)
```c
#ifndef KOF2003_HOOKS_H
#define KOF2003_HOOKS_H

#include <stdint.h>
#include "neogeorecomp/recomp.h"
#include "kof2003_ram.h"

/* Fixed-ROM Synthetic Hook Allocation for Imported Slot $30 ($055200..$0553FE) */
#define KOF_SLOT30_STATE_TABLE_ROM  0x054600u /* 721 * 4B = 2,884B ($054600..$055143) */
#define KOF_SLOT30_BULLET_TABLE_ROM 0x055144u /* 16 * 4B  = 64B    ($055144..$055183) */
#define KOF_SLOT30_EFFECT_TABLE_ROM 0x055184u /* 16 * 4B  = 64B    ($055184..$0551C3) */
#define KOF_SLOT30_CMD_TABLE_ROM    0x0551C4u /* 60B               ($0551C4..$0551FF) */
#define KOF_SLOT30_HOOK_BASE_ROM    0x055200u /* 256 * 2B = 512B   ($055200..$0553FF) */

#define KOF_SLOT30_HOOK_STATE(st)   (KOF_SLOT30_HOOK_BASE_ROM + (((uint32_t)(st) - 0x70u) * 2u))
#define KOF_SLOT30_HOOK_TAIL(st)    (0x0552A0u + (((uint32_t)(st) - 0x2C5u) * 2u))
#define KOF_SLOT30_HOOK_BULLET(bst) (0x0552E0u + ((uint32_t)(bst) * 2u))
#define KOF_SLOT30_HOOK_EFFECT(est) (0x055300u + ((uint32_t)(est) * 2u))

/* Recompiled KOF 2003 68000 Shared Engine Helpers */
extern void fn_0106d8(void); /* is_step_script_finished -> D0.w (-1 if done) */
extern void fn_016a70(void); /* request_sound (D0.w = sound ID) */
extern void fn_026a3c(void); /* commit_state_transition (D0.w = new state) */
extern void fn_026f50(void); /* shared_frame_epilogue (step + physics + draw + hitboxes) */
extern void fn_02712e(void); /* physics_mover_integrate */
extern void fn_0272fc(void); /* init_action_step_script (D0.w = action ID) */
extern void fn_02732a(void); /* set_wanted_state (D0.w = target state) */
extern void fn_027408(void); /* load_self_leader_into_A3 */
extern void fn_027420(void); /* load_opponent_into_A3 */
extern void fn_0274c0(void); /* update_facing_to_opponent (A3 = opponent) */
extern void fn_028506(void); /* spend_power_stocks (D0.b = stocks -> D0.w = -1 on success) */
extern void fn_02a0a2(void); /* spawn_bullet_child (A0=handler, D0.w=prio, D2.w=dx, D3.w=dy -> A1, D1.w) */
extern void fn_02a1ae(void); /* despawn_bullet_self (A4 = bullet object) */
extern void fn_02a1e4(void); /* bullet_check_hit_or_clash (A4 = bullet object) */
extern void fn_02a1f6(void); /* bullet_frame_epilogue (A4 = bullet object) */

void kof2003_register_native_hooks(ng_func_t *s_tab_fixed);
int  kof2003_is_native_hook_pc(uint32_t pc);

#endif /* KOF2003_HOOKS_H */
```

---

## Goal 4 — Text, Alphabets, Name Plates, Win Quotes, and Portraits Across All Screens

To allow natural text authoring (`"HUGO"`, `"GUILE"`, win quotes in English/Portuguese) and clean visual integration without borrowing another fighter's identity via `$053100`, KOF 2003's text and portrait pipelines across the **Character Select / Order Select Screen**, **In-Fight HUD**, and **Victory Screen** are mapped below.

### 4.1 The Three Name Plates & Complete Cut-Glyph Alphabet (`A`–`Z`, `'`)

KOF 2003 renders a fighter's name plate in three places:

| Screen / Location | Layer & ROM Source | Table / Directory & Indexing by Fighter `ID` | Format & Dimensions |
| :--- | :--- | :--- | :--- |
| **1. In-Fight HUD (Below Lifebar)** | **Fix Layer (`271-s1.s1`)**, pages `$B00` (P1 left-aligned, 6 px margin, attr `$2B00`) and `$C00` (P2 right-aligned, 6 px margin, attr `$2C00`), fix palette `2`. | **`$06E9D0`** (`2 * ID`, 2 bytes per ID -> plate code `$00, $02, ..., $4C`; `$4E+` for imported slots). Screen X position at **`$06EA50[code]`** (`$1F8AC`); tile-code string (`len_byte + tile_codes[]`) at **`$06EA9E + word[$06EA9E + code]`** (`$1ED44`). | 2 to 7 `8×8` fix tiles wide × 1 tile (`8` px) tall (`POSITION_BY_TILES = {2: $7487, 3: $7467, 4: $7447, 5: $7427, 6: $7407, 7: $73E7}`). Free fix tile codes start at **`$B6`–`$FF`** (74 free tiles per page). |
| **2. Character Select Screen (Under Large Portrait)** | **Sprite C-ROM (`Group $2C`)**, frame dir `file $2D5A92`, step dir `file $629A14`. | **`action = ID + $1B`** (`$1B`–`$3F` for IDs `$00`–`$24`; routed via `$009042` / `$053100`). | `7 × 1` `16×16` sprite tiles (`112×16` px), Format `1` or `8`, palette offset **`$13`** (tiles `$7CBE9`–`$7CC98`, or Added Space `$80000+`). |
| **3. Victory Screen (`"NAME    "` Banner)** | **Sprite C-ROM (`Group $2B`)**, frame dir `file $2D3C4E`, step dir `file $62932C`. | **`action = ID + $00`** (`$00`–`$24` for IDs `$00`–`$24`, plus `$25` = `"TIZOC"` when region `(-$7A5, A5) != 0` at `$00E820`; spawned at `$00E6DE` -> `$00E81A`). | `7 × 1` `16×16` sprite tiles (`112×16` px), Format `1` or `10`, palette offset **`$10`** (tiles `$7B312`–`$7B3C4`, or Added Space `$80000+`). |

#### Natural String-to-Name-Plate Alphabet Table (Verified via `name_plate.letters()`)
All 38 original name plates (`codes $00`–`$4A`, whose plain-ASCII reference table lives in fixed ROM at **`$06AB3C`**, 38 records × 14 bytes) split cleanly at outline-only vertical columns (`color 0` or `OUTLINE = 10`) into individual letter glyphs (`len(cuts) == len(name)`):

| Letter | `(Plate Code, Letter Index)` Source | Glyph Width (px) | Alternate Source |
| :--- | :--- | :--- | :--- |
| **`A`** | `(0x00, 0)` (`ASH`[0]) | `7` px | `(0x18, 4)` (`LEONA`[4]) |
| **`B`** | `(0x20, 0)` (`BILLY`[0]) | `7` px | `(0x0E, 2)` (`ROBERT`[2]) |
| **`C`** | `(0x14, 0)` (`CHANG`[0]) | `7` px | `(0x1C, 0)` (`CLARK`[0]) |
| **`D`** | `(0x02, 0)` (`DUOLON`[0]) | `7` px | `(0x2E, 0)` (`DAIMON`[0]) |
| **`E`** | `(0x18, 1)` (`LEONA`[1]) | `7` px | `(0x04, 2)` (`SHEN`[2]) |
| **`F`** | `(0x0A, 3)` (`GRIFFON`[3]) | `7` px | `(0x1A, 3)` (`RALF`[3]) |
| **`G`** | `(0x1E, 0)` (`GATO`[0]) | `7` px | `(0x24, 3)` (`KING`[3]) |
| **`H`** | `(0x00, 2)` (`ASH`[2]) | `7` px | `(0x04, 1)` (`SHEN`[1]) |
| **`I`** | `(0x10, 3)` (`YURI`[3]) | `4` px | `(0x12, 1)` (`KIM`[1]) |
| **`J`** | `(0x08, 0)` (`JOE`[0]) | `7` px | `(0x16, 0)` (`JHUN`[0]) |
| **`K`** | `(0x12, 0)` (`KIM`[0]) | `7` px | `(0x3C, 0)` (`KYO`[0]) |
| **`L`** | `(0x18, 0)` (`LEONA`[0]) | `7` px | `(0x02, 3)` (`DUOLON`[3]) |
| **`M`** | `(0x26, 0)` (`MAI`[0]) | `8` px | `(0x12, 2)` (`KIM`[2]) |
| **`N`** | `(0x18, 3)` (`LEONA`[3]) | `7` px | `(0x02, 5)` (`DUOLON`[5]) |
| **`O`** | `(0x02, 2)` (`DUOLON`[2]) | `7` px | `(0x18, 2)` (`LEONA`[2]) |
| **`P`** | `(0x3A, 3)` (`WHIP`[3]) | `7` px | — |
| **`Q`** | Synthesized from `O` `(0x02, 2)` + bottom-right tail pixel | `7` px | — |
| **`R`** | `(0x0C, 0)` (`RYO`[0]) | `7` px | `(0x10, 2)` (`YURI`[2]) |
| **`S`** | `(0x00, 1)` (`ASH`[1]) | `7` px | `(0x04, 0)` (`SHEN`[0]) |
| **`T`** | `(0x06, 0)` (`TERRY`[0]) | `8` px | `(0x1E, 2)` (`GATO`[2]) |
| **`U`** | `(0x02, 1)` (`DUOLON`[1]) | `7` px | `(0x10, 1)` (`YURI`[1]) |
| **`V`** | Synthesized from `U` `(0x02, 1)` with bottom-center apex | `7` px | — |
| **`W`** | `(0x3A, 0)` (`WHIP`[0]) | `8` px | — |
| **`X`** | `(0x38, 2)` (`MAXIMA`[2]) | `7` px | — |
| **`Y`** | `(0x10, 0)` (`YURI`[0]) | `7` px | `(0x3C, 1)` (`KYO`[1]) |
| **`Z`** | `(0x4A, 2)` (`TIZOC`[2]) | `7` px | `(0x22, 4)` (`YAMAZAKI`[4]) |
| **`'`** | `(0x36, 1)` (`K'`[1]) | `3` px | — |

With this dictionary mapping `'A'..'Z'` and `"'"` directly to `(plate_code, letter_index)`, typing any string such as `"HUGO"` (`[(0x00, 2), (0x02, 1), (0x1E, 0), (0x02, 2)]`) or `"GUILE"` automatically composes the exact KOF 2003 outlined plate pixels!

---

### 4.2 Victory Screen Win Quotes & Natural ASCII Text Encoding (`file $129EA0` / `far $829EA0`)

On the Victory Screen (`$00E396`–`$00E4DC`):
1. **Quote Selection (`$00E432`–`$00E44A` and `$00E8F2`–`$00E92A`):**
   - Each fighter ID has **8 win quote slots (`quote_idx = 0..7`, 8 signed 16-bit word offsets = 16 bytes per fighter)**.
   - Subroutine `$00E8F2` indexes the opponent-match table at **`$06BDC0`** (`word` offset per winner ID -> pairs of `(quote_idx, opponent_id)` terminated by `$FF`):
     - If the defeated opponent `(+$148, A4)` matches an entry in `$06BDC0[winner_id]`, it selects that **character-specific win quote (`quote_idx = 4..7`)**.
     - Otherwise, `$00E91C` calls the RNG (`jsr $0104B6`) masked with `3` (`andi.w #3, D0`) to pick one of the **4 generic win quotes (`quote_idx = 0..3`)**.
2. **4-Language Win Quote Directory at `far $829EA0` (`file $129EA0` in `271-pd.bin`):**
   - Indexed by language setting `D0 = (-$7A5, A5) & 3` (`0` = Japanese, `1` = English/USA, `2` = English/Euro, `3` = Spanish/Portuguese):
     - **Language `0` (Japanese, `file $129EB0`, strings at `file $12A100`):** Rendered by `"MESS CHG"` (`$014CB2`) using 16-bit Kanji/Kana tile indices.
     - **Languages `1` & `2` (English, `file $12DF5E`, strings at `file $12E1AE`):** 37 fighters × 16 bytes = `592` (`$250`) bytes of signed word offsets relative to `$12DF5E`, rendered by **`"FIX STR "` (`$01A3FE` -> `$01A432`)** with mode `$9001`, starting VRAM tile coordinate `$0417` (`X=20, Y=23`), palette `$70` (`$7000`).
     - **Language `3` (Spanish / Portuguese, `file $132142`, strings at `file $132392`):** 37 fighters × 16 bytes = `592` (`$250`) bytes of signed word offsets relative to `$132142`, also rendered by **`"FIX STR "` (`$01A3FE`)**.
3. **Natural ASCII Encoding in `"FIX STR "` (`$01A544`–`$01A7A6`, Font Table `$06E0A2`):**
   - For Languages `1`, `2`, and `3`, `"FIX STR "` reads **standard 1-byte ASCII characters (`0x20`–`0x7E`: `' '`, `'!'`, `'"'`, `'A'`–`'Z'`, `'a'`–`'z'`, `'0'`–`'9'`, punctuation)**!
   - At `$01A76C`–`$01A7A6`, each ASCII byte `c` (`0x20`–`0x7E`) indexes the 8-byte-per-character fix-tile glyph table at **`$06E0A2 + (c & 0x7F) * 8`** (which maps each ASCII character to its `1×2` tall `8×16` px Latin font tiles in `271-s1.s1` with palette `$7000`).
   - **Control Bytes (`>= 0x80`, dispatched at `$01A5F2` via `$01A606`):**
     - **`\xFF` (`-1`, `$01A61A`):** **Line Break (`\n`)** — moves the cursor down one text line (`+2` fix tiles = 16 px) and resets X to the left margin.
     - **`\xFD` (`-3`, `$01A688`):** **End of String (`\0`)** — finishes the win quote and terminates the `"FIX STR "` task.
     - **`\xFB` (`-5`, `$01A6A0`) + `16-bit word`:** Change typewriter frame delay per character.
     - **`\xFA` (`-6`, `$01A6A8`) + `16-bit word`:** Pause typewriter for `N` frames.
   - **Result:** Any win quote in English or Portuguese can be compiled from a normal Python string by replacing `"\n"` with `b"\xFF"` and appending `b"\xFD"`!

---

### 4.3 All Four Fighter Portraits & Icons (Large, Small, Order Strip, and Victory Bust-Up)

| Portrait / Icon Asset | Screen & Purpose | Group Directory & Action Formula | Dimensions & Format | Palette Formula & ROM Table |
| :--- | :--- | :--- | :--- | :--- |
| **1. Selection Large Portrait** | Character Select Screen (main 2-layer character face when cursor hovers/picks). | **`Group $2C`** (`file $2D5A92` / `$629A14`):<br>**`action = ID + $49`** (`$49`–`$6D` for IDs `$00`–`$24`). | 2 sprite layers of **`7 × 8` tiles** (`112×128` px canvas; `56×64` px active face crop), Format `1` (Layer 1) + Format `8`/`10` (Layer 2). | **Layer 1:** `28 + 2 * ID` (`$1C + 2 * ID`)<br>**Layer 2:** `29 + 2 * ID` (`$1D + 2 * ID`)<br>(e.g., `$7C`/`$7D` for ID `$30`). |
| **2. Selection Small Team-Slot Icon** | Character Select Screen (small badge placed in the 1st/2nd/3rd picked team member box). | **`Group $2C`** (`file $2D5A92` / `$629A14`):<br>**`action = ID + $6E`** (`$6E`–`$92` for IDs `$00`–`$24`). | 1 sprite layer of **`3 × 2` tiles (`48×32` px)** (or **`2 × 2` tiles = `32×32` px** centered for SVC grid icons), Format `2` or `8`. | **`102 + ID` (`$66 + ID`)** (or shares primary portrait palette `$1C + 2 * ID` in `presentation_assets.py`). |
| **3. Order-Select Face Strip** | Team Order Select Screen (vertical eye/face banner for each of the 3 team members). | **`Group $2C`** (`file $2D5A92` / `$629A14`):<br>**`action = ID + $100`** (`$100`–`$124` for IDs `$00`–`$24`). | 2 sprite layers of **`2 × 7` tiles (`32×112` px)** cropped from the large portrait tiles, Format `1` or `8`. | **Layer 1:** `20 + 2 * ID` (`$14 + 2 * ID`)<br>**Layer 2:** `21 + 2 * ID` (`$15 + 2 * ID`)<br>(e.g., `$74`/`$75` for ID `$30`). |
| **4. Victory Screen Large Portrait (`"BUST UP "`)** | Post-Match Victory Screen (large illustration for the winning fighter `slot 0` and teammates `slots 1..2`). | **`Group $2B`** (`file $2D3C4E` / `$62932C`):<br>**`action = ID + $30`** (`$30`–`$54` for IDs `$00`–`$24`; spawned at `$00E2FE`, `$00E34C`, `$00E4DE` -> `$00E590`). Screen X from **`$00E756 + 2 * ID`**, `Y = $0051`. | 2 sprite layers of **`8 × 9` and `8 × 10` tiles (`128×160` px)**, Format `0` / `1` / `8`. | Loaded at `$00E65C`–`$00E6A2` into hardware palettes `$12`/`$13` (`slot 0`), `$14`/`$15` (`slot 1`), `$16`/`$17` (`slot 2`) from palette ROM index **`$0F89 + ID * 8 + colour * 2`** (2 palettes per colour A/B/C/D = 8 palettes per fighter). |

---

## Resumo e Especificação (PT-BR)

> **Correções (22/11/2026, diagnóstico do ticket 05).** Medidas no player nativo ao diagnosticar o protótipo do Hugo; valem sobre o texto abaixo onde houver divergência (detalhes em inglês acima e no [ticket 05](../tickets/05-prototype-simpler-fighter-in-rehearsal.md#diagnosis-and-fixes-2026-11-22)): (1) `$79872`/`$798F2` são tabelas de words, não de longs, e não há espaço livre ao alcance; o Molde não mexe mais nelas e a checagem de comandos `$029436` é substituída em C só para o ID importado; (2) a lista de comandos do molde leva aos estados próprios dele (`$078`–`$087`), então só os registros com alvo abaixo de `$070` são mantidos; (3) os handlers de estado são corrotinas: a tabela só é lida na troca de estado; (4) ganchos em C chamam sub-rotinas 68000 por um dispatcher aninhado e saem como `RTS`; (5) descritor de entrada: `+1` segurado, `+5` botões apertados, `+4` é um contador; o histórico guarda segmentos `{quadros, entrada}` por mudança; (6) a sanitização de passos precisa decodificar o formato real e tirar a contagem do diretório do molde.

### Resumo Executivo

Sob o [ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md), todo Personagem Importado (*Imported Character*) e Lutador Criado do Zero (*From-Scratch Fighter*) utiliza uma **Arquitetura Híbrida**:
1. **Tabelas Nativas de ROM do KOF 2003** armazenam os recursos estáticos e dados declarativos de quadros (tiles de sprite em C-ROM, bancos de áudio S1/M1/V-ROM, paletas, streams de animação *step-script* em `$380000`, blocos de quadros e caixas de colisão em `$200000` e tabelas de propriedades de golpe em `$706A2`).
2. **Ganchos de Despacho em C Nativo (`src/`)** (*Native C Dispatch Hooks*) dentro do player recompilado contêm a lógica de jogabilidade específica do lutador (máquinas de estado de golpes especiais, verificadores de comando/carga, laços de atualização de projéteis e mecânicas exclusivas), chamados com custo zero nas fronteiras de PC do 68000 via `src/exec.c` (`s_tab_fixed`).

Este documento registra os fatos verificados diretamente na P-ROM descriptografada do KOF 2003 (`271-pd.bin`), no código do banco fixo (`$000000`–`$0FFFFF`), no despachante do runtime (`src/exec.c`, `include/neogeorecomp/bus.h`) e nas ferramentas de importação (`tools/kof2003/import_slot/`) para os três objetivos do [Ticket 04 do Wayfinder](../tickets/04-neutral-template-and-engine-boundary.md).

---

### Objetivo 1 — Rotinas Genéricas do Motor 68000 do KOF 2003 e Sub-rotinas Auxiliares Compartilhadas

1. **Diretório `$704A2` e Estrutura por Lutador:**
   - Em `$0704A2`, o KOF 2003 mantém 64 ponteiros de 32 bits indexados por `fighter_id * 4`. Os 37 lutadores originais (`$00`–`$24`) apontam para tabelas em `$087B50`–`$0A1176`; os slots livres (`$25`–`$3F`) apontam para `$0A1176` (Maki `$24`).
   - Imediatamente antes da tabela principal `$704A2[ID]` de cada lutador ficam a tabela de estados de projétil **`"BULLET S"` (`$079672[ID]`)** e a tabela de estados de efeito visual **`"EFFECT S"` (`$079772[ID]`)**.
   - Na criação dos objetos dos lutadores (`$023BEA`), o líder ativo da equipe (`$023C08`) lê o deslocamento **`+$300` de `$704A2[ID]` (entrada de estado `$0C0` = `$0409CC`)** e inicia no estado `$00C0`; os parceiros em espera (`$023D38`, `$023E4E`) leem **`+$304` (entrada `$0C1` = `$040C50`)** e iniciam no estado `$00C1`.
   - Toda tabela de estados tem pelo menos **709 estados básicos (`$000`–`$2C4`, `2.836` bytes, verificados pelo limite em `$026CB8`)**, mais estados extras de cauda (`$2C5+`, padronizados em **721 entradas = `2.884` bytes**).

2. **Estados Universais (`$000`–`$06F` e `$0C0`–`$2C4`):**
   - **Nos estados `$000`–`$06F` (112 estados):** 110 das 112 entradas são 100% idênticas em todos os 37 lutadores originais (incluindo Ash `$00`, Kyo `$1E` e Adelheid `$22`). Apenas dois estados variam:
     - **Estado `$025` (`+$094`):** `$02580A` (neutro) em 33/37 lutadores; `$026350` (pulo na parede, `action $5B`) apenas nos IDs `$01`, `$13`, `$18` e `$1A`.
     - **Estado `$026` (`+$098`):** `$02580A` em 36/37 lutadores; `$02F10C` apenas no ID `$0B`.
   - **Nos estados `$0C0`–`$2C4` (517 estados):** Todas as 517 entradas são **100% idênticas em todos os 37 lutadores** (`0` diferenças em todo o elenco), cobrindo entrada de round (`$0C0`), espera de parceiro (`$0C1`), *hitstun*, *blockstun*, *guard crush*, tontura (*dizzy*), quedas, agarrões sofridos e KO.
   - **Ataques Normais, Guard Break, Stun e Multi-Shift Universais:**
     - **Fluxo completo do Multi-Shift (`$024504`–`$024678` e `$027438`):** Quando o lutador ativo inicia a troca (`B+C` parceiro 1, `C+D` parceiro 2), ele entra no estado de saída **`$039`** (`$02543E`, ações `$060` -> `$061` -> `$062` salto para fora da tela até estacionar em `$025578`) ou **`$061`** (`$02544E`, Quick Shift, ações `$065` -> `$066` -> `$067`). A rotina `$024536` atualiza o índice do membro ativo em **`$107D1A`/`$107D1B`**, chama **`$027438`** para promover o ponteiro do parceiro de `$107D20`/`$107D24` para o slot ativo **`$107D1C`** (ou `$107D3C` no P2), copia a posição X `(+$24)` do lutador que sai para o parceiro que entra, acorda o parceiro com `$02730E` e define o estado de entrada: **`$038`** (`$0252A6`, entrada normal da borda da tela `X - $140`, ações `$063` pulo -> `$064` pouso -> `$000`), **`$060`** (`$0252BE`, Change Attack / Quick Shift em `X + $30`, ações `$068` ataque aéreo -> `$069` pouso -> `$000`), ou **`$03F`** (`$0252D6`, entrada após KO do companheiro, ações `$384` -> `$385` -> `$000`).
     - **Estado de Guard Break / Guard Crush (`Estado $0D4` -> `$0DC`):** Quando o lutador defende um golpe (`btst #2, (+$DB, A4)` ativo), `$028CCE` grava o dano de guarda (`+$E6`, da tabela `$73E22`) em `(+$26, A2)` e `$0282D2` o desconta da barra de Guard Crush **`(+$24, A2)` (`$2FE924`)**. Ao cair abaixo de `0`, liga o **bit 5 de `(A2)` (`$2FE900`)** e o **bit 0 de `($10, A1)` (`$2FE810`, aviso de HUD)**, fazendo `$03CA72` -> `$03CD7C` colocar o defensor no **Estado `$0D4`** (`$03DAEA`, `A408A[04]` = **`action $22F`**, animação de quebra de defesa) seguido pelo **Estado `$0DC`** (`$03DC1E`, **`action $197`**) -> `$000` (onde `$026C8C` limpa o bit 5 e restaura `$2FE924 = $0070`).
     - **Estado de Stun / Dizzy (`Estado $0D8` -> `$0D9`):** Em golpes recebidos sem defesa (`btst #2, (+$DB, A4) == 0`), `$028D44` grava o dano de tontura (`+$E3`/`+$E4` das tabelas `$72262`/`$72BA2`, escalado por `+$2E`) em `(+$22, A2)` e `$028268` o desconta da barra de Stun **`(+$20, A2)` (`$2FE920`, byte baixo `$2FE921`)**. Ao cair abaixo de `0`, liga o **bit 6 de `(A2)` (`$2FE900`)**, fazendo `$03CA6A` -> `$03CDA4` lançar o lutador no **Estado `$0D8`** (`$03DBAE`) e entrar no **Estado `$0D9`** (`$03DBC6` -> `$03FEB0`, levante `$059`/`$05A` -> `A408A[09]` = **`action $058`**, loop tonto em pé por até 240 quadros em `+$15C`, com recuperação acelerada ao girar a alavanca/apertar botões em `$03FF38`). Ao sair de `$0D9`, `$026C58` limpa o bit 6 e restaura `$2FE920 = $0070`.
     - **Esquivas Normais (`$030`, `$031`) e Guard Cancel com Esquiva (`$032`, `$033`) (`$024886`–`$024A2C` e `$026538`–`$026643`):**
       - *Esquiva normal:* Apertar `A+B` (`($6, A0) & $F0 == $30`) no chão entra em **`$030` (frente)** ou, segurando para trás (`$0248DA`), em **`$031` (trás)**.
       - *Guard Cancel com Esquiva e CD:* Durante o *blockstun* (`($D8, A4) & $0800000C == $0800000C`) com pelo menos 1 estoque (`$0284C8`), `$024990`/`$0249D0` grava `1..3` em `(+$17B, A4)` e indexa a tabela **`$024A24`** (`$0000, $0032, $0033, $0062`), escolhendo **`$032` (GC Roll frente)**, **`$033` (GC Roll trás)** ou **`$062` (GC CD Blowback, `action $05E`)**, gastando 1 estoque via `$028506` e acionando o flash branco via `$027EE0`.
       - *Handler Unificado (`$026538`):* Indexa a tabela **`$02661C`** por `(state - $30) & 3`: `$030` toca as ações **`$04A` -> `$04B` -> `$04C`** (sombra `$0286FE` `D0 = 0`); `$031` toca **`$04D` -> `$04E` -> `$04F`** (`D0 = 0`); `$032` (GC frente) toca **`$050` -> `$051` -> `$052`** (`D0 = 8`); e `$033` (GC trás) toca **`$053` -> `$054` -> `$055`** (`D0 = 8`).
     - **Dash: Corrida (`$023`) e Backstep (`$024`) (`$024DA0`–`$024E02`, `$0263A0`–`$026537`):**
       - *Corrida (`Estado $023`, `$0263A0`, comando `→→` `$31`):* Vira para o oponente (`$0274C0`), toca **`action $044` (início)**, entra em **`action $045` (loop)** com trava mínima de 11 quadros (`+$160 = $0A`) e mantém enquanto frente estiver segurada (`$02641C`), depois freia com **`action $046`** -> Estado `$000`.
       - *Backstep (`Estado $024`, `$02647C`, comando `←←` `$32`):* Toca **`action $047` (início no chão)**, salta com **`action $048` (pulo para trás)** até tocar o chão (`btst #4, (+$D4, A4) == 0`), pousa com **`action $049`** -> Estado `$000`.
     - **Os 4 Tipos de Pulo (`Normal Jump`, `Short Hop`, `Hyper Hop`, `Super/Long Jump` — `$024E30`–`$024F5E` e `$025DAE`–`$02634F`):**
       - Todo pulo começa no **Pre-Jump Squat (`$008` neutro, `$009` frente, `$00A` trás — handler `$025DAE`, `action $003`)**, gravando a direção nos bits 6–7 de `+$D4` (`0` = neutro, `1` = frente, `2` = trás). Durante a `action $003`, `$024E30` verifica se houve toque rápido para baixo (`↓`, comando `$30` em `$024F2E`) ou corrida (`+$D5` bit 2) antes do pulo (**bit 2 de `+$DF` = impulso longo**) e, no último quadro da `action $003` (`$0106D8`), verifica se o jogador ainda segura Cima (`($1, A0) & $01 != 0`) ou já soltou Cima (toque curto), indexando **`$024F52`** / **`$025E28`**:
         1. *Normal Jump (Sem impulso + Segurando Cima -> Estados `$00B`–`$00D`, `$025E2C`):* subida **`$004`/`$008`/`$00C`** (`$025ED4`), troca no ápice (`vel_y <= 0` em `$025E72`) para descida **`$005`/`$009`/`$00D`**, pouso nos **Estados `$017`–`$019`** (`$025EE4`, ações **`$006`/`$00A`/`$00E`**).
         2. *Short Hop / Pulinho (Sem impulso + Soltou Cima -> Estados `$00E`–`$010`, `$025F6A`):* subida **`$028`/`$02C`/`$030`** (`$026012`), descida **`$029`/`$02D`/`$031`**, pouso nos **Estados `$01A`–`$01C`** (`$026022`, ações **`$02A`/`$02E`/`$032`**).
         3. *Hyper Hop (Com impulso `↓`/corrida + Soltou Cima -> Estados `$011`–`$013`, `$0260A8`, sombra `$0286FE`):* subida **`$01C`/`$020`/`$024`** (`$026166`), descida **`$01D`/`$021`/`$025`**, pouso nos **Estados `$01D`–`$01F`** (`$026176`, ações **`$01E`/`$022`/`$026`**).
         4. *Super Jump / Long Jump (Com impulso `↓`/corrida + Segurando Cima -> Estados `$014`–`$016`, `$0261FC`, sombra `$0286FE`):* subida **`$010`/`$014`/`$018`** (`$0262BA`), descida **`$011`/`$015`/`$019`**, pouso nos **Estados `$020`–`$022`** (`$0262CA`, ações **`$012`/`$016`/`$01A`**).
       - A velocidade horizontal (`vel_x`), o impulso vertical (`vel_y`) e a gravidade (`acc_y`) de cada um dos 12 pulos vêm do comando de velocidade (`$010EBC`, comandos `$0A`/`$0C`) no **passo 0 do *step-script* da ação de subida** (sem constantes fixas nos handlers `$025E2C`–`$0261FC`).
     - `$040`–`$04B` usam o mesmo handler universal **`$025B54`** (indexando a tabela de ações `$025BBC` por `state - $40`: socos e chutes em pé de perto/longe e variante pesada `$47` -> `action $83`).
     - `$04C`–`$05B` usam o mesmo handler universal **`$025BDC`** (indexando `$025CBE`/`$025D36` por `state - $4C` e o tipo de pulo em `+$D7` para todos os ataques normais agachados e aéreos).
     - `$062` (`$0269F4` -> `action $05E`) é o handler universal do **Guard Cancel CD (Blowback)**.

3. **Contratos de Registradores das Sub-rotinas Auxiliares 68000 (`A4` = objeto atual, `A5 = $108000`):**
   - **Transição de Estado (`$02732A` e `$026A3C`):** `D0.w` = novo estado; `$02732A` grava `D0.w` em `(+$140, A4)`, e `$026A3C` copia `(+$20, A4)` para `(+$142, A4)`, atualiza `(+$20, A4)`, carrega o ponteiro de handler de `$704A2[ID][D0.w]` em `(+$00, A4)` e limpa flags transitórias via `$026A74`.
   - **Inicialização de Ação / Step-Script (`$0272FC`) e Epílogo de Quadro (`$026F50` -> `$010542` -> `$0109F4`):** `$0272FC` grava `D0.w` (ID da ação `$000`–`$3FF`) em `(+$22, A4)`, liga o bit 0 de `(+$0E, A4)` e limpa o bit 4 de `(+$0E, A4)`. No fim do quadro, `$026F50` chama `$010542` -> `$0109F4`, que decodifica até 3 camadas de sprite (`+$60..+$88`), copia as 4 caixas de colisão (`+$A0..+$B7`) e executa o comando embutido do passo `(control_b & $3F)` na tabela **`$010EBC`** (onde o comando **`$06` em `$01110A`** lê `(vx, vy)` de 16 bits, desloca `<< 8` para ponto fixo `16.16` e grava em `+$34`/`+$38`). `$0106D8` retorna `D0.w = -1` (`$FFFF`) quando o *step-script* termina.
   - **Orientação (`$027480`, `$0274C0`) e Física (`$027088`, `$02712E`, `$0271FC`):** Com `A3` carregado via `$027420` (oponente), `$0274C0` atualiza o **bit 1 de `(+$0F, A4)`** (`1` = olhando para a direita, `0` = esquerda). `$02712E` integra `vel_x` (`+$34`, invertendo automaticamente o sinal quando olha para a esquerda) em `pos_x` (`+$24`), integra `vel_y` (`+$38`) e gravidade `acc_y` (`+$40`) em `pos_y` (`+$28`, onde `Y = 0` é o chão e `Y > 0` é para cima), limita X nas bordas da câmera (`$1087CC`/`$1087CE`) via `$0271FC` (ligando o bit 5 de `+$0C` na parede) e liga o **bit 6 de `(+$0C, A4)`** ao tocar o chão (`Y <= 0`).
   - **Criadores de Objetos Filhos / Projéteis / Efeitos (`$00FEDE`, `$00FFC8`, `$02A0A2`, `$02A820`, `$02A8DA`, `$0286FE`):**
     - `$00FEDE` aloca um slot de `$300` bytes da fila circular livre em `$107C04` (índices em `$107C00`/`$107C02`) e grava o offset de 16 bits do criador (`A4.w`) em `(+$13E, A1)`.
     - `$02A0A2` cria um projétil filho (`"BULLET S"`), herda ID `(+$1E)`, lado da equipe (`+$1C | $0010`), orientação (`+$0F`) e coordenadas `(+$24, +$28)` do pai, soma os deslocamentos em pixels `D2.w` (X) e `D3.w` (Y) via `$02A010` e registra o ponteiro na tabela de 4 projéteis ativos do jogador (`$107D2C`–`$107D38` para P1, `$107D4C`–`$107D58` para P2). Para destruir um projétil, chama-se **`$02A1AE`** (que limpa o slot em `$107D2C`/`$107D4C` e chama `$00FFC8`).
     - **Por que o Sonic Boom do Guile corria pelo chão (`Y = 0`) no molde do Ash:** No KOF 2003 a origem `(+$24, +$28)` do lutador fica no chão (`Y = 0`) e os scripts do Ventôse do Ash passam `D2 = 0, D3 = 0` porque o deslocamento vertical do sprite do Ash já está embutido no quadro do projétil. No SVC Chaos, o Sonic Boom nasce na altura do peito e seus quadros (`$231AD0`) são centralizados em `(0, 0)`. Passar **`D2 = +28, D3 = +56`** para `$02A0A2` (ou ajustar `+$28` no gancho em C) posiciona o Sonic Boom na altura exata do peito.
   - **Som (`$016A70`):** Recebe `D0.w` = código do som (`bits 0..11` = ID do som, `bit 15` = tocar apenas no passo 0, `bits 12..14` = categoria).

---

### Objetivo 2 — Molde Neutro Sanitizado e Amarração dos Ganchos em C Nativo (`src/`)

1. **Causas-Raiz Exatas das Anomalias do Molde do Ash Crimson (`$00`):**
   - **Fogo verde ao acertar e durante supers (três mecanismos independentes):**
     1. **Bits 3–5 (`máscara $38`) do byte de flag 0 do passo (`+$50`):** Quando um golpe acerta (`$0403EC` e `TOOLTASK` `$041700`), o motor lê `((+$50 >> 3) & 7)`. O valor `3` (`+$50 & $38 == $18`, presente nos passos de Nivôse `$A7`/`$A9`, Pluviôse `$AB`, Sans-Culotte `$B0` e projéteis `$390`–`$39B` copiados do Ash) instrui `$040476` a gravar **`$0A5BAE[2] = $7D` (paleta de chama verde do Ash)** em `(+$91, vítima)` e instrui `$0417B6` a criar tarefas de labareda verde (`TOOLTASK $0045`, `ID $25`) sobre o oponente!
     2. **Comandos ímpares de *step-script* (`control_b & $3F`) chamando `$010FBC` -> `$0414DE`:** Na tabela `$010EBC`, todo comando ímpar (`$01, $03, ..., $25`, mais `$05`) executa o comando par de velocidade correspondente e salta para `$010FBC`, que lê 4 bytes extras de operando e chama `jsr $0414DE` para criar efeitos de chama do Ash (ex.: `cmd = $1B` no passo 4 de `$A7`/`$A9` e `cmd = $19` nos passos 4 e 18 de `$AB`, ambos criando o efeito `$001B` do Ash).
     3. **Move script `$0104` do estado `$87` (Thermidor):** Ao fim da ação `$B1`, o script `$0104` do Ash (`$07DE64`) executa o bit `$19` (`$02A820`) com `b19 = $0204_0000_0000`, criando o **Bullet State `$04` do Ash (`action $391`, a bola de fogo verde gigante)**.
   - **Piscar preto e perda da exigência de carga após o estado `$86` (Sans-Culotte):** O move script `$0204` (`$07DE7E`) do estado `$86` chama o bit `$07` (`$02B30E`, Tabela de Rotinas 1 `$02B336` índice `0`). Para o Ash, `RT1[0]` é `$02B7BE`, que chama `$027F08(D0=600, D1=1)`, gravando 600 quadros em `(+$178, A4)` e **`(+$DD, A4) = $09` (`modo = 1`)**. Enquanto `(+$DD & 7) == 1`: (a) `$027FB4` grava o tinte `$0E` em `(+$92, A4)` a cada quadro (fazendo o Guile piscar preto por não ter sub-paleta de aura verde); e (b) `$029482` passa a ler a **sub-lista `1` de `$079872[ID]`** (a lista de comandos sem carga do Sans-Culotte do Ash!).
   - **Comparações fixas com IDs de lutador na ROM:** Há checagens diretas para `ID == $00` (em `$03D5FA`, suprimindo faísca genérica `$004D` no hitstop) e para outros IDs originais (`$13` em `$02588E`, `$21`–`$24` em `$0281C4`–`$0281EE`), mas **zero** comparações fixas para **`ID == $30`** (ou qualquer slot em `$25`–`$3E`).

2. **Layout do Molde Neutro em ROM Fixa Livre (`$054600`–`$0553FF`, Slot ID `$30`):**
   - A faixa `$053000`–`$05FFFF` é 100% preenchida com `$FF` na ROM original. Logo após a tabela de *stubs* `RTS` em `$053600`–`$0545FF`, alocamos para o ID `$30`:
     - **`$054600`–`$055143` (`2.884` B, 721 entradas -> `$0704A2[$30]`):** Entradas `$000`–`$06F` e `$0C0`–`$2C4` preenchidas com os handlers universais canônicos (§1.2, com `$025` e `$026` = `$02580A`); entradas `$070`–`$0BF` e `$2C5`–`$2D0` apontadas para `$02580A` ou para endereços sintéticos de gancho C em `$055200+`.
     - **`$055144`–`$055183` (`64` B, 16 entradas -> `$079672[$30]` `"BULLET S"`):** Inicializadas com `$02A1AE` (despawn seguro) ou endereços sintéticos `$0552E0+`.
     - **`$055184`–`$0551C3` (`64` B, 16 entradas -> `$079772[$30]` `"EFFECT S"`):** Inicializadas com `$00FFC8` (despawn seguro) ou endereços sintéticos `$055300+`.
     - **`$0551C4`–`$0551FF` (`60` B -> `$079872[$30]` e `$0798F2[$30]`):** Lista de comandos especiais/supers limpa (apontando para terminador `$FFFF` ou gancho C) e tabela universal de botões/normais sem restos do Ash.
     - **`$055200`–`$0553FF` (`512` B, 256 slots de 2 bytes):** **Bloco de Endereços Sintéticos de Gancho 68000**, preenchido com `RTS` (`$4E75`) na ROM e registrado em `src/exec.c` (`s_tab_fixed[pc >> 1] = hook_fn`) via `kof2003_register_native_hooks()`.
   - **Regras de Sanitização de Step-Scripts:** (1) Limpar os bits 3–5 do primeiro byte de flag de cada passo (`flags[0] &= ~0x38`, eliminando a chama verde `$7D`); e (2) converter comandos ímpares (`control_b & 0x3F`) no comando par anterior (`cmd - 1`, ou `$00` para `$01`, `$04` para `$05`) removendo os 4 bytes finais de spawn de efeito de `$010FBC`.

---

### Objetivo 3 — Mapa Completo de Work RAM (`$100000`–`$10FFFF`) e NEO-PVC RAM (`$2FE000`–`$2FFFFF`) para Cabeçalhos C em `src/`

- **Objetos de Lutadores e Filhos (`$300` = 768 bytes por slot):**
  - Os lutadores das equipes são alocados a partir de **`$101080`** (P1 membros 0..2 em `$101080`, `$101380`, `$101680`; objeto companheiro em `$101980` e P2 membros 0..2 em `$101C80`, `$101F80`, `$102280` no 3v3 — sempre resolver o ponteiro ativo via `$107D1C` ou `$027420`).
  - O pool dinâmico de objetos filhos (`"BULLET S"`, `"EFFECT S"`, sombras) ocupa **`$102580`–`$107A7F`**, gerenciado pela fila livre em `$107C00`–`$107CA3`.
  - A tabela de 16 ponteiros ativos em **`$107D1C`–`$107D5B`** guarda o lutador ativo do P1 (`$107D1C`), os 4 projéteis ativos do P1 (`$107D2C`–`$107D38`), o lutador ativo do P2 (`$107D3C`) e os 4 projéteis ativos do P2 (`$107D4C`–`$107D58`).
  - Todos os deslocamentos verificados do objeto (`+0x00` handler, `+0x0C` contato físico, `+0x0E` controle de passo, `+0x0F` orientação, `+0x1C` equipe/tipo, `+0x1E` ID, `+0x20` estado, `+0x22` ação, `+0x24`/`+0x28` posição X/Y `16.16`, `+0x34`/`+0x38` velocidade X/Y `16.16`, `+0x3C`/`+0x40` aceleração X/Y `16.16`, `+0x44`..`+0x55` estado do *step-script*, `+0x60`..`+0x88` camadas de pose, `+0xA0`..`+0xBD` 4 caixas de colisão + *pushbox*, `+0xCC`..`+0xDD` flags de acerto/cancelamento/modo, `+0x13E` pai, `+0x140`/`+0x142` estado desejado/anterior, `+0x144`..`+0x156` *move-script*) estão mapeados na Tabela §3.2 e codificados em `src/kof2003_ram.h` (§3.4).
- **Entradas dos Jogadores (`$107D7A`–`$107E0D`):**
  - `$107D7A` (P1) e `$107D82` (P2) contêm as entradas do quadro atual (`+$04` = botões/direções mantidos já normalizados pela orientação `bit 0=CIMA, 1=BAIXO, 2=TRÁS, 3=FRENTE, 4=A, 5=B, 6=C, 7=D`; `+$05` = bordas recém-pressionadas).
  - `$107D8A` (P1) e `$107DCC` (P2) contêm o cursor de 16 bits (`+$00`) seguido pelo **buffer circular de 64 quadros (`+$02..+$41`)** de entradas normalizadas pela orientação.
- **NEO-PVC RAM (`$2FE800`–`$2FFFFF`) e Carregamento da Barra de Power:**
  - **Cabeçalhos de Equipe (`$2FE800` P1, `$2FEC00` P2) e Rotina de Carga (`$028442`):** `+$00` guarda a sub-barra de poder (`u16`, de `0x0000` até **`0x4800` = 18.432 unidades por estoque**), `+$04` guarda os estoques inteiros (`u8`, limite dinâmico calculado por `$028492`: **`3` estoques** com 3 vivos, **`4` estoques** após 1 KO, **`5` estoques** após 2 KOs), `+$0F` guarda o contador de hits do combo (`u8`), e `+$10` guarda flags de alerta da equipe (`bit 0` = Guard Crush, `bit 1` = KO). A rotina `$028442` divide o ganho `D0.w` por 2 (`lsr.w #1`, exceto quando `(+$DD, A4) & 7` está em modo especial como Sans-Culotte `1`, onde o ganho é bloqueado) e soma em `+$00`:
    1. *No início/whiff de golpes:* incrementa `(+$172, A4) >> 1`.
    2. *No contato do golpe (`$0283A4` acerto limpo / `$0283F4` defendido):* o defensor ganha `0x0200 >> 1 = 0x0100`, e o atacante ganha `(+$172, A3_atacante) >> 1` (cujo byte alto vem da tabela de 64 bytes por lutador **`$075C22[ID][attack_row]`** em `$028C9A`).
    3. *Provocação (`$025958`, Estado `$003`):* drena `-$0E00` da barra do oponente via `$028442`.
  - **Blocos de Sinais Vitais por Membro (`$2FE900`/`$2FEA00`/`$2FEB00` P1 membros 0..2; `$2FED00`/`$2FEE00`/`$2FEF00` P2 membros 0..2):** `+$00` flags (`bit 5` = Guard Crush -> Estado `$0D4`, `bit 6` = Stun/Dizzy -> Estado `$0D8`/`$0D9`, `bit 7` = KO), `+$1C`/`+$1E` HP atual e delta pendente (`s16`, máx `$0070` = 112), `+$20`/`+$22` barra e delta de **Stun/Dizzy** (`s16`, máx `$0070`, byte baixo `$2FE921`), `+$24`/`+$26` barra e delta de **Guard Crush / Guard Break** (`s16`, máx `$0070`, drenada apenas defendendo).

---

### Objetivo 4 — Textos, Alfabetos, Placas de Nome, Textos de Vitória e Retratos (Grande, Pequeno e Vitória)

1. **As Três Placas de Nome e o Alfabeto Completo (`A`–`Z`, `'`):**
   - **1. Placa de Nome na Luta, Abaixo da Lifebar (Camada Fixa `271-s1.s1`):**
     - Mapeada em `tools/kof2003/import_slot/name_plate.py`: `$01F864` lê o código da placa em **`$06E9D0`** (`2 * ID`, códigos `$00, $02, ..., $4C` para os originais; `$4E+` para importados); `$01F8AC` lê a posição X em **`$06EA50[code]`** (`{2: $7487, 3: $7467, 4: $7447, 5: $7427, 6: $7407, 7: $73E7}`); e `$01ED44` desenha a string de tiles de **`$06EA9E + word[$06EA9E + code]`** nas páginas `$B00` (P1, alinhado a 6 px da esquerda, atributo `$2B00`) e `$C00` (P2, alinhado a 6 px da direita, atributo `$2C00`), usando os códigos de tiles livres **`$B6`–`$FF`** (74 tiles livres por página).
     - Todas as 38 placas originais (`$00`–`$4A`, listadas em ASCII em **`$06AB3C`**) são fatiadas automaticamente por `name_plate.letters()` nas colunas de contorno (`cor 10`), fornecendo o alfabeto completo (`A` em `ASH[0]`, `B` em `BILLY[0]`, `C` em `CHANG[0]`, `D` em `DUOLON[0]`, `E` em `LEONA[1]`, `F` em `GRIFFON[3]`, `G` em `GATO[0]`, `H` em `ASH[2]`, `I` em `YURI[3]`, `J` em `JOE[0]`, `K` em `KIM[0]`, `L` em `LEONA[0]`, `M` em `MAI[0]`, `N` em `LEONA[3]`, `O` em `DUOLON[2]`, `P` em `WHIP[3]`, `R` em `RYO[0]`, `S` em `ASH[1]`, `T` em `TERRY[0]`, `U` em `DUOLON[1]`, `W` em `WHIP[0]`, `X` em `MAXIMA[2]`, `Y` em `YURI[0]`, `Z` em `TIZOC[2]`, `'` em `K'[1]`, com `Q` e `V` derivados de `O` e `U`). Basta informar uma string Python (como `"HUGO"` ou `"GUILE"`) para montar a placa automaticamente.
   - **2. Placa de Nome na Tela de Seleção (`Grupo $2C`, abaixo do retrato grande):**
     - Diretório de quadros em `file $2D5A92`, diretório de passos em `file $629A14`: **`action = ID + $1B`** (`$1B`–`$3F` para IDs `$00`–`$24`).
     - Sprite de **`7 × 1` tiles (`112×16` px)**, Formato `1` ou `8`, paleta **`$13`** (tiles `$7CBE9`–`$7CC98`, ou no Espaço Acrescentado `$80000+`).
   - **3. Placa de Nome na Tela de Vitória (`Grupo $2B`, objeto `"NAME    "`):**
     - Diretório de quadros em `file $2D3C4E`, diretório de passos em `file $62932C`: **`action = ID + $00`** (`$00`–`$24` para IDs `$00`–`$24`, mais `$25` = `"TIZOC"` fora do Japão em `$00E820`; criado em `$00E6DE` -> `$00E81A`).
     - Sprite de **`7 × 1` tiles (`112×16` px)**, Formato `1` ou `10`, paleta **`$10`** (tiles `$7B312`–`$7B3C4`, ou no Espaço Acrescentado `$80000+`).

2. **Texto de Vitória (Win Quotes) na Tela de Vitória (`file $129EA0` / `far $829EA0`, objeto `"FIX STR "` em `$01A3FE`):**
   - **Seleção da Frase (`$00E432`–`$00E44A` e `$00E8F2`–`$00E92A`):** Cada lutador tem **8 frases de vitória (`0..7`, 8 offsets de 16 bits com sinal = 16 bytes por lutador)**. A rotina `$00E8F2` consulta **`$06BDC0[ID_vencedor]`** para ver se há frase específica (`4..7`) contra o oponente derrotado `(+$148, A4)`; se não houver, `$00E91C` sorteia uma das **4 frases genéricas (`0..3`)** via RNG (`$0104B6`).
   - **Tabelas por Idioma em `file $129EA0` (`far $829EA0`, indexadas por `(-$7A5, A5) & 3`):**
     - Idioma `0` (Japonês): tabela em `file $129EB0`, strings em `file $12A100` (renderizadas por `"MESS CHG"` em `$014CB2`).
     - Idiomas `1` e `2` (Inglês EUA/Euro): tabela em **`file $12DF5E`**, strings em **`file $12E1AE`** (renderizadas por **`"FIX STR "` em `$01A3FE` -> `$01A76C`**).
     - Idioma `3` (Espanhol / Português): tabela em **`file $132142`**, strings em **`file $132392`** (renderizadas por **`"FIX STR "` em `$01A3FE` -> `$01A76C`**).
   - **Codificação ASCII Natural (`$01A544`–`$01A7A6`, fonte em `$06E0A2`):**
     - Nos idiomas ocidentais (`1`, `2` e `3`), as frases são **texto ASCII puro de 1 byte por caractere (`0x20`–`0x7E`: espaço, letras maiúsculas `A`–`Z`, minúsculas `a`–`z`, números `0`–`9` e pontuação `! ? . , ' " -`)**! Cada byte `c` indexa a tabela de glifos `1×2` tiles (`8×16` px) em **`$06E0A2 + (c & 0x7F) * 8`** com paleta `$7000`.
     - **Bytes de Controle:** **`\xFF`** = quebra de linha (`\n`, desce 2 linhas de tiles fixos em `$01A61A`); **`\xFD`** = fim do texto (`\0`, encerra a string em `$01A688`); **`\xFB` + word** = velocidade da máquina de escrever; **`\xFA` + word** = pausa em quadros.

3. **As Quatro Imagens do Jogador (Grande na Seleção, Pequena/Ícone, Faixa de Ordem e Grande na Vitória):**
   - **1. Imagem Grande na Tela de Seleção (Retrato / Portrait):** **`Grupo $2C` (`file $2D5A92`), `action = ID + $49`** (`$49`–`$6D`). Duas camadas de **`7 × 8` tiles** (`112×128` px de grade; janela ativa de `56×64` px), Formato `1` (Camada 1) + Formato `8`/`10` (Camada 2), paletas **`28 + 2 * ID` (`$1C + 2 * ID`)** e **`29 + 2 * ID` (`$1D + 2 * ID`)**.
   - **2. Imagem Pequena / Ícone da Vaga da Equipe na Seleção:** **`Grupo $2C` (`file $2D5A92`), `action = ID + $6E`** (`$6E`–`$92`). Uma camada de **`3 × 2` tiles (`48×32` px)** (ou **`2 × 2` tiles = `32×32` px** centralizados para o ícone 4-tiles do SVC), Formato `2` ou `8`, paleta **`102 + ID` (`$66 + ID`)** (ou compartilhando `$1C + 2 * ID`).
   - **3. Faixa de Rosto na Tela de Ordem da Equipe (Order Strip):** **`Grupo $2C` (`file $2D5A92`), `action = ID + $100`** (`$100`–`$124`). Duas camadas de **`2 × 7` tiles (`32×112` px)** recortadas do retrato grande, paletas **`20 + 2 * ID` (`$14 + 2 * ID`)** e **`21 + 2 * ID` (`$15 + 2 * ID`)**.
   - **4. Imagem Grande na Tela de Vitória (`"BUST UP "`):** **`Grupo $2B` (`file $2D3C4E`), `action = ID + $30`** (`$30`–`$54`, criada em `$00E2FE`, `$00E34C`, `$00E4DE` -> `$00E590`, posição X em **`$00E756 + 2 * ID`**, `Y = $0051`). Duas camadas de **`8 × 9` e `8 × 10` tiles (`128×160` px)**, Formato `0`/`1`/`8`, com 8 paletas por lutador (2 por cor A/B/C/D) carregadas em `$00E65C` a partir do índice de paleta **`$0F89 + ID * 8 + cor * 2`** nas vagas de hardware `$12`/`$13` (`slot 0`), `$14`/`$15` (`slot 1`) e `$16`/`$17` (`slot 2`).

---

### Objetivo 5 — Comportamento de Intro de Lutador, Intros Especiais/Rivais e Transição para a Luta

1. **Alocação Inicial do Lutador e Estado de Entrada:**
   - Ao iniciar a partida (`$023BEA`), a engine aloca o líder ativo da equipe (`$023C08`) lendo o deslocamento **`+$300`** da tabela de manipuladores de estado do lutador (`$704A2[ID]`).
   - O deslocamento `+$300` aponta universalmente para o **Estado `$0C0` (`$0409CC`)**.
   - Os parceiros de equipe 2 e 3 são alocados a partir de **`+$304`** (`$704A2[ID]`), que aponta para o **Estado `$0C1` (`$040C50`)**, mantendo-os fora da tela em espera passiva (`action = $0000`) até a troca por Multi-Shift (`$038`/`$060`) ou substituição por KO (`$03F`).

2. **Lógica de Despacho de Intro no Estado `$0C0` (`$0409CC`):**
   - **Ação Padrão Genérica:** No primeiro quadro do Estado `$0C0`, a engine define a ação padrão como **`action D0 = $0370`** via `$0272FC` (a animação universal de entrada do lutador no início do round).
   - **Verificação de Intro Especial / Rival:**
     - O Estado `$0C0` executa `$0407EA` / `$040866` / `$0409E8` / `$040C70`, atingindo a rotina de varredura de oponente em **`$040BCA`**.
     - Em `$040BE2`, lê o ID do líder oponente em `(+$1F, A3)` (`move.b ($1F, A3), D1`).
     - Compara `D1` com a linha de 4 bytes do lutador em duas tabelas de intros especiais:
       - **Tabela 1: `$0A5DB6`** (movida para 64 linhas em `$052C00` via `wire_slot_lookups.py`).
       - **Tabela 2: `$0A5E4A`** (movida para 64 linhas em `$052D00` via `wire_slot_lookups.py`).
   - **Desvio para Intro Especial:** Se houver correspondência com o ID rival (como Kyo `$1E` contra Iori `$14`, Terry contra Mary, etc.):
     - A ação padrão é substituída por uma ação especial (ex.: `$0371`, `$0372`, etc.).
     - Objetos companheiros, chamas ou balões de fala são gerados através do alocador genérico `$00FEDE` (`TOOLTASK`).
     - Os lutadores sincronizam o tempo de fala/gesto através de flags de coordenação na Work RAM.
   - **Suporte a Slots Importados (`map_intro_opponent.py`):**
     - Na ROM original, a leitura em `$040BE2` só previa IDs até `$24`.
     - O script `map_intro_opponent.py` instala um trampolim em `$053240` que passa o ID do oponente pelo mapa de apresentação em `$053100`, permitindo que slots customizados (`$25`–`$3F`) ativem as intros de seus personagens proxy ou linhas próprias.

3. **Passagem de Bastão para o Combate Neutro:**
   - Durante toda a execução do Estado `$0C0`, a leitura de controles de movimento/golpes do jogador permanece bloqueada pela máquina de estados do round.
   - Assim que o anúncio "READY... GO!" termina (`$02732A` / `$026A3C`), o Estado `$0C0` realiza a transição do líder ativo para o **Estado `$000` (Parado / Idle, `$02580A`)**.
   - As flags de leitura de direcional e botões (`+$D0`) são ativadas e o controle normal dos jogadores começa.

