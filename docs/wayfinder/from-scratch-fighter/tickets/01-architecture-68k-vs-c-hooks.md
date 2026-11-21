---
id: 01
title: "Core Architecture: 68k binary ROM tables vs Native C dispatch hooks"
label: wayfinder:grilling
mode: HITL
status: open
assignee: ""
blocked_by: []
---

# 01 Core Architecture: 68k binary ROM tables vs Native C dispatch hooks

## Question

Where should the custom/from-scratch fighter logic physically execute: as synthetic 68000 binary data/routines patched into the ROM image, or as high-level C dispatch hooks in the native recomp runtime (`src/exec.c`)?

### Context and Trade-offs (from Research 01):
1. **The 68000 ROM Path (current approach):**
   - *How it works:* Build tools (`tools/kof2003/`) generate binary tables and inject them into relocated slots in the decrypted ROM image.
   - *Pros:* Fully compatible with the existing `--verify` oracle (every instruction is mirrored in Musashi).
   - *Cons:* Extremely low-level; high friction. Every custom projectile offset, cancel window, or state flag requires reverse-engineering SNK's exact binary formats and bytecode layouts.
2. **The Native C Hook Path:**
   - *How it works:* The recomp runtime's dispatcher (`src/exec.c`) routes calls through function pointers (`s_tab_fixed`, `s_tab_bank`). We can intercept a fighter's own routine addresses and run plain C code that manipulates the Neo Geo work RAM structs directly.
   - *Pros:* Dramatically lowers friction. Special moves, projectile logic, and timers can be written in readable C without wrestling with 68k assembly.
   - *Cons:* `--verify` cannot check these routines against ROM bytecode (requires a bypass/whitelist for hooked addresses).

_PT-BR: Onde a lógica dos golpes e estados próprios do lutador deve executar: como dados/rotinas binárias de 68000 remendadas na ROM, ou como ganchos (hooks) em C nativo no dispatcher do executável (`src/exec.c`)?_
