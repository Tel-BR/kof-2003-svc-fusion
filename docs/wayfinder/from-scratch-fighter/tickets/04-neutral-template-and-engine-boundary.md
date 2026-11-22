---
id: 04
title: "Define neutral template and isolate KOF 2003 generic engine routines"
label: wayfinder:research
mode: AFK
status: closed
assignee: antigravity
blocked_by: ["01"]
research: docs/wayfinder/from-scratch-fighter/research/04-neutral-template-and-engine-boundary.md
---

# 04 Define neutral template and isolate KOF 2003 generic engine routines

## Question

How can an Imported Character bind to KOF 2003's universal engine routines (walking, jumping, guarding, knockdown, tagging) without inheriting character-specific quirks from a template fighter (such as Ash's green fire palettes, Sans-Culotte timers, or custom projectile logic)?

### Goals (under [ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md)):
1. Identify the exact KOF 2003 generic 68000 engine routines shared across all original fighters for universal states (`$00`–`$6F`) and the shared 68000 helper subroutines (such as action/step-script initialization and child-object spawning) that Native C Dispatch Hooks can tail-call.
2. Specify the sanitized per-fighter 721-entry state-handler table (`$704A2`) and command list layout that strips out all Template Fighter side effects (Ash's green flame palettes, Sans-Culotte timers, residual child objects) and binds character-specific states (`$70+`) — plus any overridden universal state (e.g. non-standard jump physics) — to synthetic hook addresses routed in `src/exec.c` and tracked under `src/`.
3. Map the KOF 2003 Work RAM (`$101080`, `$107D1C`) and PVC RAM fields needed by the tracked C struct accessors in `src/`.

_PT-BR: Como conectar um Personagem Importado às rotinas universais do motor do KOF 2003 (andar, pular, defender, cair, troca de tag) sem herdar comportamentos específicos de um molde (como chamas verdes do Ash, temporizadores do Sans-Culotte ou lógica de tiros), mapeando as sub-rotinas 68000 compartilhadas, a tabela de 721 estados sanitizada para os Ganchos Nativos de Despacho em C ([ADR 0004](../../../adr/0004-hybrid-rom-data-and-native-c-hooks.md)) e os campos de Work RAM para os cabeçalhos em `src/`?_

## Resolution

Verified against the decrypted KOF 2003 P-ROM (`271-pd.bin`), fixed-bank code (`$000000`–`$0FFFFF`), and runtime dispatcher (`src/exec.c`, `include/neogeorecomp/bus.h`, `include/neogeorecomp/cpu.h`). Full findings and C headers: [04-neutral-template-and-engine-boundary.md](../research/04-neutral-template-and-engine-boundary.md).

1. **Universal 68000 Engine Handlers (`$000`–`$06F` and `$0C0`–`$2C4`) & Shared Helpers:**
   - **State-Handler Directory (`$0704A2`):** Each fighter's main state table is preceded in ROM by its `"BULLET S"` projectile state table (`$079672[ID]`) and `"EFFECT S"` visual-effect state table (`$079772[ID]`). On team creation (`$023BEA`), the active leader (`$023C08`) loads offset `+$300` (entry `$0C0` = `$0409CC`) and standby teammates (`$023D38`, `$023E4E`) load offset `+$304` (entry `$0C1` = `$040C50`).
   - **Universal Consistency:** Across all 37 original fighters (`$00`–`$24`), **110 of the 112 states in `$000`–`$06F` are 100% identical** (only `$025` differs in 4 wall-jump fighters `$01, $13, $18, $1A` using `$026350` vs canonical `$02580A`; and `$026` differs in `$0B` using `$02F10C` vs canonical `$02580A`), and **all 517 states in `$0C0`–`$2C4` are 100% identical (`0` differences)**.
   - **Universal Normal & Tag States:** Standing normals `$040`–`$04B` share universal handler `$025B54` (indexing action table `$025BBC` by `state - $40`, where `$047 -> action $083`); crouching and jumping normals `$04C`–`$05B` share `$025BDC`; Multi-Shift tag states use `$038` (`$0252A6`), `$039` (`$02543E`), `$03F` (`$0252D6`), `$060` (`$0252BE`), and `$061` (`$02544E`); Guard Cancel CD blowback is state `$062` (`$0269F4` -> `action $05E`).
   - **Shared 68000 Helper Register Contracts (`A4` = current object, `A5 = $108000`):**
     - State transition: `$02732A` (`D0.w` -> `+$140(A4)`) and `$026A3C` (commits `D0.w` to `+$20(A4)` and loads `$704A2[ID][D0.w]` into `+$00(A4)`).
     - Action / step-script initialization & stepping: `$0272FC` (`D0.w` -> `+$22(A4)`, sets `+$0E` bit 0, clears bit 4), `$0106D8` (returns `D0.w = -1` when step script ends), and frame epilogue `$026F50` (`$010542` -> `$0109F4`, dispatching `$010EBC` step commands including `$06` `SET_VELOCITY` at `$01110A`).
     - Facing & physics: `$027420` (loads opponent into `A3`), `$0274C0` (updates `+$0F` bit 1 facing right/left), `$02712E` (integrates `vel_x`/`vel_y`/`acc_x`/`acc_y` into `16.16` `pos_x` `+$24` and `pos_y` `+$28` where `Y = 0` is ground and `+Y` is upward, clamps stage X via `$0271FC`, sets `+$0C` bit 6 on landing).
     - Child-object / projectile spawners & deallocators: `$00FEDE` / `$00FFC8` (master `$300`-byte object allocator/deallocator using free-list ring at `$107C00`–`$107CA3`), `$02A0A2` (spawns `"BULLET S"` projectile with relative pixel offsets `D2.w = dx, D3.w = dy` via `$02A010` and registers in the 4-slot table `$107D2C`/`$107D4C`), `$02A1AE` (safe projectile despawner that clears the `$107D2C`/`$107D4C` slot before `$00FFC8`), `$02A4F6` (`"EFFECT S"` spawner), `$0286FE` (shadow trail spawner), and `$016A70` (`D0.w` sound request).

2. **Root Causes of Template Quirks & Sanitized Neutral Template Layout (`$054600`–`$0553FF`):**
   - **Root Causes of Ash (`$00`) Artifacts:**
     1. *Green flame burn on hit/supers:* Caused by (a) bits 3–5 (`mask $38`, value `3` = `$18`) of step flag byte 0 (`+$50`) in Ash's step scripts, which causes `$040476` to write `$0A5BAE[2] = $7D` (Ash green fire palette) into victim `+$91` and `$0417B6` to spawn green flame tasks (`TOOLTASK $0045`); (b) odd step commands (`control_b & $3F`, e.g. `$1B`, `$19`) branching to `$010FBC -> $0414DE` to spawn Ash flame effect `$001B`; and (c) Ash's state `$87` move script (`$0104`) spawning Ash Bullet State `$04` (`action $391` green fireball).
     2. *Sans-Culotte (`$86`) black blink and charge removal:* State `$86`'s move script (`$0204`) calls Routine Table 1 `RT1[0]` (`$02B7BE` -> `$027F08(600, 1)`), setting `(+$DD, A4) = $09` (`mode = 1`) for 600 frames, which writes tint `$0E` to `(+$92, A4)` every frame (`$027FB4`) and switches `$029482` to sub-list `1` of `$079872` (Ash's uncharged command list).
     3. *Floor-level Sonic Boom (`Y = 0`):* KOF 2003 fighter origin `+$28` is at ground level (`Y = 0`) and Ash's Ventôse passes `D2 = 0, D3 = 0`, whereas SVC Chaos centers Sonic Boom poses around chest height (`D2 = +28, D3 = +56`).
     4. *Hardcoded ID checks:* Fixed ROM contains hardcoded checks for `ID == $00` (`$03D5FA`) and other original IDs, but **zero** checks for `ID == $30` (or `$25`–`$3E`).
   - **Neutral Template Fixed-ROM Allocation for Slot `$30` (`$054600`–`$0553FF`, verified 100% `$FF` in `271-pd.bin`):**
     - `$053600`–`$0545FF` (`4,096` B): Shared 1,024-entry `RTS` (`$03C670`) stub table for `$02B336[$30]` and `$02B45A[$30]`.
     - `$054600`–`$055143` (`2,884` B): Dedicated 721-entry state-handler table for `$0704A2[$30]` (`$000`–`$06F` and `$0C0`–`$2C4` set to canonical universal handlers; `$070`–`$0BF` and `$2C5`–`$2D0` set to `$02580A` or synthetic hook addresses).
     - `$055144`–`$0551C3` (`128` B): Dedicated 16-entry `"BULLET S"` (`$079672[$30]`, default `$02A1AE`) and 16-entry `"EFFECT S"` (`$079772[$30]`, default `$00FFC8`) tables.
     - `$0551C4`–`$0551FF` (`60` B): Clean neutral command lists for `$079872[$30]` (empty `$FFFF` terminator or C hook) and `$0798F2[$30]`.
     - `$055200`–`$0553FF` (`512` B): 256 synthetic 68000 hook slots (2-byte stride, filled with `RTS` `$4E75` in ROM) routed to Native C functions in `s_tab_fixed[pc >> 1]` (`src/exec.c`) and whitelisted in `--verify`.
   - **Step-Script Sanitization Rules:** Clear elemental burn bits (`flags[0] &= ~0x38`) on every step, and convert odd step commands (`control_b & 0x3F`) to their paired even velocity command while stripping the 4 trailing `$010FBC` effect-spawn operand bytes.

3. **Work RAM (`$100000`–`$10FFFF`) & NEO-PVC RAM (`$2FE000`–`$2FFFFF`) Map for Tracked `src/` Headers:**
   - Mapped the complete `$300`-byte Fighter/Child Object struct (`+0x00`..`+0x17C`), the 16-entry active entity and 4-projectile pointer array (`$107D1C`–`$107D5B`), the live facing-normalized input descriptors (`$107D7A`/`$107D82` `+$04` held, `+$05` edge) and 64-frame input history ring buffers (`$107D8A`/`$107DCC`), and the NEO-PVC team power gauge/stock headers (`$2FE800`/`$2FEC00`) and per-member HP/Guard/Stun blocks (`$2FE900`..`$2FEF00`), codified in `src/kof2003_ram.h` and `src/kof2003_hooks.h`.

---

### Resolução (PT-BR)

Verificado diretamente na P-ROM decriptada do KOF 2003 (`271-pd.bin`), no código do banco fixo (`$000000`–`$0FFFFF`) e no dispatcher do runtime (`src/exec.c`, `include/neogeorecomp/bus.h`, `include/neogeorecomp/cpu.h`). Pesquisa completa e cabeçalhos C: [04-neutral-template-and-engine-boundary.md](../research/04-neutral-template-and-engine-boundary.md).

1. **Rotinas Universais 68000 do Motor (`$000`–`$06F` e `$0C0`–`$2C4`) e Sub-rotinas Auxiliares:**
   - **Diretório de Estados (`$0704A2`):** A tabela principal de cada lutador é precedida na ROM pela tabela de estados de projétil `"BULLET S"` (`$079672[ID]`) e pela tabela de efeitos visuais `"EFFECT S"` (`$079772[ID]`). Na criação das equipes (`$023BEA`), o líder ativo (`$023C08`) lê `+$300` (estado `$0C0` = `$0409CC`) e os parceiros em espera (`$023D38`, `$023E4E`) leem `+$304` (estado `$0C1` = `$040C50`).
   - **Consistência Universal:** Em todos os 37 lutadores originais (`$00`–`$24`), **110 dos 112 estados em `$000`–`$06F` são 100% idênticos** (apenas `$025` varia em 4 lutadores com pulo na parede `$01, $13, $18, $1A` usando `$026350` vs `$02580A` canônico; e `$026` varia no ID `$0B` usando `$02F10C` vs `$02580A` canônico), e **todos os 517 estados em `$0C0`–`$2C4` são 100% idênticos (`0` diferenças)**.
   - **Normais e Trocas Universais:** Os normais em pé `$040`–`$04B` compartilham o handler universal `$025B54` (indexando `$025BBC` por `state - $40`, onde `$047 -> action $083`); os normais agachados e aéreos `$04C`–`$05B` compartilham `$025BDC`; as trocas Multi-Shift usam `$038` (`$0252A6`), `$039` (`$02543E`), `$03F` (`$0252D6`), `$060` (`$0252BE`) e `$061` (`$02544E`); o Guard Cancel CD (Blowback) é o estado `$062` (`$0269F4` -> `action $05E`).
   - **Contratos das Sub-rotinas Auxiliares 68000 (`A4` = objeto atual, `A5 = $108000`):** Documentados os contratos exatos para transição de estado (`$02732A` / `$026A3C`), início e fim de ação/step-script (`$0272FC` / `$0106D8`), epílogo de quadro (`$026F50` -> `$010542` -> `$0109F4` e comando `$06` `SET_VELOCITY` em `$01110A`), orientação e física (`$027420`, `$0274C0`, `$02712E`, `$0271FC`), alocação e destruição de objetos filhos e projéteis (`$00FEDE`, `$00FFC8`, `$02A0A2`, `$02A1AE`, `$02A4F6`, `$0286FE`) e requisição de som (`$016A70`).

2. **Causas-Raiz das Anomalias do Molde e Layout do Molde Neutro (`$054600`–`$0553FF`):**
   - **Causas-Raiz dos Artefatos do Ash (`$00`):**
     1. *Chamas verdes ao acertar e nos supers:* Causadas por (a) bits 3–5 (`máscara $38`, valor `3` = `$18`) do primeiro byte de flag (`+$50`) nos passos do Ash, que faz `$040476` gravar `$0A5BAE[2] = $7D` (paleta verde do Ash) em `(+$91, vítima)` e `$0417B6` criar labaredas verdes (`TOOLTASK $0045`); (b) comandos ímpares de passo (`control_b & $3F`, ex.: `$1B`, `$19`) saltando para `$010FBC -> $0414DE` para criar o efeito `$001B` do Ash; e (c) o move script `$0104` do estado `$87` criando o Bullet State `$04` (`action $391`, bola de fogo verde).
     2. *Piscar preto e perda de carga no Sans-Culotte (`$86`):* O script `$0204` do estado `$86` chama `RT1[0]` (`$02B7BE` -> `$027F08(600, 1)`), definindo `(+$DD, A4) = $09` (`modo = 1`) por 600 quadros, o que grava o tinte `$0E` em `(+$92, A4)` a cada quadro (`$027FB4`) e muda `$029482` para a sub-lista `1` de `$079872` (comandos sem carga do Ash).
     3. *Sonic Boom rente ao chão (`Y = 0`):* A origem `+$28` no KOF 2003 fica no chão (`Y = 0`) e o Ventôse do Ash passa `D2 = 0, D3 = 0`, enquanto no SVC Chaos o Sonic Boom é centralizado na altura do peito (`D2 = +28, D3 = +56`).
     4. *Checagens fixas de ID:* Há comparações fixas para `ID == $00` (`$03D5FA`) e outros IDs originais, mas **zero** comparações para `ID == $30` (ou `$25`–`$3E`).
   - **Alocação do Molde Neutro em ROM Fixa Livre para o Slot `$30` (`$054600`–`$0553FF`, 100% `$FF` na ROM original):**
     - `$053600`–`$0545FF` (`4.096` B): Tabela compartilhada de 1.024 entradas `RTS` (`$03C670`) para `$02B336[$30]` e `$02B45A[$30]`.
     - `$054600`–`$055143` (`2.884` B): Tabela dedicada de 721 estados para `$0704A2[$30]` (`$000`–`$06F` e `$0C0`–`$2C4` com handlers universais canônicos; `$070`–`$0BF` e `$2C5`–`$2D0` com `$02580A` ou ganchos sintéticos).
     - `$055144`–`$0551C3` (`128` B): Tabelas dedicadas de 16 entradas `"BULLET S"` (`$079672[$30]`, padrão `$02A1AE`) e `"EFFECT S"` (`$079772[$30]`, padrão `$00FFC8`).
     - `$0551C4`–`$0551FF` (`60` B): Tabelas de comandos limpas para `$079872[$30]` e `$0798F2[$30]`.
     - `$055200`–`$0553FF` (`512` B): 256 vagas sintéticas de gancho 68000 (passo de 2 bytes, preenchidas com `RTS` `$4E75` na ROM), roteadas para funções em C nativo em `s_tab_fixed[pc >> 1]` (`src/exec.c`) e incluídas na whitelist do `--verify`.
   - **Sanitização de Step-Scripts:** Limpar os bits 3–5 de `flags[0]` (`flags[0] &= ~0x38`) em todos os passos e converter comandos ímpares (`control_b & 0x3F`) no comando par correspondente removendo os 4 bytes extras de `$010FBC`.

3. **Mapa de Work RAM (`$100000`–`$10FFFF`) e NEO-PVC RAM (`$2FE000`–`$2FFFFF`) para Cabeçalhos C em `src/`:**
   - Mapeados todos os campos da struct de `$300` bytes do Lutador/Objeto Filho (`+0x00`..`+0x17C`), a tabela de 16 ponteiros ativos e 4 projéteis por jogador (`$107D1C`–`$107D5B`), os descritores de entrada normalizados pela orientação (`$107D7A`/`$107D82`) e buffers circulares de 64 quadros (`$107D8A`/`$107DCC`), além dos cabeçalhos de barra/estoques de poder (`$2FE800`/`$2FEC00`) e blocos de vida/guarda/tontura por membro (`$2FE900`..`$2FEF00`) na NEO-PVC RAM, especificados para `src/kof2003_ram.h` e `src/kof2003_hooks.h`.
