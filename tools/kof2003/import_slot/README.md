# First imported character: workspace preparation

`prepare_workspace.py` copies an already prepared ROM directory into a new
directory under `private/`. It uses independent files, so later edits to the
experimental program do not change the original control. It refuses an existing
destination and sources containing symbolic links. Both paths must be in
`private/`. This prepares inputs only: it does not make a build or add a fighter.

```powershell
python tools/kof2003/import_slot/prepare_workspace.py `
  private/work/mvs-control-v0.1.0/roms private/work/first-import/roms
```

If copying fails, inspect any partially created destination before removing it
and retrying. Never stage its contents in git.

## Intermediate table relocation

`relocate_action_tables.py` writes a **new, incomplete program image** under
`private/`. It moves nine 64-byte-row tables, six 4-byte-row tables and one
80-byte-row table, and expands a two-fighter matrix in both dimensions, into
fixed-area space, repoints their identified readers and copies a chosen original
fighter's rows to ID `$30`. It also copies the fighter's master, move-script,
four palette and two banked-directory entries to `$30`; the banked entries still point at the
original fighter's data. The 37 original rows and other indexed values are
preserved except where the new `$30` row or column is installed. Kyo is ID
`$1E`. The command checks the input's exact
SHA-256, each expected table reference and the unused destination space before
writing; it refuses an existing output. Pass the expected hash of the known
control explicitly:

```powershell
$program = 'private/work/first-import/roms/271-pd.bin'
$hash = 'f6ad2e2d7496eb094b92108b85aca6c71cf6fb397c690e49a04048da27143215'
python tools/kof2003/import_slot/relocate_action_tables.py $program `
  private/work/first-import/program-tables.bin --sha256 $hash --fighter-id 0x1e
```

This image does not yet provide the new fighter: the remaining tables, guards,
selection, graphics and lone-fighter shortcut are not implemented. Do not use
it as the rehearsal build. The input and output must stay in `private/`.

`relocate_frames.py` takes that intermediate image and places the selected
fighter's frame directory in a bank of its own, by the owner's decision (ticket
15): all original directories share one bank whose top 8 KiB is NEO-PVC RAM, so
there is no room there. `--file-offset` names the program file offset of the
copy; it must be even, after the frame bank (`0x300000` or later), inside the
program, fit in one window below the PVC RAM, and be unused (`$FF`). The
Rehearsal uses `0x700000`. The copy keeps each frame's palette header and changes
the decoded tile indices by `$80000`. The tool adds a 64-entry bank table at
`$53340` (the frame bank for every ID except `$30`) and three routines at
`$53440`: the three frame-lookup layers select the object's bank and tag an
own-bank frame pointer with its ID in the top byte (ignored by the 24-bit bus),
and the three drawer layers select the bank named by that byte. The frame bank
and its directory table are not changed. It checks the input identity, every
reader site and the empty table area, and refuses unknown or truncated frame
layouts. Rebuild native code afterwards. This is still not playable: use a 128 MiB descriptor that loads the
same four graphics pairs a second time, and complete the remaining ID and
selection work. `rehearsal_descriptor.py` can create a separate private
descriptor with those duplicated pair references without copying game files;
its output must be compiled with the player. Neither tool changes its input.

`rehearsal_palettes.py` creates four private 16-slot palette blocks for the
clone and points only ID `$30` at them. By the owner's instruction specific to
this Rehearsal, all four variants are altered: A/C start from original A and
B/D from original B, with opposite directions in each pair. Coloured entries
rotate by 30 degrees, neutral entries receive a slight red or blue tint, and
each 5-bit channel changes by at most three levels. Entry zero and the dark bit
are preserved. This broader rule is **only for the Kyo clone**, not the approved
Guile conversion rule. It generates candidates; it does not establish that the
palette-slot mapping or on-screen results are correct.

`selection_table.py` prepares a separate program image with the original 39
selection cells copied into a larger table and six provisional cells in two new
rows. The first new cell carries `$30`; the remaining five are random cells,
not yet implemented imports. It raises cursor limits and uses a private 68000
helper to reach the new table. This does **not** yet implement the on/off switch,
presentation or all ID guards, so it is not a finished selection route.

`wire_slot_lookups.py` takes the image after `relocate_action_tables.py` (and
the selection step) and writes a new private image: it raises four ID guards,
moves the two special-intro tables to 64 rows, copies the source fighter's entry
to `$30` in the 64-entry tables that hold a shared default, and adds the
presentation map. Every selection-screen and name-plate lookup that handles only
IDs up to `$24` (sites `$9042`, `$9124`, `$91FE`, `$9338`, `$9E00`, `$9F26`,
`$1F886`) now jumps to a small trampoline that maps the ID through a 64-byte
table at `$53100` (identity, `$30` = the source fighter) before repeating the
displaced instructions; the routine is at `$53140` and the trampolines from
`$53150`. It checks the expected bytes of every site and that `$53100`–`$531FF`
is empty, and refuses a source ID of `$22`–`$24` (hidden entries). Run the tests
from a folder where temporary files can be deleted.

```powershell
python tools/kof2003/import_slot/wire_slot_lookups.py $in $out --sha256 $hash --fighter-id 0x1e
```

`map_victory_screen.py` takes the image after `wire_slot_lookups.py` and writes a
new private image. The victory screen copies the winning team's three bytes
(colour bits in bits 7-6, fighter ID in bits 5-0) from the match team list into
its own object at `$E202` and then looks up the winner sprite, the win quote and
the name plate by that ID; those tables only cover the original roster, so `$30`
read past their ends. The tool replaces that six-byte copy with a call to a short
routine at `$53200` that keeps the colour bits and maps the ID through the
presentation map at `$53100`, so the imported fighter wins as its source fighter
and shows as that fighter on the plate when a teammate wins. It checks the
expected bytes of the site, that the presentation map routine exists and that
`$53200`–`$5323F` is empty. It adds no art, palette or quote of its own, and the
fight stage and its victory background still follow the leader's ID.

```powershell
python tools/kof2003/import_slot/map_victory_screen.py $in $out --sha256 $hash
```

`map_intro_opponent.py` takes the image after `map_victory_screen.py` and writes a
new private image. The special-intro selection (routine `$40BCA`) reads the other
fighter's ID at `$40BE2` and looks for it, as a literal ID or through a group code, in
the row of the fighter whose intro is chosen; rival pairs are written that way (the
row of Iori Yagami names Kyo Kusanagi), so with the imported `$30` as the other
fighter the original got the default intro and the fight drifted from the same fight
against original Kyo. The tool replaces the eight bytes of that read and the next
instruction with a call to a short routine at `$53240` that repeats them with the ID
mapped through the presentation map at `$53100`; originals map to themselves and
`$30` is recognised as its source fighter. It checks the expected bytes of the site,
that the map is the one `wire_slot_lookups.py` writes and that `$53240`–`$5327F` is
empty. The map entry of `$30` is both the presentation source and the rival identity.

```powershell
python tools/kof2003/import_slot/map_intro_opponent.py $in $out --sha256 $hash
```

`map_fighter_handlers.py` takes the image after `map_intro_opponent.py` and writes a
new private image. Two dispatchers (`$2B30E` and `$2B432`) pick a fighter's own table
of routines by its ID, indexing a table of pointers (`$2B336` and `$2B45A`)
with `4 * (ID & $3F)`. In the original ROM, entries above `$24` shared dummy defaults
(`$000A1106` and `$000A1116`) that bled into Maki's moves for routine indices greater
than zero; in a recorded Orochinagi replay on the Kyo clone, flames stayed on screen.
The tool gives the imported ID (default `$30`) its own entries in both tables: by default
(or with `--stub`), it points both tables to a safe neutral stub routine table in free
fixed space (`$53600`), where all 1024 routine pointers lead to a safe `rts` (`$03C670`),
ensuring Guile does not execute Kyo's moves or spawn foreign effects; with `--fighter-id`,
it copies that original fighter's routine table pointers into the imported slot's entries
(for clone mode). Both dispatchers use native direct index arithmetic without routing through
the presentation map.

```powershell
python tools/kof2003/import_slot/map_fighter_handlers.py $in $out --sha256 $hash
```

`map_opponent_rows.py` takes the image after `map_fighter_handlers.py` and writes a
new private image. The readers at `$216AC` and `$21836` index 42-byte per-opponent
rows (tables of 37 rows) by the other fighter's ID, so an imported ID read past the
tables. By the owner's decision an imported ID is read through a proxy: the tool writes
a 64-byte table at `$532C0` (identity for `$00`–`$24`, the `--proxy` value for `$30`,
`$1E` for the other IDs until each import chooses its own) and a 24-byte routine at
`$53300` that reads the other fighter's ID, maps it and returns the row offset. Both
readers call it. The input may have the original readers (checked by fingerprint) or
the old diagnostic patch, which the tool removes from `$52E00`–`$52E11`. It checks that
`$532C0`–`$5333F` is empty and that `--proxy` names an original fighter. The proxy only
chooses these rows; presentation, rival intros and fighter routines keep their own maps.

```powershell
python tools/kof2003/import_slot/map_opponent_rows.py $in $out --sha256 $hash --proxy 0x1E
```

`map_hitbox_kinds.py` takes the image after `map_opponent_rows.py` and writes a new
private image. The collision routine reads, at `$15D08` and `$169CA`, a 64-entry table
of pointers at `$6C62E` by the box owner's ID; each pointer leads to a 16-byte bit set
of hit-box kinds. Entries `$25`–`$3F` share fighter `$24`'s set, so the imported `$30`
classified its boxes with a set that differs from original Kyo's. The tool copies the
`--fighter-id` fighter's pointer to entry `$30`; nothing else changes and no code is
added, so the native player needs no rebuild. It checks that every unused entry still
holds fighter `$24`'s pointer, that `$30` has no own entry yet, that the source fighter
has its own set and that each original set lies in the fixed area (below `$100000`) and
off the table.

```powershell
python tools/kof2003/import_slot/map_hitbox_kinds.py $in $out --sha256 $hash --fighter-id 0x1e
```

`svc_solo_slice.py` replaces the Kyo rehearsal at `$30` with an SVC fighter's minimum
solo slice (issue 04, phase 3; Guile's values are in the module). Its `program` command
takes the image after `map_hitbox_kinds.py` and SVC Chaos's decrypted program (MAME
export, words byte-swapped) and writes a new private image: the SVC pose table becomes
`$30`'s frame directory in the bank `relocate_frames.py` gave it (records copied whole,
since SVC uses KOF 2003's frame formats; only bit 19 of the tile numbers is set, pose N
is frame N, one blank frame follows); `$30` gets its own step directory, a copy of the
source fighter's in free banked space, where every step shows pose 0 (extra layers the
blank frame) except the converted actions, rebuilt from the SVC animation records
(measured durations, pose and offset per record; mask, flag bytes, boxes, command and
sound from the source fighter's step at the same relative position; walking speed from
the measured SVC travel); and all 16 slots (`$10`-`$1F`) of `$30`'s four palette blocks
receive the SVC colour sets (variants 0 and 1 from SVC sets A and B; variants 2 and 3
generated with the approved automatic C/D hue shift from Wayfinder 16). The 33 poses using
upper palette-header offsets (`$18`–`$1B`) are mapped and accepted.
`--log` writes one line per converted step with the rule behind each value. The
`graphics` command writes a private graphics pair that holds only the fighter's tiles
(taken from the SVC pair that has them; each input's SHA-256 is checked), and `descriptor` swaps one pair of the 128 MiB
descriptor for it (pair 6 for Guile: tiles `$42B6F`-`$45148` are read as
`$C2B6F`-`$C5148`). Rebuild native code afterwards. Boxes are still the source
fighter's, and no corrections file exists yet.

```powershell
python tools/kof2003/import_slot/svc_solo_slice.py program $in $out --sha256 $hash `
  --svc-program $svc --svc-sha256 $svcHash --source-id 0x1e --log $log
python tools/kof2003/import_slot/svc_solo_slice.py graphics $c5 $c6 $outOdd $outEven `
  --svc-program $svc --svc-sha256 $svcHash --odd-sha256 $c5Hash --even-sha256 $c6Hash
python tools/kof2003/import_slot/svc_solo_slice.py descriptor $gameC $newGameC --sha256 $descHash `
  --pair 6 --files guile-svc.c13 guile-svc.c14
```

`name_plate.py` (run after `svc_solo_slice.py`) gives `$30` its own in-fight name plate,
spelt with letters cut out of the original plates (Guile: G of GATO, U of DUOLON, I of
YURI, L and E of LEONA). The plates are fix-layer tile runs in two pages: `$B00` (Player 1,
name 6 px from the left) and `$C00` (Player 2, 6 px from the right), in fix banks 0 and 3.
The tool writes the new tiles at codes `$B6` up in both pages, gives `$30` name code `$4E`
in `$6E9D0`, routes the string read (`$1ED50`) and the position read (`$1F8AC`) through
two routines at `$53500`, and stops the plate lookup at `$53180` from mapping `$30` to its
source fighter. Needs a native rebuild. The victory-screen plates are drawn elsewhere and
are not handled.

`presentation_assets.py` generates and installs the selection and HUD presentation assets
for the imported fighter (ID `$30`, issue 04 phase 4 and wayfinder 12). It provides:
- Large selection portrait: 56×64 px (two 7×8-tile layers) unscaled crop from Guile's
  80×96 px SVC pre-fight dialogue face. Layer 1 is encoded in Format 1 (palette `28 + 2 * ID`
  = `$7C`, base tile `$C2B8A`); Layer 2 in Format 10 (palette `29 + 2 * ID` = `$7D`).
- Order-select strip: 2×7 tiles strip cropped from the portrait, encoded in Format 8
  (palette `20 + 2 * ID` = `$74`, Layer 2 `$75`).
- Team-slot icon: 32×32 px (2×2 tiles) from Guile's SVC 32×32 grid icon (`0x6CD96`, `0x6CD97`,
  `0x6CD9A`, `0x6CD9B`), centered in the selection HUD slot, encoded in Format 8 (palette `$7C`).
Its `report` command inspects asset dimensions and palette allocations, and `install`
validates and installs the presentation frame records into the program image.

```powershell
python tools/kof2003/import_slot/presentation_assets.py report --fighter-id 0x30
python tools/kof2003/import_slot/presentation_assets.py install $in $out --sha256 $hash --fighter-id 0x30
```

`universal_actions.py` (issue 04, phase 5) defines and installs the universal combat actions for the imported fighter at ID `$30`, converting 61 actions integrated into `svc_solo_slice.py`:
- Run ($44-$46) & Backstep ($47-$49) (Wayfinder 09): Run loop is candidate A, 6 poses of 4 frames each (24 frames total, poses 50-55), dropping the 1-frame start pose (placed in run start $44); Backstep retimed from SVC's 7-record hop ($47 start, $48 hop of 20 frames, $49 landing).
- Four Jumps ($03-$32) (Wayfinder 10): Normal jump, super jump, hop, and hyper hop across neutral, forward, and back directions, retimed in height and duration with pose transitions matching KOF 2003's native sprite change intervals (including H-flip flag $8000 on forward jump).
- Evasive Rolls & Guard Cancel Rolls ($4A-$4C, $4D-$4F) (ADR 0002 & Wayfinder 17): Derived from Guile's break-fall recovery (poses 16 & 17); backward roll plays the break-fall forward, forward roll plays it in reverse; KOF 2003 defines distance, invulnerability, and duration (32 frames total).
- Guard Cancel Attack ($83) (Wayfinder 11): Guile's own SVC Guard Cancel attack (C+D), 15 poses over 42 frames, mapped to State $47 / Action $83.


`guile_moveset.py` (issue 05) is Guile's moveset on the **template fighter's** code. Since
ticket 05 the whole chain runs on a template fighter chosen in `build_candidate.TEMPLATE_ID`
(Ash Crimson, `$00`, by the owner's decision; `--template-id` selects another): its command
lists, move scripts, own routines (clone mode of `map_fighter_handlers.py`), hit rows and boxes
run the moves, and only the art is Guile's. Each move is one of Ash's actions converted in
**template timing** (`timing='template'` in `svc_solo_slice.convert_action`): one KOF step per
template step, keeping the template's duration, mask, flags, boxes, command and sound, and
drawing the SVC pose shown at the same point of the scaled SVC animation; records chained by bit
13 of the SVC pose word become extra layers; `cancels=False` drops the template's cancel
permissions (ADR 0003); `records=[(None, n)]` draws the blank frame. Every child object the
template's moves spawn (Ash: `$390`-`$3A0`) must be converted too, or it draws the fighter's
idle pose. `svc_solo_slice.py` also fills palette slots 8-11 with the fighter's SVC effect
palettes (numbers `ID x $40 + $1300 + 0..3`). The monitor option `KOF_REHEARSAL_OBJECTS=<id>`
prints every object of that fighter. `guile-moveset-match.txt` is the scripted team match with
the moveset. See the [import playbook](../../../docs/specs/first-svc-character-import/import-playbook.md).

`pvc_byte_writes.py` is a runtime patch, not a program-image step. The NEO-PVC
chip's colour pack and unpack run only on 16-bit writes in the pinned runtime,
but the game fills those inputs with byte writes, so every palette fade it
computes came out as zero and sprites turned into flat silhouettes. The tool
copies the runtime's `bus.c` to a new private file with the byte handler
triggering the same pack, unpack and bank actions as the word handler. It
checks the file's SHA-256, refuses paths outside `private/` and a file that is
already patched, and keeps the file's line endings. The published v0.1.0 player
and the upstream `main` have the same defect.

```powershell
python tools/kof2003/import_slot/pvc_byte_writes.py $bus $busFixed --sha256 $busHash
```

For a future manual build, `manual_keys.py` prepares a private SDL source with
the owner's P1 layout. `monitor_hook.py`, the CMake option
`KOF2003_REHEARSAL_MONITOR`, and `rehearsal_monitor.c` enable an optional log
of changes to the team bytes, P1 input transitions and a periodic heartbeat when
the environment variable `KOF_REHEARSAL_MONITOR` is set. Set
`KOF_REHEARSAL_TRACE` too to include a P1 object state on every frame. Keep stderr and any captures under
`private/`. The hook is off unless both the build option and environment
variable are enabled; it does not establish that a match finished successfully.
`replay_recording.py PRIVATE_SESSION_LOG PRIVATE_NEW_INPUT_SCRIPT` converts a
completed or interrupted traced session into native-player input intervals. It
requires input transitions and per-frame records, preserves P1 directions,
buttons, start and coin, and refuses unordered logs, logs without the required
records, and existing outputs. It does not record P2, select, service or test inputs. Both paths must remain
inside `private/`.
For a development-only lone-fighter check, set `KOF_REHEARSAL_LONE_ID` to the
chosen ID (for example `0x30`). After that ID is picked as P1's first fighter
and both team copies agree, the hook empties P1's two remaining slots once per
process. This is a test aid, not the normal team-selection path; without the
option it does not write team memory. A scripted interpreter check reached the
normal winner screen after a loss; native verification remains open.

`build_candidate.py` automates the end-to-end assembly of an imported character candidate workspace under `private/` from a baseline MVS control directory. It chains the workspace preparation, ROM transformation tools (`relocate_action_tables.py`, `relocate_frames.py`, `rehearsal_palettes.py`, `selection_table.py`, `wire_slot_lookups.py`, `map_victory_screen.py`, `map_intro_opponent.py`, `map_fighter_handlers.py`, `map_opponent_rows.py`, `map_hitbox_kinds.py`, `svc_solo_slice.py`, `presentation_assets.py`, and `name_plate.py`), port descriptor expansion via `rehearsal_descriptor.py`, runtime setup, and CMake compilation.

```powershell
python tools/kof2003/import_slot/build_candidate.py `
  --control-roms private/work/mvs-control-v0.1.0/roms `
  --dest-dir private/work/first-import/cand-phase6 `
  --svc-program private/work/first-import/svc/svc-p1.bin `
  --svc-c5 private/work/first-import/svc/269-c5.bin `
  --svc-c6 private/work/first-import/svc/269-c6.bin `
  --compile
```

`guile-team-match.txt` is a 10,500-frame scripted input recording from cold boot through the normal selection flow (selecting Guile at `$30` as Player 1's lead fighter, followed by Kyo and Terry, with Player 2 selecting 3 original fighters) and playing a full team match to the normal victory screen without using any development lone-fighter shortcuts.

### Recreate the current experimental candidate

From the repository root in PowerShell 7.4+, the following creates a fresh
private work area without overwriting the control. It uses the pinned local
port, runtime and SDL paths from the
[Windows build guide](../../../docs/specs/first-svc-character-import/native-mvs-windows.md).
The result remains experimental: presentation and behaviour checks are open,
and Guile's palette gate is not satisfied.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$root = (Get-Location).Path
$work = Join-Path $root 'private/work/first-import'
$run = Join-Path $work ('candidate-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $run | Out-Null
python tools/kof2003/import_slot/prepare_workspace.py "$work/roms" "$run/roms"
$controlHash = 'f6ad2e2d7496eb094b92108b85aca6c71cf6fb397c690e49a04048da27143215'
python tools/kof2003/import_slot/relocate_action_tables.py "$run/roms/271-pd.bin" "$run/tables.bin" --sha256 $controlHash --fighter-id 0x1e
$hash = (Get-FileHash -Algorithm SHA256 "$run/tables.bin").Hash
python tools/kof2003/import_slot/relocate_frames.py "$run/tables.bin" "$run/frames.bin" --sha256 $hash --fighter-id 0x1e --file-offset 0x700000
$hash = (Get-FileHash -Algorithm SHA256 "$run/frames.bin").Hash
python tools/kof2003/import_slot/rehearsal_palettes.py "$run/frames.bin" "$run/palettes.bin" --sha256 $hash --fighter-id 0x1e
$hash = (Get-FileHash -Algorithm SHA256 "$run/palettes.bin").Hash
python tools/kof2003/import_slot/selection_table.py "$run/palettes.bin" "$run/selection.bin" --sha256 $hash
Copy-Item -LiteralPath "$run/selection.bin" -Destination "$run/roms/271-pd.bin" -Force

New-Item -ItemType Directory -Path "$run/port/src" | Out-Null
Copy-Item -LiteralPath "$root/private/work/kof2003-port/src/game.h", "$root/private/work/kof2003-port/src/main.c", "$root/private/work/kof2003-port/src/recomp_main.c" -Destination "$run/port/src"
$descriptor = "$root/private/work/kof2003-port/src/game.c"
$hash = (Get-FileHash -Algorithm SHA256 $descriptor).Hash
python tools/kof2003/import_slot/rehearsal_descriptor.py $descriptor "$run/port/src/game.c" --sha256 $hash
Copy-Item -LiteralPath "$root/private/work/samsho-runtime-source/neogeorecomp" -Destination "$run/runtime" -Recurse
$source = "$run/runtime/src/neogeo.c"
$hash = (Get-FileHash -Algorithm SHA256 $source).Hash
python tools/kof2003/import_slot/monitor_hook.py $source "$run/runtime/src/neogeo-hook.c" --sha256 $hash
Move-Item -LiteralPath "$run/runtime/src/neogeo-hook.c" -Destination $source -Force
$source = "$run/runtime/src/window_sdl.c"
$hash = (Get-FileHash -Algorithm SHA256 $source).Hash
python tools/kof2003/import_slot/manual_keys.py $source "$run/runtime/src/window-manual.c" --sha256 $hash
Move-Item -LiteralPath "$run/runtime/src/window-manual.c" -Destination $source -Force

Copy-Item -LiteralPath "$root/private/work/mvs-native-build/entries.txt" -Destination "$run/entries.txt"
$sdl = "$root/private/work/SDL2-2.32.10/x86_64-w64-mingw32/lib/cmake/SDL2"
cmake -S tools/kof2003 -B "$run/build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ "-DKOF2003_SOURCE=$run/port" "-DNEOGEORECOMP_SOURCE=$run/runtime" "-DKOF2003_ROMS=$run/roms" "-DKOF2003_ENTRIES=$run/entries.txt" "-DSDL2_DIR=$sdl" -DKOF2003_REHEARSAL_MONITOR=ON
cmake --build "$run/build" --target kof2003_player --parallel 1
```

The copied `entries.txt` is only a starting profile, not a guarantee of native
coverage. Keep the generated images, descriptor, executable, profile and logs
under `private/`, and never stage them. For a monitored manual run, use the
candidate's executable and ROM directory, set `KOF2003_REHEARSAL_MONITOR` at
build time and the two environment variables described above at run time, and
redirect stderr to a private log.

## Preparação para o primeiro personagem importado

`guile_moveset.py` (issue 05) é o repertório do Guile sobre o código do **lutador-molde**.
Desde o ticket 05 a cadeia inteira roda sobre um molde escolhido em
`build_candidate.TEMPLATE_ID` (Ash Crimson, `$00`, por decisão do dono; `--template-id` escolhe
outro): listas de comandos, scripts de golpe, rotinas próprias, linhas de acerto e caixas são do
molde, e só a arte é do Guile. Cada golpe é uma ação do Ash convertida no **tempo do molde**
(`timing='template'`): um passo do KOF por passo do molde, com duração, máscara, marcas, caixas,
comando e som do molde, desenhando a pose do SVC no mesmo ponto da animação; registros
encadeados pelo bit 13 viram camadas; `cancels=False` tira os cancelamentos do molde (ADR 0003);
`records=[(None, n)]` desenha o quadro vazio. Todo objeto filho dos golpes do molde (Ash:
`$390`-`$3A0`) também precisa ser convertido, senão desenha a pose parada do lutador. O
`svc_solo_slice.py` também grava nos slots 8-11 as paletas de efeito do SVC
(`ID x $40 + $1300 + 0..3`). A opção `KOF_REHEARSAL_OBJECTS=<id>` do monitor lista os objetos do
lutador. `guile-moveset-match.txt` é a luta de equipe por roteiro com o repertório. Ver o
[roteiro de importação](../../../docs/specs/first-svc-character-import/import-playbook.md).


O `prepare_workspace.py` copia uma pasta de ROMs já preparada para uma pasta
nova dentro de `private/`. Os arquivos são independentes, então alterações
posteriores no programa experimental não mudam o controle original. O comando
recusa um destino existente e origens com links simbólicos. Os dois caminhos
devem ficar em `private/`. Ele apenas prepara os arquivos: não compila o jogo
nem acrescenta um lutador.

Use o comando acima no PowerShell. Se a cópia falhar, inspecione qualquer pasta
parcial antes de removê-la e tentar novamente. Nunca adicione seu conteúdo ao git.

### Relocação intermediária de tabelas

O `relocate_action_tables.py` grava uma **nova imagem de programa incompleta**
em `private/`. Ele move nove tabelas com linhas de 64 bytes, seis com linhas
de 4 bytes, uma com linhas de 80 bytes e uma matriz de dois lutadores nas duas
dimensões para espaço fixo, ajusta os leitores identificados e copia as linhas
de um lutador original escolhido para o ID `$30`. Também copia as entradas da
tabela principal, do diretório de scripts de golpes, das quatro tabelas de
paleta e dos dois diretórios com banco;
essas entradas ainda apontam para os dados do lutador original. As 37 linhas
originais e os demais valores indexados são preservados, salvo onde são criadas
a linha ou a coluna `$30`. Kyo tem ID `$1E`. O
comando confere o SHA-256 exato da entrada, as referências esperadas e o espaço
livre antes de escrever; recusa uma saída existente. Use o bloco em inglês acima
com o hash do controle conhecido. Entrada e saída ficam em `private/`.

Essa imagem ainda não oferece o novo lutador: faltam as demais tabelas, os
limites, a seleção, os gráficos e o atalho de lutador solo. Não a use como
build do ensaio.

O `relocate_frames.py` recebe essa imagem intermediária e coloca o diretório de
quadros do lutador escolhido num banco próprio, por decisão do dono (ticket 15):
todos os diretórios originais dividem um banco cujos 8 KiB finais são RAM do
NEO-PVC, então não há espaço ali. `--file-offset` indica a posição da cópia no
arquivo do programa; precisa ser par, depois do banco de quadros (`0x300000` em
diante), dentro do programa, caber numa janela abaixo da RAM do PVC e estar livre
(`$FF`). O Ensaio usa `0x700000`. A cópia preserva o cabeçalho de paleta de cada
quadro e aumenta os índices de tile decodificados em `$80000`. A ferramenta grava
uma tabela de bancos de 64 entradas em `$53340` (banco de quadros para todo ID
menos o `$30`) e três rotinas em `$53440`: as três camadas da busca de quadros
escolhem o banco do objeto e marcam o ponteiro de quadro de banco próprio com o
ID no byte de cima (ignorado pelo barramento de 24 bits), e as três camadas do
desenhista escolhem o banco indicado por esse byte. O banco de quadros e sua
tabela de diretórios não mudam. Confere a identidade da entrada, cada ponto de
leitura e a área vazia da tabela, e recusa formatos desconhecidos ou incompletos.
Depois, recompile o código nativo. Ainda não é jogável: é necessário um
descritor de 128 MiB que carregue os quatro pares gráficos novamente e concluir
o restante do trabalho de IDs e seleção. O `rehearsal_descriptor.py` cria um
descritor privado separado com essas referências duplicadas, sem copiar arquivos
do jogo; sua saída precisa ser compilada com o player. Nenhuma das ferramentas
altera a própria entrada.

O `rehearsal_palettes.py` cria quatro blocos privados de 16 slots de paleta
para o clone e aponta somente o ID `$30` para eles. Por instrução do dono
específica deste Ensaio, as quatro variantes são alteradas: A/C partem do A
original e B/D do B original, com sentidos opostos em cada par. Entradas
coloridas giram 30 graus de matiz, as neutras recebem uma leve tonalidade
vermelha ou azul, e cada canal de 5 bits varia até três níveis. A entrada zero
e o bit escuro são preservados. Essa regra ampliada vale **só para o clone do
Kyo**, não para a conversão aprovada do Guile. Ela gera candidatas; não comprova
o mapeamento dos slots nem o resultado na tela.

O `selection_table.py` prepara uma imagem separada do programa, copiando as 39
células existentes para uma tabela maior com seis células provisórias em duas
novas linhas. A primeira contém `$30`; as outras cinco são aleatórias, não
importados implementados. Ele aumenta os limites do cursor e usa uma rotina
68000 privada para alcançar a nova tabela. Isso **ainda não** implementa o
interruptor, a apresentação nem todos os limites de ID, portanto não é uma rota
de seleção concluída.

Para um futuro build manual, o `manual_keys.py` prepara o fonte SDL privado com
o teclado P1 do dono. `monitor_hook.py`, a opção CMake
`KOF2003_REHEARSAL_MONITOR` e `rehearsal_monitor.c` permitem um registro opcional
das mudanças nas equipes, das entradas do P1 e de sinais periódicos de execução
quando a variável de ambiente `KOF_REHEARSAL_MONITOR` está definida. Defina
também `KOF_REHEARSAL_TRACE` para incluir o estado de um objeto do P1 a cada
quadro. Mantenha stderr e capturas em
`private/`. A sonda só liga com a opção de build e a variável; ela não comprova
que a luta terminou normalmente.
O `replay_recording.py LOG_PRIVADO NOVO_ROTEIRO_PRIVADO` converte uma sessão
com rastreio, concluída ou interrompida, em intervalos de entrada para o player
nativo. Ele exige eventos de entrada e registros por quadro; preserva direções,
botões, start e ficha do P1; e recusa logs fora de ordem, sem os registros
necessários, ou com saída já existente. Não grava entradas do P2, select, serviço ou teste. Os dois caminhos precisam
ficar em `private/`.
Para a conferência de lutador solo apenas de desenvolvimento, defina
`KOF_REHEARSAL_LONE_ID` com o ID escolhido (por exemplo `0x30`). Depois que esse
ID for escolhido como primeiro lutador do P1 e as duas cópias da equipe
coincidirem, a sonda esvazia as duas vagas restantes do P1 uma vez por processo.
É um auxílio de teste, não o fluxo normal de seleção; sem a opção ela não grava
na memória da equipe. Uma verificação por roteiro no interpretador chegou à
tela normal de vencedor após uma derrota; a validação nativa segue em aberto.
O `wire_slot_lookups.py` recebe a imagem depois do `relocate_action_tables.py`
(e do passo de seleção) e grava uma nova imagem privada: sobe quatro travas de
ID, move as duas tabelas de intro especial para 64 linhas, copia a entrada do
lutador de origem para o `$30` nas tabelas de 64 entradas com padrão comum e
acrescenta o mapa de apresentação. Toda busca da tela de seleção e do nome sob as
barras que só trata IDs até `$24` (pontos `$9042`, `$9124`, `$91FE`, `$9338`,
`$9E00`, `$9F26`, `$1F886`) passa a saltar para um trampolim pequeno que mapeia o
ID por uma tabela de 64 bytes em `$53100` (identidade, `$30` = lutador de origem)
antes de repetir as instruções deslocadas; a rotina fica em `$53140` e os
trampolins a partir de `$53150`. Confere os bytes esperados de cada ponto e que
`$53100`–`$531FF` está vazio, e recusa ID de origem `$22`–`$24` (entradas
ocultas). Rode os testes numa pasta onde arquivos temporários possam ser apagados.

O `map_victory_screen.py` recebe a imagem depois do `wire_slot_lookups.py` e grava
uma nova imagem privada. A tela de vitória copia os três bytes da equipe vencedora
(bits de cor nos bits 7-6, ID do lutador nos bits 5-0) da lista de equipes da
luta para um objeto próprio em `$E202` e depois busca sprite do vencedor, frase
de vitória e placa de nome por esse ID; essas tabelas só cobrem o elenco
original, então o `$30` lia além do fim. A ferramenta troca essa cópia de seis
bytes por uma chamada a uma rotina curta em `$53200` que preserva os bits de cor
e mapeia o ID pelo mapa de apresentação em `$53100`; assim o lutador importado
vence como o lutador de origem e aparece como ele na placa quando um colega
vence. Confere os bytes esperados do ponto, que a rotina do mapa de apresentação
existe e que `$53200`–`$5323F` está vazio. Não acrescenta arte, paleta nem frase
própria, e o cenário da luta e o fundo da vitória continuam seguindo o ID do
líder.

O `map_intro_opponent.py` recebe a imagem depois do `map_victory_screen.py` e grava
uma nova imagem privada. A escolha da intro especial (rotina `$40BCA`) lê o ID do
outro lutador em `$40BE2` e o procura, como ID literal ou por código de grupo, na
linha do lutador cuja intro é escolhida; os pares de rivais são escritos assim (a
linha do Iori Yagami cita o Kyo Kusanagi), então, com o `$30` importado como outro
lutador, o original recebia a intro padrão e a luta se afastava da mesma luta
contra o Kyo original. A ferramenta troca os oito bytes dessa leitura e a instrução
seguinte por uma chamada a uma rotina curta em `$53240` que os repete com o ID
mapeado pelo mapa de apresentação em `$53100`; os originais mapeiam para si mesmos e
o `$30` é reconhecido como o lutador de origem. Confere os bytes esperados do ponto,
que o mapa é o que o `wire_slot_lookups.py` grava e que `$53240`–`$5327F` está vazio.
A entrada do `$30` no mapa é ao mesmo tempo a origem da apresentação e a identidade
de rival.

```powershell
python tools/kof2003/import_slot/map_intro_opponent.py $in $out --sha256 $hash
```

O `map_fighter_handlers.py` recebe a imagem depois do `map_intro_opponent.py` e grava
uma nova imagem privada. Dois despachantes (`$2B30E` e `$2B432`) escolhem a tabela de
rotinas do próprio lutador pelo ID, indexando uma tabela de ponteiros (`$2B336` e
`$2B45A`) por `4 * (ID & $3F)`. Na ROM original, as entradas acima de `$24` compartilhavam
valores padrão provisórios (`$000A1106` e `$000A1116`) que invadiam os golpes da Maki para
índices de rotina maiores que zero; num replay gravado do Orochinagi no clone do Kyo, as
chamas ficavam na tela. A ferramenta dá ao ID importado (padrão `$30`) entradas próprias nas
duas tabelas: por padrão (ou com `--stub`), aponta ambas as tabelas para uma tabela stub neutra
e segura em espaço fixo livre (`$53600`), onde todos os 1.024 ponteiros de rotina levam a um
`rts` seguro (`$03C670`), garantindo que o Guile não execute golpes do Kyo nem crie efeitos
alheios; com `--fighter-id`, copia os ponteiros de rotina do lutador de origem para o slot
importado (para modo clone). Ambos os despachantes usam a aritmética nativa de índice direto,
sem passar pelo mapa de apresentação.

```powershell
python tools/kof2003/import_slot/map_fighter_handlers.py $in $out --sha256 $hash
```

O `map_opponent_rows.py` recebe a imagem depois do `map_fighter_handlers.py` e grava
uma nova imagem privada. Os leitores em `$216AC` e `$21836` indexam linhas de 42 bytes
por adversário (tabelas de 37 linhas) pelo ID do outro lutador, então um ID importado
lia além das tabelas. Por decisão do dono, um ID importado é lido por um proxy: a
ferramenta grava uma tabela de 64 bytes em `$532C0` (identidade de `$00` a `$24`, o valor
de `--proxy` no `$30`, `$1E` nos demais IDs até cada importação escolher o seu) e uma
rotina de 24 bytes em `$53300` que lê o ID do outro lutador, passa pela tabela e devolve
o deslocamento da linha. Os dois leitores chamam essa rotina. A entrada pode ter os
leitores originais (conferidos por impressão digital) ou o antigo remendo de
diagnóstico, que a ferramenta remove de `$52E00`–`$52E11`. Confere que `$532C0`–`$5333F`
está vazio e que `--proxy` é um lutador original. O proxy só escolhe essas linhas;
apresentação, intros de rivais e rotinas por lutador continuam com os próprios mapas.

```powershell
python tools/kof2003/import_slot/map_opponent_rows.py $in $out --sha256 $hash --proxy 0x1E
```

O `map_hitbox_kinds.py` recebe a imagem depois do `map_opponent_rows.py` e grava uma
nova imagem privada. A rotina de colisão lê, em `$15D08` e `$169CA`, uma tabela de 64
ponteiros em `$6C62E` pelo ID do dono da caixa; cada ponteiro leva a um conjunto de 16
bytes de tipos de caixa de golpe. As entradas `$25`–`$3F` compartilham o conjunto do
lutador `$24`, então o `$30` importado classificava as caixas com um conjunto diferente
do Kyo original. A ferramenta copia o ponteiro do lutador de `--fighter-id` para a
entrada `$30`; nada mais muda e nenhum código é acrescentado, então o player nativo não
precisa ser recompilado. Confere que toda entrada sem uso ainda tem o ponteiro do lutador
`$24`, que o `$30` ainda não tem entrada própria, que o lutador de origem tem conjunto
próprio e que cada conjunto original fica na área fixa (abaixo de `$100000`) e fora da
tabela.

```powershell
python tools/kof2003/import_slot/map_hitbox_kinds.py $in $out --sha256 $hash --fighter-id 0x1e
```

O `svc_solo_slice.py` troca o ensaio do Kyo no `$30` pela fatia solo mínima de um
lutador do SVC (ticket 04, fase 3; os valores do Guile ficam no módulo). O comando
`program` recebe a imagem depois do `map_hitbox_kinds.py` e o programa decifrado do SVC
Chaos (exportação do MAME, palavras com bytes trocados) e grava uma nova imagem
privada: a tabela de poses do SVC vira o diretório de quadros do `$30` no banco que o
`relocate_frames.py` deu a ele (registros copiados inteiros, pois o SVC usa os formatos
de quadro do KOF 2003; só o bit 19 dos tiles é ligado, a pose N vira o quadro N e um
quadro vazio vem depois); o `$30` ganha diretório de passos próprio, cópia do lutador
de origem em espaço livre com banco, em que todo passo mostra a pose 0 (camadas extras,
o quadro vazio), menos as ações convertidas, refeitas a partir dos registros de animação
do SVC (durações medidas, pose e deslocamento de cada registro; máscara, bytes de flag,
caixas, comando e som do passo do lutador de origem na mesma posição relativa;
velocidade de caminhada pelo deslocamento medido no SVC); e todos os 16 slots (`$10`-`$1F`)
dos quatro blocos de paleta do `$30` recebem os conjuntos de cores do SVC (variantes 0 e 1
dos conjuntos A e B do SVC; variantes 2 e 3 geradas com a mudança automática de matiz C/D
aprovada no Wayfinder 16). As 33 poses que usam deslocamentos de paleta superiores no
cabeçalho (`$18`–`$1B`) são mapeadas e aceitas. O `--log` grava uma linha por passo
convertido com a regra de cada valor. O comando `graphics` grava um par gráfico privado
só com os tiles do lutador, tirados do par do SVC que os contém (o SHA-256 de cada
entrada é conferido), e o `descriptor` troca um par do descritor de 128 MiB por ele
(par 6 para o Guile: os tiles `$42B6F`-`$45148` passam a ser lidos como
`$C2B6F`-`$C5148`). Depois, recompile o nativo. As caixas ainda são as do lutador
de origem e ainda não há arquivo de correções.

O `name_plate.py` (depois do `svc_solo_slice.py`) dá ao `$30` placa de nome própria na luta,
soletrada com letras recortadas das placas originais (Guile: G de GATO, U de DUOLON, I de
YURI, L e E de LEONA). As placas são sequências de tiles da camada fixa em duas páginas:
`$B00` (jogador 1, nome a 6 px da esquerda) e `$C00` (jogador 2, a 6 px da direita), nos
bancos 0 e 3. A ferramenta grava os tiles novos a partir do código `$B6` nas duas páginas,
dá ao `$30` o código de nome `$4E` em `$6E9D0`, desvia a leitura do texto (`$1ED50`) e da
posição (`$1F8AC`) para duas rotinas em `$53500` e faz a busca da placa em `$53180` parar de
mapear o `$30` para o lutador de origem. Exige recompilar o nativo. As placas da tela de
vitória são desenhadas em outro lugar e não são tratadas.

O `presentation_assets.py` gera e instala os ativos de apresentação de seleção e HUD para
o lutador importado (ID `$30`, ticket 04 fase 4 e wayfinder 12). Ele fornece:
- Retrato grande de seleção: recorte de 56×64 px (duas camadas de 7×8 tiles) sem escala do
  rosto de diálogo pré-luta de 80×96 px do Guile no SVC. Camada 1 codificada no Formato 1
  (paleta `28 + 2 * ID` = `$7C`, tile base `$C2B8A`); Camada 2 no Formato 10 (paleta `29 + 2 * ID` = `$7D`).
- Faixa de seleção de ordem: recorte de 2×7 tiles do mesmo retrato, codificado no Formato 8
  (paleta `20 + 2 * ID` = `$74`, Camada 2 `$75`).
- Ícone de vaga do time: 32×32 px (2×2 tiles) do ícone de grade 32×32 do Guile no SVC
  (`0x6CD96`, `0x6CD97`, `0x6CD9A`, `0x6CD9B`), centralizado na vaga do HUD de seleção,
  codificado no Formato 8 (paleta `$7C`).
O comando `report` inspeciona dimensões e alocações de paleta, e `install` valida e instala
os registros de quadro de apresentação na imagem do programa.

```powershell
python tools/kof2003/import_slot/presentation_assets.py report --fighter-id 0x30
python tools/kof2003/import_slot/presentation_assets.py install $in $out --sha256 $hash --fighter-id 0x30
```

O `universal_actions.py` (ticket 04, fase 5) define e instala as ações universais de combate para o lutador importado no ID `$30`, convertendo 61 ações integradas ao `svc_solo_slice.py`:
- Corrida ($44-$46) e Passo para Trás ($47-$49) (Wayfinder 09): Ciclo de corrida é o candidato A, 6 poses de 4 quadros cada (24 quadros totais, poses 50-55), descartando a pose inicial de 1 quadro (alocada na partida $44); Passo para trás reajustado a partir do saltinho de 7 registros do SVC ($47 partida, $48 salto de 20 quadros, $49 pouso).
- Quatro Pulos ($03-$32) (Wayfinder 10): Pulo normal, super pulo, pulo baixo (hop) e super pulo baixo (hyper hop) nas direções neutra, frente e trás, reescalonados em altura e duração com mudanças de pose proporcionais aos intervalos de troca de sprite do KOF 2003 (incluindo flag de espelhamento H $8000 no pulo para frente).
- Esquivas Evasivas e Esquiva de Guard Cancel ($4A-$4C, $4D-$4F) (ADR 0002 e Wayfinder 17): Derivadas da recuperação de queda do Guile (poses 16 e 17); esquiva para trás toca a recuperação para frente, esquiva para frente toca ao contrário; o KOF 2003 define deslocamento, invencibilidade e duração (32 quadros totais).
- Golpe de Guard Cancel ($83) (Wayfinder 11): Golpe C+D de Guard Cancel do próprio Guile no SVC, 15 poses em 42 quadros, mapeado para Estado $47 / Ação $83.


O `pvc_byte_writes.py` é um ajuste do runtime, não um passo da imagem do
programa. No runtime fixado, o pack e o unpack de cor do chip NEO-PVC só rodam
em escritas de 16 bits, mas o jogo preenche essas entradas com escritas de byte;
por isso todo fade de paleta saía zerado e os sprites viravam silhuetas chapadas.
A ferramenta copia o `bus.c` do runtime para um arquivo privado novo, com o
tratador de byte disparando as mesmas ações de pack, unpack e troca de banco do
tratador de palavra. Confere o SHA-256 do arquivo, recusa caminhos fora de
`private/` e arquivo já corrigido, e mantém as quebras de linha. O player v0.1.0
publicado e o `main` do upstream têm o mesmo defeito.

O `build_candidate.py` automatiza a montagem completa e reproduzível de uma área de trabalho candidata sob `private/` a partir de uma pasta de controle base do MVS. Ele encadeia a preparação do espaço, as ferramentas de transformação de ROM (`relocate_action_tables.py`, `relocate_frames.py`, `rehearsal_palettes.py`, `selection_table.py`, `wire_slot_lookups.py`, `map_victory_screen.py`, `map_intro_opponent.py`, `map_fighter_handlers.py`, `map_opponent_rows.py`, `map_hitbox_kinds.py`, `svc_solo_slice.py`, `presentation_assets.py` e `name_plate.py`), ampliação do descritor de porta com `rehearsal_descriptor.py`, configuração do runtime e compilação CMake.

```powershell
python tools/kof2003/import_slot/build_candidate.py `
  --control-roms private/work/mvs-control-v0.1.0/roms `
  --dest-dir private/work/first-import/cand-phase6 `
  --svc-program private/work/first-import/svc/svc-p1.bin `
  --svc-c5 private/work/first-import/svc/269-c5.bin `
  --svc-c6 private/work/first-import/svc/269-c6.bin `
  --compile
```

O `guile-team-match.txt` é uma gravação de entrada por script de 10.500 quadros a partir do boot a frio, percorrendo o fluxo normal de seleção (escolhendo Guile no `$30` como líder da equipe do P1, seguido por Kyo e Terry, e P2 escolhendo 3 lutadores originais) e executando uma luta em equipe completa até a tela normal de vitória, sem recorrer a atalhos de desenvolvimento para luta solo.

### Recriar a candidata experimental atual

O bloco PowerShell em inglês cria uma pasta privada nova sem sobrescrever o
controle. Execute-o a partir da raiz do repositório no PowerShell 7.4 ou mais
recente, com os caminhos e versões fixadas no guia de build do Windows. A imagem
continua experimental: apresentação e comportamento estão em aberto e o gate
de paletas do Guile não foi satisfeito. O perfil copiado é apenas ponto de
partida e não garante cobertura nativa completa. Imagens geradas, descritor,
executável, perfil e logs ficam na pasta privada criada e nunca entram no git.
Para teste manual monitorado, use o executável e as ROMs dessa candidata, ligue
a opção CMake e as variáveis de ambiente descritas acima e redirecione stderr
para um log privado.
