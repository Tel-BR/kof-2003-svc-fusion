# Research 01 · Fronts to reduce low-level blocking work on KOF 2003

Researched 2026-11-21. Primary sources inspected: `private/work/samsho-runtime-source/neogeorecomp` (`docs/recompiler.md`, `src/exec.c`, `include/neogeorecomp/recomp.h`), `docs/wayfinder/guile-adelheid-slot/tickets/23-romhack-prior-art.md`, `peon2/fbneo-training-mode` (`hitboxes/kof2003-hitboxes.lua`, `games/kof2003/kof2003.lua`), MAME cheat references, and NeoGeo reversing tools (`NationalSecurityAgency/ghidra`, `neogeodev/IDANeoGeo`, `hippietrail/RetroGhidra`). No game data is included.

## Summary (English)

1. **No public KOF 2003 disassembly, symbol table, or character editor exists.** Community knowledge of KOF 2003 internals is limited to:
   - `peon2/fbneo-training-mode` (`kof2003.lua`, `kof2003-hitboxes.lua`): team active index (`0x107D1A`/`B`), PVC RAM health/meter (`0x2FE800..0x2FEF1D`), object pointer array (`0x107D1C`, 16 entries), coordinates (`+0x24`, `+0x28`), active box bitmask (`+0x4F`), pushbox (`+0xB8`), and 4 collision boxes (`+0xA0..+0xB2`).
   - MAME cheat databases: timer (`0x107D62`), PVC RAM flags such as "Always Change OK" (`0x2FE806`/`0x2FEC06`) and stun (`0x2FE921..0x2FEF21`).
   - Hardware documentation (`neogeodev.org`, `omegakatana92`): NEO-PVC protection and bankswitching registers (`$2FE000–$2FFFFF`).
2. **Why KOF 2003 feels so low-level today (confirmed in `neogeorecomp`):**
   - `m68krecomp` translates 68000 machine code instruction-by-instruction into flat C blocks (`L_XXXXXX:`) operating on emulated `CPU.d[]`, `CPU.a[]`, and `bus` reads/writes (`docs/recompiler.md`).
   - `--verify` cross-checks every native block against the Musashi 68k interpreter running the ROM, which forced recent fixes to be written as 68k patches/tables inside the ROM image.
3. **Three concrete fronts that remove or reduce low-level 68k work:**
   - **Front A — Native C dispatch hooks in `src/exec.c` (instead of writing 68k assembly):** `exec.c` routes every routine call (`JSR`/`JMP`/`RTS`) through flat function-pointer tables (`s_tab_fixed`, `s_tab_bank`, `s_tab_bios`). Replacing or hooking a specific routine address in C lets us write complex fighter logic (e.g., custom projectiles, charge states, or special-move state machines) in **normal C** reading/writing work RAM, instead of hand-assembling 68000 opcodes. *Trade-off:* hooked C routines have no matching 68k ROM bytes, so `--verify` must bypass or whitelist hooked entries while keeping `--verify` active for the rest of the game.
   - **Front B — Ghidra 68000 decompiler + shared symbol database (instead of reading flat `m68krecomp` blocks):** Ghidra ships a built-in Motorola 68000 processor module (`NationalSecurityAgency/ghidra`), and `neogeodev/IDANeoGeo` / `hippietrail/RetroGhidra` document Neo Geo binary layouts. Loading the decrypted KOF 2003 image (`$000000` prom, `$200000` bank, `$100000` WORKRAM, `$2FE000` PVC RAM) into Ghidra gives pseudo-C decompilation and typed fighter structs (`+0x24`, `+0x28`, `+0xA0..+0xB8`), turning one-off reverse engineering into a reusable symbol map for Ticket 07.
   - **Front C — Data-driven Python compilers (extending `tools/kof2003/`):** Keep 68k/binary details encapsulated inside Python table builders (Ticket 08) fed by structured MAME captures, so adding or tuning a fighter happens in high-level tables rather than hex offsets.

---

## Resumo (PT-BR)

1. **Não existe disassembly comentado, tabela de símbolos nem editor de personagens público para o KOF 2003.** O que a comunidade documenta sobre os internos do KOF 2003 resume-se a:
   - `peon2/fbneo-training-mode` (`kof2003.lua`, `kof2003-hitboxes.lua`): índice do membro ativo (`0x107D1A`/`B`), vida/barra na RAM do PVC (`0x2FE800..0x2FEF1D`), array de ponteiros de objetos (`0x107D1C`, 16 entradas), coordenadas (`+0x24`, `+0x28`), máscara de caixas (`+0x4F`), pushbox (`+0xB8`) e 4 caixas (`+0xA0..+0xB2`).
   - Cheats do MAME: timer (`0x107D62`), flags na RAM do PVC como "Always Change OK" (`0x2FE806`/`0x2FEC06`) e stun (`0x2FE921..0x2FEF21`).
   - Documentação de hardware (`neogeodev.org`, `omegakatana92`): proteção NEO-PVC e registradores de bankswitching (`$2FE000–$2FFFFF`).
2. **Por que o KOF 2003 exige tanto baixo nível hoje (confirmado no `neogeorecomp`):**
   - O `m68krecomp` traduz código de máquina 68000 instrução por instrução para blocos C planos (`L_XXXXXX:`) manipulando `CPU.d[]`, `CPU.a[]` e acessos ao `bus` (`docs/recompiler.md`).
   - O `--verify` compara cada bloco nativo contra o interpretador Musashi rodando a ROM, o que até agora incentivou remendos diretamente em 68k/bytes dentro da imagem da ROM.
3. **Três frentes concretas para reduzir ou eliminar o trabalho bloqueante em baixo nível:**
   - **Frente A — Hooks nativos em C no dispatcher `src/exec.c` (em vez de assembly 68000):** o `exec.c` roteia toda chamada (`JSR`/`JMP`/`RTS`) por tabelas de ponteiros de função (`s_tab_fixed`, `s_tab_bank`, `s_tab_bios`). Interceptar ou substituir um endereço de rotina diretamente em C permite escrever lógica complexa de lutador (projéteis, estados de carga, máquinas de estado especiais) em **C comum**, sem montar opcodes 68000 à mão. *Contrapartida:* rotinas substituídas em C não existem na ROM original, então o `--verify` precisa ignorar/isolar esses endereços específicos enquanto continua validando todo o resto do jogo.
   - **Frente B — Decompilador 68000 no Ghidra + mapa de símbolos compartilhado (em vez de ler blocos planos do `m68krecomp`):** o Ghidra já vem com suporte nativo ao Motorola 68000 (`NationalSecurityAgency/ghidra`), e `neogeodev/IDANeoGeo` / `hippietrail/RetroGhidra` documentam o layout binário do Neo Geo. Carregar a imagem decriptada do KOF 2003 no Ghidra (`$000000` prom, `$200000` bank, `$100000` WORKRAM, `$2FE000` PVC RAM) gera pseudo-C legível e structs tipadas de lutador, acelerando o mapeamento das rotinas genéricas (Ticket 07).
   - **Frente C — Compiladores orientados a dados em Python (estendendo `tools/kof2003/`):** encapsular os offsets e formatos binários nos geradores Python (Ticket 08) alimentados pela captura do MAME, mantendo a adição e o ajuste de lutadores em tabelas de alto nível.

---

## Sources

- `sp00nznet/neogeorecomp` (`docs/recompiler.md`, `src/exec.c`, `include/neogeorecomp/recomp.h`) — inspected locally in `private/work/samsho-runtime-source/neogeorecomp/`
- `peon2/fbneo-training-mode` (`games/kof2003/kof2003.lua`, `hitboxes/kof2003-hitboxes.lua`): https://github.com/peon2/fbneo-training-mode
- `NationalSecurityAgency/ghidra` (68000 processor module): https://github.com/NationalSecurityAgency/ghidra
- `neogeodev/IDANeoGeo`: https://github.com/neogeodev/IDANeoGeo
- `hippietrail/RetroGhidra`: https://github.com/hippietrail/RetroGhidra
- `neogeodev.org` (NEO-PVC & 68k memory map): https://wiki.neogeodev.org/index.php?title=NEO-PVC
- Prior repo research: [23-romhack-prior-art.md](../../guile-adelheid-slot/tickets/23-romhack-prior-art.md)
